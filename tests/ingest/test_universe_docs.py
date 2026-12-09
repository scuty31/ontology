"""T-71 F-05 유니버스 원문 수집 단위 테스트 (네트워크는 MockTransport만, 가짜 키)."""
from __future__ import annotations

import io
import json
import zipfile
from datetime import date
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.ingest.dart import universe_docs as ud
from kgraph.ingest.dart.client import DartClient

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "dart"
FIX = ROOT / "universe_docs"
DOCFIX = ROOT / "document"
KEY = "FAKEKEY-t71-universe-do-not-leak"
END = date(2026, 12, 9)


def _zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("20990315000001.xml", (2024, 3, 15, 9, 0, 0)),
                   (DOCFIX / "20990315000001.xml").read_bytes())
    return buf.getvalue()


class Net:
    """MockTransport 핸들러: 목록은 fixtures, 원문은 줄인 ZIP. 호출 기록·오류 주입."""

    def __init__(self, list_override=None, doc_override=None):
        self.requests: list[httpx.Request] = []
        self.list_override = list_override
        self.doc_override = doc_override
        self.zip = _zip()

    def __call__(self, req: httpx.Request) -> httpx.Response:
        self.requests.append(req)
        q = dict(req.url.params)
        if req.url.path.endswith("list.json"):
            if self.list_override:
                r = self.list_override(q)
                if r is not None:
                    return r
            f = FIX / f"list_{q['corp_code']}.json"
            return httpx.Response(200, content=(f if f.exists() else FIX / "list_013.json").read_bytes())
        if self.doc_override:
            r = self.doc_override(q)
            if r is not None:
                return r
        return httpx.Response(200, content=self.zip)


def make_client(tmp_path: Path, net: Net, daily_limit: int = 100) -> DartClient:
    s = Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")
    return DartClient(s, tmp_path / "data" / "raw" / "dart", daily_limit=daily_limit, min_interval_s=0,
                      transport=httpx.MockTransport(net), sleep=lambda _: None,
                      usage_path=tmp_path / "data" / "cache" / "dart_usage.json")


def make_paths(tmp_path: Path, universe: Path | None = None) -> ud.Paths:
    return ud.Paths.from_data_dir(tmp_path / "data", universe or FIX / "universe_mini.json")


def run_once(tmp_path: Path, net: Net, *, cap: int = 100, paths: ud.Paths | None = None, stamp: str = "t"):
    paths = paths or make_paths(tmp_path)
    with make_client(tmp_path, net, cap) as client:
        run = ud.UniverseDocsRun(paths, client, daily_cap=cap, end_de=END, stamp=stamp)
        code = run.run()
    return run, code, paths


def rows_of(paths: ud.Paths) -> list[dict]:
    return [json.loads(x) for x in paths.manifest.read_text(encoding="utf-8").splitlines()]


def gen_universe(tmp_path: Path, n: int, years=(2023, 2024, 2025)) -> Path:
    comps = [{"corp_code": f"{90000000 + i:08d}", "name_ko": f"회사{i}", "stratum": "group"} for i in range(n)]
    p = tmp_path / "universe_gen.json"
    p.write_text(json.dumps({"definition": {"years": list(years)}, "companies": comps}), encoding="utf-8")
    return p


def all_text(root: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in root.rglob("*") if p.is_file())


# ---- U1 입력 순서·연도 -------------------------------------------------------
def test_u1_order_and_years(tmp_path):
    run, code, paths = run_once(tmp_path, Net())
    assert code == 0
    rows = rows_of(paths)
    assert [(r["corp_code"], r["fiscal_year"]) for r in rows] == [
        (c, y) for c in ("99999991", "99999992", "99999993") for y in (2023, 2024, 2025)]
    assert len(rows) == 9
    assert [r["stratum"] for r in rows[::3]] == ["construction", "battery", "group"]


