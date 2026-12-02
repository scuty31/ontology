"""F-12 PathFinder: CQ-03/04/05 Cypher 원본을 픽스처에서 실행해 expected.json 과 대조하고,
같은 답이 PathFinder API(find_paths/exposure)로 나오는지 확인한다. 테스트 인스턴스(7688) 사용."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path as FsPath

import pytest

from kgraph.query.paths import PathFinder

pytestmark = pytest.mark.neo4j

CQ_DIR = FsPath(__file__).resolve().parents[2] / "ontology" / "cq_queries"
HS = ["HOLDS_SHARES"]
LATEST = date(2026, 12, 1)
OLD = date(2023, 12, 27)


def _cases(cq):
    exp = json.loads((CQ_DIR / f"{cq}.expected.json").read_text(encoding="utf-8"))
    return [pytest.param(c, id=f"{cq}-{i}") for i, c in enumerate(exp["cases"])]


def _params(case):
    p = {"x": case["params"]["x"], "as_of": date.fromisoformat(case["params"]["asOf"]), "hub_ids": []}
    if "y" in case["params"]:
        p["y"] = case["params"]["y"]
        p["limit"] = 50
    return p


@pytest.fixture
def pf(svc):
    return PathFinder(svc, hub_ids=[])


# ---------------------------------------------------------------- 원본 Cypher 대조
@pytest.mark.parametrize("case", _cases("CQ-03"))
def test_cq03_cypher(case, loaded, run_cypher):
    rows = run_cypher((CQ_DIR / "CQ-03.cypher").read_text(encoding="utf-8"), **_params(case))
    got = [[r["listed_id"], r["listed_name"], r["hops"], "|".join(r["path_ids"])] for r in rows]
    assert got == case["expected"]


@pytest.mark.parametrize("case", _cases("CQ-05"))
def test_cq05_cypher(case, loaded, run_cypher):
    rows = run_cypher((CQ_DIR / "CQ-05.cypher").read_text(encoding="utf-8"), **_params(case))
    got = [[r["listed_id"], r["listed_name"], r["hops"], r["side"], "|".join(r["path_ids"])] for r in rows]
    assert got == case["expected"]


@pytest.mark.parametrize("case", _cases("CQ-04"))
def test_cq04_cypher(case, loaded, run_cypher):
    rows = run_cypher((CQ_DIR / "CQ-04.cypher").read_text(encoding="utf-8"), **_params(case))
    got = [[r["hops"], "|".join(r["path_ids"]), "".join(e["traversed"][0] for e in r["edges"]),
            "|".join(e["relation_id"] for e in r["edges"]), "|".join(e["rcept_nos"][0] for e in r["edges"])]
           for r in rows]
    assert got == case["expected"]


# ---------------------------------------------------------------- API 대조
@pytest.mark.parametrize("case", _cases("CQ-03"))
def test_cq03_via_exposure(case, pf):
    """CQ-03 = X 에 (모든 홉 BACKWARD) 출자한 상장사: exposure 의 순수 UPSTREAM 경로."""
    items = pf.exposure(case["params"]["x"], max_hops=3, rel_types=HS, as_of=date.fromisoformat(case["params"]["asOf"]))
    got = []
    for it in items:
        for p in it.paths:
            if all(e.traversed == "BACKWARD" for e in p.edges):
                got.append([it.entity.entity_id, it.entity.name_ko, p.hops, "|".join(reversed(p.node_ids))])
    assert sorted(got, key=lambda r: (r[2], r[0], r[3])) == case["expected"]


@pytest.mark.parametrize("case", _cases("CQ-05"))
def test_cq05_via_exposure(case, pf):
    items = pf.exposure(case["params"]["x"], max_hops=3, rel_types=HS, as_of=date.fromisoformat(case["params"]["asOf"]))
    got = [[it.entity.entity_id, it.entity.name_ko, it.hops, it.side, "|".join(it.paths[0].node_ids)] for it in items]
    assert got == case["expected"]


@pytest.mark.parametrize("case", _cases("CQ-04"))
def test_cq04_via_find_paths(case, pf, svc):
    paths = pf.find_paths(case["params"]["x"], case["params"]["y"], max_hops=4, rel_types=HS,
                          as_of=date.fromisoformat(case["params"]["asOf"]))
    expected = case["expected"]
    if not expected:
        assert paths == []
        return
    assert len(paths) == 1                                 # 노드열별 대표 1개
    p = paths[0]
    assert p.hops == expected[0][0] and "|".join(p.node_ids) == expected[0][1]
    assert "".join(e.traversed[0] for e in p.edges) == expected[0][2]
    # 위치별 대표 + alt 관계의 합 = expected 엣지 수준 경로 전체(평행 출처 2개)
    exp_ids = set().union(*[set(r[3].split("|")) for r in expected])
    got_ids = set().union(*[{e.relation_id, *e.props.get("alt_relation_ids", [])} for e in p.edges])
    assert exp_ids == got_ids
    # 모든 edge evidence_ids 존재(SC-06) + rcept_no 로 풀림
    for e in p.edges:
        assert e.evidence_ids
        assert svc.get_evidence(e.evidence_ids)
    exp_rcepts = {x for r in expected for x in r[4].split("|")}
    got_rcepts = {ev.rcept_no for e in p.edges
                  for ev in svc.get_evidence(e.evidence_ids + e.props.get("alt_evidence_ids", []))}
    assert got_rcepts == exp_rcepts


# ---------------------------------------------------------------- 기타 AC
def test_three_hop_path_and_missing_path(pf):
    ps = pf.find_paths("99990001", "99990008", max_hops=3, rel_types=HS, as_of=LATEST)
    assert [p.node_ids for p in ps] == [["99990001", "99990002", "99990007", "99990008"]]
    assert ps[0].hops == 3 and ps[0].path_id.startswith("path:")
    assert pf.find_paths("99990001", "99990008", max_hops=2, rel_types=HS, as_of=LATEST) == []
    assert pf.find_paths("99990001", "no-such-id", as_of=LATEST) == []
    assert pf.find_paths("99990001", "99990001", as_of=LATEST) == []


@pytest.mark.parametrize("bad", [7, 0, -1, "3", 2.5, True, None])
def test_max_hops_validation(pf, bad):
    with pytest.raises(ValueError):
        pf.find_paths("99990001", "99990002", max_hops=bad)
    with pytest.raises(ValueError):
        pf.exposure("99990001", max_hops=bad)


def test_max_hops_6_allowed(pf):
    pf.find_paths("99990001", "99990008", max_hops=6, rel_types=HS, as_of=LATEST)


def test_unknown_rel_type(pf):
    with pytest.raises(ValueError):
        pf.find_paths("99990001", "99990002", rel_types=["NOPE"])


def test_all_edges_have_evidence(pf):
    for it in pf.exposure("99990002", max_hops=3, as_of=LATEST):
        for p in it.paths:
            assert all(e.evidence_ids for e in p.edges)
            assert p.hops == len(p.edges) == len(p.node_ids) - 1


def test_person_intermediate_excluded(pf):
    """개인(PER)은 경로 중간 노드가 될 수 없다(기본). 끝점이면 허용, 옵션으로 해제 가능."""
    ps = pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST)
    assert all(not any(n.startswith("PER:") for n in p.node_ids[1:-1]) for it in ps for p in it.paths)
    with_p = pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST, exclude_persons=False, listed_only=False)
    ends = [p.node_ids for it in with_p for p in it.paths]
    assert any(n.startswith("PER:") for ns in ends for n in ns[-1:])           # 끝점 개인은 허용


def test_hub_excluded_and_reported(svc):
    base = PathFinder(svc, hub_ids=[]).find_paths("99990003", "99990001", max_hops=2, rel_types=HS, as_of=LATEST)
    assert [p.node_ids for p in base] == [["99990003", "99990002", "99990001"]]
    pf = PathFinder(svc, hub_ids=["99990002"])
    assert pf.find_paths("99990003", "99990001", max_hops=2, rel_types=HS, as_of=LATEST) == []
    assert pf.last_query_info["hub_ids_excluded"] == ["99990002"]
    assert pf.find_paths("99990003", "99990002", max_hops=1, rel_types=HS, as_of=LATEST)   # 허브가 끝점이면 허용


def test_hub_file_loaded(svc, tmp_path):
    f = tmp_path / "hubs.yaml"
    f.write_text("hubs:\n  - entity_id: '99990002'\n    name: x\n", encoding="utf-8")
    assert PathFinder(svc, hub_file=f).hub_ids == ["99990002"]


def test_parallel_sources_both_kept(pf):
    """같은 쌍 타법인출자(UNSPECIFIED) + 최대주주현황(COMMON, holder_role)은 키가 달라 둘 다 후보(D-81, CR-11)."""
    p = pf.find_paths("99990003", "99990001", max_hops=2, rel_types=HS, as_of=LATEST)[0]
    pos2 = p.edges[1]
    assert {pos2.relation_id, *pos2.props["alt_relation_ids"]} == {"rel:0102202510000001", "rel:0102202520000002"}
    assert p.edges[0].props.get("alt_relation_ids") is None


def test_old_snapshot_not_leaking(pf):
    """as_of 2023-12-27: 다솜건설 출자 공시 전 -> 경로 없음, 가온전자 노출에서 다솜건설 제외."""
    assert pf.find_paths("99990005", "99990001", max_hops=4, rel_types=HS, as_of=OLD) == []
    ids = {it.entity.entity_id for it in pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=OLD)}
    assert "99990005" not in ids


def test_min_confidence_after_snapshot(pf):
    """나래화학 엣지(0.93)는 min_confidence 0.95 에서 빠진다(다른 경로가 없으므로 노출에서 제외)."""
    ids = {it.entity.entity_id for it in pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST)}
    assert "99990004" in ids
    ids = {it.entity.entity_id for it in
           pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST, min_confidence=0.95)}
    assert "99990004" not in ids


def test_exposure_order_limit_and_listed_only(pf):
    items = pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST)
    assert [i.hops for i in items] == sorted(i.hops for i in items)
    assert len(pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST, limit=1)) == 1
    all_ents = pf.exposure("99990002", max_hops=3, rel_types=HS, as_of=LATEST, listed_only=False)
    assert len(all_ents) >= len(items)
    assert all(len(i.paths) <= 3 for i in all_ents)
