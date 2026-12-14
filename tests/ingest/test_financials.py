"""T-56 stage A. All DART responses in this module are synthetic."""
import json
from datetime import date
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.common.ids import make_evidence_id, make_fact_id
from kgraph.common.models import Evidence, FinancialFact
from kgraph.ingest.dart import financials
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.ownership import cache_json_path
from kgraph.store.load import read_kind

CORP_A, CORP_B, CORP_C = "99000001", "99000002", "99000003"
FIXTURES = Path(__file__).parents[1] / "fixtures" / "dart_financials"


class FakeClient:
    def __init__(self, response):
        self.response = response
        self.requests = []

    def get_json(self, endpoint, params):
        self.requests.append((endpoint, params))
        return self.response


@pytest.fixture
def response():
    return json.loads((FIXTURES / "annual_accounts.json").read_text(encoding="utf-8"))


def collect(response):
    return financials.collect_key_accounts(FakeClient(response), [CORP_A, CORP_B, CORP_C], 2025,
                                           stock_to_corp={"999992": CORP_B})


def test_conversion_and_reporting(response):
    result = collect(response)
    expected = {
        CORP_A: {"TOTAL_ASSETS": 1000, "TOTAL_LIABILITIES": 400, "TOTAL_EQUITY": 599,
                 "REVENUE": 0, "NET_INCOME": -10},
        CORP_B: {"REVENUE": 300},
    }
    for corp, amounts in expected.items():
        assert {f.account: f.value_krw for f in result.facts if f.entity_id == corp} == amounts
    assert {(f.entity_id, f.fs_div) for f in result.facts} == {(CORP_A, "CFS"), (CORP_B, "OFS")}
    ids = [f.fact_id for f in result.facts]
    assert ids == [f.fact_id for f in collect(response).facts]
    assert len(set(ids)) == len(ids) == 6
    receipts = {CORP_A: "20260401000001", CORP_B: "20260402000002"}
    evidence = {item.evidence_id: item for item in result.evidence}
    assert len(evidence) == 2
    for fact in result.facts:
        assert fact.fact_id == make_fact_id(fact.entity_id, 2025, fact.account, fact.fs_div)
        assert fact.fiscal_year == 2025
        assert fact.disclosed_at == date(2026, 4, 1 if fact.entity_id == CORP_A else 2)
        receipt = receipts[fact.entity_id]
        assert fact.evidence_ids == [make_evidence_id("DART_API", receipt, "fnlttMultiAcnt", None, None)]
        item = evidence[fact.evidence_ids[0]]
        assert (item.source_type, item.api_endpoint, item.rcept_no, item.filer_id) == (
            "DART_API", "fnlttMultiAcnt", receipt, fact.entity_id,
        )
        assert item.rcept_dt == fact.disclosed_at
        assert item.report_name == ("사업보고서 (2025.06)" if fact.entity_id == CORP_A else "사업보고서")
    assert [row["status"] for row in result.manifest] == ["PARTIAL", "PARTIAL", "NO_DATA"]
    assert result.manifest[1]["missing_accounts"]["OPERATING_INCOME"] == "AMBIGUOUS"
    assert result.manifest[1]["missing_accounts"]["NET_INCOME"] == "FOREIGN_CURRENCY"
    assert result.report["unmapped_accounts"] == [{"sj_div": "IS", "account_nm": "이자수익", "count": 1}]
    for reason in ("MULTI_RCEPT", "MISSING_VALUE", "FOREIGN_CURRENCY", "AMBIGUOUS", "NO_DATA"):
        assert result.report["reason_counts"][reason] == 1
    assert result.report["currency_missing"] == 1
    assert result.report["non_december"] == [{"corp_code": CORP_A, "closing_date": "2025-06-30"}]
    assert result.report["equation_failures"] == []


@pytest.mark.parametrize("key", sorted(financials.REQUIRED))
def test_missing_required_keys_fail(response, key):
    del response["list"][0][key]
    with pytest.raises(ValueError, match=key):
        collect(response)


def test_invalid_receipt_unknown_company_and_request_mismatch(response):
    row = response["list"][0]
    response["list"] = [
        dict(row, corp_code="99009999"), dict(row, corp_code="", stock_code="unknown"),
        dict(row, bsns_year="2024"), dict(row, reprt_code="11012"),
        dict(row, rcept_no="20260230000001"),
    ]
    result = collect(response)
    assert result.facts == []
    assert result.manifest[0]["status"] == "NO_FACT"
    assert result.report["reason_counts"] == {
        "UNKNOWN_CORP": 2, "ROW_MISMATCH": 2, "INVALID_RCEPT_NO": 1,
        "NO_VALID_RCEPT_NO": 1, "NO_DATA": 2,
    }


