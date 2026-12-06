"""T-52 수집 매니페스트 단위 테스트(02_features F-03 M2 확장 [T-52, R1]). DART·네트워크·.env 미사용."""
from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.ingest.dart.client import CallInfo, DartClient
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError
from kgraph.ingest.dart.manifest import (
    ENDPOINTS, build_manifest, classify_open_relations, load_manifest, write_manifest,
)
from kgraph.ingest.dart.ownership import (
    EP_INVESTMENT, EP_MAJOR, HolderRoleMap, ShareClassMap, collect_ownership,
)

CFG = Path(__file__).resolve().parents[2] / "config"
KEY = "SECRETKEY-t52-do-not-leak"
TSID = "stock_code_all@deadbeef"
YEAR = 2025


def sh_row(cc, rcept="20260315000001", nm="홍길동", rt="50.0"):
    return {"rcept_no": rcept, "corp_code": cc, "corp_name": "테스트", "nm": nm, "relate": "본인", "stock_knd": "보통주",
            "trmend_posesn_stock_co": "100", "trmend_posesn_stock_qota_rt": rt, "stlm_dt": "2025-12-31"}


def inv_row(cc, rcept="20260315000001", prm="투자대상(주)"):
    return {"rcept_no": rcept, "corp_code": cc, "corp_name": "테스트", "inv_prm": prm, "invstmnt_purps": "단순투자",
            "trmend_blce_qy": "10", "trmend_blce_qota_rt": "5.0", "trmend_blce_acntbk_amount": "1,000",
            "stlm_dt": "2025-12-31"}


class FakeClient:
    """plan: corp -> endpoint -> list(행) | "013" | "000empty" | Exception. last_call 을 DartClient 처럼 채운다."""

    def __init__(self, plan):
        self.plan = plan
        self.last_call = None
        self.calls = []

    def get_json(self, endpoint, params, use_cache=True):
        cc = params["corp_code"]
        self.calls.append((cc, endpoint))
        what = self.plan.get(cc, {}).get(endpoint, [])
        if isinstance(what, Exception):
            kind = getattr(what, "kind", "API")
            self.last_call = CallInfo(False, getattr(what, "n", 1), None, kind)
            raise what
        if what == "013":
            self.last_call = CallInfo(True, 0, "2026-12-02T02:00:00+00:00", None)
            return {"status": "013", "list": []}
        if what == "000empty":
            self.last_call = CallInfo(False, 1, "2026-12-02T02:00:00+00:00", None)
            return {"status": "000", "list": []}
        self.last_call = CallInfo(True, 0, "2026-12-02T02:00:00+00:00", None)
        return {"status": "000", "list": what}


def err(cls, kind, msg="x", n=1, status=None):
    e = cls(msg, status=status) if status else cls(msg)
    e.kind, e.n = kind, n
    return e


@pytest.fixture
def maps():
    return {"share_class_map": ShareClassMap.load(CFG / "share_class_map.yaml"),
            "holder_role_map": HolderRoleMap.load(CFG / "holder_role_map.yaml")}


def universe(*codes):
    return [{"entity_id": c, "stock_code": f"{i:06d}", "market": "KOSPI"} for i, c in enumerate(codes, 1)]


def rows_of(parts, uni, targets):
    return {(r.corp_code, r.endpoint): r
            for r in build_manifest(parts, uni, set(targets), YEAR, target_set_id=TSID)}


def run(tmp_path, plan, codes, maps, **kw):
    out = tmp_path / "out"
    client = kw.pop("client", None) or FakeClient(plan)
    rep = collect_ownership(client, codes, YEAR, out, **maps, **kw)
    return out / f"ownership_{YEAR}.parts", rep, client


