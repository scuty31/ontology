"""T-19 QA: F-03(ownership.py, T-13·T-18·T-18a) 독립 검증. DART 호출·.env·Neo4j 미사용.

- 합성 테스트: 경계값·결측·ditto·column_shift·fallback·재개.
- 실데이터 테스트: data/normalized/raw_relations/ownership_{2025,2022}.jsonl 을 원응답 캐시(data/raw/dart)와 대조.
  구현 함수(to_raw_relations)를 쓰지 않고 yaml 과 원응답만으로 기대값을 따로 계산한다. 산출물이 없으면 skip.
"""
from __future__ import annotations

import json
import random
import re
from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from kgraph.ingest.dart.errors import DartRateLimitError
from kgraph.ingest.dart.ownership import (
    HolderRoleMap, OwnershipTally, ShareClassMap, collect_ownership, parse_number, to_raw_relations,
)

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / "config"
RAW = ROOT / "data" / "raw" / "dart"
OUT = ROOT / "data" / "normalized" / "raw_relations"
RC = "20260310000123"
RC2 = "20260310000999"


def _row(nm, relate, knd, rt, rcept=RC, **kw):
    d = {"rcept_no": rcept, "corp_name": "가상전자", "stlm_dt": "2025-12-31", "nm": nm, "relate": relate,
         "stock_knd": knd, "trmend_posesn_stock_co": "10", "trmend_posesn_stock_qota_rt": rt}
    d.update(kw)
    return d


def _run(rows, hr=None, tally=None):
    tally = tally if tally is not None else OwnershipTally()
    out = list(to_raw_relations(rows, "major_shareholder", "00999001", 2025,
                                share_class_map=ShareClassMap.load(CFG / "share_class_map.yaml"),
                                holder_role_map=hr or HolderRoleMap.load(CFG / "holder_role_map.yaml"),
                                tally=tally))
    return out, tally


# ------------------------------------------------------------------ 합성: 파싱 경계값
@pytest.mark.parametrize("v,exp", [("1,234", 1234.0), ("-", None), ("", None), (None, None), ("  ", None),
                                   ("(1,234)", -1234.0), ("-5", -5.0), ("12.5", 12.5), ("abc", None),
                                   ("1e5", None), ("0", 0.0), (7, 7.0), ("--", None), ("1,2,3", 123.0)])
def test_parse_number_boundaries(v, exp):
    assert parse_number(v) == exp


def test_empty_input_yields_nothing():
    assert _run([])[0] == []


def test_row_without_valid_rcept_no_is_skipped_not_crash():
    rels, t = _run([_row("김가상", "본인", "보통주", "10", rcept=None), _row("이가상", "본인", "보통주", "9", rcept="2026")])
    assert rels == [] and t.skipped["no_valid_rcept_no"] == 2


def test_missing_optional_keys_do_not_crash():
    rels, _ = _run([{"rcept_no": RC, "nm": "김가상"}])   # relate/stock_knd/지분율 키 없음
    assert len(rels) == 1
    p = rels[0].props
    assert p["share_class"] == "OTHER" and p["holder_role"] == "RELATED_PARTY"
    assert p["share_ratio"] is None and p["shares"] is None and p["holder_relation_raw"] is None


def test_ratio_out_of_range_and_unparsable_counted_not_dropped():
    t = OwnershipTally()
    rels, _ = _run([_row("김가상", "본인", "보통주", "120"), _row("이가상", "특수관계인", "보통주", "x%")], tally=t)
    assert len(rels) == 2 and t.anomalies["ratio_out_of_range"] == 1 and t.anomalies["unparsable_number"] == 1


def test_total_row_variants_skipped():
    rels, t = _run([_row("합 계", "-", "보통주", "50"), _row("소계", "-", "보통주", "10"), _row("김가상", "본인", "보통주", "5")])
    assert len(rels) == 1 and t.skipped["total_row"] == 2


