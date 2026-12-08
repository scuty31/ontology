from datetime import date
import json
from pathlib import Path
from unittest.mock import Mock
from xml.etree.ElementTree import Element, SubElement, tostring

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.common.models import Entity
from kgraph.ingest.ftc import groups
from kgraph.ingest.ftc.client import FtcClient
from kgraph.ingest.ftc.groups import designated_yms, ym_to_date
from kgraph.resolve.resolver import Resolution, Resolver

FIXTURES = Path(__file__).parents[1] / "fixtures" / "ftc" / "t63"


def test_designation_month_starts_on_first_day():
    assert ym_to_date("202605") == date(2026, 5, 1)


@pytest.mark.parametrize("value", ["1997", "20265", "2026005", "2026AA", "202600", "202613"])
def test_reject_invalid_designation_month(value):
    with pytest.raises(ValueError):
        ym_to_date(value)


def test_designated_months_use_only_designations_and_skip_old_year():
    xml = (FIXTURES / "public_ym.xml").read_bytes()
    client = Mock(usage_count=Mock(return_value=0))
    client.get.return_value = xml
    assert designated_yms(client) == ["202105", "202205", "202305", "202405", "202505", "202605"]
    client.get.assert_called_once_with("publicYmList", "publicYmListApi", {"pageNo": "1", "numOfRows": "100"})


def test_designated_months_reject_year_without_month_in_range():
    xml = (FIXTURES / "public_ym.xml").read_bytes()
    client = Mock(usage_count=Mock(return_value=0))
    client.get.return_value = xml.replace(b"1997", b"2024")
    with pytest.raises(ValueError):
        designated_yms(client)


def response(total, **fields):
    root = Element("response")
    SubElement(root, "resultCode").text = "00"
    SubElement(root, "totalCount").text = str(total)
    if fields:
        row = SubElement(root, "row")
        for key, value in fields.items():
            SubElement(row, key).text = value
    return httpx.Response(200, content=tostring(root))


@pytest.fixture
def mock_client(tmp_path):
    clients = []

    def make(handler, cap=None):
        http = httpx.Client(transport=httpx.MockTransport(handler))
        clients.append(http)
        return FtcClient(Settings(_env_file=None, data_api_key="fake-test-key"),
                         cache_dir=tmp_path / "cache", http=http, max_calls=cap)

    yield make
    for http in clients:
        http.close()


def test_group_categories_and_fallback_ids(mock_client, tmp_path):
    def handler(request):
        if groups.GROUPS in request.url.path:
            return httpx.Response(200, content=(FIXTURES / "groups.xml").read_bytes())
        return httpx.Response(200, content=(FIXTURES / "empty.xml").read_bytes())
    client = mock_client(handler)
    parsed = list(groups.fetch_groups(client, "202605"))
    assert [row.entity.group_category for row in parsed] == [
        "CROSS_SHAREHOLDING_RESTRICTED", "DISCLOSURE_SUBJECT", "UNKNOWN",
    ]
    assert parsed[0].entity.controlling_person_name == "최태원"
    assert parsed[2].entity.controlling_person_name is None
    assert parsed[2].entity.entity_id.startswith("GRP:NAME-")
    assert groups.collect(client, ["202605"], [], Resolver([]), tmp_path) == 0
    report = json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))
    assert report["unknown_categories"] == {"출자총액제한집단": 1}
    assert report["missing_controlling_person_names"] == report["missing_group_codes"] == 1
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["status_counts"]["NOT_TARGET"] == 1
    path = tmp_path / "invalid.yaml"
    path.write_text("key: INVALID", encoding="utf-8")
    with pytest.raises(ValueError):
        groups.load_category_map(path)


