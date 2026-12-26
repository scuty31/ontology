"""T-106 R6: 압축 질의(QPP 중간 노드 거르기·양끝 전개·노드열 묶음)가 T-106 이전 질의와 같은 결과를 내는지.

- 7688(mini_graph) 동등성: `LegacyPathFinder` 는 T-106 이전 `_fetch_rows`·`_group_by_nodes` 사본(관계 단위 경로 행)이다.
  같은 입력에 대해 반환값 전체(model_dump)와 `last_query_info` 가 같아야 한다.
- 비DB(가짜 세션): 레코드 해석, 행 상한 폴백, 묶음 행/경로 행 그룹 동등성, 질의마다 변환표 초기화, 질의 문자열 구조.
"""
from __future__ import annotations

from datetime import date
from itertools import permutations
from typing import Any
from unittest.mock import Mock

import pytest

from kgraph.query import paths as paths_mod
from kgraph.query.paths import (
    MAX_PATH_ROWS, PathFinder, _decode_compact, _exposure_query, _legacy_query, _paths_query, _row_weight,
)
from kgraph.query.service import _VISIBLE, GraphService

LATEST = date(2026, 12, 1)
OLD = date(2023, 12, 27)
NODES = ["99990001", "99990002", "99990003", "99990004", "99990005", "99990007", "99990008", "99990009",
         "99990010", "PER:a1a1a1a1a1a1", "GRP:G9001", "UNR:9a1b2c3d4e5f"]


class LegacyPathFinder(PathFinder):
    """T-106 이전 구현 사본(src/kgraph/query/paths.py @ b4e3e2b 의 _fetch_rows·_group_by_nodes)."""

    def _fetch_rows(self, compact_query, legacy, params, exclude_persons, as_of):   # noqa: ARG002
        match, extra_where = legacy
        person = "NOT n:Person AND " if exclude_persons else ""
        query = (
            f"{match} WHERE {extra_where}all(r IN relationships(p) WHERE {_VISIBLE}) "
            f"AND all(n IN nodes(p)[1..-1] WHERE {person}NOT n.entity_id IN $hub_ids) "
            "AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..]) "
            "RETURN [n IN nodes(p) | n.entity_id] AS path_ids, "
            "[r IN relationships(p) | {rel_type: type(r), src_id: startNode(r).entity_id, "
            "dst_id: endNode(r).entity_id, props: properties(r)}] AS edges "
            "LIMIT $row_cap")
        rows = self._svc._run(query, as_of=as_of, hub_ids=self.hub_ids, row_cap=paths_mod.MAX_PATH_ROWS + 1,
                              **params)
        truncated = len(rows) > paths_mod.MAX_PATH_ROWS
        if truncated:
            rows = rows[:paths_mod.MAX_PATH_ROWS]
        self.last_query_info = {
            "hub_ids_excluded": list(self.hub_ids), "persons_excluded_as_intermediate": exclude_persons,
            "as_of": as_of, "rows": len(rows), "truncated": truncated,
        }
        return rows

    def _group_by_nodes(self, rows):
        grouped: dict = {}
        for row in rows:
            ns = tuple(row["path_ids"])
            slots = grouped.setdefault(ns, [{} for _ in range(len(ns) - 1)])
            for i, er in enumerate(row["edges"]):
                trav = "FORWARD" if er["src_id"] == ns[i] else "BACKWARD"
                edge = self._svc._edge(er, trav)
                slots[i].setdefault(edge.relation_id, edge)
        return {ns: [list(s.values()) for s in slots] for ns, slots in grouped.items()}


def _dump(result):
    return [x.model_dump(mode="json") for x in result]


def _same(new: PathFinder, old: PathFinder, call):
    got, want = call(new), call(old)
    assert _dump(got) == _dump(want)
    assert new.last_query_info == old.last_query_info
    return got