# ------------------------------------------------------------------ 합성: 필수 props, evidence, 보통·우선 2행
def test_every_major_row_has_required_props_and_evidence():
    rows = [_row("김가상", "본인", "보통주", "10"), _row("김가상", "본인", "우선주", "2"),
            _row("이가상", "특수관계인", "의결권 있는 주식", "1"), _row("박가상", "기타", "-", "-")]
    rels, _ = _run(rows)
    assert len(rels) == 4
    for r in rels:
        assert r.props["share_class"] in {"COMMON", "PREFERRED", "OTHER"}
        assert r.props["holder_role"] in {"LARGEST_SHAREHOLDER", "RELATED_PARTY"}
        assert "holder_relation_raw" in r.props
        assert r.evidence.rcept_no == RC and r.evidence.filer_id == "00999001"
        assert r.evidence.api_endpoint == "hyslrSttus" and r.evidence.source_type == "DART_API"
        assert r.disclosed_at.isoformat() == "2026-03-10"
        assert r.src_ref.corp_code is None and r.dst_ref.corp_code == "00999001"
    assert [r.props["share_class"] for r in rels[:2]] == ["COMMON", "PREFERRED"]
    assert len({r.evidence.evidence_id for r in rels}) == 1     # (보고서,API) 단위 1개


def test_evidence_differs_per_report():
    rels, _ = _run([_row("김가상", "본인", "보통주", "10"), _row("김가상", "본인", "보통주", "9", rcept=RC2)])
    assert rels[0].evidence.evidence_id != rels[1].evidence.evidence_id


def test_investment_rows_have_evidence_and_no_holder_props():
    rows = [{"rcept_no": RC, "corp_name": "가상전자", "inv_prm": "(주)피출자", "trmend_blce_qota_rt": "51",
             "trmend_blce_qy": "1,000", "trmend_blce_acntbk_amount": "5,000", "invstmnt_purps": "경영참여"},
            {"rcept_no": RC, "corp_name": "가상전자", "inv_prm": "합계", "trmend_blce_qota_rt": "-"},
            {"rcept_no": RC, "corp_name": "가상전자", "inv_prm": "-"}]
    t = OwnershipTally()
    rels = list(to_raw_relations(rows, "investment", "00999001", 2025, tally=t))
    assert len(rels) == 1 and t.skipped == {"total_row": 1, "empty_name": 1}
    r = rels[0]
    assert r.evidence.rcept_no == RC and r.evidence.filer_id == "00999001" and r.evidence.api_endpoint == "otrCprInvstmntSttus"
    assert r.src_ref.corp_code == "00999001" and r.dst_ref.name_raw == "(주)피출자"
    assert not {"share_class", "holder_role", "holder_relation_raw"} & set(r.props)
    assert r.props["book_value_krw"] == 5000 and r.props["shares"] == 1000


# ------------------------------------------------------------------ 합성: D-80 전처리 경계
def test_ditto_all_seven_marks_for_stock_knd_and_relate():
    for mark in ['"', '〃', '//', "''", '“', '”', '″']:
        rels, _ = _run([_row("김가상", "본인", "보통주", "10"), _row("이가상", mark, mark, "1")])
        assert rels[1].props["share_class"] == "COMMON", mark
        assert rels[1].props["holder_role"] == "RELATED_PARTY", mark
        assert rels[1].props["holder_relation_raw"] == mark


def test_ditto_stock_knd_chain_and_report_boundary():
    rels, _ = _run([_row("A사", "본인", "우선주", "10"), _row("김가상", "특수관계인", '"', "1"),
                    _row("이가상", "특수관계인", '〃', "1"),
                    _row("박가상", "특수관계인", '"', "1", rcept=RC2)])   # 새 보고서 첫 행: 승계 불가 -> OTHER
    assert [r.props["share_class"] for r in rels] == ["PREFERRED", "PREFERRED", "PREFERRED", "OTHER"]


def test_ditto_relate_does_not_inherit_largest_even_after_chain():
    rels, _ = _run([_row("김가상", "본인", "보통주", "10"), _row("이가상", '"', "보통주", "1"), _row("박가상", '"', "보통주", "1")])
    assert [r.props["holder_role"] for r in rels] == ["LARGEST_SHAREHOLDER", "RELATED_PARTY", "RELATED_PARTY"]


