"""T-111 (F-22): get_relations_page 의 목록과 전체 건수."""
from __future__ import annotations

from datetime import date

import pytest

from kgraph.common.config import Settings
from kgraph.common.models import Entity, Relation
from kgraph.query import service as service_module
from kgraph.query.service import GraphService, RelationPage

LATEST = date(2026, 12, 1)
EV = "ev:f012025100000000"


def _fake_service(rows):
    service = GraphService(Settings(_env_file=None, neo4j_uri="bolt://example.invalid:7687", neo4j_user="u",
                                    neo4j_password="p"), driver=object())
    calls = []

    def run(query, **params):
        calls.append((query, params))
        return rows

    service._run = run
    return service, calls


def test_no_rows_means_total_zero_with_one_query():
    service, calls = _fake_service([])
    assert service.get_relations_page("a") == RelationPage(items=[], total=0, total_is_lower_bound=False)
    assert len(calls) == 1
    assert service.get_relations("a") == []


def test_total_comes_from_the_same_query_when_items_are_empty():
    service, calls = _fake_service([{"total": 7, "rows": []}])
    page = service.get_relations_page("a", limit=0)
    assert (page.items, page.total, len(calls)) == ([], 7, 1)
    assert calls[0][1]["limit"] == 0


def test_negative_limit_is_rejected():
    service, calls = _fake_service([])
    with pytest.raises(ValueError):
        service.get_relations_page("a", limit=-1)
    assert calls == []


@pytest.mark.neo4j
@pytest.mark.parametrize("count", [0, 199, 200, 201])
def test_total_and_items_at_the_limit(svc, loaded, count):
    source = "88000000"
    targets = [f"88{i:06d}" for i in range(1, count + 1)]
    loaded.load_entities([Entity(entity_id=x, kind="ORG", name_ko=f"회사{x}") for x in [source, *targets]])
    loaded.load_relations([
        Relation(relation_id=f"rel:t111_{x}", rel_type="HOLDS_SHARES", src_id=source, dst_id=x,
                 basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 20), method="STRUCTURED_API",
                 confidence=1.0, evidence_ids=[EV], props={"share_ratio": 1.0})
        for x in targets
    ])
    for rel_types in (None, ["HOLDS_SHARES"]):
        page = svc.get_relations_page(source, rel_types, "OUT", LATEST)
        assert page.total == count and not page.total_is_lower_bound
        assert len(page.items) == min(count, 200)
        assert [e.dst_id for e in page.items] == targets[:200]
        assert page.total == len(svc.get_relations(source, rel_types, "OUT", LATEST, limit=10_000))
    assert svc.get_relations_page(source, direction="OUT", as_of=LATEST, limit=0).total == count


def _previous_query(service, entity_id, rel_types, direction, as_of, min_confidence, limit):
    """변경 전 get_relations 의 질의(목록을 LIMIT 로 자름)."""
    types = service._check_rel_types(rel_types)
    pattern = {"OUT": f"(a)-[r:{types}]->(b)", "IN": f"(a)<-[r:{types}]-(b)", "BOTH": f"(a)-[r:{types}]-(b)"}[direction]
    snapshot = service_module._SNAPSHOT if types == "HOLDS_SHARES" else service_module._MIXED_SNAPSHOT
    rows = service._run(
        f"MATCH (a:Entity {{entity_id: $id}}) MATCH {pattern} WHERE b:Entity AND {service_module._VISIBLE} "
        f"{snapshot}{service_module._EDGE_RETURN} LIMIT $limit",
        id=entity_id, as_of=as_of, min_confidence=min_confidence, limit=limit)
    return [service._edge(r, "FORWARD" if r["src_id"] == entity_id else "BACKWARD") for r in rows]


@pytest.mark.neo4j
def test_page_matches_previous_query_for_every_fixture_entity(svc, mini):
    conditions = [(None, "BOTH", 0.0), (["MEMBER_OF_GROUP"], "OUT", 0.0), (["HOLDS_SHARES"], "IN", 0.0),
                  (["HOLDS_SHARES"], "BOTH", 0.95), (["GUARANTEES", "HOLDS_SHARES"], "OUT", 0.0), (None, "BOTH", 1.0)]
    compared = 0
    for entity in mini["entities"]:
        for rel_types, direction, min_confidence in conditions:
            args = (entity.entity_id, rel_types, direction, LATEST, min_confidence)
            full = _previous_query(svc, *args, 10_000)
            for limit in (200, 2, 0):
                page = svc.get_relations_page(*args, limit=limit)
                assert page.items == full[:limit]
                assert page.total == len(full)
                assert svc.get_relations(*args, limit=limit) == page.items
            compared += len(full)
    assert compared > 0
