"""F-03 D-80 전처리(ditto, column_shift, LARGEST fallback, 캐시 재생성) 테스트. DART·.env 미사용."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from kgraph.ingest.dart import ownership as ow
from kgraph.ingest.dart.errors import DartApiError
from kgraph.ingest.dart.ownership import (
    CacheOnlyClient, HolderRoleMap, OwnershipTally, ShareClassMap, collect_ownership, to_raw_relations,
)

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / "config"
RC = "20260310000123"


def row(nm, relate, knd, rt, rcept=RC):
    return {"rcept_no": rcept, "corp_name": "가상전자", "stlm_dt": "2025-12-31", "nm": nm, "relate": relate,
            "stock_knd": knd, "trmend_posesn_stock_co": "1", "trmend_posesn_stock_qota_rt": rt}


def run(rows, tally=None, hr=None):
    tally = tally if tally is not None else OwnershipTally()
    out = list(to_raw_relations(rows, "major_shareholder", "00999001", 2025,
                                share_class_map=ShareClassMap.load(CFG / "share_class_map.yaml"),
                                holder_role_map=hr or HolderRoleMap.load(CFG / "holder_role_map.yaml"),
                                tally=tally))
    return out, tally


def test_yaml_new_keys_loaded():
    sc, hr = ShareClassMap.load(CFG / "share_class_map.yaml"), HolderRoleMap.load(CFG / "holder_role_map.yaml")
    for mark in ['"', "〃", "//", "''", "“", "”", "″"]:
        assert sc.is_ditto(mark) and hr.is_ditto(mark)
    assert not sc.is_ditto("보통주") and not hr.is_ditto(None) and not hr.is_ditto("")
    assert hr.fallback_first_row is True


def test_appendix_values_d80():
    sc, hr = ShareClassMap.load(), HolderRoleMap.load()
    for raw, exp in [("의결권이 있는 주식", "COMMON"), ("의결권이 없는 주식", "OTHER"), ("의결권有", "COMMON"),
                     ("의결권無", "OTHER"), ("보퉁주", "COMMON"), ("종류주", "OTHER"), ("전환주", "OTHER"),
                     ("상환전환주", "OTHER"), ("증권예탁증권(DR)", "OTHER")]:
        assert sc.classify(raw) == (exp, True), raw
    for raw, exp in [("최대주주(본인)", "LARGEST_SHAREHOLDER"), ("本人", "LARGEST_SHAREHOLDER"),
                     ("변경후최대주주", "LARGEST_SHAREHOLDER"), ("변경전최대주주", "RELATED_PARTY"),
                     ("최대주주등", "RELATED_PARTY"), ("발행회사본인", "RELATED_PARTY")]:
        assert hr.classify(raw) == (exp, True), raw


def test_ditto_stock_knd_inherits_previous_row():
    rels, t = run([row("김가상", "본인", "보통주", "20.5"), row("김친척", "특수관계인", "〃", "1.0"),
                   row("이우선", "특수관계인", "우선주", "1.0"), row("박우선", "특수관계인", '"', "0.5")])
    assert [r.props["share_class"] for r in rels] == ["COMMON", "COMMON", "PREFERRED", "PREFERRED"]
    assert t.stock_knd["보통주"]["count"] == 2   # 승계한 원문으로 집계 -> ditto 가 미적용 값으로 남지 않는다
    assert t.unmapped("stock_knd") == []


def test_ditto_stock_knd_first_row_stays_default():
    rels, t = run([row("김가상", "본인", "〃", "20.5")])
    assert rels[0].props["share_class"] == "OTHER" and t.unmapped("stock_knd") == ["〃"]
    assert t.anomalies["ditto_stock_knd_first_row"] == 1   # T-18b: 첫 행 승계 불가 카운트
    _, t2 = run([row("김가상", "본인", "보통주", "20.5"), row("김친척", "특수관계인", "〃", "1.0")])
    assert "ditto_stock_knd_first_row" not in t2.anomalies


def test_ditto_name_inherits_name_and_relate():
    rels, _ = run([row("김가상", "본인", "보통주", "20.5"), row("〃", "〃", "우선주", "3.1"),
                   row("김친척", "특수관계인", "보통주", "2.0")])
    assert [r.src_ref.name_raw for r in rels] == ["김가상", "김가상", "김친척"]
    assert [r.props["holder_role"] for r in rels] == ["LARGEST_SHAREHOLDER"] * 2 + ["RELATED_PARTY"]
    assert rels[1].props["share_class"] == "PREFERRED"
    assert rels[1].props["holder_relation_raw"] == "본인"   # 승계한 relate 원문


def test_ditto_relate_only_is_related_party_not_inherited():
    rels, _ = run([row("김가상", "본인", "보통주", "20.5"), row("김친척", "〃", "보통주", "0.01")])
    assert rels[1].props["holder_role"] == "RELATED_PARTY"
    assert rels[1].props["holder_relation_raw"] == "〃"   # 원문 기호 보존
    assert rels[1].src_ref.name_raw == "김친척"


def test_ditto_scoped_per_report():
    rels, _ = run([row("김가상", "본인", "우선주", "20.5", rcept="20260310000001"),
                   row("김친척", "특수관계인", "〃", "1.0", rcept="20260310000002")])
    assert rels[1].props["share_class"] == "OTHER"   # 다른 보고서 행은 승계하지 않음


def test_column_shift_rows_skipped():
    rels, t = run([row("김가상", "본인", "보통주", "20.5"), row("보통주", "임원", "등기이사", "1"),
                   row("우선주 식", "x", "3", "1"), row("종류주식", "x", "3", "1")])
    assert len(rels) == 1 and t.skipped == {"column_shift": 3}


def test_fallback_applies_when_first_row_is_largest_holder():
    rows = [row("김가상", "정체불명", "보통주", "20.5"), row("김가상", "정체불명", "우선주", "3.1"),
            row("김친척", "친인척", "보통주", "2.0")]
    rels, t = run(rows)
    assert [r.props["holder_role"] for r in rels] == ["LARGEST_SHAREHOLDER", "LARGEST_SHAREHOLDER", "RELATED_PARTY"]
    assert t.largest_inferred == [{"corp_code": "00999001", "rcept_no": RC, "holder_name": "김가상"}]


def test_fallback_not_applied_when_first_row_not_max():
    rels, t = run([row("김친척", "친인척", "보통주", "2.0"), row("김가상", "정체불명", "보통주", "20.5")])
    assert all(r.props["holder_role"] == "RELATED_PARTY" for r in rels) and t.largest_inferred == []


def test_fallback_not_applied_when_report_already_has_largest_or_flag_off():
    rels, t = run([row("김친척", "친인척", "보통주", "5"), row("김가상", "본인", "보통주", "2")])
    assert [r.props["holder_role"] for r in rels] == ["RELATED_PARTY", "LARGEST_SHAREHOLDER"]
    assert not t.largest_inferred
    hr = HolderRoleMap.load(CFG / "holder_role_map.yaml")
    hr.fallback_first_row = False
    rels, t = run([row("김가상", "정체불명", "보통주", "20.5")], hr=hr)
    assert rels[0].props["holder_role"] == "RELATED_PARTY" and not t.largest_inferred


def test_fallback_not_applied_without_ratios():
    rels, t = run([row("김가상", "정체불명", "보통주", "-")])
    assert rels[0].props["holder_role"] == "RELATED_PARTY" and not t.largest_inferred


def _cache(cache_dir: Path, ep: str, params: dict, body: dict) -> None:
    clean = {k: str(v) for k, v in sorted(params.items())}
    d = hashlib.sha1(json.dumps(clean, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    (cache_dir / ep).mkdir(parents=True, exist_ok=True)
    (cache_dir / ep / f"{d}.json").write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")


def test_cache_only_client_regenerates_without_network_and_overwrites_old_parts(tmp_path):
    cache = tmp_path / "cache"
    p = {"corp_code": "C1", "bsns_year": 2025, "reprt_code": "11011"}
    _cache(cache, "hyslrSttus", p, {"status": "000", "list": [row("김가상", "정체불명", "보통주", "20.5")]})
    _cache(cache, "otrCprInvstmntSttus", p, {"status": "013", "list": []})
    out = tmp_path / "out"
    first = collect_ownership(CacheOnlyClient(cache), ["C1", "C2"], 2025, out, restart=True)
    assert first["data_returned"] == 1 and first["errors"] == 1   # C2 는 캐시 없음 -> error(호출하지 않음)
    assert first["largest_inferred_reports"] == [{"corp_code": "C1", "rcept_no": RC, "holder_name": "김가상"}]
    assert first["column_shift_reports"] == []
    assert "column_shift" in (out / "ownership_2025.report.md").read_text(encoding="utf-8")
    assert first["reports_without_largest"] == []
    assert "fallback" in (out / "ownership_2025.report.md").read_text(encoding="utf-8")
    # 이미 완료(meta 존재)된 회사도 restart 로 다시 만든다
    again = collect_ownership(CacheOnlyClient(cache), ["C1"], 2025, out, restart=True)
    assert again["relations"] == 1
    with pytest.raises(DartApiError):
        CacheOnlyClient(cache).get_json("hyslrSttus", {"corp_code": "NOPE", "bsns_year": 2025, "reprt_code": "11011"})


def test_listed_corp_codes_markets_filter(tmp_path):
    m = tmp_path / "m.jsonl"
    m.write_text("\n".join(json.dumps(d) for d in [
        {"entity_id": "1", "stock_code": "000001", "market": "KOSPI"},
        {"entity_id": "2", "stock_code": "000002", "market": "KOSDAQ"},
        {"entity_id": "3", "stock_code": None, "market": "KOSPI"},
        {"entity_id": "4", "stock_code": "000004", "market": "UNKNOWN"}]), encoding="utf-8")
    assert ow._listed_corp_codes(m) == ["1", "2", "4"]
    assert ow._listed_corp_codes(m, {"KOSPI"}) == ["1"]
    assert ow._listed_corp_codes(m, {"KOSPI", "KOSDAQ"}) == ["1", "2"]


RR = ROOT / "data" / "normalized" / "raw_relations"


@pytest.mark.skipif(not (RR / "ownership_2025.report.json").exists(), reason="재생성 산출물 없음")
@pytest.mark.parametrize("year,zero,unmapped_rows", [(2025, 2 + 2, 16), (2022, 4, 1)])  # FY2025 0줄 보고서 = M1 2 + E 보충 2(T-86)
def test_regenerated_report_matches_architect_recalc(year, zero, unmapped_rows):
    # architect 재계산의 "미적용 16행" = 남은 미적용 8행 + column_shift 로 건너뛴 8행(FY2025, 숫자 stock_knd)
    r = json.loads((RR / f"ownership_{year}.report.json").read_text(encoding="utf-8"))
    assert len(r["reports_without_largest"]) == zero
    assert len(r["largest_inferred_reports"]) > 0
    kept = sum(r["stock_knd"][k]["count"] for k in r["unmapped_stock_knd"])
    assert kept + r["skipped_rows"].get("column_shift", 0) == unmapped_rows


def test_column_shift_reports_listed_per_report_with_counts():
    rc2 = "20260310000999"
    rows = [row("김가상", "본인", "보통주", "20.5"), row("보통주", "임원", "등기이사", "1"),
            row("종류주식", "x", "3", "1"), row("이가상", "본인", "보통주", "5", rcept=rc2),
            row("우선주", "x", "3", "1", rcept=rc2)]
    _, t = run(rows)
    assert t.column_shift == [{"corp_code": "00999001", "rcept_no": RC, "skipped_rows": 2},
                              {"corp_code": "00999001", "rcept_no": rc2, "skipped_rows": 1}]
    t2 = OwnershipTally(t.to_dict())
    t2.merge(t)
    assert len(t2.column_shift) == 4


def test_column_shift_reports_in_report_json_and_md(tmp_path):
    cache = tmp_path / "cache"
    p = {"corp_code": "C1", "bsns_year": 2025, "reprt_code": "11011"}
    _cache(cache, "hyslrSttus", p, {"status": "000", "list": [
        row("김가상", "정체불명", "보통주", "20.5"), row("보통주", "임원", "등기이사", "1")]})
    _cache(cache, "otrCprInvstmntSttus", p, {"status": "013", "list": []})
    out = tmp_path / "out"
    r = collect_ownership(CacheOnlyClient(cache), ["C1"], 2025, out, restart=True)
    assert r["column_shift_reports"] == [{"corp_code": "C1", "rcept_no": RC, "skipped_rows": 1}]
    md = (out / "ownership_2025.report.md").read_text(encoding="utf-8")
    assert f"C1 rcept_no={RC} 건너뛴 행=1" in md
