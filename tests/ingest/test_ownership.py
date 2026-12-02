"""F-03 지분 수집 단위 테스트. DartClient 는 모킹, 실제 DART·.env 미사용."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from kgraph.common.io import read_jsonl
from kgraph.ingest.dart import ownership as ow
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError
from kgraph.ingest.dart.ownership import (
    HolderRoleMap, OwnershipTally, RawRelation, ShareClassMap, collect_ownership, fetch_investments,
    fetch_major_shareholders, parse_number, to_raw_relations,
)

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "dart"
CFG = Path(__file__).resolve().parents[2] / "config"
CORP = "00999001"


def load(ep: str, name: str) -> dict:
    return json.loads((FIX / ep / name).read_text(encoding="utf-8"))


class FakeClient:
    """DartClient.get_json 모킹. 013 은 실제 클라이언트처럼 {"status":"013","list":[]}."""

    def __init__(self, plan: dict | None = None):
        self.plan = plan or {}   # corp_code -> {endpoint: "ok"|"013"|Exception}
        self.calls: list[tuple[str, str]] = []

    def get_json(self, endpoint, params, use_cache=True):
        cc = params["corp_code"]
        self.calls.append((cc, endpoint))
        what = self.plan.get(cc, {}).get(endpoint, "ok")
        if isinstance(what, Exception):
            raise what
        if what == "013":
            return {"status": "013", "list": []}
        data = load(endpoint, "ok_000.json")
        for r in data["list"]:
            r["corp_code"] = cc
        return data


@pytest.fixture
def maps():
    return ShareClassMap.load(CFG / "share_class_map.yaml"), HolderRoleMap.load(CFG / "holder_role_map.yaml")


def inv_rels(maps, tally=None):
    rows = load("otrCprInvstmntSttus", "ok_000.json")["list"]
    return list(to_raw_relations(rows, "investment", CORP, 2025, share_class_map=maps[0], holder_role_map=maps[1],
                                 tally=tally))


def sh_rels(maps, tally=None):
    rows = load("hyslrSttus", "ok_000.json")["list"]
    return list(to_raw_relations(rows, "major_shareholder", CORP, 2025, share_class_map=maps[0],
                                 holder_role_map=maps[1], tally=tally))


# ---- 숫자 ----
@pytest.mark.parametrize("raw,exp", [("1,234", 1234.0), ("-", None), ("", None), (None, None), ("60.00", 60.0),
                                     ("(1,234)", -1234.0), ("abc", None), ("0.00", 0.0)])
def test_parse_number(raw, exp):
    assert parse_number(raw) == exp


# ---- 타법인출자현황 ----
def test_investment_numbers_missing_and_total_row(maps):
    t = OwnershipTally()
    rels = inv_rels(maps, t)
    names = [r.dst_ref.name_raw for r in rels]
    assert "합 계" not in names and len(rels) == 5          # 합계 행 제외
    assert t.skipped["total_row"] == 1
    first = rels[0]
    assert first.props["shares"] == 1_200_000
    assert first.props["share_ratio"] == 60.0
    assert first.props["book_value_krw"] == 12_345_678_900
    assert first.props["acquisition_purpose"] == "경영참여"
    missing = rels[2]                                        # "-" 결측
    assert missing.props["shares"] is None and missing.props["share_ratio"] is None
    assert missing.props["book_value_krw"] is None


def test_investment_direction_dates_and_no_share_keys(maps):
    r = inv_rels(maps)[0]
    assert r.rel_type == "HOLDS_SHARES"
    assert r.src_ref.corp_code == CORP and r.dst_ref.corp_code is None
    assert r.dst_ref.name_raw == "가상부품(주)"
    assert r.disclosed_at == date(2026, 3, 10)               # rcept_no 앞 8자리
    assert r.basis_date == date(2025, 12, 31)
    for k in ("share_class", "holder_role", "holder_relation_raw"):
        assert k not in r.props


def test_evidence_per_report_api_unit(maps):
    rels = inv_rels(maps)
    assert len({r.evidence.evidence_id for r in rels}) == 1   # 같은 보고서 행들이 공유
    ev = rels[0].evidence
    assert ev.source_type == "DART_API" and ev.api_endpoint == "otrCprInvstmntSttus"
    assert ev.rcept_no == "20260310000123" and ev.filer_id == CORP     # filer = src(출자자)
    assert ev.doc_locator is None and ev.snippet is None
    assert ev.rcept_dt == date(2026, 3, 10) and ev.bsns_year == 2025
    assert ev.url.endswith("rcpNo=20260310000123")


def test_u06_duplicate_investee_counted(maps):
    t = OwnershipTally()
    inv_rels(maps, t)
    assert t.dup_investee["reports"] == 1 and t.dup_investee["extra_rows"] == 1
    assert t.dup_investee["examples"][0]["name"] == "가상부품(주)"


# ---- 최대주주현황 ----
def test_major_shareholder_total_rows_excluded(maps):
    rels = sh_rels(maps)
    assert len(rels) == 6 and all(r.src_ref.name_raw != "계" for r in rels)


def test_major_shareholder_required_props_and_evidence(maps):
    for r in sh_rels(maps):
        assert r.props["share_class"] in ("COMMON", "PREFERRED", "OTHER")
        assert r.props["holder_role"] in ("LARGEST_SHAREHOLDER", "RELATED_PARTY")
        assert "holder_relation_raw" in r.props
        assert r.evidence.rcept_no and r.evidence.filer_id == CORP     # filer = dst(피출자 회사)
        assert r.evidence.api_endpoint == "hyslrSttus"
        assert r.dst_ref.corp_code == CORP and r.src_ref.corp_code is None


def test_common_and_preferred_kept_as_two_rows(maps):
    rels = [r for r in sh_rels(maps) if r.src_ref.name_raw == "김가상"]
    assert len(rels) == 2
    assert {r.props["share_class"] for r in rels} == {"COMMON", "PREFERRED"}
    assert {r.props["shares"] for r in rels} == {10_000_000, 500_000}
    assert all(r.props["holder_role"] == "LARGEST_SHAREHOLDER" and r.props["holder_relation_raw"] == "본인"
               for r in rels)
    assert len({r.evidence.evidence_id for r in rels}) == 1   # 근거 공유 -> relation_id 는 share_class 로 구분(CR-02)


def test_roles_classes_and_kind_hint(maps):
    by = {(r.src_ref.name_raw, r.props["share_class"]): r for r in sh_rels(maps)}
    assert by[("김친척", "COMMON")].props["holder_role"] == "RELATED_PARTY"
    assert by[("이임원", "COMMON")].props["share_class"] == "COMMON"      # 의결권 있는 주식
    assert by[("박기타", "OTHER")].props["holder_relation_raw"] == "기타관계"
    assert by[("가상재단", "COMMON")].src_ref.kind_hint == "ORG"
    assert by[("김가상", "COMMON")].src_ref.kind_hint == "PERSON"
    assert by[("가상재단", "COMMON")].props["shares"] is None            # "-"


def test_frequency_and_unmapped(maps):
    t = OwnershipTally()
    sh_rels(maps, t)
    assert t.stock_knd["보통주"]["count"] == 3 and t.stock_knd["우선주"]["count"] == 1
    assert t.relate["본인"]["count"] == 2
    assert t.unmapped("relate") == ["기타관계"]
    assert t.unmapped("stock_knd") == []          # 확정 맵(부록 A)은 기타주식을 exact 명시


def test_share_class_map_edge_cases(maps):
    sc = maps[0]
    assert sc.classify(" 보통 주 ") == ("COMMON", True)
    assert sc.classify("우선주(전환)") == ("PREFERRED", True)
    assert sc.classify("신종") == ("OTHER", False)
    assert sc.classify(None) == ("OTHER", False)


def test_yaml_loads_from_env_config_dir(tmp_path, monkeypatch):
    (tmp_path / "share_class_map.yaml").write_text("exact: {'A주': PREFERRED}\ndefault: OTHER\n", encoding="utf-8")
    monkeypatch.setenv(ow.CONFIG_DIR_ENV, str(tmp_path))
    assert ShareClassMap.load().classify("A주") == ("PREFERRED", True)


def test_row_without_rcept_no_skipped(maps):
    t = OwnershipTally()
    out = list(to_raw_relations([{"nm": "홍길동", "relate": "본인", "stock_knd": "보통주"}], "major_shareholder",
                                CORP, 2025, share_class_map=maps[0], holder_role_map=maps[1], tally=t))
    assert out == [] and t.skipped["no_valid_rcept_no"] == 1


def test_basis_date_fallback_when_no_stlm_dt(maps):
    rows = [dict(load("hyslrSttus", "ok_000.json")["list"][0], stlm_dt=None)]
    r = next(to_raw_relations(rows, "major_shareholder", CORP, 2025, share_class_map=maps[0], holder_role_map=maps[1]))
    assert r.basis_date == date(2025, 12, 31)


def test_raw_relation_jsonl_roundtrip(maps):
    r = sh_rels(maps)[0]
    assert RawRelation.model_validate_json(r.model_dump_json()) == r


def test_fetchers_use_endpoints_and_013_is_empty():
    c = FakeClient({"X": {"otrCprInvstmntSttus": "013"}})
    assert fetch_investments(c, "X", 2025) == []
    assert len(fetch_major_shareholders(c, "X", 2025)) == 8
    assert c.calls == [("X", "otrCprInvstmntSttus"), ("X", "hyslrSttus")]


# ---- 수집 실행·재개·리포트 ----
def test_collect_report_counts_and_output(tmp_path, maps):
    c = FakeClient({"C2": {"otrCprInvstmntSttus": "013", "hyslrSttus": "013"},
                    "C3": {"otrCprInvstmntSttus": DartApiError("boom", status="800")}})
    rep = collect_ownership(c, ["C3", "C1", "C2"], 2025, tmp_path, share_class_map=maps[0], holder_role_map=maps[1])
    assert (rep["targets"], rep["data_returned"], rep["no_data_013"], rep["errors"], rep["pending"]) == (3, 1, 1, 1, 0)
    assert rep["error_samples"][0]["corp_code"] == "C3"
    assert rep["unmapped_relate"] == ["기타관계"]
    out = list(read_jsonl(tmp_path / "ownership_2025.jsonl", RawRelation))
    assert len(out) == 11 and {r.evidence.filer_id for r in out} == {"C1"}
    md = (tmp_path / "ownership_2025.report.md").read_text(encoding="utf-8")
    assert "대상 회사 수: 3" in md and "013(데이터 없음) 회사 수: 1" in md and "stock_knd 빈도표" in md
    assert json.loads((tmp_path / "ownership_2025.report.json").read_text(encoding="utf-8"))["errors"] == 1


def test_resume_after_rate_limit(tmp_path, maps):
    limit = DartRateLimitError("daily limit", status="020")
    c1 = FakeClient({"C3": {"otrCprInvstmntSttus": limit}})
    kw = dict(share_class_map=maps[0], holder_role_map=maps[1])
    rep = collect_ownership(c1, ["C1", "C2", "C3", "C4"], 2025, tmp_path, **kw)
    assert rep["interrupted"] and rep["pending"] == 2 and rep["data_returned"] == 2
    assert not (tmp_path / "ownership_2025.jsonl").exists()           # 미완료면 최종 파일 없음
    assert ("C4", "hyslrSttus") not in c1.calls

    c2 = FakeClient()
    rep2 = collect_ownership(c2, ["C1", "C2", "C3", "C4"], 2025, tmp_path, **kw)
    assert {cc for cc, _ in c2.calls} == {"C3", "C4"}                 # 완료분 재호출 없음
    assert not rep2["interrupted"] and rep2["data_returned"] == 4 and rep2["pending"] == 0
    out = list(read_jsonl(tmp_path / "ownership_2025.jsonl", RawRelation))
    assert len(out) == 44
    # 재개 결과 == 한 번에 끝낸 결과 (결정론)
    other = tmp_path / "once"
    collect_ownership(FakeClient(), ["C1", "C2", "C3", "C4"], 2025, other, **kw)
    assert (other / "ownership_2025.jsonl").read_bytes() == (tmp_path / "ownership_2025.jsonl").read_bytes()


def test_errors_retried_on_resume_and_restart_clears(tmp_path, maps):
    kw = dict(share_class_map=maps[0], holder_role_map=maps[1])
    collect_ownership(FakeClient({"C1": {"hyslrSttus": DartApiError("x")}}), ["C1"], 2025, tmp_path, **kw)
    c = FakeClient()
    rep = collect_ownership(c, ["C1"], 2025, tmp_path, **kw)
    assert rep["errors"] == 0 and rep["data_returned"] == 1 and c.calls
    c2 = FakeClient()
    collect_ownership(c2, ["C1"], 2025, tmp_path, restart=True, **kw)
    assert c2.calls                                                   # --restart 는 다시 호출


def test_auth_error_propagates_but_report_written(tmp_path, maps):
    c = FakeClient({"C1": {"otrCprInvstmntSttus": DartAuthError("bad key", status="010")}})
    with pytest.raises(DartAuthError):
        collect_ownership(c, ["C1"], 2025, tmp_path, share_class_map=maps[0], holder_role_map=maps[1])
    rep = json.loads((tmp_path / "ownership_2025.report.json").read_text(encoding="utf-8"))
    assert rep["pending"] == 1 and "fatal_error" in rep


def test_acquisition_purpose_dash_is_none(maps):
    rows = [dict(load("otrCprInvstmntSttus", "ok_000.json")["list"][0], invstmnt_purps=" - ")]
    r = next(to_raw_relations(rows, "investment", CORP, 2025, share_class_map=maps[0], holder_role_map=maps[1]))
    assert r.props["acquisition_purpose"] is None


def test_placeholder_dash_row_skipped(maps):
    rows = [dict(load("otrCprInvstmntSttus", "ok_000.json")["list"][0], inv_prm="-")]
    t = OwnershipTally()
    assert list(to_raw_relations(rows, "investment", CORP, 2025, tally=t, share_class_map=maps[0],
                                 holder_role_map=maps[1])) == [] and t.skipped["empty_name"] == 1


def test_skips_investment_call_when_major_shareholder_013(tmp_path, maps):
    c = FakeClient({"C2": {"hyslrSttus": "013"}})
    rep = collect_ownership(c, ["C2"], 2025, tmp_path, share_class_map=maps[0], holder_role_map=maps[1])
    assert c.calls == [("C2", "hyslrSttus")] and rep["no_data_013"] == 1


@pytest.mark.parametrize("name,hint", [("학교법인 명지학원", "ORG"), ("(학)포항공과대학교", "ORG"), ("호성센터", "ORG"),
                                       ("한진칼 사내근로복지기금", "ORG"), ("김중건", "PERSON"), ("Eugene M. Ohr", None)])
def test_kind_hint_t16_samples(name, hint):
    assert ow.guess_kind_hint(name) == hint


def test_report_lists_largest_and_out_of_window(tmp_path, maps):
    c = FakeClient()
    orig = c.get_json

    def patched(endpoint, params, use_cache=True):
        data = orig(endpoint, params, use_cache)
        if params["corp_code"] == "C2":           # 정기 기간 밖 접수(정정본 추정) + 최대주주 없음
            for r in data["list"]:
                r["rcept_no"] = "20260915000001"
                if endpoint == "hyslrSttus" and r.get("relate") in ("본인", "최대주주"):
                    r["relate"] = "특수관계인"
        return data
    c.get_json = patched
    hr_nofb = HolderRoleMap.load(CFG / "holder_role_map.yaml")
    hr_nofb.fallback_first_row = False      # D-80 fallback 은 test_ownership_d80 에서 따로 검증
    rep = collect_ownership(c, ["C1", "C2"], 2025, tmp_path, share_class_map=maps[0], holder_role_map=hr_nofb)
    assert rep["largest_count_distribution"] == {"1": 1, "0": 1}
    assert rep["reports_without_largest"] == [{"corp_code": "C2", "rcept_no": "20260915000001"}]
    assert rep["reports_total"] == 4 and rep["out_of_window_count"] == 2 and rep["out_of_window_corps"] == 1
    assert {o["api"] for o in rep["out_of_window_reports"]} == {"otrCprInvstmntSttus", "hyslrSttus"}
    md = (tmp_path / "ownership_2025.report.md").read_text(encoding="utf-8")
    assert "최대주주 0명 보고서" in md and "정기 제출 기간 밖" in md


def test_final_config_maps_match_appendix_samples():
    sc, hr = ShareClassMap.load(), HolderRoleMap.load()          # 기본 config/ (부록 A·B)
    assert not sc.provisional and not hr.provisional
    nl = chr(10)
    for raw, exp in [("보통주", "COMMON"), ("보통주식", "COMMON"), ("보통주 (의결권있는주식)", "COMMON"),
                     ("의결권있는" + nl + " 주식", "COMMON"), ("의결권없는" + nl + "주식", "OTHER"),
                     ("의결권 없는 주식", "OTHER"), ("4우선주(신형우선주)", "PREFERRED"),
                     ("종류주식(우선주)", "PREFERRED"), ("종류주식", "OTHER"), ("기타주식", "OTHER")]:
        assert sc.classify(raw) == (exp, True), raw
    for raw, exp in [("본인", "LARGEST_SHAREHOLDER"), ("최대주주", "LARGEST_SHAREHOLDER"),
                     ("최대주주" + nl + "본인", "LARGEST_SHAREHOLDER"), ("최대주주의 본인", "LARGEST_SHAREHOLDER"),
                     ("최대주주의 최대주주", "RELATED_PARTY"), ("특수" + nl + "관계인", "RELATED_PARTY"),
                     ("-", "RELATED_PARTY")]:
        assert hr.classify(raw) == (exp, True), raw
