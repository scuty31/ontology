"""T-71 QA 보강(경계·빈 입력·잘못된 입력) — 네트워크 없음."""
from __future__ import annotations

from datetime import date

from kgraph.ingest.dart.doc_check import check_toc
from kgraph.ingest.dart.document import ParsedDoc, parse_document
from kgraph.ingest.dart.filings import FilingMeta
from kgraph.ingest.dart.universe_docs import allowed_cap, rcept_list_bytes, read_usage, select_filing

from tests.ingest.test_doc_check import RNO, sample


def _f(rno, nm, dt):
    return FilingMeta(rcept_no=rno, corp_code="1", corp_name="x", report_nm=nm, rcept_dt=dt, pblntf_ty="A")


def test_select_empty_list():
    assert select_filing([], 2023) == (None, None)


def test_select_other_year_attach_does_not_count():
    fl = [_f("20250301000001", "[첨부정정]사업보고서 (2024.12)", date(2025, 3, 1))]
    assert select_filing(fl, 2023) == (None, None)


def test_select_attach_only_reports_excluded():
    fl = [_f("20240501000001", "[첨부정정]사업보고서 (2023.12)", date(2024, 5, 1))]
    pick, ex = select_filing(fl, 2023)
    assert pick is None and ex is not None


def test_allowed_cap_clamped_to_daily_max():
    assert allowed_cap(17000, 0) == 18000
    assert allowed_cap(0, 0) == 2200
    assert allowed_cap(1436, 1436) == 2200


def test_read_usage_other_day_and_garbage(tmp_path):
    p = tmp_path / "u.json"
    assert read_usage(p, date(2026, 12, 9)) == 0
    p.write_text("{bad", encoding="utf-8")
    assert read_usage(p, date(2026, 12, 9)) == 0
    p.write_text('{"date": "2026-12-08", "count": 99}', encoding="utf-8")
    assert read_usage(p, date(2026, 12, 9)) == 0


def test_rcept_list_empty_and_sorted():
    assert rcept_list_bytes([]) == b""
    rows = [{"status": "OK", "parsed": True, "rcept_no": "2"}, {"status": "OK", "parsed": True, "rcept_no": "1"},
            {"status": "FAILED", "parsed": False, "rcept_no": "3"}, {"status": "OK", "parsed": False, "rcept_no": "4"}]
    assert rcept_list_bytes(rows) == b"1\n2\n"


def test_check_toc_bad_zip_is_mismatch_not_crash():
    _, doc = sample()
    tc = check_toc(b"not a zip", doc)
    assert tc.status in ("MISMATCH", "NA") and tc.status != "MATCH"