# ====================================================================== 7688 mini_graph 동등성
EXPOSURE_CASES = [
    {},                                                     # 기본 인자(as_of 없음 = 오늘)
    {"as_of": LATEST}, {"as_of": OLD},
    {"rel_types": ["HOLDS_SHARES"], "as_of": LATEST},
    {"rel_types": ["HOLDS_SHARES", "MEMBER_OF_GROUP"], "as_of": LATEST},      # MEMBER_OF_GROUP 명시 요청
    {"rel_types": list(paths_mod.get_args(paths_mod.RelType)), "as_of": LATEST, "max_hops": 6},
    {"min_confidence": 0.9, "as_of": LATEST},
    {"min_share_ratio": 10.0, "as_of": LATEST},
    {"limit": 1, "offset": 1, "as_of": LATEST},
    {"limit": paths_mod.MAX_EXPOSURE_LIMIT, "offset": MAX_PATH_ROWS, "as_of": LATEST},
    {"exclude_persons": False, "listed_only": False, "as_of": LATEST, "max_hops": 4},
    {"listed_only": False, "as_of": LATEST, "sides": ["UPSTREAM", "MIXED"]},
    {"max_hops": 1, "as_of": LATEST},
    {"max_hops": 6, "as_of": LATEST, "listed_only": False, "exclude_persons": False},
]
PATH_CASES = [
    {},
    {"as_of": LATEST}, {"as_of": OLD},
    {"rel_types": ["HOLDS_SHARES"], "as_of": LATEST},
    {"rel_types": ["HOLDS_SHARES", "MEMBER_OF_GROUP"], "as_of": LATEST},
    {"rel_types": list(paths_mod.get_args(paths_mod.RelType)), "as_of": LATEST, "max_hops": 6},
    {"min_confidence": 0.9, "as_of": LATEST},
    {"limit": 1, "offset": 1, "as_of": LATEST},
    {"limit": paths_mod.MAX_PATH_LIMIT, "offset": MAX_PATH_ROWS, "as_of": LATEST},
    {"exclude_persons": False, "as_of": LATEST},
    {"max_hops": 1, "as_of": LATEST},
    {"max_hops": 2, "as_of": LATEST},
    {"max_hops": 3, "as_of": LATEST, "exclude_persons": False},
    {"max_hops": 5, "as_of": LATEST, "rel_types": ["HOLDS_SHARES", "MEMBER_OF_GROUP", "GUARANTEES"]},
    {"max_hops": 6, "as_of": LATEST, "exclude_persons": False},
]


@pytest.mark.neo4j
@pytest.mark.parametrize("hub_ids", [[], ["99990002"], ["99990001", "99990007"]])
@pytest.mark.parametrize("kw", EXPOSURE_CASES)
def test_exposure_equals_legacy(svc, kw, hub_ids):
    new, old = PathFinder(svc, hub_ids=hub_ids), LegacyPathFinder(svc, hub_ids=hub_ids)
    nonempty = 0
    for x in NODES + ["NO_SUCH_ID"]:
        nonempty += bool(_same(new, old, lambda f, x=x: f.exposure(x, **kw)))
    if not kw.get("offset") and kw.get("max_hops", 3) > 1:
        assert nonempty > 0          # 비교가 빈 결과끼리만 이뤄지지 않았음


@pytest.mark.neo4j
@pytest.mark.parametrize("hub_ids", [[], ["99990002"]])
@pytest.mark.parametrize("kw", PATH_CASES)
def test_find_paths_equals_legacy(svc, kw, hub_ids):
    new, old = PathFinder(svc, hub_ids=hub_ids), LegacyPathFinder(svc, hub_ids=hub_ids)
    nonempty = 0
    for a, b in permutations(NODES, 2):
        nonempty += bool(_same(new, old, lambda f, a=a, b=b: f.find_paths(a, b, **kw)))
    _same(new, old, lambda f: f.find_paths("NO_SUCH_ID", "99990001", **kw))
    if not kw.get("offset"):
        assert nonempty > 0