@pytest.mark.parametrize("receipt", ["2026040100001", "2026040100000123", "X", "20260431000001"])
def test_invalid_receipt_never_wins_over_valid_receipts(response, receipt):
    row = response["list"][0]
    response["list"] = [
        dict(row, rcept_no="20260401000001", thstrm_amount="7"),
        dict(row, rcept_no="20260402000001", thstrm_amount="8"),
        dict(row, rcept_no=receipt, thstrm_amount="9"),
    ]
    result = collect(response)
    assert [fact.value_krw for fact in result.facts] == [8]
    assert result.evidence[0].rcept_no == "20260402000001"
    assert result.report["reason_counts"]["INVALID_RCEPT_NO"] == 1
    assert result.report["reason_counts"]["MULTI_RCEPT"] == 1


def test_unknown_statement_scope_is_counted_without_losing_valid_rows(response):
    row = response["list"][0]
    response["list"] = [row, dict(row, fs_div="연결", thstrm_amount="9")]
    result = collect(response)
    assert [fact.value_krw for fact in result.facts] == [9999]
    assert result.report["reason_counts"]["UNKNOWN_FS_DIV"] == 1


def test_statement_boundaries_and_financial_industry(response):
    row = response["list"][0]
    response["list"] = [
        dict(row, sj_div="BS", account_nm="매출액"),
        dict(row, sj_div="IS", account_nm="이자수익"),
        dict(row, sj_div="IS", account_nm="지배기업 소유주지분 당기순이익"),
    ]
    result = collect(response)
    assert result.facts == []
    assert result.manifest[0]["missing_accounts"]["REVENUE"] == "MISSING_ACCOUNT"
    assert result.manifest[0]["missing_accounts"]["NET_INCOME"] == "MISSING_ACCOUNT"


def test_equation_outside_tolerance_keeps_facts(response):
    for row in response["list"]:
        if row["account_nm"] == "자본총계":
            row["thstrm_amount"] = "598"
    result = collect(response)
    assert len(result.facts) == 6
    assert result.report["equation_failures"] == [
        {"corp_code": CORP_A, "assets": 1000, "liabilities": 400, "equity": 598, "fs_div": "CFS"},
    ]


def test_batch_sort_deduplicate_and_empty_response():
    client = FakeClient({"status": "013"})
    result = financials.collect_key_accounts(client, [CORP_C, CORP_A, CORP_B, CORP_C], 2025, batch_size=2)
    assert client.requests == [
        ("fnlttMultiAcnt", {"corp_code": f"{CORP_A},{CORP_B}", "bsns_year": 2025, "reprt_code": "11011"}),
        ("fnlttMultiAcnt", {"corp_code": CORP_C, "bsns_year": 2025, "reprt_code": "11011"}),
    ]
    assert result.report["status_counts"] == {"NO_DATA": 3}
    assert list(financials.fetch_key_accounts(client, [CORP_A], 2025)) == []


def test_success_with_empty_list_is_no_data():
    result = collect({"status": "000", "list": []})
    assert result.report["status_counts"] == {"NO_DATA": 3}


@pytest.fixture
def cli(tmp_path, monkeypatch):
    settings = Settings(_env_file=None, data_dir=tmp_path)
    monkeypatch.setattr(financials, "get_settings", lambda **kwargs: settings)
    master = tmp_path / "master.jsonl"
    master.write_text("\n".join(json.dumps({"entity_id": corp, "stock_code": stock})
                                for corp, stock in ((CORP_A, "999991"), (CORP_B, "999992"))),
                      encoding="utf-8")
    return ["--year", "2025", "--master", str(master), "--out-dir", str(tmp_path / "output")]


def _cache(tmp_path, response):
    path = cache_json_path(tmp_path / "raw" / "dart", "fnlttMultiAcnt",
                           {"corp_code": f"{CORP_A},{CORP_B}", "bsns_year": 2025, "reprt_code": "11011"})
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(response), encoding="utf-8")


