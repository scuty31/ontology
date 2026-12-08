"""T-22 QA: F-12 PathFinder 보강 테스트(경계·인젝션·불변식·리뷰 한계 판정용). 테스트 인스턴스(7688), mini_graph 픽스처."""
from __future__ import annotations

import logging
import math
from datetime import date

import pytest

from kgraph.query import paths as paths_mod
from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

pytestmark = pytest.mark.neo4j

HS = ["HOLDS_SHARES"]
LATEST = date(2026, 12, 1)
OLD = date(2023, 12, 27)


@pytest.fixture
def pf(svc):
    return PathFinder(svc, hub_ids=[])


def _all_paths(pf, x, **kw):
    return [p for it in pf.exposure(x, **kw) for p in it.paths]


# ---------------------------------------------------------------- 입력 검증·인젝션
@pytest.mark.parametrize("bad", ["3", "3]-()-[*1..3", "1..9", "3; MATCH (n) DETACH DELETE n", 7, 100, 0, -5,
                                 True, False, None, 3.0, [3], float("nan")])
def test_max_hops_bad_values_raise_before_query(pf, bad):
    pf.last_query_info = {}
    with pytest.raises(ValueError):
        pf.find_paths("99990001", "99990002", max_hops=bad)
    with pytest.raises(ValueError):
        pf.exposure("99990001", max_hops=bad)
    assert pf.last_query_info == {}          # 질의를 보내기 전에 거절


@pytest.mark.parametrize("ok", [1, 2, 6])
def test_max_hops_boundaries_ok(pf, ok):
    pf.find_paths("99990001", "99990008", max_hops=ok, as_of=LATEST)
    pf.exposure("99990001", max_hops=ok, as_of=LATEST)


def test_rel_types_injection_rejected(pf):
    for bad in (["HOLDS_SHARES|X) DETACH DELETE n //"], ["HOLDS_SHARES]-(m) RETURN 1 //"], ["holds_shares"]):
        with pytest.raises(ValueError):
            pf.find_paths("99990001", "99990002", rel_types=bad)
        with pytest.raises(ValueError):
            pf.exposure("99990001", rel_types=bad)


def test_id_parameters_are_bound_not_interpolated(pf, svc):
    evil = "x'}) DETACH DELETE n //"
    assert pf.find_paths(evil, "99990001", as_of=LATEST) == []
    assert pf.find_paths("99990001", evil, as_of=LATEST) == []
    assert pf.exposure(evil, as_of=LATEST) == []
    assert svc._run("MATCH (n:Entity) RETURN count(n) AS c")[0]["c"] == 18       # 픽스처 엔터티 수 불변


def test_edge_args(pf):
    with pytest.raises(ValueError):
        pf.find_paths("99990001", "99990008", limit=0, as_of=LATEST)
    with pytest.raises(ValueError):
        pf.find_paths("99990001", "99990008", limit=-1, as_of=LATEST)
    with pytest.raises(ValueError):
        pf.exposure("99990001", limit=0, as_of=LATEST)
    assert pf.exposure("no-such", as_of=LATEST) == []
    assert len(pf.find_paths("99990001", "99990008", max_hops=3, limit=1, as_of=LATEST)) == 1
    pf.find_paths("99990001", "99990008", as_of=None)            # as_of 기본(오늘) 동작


# ---------------------------------------------------------------- 불변식
def test_no_duplicate_nodes_any_type_deep(pf):
    for x in ("99990001", "99990002", "99990005", "99990008"):
        for p in _all_paths(pf, x, max_hops=6, as_of=LATEST, listed_only=False, exclude_persons=False):
            assert len(set(p.node_ids)) == len(p.node_ids), p.node_ids
    for p in pf.find_paths("99990001", "99990008", max_hops=6, as_of=LATEST):
        assert len(set(p.node_ids)) == len(p.node_ids)


def test_path_structure_invariants(pf):
    ps = pf.find_paths("99990003", "99990008", max_hops=5, as_of=LATEST)
    assert ps
    for p in ps:
        assert p.node_ids[0] == "99990003" and p.node_ids[-1] == "99990008"
        assert p.hops == len(p.edges) == len(p.node_ids) - 1
        for i, e in enumerate(p.edges):
            a, b = p.node_ids[i], p.node_ids[i + 1]
            assert {e.src_id, e.dst_id} == {a, b}
            assert e.traversed == ("FORWARD" if e.src_id == a else "BACKWARD")
            assert e.evidence_ids                                   # SC-06
        assert p.score == pytest.approx(math.prod(e.confidence for e in p.edges))
    keys = [(p.hops, -p.score, p.node_ids) for p in ps]
    assert keys == sorted(keys)                                    # 정렬 계약
    assert len({p.path_id for p in ps}) == len(ps)