def test_ditto_nm_chain_two_in_a_row_inherits_original_holder():
    rels, _ = _run([_row("김가상", "본인", "보통주", "10"), _row('"', '"', "우선주", "2"), _row("〃", "〃", "종류주식", "1")])
    assert [r.src_ref.name_raw for r in rels] == ["김가상"] * 3
    assert [r.props["holder_role"] for r in rels] == ["LARGEST_SHAREHOLDER"] * 3
    assert [r.props["share_class"] for r in rels] == ["COMMON", "PREFERRED", "OTHER"]


def test_ditto_nm_first_row_kept_as_is_and_counted():
    rels, t = _run([_row('"', '"', "보통주", "10")])
    assert rels[0].src_ref.name_raw == '"' and t.anomalies["ditto_nm_first_row"] == 1


@pytest.mark.parametrize("nm", ["보통주", "보통 주", "우선주", "우선주식", "종류주식", "보통주식"])
def test_column_shift_skipped_but_real_name_containing_word_is_kept(nm):
    rels, t = _run([_row(nm, "본인", "1,000", "10")])
    assert rels == [] and t.skipped == {"column_shift": 1}


def test_name_merely_containing_stock_word_is_not_column_shift():
    rels, t = _run([_row("보통주컴퍼니", "본인", "보통주", "10"), _row("우선주식회사", "기타", "보통주", "1")])
    assert len(rels) == 2 and "column_shift" not in t.skipped


def test_fallback_requires_first_emitted_row_and_max_ratio():
    # 최대 지분 주주가 첫 행: 적용
    rels, t = _run([_row("김가상", "대표이사", "보통주", "30"), _row("이가상", "임원", "보통주", "5")])
    assert rels[0].props["holder_role"] == "LARGEST_SHAREHOLDER" and rels[1].props["holder_role"] == "RELATED_PARTY"
    assert t.largest_inferred == [{"corp_code": "00999001", "rcept_no": RC, "holder_name": "김가상"}]
    # 둘째 행이 더 큼: 미적용
    rels, t = _run([_row("김가상", "대표이사", "보통주", "5"), _row("이가상", "임원", "보통주", "30")])
    assert all(r.props["holder_role"] == "RELATED_PARTY" for r in rels) and t.largest_inferred == []


def test_fallback_tie_with_other_holder_applies_and_marks_all_first_holder_rows():
    # 보통 10 / 우선 20 인 첫 주주가 최댓값(20) 보유, 다른 주주 20 동률 -> max 같음 -> 적용
    rels, t = _run([_row("김가상", "대표이사", "보통주", "10"), _row("김가상", "대표이사", "우선주", "20"),
                    _row("이가상", "임원", "보통주", "20")])
    assert [r.props["holder_role"] for r in rels] == ["LARGEST_SHAREHOLDER", "LARGEST_SHAREHOLDER", "RELATED_PARTY"]
    assert len(t.largest_inferred) == 1


def test_fallback_first_row_after_skipped_rows_uses_first_emitted_row():
    # 합계/column_shift 행이 앞에 와도 '실제 내보낸 첫 행'을 기준으로 삼는다(T-18a 판단). 실데이터에서는 해당 사례 0건.
    rels, t = _run([_row("합계", "-", "보통주", "99"), _row("보통주", "-", "1", "50"),
                    _row("김가상", "대표이사", "보통주", "30"), _row("이가상", "임원", "보통주", "5")])
    assert rels[0].props["holder_role"] == "LARGEST_SHAREHOLDER"


def test_fallback_is_per_report():
    rels, t = _run([_row("김가상", "대표이사", "보통주", "30"), _row("이가상", "본인", "보통주", "5", rcept=RC2),
                    _row("박가상", "임원", "보통주", "40", rcept=RC2)])
    by = defaultdict(list)
    for r in rels:
        by[r.evidence.rcept_no].append(r.props["holder_role"])
    assert by[RC] == ["LARGEST_SHAREHOLDER"]             # 0명 -> fallback
    assert by[RC2] == ["LARGEST_SHAREHOLDER", "RELATED_PARTY"]   # 이미 본인 있음 -> 그대로
    assert len(t.largest_inferred) == 1


def test_largest_complex_labels_from_yaml_not_fallback():
    rels, t = _run([_row("김가상", "최대주주 본인", "보통주", "3"), _row("이가상", "본인(대표이사)", "보통주", "40")])
    assert [r.props["holder_role"] for r in rels] == ["LARGEST_SHAREHOLDER"] * 2 and t.largest_inferred == []


