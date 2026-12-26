"""T-55 QA: F-12 P-1 확장(sides·min_share_ratio·offset·limit 상한·MEMBER_OF_GROUP 기본 제외) 보강. 7688, mini_graph."""
from __future__ import annotations

from datetime import date

import pytest

from kgraph.query.paths import MAX_EXPOSURE_LIMIT, MAX_PATH_LIMIT, PathFinder

pytestmark = pytest.mark.neo4j

LATEST = date(2026, 12, 1)
KEYS = {"rows", "truncated", "result_candidates", "result_limited"}


@pytest.fixture
def pf(svc):
    return PathFinder(svc, hub_ids=[])


def _ids(items):
    return [i.entity.entity_id for i in items]


def test_u1_defaults_equal_explicit_all(pf):
    base = pf.exposure("99990001", max_hops=3, as_of=LATEST)
    full = pf.exposure("99990001", max_hops=3, as_of=LATEST, sides=["UPSTREAM", "DOWNSTREAM", "MIXED"],
                       min_share_ratio=0, offset=0)
    assert [i.model_dump() for i in base] == [i.model_dump() for i in full]
    assert base


def test_u2_sides_subset(pf):
    base = pf.exposure("99990002", max_hops=3, as_of=LATEST)
    for side in ("UPSTREAM", "DOWNSTREAM", "MIXED"):
        got = pf.exposure("99990002", max_hops=3, as_of=LATEST, sides=[side])
        assert {i.side for i in got} <= {side}
        assert _ids(got) == [i.entity.entity_id for i in base if i.side == side]
    two = pf.exposure("99990002", max_hops=3, as_of=LATEST, sides=["UPSTREAM", "DOWNSTREAM"])
    assert {i.side for i in two} <= {"UPSTREAM", "DOWNSTREAM"}


def test_u3_share_filter_boundary_and_paths(pf):
    base = pf.exposure("99990008", max_hops=3, as_of=LATEST, rel_types=["HOLDS_SHARES"])
    assert base
    def minshare(item):
        return [min(e.props.get("share_ratio") for e in p.edges) for p in item.paths]
    # 경계: 같은 값 통과, 초과값 탈락
    got10 = pf.exposure("99990008", max_hops=3, as_of=LATEST, rel_types=["HOLDS_SHARES"], min_share_ratio=10)
    assert all(m >= 10 for i in got10 for m in minshare(i))
    got100 = pf.exposure("99990008", max_hops=3, as_of=LATEST, rel_types=["HOLDS_SHARES"], min_share_ratio=100)
    assert len(got100) < len(base)
    # hops 는 통과한 경로의 최소 홉, side 는 통과한 최소 홉 경로의 방향(F-12 "거르기 규칙", T-108)
    for i in got10:
        dirs = {e.traversed for p in i.paths if p.hops == i.hops for e in p.edges}
        assert (i.hops, i.side) == (i.paths[0].hops, {"BACKWARD": "UPSTREAM", "FORWARD": "DOWNSTREAM"}.get("".join(dirs), "MIXED"))
    assert len(got10) <= len(base)
    # 0 = 전부
    zero = pf.exposure("99990008", max_hops=3, as_of=LATEST, rel_types=["HOLDS_SHARES"], min_share_ratio=0)
    assert _ids(zero) == _ids(base)


def test_u3_unknown_share_edge_excluded_when_positive(pf):
    # 99990002 -> UNR:9a1b... 100.0 은 숫자. 숫자 없는 엣지(비 HOLDS_SHARES)는 무관해야 함
    base = pf.exposure("99990005", max_hops=2, as_of=LATEST, listed_only=False)
    f = pf.exposure("99990005", max_hops=2, as_of=LATEST, listed_only=False, min_share_ratio=1)
    # 비-HOLDS_SHARES 만으로 된 경로는 살아남는다
    ids_nonhs = {i.entity.entity_id for i in base for p in i.paths if all(e.rel_type != "HOLDS_SHARES" for e in p.edges)}
    assert ids_nonhs <= set(_ids(f))