def test_deterministic(pf):
    a = pf.find_paths("99990001", "99990008", max_hops=4, as_of=LATEST)
    b = pf.find_paths("99990001", "99990008", max_hops=4, as_of=LATEST)
    assert [p.model_dump() for p in a] == [p.model_dump() for p in b]


def test_visibility_applied_to_every_edge_both_times(pf):
    for as_of in (LATEST, OLD):
        for p in _all_paths(pf, "99990002", max_hops=4, as_of=as_of, listed_only=False, exclude_persons=False):
            for e in p.edges:
                assert e.props["disclosed_at"] <= as_of
                assert e.props["valid_to"] is None or e.props["valid_to"] > as_of


# ---------------------------------------------------------------- 허브·개인
def test_hub_never_intermediate_in_exposure_and_may_be_endpoint(svc):
    hub = PathFinder(svc, hub_ids=["99990002"])
    for x in ("99990001", "99990003", "99990008"):
        for p in _all_paths(hub, x, max_hops=4, as_of=LATEST, listed_only=False):
            assert "99990002" not in p.node_ids[1:-1]
    ends = {it.entity.entity_id for it in hub.exposure("99990001", max_hops=1, rel_types=HS, as_of=LATEST)}
    assert "99990002" in ends                                      # 끝점 허용
    assert hub.last_query_info["hub_ids_excluded"] == ["99990002"]


def test_hub_as_start_is_allowed(svc):
    hub = PathFinder(svc, hub_ids=["99990002"])
    ps = hub.find_paths("99990002", "99990008", max_hops=3, rel_types=HS, as_of=LATEST)
    assert [p.node_ids for p in ps] == [["99990002", "99990007", "99990008"]]


def test_person_intermediate_toggle_and_endpoint(pf):
    ps = pf.find_paths("PER:a1a1a1a1a1a1", "99990002", max_hops=2, rel_types=HS, as_of=LATEST)
    assert [p.node_ids for p in ps] == [["PER:a1a1a1a1a1a1", "99990001", "99990002"]]   # 개인이 시작점
    ps = pf.find_paths("99990002", "PER:a2a2a2a2a2a2", max_hops=2, rel_types=HS, as_of=LATEST)
    assert ps                                                       # 개인이 끝점
    # 두 개인 사이(중간은 기업): 허용
    assert pf.find_paths("PER:a1a1a1a1a1a1", "PER:a2a2a2a2a2a2", max_hops=2, rel_types=HS, as_of=LATEST)
    # 개인이 중간이어야만 닿는 경로: 99990001 <-a1-> ... a1 는 99990001 만 보유, 중간 개인 경로는 존재하지 않아야 한다
    for p in _all_paths(pf, "99990001", max_hops=4, as_of=LATEST, listed_only=False):
        assert not any(n.startswith("PER:") for n in p.node_ids[1:-1])


# ---------------------------------------------------------------- 평행 관계·스냅샷 키(CR-11)
def test_parallel_two_sources_both_survive_and_older_snapshot_does_not(pf):
    p = pf.find_paths("99990001", "99990002", max_hops=1, rel_types=HS, as_of=LATEST)[0]
    e = p.edges[0]
    ids = {e.relation_id, *e.props["alt_relation_ids"]}
    assert ids == {"rel:0102202510000001", "rel:0102202520000002"}
    assert "rel:0102202210000001" not in ids                         # 2022 스냅샷은 같은 키의 과거 건
    assert len(e.props["alt_evidence_ids"]) >= 1
    assert set(e.props["alt_evidence_ids"]).isdisjoint(e.evidence_ids)


def test_parallel_old_snapshot_single_edge(pf):
    p = pf.find_paths("99990001", "99990002", max_hops=1, rel_types=HS, as_of=OLD)[0]
    assert p.edges[0].relation_id == "rel:0102202210000001"
    assert "alt_relation_ids" not in p.edges[0].props


def test_representative_is_one_of_two_sources_and_deterministic(pf):
    reps = {pf.find_paths("99990001", "99990002", max_hops=1, rel_types=HS, as_of=LATEST)[0].edges[0].relation_id
            for _ in range(3)}
    assert len(reps) == 1


