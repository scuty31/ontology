"""T-111 QA (F-22): 오류 응답의 헤더, 요청 조건 전달, 실제 DB의 건수 조건."""
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import pytest
from neo4j.exceptions import ServiceUnavailable

from kgraph.api import main
from kgraph.common.config import Settings
from kgraph.common.models import Entity, Relation, RelType
from kgraph.query.deadline import RequestTimeout
from kgraph.query.service import RelationPage
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader

ROOT = Path(__file__).resolve().parents[2]
P = "/api/v1/entities/"
ENTITY = Entity(entity_id="E1", kind="ORG", name_ko="회사")
ORIGIN = "http://localhost:5173"


@pytest.fixture
def client(open_client):
    graph = Mock()
    graph.get_entity.return_value = ENTITY
    graph.get_relations_page.return_value = RelationPage(items=[], total=0)
    graph.get_financials.return_value = []
    app = main.create_app()
    app.state.graph = graph
    return open_client(app), graph


def kgraph_headers(result):
    return [name for name in result.headers if name.lower().startswith("x-kgraph-")]


@pytest.mark.parametrize(("error", "status"), [
    (ServiceUnavailable("down"), 503), (RequestTimeout("late"), 504), (RuntimeError("boom"), 500)])
@pytest.mark.parametrize(("resource", "method"), [
    ("relations", "get_relations_page"), ("financials", "get_financials")])
def test_database_errors_have_no_result_headers(open_client, error, status, resource, method):
    graph = Mock()
    graph.get_entity.return_value = ENTITY
    getattr(graph, method).side_effect = error
    app = main.create_app()
    app.state.graph = graph
    http = open_client(app)
    http._transport.raise_server_exceptions = False
    result = http.get(P + "E1/" + resource, headers={"Origin": ORIGIN})
    assert result.status_code == status
    assert kgraph_headers(result) == []


@pytest.mark.parametrize("params", [
    {"rel_types": "NOPE"}, {"direction": "UP"}, {"min_confidence": -0.1}, {"min_confidence": 1.1}])
def test_invalid_relation_arguments_are_422_without_headers(client, params):
    http, graph = client
    result = http.get(P + "E1/relations", params=params)
    assert result.status_code == 422
    assert kgraph_headers(result) == []
    graph.get_relations_page.assert_not_called()


def test_relation_conditions_reach_the_single_page_query(client):
    http, graph = client
    result = http.get(P + "E1/relations", params=[
        ("rel_types", "MEMBER_OF_GROUP"), ("direction", "OUT"), ("as_of", "2026-01-01"), ("min_confidence", "0.5")])
    assert result.status_code == 200
    graph.get_relations_page.assert_called_once_with(
        "E1", ["MEMBER_OF_GROUP"], "OUT", date(2026, 1, 1), 0.5, limit=200)
    graph.get_relations.assert_not_called()


def _share(relation_id, src, dst, basis, confidence=1.0):
    return Relation(relation_id=relation_id, rel_type="HOLDS_SHARES", src_id=src, dst_id=dst, basis_date=basis,
                    disclosed_at=date(2026, 3, 20), method="STRUCTURED_API", confidence=confidence,
                    evidence_ids=["ev:f012025100000000"], props={"share_ratio": 1.0})


@pytest.mark.neo4j
def test_database_total_follows_confidence_snapshot_and_type_cut(neo4j_empty_db, neo4j_settings, open_client):
    """건수는 min_confidence와 스냅샷 선택 뒤의 수이고, 200건 밖의 유형은 rel_types로만 보인다."""
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    source, group = "86000000", "GRP:K9999999"
    targets = [f"86{i:06d}" for i in range(1, 203)]
    with GraphLoader(settings) as loader:
        run_all(loader, ROOT / "tests/fixtures/mini_graph", hub_file=None)
        loader.load_entities([Entity(entity_id=x, kind="ORG", name_ko=f"회사{x}") for x in [source, group, *targets]])
        relations = [_share(f"rel:qa111_{x}", source, x, date(2025, 12, 31), 0.5 if i < 2 else 1.0)
                     for i, x in enumerate(targets)]
        # 같은 쌍의 지난 스냅샷은 건수에 들어가면 안 된다.
        relations.append(_share("rel:qa111_old", source, targets[-1], date(2024, 12, 31)))
        relations.append(Relation(relation_id="rel:qa111_member", rel_type="MEMBER_OF_GROUP", src_id=source,
                                  dst_id=group, basis_date=date(2026, 5, 1), disclosed_at=date(2026, 5, 1),
                                  method="STRUCTURED_API", confidence=1.0,
                                  evidence_ids=["ev:f012025100000000"], props={}))
        loader.load_relations(relations)
        loader.compute_valid_to()
    app = main.create_app(settings)
    graph = main.GraphService(settings)
    try:
        app.state.graph = graph
        http = open_client(app)

        def get(**params):
            result = http.get(P + source + "/relations", params={"as_of": "2026-12-01", **params})
            assert result.status_code == 200
            return (int(result.headers["X-KGraph-Result-Total"]), result.headers["X-KGraph-Result-Limited"],
                    result.json())

        total, limited, rows = get()
        assert (total, limited, len(rows)) == (203, "true", 200)
        assert not any(row["rel_type"] == "MEMBER_OF_GROUP" for row in rows)
        total, limited, rows = get(min_confidence=0.9)
        assert (total, limited, len(rows)) == (201, "true", 200)
        total, limited, rows = get(rel_types="HOLDS_SHARES", min_confidence=0.9)
        assert (total, limited, len(rows)) == (200, "false", 200)
        total, limited, rows = get(rel_types="MEMBER_OF_GROUP", direction="OUT")
        assert (total, limited, [row["dst_id"] for row in rows]) == (1, "false", [group])
        total, _, rows = get(direction="IN")
        assert (total, rows) == (0, [])
        assert sum(get(rel_types=name)[0] for name in RelType.__args__) == get()[0]
    finally:
        graph.close()