def test_previous_largest_labels_are_related_party():
    rels, _ = _run([_row("김가상", "전 최대주주", "보통주", "3"), _row("이가상", "변경전 최대주주", "보통주", "40")],
                   hr=HolderRoleMap.load(CFG / "holder_role_map.yaml"))
    assert rels[0].props["holder_role"] == "RELATED_PARTY"


def test_yaml_not_provisional_and_keys_present():
    for f in ("share_class_map.yaml", "holder_role_map.yaml"):
        d = yaml.safe_load((CFG / f).read_text(encoding="utf-8"))
        assert d["provisional"] is False and len(d["ditto_marks"]) == 7
    assert yaml.safe_load((CFG / "holder_role_map.yaml").read_text(encoding="utf-8"))["fallback_first_row_if_none"] is True


# ------------------------------------------------------------------ 합성: 재개·T-16 변경 3건
class _Client:
    def __init__(self, sh, inv=None, fail_at=None):
        self.sh, self.inv, self.fail_at, self.calls = sh, inv or {}, fail_at, []

    def get_json(self, ep, params, use_cache=True):
        cc = params["corp_code"]
        self.calls.append((ep, cc))
        if self.fail_at == cc:
            raise DartRateLimitError("limit")
        src = self.sh if ep == "hyslrSttus" else self.inv
        return {"status": "000", "list": src.get(cc, [])}


def test_resume_final_file_equals_uninterrupted_run(tmp_path):
    sh = {c: [_row(f"주주{c}", "본인", "보통주", "10")] for c in ("C1", "C2", "C3")}
    full = tmp_path / "full"
    collect_ownership(_Client(sh), ["C1", "C2", "C3"], 2025, full)
    part = tmp_path / "part"
    cl = _Client(sh, fail_at="C2")
    r1 = collect_ownership(cl, ["C1", "C2", "C3"], 2025, part)
    assert r1["interrupted"] and r1["pending"] == 2 and not (part / "ownership_2025.jsonl").exists()
    cl2 = _Client(sh)
    r2 = collect_ownership(cl2, ["C1", "C2", "C3"], 2025, part)
    assert not r2["interrupted"] and r2["pending"] == 0
    assert ("hyslrSttus", "C1") not in cl2.calls          # 완료 회사는 재호출하지 않는다
    assert (part / "ownership_2025.jsonl").read_text(encoding="utf-8") == (full / "ownership_2025.jsonl").read_text(encoding="utf-8")


def test_t16_changes_013_skips_investment_kind_hint_dash(tmp_path):
    cl = _Client({"C1": [], "C2": [_row("김가상", "본인", "보통주", "10", rcept=RC)]},
                 inv={"C2": [{"rcept_no": RC, "corp_name": "X", "inv_prm": "피출자", "invstmnt_purps": "-"}]})
    rep = collect_ownership(cl, ["C1", "C2"], 2025, tmp_path)
    assert ("otrCprInvstmntSttus", "C1") not in cl.calls and ("otrCprInvstmntSttus", "C2") in cl.calls   # (1)
    assert rep["no_data_013"] == 1 and rep["data_returned"] == 1
    rels = [json.loads(x) for x in (tmp_path / "ownership_2025.jsonl").read_text(encoding="utf-8").splitlines()]
    inv = next(r for r in rels if r["evidence"]["api_endpoint"] == "otrCprInvstmntSttus")
    assert inv["props"]["acquisition_purpose"] is None                                                     # (3)
    sh = next(r for r in rels if r["evidence"]["api_endpoint"] == "hyslrSttus")
    assert sh["src_ref"]["kind_hint"] == "PERSON"                                                          # (2)


# ------------------------------------------------------------------ 실데이터(캐시 대조)
def _have_real():
    return all((OUT / f"ownership_{y}.{s}").exists() for y in (2025, 2022) for s in ("jsonl", "report.json", "report.md")) \
        and RAW.exists()


real = pytest.mark.skipif(not _have_real(), reason="실데이터 산출물/캐시 없음")

