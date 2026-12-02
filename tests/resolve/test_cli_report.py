"""F-08 CLI·리포트·SC-03 스크립트 테스트 (AC: 해소율 리포트, 200건 검수 시트 + 정확도 계산). 실데이터 미사용."""
from __future__ import annotations

import csv
import io
import json
import zipfile
from pathlib import Path

import pytest

from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Entity, Evidence, Relation
from kgraph.resolve import sc03
from kgraph.resolve.__main__ import main as resolve_main
from kgraph.resolve.directory import find_corpcode_zip, load_corpcode_directory
from kgraph.resolve.report import summarize


def _corpcode_zip(path: Path, rows: list[tuple[str, str, str]]) -> Path:
    xml = "<result>" + "".join(
        f"<list><corp_code>{c}</corp_code><corp_name>{n}</corp_name><corp_eng_name></corp_eng_name>"
        f"<stock_code>{s}</stock_code><modify_date>20250101</modify_date></list>" for c, n, s in rows) + "</result>"
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("CORPCODE.xml", xml.encode("utf-8"))
    return path


@pytest.fixture
def workspace(tmp_path, master, mk):
    data = tmp_path / "data"
    write_jsonl(data / "normalized" / "entities" / "dart_master.jsonl", master)
    zp = _corpcode_zip(data / "raw" / "dart" / "corpCode" / "abc.zip",
                       [("00126380", "삼성전자", "005930"), ("01000001", "충주보라매", " "),
                        ("01000002", "대원", " "), ("01000003", "대원", " ")])
    raw = [mk.inv("00164742", "현대자동차", "충주보라매㈜(주1)", ratio=50.0, shares=1),
           mk.inv("00164742", "현대자동차", "충주보라매", ratio=50.0, shares=2),
           mk.inv("00164742", "현대자동차", "대원"),
           mk.inv("00164742", "현대자동차", "Hyundai Motor America, Inc."),
           mk.maj("00164742", "현대자동차", "정의선", ratio=2.0),
           mk.maj("00164742", "현대자동차", "현대자동차(주)", hint="ORG", ratio=1.0)]
    write_jsonl(tmp_path / "raw" / "ownership_2025.jsonl", raw)
    alias = tmp_path / "alias.csv"
    alias.write_text("name_raw,entity_id,filer_id,note\n", encoding="utf-8")
    return tmp_path, data, zp, alias


def test_directory_loader_reuses_f02(workspace):
    _, data, zp, _ = workspace
    assert find_corpcode_zip(data) == zp
    ents = load_corpcode_directory(zp)
    assert {e.entity_id for e in ents} == {"00126380", "01000001", "01000002", "01000003"}
    assert next(e for e in ents if e.entity_id == "01000001").market == "UNLISTED"


def test_cli_end_to_end(workspace, monkeypatch):
    tmp, data, zp, alias = workspace
    monkeypatch.setenv("DATA_DIR", str(data))
    monkeypatch.setenv("KGRAPH_ENV_FILE", "")
    from kgraph.common.config import get_settings
    get_settings.cache_clear()
    out = tmp / "out"
    rc = resolve_main(["--in", str(tmp / "raw"), "--out", str(out), "--master",
                       str(data / "normalized" / "entities" / "dart_master.jsonl"), "--corpcode-zip", str(zp),
                       "--alias-file", str(alias)])
    get_settings.cache_clear()
    assert rc == 0
    rels = list(read_jsonl(out / "relations" / "ownership_2025.jsonl", Relation))
    assert len(rels) == 4                                       # 6행 - 합산 1 - 자기 루프 1
    assert len({r.relation_id for r in rels}) == len(rels)
    assert all(r.valid_to is None for r in rels)
    merged = next(r for r in rels if r.dst_id == "01000001")
    assert merged.props["source_row_count"] == 2 and merged.props["share_ratio"] == 50.0
    evs = list(read_jsonl(out / "evidence" / "ownership_2025.jsonl", Evidence))
    assert len(evs) == 2
    unres = list(read_jsonl(out / "entities" / "unresolved.jsonl", Entity))
    assert {e.kind for e in unres} == {"ORG", "PERSON"} and all(not e.is_resolved for e in unres)
    dir_ents = list(read_jsonl(out / "entities" / "dart_directory.jsonl", Entity))
    assert [e.entity_id for e in dir_ents] == ["01000001"]
    # 리포트(utf-8-sig)
    raw_bytes = (out / "resolve_report.csv").read_bytes()
    assert raw_bytes.startswith(b"\xef\xbb\xbf")
    rows = list(csv.DictReader(io.StringIO(raw_bytes.decode("utf-8-sig"))))
    for col in ("name_raw", "entity_id", "method", "score", "candidates", "foreign_like"):
        assert col in rows[0]
    foreign = next(r for r in rows if r["name_raw"].startswith("Hyundai Motor America"))
    assert foreign["foreign_like"] == "Y" and foreign["method"] == "UNRESOLVED"
    amb = next(r for r in rows if r["name_raw"] == "대원")
    assert "01000002" in amb["candidates"] and "01000003" in amb["candidates"]
    summ = json.loads((out / "resolve_summary.json").read_text(encoding="utf-8"))
    assert summ["meta"]["self_loops_dropped"] == 1 and summ["meta"]["merge_groups"] == 1
    inv = summ["summary"]["otrCprInvstmntSttus/dst"]
    assert inv["names"]["EXACT"] == 2 and inv["names"]["UNRESOLVED"] == 2
    assert (out / "resolve_summary.md").read_text(encoding="utf-8").count("해소율") >= 2
    loops = list(csv.DictReader(io.StringIO((out / "resolve_self_loops.csv").read_text(encoding="utf-8-sig"))))
    assert loops[0]["entity_id"] == "00164742"