def test_dry_run_without_key_or_writes(cli, tmp_path, response, monkeypatch, capsys):
    _cache(tmp_path, response)
    before = sorted(tmp_path.rglob("*"))

    def unexpected(*args, **kwargs):
        pytest.fail("dry-run initialized DART client")

    monkeypatch.setattr(financials, "DartClient", unexpected)
    assert financials.main([*cli, "--dry-run"]) == 0
    assert sorted(tmp_path.rglob("*")) == before
    assert json.loads(capsys.readouterr().out) == {
        "targets": 2, "batches": 1, "cache_hits_expected": 1, "calls_expected": 0, "usage_today": 0,
    }


def test_cache_only_replay_has_identical_jsonl_and_loader_can_read(cli, tmp_path, response):
    _cache(tmp_path, response)
    root = tmp_path / "output"
    args = [*cli, "--from-cache"]
    assert financials.main(args) == 0
    first = {path: path.read_bytes() for path in root.rglob("*.jsonl")}
    assert len(first) == 3
    assert financials.main(args) == 0
    assert first == {path: path.read_bytes() for path in root.rglob("*.jsonl")}
    facts = list(read_kind(root, "financials", FinancialFact))
    evidence = list(read_kind(root, "evidence", Evidence))
    assert len(facts) == 6
    assert {ref for fact in facts for ref in fact.evidence_ids} == {item.evidence_id for item in evidence}


@pytest.mark.parametrize("missing_keys", [True, False])
def test_invalid_company_identity_in_later_batch_preserves_outputs(
    cli, tmp_path, response, capsys, missing_keys,
):
    root = tmp_path / "output"
    financials._write_result(financials.KeyAccountResult([], [], [], {"old": True}), root, 2025)
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    row = response["list"][0]
    if missing_keys:
        renamed = {key: value for key, value in row.items() if key != "corp_code"}
        invalid_rows = [dict(row, corp_code=CORP_B), dict(renamed, corp_cd=CORP_B)]
        error = "missing company fields corp_code and stock_code"
    else:
        invalid_rows = [dict(row, corp_code=CORP_C)]
        error = "UNKNOWN_CORP"

    for corp, rows in ((CORP_A, [row]), (CORP_B, invalid_rows)):
        path = cache_json_path(tmp_path / "raw" / "dart", "fnlttMultiAcnt",
                               {"corp_code": corp, "bsns_year": 2025, "reprt_code": "11011"})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"status": "000", "list": rows}), encoding="utf-8")

    assert financials.main([*cli, "--batch-size", "1", "--from-cache"]) == 2
    assert error in capsys.readouterr().err
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == before


@pytest.mark.parametrize(("retry", "existing"), [(False, True), (True, False)])
def test_max_calls_preserves_outputs_and_counts_retries(cli, tmp_path, monkeypatch, retry, existing):
    settings = Settings(_env_file=None, data_dir=tmp_path, dart_api_key="synthetic")
    monkeypatch.setattr(financials, "get_settings", lambda **kwargs: settings)
    usage = tmp_path / "cache" / "dart_usage.json"
    usage.parent.mkdir()
    usage.write_text(json.dumps({"date": date.today().isoformat(), "count": 5}), encoding="utf-8")
    root = tmp_path / "output"
    if existing:
        financials._write_result(financials.KeyAccountResult([], [], [], {"old": True}), root, 2025)
    before = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    requests = []

    def serve(request):
        requests.append(request.url.params["corp_code"])
        return httpx.Response(503 if retry else 200, json={"status": "013"})

    def make_client(*args, **kwargs):
        assert kwargs["daily_limit"] == 6
        return DartClient(*args, **kwargs, transport=httpx.MockTransport(serve), sleep=lambda _: None)

    monkeypatch.setattr(financials, "DartClient", make_client)
    assert financials.main([*cli, "--batch-size", "1", "--max-calls", "1"]) == 2
    assert requests == [CORP_A]
    assert json.loads(usage.read_text(encoding="utf-8"))["count"] == 6
    assert {path: path.read_bytes() for path in root.rglob("*") if path.is_file()} == before
    first_cache = cache_json_path(tmp_path / "raw" / "dart", "fnlttMultiAcnt",
                                  {"corp_code": CORP_A, "bsns_year": 2025, "reprt_code": "11011"})
    assert first_cache.exists() is (not retry)