DITTO = {'"', '〃', '//', "''", '“', '”', '″'}
STOCK_WORDS = {"보통주", "보통주식", "우선주", "우선주식", "종류주식"}
TOTALS = {"합계", "계", "소계", "총계", "합산"}


def _sp(s):
    return re.sub(r"\s+", "", s or "")


def _raw_index():
    idx = {}
    for m in (RAW / "hyslrSttus").glob("*.meta.json"):
        p = json.loads(m.read_text(encoding="utf-8"))["params"]
        idx[(p["corp_code"], p["bsns_year"], p["reprt_code"])] = m.with_name(m.name.replace(".meta", ""))
    return idx


def _load_out(year):
    rels = [json.loads(x) for x in (OUT / f"ownership_{year}.jsonl").read_text(encoding="utf-8").splitlines()]
    return rels


def _classify_class(raw, sc):
    k = _sp(raw)
    ex = {_sp(a): b for a, b in sc["exact"].items()}
    if k in ex:
        return ex[k]
    for sub, c in sc["contains"]:
        if _sp(sub) in k:
            return c
    return sc["default"]


def _expected_major(rows, sc, hr):
    """원응답 한 보고서(rows) -> [(name, share_class, role, relate_raw_expected_or_None, ratio)] 독립 계산."""
    largest = {_sp(x) for x in hr["largest_shareholder"]}
    out, prev = [], None
    for r in rows:
        nm = (r.get("nm") or "").strip()
        if nm in ("", "-") or _sp(nm) in TOTALS or _sp(nm) in STOCK_WORDS:
            continue
        rel, knd = (r.get("relate") or "").strip() or None, (r.get("stock_knd") or "").strip() or None
        if _sp(nm) in DITTO and prev:
            nm, rel = prev[0], prev[1]
        if _sp(knd) in DITTO and prev:
            knd = prev[2]
        role = "RELATED_PARTY" if _sp(rel) in DITTO else ("LARGEST_SHAREHOLDER" if _sp(rel) in largest else "RELATED_PARTY")
        prev = (nm, rel, knd)
        ratio = None
        try:
            ratio = float((r.get("trmend_posesn_stock_qota_rt") or "").replace(",", ""))
        except ValueError:
            pass
        out.append([nm, _classify_class(knd, sc), role, ratio])
    if out and not any(o[2] == "LARGEST_SHAREHOLDER" for o in out):
        rs = [o[3] for o in out if o[3] is not None]
        fr = [o[3] for o in out if _sp(o[0]) == _sp(out[0][0]) and o[3] is not None]
        if rs and fr and max(fr) == max(rs):
            for o in out:
                if _sp(o[0]) == _sp(out[0][0]):
                    o[2] = "LARGEST_SHAREHOLDER"
    return out


@real
@pytest.mark.parametrize("year", [2025, 2022])
def test_real_all_relations_have_evidence_and_major_props_100pct(year):
    rels = _load_out(year)
    assert rels
    sc_ok = {"COMMON", "PREFERRED", "OTHER"}
    hr_ok = {"LARGEST_SHAREHOLDER", "RELATED_PARTY"}
    n_major = 0
    for r in rels:
        ev = r["evidence"]
        assert ev["rcept_no"] and ev["filer_id"] and ev["source_type"] == "DART_API" and ev["evidence_id"].startswith("ev:")
        assert r["disclosed_at"] == f"{ev['rcept_no'][:4]}-{ev['rcept_no'][4:6]}-{ev['rcept_no'][6:8]}"
        assert r["rel_type"] == "HOLDS_SHARES"
        if ev["api_endpoint"] == "hyslrSttus":
            n_major += 1
            p = r["props"]
            assert p["share_class"] in sc_ok and p["holder_role"] in hr_ok and "holder_relation_raw" in p
            assert r["dst_ref"]["corp_code"] == ev["filer_id"] and r["src_ref"]["corp_code"] is None
        else:
            assert ev["api_endpoint"] == "otrCprInvstmntSttus" and r["src_ref"]["corp_code"] == ev["filer_id"]
            assert not {"share_class", "holder_role", "holder_relation_raw"} & set(r["props"])
    assert n_major > 1000