@pytest.mark.neo4j
def test_longer_paths_cover_both_halves(svc):
    """양끝 전개(UNION 뒤쪽)로만 나오는 길이(> ceil(hops/2))의 경로가 실제로 비교되었는지."""
    new, old = PathFinder(svc, hub_ids=[]), LegacyPathFinder(svc, hub_ids=[])
    hops_seen = set()
    for a, b in permutations(NODES, 2):
        got = _same(new, old, lambda f, a=a, b=b: f.find_paths(a, b, max_hops=6, as_of=LATEST, limit=50,
                                                               exclude_persons=False))
        hops_seen |= {p.hops for p in got}
    assert max(hops_seen) >= 4, hops_seen


@pytest.mark.neo4j
@pytest.mark.parametrize("cap", [1, 2, 5])
def test_row_cap_fallback_equals_legacy(svc, monkeypatch, cap):
    """행 상한을 넘으면 구 질의로 다시 받아 구 동작(LIMIT·truncated·rows)을 그대로 따른다."""
    monkeypatch.setattr(paths_mod, "MAX_PATH_ROWS", cap)
    new, old = PathFinder(svc, hub_ids=[]), LegacyPathFinder(svc, hub_ids=[])
    truncated = 0
    for x in NODES:
        _same(new, old, lambda f, x=x: f.exposure(x, max_hops=6, as_of=LATEST, listed_only=False,
                                                  exclude_persons=False))
        truncated += new.last_query_info["truncated"]
    for a, b in permutations(NODES[:6], 2):
        _same(new, old, lambda f, a=a, b=b: f.find_paths(a, b, max_hops=6, as_of=LATEST, exclude_persons=False))
    assert truncated > 0


@pytest.mark.neo4j
def test_rows_count_is_relationship_level(svc):
    """last_query_info["rows"] 는 묶기 전 관계 단위 경로 행 수(구 질의 행 수)와 같다 — 평행 관계가 있는 경우 포함."""
    new, old = PathFinder(svc, hub_ids=[]), LegacyPathFinder(svc, hub_ids=[])
    types = "|".join(paths_mod.DEFAULT_TRAVERSAL_TYPES)
    match = f"MATCH (x:Entity {{entity_id: $x}}) MATCH p = (x)-[:{types}*1..4]-(y:Entity)"
    grouped_less = 0
    for x, as_of in ((x, d) for x in NODES for d in (LATEST, OLD)):
        args = ((match, "y <> x AND "), {"x": x}, False, as_of)
        rows = new._fetch_rows(_exposure_query(types, 4, "Entity", False), *args)
        old_rows = old._fetch_rows(None, *args)
        assert sum(_row_weight(r) for r in rows) == len(old_rows) == new.last_query_info["rows"]
        assert sorted({tuple(r["path_ids"]) for r in rows}) == sorted({tuple(r["path_ids"]) for r in old_rows})
        grouped_less += len(rows) < len(old_rows)
    assert grouped_less > 0          # 평행 관계로 묶음 행 수 < 관계 단위 행 수인 경우가 실제로 있었음


# ====================================================================== 비DB(가짜 세션)
def _rel(key, rid, src, dst, conf=0.9, rel_type="HOLDS_SHARES"):
    return {"key": key, "rel_type": rel_type, "src_id": src, "dst_id": dst,
            "props": {"relation_id": rid, "confidence": conf, "method": "STRUCTURED_API", "evidence_ids": [f"ev:{rid}"],
                      "basis_date": None, "disclosed_at": None, "share_ratio": 12.5}}


def test_decode_compact_resolves_slots_and_passes_legacy_rows():
    r1, r2, r3 = _rel("k1", "rel:1", "A", "B"), _rel("k2", "rel:2", "A", "B"), _rel("k3", "rel:3", "C", "B")
    rec = {"groups": [{"path_ids": ["A", "B", "C"], "n": 2, "slots": [["k1", "k2"], ["k3"]]}], "rels": [r1, r2, r3]}
    legacy_row = {"path_ids": ["A", "B"], "edges": [r1]}
    rows = _decode_compact([rec, legacy_row])
    assert rows[0] == {"path_ids": ["A", "B", "C"], "n": 2, "slots": [[r1, r2], [r3]]}
    assert rows[1] is legacy_row
    assert [_row_weight(r) for r in rows] == [2, 1]
    assert _decode_compact([]) == []