def _mock_financials(monkeypatch, tmp_path, serve):
    settings = Settings(_env_file=None, data_dir=tmp_path, dart_api_key="synthetic")
    monkeypatch.setattr(financials, "get_settings", lambda **kwargs: settings)
    requests = []

    def respond(request):
        corps = request.url.params["corp_code"]
        requests.append(corps)
        return serve(corps)

    def make_client(*args, **kwargs):
        return DartClient(*args, **kwargs, transport=httpx.MockTransport(respond),
                          min_interval_s=0, sleep=lambda _: None)

    monkeypatch.setattr(financials, "DartClient", make_client)
    return requests


def test_redirect_splits_recursively_and_resumes_from_grandchild(cli, tmp_path, monkeypatch, capsys):
    corps = [f"9900000{i}" for i in range(1, 5)]
    full, left, right = ",".join(corps), ",".join(corps[:2]), ",".join(corps[2:])

    def response(codes):
        return httpx.Response(200, json={"status": "000", "list": [
            {"corp_code": c, "rcept_no": f"202604010000{c[-2:]}", "fs_div": "CFS",
             "sj_div": "IS", "account_nm": "매출액", "thstrm_amount": "10", "currency": "KRW"}
            for c in codes.split(",")
        ]})

    def serve(codes):
        return httpx.Response(302) if codes in (full, left) else response(codes)

    requests = _mock_financials(monkeypatch, tmp_path, serve)
    args = cli + [part for corp in reversed(corps) for part in ("--corp", corp)]
    assert financials.main([*args, "--max-calls", "3"]) == 2
    assert requests == [full, left, corps[0]]
    root = tmp_path / "output"
    assert not root.exists()
    capsys.readouterr()
    assert financials.main([*args, "--dry-run"]) == 0
    assert json.loads(capsys.readouterr().out) == {
        "targets": 4, "batches": 1, "cache_hits_expected": 1, "calls_expected": 2, "usage_today": 3,
    }
    assert financials.main([*args, "--max-calls", "2"]) == 0
    assert requests == [full, left, corps[0], corps[1], right]
    report = root / "manifests/financials_2025.report.json"
    stats = json.loads(report.read_text(encoding="utf-8"))
    assert (stats["calls"], stats["split_batches"], stats["additional_calls"]) == (2, 1, 1)
    split = {p.relative_to(root): p.read_bytes() for p in root.rglob("*.jsonl")}
    assert financials.main([*args, "--from-cache"]) == 0
    assert {p.relative_to(root): p.read_bytes() for p in root.rglob("*.jsonl")} == split
    assert requests == [full, left, corps[0], corps[1], right]

    unsplit = tmp_path / "unsplit"
    financials._write_result(financials.collect_key_accounts(FakeClient(response(full).json()), corps, 2025),
                             unsplit, 2025)
    assert {p.relative_to(unsplit): p.read_bytes() for p in unsplit.rglob("*.jsonl")} == split


def test_single_company_redirect_preserves_output(cli, tmp_path, monkeypatch):
    requests = _mock_financials(monkeypatch, tmp_path, lambda _: httpx.Response(302))
    root = tmp_path / "output"
    financials._write_result(financials.KeyAccountResult([], [], [], {"old": True}), root, 2025)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert financials.main(cli) == 2
    assert requests == [f"{CORP_A},{CORP_B}", CORP_A]
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before


def test_three_original_redirects_stop_before_third_split(tmp_path, monkeypatch, cli):
    corps = [f"9900000{i}" for i in range(1, 8)]
    requests = _mock_financials(monkeypatch, tmp_path, lambda codes: (
        httpx.Response(302) if "," in codes else httpx.Response(200, json={"status": "013"})
    ))
    args = cli + [part for corp in corps for part in ("--corp", corp)]
    assert financials.main([*args, "--batch-size", "2"]) == 2
    assert requests == [",".join(corps[:2]), *corps[:2], ",".join(corps[2:4]), *corps[2:4],
                        ",".join(corps[4:6])]
    assert not (tmp_path / "output").exists()


@pytest.mark.parametrize(("status", "body", "attempts"), [
    (400, "", 1), (503, "", 4), (200, "{", 1), (200, '{"status":"000","list":[{}]}', 1),
])
def test_other_failures_do_not_split(cli, tmp_path, monkeypatch, status, body, attempts):
    requests = _mock_financials(monkeypatch, tmp_path, lambda _: httpx.Response(status, text=body))
    assert financials.main(cli) == 2
    assert requests == [f"{CORP_A},{CORP_B}"] * attempts