# ---- U2 013 -> NOT_FOUND, 정정본 선택 위임 -----------------------------------------
def test_u2_not_found_and_correction_pick(tmp_path):
    _, _, paths = run_once(tmp_path, Net())
    by = {(r["corp_code"], r["fiscal_year"]): r for r in rows_of(paths)}
    assert all(by[("99999993", y)]["status"] == "NOT_FOUND" for y in (2023, 2024, 2025))
    assert by[("99999993", 2023)]["error_kind"] == "NO_LIST_RESULT"
    r = by[("99999991", 2023)]
    assert (r["status"], r["rcept_no"], r["is_correction"]) == ("OK", "20240520000123", True)
    assert by[("99999991", 2024)]["rcept_no"] == "20250314000321" and not by[("99999991", 2024)]["is_correction"]
    assert by[("99999991", 2025)]["status"] == "NOT_FOUND" and by[("99999991", 2025)]["error_kind"] == "NO_ANNUAL_REPORT"
    assert by[("99999992", 2024)]["status"] == "NOT_FOUND"


# ---- U3 원문 캐시 적중 시 네트워크 0 -----------------------------------------------
def test_u3_cache_hit_zero_network(tmp_path):
    run1, _, paths = run_once(tmp_path, Net(), stamp="a")
    assert run1.cc.calls == 6  # 목록 3 + 원문 3
    paths.manifest.unlink()  # 매니페스트를 지워도 클라이언트 캐시로 0회
    net2 = Net()
    run2, code, paths = run_once(tmp_path, net2, stamp="b")
    assert code == 0 and net2.requests == [] and run2.cc.calls == 0
    row = [r for r in rows_of(paths) if r["status"] == "OK"][0]
    assert row["doc_from_cache"] is True and row["list_from_cache"] is True and row["attempts"] == 0


# ---- U4 매니페스트 필드·요약·원자 저장 ---------------------------------------------
def test_u4_manifest_fields_summary_atomic(tmp_path):
    run, _, paths = run_once(tmp_path, Net())
    rows = rows_of(paths)
    assert all(tuple(r.keys()) == ud.ROW_KEYS for r in rows)
    ok = [r for r in rows if r["status"] == "OK"]
    assert len(ok) == 3 and all(r["parsed"] and r["toc_check"] in ("MATCH", "MISMATCH") for r in ok)
    assert all((paths.docs_dir / f"{r['rcept_no']}.json").exists() for r in ok)
    assert all(r["called_at"].endswith("+09:00") for r in rows)
    s = json.loads(paths.summary.read_text(encoding="utf-8"))
    assert s["status_by_year"]["2023"] == {"OK": 2, "NOT_FOUND": 1, "FAILED": 0, "SKIPPED": 0}
    assert s["status_by_year"]["2025"]["NOT_FOUND"] == 3
    assert s["corrections"] == 1 and s["rows"] == 9 and s["dart_calls_log_sum"] == 6
    assert s["runs"][0]["u_start"] == 0 and s["runs"][0]["u_end"] == 6 and s["runs"][0]["usage_matches_log"] is True
    assert paths.rcept_list.read_text(encoding="utf-8").split() == sorted(r["rcept_no"] for r in ok)
    assert not list(tmp_path.rglob("*.tmp"))
    log = [json.loads(x) for x in run.log_path.read_text(encoding="utf-8").splitlines()]
    assert sum(x["attempts"] for x in log) == 6 and {"endpoint", "corp_code", "cached", "attempts", "result"} <= set(log[0])


def test_u4_no_key_in_outputs(tmp_path):
    run_once(tmp_path, Net())
    assert KEY not in all_text(tmp_path / "data")


# ---- U6 멈춤 조건 ------------------------------------------------------------------
def test_u6_status_020_stops_and_saves(tmp_path):
    net = Net(list_override=lambda q: httpx.Response(200, json={"status": "020", "message": "limit"})
              if q["corp_code"] == "99999992" else None)
    run, code, paths = run_once(tmp_path, net)
    assert code == 2 and "DartRateLimitError" in run.stopped
    rows = {(r["corp_code"], r["fiscal_year"]): r for r in rows_of(paths)}
    assert paths.manifest.exists() and paths.summary.exists()
    assert rows[("99999992", 2023)]["status"] == "FAILED" and rows[("99999992", 2023)]["error_kind"] == "RATE_LIMIT"
    assert all(rows[("99999993", y)]["status"] == "SKIPPED" for y in (2023, 2024, 2025))
    assert not any("document" in r.url.path for r in net.requests)  # 2단계로 가지 않음
    assert json.loads(paths.summary.read_text(encoding="utf-8"))["runs"][0]["stopped"]