def _fake_svc(responses: list[list[dict[str, Any]]]):
    svc = Mock()
    svc._run.side_effect = list(responses)
    svc._edge = GraphService._edge
    svc._check_rel_types = GraphService._check_rel_types
    return svc


def test_fetch_rows_uses_compact_only_within_cap():
    rec = {"groups": [{"path_ids": ["A", "B"], "n": 3, "slots": [["k1", "k2", "k3"]]}],
           "rels": [_rel("k1", "rel:1", "A", "B"), _rel("k2", "rel:2", "B", "A"), _rel("k3", "rel:3", "A", "B")]}
    svc = _fake_svc([[rec]])
    f = PathFinder(svc, hub_ids=["H"])
    rows = f._fetch_rows("COMPACT", ("MATCH p = (a)-[*1..2]-(b)", ""), {"src": "A"}, True, LATEST)
    assert svc._run.call_count == 1
    assert svc._run.call_args.args[0] == "COMPACT"
    assert svc._run.call_args.kwargs == {"as_of": LATEST, "hub_ids": ["H"], "row_cap": MAX_PATH_ROWS + 1,
                                         "src": "A"}
    assert f.last_query_info == {"hub_ids_excluded": ["H"], "persons_excluded_as_intermediate": True,
                                 "as_of": LATEST, "rows": 3, "truncated": False}
    assert len(rows) == 1 and len(rows[0]["slots"][0]) == 3


@pytest.mark.parametrize("cap,legacy_n,truncated", [(2, 3, True), (2, 2, False)])
def test_fetch_rows_falls_back_to_legacy_over_cap(monkeypatch, cap, legacy_n, truncated):
    monkeypatch.setattr(paths_mod, "MAX_PATH_ROWS", cap)
    rec = {"groups": [{"path_ids": ["A", "B"], "n": 3, "slots": [["k1", "k2", "k3"]]}],
           "rels": [_rel("k1", "rel:1", "A", "B"), _rel("k2", "rel:2", "A", "B"), _rel("k3", "rel:3", "A", "B")]}
    legacy_rows = [{"path_ids": ["A", "B"], "edges": [_rel(f"k{i}", f"rel:{i}", "A", "B")]} for i in range(legacy_n)]
    svc = _fake_svc([[rec], legacy_rows])
    f = PathFinder(svc, hub_ids=[])
    match = "MATCH (x:Entity {entity_id: $x}) MATCH p = (x)-[:HOLDS_SHARES*1..3]-(y:Listed)"
    rows = f._fetch_rows("COMPACT", (match, "y <> x AND "), {"x": "A"}, False, LATEST)
    assert svc._run.call_count == 2
    assert svc._run.call_args.args[0] == _legacy_query(match, "y <> x AND ", False)
    assert f.last_query_info["truncated"] is truncated
    assert f.last_query_info["rows"] == len(rows) == min(legacy_n, cap)


def test_group_by_nodes_slots_equal_edge_rows():
    """묶음 행 1개 = 관계 조합만큼의 경로 행. 두 형식의 그룹 결과(후보 엣지·방향·순서 무관 집합)가 같다."""
    a1, a2 = _rel("k1", "rel:1", "A", "B"), _rel("k2", "rel:2", "B", "A", conf=0.5)
    b1 = _rel("k3", "rel:3", "C", "B")
    svc = _fake_svc([])
    f = PathFinder(svc, hub_ids=[])
    grouped_rows = [{"path_ids": ["A", "B", "C"], "n": 2, "slots": [[a1, a2], [b1]]}]
    edge_rows = [{"path_ids": ["A", "B", "C"], "edges": [a1, b1]}, {"path_ids": ["A", "B", "C"], "edges": [a2, b1]}]
    g_new, g_old = f._group_by_nodes(grouped_rows), LegacyPathFinder(svc, hub_ids=[])._group_by_nodes(edge_rows)
    norm = lambda g: {ns: [sorted((e.model_dump_json() for e in s)) for s in slots] for ns, slots in g.items()}  # noqa: E731
    assert norm(g_new) == norm(g_old)
    assert [e.traversed for e in g_new[("A", "B", "C")][0]] == ["FORWARD", "BACKWARD"]
    assert g_new[("A", "B", "C")][1][0].traversed == "BACKWARD"
    assert f._paths(grouped_rows, 0.0)[0].model_dump() == LegacyPathFinder(svc, hub_ids=[])._paths(edge_rows, 0.0)[0].model_dump()


