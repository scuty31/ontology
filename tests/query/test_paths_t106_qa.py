"""T-106 QA 보강: 순환·자기 고리·평행 관계가 조밀한 무작위 그래프에서 압축 질의 = T-106 이전 질의, 행 상한 경계.

옛 방식은 `_legacy_query`(T-106 이전 문자열, test_paths_t106.py::test_legacy_query_is_pre_t106_text 가 고정)를
그대로 실행하는 PathFinder 다. 7688 만 쓴다.
"""
from __future__ import annotations

import random
from datetime import date
from itertools import permutations
from unittest.mock import Mock

import pytest

from kgraph.query import paths as paths_mod
from kgraph.query.paths import PathFinder, _legacy_query
from kgraph.query.service import GraphService

AS_OF = date(2026, 1, 1)
IDS = [f"R{i:02d}" for i in range(9)]


class Legacy(PathFinder):
    def _fetch_rows(self, compact_query, legacy, params, exclude_persons, as_of):   # noqa: ARG002
        rows = self._svc._run(_legacy_query(legacy[0], legacy[1], exclude_persons), as_of=as_of,
                              hub_ids=self.hub_ids, row_cap=paths_mod.MAX_PATH_ROWS + 1, **params)
        truncated = len(rows) > paths_mod.MAX_PATH_ROWS
        rows = rows[:paths_mod.MAX_PATH_ROWS]
        self.last_query_info = {
            "hub_ids_excluded": list(self.hub_ids), "persons_excluded_as_intermediate": exclude_persons,
            "as_of": as_of, "rows": len(rows), "truncated": truncated,
        }
        return rows


def _build(run_cypher, seed: int) -> None:
    rng = random.Random(seed)
    for i, eid in enumerate(IDS):
        person = i in (7, 8)
        labels = "Entity:Person" if person else ("Entity:Listed" if i % 3 != 2 else "Entity")
        run_cypher(f"CREATE (:{labels} {{entity_id: $id, kind: $kind, name_ko: $id}})",
                   id=eid, kind="PERSON" if person else "ORG")

    def link(n: int, a: str, b: str) -> None:
        rel_type = "GUARANTEES" if rng.random() < 0.2 else "HOLDS_SHARES"
        props = {"relation_id": f"rel:{seed}:{n:03d}", "confidence": rng.choice([0.5, 0.9, 1.0]),
                 "method": "STRUCTURED_API", "evidence_ids": [f"ev:{seed}:{n}"],
                 "basis_date": date(2025, rng.randint(1, 12), 1), "disclosed_at": rng.choice(
                     [date(2025, 3, 1), date(2025, 6, 1), AS_OF, date(2026, 6, 1)])}       # 당일·미래 공시 포함
        closed = rng.choice([None, None, None, AS_OF, date(2027, 1, 1)])                   # valid_to 당일은 닫힘
        if closed:
            props["valid_to"] = closed
        if rel_type == "HOLDS_SHARES":
            props["share_ratio"] = rng.choice([1.0, 10.0, 60.0])
        run_cypher(f"MATCH (a:Entity {{entity_id: $a}}), (b:Entity {{entity_id: $b}}) "
                   f"CREATE (a)-[r:{rel_type}]->(b) SET r = $props", a=a, b=b, props=props)

    for n in range(22):
        link(n, rng.choice(IDS), rng.choice(IDS))
    link(100, IDS[0], IDS[0])                       # 자기 고리
    for n, (a, b) in enumerate([(0, 1), (1, 0), (0, 1), (1, 3), (3, 0)], start=101):   # 평행·양방향·순환
        link(n, IDS[a], IDS[b])


@pytest.mark.neo4j
@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_random_graph_equivalence(neo4j_db, settings, run_cypher, seed):
    _build(run_cypher, seed)
    svc = GraphService(settings)
    nonempty = 0
    try:
        for hubs, persons in (([], True), ([IDS[1]], True), ([IDS[1], IDS[3]], False)):
            new, old = PathFinder(svc, hub_ids=hubs), Legacy(svc, hub_ids=hubs)
            for hops in (1, 2, 3, 4, 5, 6):
                kw = dict(max_hops=hops, as_of=AS_OF, exclude_persons=persons)
                for x in IDS:
                    for listed in (True, False):
                        got = new.exposure(x, listed_only=listed, limit=500, **kw)
                        want = old.exposure(x, listed_only=listed, limit=500, **kw)
                        assert got == want and new.last_query_info == old.last_query_info, (seed, hubs, x, kw)
                        nonempty += bool(got)
                for a, b in permutations(IDS[:6] + IDS[7:8], 2):
                    got = new.find_paths(a, b, limit=50, **kw)
                    want = old.find_paths(a, b, limit=50, **kw)
                    assert got == want and new.last_query_info == old.last_query_info, (seed, hubs, a, b, kw)
                    nonempty += bool(got)
    finally:
        svc.close()
    assert nonempty > 100


@pytest.mark.neo4j
def test_row_cap_exact_boundary(neo4j_db, settings, run_cypher, monkeypatch):
    """관계 단위 행 수 == 상한이면 잘리지 않고, 상한 - 1 이면 잘린다(구 질의와 같음)."""
    _build(run_cypher, 1)
    svc = GraphService(settings)
    try:
        new, old = PathFinder(svc, hub_ids=[]), Legacy(svc, hub_ids=[])
        kw = dict(max_hops=4, as_of=AS_OF, listed_only=False, exclude_persons=False, limit=500)
        new.exposure(IDS[0], **kw)
        total = new.last_query_info["rows"]
        assert total > 2
        for cap, truncated in ((total, False), (total - 1, True)):
            monkeypatch.setattr(paths_mod, "MAX_PATH_ROWS", cap)
            assert new.exposure(IDS[0], **dict(kw, offset=0)) == old.exposure(IDS[0], **dict(kw, offset=0))
            assert new.last_query_info == old.last_query_info
            assert new.last_query_info["truncated"] is truncated
            assert new.last_query_info["rows"] == cap
    finally:
        svc.close()


@pytest.mark.parametrize("n,calls", [(5, 1), (6, 2)])
def test_fetch_rows_boundary_query_count(monkeypatch, n, calls):
    """비DB: n == 상한은 압축 질의 1회, n == 상한 + 1 은 구 질의 재실행."""
    monkeypatch.setattr(paths_mod, "MAX_PATH_ROWS", 5)
    rel = {"key": "k", "rel_type": "HOLDS_SHARES", "src_id": "A", "dst_id": "B", "props": {}}
    rec = {"groups": [{"path_ids": ["A", "B"], "n": n, "slots": [["k"]]}], "rels": [rel]}
    legacy_rows = [{"path_ids": ["A", "B"], "edges": [rel]}] * 6
    svc = Mock()
    svc._run.side_effect = [[rec], legacy_rows]
    finder = PathFinder(svc, hub_ids=[])
    finder._fetch_rows("COMPACT", ("MATCH p = (a)-[*1..2]-(b)", ""), {}, True, AS_OF)
    assert svc._run.call_count == calls
    assert finder.last_query_info["rows"] == 5
    assert finder.last_query_info["truncated"] is (calls == 2)