# ---- 5개 상태 ---------------------------------------------------------------------------------
def test_five_statuses_and_invariants(tmp_path, maps):
    plan = {"C1": {EP_MAJOR: [sh_row("C1")], EP_INVESTMENT: [inv_row("C1")]},   # OK, OK
            "C2": {EP_MAJOR: "013"},                                           # EMPTY, SKIPPED
            "C3": {EP_MAJOR: err(DartApiError, "API", "boom", status="100")}}  # FAILED, FAILED(hyslr_failed)
    uni = universe("C1", "C2", "C3", "C4")                                      # C4 = T 밖 -> NOT_TARGET
    parts, rep, _ = run(tmp_path, plan, ["C1", "C2", "C3"], maps)
    rows = rows_of(parts, uni, ["C1", "C2", "C3"])
    assert len(rows) == 8
    st = {k: r.status for k, r in rows.items()}
    assert st[("C1", EP_MAJOR)] == "OK" and st[("C1", EP_INVESTMENT)] == "OK"
    assert st[("C2", EP_MAJOR)] == "EMPTY" and st[("C2", EP_INVESTMENT)] == "SKIPPED"
    assert rows[("C2", EP_INVESTMENT)].reason == "hyslr_013" and rows[("C2", EP_INVESTMENT)].attempts == 0
    assert rows[("C2", EP_MAJOR)].dart_status == "013"
    assert st[("C3", EP_MAJOR)] == "FAILED" and rows[("C3", EP_MAJOR)].error_kind == "API"
    assert st[("C3", EP_INVESTMENT)] == "FAILED" and rows[("C3", EP_INVESTMENT)].reason == "hyslr_failed"
    assert rows[("C3", EP_INVESTMENT)].error_kind == "API"
    assert st[("C4", EP_MAJOR)] == "NOT_TARGET" and rows[("C4", EP_INVESTMENT)].reason == "not_in_target_set"
    # 불변식: hyslr SKIPPED 0, 투자 SKIPPED 수 = 대상 중 최대주주 EMPTY 수, NOT_TARGET = (|U|-|T|) x 2
    assert not [k for k, v in st.items() if k[1] == EP_MAJOR and v == "SKIPPED"]
    assert sum(1 for k, v in st.items() if k[1] == EP_INVESTMENT and v == "SKIPPED") == \
        sum(1 for k, v in st.items() if k[1] == EP_MAJOR and v == "EMPTY")
    assert sum(1 for v in st.values() if v == "NOT_TARGET") == 2
    # relation_rows 합 = 최종 jsonl 줄 수가 아니라 (FAILED 회사 때문에 jsonl 은 없음) 성공 회사 합
    assert sum(r.relation_rows for r in rows.values()) == len((parts / "C1.jsonl").read_text("utf-8").splitlines())


def test_000_with_empty_list_is_empty_and_keeps_dart_status(tmp_path, maps):
    parts, _, _ = run(tmp_path, {"C1": {EP_MAJOR: "000empty"}}, ["C1"], maps)
    r = rows_of(parts, universe("C1"), ["C1"])
    assert r[("C1", EP_MAJOR)].status == "EMPTY" and r[("C1", EP_MAJOR)].dart_status == "000"
    assert r[("C1", EP_INVESTMENT)].status == "SKIPPED"


def test_two_rcept_nos_sorted_unique(tmp_path, maps):
    sh = [sh_row("C1", "20260401000002"), sh_row("C1", "20260315000001", nm="김철수"), sh_row("C1", "20260401000002", nm="이영희")]
    parts, _, _ = run(tmp_path, {"C1": {EP_MAJOR: sh, EP_INVESTMENT: [inv_row("C1")]}}, ["C1"], maps)
    r = rows_of(parts, universe("C1"), ["C1"])[("C1", EP_MAJOR)]
    assert r.rcept_nos == ["20260315000001", "20260401000002"] and r.source_rows == 3 and r.relation_rows == 3


def test_ok_with_zero_relation_rows(tmp_path, maps):
    """합계·'-' 행만 제출: 응답 list 는 있고(OK) RawRelation 은 0."""
    sh = [sh_row("C1")]
    inv = [inv_row("C1", prm="-"), inv_row("C1", prm="합계")]
    parts, _, _ = run(tmp_path, {"C1": {EP_MAJOR: sh, EP_INVESTMENT: inv}}, ["C1"], maps)
    r = rows_of(parts, universe("C1"), ["C1"])[("C1", EP_INVESTMENT)]
    assert r.status == "OK" and r.relation_rows == 0 and r.source_rows == 2
    assert r.skipped_rows == {"empty_name": 1, "total_row": 1}