def test_u6_auth_error_stops(tmp_path):
    net = Net(list_override=lambda q: httpx.Response(200, json={"status": "010", "message": "bad key"}))
    run, code, _ = run_once(tmp_path, net)
    assert code == 2 and "DartAuthError" in run.stopped and len(net.requests) == 1


def test_u6_local_daily_limit_stops(tmp_path):
    run, code, paths = run_once(tmp_path, Net(), cap=2)
    assert code == 2 and run.cc.calls == 2
    assert any(r["status"] == "FAILED" and r["error_kind"] == "DAILY_CAP" for r in rows_of(paths))


def test_u6_consecutive_3_failures(tmp_path):
    uni = gen_universe(tmp_path, 10)
    net = Net(list_override=lambda q: httpx.Response(500))
    run, code, paths = run_once(tmp_path, net, paths=make_paths(tmp_path, uni))
    assert code == 2 and run.stopped == "consecutive_failures=3"
    rows = rows_of(paths)
    assert sum(r["status"] == "FAILED" for r in rows) == 9 and sum(r["status"] == "SKIPPED" for r in rows) == 21
    assert run.cc.calls == 12  # 회사당 1 + 재시도 3


def test_u6_cumulative_20_failures(tmp_path):
    uni = gen_universe(tmp_path, 50, years=(2023,))

    def fail_even(q):
        return httpx.Response(500) if int(q["corp_code"]) % 2 == 0 else None

    net = Net(list_override=fail_even)
    run, code, paths = run_once(tmp_path, net, cap=500, paths=make_paths(tmp_path, uni))
    assert code == 2 and run.stopped == "total_failures=20"
    rows = rows_of(paths)
    assert sum(r["status"] == "FAILED" for r in rows) == 20
    assert sum(r["status"] == "SKIPPED" for r in rows) == 50 - 39


def test_u6_dry_run_over_budget_stops_before_any_call(tmp_path, monkeypatch):
    monkeypatch.setattr(ud, "APPROVED_BUDGET", 5)  # 목록 3 + 원문 최대 9 = 12 > 5
    net = Net()
    run, code, paths = run_once(tmp_path, net, cap=5)
    assert code == 2 and "dry_run_total_max=12" in run.stopped and net.requests == []
    assert all(r["status"] == "SKIPPED" for r in rows_of(paths))


def test_u6_daily_cap_above_allowed_refused(tmp_path):
    net = Net()
    run, code, _ = run_once(tmp_path, net, cap=ud.APPROVED_BUDGET + 1)
    assert code == 2 and "daily_cap" in run.stopped and net.requests == []


def test_u6_stage1_usage_limit_stops_before_stage2(tmp_path, monkeypatch):
    monkeypatch.setattr(ud, "STAGE1_MAX", 2)
    net = Net()
    run, code, _ = run_once(tmp_path, net)
    assert code == 2 and run.stopped.startswith("stage1_usage=3") and not any("document" in r.url.path for r in net.requests)


def test_u6_stage2_precheck_stops_before_documents(tmp_path, monkeypatch):
    monkeypatch.setattr(ud, "RETRY_MARGIN", 10_000)
    net = Net()
    run, code, paths = run_once(tmp_path, net)
    assert code == 2 and run.stopped.startswith("stage2_precheck")
    assert not any("document" in r.url.path for r in net.requests)
    rows = rows_of(paths)
    assert all(r["status"] in ("NOT_FOUND", "SKIPPED") for r in rows)
    assert [r["rcept_no"] for r in rows if r["status"] == "SKIPPED"].count("20240520000123") == 1  # 선택 정보는 남음


def test_u6_stage2_failures_stop_and_rest_skipped(tmp_path):
    net = Net(doc_override=lambda q: httpx.Response(500))
    run, code, paths = run_once(tmp_path, net)
    rows = rows_of(paths)
    assert sum(r["status"] == "FAILED" for r in rows) == 3 and sum(r["error_kind"] == "NETWORK" for r in rows) == 3
    assert code == 2 and run.stopped == "consecutive_failures=3"