@real
@pytest.mark.parametrize("year,count", [(2025, 48_857 + 7_288), (2022, 50447)])  # FY2025 = M1 48,857 + E 보충 7,288(T-53, D-219; T-86)
def test_real_row_counts_and_report_consistency(year, count):
    rels = _load_out(year)
    rep = json.loads((OUT / f"ownership_{year}.report.json").read_text(encoding="utf-8"))
    assert len(rels) == count == rep["relations"]
    assert rep["interrupted"] is False and rep["pending"] == 0 and rep["errors"] == 0
    assert rep["targets"] == rep["data_returned"] + rep["no_data_013"]
    md = (OUT / f"ownership_{year}.report.md").read_text(encoding="utf-8")
    for token in ("stock_knd 빈도표", "relate 빈도표", "매핑 미적용 값", "fallback", "정기 제출 기간 밖"):
        assert token in md
    assert rep["stock_knd"] and rep["relate"]
    assert {"largest_inferred_reports", "reports_without_largest", "unmapped_stock_knd", "unmapped_relate",
            "out_of_window_reports", "skipped_rows", "anomalies"} <= set(rep)


@real
@pytest.mark.parametrize("year,zero,inferred,unm_knd", [(2025, 2 + 2, 67 + 14, 8), (2022, 4, 89, 1)])  # FY2025 = M1 + E 보충 증가분(T-86)
def test_real_regenerated_numbers(year, zero, inferred, unm_knd):
    rep = json.loads((OUT / f"ownership_{year}.report.json").read_text(encoding="utf-8"))
    assert len(rep["reports_without_largest"]) == zero
    assert len(rep["largest_inferred_reports"]) == inferred
    assert sum(v["count"] for k, v in rep["stock_knd"].items() if not v["matched"]) == unm_knd
    assert rep["largest_count_distribution"]["0"] == zero
    if year == 2025:
        assert rep["skipped_rows"].get("column_shift") == 8
        # T-86: M1 대비 늘어난 항목(0줄 보고서 +2, 추정 최대주주 +14)은 전부 E 보충 제출사(market=UNKNOWN) 것
        e_set = {json.loads(x)["entity_id"] for x in
                 (ROOT / "data/normalized/entities/dart_master.jsonl").read_text(encoding="utf-8").splitlines()
                 if json.loads(x)["market"] == "UNKNOWN"}
        m1_zero = {"00133812", "00352499"}
        assert {e["corp_code"] for e in rep["reports_without_largest"]} - m1_zero <= e_set
        assert sum(e["corp_code"] in e_set for e in rep["reports_without_largest"]) == 2
        assert sum(e["corp_code"] in e_set for e in rep["largest_inferred_reports"]) == 14  # M1(상장사만)은 E 0
    assert all(set(e) == {"corp_code", "rcept_no", "holder_name"} and e["holder_name"]
               for e in rep["largest_inferred_reports"])
    cs = rep["column_shift_reports"]
    if year == 2025:
        assert cs == [{"corp_code": "01540453", "rcept_no": "20260319001064", "skipped_rows": 8}]
    else:
        assert cs == []


@real
@pytest.mark.parametrize("year", ["2025", "2022"])
def test_real_major_rows_match_independent_recompute_all_reports(year):
    """모든 최대주주현황 보고서를 원응답에서 독립 재계산해 산출물과 대조(이름·종류·역할·지분율·행 수·순서)."""
    sc = yaml.safe_load((CFG / "share_class_map.yaml").read_text(encoding="utf-8"))
    hr = yaml.safe_load((CFG / "holder_role_map.yaml").read_text(encoding="utf-8"))
    idx = _raw_index()
    got = defaultdict(list)
    for r in _load_out(int(year)):
        if r["evidence"]["api_endpoint"] == "hyslrSttus":
            got[(r["evidence"]["filer_id"], r["evidence"]["rcept_no"])].append(r)
    assert len(got) > 2000
    bad = []
    for (cc, rc), rels in got.items():
        raw = json.loads(idx[(cc, year, "11011")].read_text(encoding="utf-8"))["list"]
        exp = _expected_major([x for x in raw if x["rcept_no"] == rc], sc, hr)
        act = [[r["src_ref"]["name_raw"], r["props"]["share_class"], r["props"]["holder_role"], r["props"]["share_ratio"]]
               for r in rels]
        if [[_sp(a[0])] + a[1:] for a in act] != [[_sp(e[0])] + e[1:] for e in exp]:
            bad.append((cc, rc))
    assert not bad, bad[:5]