def test_mixed_rel_types_parallel_representative(pf):
    """rel_types=None 에서 서로 다른 유형 평행 엣지: confidence 최대가 대표(권고 사항 판정용 동작 고정)."""
    ps = pf.find_paths("99990005", "99990008", max_hops=1, as_of=LATEST)
    assert len(ps) == 1
    e = ps[0].edges[0]
    assert e.rel_type == "HOLDS_SHARES" and e.confidence == 1.0
    assert set(e.props["alt_relation_ids"]) == {"rel:0508202560000001", "rel:0508202570000001"}
    only = pf.find_paths("99990005", "99990008", max_hops=1, rel_types=["GUARANTEES"], as_of=LATEST)[0].edges[0]
    assert only.rel_type == "GUARANTEES" and "alt_relation_ids" not in only.props


def test_min_confidence_filters_alts_and_paths(pf):
    e = pf.find_paths("99990005", "99990008", max_hops=1, as_of=LATEST, min_confidence=0.85)[0].edges[0]
    assert e.props["alt_relation_ids"] == ["rel:0508202560000001"]       # 0.8 CREDIT_ENHANCEMENT 은 탈락
    e = pf.find_paths("99990005", "99990008", max_hops=1, as_of=LATEST, min_confidence=0.9)[0].edges[0]
    assert "alt_relation_ids" not in e.props
    assert pf.find_paths("99990004", "99990008", max_hops=1, rel_types=HS, as_of=LATEST, min_confidence=0.95) == []
    assert pf.find_paths("99990004", "99990008", max_hops=1, rel_types=HS, as_of=LATEST, min_confidence=0.93)


# ---------------------------------------------------------------- side 판정(최소 홉 경로만)
def test_side_values(pf):
    items = {i.entity.entity_id: i for i in pf.exposure("99990004", max_hops=3, rel_types=HS, as_of=LATEST)}
    assert items["99990005"].side == "MIXED"                          # 04 -> 08 <- 05
    up = {i.entity.entity_id: i for i in pf.exposure("99990008", max_hops=3, rel_types=HS, as_of=LATEST)}
    assert up["99990005"].side == "UPSTREAM" and up["99990005"].hops == 1
    down = {i.entity.entity_id: i for i in pf.exposure("99990001", max_hops=3, rel_types=HS, as_of=LATEST)}
    assert down["99990002"].side == "DOWNSTREAM" and down["99990002"].hops == 1


def test_exposure_hops_is_minimum_and_paths_sorted(pf):
    for it in pf.exposure("99990001", max_hops=6, as_of=LATEST):
        assert it.hops == min(p.hops for p in it.paths) == it.paths[0].hops
        assert len(it.paths) <= 3
        assert it.entity.entity_id != "99990001"
        assert all(p.node_ids[-1] == it.entity.entity_id for p in it.paths)


# ---------------------------------------------------------------- 행 상한
def test_row_cap_truncation_reported(svc, monkeypatch, caplog):
    monkeypatch.setattr(paths_mod, "MAX_PATH_ROWS", 2)
    pf = PathFinder(svc, hub_ids=[])
    with caplog.at_level(logging.WARNING):
        pf.exposure("99990001", max_hops=6, as_of=LATEST, listed_only=False, exclude_persons=False)
    assert pf.last_query_info["truncated"] is True and pf.last_query_info["rows"] == 2
    assert any("상한" in r.message for r in caplog.records)
    monkeypatch.setattr(paths_mod, "MAX_PATH_ROWS", 20000)
    pf.exposure("99990001", max_hops=2, as_of=LATEST)
    assert pf.last_query_info["truncated"] is False


# ---------------------------------------------------------------- service.py 비공개 헬퍼 의존
def test_private_helpers_still_present():
    for name in ("_run", "_edge", "_entity", "_check_rel_types"):
        assert callable(getattr(GraphService, name)), name
    from kgraph.query import service
    assert hasattr(service, "_as_date") and "$as_of" in service._VISIBLE


def test_visible_clause_matches_service_semantics(pf, svc):
    """GraphService.get_relations 가시성과 경로 엣지 가시성이 같은 집합을 낸다(헬퍼 변경 감지)."""
    for as_of in (LATEST, OLD):
        p = pf.find_paths("99990002", "99990007", max_hops=1, rel_types=HS, as_of=as_of)
        rels = svc._run("MATCH (:Entity {entity_id:'99990002'})-[r:HOLDS_SHARES]->(:Entity {entity_id:'99990007'}) "
                        "WHERE r.disclosed_at <= $d AND (r.valid_to IS NULL OR r.valid_to > $d) "
                        "RETURN r.relation_id AS rid", d=as_of)
        got = {p[0].edges[0].relation_id} if p else set()
        assert got <= {r["rid"] for r in rels}
        assert bool(p) == bool(rels)