def test_called_at_kst_and_from_cache(tmp_path, maps):
    parts, _, _ = run(tmp_path, {"C1": {EP_MAJOR: [sh_row("C1")], EP_INVESTMENT: [inv_row("C1")]}}, ["C1"], maps)
    r = rows_of(parts, universe("C1"), ["C1"])[("C1", EP_MAJOR)]
    assert r.from_cache is True and r.attempts == 0
    assert r.called_at.isoformat() == "2026-12-02T11:00:00+09:00"
    line = json.loads(r.model_dump_json())
    assert line["called_at"].endswith("+09:00") and line["manifest_version"] == "1" and line["target_set_id"] == TSID


# ---- FAILED 6종 ------------------------------------------------------------------------------
@pytest.mark.parametrize("kind,exc", [
    ("RATE_LIMIT", err(DartRateLimitError, "RATE_LIMIT", "020", status="020")),
    ("DAILY_CAP", err(DartRateLimitError, "DAILY_CAP", "daily limit", status="020")),
    ("AUTH", err(DartAuthError, "AUTH", "010", status="010")),
    ("API", err(DartApiError, "API", "bad", status="100")),
    ("NETWORK", err(DartApiError, "NETWORK", "failed after 3 retries", n=4)),
    ("CACHE_MISS", err(DartApiError, "CACHE_MISS", "cache miss", n=0)),
])
def test_failed_error_kinds(tmp_path, maps, kind, exc):
    plan = {"C1": {EP_MAJOR: exc}}
    out = tmp_path / "out"
    try:
        collect_ownership(FakeClient(plan), ["C1"], YEAR, out, **maps)
    except DartAuthError:
        pass
    r = rows_of(out / f"ownership_{YEAR}.parts", universe("C1"), ["C1"])
    for ep in ENDPOINTS:
        assert r[("C1", ep)].status == "FAILED" and r[("C1", ep)].error_kind == kind
        assert r[("C1", ep)].reason in (kind, "hyslr_failed")
    # 한도·인증 중단은 미처리 행(attempts=0), 그 밖 실패는 실제 요청 수
    assert r[("C1", EP_MAJOR)].attempts == (0 if kind in ("RATE_LIMIT", "DAILY_CAP", "AUTH") else exc.n)


def test_interrupted_company_not_processed_rows_are_failed_with_cause(tmp_path, maps):
    plan = {"C2": {EP_MAJOR: err(DartRateLimitError, "DAILY_CAP", "daily limit", status="020")},
            "C1": {EP_MAJOR: [sh_row("C1")], EP_INVESTMENT: [inv_row("C1")]}}
    parts, rep, _ = run(tmp_path, plan, ["C1", "C2", "C3"], maps)
    assert rep["interrupted"] and rep["pending"] == 2
    r = rows_of(parts, universe("C1", "C2", "C3"), ["C1", "C2", "C3"])
    assert len(r) == 6                                                      # 행 수 불변식 유지
    assert r[("C3", EP_MAJOR)].status == "FAILED" and r[("C3", EP_MAJOR)].error_kind == "DAILY_CAP"
    assert r[("C3", EP_MAJOR)].attempts == 0


def test_resume_updates_failed_and_accumulates_attempts(tmp_path, maps):
    out = tmp_path / "out"
    plan1 = {"C1": {EP_MAJOR: [sh_row("C1")], EP_INVESTMENT: err(DartApiError, "NETWORK", "failed after 3 retries", n=4)}}
    c1 = FakeClient(plan1)
    collect_ownership(c1, ["C1"], YEAR, out, **maps)
    parts = out / f"ownership_{YEAR}.parts"
    r1 = rows_of(parts, universe("C1"), ["C1"])
    assert r1[("C1", EP_INVESTMENT)].status == "FAILED" and r1[("C1", EP_INVESTMENT)].attempts == 4
    assert r1[("C1", EP_MAJOR)].status == "OK"
    # 재개: 성공(네트워크 2회 요청으로 응답을 받았다고 가정)
    class Second(FakeClient):
        def get_json(self, endpoint, params, use_cache=True):
            d = super().get_json(endpoint, params)
            self.last_call = CallInfo(False, 2, "2026-12-03T00:00:00+00:00", None)
            return d
    c2 = Second({"C1": {EP_MAJOR: [sh_row("C1")], EP_INVESTMENT: [inv_row("C1")]}})
    collect_ownership(c2, ["C1"], YEAR, out, **maps)
    r2 = rows_of(parts, universe("C1"), ["C1"])
    assert r2[("C1", EP_INVESTMENT)].status == "OK" and r2[("C1", EP_INVESTMENT)].attempts == 4 + 2
    assert r2[("C1", EP_INVESTMENT)].error_kind is None
    assert r2[("C1", EP_MAJOR)].attempts == 0 + 2                            # 첫 실행 0 + 재개 2


