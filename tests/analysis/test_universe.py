"""T-65 universe 단위 테스트 (손 제작 입력, 실데이터 비의존)."""
import copy

import pytest

from kgraph.analysis.universe import (build_universe, code_matches, cost_table, dumps,
                                      group_distribution, load_config)

CFG = load_config()


def _cfg(**over):
    c = copy.deepcopy(CFG)
    c["battery_supplement"] = [{"corp_code": "S1", "name": "supp"}]
    c.update(over)
    return c


def M(code, market="KOSPI", induty="1", name=None):
    return {"entity_id": code, "name_ko": name or code, "stock_code": "0" + code, "market": market,
            "induty_code": induty}


def R(src, grp, date="2026-05-01", t="MEMBER_OF_GROUP"):
    return {"rel_type": t, "src_id": src, "dst_id": "GRP:" + grp, "basis_date": date}


def MF(code, year, ok=True):
    return {"corp_code": code, "endpoint": "hyslrSttus", "bsns_year": year,
            "rcept_nos": ["x"] if ok else []}


STATS = {"documents": [{"numerator": 10}], "summary": {"chunks": 1}}


def build(master, rels, t64, mf=None, cfg=None, strict=False):
    cfg = cfg or _cfg()
    mf = mf or {y: [] for y in cfg["years"]}
    if not any(m["entity_id"] == "S1" for m in master) and not strict:
        master = master + [M("S1", induty="2")]
    return build_universe(master, rels, [], set(t64), mf, STATS, cfg)


def test_prefix_digits():
    p = ["41", "42"]
    assert code_matches("41", p) and code_matches("411", p) and code_matches("41221", p)
    assert not code_matches("4", p) and not code_matches("28", ["282"]) and not code_matches(None, p)
    assert not code_matches("14", p)


def test_market_filter_ac_r1():
    master = [M("A"), M("E", market="UNKNOWN"), M("S1", induty="2")]
    rels = [R("A", "G1"), R("E", "G1")]
    u = build(master, rels, ["A", "E"])
    assert [c["corp_code"] for c in u["companies"]] == ["A", "S1"]
    assert u["excluded"]["group_unlisted_E_count"] == 1
    assert u["counts"]["listed_base"] == 2


def test_supplement_and_ksic_basis():
    master = [M("S1", induty="2"), M("B", induty="28201"), M("C", induty="28")]
    u = build(master, [], [])
    by = {c["corp_code"]: c for c in u["companies"]}
    assert by["S1"]["battery_basis"] == "SUPPLEMENT" and by["B"]["battery_basis"] == "KSIC"
    assert "C" not in by


def test_supplement_not_listed_error():
    with pytest.raises(ValueError, match="supplement"):
        build([M("S1", market="UNKNOWN")], [], [], strict=True)


def test_stratum_priority():
    master = [M("A", induty="41112"), M("B", induty="282"), M("S1"), M("D")]
    rels = [R("A", "G1"), R("B", "G1"), R("D", "G1")]
    u = build(master, rels, ["A", "B", "D"])
    by = {c["corp_code"]: c["stratum"] for c in u["companies"]}
    assert by == {"A": "construction", "B": "battery", "D": "group", "S1": "battery"}
    assert u["counts"]["overlap"]["G_and_C"] == 1


def test_non_202605_excluded_and_counted():
    master = [M("A"), M("P")]
    rels = [R("A", "G1"), R("P", "G1", date="2025-05-01")]
    u = build(master, rels, ["A"])
    ids = [c["corp_code"] for c in u["companies"]]
    assert "P" not in ids and u["excluded"]["past_group_only_listed_count"] == 1


def test_r2_mismatch_raises():
    with pytest.raises(ValueError, match="R2 mismatch"):
        build([M("A"), M("B")], [R("A", "G1")], ["A", "B"])


def test_docs_proxy_and_dart_calls():
    master = [M("A"), M("B")]
    rels = [R("A", "G1"), R("B", "G1")]
    mf = {2023: [MF("A", 2023), MF("B", 2023, ok=False)], 2024: [MF("A", 2024), MF("B", 2024)], 2025: []}
    u = build(master, rels, ["A", "B"], mf)
    assert u["estimates"]["docs_proxy_by_year"] == {"2023": 1, "2024": 2, "2025": 0}
    assert u["estimates"]["dart_calls"] == 3 + 3


def test_cost_formula_hand_calc():
    # k=1: input 38171+13600=51771 tok, output 10200 tok; sonnet 2/10 -> 0.20554 *1354 docs
    t = cost_table(1354, CFG)["sonnet_5_5_k1.0"]
    assert t["standard_x1.0"] == pytest.approx(1354 * (51771 * 2 + 10200 * 10) / 1e6, abs=0.01)
    assert t["batch_x1.0"] == pytest.approx(t["standard_x1.0"] / 2, abs=0.01)
    assert t["standard_x2.0"] == pytest.approx(2 * t["standard_x1.0"], abs=0.01)


def test_threat_flags():
    master = [M(f"A{i}") for i in range(3)]
    rels = [R(m["entity_id"], "G1") for m in master]
    u = build(master, rels, [m["entity_id"] for m in master])
    f = u["estimates"]["r10"]["flags"]
    assert f["companies_out_of_range"] and f["dart_calls_out_of_range"]
    assert not f["sonnet_batch_central_over_150"] and f["user_confirmation_required"]


def test_top10_includes_all_ties():
    members = {f"G{i}": {f"c{i}_{j}" for j in range(20 - i)} for i in range(9)}  # 20..12
    members["T1"] = {"a", "b", "c"}
    members["T2"] = {"d", "e", "f"}
    members["Z"] = {"z"}
    d = group_distribution(members, {}, 10)
    assert d["tenth_value"] == 3
    assert {x["group_id"] for x in d["top"]} >= {"T1", "T2"} and "Z" not in {x["group_id"] for x in d["top"]}
    assert len(d["top"]) == 11


def test_deterministic_serialization():
    master = [M("B"), M("A")]
    rels = [R("B", "G1"), R("A", "G1")]
    a = dumps(build(master, rels, ["A", "B"]))
    b = dumps(build(list(reversed(master)), list(reversed(rels)), ["B", "A"]))
    assert a == b
    assert a.index('"corp_code": "A"') < a.index('"corp_code": "B"')