def test_member_pages_evidence_and_resolution(mock_client):
    def handler(request):
        page = request.url.params["pageNo"]
        return httpx.Response(200, content=(FIXTURES / f"members_{page}.xml").read_bytes())
    raw = list(groups.fetch_group_members(mock_client(handler), "K1", "202605", num_of_rows=2))
    for index, row in enumerate(raw):
        assert row.evidence.api_endpoint == groups.MEMBERS
        page = index // 2 + 1
        assert row.evidence.doc_locator == f"numOfRows=2&pageNo={page}&presentnYear=202605&unityGrupCode=K1"
        assert "ServiceKey" not in row.model_dump_json()
        assert row.props == {}
        assert row.basis_date == row.disclosed_at == date(2026, 5, 1)
    master = [
        Entity(entity_id="00000001", kind="ORG", name_ko="First", corp_reg_no="1111111234567", stock_code="1"),
        Entity(entity_id="00000002", kind="ORG", name_ko="Second", corp_reg_no="2222221234567"),
        Entity(entity_id="00000003", kind="ORG", name_ko="Third", corp_reg_no="2222221234567"),
        Entity(entity_id="00000004", kind="ORG", name_ko="Missing Number"),
    ]
    resolved = groups.resolve_members(raw, master, Resolver(master))
    assert resolved.report == {"total": 4, "methods": {"CORP_REG_NO": 1, "EXACT": 2, "UNR": 1},
                               "resolved_listed": 1, "duplicate_corp_reg_no": 1}
    assert resolved.entities[0].entity_id.startswith("UNR:")
    assert resolved.entities[0].is_resolved is False
    assert all(row.dst_id == "GRP:K1" and row.method == "STRUCTURED_API" for row in resolved.relations)


def test_fuzzy_match_preserves_score(mock_client):
    client = mock_client(lambda _: response(1, entrprsNm="Similar"))
    raw = list(groups.fetch_group_members(client, "K1", "202605"))
    entity = Entity(entity_id="00000001", kind="ORG", name_ko="Similar Company")
    resolver = Resolver([entity])
    resolver.resolve = Mock(return_value=Resolution(
        entity_id=entity.entity_id, method="FUZZY", score=0.82,
        name_clean="Similar", kind="ORG", candidates=[],
    ))
    result = groups.resolve_members(raw, [entity], resolver)
    assert result.relations[0].confidence == 0.82
    assert result.report["methods"] == {"FUZZY": 1}


def test_collection_continues_after_failure_and_discards_partial_unit(mock_client, tmp_path):
    def handler(request):
        params = request.url.params
        if groups.GROUPS in request.url.path:
            if params["presentnYear"] == "202405":
                return httpx.Response(200, content=b"<r><resultCode>97</resultCode></r>")
            code = "K1" if params["presentnYear"] == "202505" else "K2"
            return response(1, unityGrupNm="Group", unityGrupCode=code, sumCmpnyCo="1")
        if params["unityGrupCode"] == "K2":
            return response(0)
        total = 2 if params["pageNo"] == "1" else 3
        return response(total, entrprsNm="Partial")
    result = groups.collect(mock_client(handler), ["202405", "202505", "202605"],
                            [], Resolver([]), tmp_path, num_of_rows=1)
    assert result == 1
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["status_counts"] == {"OK": 2, "EMPTY": 1, "FAILED": 2, "NOT_TARGET": 0, "SKIPPED": 0}
    assert summary["failed_by_month"]["202505"][groups.MEMBERS] == 1
    assert summary["row_count_mismatches"] == [
        {"presentn_ym": "202605", "group_code": "K2", "rows": 0, "expected_rows": 1},
    ]
    assert (tmp_path / "relations" / "ftc.jsonl").read_text() == ""
    assert "TOTAL_CHANGED" in (tmp_path / "manifests/ftc.jsonl").read_text()


def test_cap_marks_current_and_remaining_units(mock_client, tmp_path):
    client = mock_client(lambda _: response(1, unityGrupNm="Group", unityGrupCode="K1"), cap=1)
    result = groups.collect(client, ["202505", "202605"], [], Resolver([]), tmp_path)
    assert result == 2
    rows = [json.loads(line) for line in (tmp_path / "manifests/ftc.jsonl").read_text().splitlines()]
    assert [row["status"] for row in rows] == ["OK", "SKIPPED", "SKIPPED"]
    assert sum(row["attempts"] for row in rows) == client.usage_count() == 1


def test_dry_run_uses_no_client_or_output_dir(tmp_path, monkeypatch, capsys):
    def unexpected_client(*args, **kwargs):
        pytest.fail("Dry run created an FTC client")
    monkeypatch.setattr(groups, "FtcClient", unexpected_client)
    out = tmp_path / "out"
    assert groups.main(["--max-calls", "0", "--out-dir", str(out), "--yms", "202605", "--dry-run"]) == 0
    assert json.loads(capsys.readouterr().out)["assumed_months"] == 1
    assert not out.exists()
    with pytest.raises(SystemExit) as exc:
        groups.main(["--help"])
    assert exc.value.code == 0
    assert "ftc_usage.json count" in capsys.readouterr().out