def test_error_message_has_no_key(tmp_path, maps):
    e = err(DartApiError, "API", f"x?crtfc_key={KEY}&corp_code=1 bad")
    parts, _, _ = run(tmp_path, {"C1": {EP_MAJOR: e}}, ["C1"], maps)
    text = (parts / "C1.meta.json").read_text("utf-8")
    assert KEY not in text
    r = rows_of(parts, universe("C1"), ["C1"])[("C1", EP_MAJOR)]
    assert KEY not in r.model_dump_json() and "crtfc_key=***" in r.error_message


# ---- 실제 DartClient(모의 transport) last_call --------------------------------------------------
def _client(tmp_path, handler, **kw):
    s = Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")
    return DartClient(s, tmp_path / "raw", min_interval_s=0, sleep=lambda _s: None,
                      transport=httpx.MockTransport(handler), usage_path=tmp_path / "usage.json", **kw)


def test_dartclient_last_call_network_cache_and_kinds(tmp_path):
    body = json.dumps({"status": "000", "list": [sh_row("C1")]})
    calls = {"n": 0}

    def ok(request):
        calls["n"] += 1
        return httpx.Response(200, text=body)
    c = _client(tmp_path, ok)
    c.get_json("hyslrSttus", {"corp_code": "C1", "bsns_year": 2025, "reprt_code": "11011"})
    assert c.last_call.from_cache is False and c.last_call.attempts == 1 and c.last_call.requested_at
    c.get_json("hyslrSttus", {"corp_code": "C1", "bsns_year": 2025, "reprt_code": "11011"})
    assert c.last_call.from_cache is True and c.last_call.attempts == 0 and c.last_call.requested_at
    assert calls["n"] == 1
    # NETWORK: 5xx 재시도 소진 -> 요청 4회
    c2 = _client(tmp_path / "n", lambda r: httpx.Response(503))
    with pytest.raises(DartApiError):
        c2.get_json("hyslrSttus", {"corp_code": "C9", "bsns_year": 2025, "reprt_code": "11011"})
    assert c2.last_call.error_kind == "NETWORK" and c2.last_call.attempts == 4
    # API / AUTH / RATE_LIMIT(020)
    for status, kind, exc in (("100", "API", DartApiError), ("010", "AUTH", DartAuthError), ("020", "RATE_LIMIT", DartRateLimitError)):
        cc = _client(tmp_path / status, lambda r, s=status: httpx.Response(200, json={"status": s, "message": "m"}))
        with pytest.raises(exc):
            cc.get_json("hyslrSttus", {"corp_code": "C9", "bsns_year": 2025, "reprt_code": "11011"})
        assert cc.last_call.error_kind == kind and cc.last_call.attempts == 1
    # DAILY_CAP: 설정 상한 도달(요청 0회)
    (tmp_path / "cap").mkdir()
    cap = _client(tmp_path / "cap", ok, daily_limit=0)
    with pytest.raises(DartRateLimitError):
        cap.get_json("hyslrSttus", {"corp_code": "C9", "bsns_year": 2025, "reprt_code": "11011"})
    assert cap.last_call.error_kind == "DAILY_CAP" and cap.last_call.attempts == 0


# ---- 요약·정렬 --------------------------------------------------------------------------------
def test_write_manifest_sorted_and_summary(tmp_path, maps):
    plan = {"C1": {EP_MAJOR: [sh_row("C1")], EP_INVESTMENT: [inv_row("C1")]}, "C2": {EP_MAJOR: "013"}}
    parts, _, _ = run(tmp_path, plan, ["C1", "C2"], maps)
    rows = build_manifest(parts, universe("C2", "C1", "C0"), {"C1", "C2"}, YEAR, target_set_id=TSID)
    mpath, spath = write_manifest(rows, tmp_path / "m", YEAR, {"target_set_id": TSID, "universe_size": 3, "target_size": 2})
    lines = load_manifest(mpath)
    assert [(x["corp_code"], x["endpoint"]) for x in lines] == sorted((x["corp_code"], x["endpoint"]) for x in lines)
    assert len({(x["corp_code"], x["endpoint"]) for x in lines}) == len(lines) == 6
    s = json.loads(spath.read_text("utf-8"))
    assert s["status_by_endpoint"][EP_MAJOR] == {"OK": 1, "EMPTY": 1, "NOT_TARGET": 1, "SKIPPED": 0, "FAILED": 0}
    assert s["status_by_endpoint"][EP_INVESTMENT]["SKIPPED"] == 1 and s["partial"] is False and s["interrupted"] is False
    assert s["target_set_id"] == TSID and s["cache_hits"] == 3