def test_edge_memo_is_per_query_not_across_calls():
    rec = {"groups": [{"path_ids": ["A", "B"], "n": 1, "slots": [["k1"]]}], "rels": [_rel("k1", "rel:1", "A", "B")]}
    rec2 = {"groups": [{"path_ids": ["A", "B"], "n": 1, "slots": [["k1"]]}],
            "rels": [_rel("k1", "rel:1", "A", "B", conf=0.3)]}
    svc = _fake_svc([[rec], [rec2]])
    f = PathFinder(svc, hub_ids=[])
    p1 = f._paths(f._fetch_rows("Q", ("M", ""), {}, True, LATEST), 0.0)
    p2 = f._paths(f._fetch_rows("Q", ("M", ""), {}, True, LATEST), 0.0)
    assert p1[0].edges[0].confidence == 0.9 and p2[0].edges[0].confidence == 0.3     # 앞 질의 값을 재사용하지 않음
    assert not any(isinstance(v, dict) and v for k, v in vars(paths_mod).items() if k.isupper() and "CACHE" in k)


def test_query_builders_keep_semantics_markers():
    t = "HOLDS_SHARES|GUARANTEES"
    q4 = _paths_query(t, 4, True)
    assert "{0,1}" in q4 and "{2}" in q4 and "{1,2}" in q4 and "USING JOIN ON m" in q4 and "UNION ALL" in q4
    assert q4.count("NOT t:Person AND NOT t.entity_id IN $hub_ids") == 2
    assert "NOT t2:Person AND NOT t2.entity_id IN $hub_ids" in q4
    assert "LIMIT $row_cap" in q4 and "$as_of" in q4
    q1 = _paths_query(t, 1, False)
    assert "UNION" not in q1 and "Person" not in q1 and "MATCH p = (a)-[rl:" in q1
    for q in (q1, _paths_query(t, 2, True), _exposure_query(t, 1, "Listed", True)):
        assert "{0,0}" not in q                                   # Neo4j: 수량자 상한 0 은 구문 오류
    assert "{1,1}" in _paths_query(t, 2, True) and "x AS m" in _exposure_query(t, 1, "Listed", True)
    q5 = _paths_query(t, 5, True)
    assert "{0,2}" in q5 and "{3}" in q5 and "{1,2}" in q5
    q6 = _paths_query(t, 6, True)
    assert "{0,2}" in q6 and "{3}" in q6 and "{1,3}" in q6
    e3 = _exposure_query(t, 3, "Listed", True)
    assert "{0,2}" in e3 and "(y:Listed)" in e3 and "y <> x" in e3 and "LIMIT $row_cap" in e3
    assert "Person" not in _exposure_query(t, 3, "Entity", False) and "(y:Entity)" in _exposure_query(t, 3, "Entity", False)
    for q in (q1, q4, q5, q6, e3):
        assert "rl.disclosed_at <= $as_of AND (rl.valid_to IS NULL OR rl.valid_to > $as_of)" in q
        if q is not q1:   # max_hops=1 은 QPP 걸음이 없다
            assert "r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)" in q
        assert "NOT ns[i] IN ns[i + 1..]" in q


def test_legacy_query_is_pre_t106_text():
    match = "MATCH (x:Entity {entity_id: $x}) MATCH p = (x)-[:HOLDS_SHARES*1..3]-(y:Listed)"
    q = _legacy_query(match, "y <> x AND ", True)
    assert q == (f"{match} WHERE y <> x AND all(r IN relationships(p) WHERE {_VISIBLE}) "
                 "AND all(n IN nodes(p)[1..-1] WHERE NOT n:Person AND NOT n.entity_id IN $hub_ids) "
                 "AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..]) "
                 f"{paths_mod._ROW_RETURN}")