# ---- U7 재개 ---------------------------------------------------------------------
def test_u7_resume_skips_ok_and_retries_failed(tmp_path):
    state = {"fail": True}

    def doc_override(q):
        if state["fail"] and q["rcept_no"] == "20250314000321":
            return httpx.Response(200, json={"status": "014", "message": "no file"})
        return None

    net1 = Net(doc_override=doc_override)
    run1, code1, paths = run_once(tmp_path, net1, stamp="a")
    rows = {(r["corp_code"], r["fiscal_year"]): r for r in rows_of(paths)}
    assert code1 == 0 and rows[("99999991", 2024)]["status"] == "FAILED" and rows[("99999991", 2024)]["error_kind"] == "API"
    assert paths.rcept_list.read_text(encoding="utf-8").split() == ["20240316000555", "20240520000123"]
    state["fail"] = False
    net2 = Net()
    run2, code2, paths = run_once(tmp_path, net2, stamp="b")
    assert code2 == 0 and len(net2.requests) == 1 and net2.requests[0].url.path.endswith("document.xml")
    rows = {(r["corp_code"], r["fiscal_year"]): r for r in rows_of(paths)}
    assert rows[("99999991", 2024)]["status"] == "OK"
    s = json.loads(paths.summary.read_text(encoding="utf-8"))
    assert len(s["runs"]) == 2 and s["dart_calls_log_sum"] == run1.cc.calls + 1
    assert len(paths.rcept_list.read_text(encoding="utf-8").split()) == 3


def test_allowed_cap_formula():
    assert ud.allowed_cap(0, 0) == 2200
    assert ud.allowed_cap(100, 600) == 1700
    assert ud.allowed_cap(17000, 0) == 18000


def test_dry_run_counts_and_no_network(tmp_path):
    paths = make_paths(tmp_path)
    plan = ud.plan_dry_run(paths, END)
    assert plan["list_calls"] == 3 and plan["doc_calls_max"] == 9 and plan["total_max"] == 12
    assert plan["within_budget"] and plan["allowed_daily_cap"] == 2200
    run_once(tmp_path, Net())
    plan2 = ud.plan_dry_run(paths, END)
    assert plan2["companies_todo"] == 0 and plan2["total_max"] == 0


def test_check_only_rebuilds_toc_without_network(tmp_path):
    _, _, paths = run_once(tmp_path, Net())
    counts = ud.recheck_all(paths)
    assert counts == {"MATCH": 3, "MISMATCH": 0, "NA": 0}


# ---- U8 [첨부정정] 제외(R4-b) — filings.py 실제 함수 사용 -------------------------------
def _f(rno, nm, dt):
    from kgraph.ingest.dart.filings import FilingMeta
    return FilingMeta(rcept_no=rno, corp_code="1", corp_name="x", report_nm=nm, rcept_dt=dt, pblntf_ty="A")


def test_u8_latest_attach_correction_skipped():
    fl = [_f("20240315000001", "사업보고서 (2023.12)", date(2024, 3, 15)),
          _f("20240401000001", "[기재정정]사업보고서 (2023.12)", date(2024, 4, 1)),
          _f("20240501000001", "[첨부정정]사업보고서 (2023.12)", date(2024, 5, 1))]
    pick, changed = ud.select_filing(fl, 2023)
    assert pick.rcept_no == "20240401000001" and changed.rcept_no == "20240501000001"


def test_u8_attach_add_kept_and_combo_excluded():
    fl = [_f("20240315000001", "사업보고서 (2023.12)", date(2024, 3, 15)),
          _f("20240401000001", "[첨부추가]사업보고서 (2023.12)", date(2024, 4, 1)),
          _f("20240501000001", "[기재정정][첨부정정]사업보고서 (2023.12)", date(2024, 5, 1))]
    pick, changed = ud.select_filing(fl, 2023)
    assert pick.rcept_no == "20240401000001" and changed is not None