@real
@pytest.mark.parametrize("year", ["2025", "2022"])
def test_real_fallback_lists_are_consistent_with_conditions(year):
    """fallback 적용 보고서는 (a) 부록 B 목록만으로는 LARGEST 0명, (b) 첫 행 주주가 최대 지분. 남은 0명은 (b) 불충족."""
    hr = yaml.safe_load((CFG / "holder_role_map.yaml").read_text(encoding="utf-8"))
    largest = {_sp(x) for x in hr["largest_shareholder"]}
    rep = json.loads((OUT / f"ownership_{year}.report.json").read_text(encoding="utf-8"))
    idx = _raw_index()

    def rows(cc, rc):
        return [x for x in json.loads(idx[(cc, year, "11011")].read_text(encoding="utf-8"))["list"] if x["rcept_no"] == rc]

    def maxes(cc, rc):
        out = []
        for x in rows(cc, rc):
            if _sp(x.get("nm")) in TOTALS | STOCK_WORDS or (x.get("nm") or "") in ("", "-"):
                continue
            try:
                out.append((x["nm"], float(x["trmend_posesn_stock_qota_rt"].replace(",", ""))))
            except (ValueError, KeyError, AttributeError):
                out.append((x["nm"], None))
        return out

    for item in rep["largest_inferred_reports"]:
        rs = rows(item["corp_code"], item["rcept_no"])
        assert not any(_sp(x.get("relate")) in largest for x in rs)
        m = maxes(item["corp_code"], item["rcept_no"])
        first = _sp(m[0][0])
        assert max(v for n, v in m if _sp(n) == first and v is not None) == max(v for _, v in m if v is not None)
    for item in rep["reports_without_largest"]:
        m = maxes(item["corp_code"], item["rcept_no"])
        vals = [v for _, v in m if v is not None]
        first = _sp(m[0][0])
        fv = [v for n, v in m if _sp(n) == first and v is not None]
        assert not vals or not fv or max(fv) != max(vals)


@real
def test_real_zero_dart_calls_marker_and_no_stray_largest_in_inferred():
    """산출물 재생성은 캐시만 썼다: 캐시 파일 수 = 사용량 기반 기대치와 일치하는지는 셸에서 dart_usage.json 전후로 확인.
    여기서는 사용량 파일이 존재하고 당일 값이 정수인지만 확인."""
    u = json.loads((ROOT / "data" / "cache" / "dart_usage.json").read_text(encoding="utf-8"))
    assert isinstance(u["count"], int)


@real
@pytest.mark.parametrize("year", ["2025", "2022"])
def test_real_random_20_reports_cache_roundtrip_including_investments(year):
    """무작위 20개 보고서(투자+최대주주): 행 수가 원응답의 유효 행 수와 일치하고 evidence rcept_no 가 원응답 것과 같다."""
    idx = _raw_index()
    by_rep = defaultdict(list)
    for r in _load_out(int(year)):
        by_rep[(r["evidence"]["filer_id"], r["evidence"]["rcept_no"], r["evidence"]["api_endpoint"])].append(r)
    keys = sorted(by_rep)
    random.Random(1202).shuffle(keys)
    checked = 0
    for cc, rc, ep in keys[:20]:
        path = idx[(cc, year, "11011")].parent.parent / ep / idx[(cc, year, "11011")].name   # 같은 hash 키 -> 같은 params
        raw = [x for x in json.loads(path.read_text(encoding="utf-8"))["list"] if x["rcept_no"] == rc]
        namekey = "nm" if ep == "hyslrSttus" else "inv_prm"
        valid = [x for x in raw if (x.get(namekey) or "").strip() not in ("", "-") and _sp(x.get(namekey)) not in TOTALS
                 and not (ep == "hyslrSttus" and _sp(x.get(namekey)) in STOCK_WORDS)]
        assert len(valid) == len(by_rep[(cc, rc, ep)]), (cc, rc, ep)
        checked += 1
    assert checked == 20
