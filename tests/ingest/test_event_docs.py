"""T-115 백테스트 FY2022 원문 수집 단위 테스트 U1~U7 (네트워크는 MockTransport만, 가짜 키)."""
from __future__ import annotations

import io
import json
import zipfile
from datetime import date, timedelta
from pathlib import Path

import httpx
import pytest

from kgraph.common import config
from kgraph.common.config import Settings
from kgraph.ingest.dart import event_docs as ed
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.document import cache_path
from kgraph.ingest.dart.filings import FilingMeta

DOCFIX = Path(__file__).resolve().parents[1] / "fixtures" / "dart" / "document"
KEY = "FAKEKEY-t115-event-do-not-leak"
END_DE = "2026-12-09"
TAEYOUNG, SAMBU, WINIA = "00153861", "00125974", "00300557"


def _zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("20990315000001.xml", (2024, 3, 15, 9, 0, 0)),
                   (DOCFIX / "20990315000001.xml").read_bytes())
    return buf.getvalue()


def item(cc: str, rno: str, dt: str, name: str = "사업보고서 (2022.12)") -> dict:
    return {"corp_code": cc, "corp_name": f"회사{cc}", "rcept_no": rno, "rcept_dt": dt, "report_nm": name}


def listing(items: list[dict]) -> dict:
    return {"status": "000", "total_page": 1, "list": items} if items else {"status": "013", "list": []}


# 태영: 원본 1건. 삼부: 원본 + 태영 시점 뒤에 나온 정정 1건
LISTS = {
    TAEYOUNG: [item(TAEYOUNG, "20230320000001", "20230320")],
    SAMBU: [item(SAMBU, "20230321000001", "20230321"),
            item(SAMBU, "20240821000001", "20240822", "[기재정정]사업보고서 (2022.12)")],
}
WINIA_ITEMS = [item(WINIA, "20230322000001", "20230322")]


class Net:
    def __init__(self, winia=None, doc=None):
        self.requests: list[httpx.Request] = []
        self.winia = WINIA_ITEMS if winia is None else winia
        self.doc = doc
        self.zip = _zip()

    def __call__(self, req: httpx.Request) -> httpx.Response:
        self.requests.append(req)
        q = dict(req.url.params)
        if req.url.path.endswith("list.json"):
            return httpx.Response(200, json=listing(self.winia))
        if self.doc:
            r = self.doc(q)
            if r is not None:
                return r
        return httpx.Response(200, content=self.zip)

    def docs(self) -> list[str]:
        return [r.url.params["rcept_no"] for r in self.requests if r.url.path.endswith("document.xml")]


def make_data(tmp_path: Path, lists: dict[str, list[dict]] | None = None, skip_cache: tuple = ()) -> ed.Paths:
    lists = LISTS if lists is None else lists
    paths = ed.Paths.from_data_dir(tmp_path / "data")
    paths.universe.parent.mkdir(parents=True)
    paths.universe.write_text(json.dumps({
        "definition": {"years": [2023]},
        "companies": [{"corp_code": cc, "name_ko": f"회사{cc}", "stratum": "construction"} for cc in lists],
    }), encoding="utf-8")
    paths.manifest_dir.mkdir(parents=True)
    paths.m2_summary.write_text(json.dumps({"list_end_de": END_DE}), encoding="utf-8")
    for cc, items in lists.items():
        if cc in skip_cache:
            continue
        params = {"bgn_de": "20230101", "end_de": "20261209", "page_count": "100", "corp_code": cc,
                  "pblntf_ty": "A", "page_no": "1"}
        f = cache_path(paths.cache_dir, "list", params, ".json")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(listing(items)), encoding="utf-8")
    return paths


def settings(tmp_path: Path) -> Settings:
    return Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")