def test_cli_dup_error_mode_writes_rows(workspace, monkeypatch):
    tmp, data, zp, alias = workspace
    monkeypatch.setenv("KGRAPH_ENV_FILE", "")
    out = tmp / "out2"
    rc = resolve_main(["--in", str(tmp / "raw"), "--out", str(out), "--master",
                       str(data / "normalized" / "entities" / "dart_master.jsonl"), "--corpcode-zip", str(zp),
                       "--alias-file", str(alias), "--dup-rule", "error"])
    assert rc == 2
    dup = list(csv.DictReader(io.StringIO((out / "resolve_duplicates.csv").read_text(encoding="utf-8-sig"))))
    assert len(dup) == 2 and dup[0]["relation_id"] == dup[1]["relation_id"]
    assert not (out / "relations").exists()


def test_summarize_rates():
    rows = [{"endpoint": "e", "role": "dst", "method": m, "relation_count": n, "detail": "", "foreign_like": "N"}
            for m, n in [("EXACT", 3), ("FUZZY", 1), ("UNRESOLVED", 1), ("UNRESOLVED", 1), ("PERSON", 5)]]
    s = summarize(rows)["e/dst"]
    assert s["resolution_rate_names"] == 0.5 and s["resolution_rate_edges"] == round(4 / 6, 4)


# ---------------------------------------------------------------- SC-03
def _report_rows(n: int) -> list[dict]:
    out = []
    for i in range(n):
        m = ["EXACT", "ALIAS", "FUZZY", "UNRESOLVED"][i % 4]
        out.append({"role": "dst", "endpoint": "otrCprInvstmntSttus", "filer_id": f"{i % 7:08d}",
                    "filer_name": "제출사", "name_raw": f"회사{i}", "name_clean": f"회사{i}", "kind_hint": "ORG",
                    "entity_id": f"{i:08d}" if m != "UNRESOLVED" else f"UNR:{i:012d}", "entity_name": f"회사{i}",
                    "entity_market": "UNLISTED", "method": m, "detail": "", "score": "1.0", "foreign_like": "N",
                    "candidates": "", "relation_count": "1", "rcept_no": "1", "evidence_url": "u",
                    "resolver_version": "0.1.0+ov.x"})
    out.append({**out[0], "endpoint": "hyslrSttus", "name_raw": "제외"})   # 모집단 밖
    return out


def test_sc03_sheet_deterministic_with_version_and_date(tmp_path):
    rows, meta = sc03.make_sheet(_report_rows(500), n=200, seed=7, generated_at="2026-12-02T00:00:00+00:00")
    rows2, _ = sc03.make_sheet(list(reversed(_report_rows(500))), n=200, seed=7,
                               generated_at="2026-12-02T00:00:00+00:00")
    assert rows == rows2 and len(rows) == 200
    assert meta["population_size"] == 500 and meta["resolver_version"] == "0.1.0+ov.x"
    assert all(r["resolver_version"] == "0.1.0+ov.x" and r["generated_at"].startswith("2026-12-02") for r in rows)
    assert all(r["name_raw"] != "제외" for r in rows)
    path = sc03.write_sheet(rows, meta, tmp_path, "s")
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    header = path.read_text(encoding="utf-8-sig").splitlines()[0].split(",")
    assert header == sc03.SHEET_COLUMNS
    with pytest.raises(FileExistsError):                      # 검수 중 시트 덮어쓰기 금지
        sc03.write_sheet(rows, meta, tmp_path, "s")


def test_sc03_rejects_mixed_versions():
    rows = _report_rows(10)
    rows[3]["resolver_version"] = "other"
    with pytest.raises(ValueError, match="버전"):
        sc03.make_sheet(rows, n=5)


def test_sc03_score(tmp_path):
    rows, meta = sc03.make_sheet(_report_rows(400), n=200, seed=1)
    for i, r in enumerate(rows):
        r["verdict"] = "O" if i >= 8 else ("X" if i < 6 else "?")
    path = sc03.write_sheet(rows, meta, tmp_path, "filled")
    rc = sc03.main(["score", "--sheet", str(path)])
    res = json.loads(path.with_name("filled_result.json").read_text(encoding="utf-8"))
    assert res["judged"] == 198 and res["correct"] == 192 and res["wrong"] == 6 and res["skipped"] == 2
    assert res["accuracy"] == round(192 / 198, 4) and res["pass"] and rc == 0
    assert 0.9 < res["accuracy_wilson95_lower"] < res["accuracy"]
    assert len(res["errors"]) == 6
    assert "PASS" in path.with_name("filled_result.md").read_text(encoding="utf-8")


def test_sc03_score_fail_and_bad_verdict():
    rows = [{"method": "EXACT", "verdict": "X"}, {"method": "UNRESOLVED", "verdict": "o"},
            {"method": "EXACT", "verdict": ""}]
    res = sc03.score_sheet(rows)
    assert res["accuracy"] == 0.5 and not res["pass"] and res["unreviewed"] == 1
    assert res["precision_resolved"] == 0.0 and res["correct_rate_unresolved"] == 1.0
    with pytest.raises(ValueError, match="verdict"):
        sc03.score_sheet([{"method": "EXACT", "verdict": "maybe"}])