def test_u4_pages_stitch(pf):
    full = pf.exposure("99990001", max_hops=3, as_of=LATEST, listed_only=False, limit=500)
    n = pf.last_query_info["result_candidates"]
    assert n == len(full) and n >= 3
    stitched = []
    for off in range(0, n, 2):
        stitched += pf.exposure("99990001", max_hops=3, as_of=LATEST, listed_only=False, limit=2, offset=off)
        assert pf.last_query_info["result_candidates"] == n
        assert pf.last_query_info["result_limited"] == (n > off + 2)
    assert _ids(stitched) == _ids(full)
    assert pf.exposure("99990001", max_hops=3, as_of=LATEST, listed_only=False, offset=n) == []
    assert pf.last_query_info["result_limited"] is False
    assert pf.exposure("99990001", max_hops=3, as_of=LATEST, listed_only=False, offset=20000) == []


def test_u4_find_paths_pages(pf):
    full = pf.find_paths("99990001", "99990008", max_hops=4, as_of=LATEST, limit=50)
    n = pf.last_query_info["result_candidates"]
    assert n == len(full)
    got = []
    for off in range(n):
        got += pf.find_paths("99990001", "99990008", max_hops=4, as_of=LATEST, limit=1, offset=off)
    assert [p.path_id for p in got] == [p.path_id for p in full]
    assert pf.find_paths("99990001", "99990008", max_hops=4, as_of=LATEST, offset=n) == []


def test_u5_candidates_after_filter_and_early_return_keys(pf):
    pf.exposure("99990008", max_hops=3, as_of=LATEST, rel_types=["HOLDS_SHARES"], min_share_ratio=100)
    cand = pf.last_query_info["result_candidates"]
    got = pf.exposure("99990008", max_hops=3, as_of=LATEST, rel_types=["HOLDS_SHARES"], min_share_ratio=100, limit=500)
    assert cand == len(got)
    pf.find_paths("99990001", "99990001", as_of=LATEST)
    assert KEYS <= set(pf.last_query_info)
    pf.exposure("no-such", as_of=LATEST)
    assert KEYS <= set(pf.last_query_info) and pf.last_query_info["result_candidates"] == 0
    pf.find_paths("99990001", "99990008", max_hops=1, as_of=LATEST)
    assert KEYS <= set(pf.last_query_info)


@pytest.mark.parametrize("kw", [
    {"offset": -1}, {"offset": 20001}, {"limit": 0}, {"limit": -3}, {"limit": MAX_EXPOSURE_LIMIT + 1},
    {"min_share_ratio": -0.1}, {"min_share_ratio": 100.1}, {"sides": ["OUT"]}, {"sides": ["UPSTREAM", "x"]},
])
def test_u6_exposure_invalid(pf, kw):
    with pytest.raises(ValueError):
        pf.exposure("99990001", as_of=LATEST, **kw)


@pytest.mark.parametrize("kw", [{"offset": -1}, {"offset": 20001}, {"limit": 0}, {"limit": MAX_PATH_LIMIT + 1}])
def test_u6_paths_invalid(pf, kw):
    with pytest.raises(ValueError):
        pf.find_paths("99990001", "99990008", as_of=LATEST, **kw)


def test_u6_limit_upper_bounds_accepted(pf):
    pf.exposure("99990001", as_of=LATEST, limit=MAX_EXPOSURE_LIMIT)
    pf.find_paths("99990001", "99990008", as_of=LATEST, limit=MAX_PATH_LIMIT)


def test_u7_member_of_group_default_excluded(pf):
    default = pf.exposure("99990001", max_hops=2, as_of=LATEST, listed_only=False)
    assert all(e.rel_type != "MEMBER_OF_GROUP" for i in default for p in i.paths for e in p.edges)
    assert "GRP:G9001" not in _ids(default)
    explicit = pf.exposure("99990001", max_hops=2, as_of=LATEST, listed_only=False, rel_types=["MEMBER_OF_GROUP"])
    assert "GRP:G9001" in _ids(explicit)
    empty = pf.exposure("99990001", max_hops=2, as_of=LATEST, listed_only=False, rel_types=[])
    assert _ids(empty) == _ids(default)
    p_def = pf.find_paths("99990001", "GRP:G9001", max_hops=2, as_of=LATEST)
    p_exp = pf.find_paths("99990001", "GRP:G9001", max_hops=2, as_of=LATEST, rel_types=["MEMBER_OF_GROUP"])
    assert p_def == [] and len(p_exp) == 1
