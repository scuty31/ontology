"""T-43: R-1(범위 밖 지분율 None + 원문 행 목록)과 D-108 지표(corps_with_actual_investment_rows). DART·.env 미사용."""
from __future__ import annotations

import json

import pytest

from kgraph.ingest.dart.ownership import (
    HolderRoleMap, OwnershipTally, ShareClassMap, build_report, has_actual_investee_row, to_raw_relations,
)

RC = "20260310000123"


def inv_row(name, rt="10.5", rcept=RC):
    return {"rcept_no": rcept, "corp_name": "가상전자", "stlm_dt": "2025-12-31", "inv_prm": name,
            "trmend_blce_qy": "100", "trmend_blce_qota_rt": rt, "trmend_blce_acntbk_amount": "5000",
            "invstmnt_purps": "경영참여"}


def sh_row(nm, rt):
    return {"rcept_no": RC, "corp_name": "가상전자", "stlm_dt": "2025-12-31", "nm": nm, "relate": "최대주주",
            "stock_knd": "보통주", "trmend_posesn_stock_co": "7", "trmend_posesn_stock_qota_rt": rt}


def run(rows, kind):
    t = OwnershipTally()
    out = list(to_raw_relations(rows, kind, "00999001", 2025, share_class_map=ShareClassMap(),
                                holder_role_map=HolderRoleMap(), tally=t))
    return out, t


@pytest.mark.parametrize("val,expect", [("0", 0.0), ("100", 100.0), ("55.5", 55.5)])
def test_in_range_kept(val, expect):
    rels, t = run([inv_row("나라", val)], "investment")
    assert rels[0].props["share_ratio"] == expect
    assert "ratio_out_of_range" not in t.anomalies and t.ratio_out_of_range_rows == []


@pytest.mark.parametrize("val", ["100.01", "-1", "562500.35"])
def test_out_of_range_none_row_kept_investment(val):
    rels, t = run([inv_row("나라", val)], "investment")
    assert len(rels) == 1
    p = rels[0].props
    assert p["share_ratio"] is None and p["shares"] == 100 and p["book_value_krw"] == 5000
    assert t.anomalies["ratio_out_of_range"] == 1
    assert t.ratio_out_of_range_rows == [{"corp_code": "00999001", "rcept_no": RC,
                                          "api": "otrCprInvstmntSttus", "name_raw": "나라", "raw_value": val}]


def test_out_of_range_major_shareholder():
    rels, t = run([sh_row("홍길동", "562500.35")], "major_shareholder")
    assert len(rels) == 1 and rels[0].props["share_ratio"] is None and rels[0].props["shares"] == 7
    r = t.ratio_out_of_range_rows[0]
    assert r["api"] == "hyslrSttus" and r["name_raw"] == "홍길동" and r["raw_value"] == "562500.35"


def test_tally_roundtrip_and_merge():
    _, t = run([inv_row("나라", "-1")], "investment")
    t2 = OwnershipTally(json.loads(json.dumps(t.to_dict())))
    agg = OwnershipTally()
    agg.merge(t2)
    assert len(agg.ratio_out_of_range_rows) == 1


@pytest.mark.parametrize("names,expect", [
    (["-"], False), (["합계"], False), (["합 계"], False), ([" 합계 "], False), (["-", "합계"], False),
    (["나라", "합계"], True), (["합계", "나라"], True), ([], False), (["해당사항 없음"], False), (["N/A"], False),
])
def test_has_actual_investee_row(names, expect):
    assert has_actual_investee_row([{"inv_prm": n} for n in names]) is expect
    assert has_actual_investee_row([{"x": 1}]) is False


def test_report_metrics(tmp_path):
    parts = tmp_path / "p"
    parts.mkdir()
    spec = {"A": (["-", "합계"], False), "B": (["나라"], True), "C": ([], False)}
    for cc, (names, actual) in spec.items():
        (parts / f"{cc}.meta.json").write_text(json.dumps(
            {"corp_code": cc, "status": "data", "inv_rows": len(names), "sh_rows": 1, "relations": 0,
             "inv_actual": actual, "tally": OwnershipTally().to_dict(), "reports": []}), encoding="utf-8")
    rep = build_report(parts, ["A", "B", "C"], 2025, "11011", ShareClassMap(), HolderRoleMap(), False)
    assert rep["corps_with_investment_rows"] == 2
    assert rep["corps_with_actual_investment_rows"] == 1
    assert rep["ratio_out_of_range_rows"] == []