def test_u8_only_attach_correction_is_not_found(tmp_path):
    def lst(q):
        return httpx.Response(200, json={"status": "000", "total_page": 1, "list": [
            {"corp_code": q["corp_code"], "corp_name": "x", "report_nm": "[첨부정정]사업보고서 (2023.12)",
             "rcept_no": "20240501000001", "rcept_dt": "20240501"}]})

    uni = gen_universe(tmp_path, 1, years=(2023,))
    run, code, paths = run_once(tmp_path, Net(list_override=lst), paths=make_paths(tmp_path, uni))
    r = rows_of(paths)[0]
    assert code == 0 and (r["status"], r["error_kind"]) == ("NOT_FOUND", "ATTACH_CORRECTION_ONLY")
    s = json.loads(paths.summary.read_text(encoding="utf-8"))
    assert s["attach_correction_excluded"]["count"] == 1
    assert s["attach_correction_excluded"]["rows"][0]["picked_rcept_no"] is None


# ---- U9 재개 재선택 --------------------------------------------------------------
def test_u9_resume_reselects_attach_rows(tmp_path):
    ATT = "20240501000001"

    def lst(q):
        base = json.loads((FIX / "list_99999991.json").read_text(encoding="utf-8"))
        base["list"].append({"corp_cls": "Y", "corp_name": "가상건설", "corp_code": "99999991", "stock_code": "1",
                             "report_nm": "[첨부정정]사업보고서 (2023.12)", "rcept_no": ATT, "flr_nm": "x",
                             "rcept_dt": "20240601", "rm": ""})
        return httpx.Response(200, json=base) if q["corp_code"] == "99999991" else None

    # 실행 1: 옛 규칙을 흉내 — 매니페스트에 [첨부정정] OK 행을 심는다
    run1, _, paths = run_once(tmp_path, Net(), stamp="a")
    rows = rows_of(paths)
    bad = next(r for r in rows if r["corp_code"] == "99999991" and r["fiscal_year"] == 2023)
    good_before = {(r["corp_code"], r["fiscal_year"]): r["rcept_no"] for r in rows
                   if r["status"] == "OK" and (r["corp_code"], r["fiscal_year"]) != ("99999991", 2023)}
    old_json = paths.docs_dir / f"{ATT}.json"
    old_json.write_text("{}", encoding="utf-8")
    bad.update(rcept_no=ATT, report_nm="[첨부정정]사업보고서 (2023.12)")
    paths.manifest.write_bytes(ud._jsonl(rows))
    toc = json.loads(paths.toc_file.read_text(encoding="utf-8"))
    toc[ATT] = {"status": "MISMATCH"}
    paths.toc_file.write_text(json.dumps(toc), encoding="utf-8")
    paths.rcept_list.write_text(ATT + "\n", encoding="utf-8")

    # 재개: 목록 캐시를 쓰도록 같은 응답을 먼저 캐시에 넣는다(실행 1의 목록은 첨부정정 없음 -> 캐시 삭제 후 새 응답)
    for f in (tmp_path / "data" / "raw" / "dart" / "list").glob("*.json"):
        f.unlink()
    net = Net(list_override=lst)
    run2, code, paths = run_once(tmp_path, net, stamp="b")
    assert code == 0
    new = {(r["corp_code"], r["fiscal_year"]): r for r in rows_of(paths)}
    assert new[("99999991", 2023)]["rcept_no"] == "20240520000123" and new[("99999991", 2023)]["status"] == "OK"
    assert not old_json.exists() and ATT not in paths.rcept_list.read_text(encoding="utf-8")
    assert ATT not in json.loads(paths.toc_file.read_text(encoding="utf-8"))
    s = json.loads(paths.summary.read_text(encoding="utf-8"))
    ex = s["attach_correction_excluded"]
    assert ex["count"] == 1 and ex["rows"][0]["excluded_rcept_no"] == ATT and ex["rows"][0]["prev_status"] == "OK"
    # 비첨부 OK 행은 그대로
    assert {k: v["rcept_no"] for k, v in new.items() if k in good_before} == good_before
    # 원문 호출은 새 접수가 캐시에 있으면 0 (실행 1에서 받음)
    assert not any("document" in r.url.path for r in net.requests)