def run_once(tmp_path: Path, paths: ed.Paths, net: Net, stamp: str = "a", limit: int | None = None):
    if limit is None:
        limit = ed.allowed_cap(ed.read_usage(paths.usage_path), ed.prior_calls(paths))
    with DartClient(settings(tmp_path), paths.cache_dir, daily_limit=limit, min_interval_s=0,
                    transport=httpx.MockTransport(net), sleep=lambda _: None,
                    usage_path=paths.usage_path) as client:
        run = ed.EventDocsRun(paths, client, stamp=stamp)
        code = run.run()
    return run, code


def jl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()]


def many(n: int) -> dict[str, list[dict]]:
    return {f"{90000000 + i:08d}": [item(f"{90000000 + i:08d}", f"20230320{i:06d}", "20230320")] for i in range(n)}


# ---- U1: dry-run ----------------------------------------------------------
def test_u1_dry_run_no_calls_counts_and_hash(tmp_path, monkeypatch, capsys):
    paths = make_data(tmp_path)
    picked = ["20230320000001", "20230321000001", "20240821000001"]
    monkeypatch.setattr(config, "get_settings", lambda: settings(tmp_path))
    monkeypatch.setattr(ed, "EXPECTED_SELECTED", 3)
    monkeypatch.setattr(ed, "EXPECTED_SHA16", ed.sha16(picked))
    monkeypatch.setattr(httpx.Client, "send", lambda *a, **k: pytest.fail("network in dry-run"))
    assert ed.main(["--dry-run"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["selected_docs"] == 3 and plan["docs_to_fetch"] == 3 and plan["reproduced"]
    assert plan["api_calls"] == 0 and plan["winia_list_calls"] == 1 and plan["calls_max"] == 3 + 1 + 3
    assert not paths.usage_path.exists() and not paths.manifest.exists()


def test_u1_real_run_refused_when_selection_differs(tmp_path, monkeypatch):
    paths = make_data(tmp_path)
    monkeypatch.setattr(config, "get_settings", lambda: settings(tmp_path))
    monkeypatch.setattr(httpx.Client, "send", lambda *a, **k: pytest.fail("network"))
    assert ed.main([]) == 2
    assert not paths.usage_path.exists()


# ---- U2: 기준 시점 경계와 [첨부정정] --------------------------------------
@pytest.mark.parametrize("case_id,cc,cutoff", ed.CASES)
def test_u2_cutoff_boundary(case_id, cc, cutoff):
    base = FilingMeta(rcept_no="1", corp_code=cc, corp_name="x", report_nm="사업보고서 (2022.12)",
                      rcept_dt=date(2023, 3, 1))
    on = base.model_copy(update={"rcept_no": "2", "rcept_dt": cutoff, "report_nm": "[기재정정]사업보고서 (2022.12)"})
    after = on.model_copy(update={"rcept_no": "3", "rcept_dt": cutoff + timedelta(days=1)})
    attach = on.model_copy(update={"rcept_no": "4", "report_nm": "[첨부정정]사업보고서 (2022.12)"})
    assert ed.select_as_of([base, on, after, attach], 2022, cutoff)[0].rcept_no == "2"
    assert ed.select_as_of([after], 2022, cutoff)[0] is None
    assert ed.select_as_of([attach], 2022, cutoff)[0] is None


def test_u2_cutoff_uses_rcept_dt_not_rcept_no():
    f = FilingMeta(rcept_no="20240821000001", corp_code=SAMBU, corp_name="x", report_nm="사업보고서 (2022.12)",
                   rcept_dt=date(2024, 8, 22))
    assert ed.select_as_of([f], 2022, date(2024, 8, 21))[0] is None


# ---- U3: 목록 캐시 --------------------------------------------------------
def test_u3_missing_universe_cache_stops_without_calls(tmp_path):
    paths = make_data(tmp_path, skip_cache=(SAMBU,))
    net = Net()
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and run.stopped.startswith("cache_miss") and net.requests == []
    with pytest.raises(ed.CacheMissError):
        ed.plan_dry_run(paths)


def test_u3_winia_list_params_and_only_list_call(tmp_path):
    paths = make_data(tmp_path)
    net = Net()
    run_once(tmp_path, paths, net)
    lists = [r for r in net.requests if r.url.path.endswith("list.json")]
    assert len(lists) == 1
    q = lists[0].url.params
    assert (q["corp_code"], q["bgn_de"], q["end_de"], q["pblntf_ty"]) == (WINIA, "20230101", "20250223", "A")


# ---- U4: 중복 접수번호와 캐시 ---------------------------------------------
def test_u4_each_rcept_once_manifest_and_selection(tmp_path):
    paths = make_data(tmp_path)
    net = Net()
    run, code = run_once(tmp_path, paths, net)
    assert code == 0
    assert sorted(net.docs()) == ["20230320000001", "20230321000001", "20230322000001", "20240821000001"]
    m = {r["rcept_no"]: r for r in jl(paths.manifest)}
    assert m["20230320000001"]["case_ids"] == ["winia_2023", "taeyoung_2023", "sambu_2025"]
    assert m["20230321000001"]["case_ids"] == ["winia_2023", "taeyoung_2023"]
    assert m["20240821000001"]["case_ids"] == ["sambu_2025"]
    assert m["20230322000001"]["stratum"] == "backtest"
    assert all(r["status"] == "OK" and r["toc_check"] == "MATCH" for r in m.values())
    sel = jl(paths.selection)
    assert len(sel) == 9 and all(r["status"] == "OK" and r["rcept_dt"] <= r["cutoff"] for r in sel)
    assert paths.rcept_list.read_text().split() == sorted(m)
    assert all((paths.docs_dir / f"{r}.json").exists() for r in m)


def test_u4_cached_zip_not_called(tmp_path):
    paths = make_data(tmp_path)
    z = cache_path(paths.cache_dir, "document", {"rcept_no": "20230320000001"}, ".zip")
    z.parent.mkdir(parents=True)
    z.write_bytes(_zip())
    net = Net()
    run, code = run_once(tmp_path, paths, net)
    assert code == 0 and "20230320000001" not in net.docs() and run.cc.calls == 4
    row = {r["rcept_no"]: r for r in jl(paths.manifest)}["20230320000001"]
    assert row["doc_from_cache"] and row["attempts"] == 0


def test_u4_not_found_rows(tmp_path):
    paths = make_data(tmp_path)
    net = Net(winia=[])
    run, code = run_once(tmp_path, paths, net)
    assert code == 0
    w = [r for r in jl(paths.selection) if r["corp_code"] == WINIA]
    assert [r["status"] for r in w] == ["NOT_FOUND"] * 3 and w[0]["rcept_no"] is None


# ---- U5: 기존 파일 보존 ----------------------------------------------------
def test_u5_existing_doc_not_overwritten(tmp_path):
    paths = make_data(tmp_path)
    paths.docs_dir.mkdir(parents=True)
    f = paths.docs_dir / "20230320000001.json"
    f.write_bytes(b"ORIGINAL")
    before = f.stat().st_mtime_ns
    run, code = run_once(tmp_path, paths, Net())
    assert code == 0 and f.read_bytes() == b"ORIGINAL" and f.stat().st_mtime_ns == before
    assert run.existing_docs_kept == ["20230320000001"]


# ---- U6: 상한과 재실행 누계 -----------------------------------------------
def test_u6_allowed_cap():
    assert ed.allowed_cap(0, 0) == 470
    assert ed.allowed_cap(100, 30) == 540
    assert ed.allowed_cap(17990, 0) == 18000


def test_u6_cumulative_across_reruns(tmp_path):
    paths = make_data(tmp_path)
    r1, c1 = run_once(tmp_path, paths, Net(), "a")
    assert c1 == 0 and r1.cc.calls == 5 and r1.run_record()["usage_matches_log"]
    assert ed.prior_calls(paths) == 5
    net = Net()
    r2, c2 = run_once(tmp_path, paths, net, "b")
    assert c2 == 0 and r2.cc.calls == 0 and net.requests == []
    assert r2.prior == 5 and r2.daily_limit == 5 + 470 - 5
    assert ed.prior_calls(paths) == 5
    assert all(r["attempts"] in (0, 1) and r["status"] == "OK" for r in jl(paths.manifest))


def test_u6_prior_counted_from_log_when_summary_lost(tmp_path):
    paths = make_data(tmp_path)
    run_once(tmp_path, paths, Net(), "a")
    paths.summary.unlink()
    assert ed.prior_calls(paths) == 5


def test_u6_limit_above_allowed_rejected(tmp_path):
    paths = make_data(tmp_path)
    net = Net()
    run, code = run_once(tmp_path, paths, net, limit=471)
    assert code == 2 and "daily_limit" in run.stopped and net.requests == []


def test_u6_budget_precheck_and_hard_limit(tmp_path, monkeypatch):
    paths = make_data(tmp_path)
    monkeypatch.setattr(ed, "BUDGET", 3)
    net = Net()
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and "precheck" in run.stopped and net.docs() == []
    # 재시도까지 상한 안: 원문이 계속 500이면 daily_limit에서 끊긴다
    monkeypatch.setattr(ed, "BUDGET", 7)
    net = Net(doc=lambda q: httpx.Response(500))
    run, code = run_once(tmp_path, paths, net, "b")
    assert code == 2 and ed.prior_calls(paths) <= 7 and ed.read_usage(paths.usage_path) <= 7


# ---- U7: 멈춤 조건 ---------------------------------------------------------
@pytest.mark.parametrize("status,kind", [("020", "RATE_LIMIT"), ("010", "AUTH")])
def test_u7_rate_limit_and_auth_stop_at_once(tmp_path, status, kind):
    paths = make_data(tmp_path)
    net = Net(doc=lambda q: httpx.Response(200, json={"status": status, "message": "x"}))
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and len(net.docs()) == 1
    rows = jl(paths.manifest)
    assert [r["status"] for r in rows].count("FAILED") == 1 and rows[0]["error_kind"] == kind
    assert {r["status"] for r in rows[1:]} == {"SKIPPED"} and paths.summary.exists()


def test_u7_three_consecutive_failures(tmp_path):
    paths = make_data(tmp_path, many(10))
    net = Net(doc=lambda q: httpx.Response(200, json={"status": "014", "message": "no file"}))
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and run.stopped == "consecutive_failures=3" and len(net.docs()) == 3
    sel = jl(paths.selection)
    assert {"FAILED", "SKIPPED"} <= {r["status"] for r in sel}


def test_u7_five_total_failures(tmp_path):
    paths = make_data(tmp_path, many(12))
    n = {"i": 0}

    def doc(q):
        n["i"] += 1
        return httpx.Response(200, json={"status": "014", "message": "no"}) if n["i"] % 2 else None

    net = Net(doc=doc)
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and run.stopped == "total_failures=5" and len(net.docs()) == 9


def test_u7_stop_on_rerun_keeps_done_rows_and_no_key_leak(tmp_path):
    paths = make_data(tmp_path)
    run_once(tmp_path, paths, Net(), "a")
    # 위니아 목록 캐시를 지우고 인증 오류로 멈춰도 끝낸 행은 OK로 남는다
    for f in (paths.cache_dir / "list").glob("*.json"):
        if not f.name.endswith(".meta.json") and WINIA in f.read_text(encoding="utf-8"):
            f.unlink()

    def deny(req):
        return httpx.Response(200, json={"status": "010", "message": "bad key"})

    run, code = run_once(tmp_path, paths, deny, "b")
    assert code == 2
    assert {r["status"] for r in jl(paths.manifest)} == {"OK"}
    for p in (tmp_path / "data").rglob("*"):
        if p.is_file() and p.suffix != ".zip":
            assert KEY not in p.read_text(encoding="utf-8", errors="ignore")
