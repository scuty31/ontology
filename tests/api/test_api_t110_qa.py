"""T-110 QA: 누락 케이스 보강 (DB 없음)."""
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import MagicMock, Mock

import pytest
from neo4j.exceptions import Neo4jError

from kgraph.api import main
from kgraph.common.config import Settings
from kgraph.query.deadline import remaining, request_deadline
from kgraph.query.service import GraphService

GRAPH_ROUTES = [
    "/api/v1/entities?q=abc",
    "/api/v1/entities/abc",
    "/api/v1/entities/abc/relations",
    "/api/v1/entities/abc/financials",
    "/api/v1/entities/abc/exposure",
    "/api/v1/paths?src=abc&dst=def",
    "/api/v1/evidence/ev%3A1",
]


def settings():
    return Settings(_env_file=None, neo4j_uri="bolt://example.invalid:7687", neo4j_user="test", neo4j_password="fake")


def graph_app(**kwargs):
    app = main.create_app(**kwargs)
    driver = MagicMock()
    app.state.graph = GraphService(settings(), driver=driver)
    return app, driver, driver.session.return_value.__enter__.return_value


@pytest.mark.parametrize("path", GRAPH_ROUTES)
def test_every_graph_route_returns_504_without_touching_db(path, open_client):
    app, driver, _ = graph_app(request_timeout_s=0)
    response = open_client(app).get(path)
    assert response.status_code == 504
    assert response.json()["error"]["code"] == "TIMEOUT"
    assert not any(key.startswith("x-kgraph-") for key in response.headers)
    driver.session.assert_not_called()


@pytest.mark.parametrize("path", [
    "/api/v1/entities/abc/exposure?max_hops=7",
    "/api/v1/entities/abc/exposure?limit=0",
    "/api/v1/entities?q=",
    "/api/v1/paths?src=abc",
])
def test_invalid_input_is_422_even_with_exhausted_budget(path, open_client, caplog):
    app, driver, _ = graph_app(request_timeout_s=0)
    assert open_client(app).get(path).status_code == 422
    driver.session.assert_not_called()
    assert not [record for record in caplog.records if record.name == "kgraph.api"]


def test_disabled_limit_sends_plain_query(open_client):
    app, _, session = graph_app(request_timeout_s=None)
    session.run.return_value = []
    assert open_client(app).get("/api/v1/entities/abc").status_code == 404
    assert isinstance(session.run.call_args.args[0], str)


def test_each_request_gets_a_fresh_budget(open_client):
    app, _, session = graph_app()
    session.run.return_value = []
    client = open_client(app)
    for _ in range(2):
        client.get("/api/v1/entities/abc")
    first, second = (call.args[0] for call in session.run.call_args_list)
    assert first.metadata["request_id"] != second.metadata["request_id"]
    assert 9 < first.timeout <= 10 and 9 < second.timeout <= 10
    assert remaining() is None


def test_budgets_are_isolated_between_threads():
    barrier = Barrier(2)

    def work(seconds):
        with request_deadline(seconds):
            barrier.wait(timeout=5)
            return remaining()

    with ThreadPoolExecutor(2) as pool:
        short, long = pool.map(work, [1, 100])
    assert short <= 1 < 99 < long


def test_query_error_is_500_and_log_hides_query_text_and_is_truncated(open_client, caplog):
    app, _, session = graph_app()

    def fail(query, **params):
        raise Neo4jError._hydrate_neo4j(
            code="Neo.ClientError.Statement.SyntaxError",
            message=f"Invalid input in:\n{getattr(query, 'text', query)}\n" + "x" * 1000)

    session.run.side_effect = fail
    response = open_client(app).get("/api/v1/entities/abc")
    assert response.status_code == 500
    assert response.json() == {"error": {"code": "INTERNAL", "message": "Internal server error"}}
    entry, = [record for record in caplog.records if record.name == "kgraph.api"]
    logged = json.loads(entry.message)
    assert logged["kind"] == "DB_QUERY" and logged["neo4j_code"] == "Neo.ClientError.Statement.SyntaxError"
    assert "MATCH" not in logged["message"] and len(logged["message"]) <= 300


def test_api_driver_connection_waits_are_at_most_5s(open_client, monkeypatch):
    seen = {}

    def driver(uri, **kwargs):
        seen.update(kwargs)
        return MagicMock()

    monkeypatch.setattr(main.GraphDatabase, "driver", driver)
    monkeypatch.setattr(main, "GraphService", Mock())
    monkeypatch.setattr(main, "GraphLoader", Mock())
    app = main.create_app(settings())

    async def start():
        async with app.router.lifespan_context(app):
            pass

    import asyncio
    asyncio.run(start())
    assert 0 < seen["connection_timeout"] <= 5
    assert 0 < seen["connection_acquisition_timeout"] <= 5