# ---- 원인 분류 --------------------------------------------------------------------------------
def _w(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def _mrow(cc, ep, status, rel=0, cls="Y"):
    return {"corp_code": cc, "endpoint": ep, "status": status, "relation_rows": rel, "corp_cls": cls, "reason": None}


def test_classify_open_relations_A_to_F(tmp_path):
    ev, rl = [], []

    def add(filer, ep, year, rcept, basis, n=1):
        eid = f"ev:{filer}{ep[:3]}{year}{rcept}"
        ev.append({"evidence_id": eid, "filer_id": filer, "api_endpoint": ep, "rcept_no": rcept, "bsns_year": year})
        for i in range(n):
            rl.append({"relation_id": f"r{len(rl)}", "rel_type": "HOLDS_SHARES", "basis_date": basis, "evidence_ids": [eid]})
    # FY2022 열린 관계: 분류 A~F 회사 각 1개(hyslr)
    for cc in ("CA", "CB", "CC", "CD", "CE", "CF"):
        add(cc, EP_MAJOR, 2022, "20230301000001", "2022-12-31", n=2)
    add("CG", EP_MAJOR, 2022, "20230301000009", "2022-12-31")      # FY2025 근거로 닫힘 -> 열린 관계 아님
    add("CG", EP_MAJOR, 2025, "20260301000009", "2025-12-31")
    add("CE", EP_INVESTMENT, 2025, "20260301000005", "2025-12-31")   # CE: 투자 쪽만 FY2025 근거 -> hyslr 는 여전히 열림
    m22 = tmp_path / "m22.jsonl"
    m25 = tmp_path / "m25.jsonl"
    _w(m22, [])
    _w(m25, [_mrow("CA", EP_MAJOR, "NOT_TARGET", cls="E"), _mrow("CB", EP_MAJOR, "SKIPPED"),
             _mrow("CC", EP_MAJOR, "FAILED"), _mrow("CD", EP_MAJOR, "OK", 0),
             _mrow("CE", EP_MAJOR, "OK", 3), _mrow("CG", EP_MAJOR, "OK", 1)])   # CF: 행 없음
    _w(tmp_path / "rel.jsonl", rl)
    _w(tmp_path / "ev.jsonl", ev)
    rep = classify_open_relations([tmp_path / "rel.jsonl"], [tmp_path / "ev.jsonl"], {2022: m22, 2025: m25}, 2022)
    assert rep["compare_year"] == 2025 and rep["open_relations"] == 12 and rep["open_companies"] == 6
    got = {k: (v["scopes"], v["relations"]) for k, v in rep["classes"].items()}
    assert got == {"A": (1, 2), "B": (1, 2), "C": (1, 2), "D": (1, 2), "E": (1, 2), "F": (1, 2)}
    assert rep["cross_table"]["A"][EP_MAJOR]["relations"] == 2
    # FY2025 근거 없는 회사 = CE(투자 근거 있음)·CG(열린 관계 없음) 제외 -> CA,CB,CC,CD,CF
    ne = rep["no_compare_evidence"]
    assert ne["companies"] == 5 and ne["open_relations"] == 10
    assert any("hyslr=NOT_TARGET" in k for k in ne["by_status_combo"])
    assert any(r["item"].startswith("열린") and r["gpt_d150"] == 7534 and not r["match"] for r in rep["gpt_comparison"])
    assert [c["corp_code"] for c in rep["companies"]] == sorted(c["corp_code"] for c in rep["companies"])


def test_classify_uses_next_larger_year(tmp_path):
    m = tmp_path / "m.jsonl"
    _w(m, [])
    with pytest.raises(ValueError):
        classify_open_relations([], [], {2022: m}, 2022)
