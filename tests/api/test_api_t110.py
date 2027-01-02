import json
from unittest.mock import MagicMock, Mock

import pytest
from neo4j.exceptions import (
    AuthError, ClientError, ConfigurationError, ConnectionAcquisitionTimeoutError, DriverError,
    Forbidden, Neo4jError, ServiceUnavailable, SessionExpired, TransientError,
)

from kgraph.api import main
from kgraph.common.config import Settings
from kgraph.query import deadline
from kgraph.query.deadline import RequestTimeout, remaining
from kgraph.query.service import GraphService


@pytest.mark.parametrize(("failure", "status", "code", "kind"), [
    (RequestTimeout, 504, "TIMEOUT", "TIMEOUT"),
    (ServiceUnavailable, 503, "UPSTREAM", "DB_UNAVAILABLE"),
    (SessionExpired, 503, "UPSTREAM", "DB_UNAVAILABLE"),
    (ConnectionAcquisitionTimeoutError, 503, "UPSTREAM", "DB_UNAVAILABLE"),
    (TransientError, 503, "UPSTREAM", "DB_TRANSIENT"),
    (AuthError, 503, "UPSTREAM", "DB_AUTH"),
    (Forbidden, 503, "UPSTREAM", "DB_AUTH"),
    (ConfigurationError, 503, "UPSTREAM", "DB_AUTH"),
    (ClientError, 500, "INTERNAL", "DB_QUERY"),
    (DriverError, 503, "UPSTREAM", "DB_OTHER"),
    (Neo4jError, 503, "UPSTREAM", "DB_OTHER"),
])
def test_db_errors_have_safe_response_and_log(failure, status, code, kind, open_client, caplog):
    app = main.create_app()
    app.state.graph = Mock()
    app.state.graph_password = "test-password-value"
    app.state.graph.search_entities.side_effect = failure("failure test-password-value hidden-query-value")
    response = open_client(app).get("/api/v1/entities", params={"q": "hidden-query-value", "limit": 10})
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert not any(key.startswith("x-kgraph-") for key in response.headers)
    entry, = [record for record in caplog.records if record.name == "kgraph.api"]
    logged = json.loads(entry.message)
    assert set(logged) == {"request_id", "method", "route", "params", "status", "kind", "exc_class",
                           "neo4j_code", "message", "elapsed_ms", "limit_s", "query_count", "last_query_ms"}
    assert logged["params"] == {"limit": "10"}
    assert logged["kind"] == kind and logged["route"] == "/api/v1/entities"
    for hidden in ("hidden-query-value", "test-password-value"):
        assert hidden not in entry.message and hidden not in response.text


@pytest.mark.parametrize(("path", "advice"), [
    ("/api/v1/entities/abc", ""),
    ("/api/v1/entities/abc/exposure", " Reduce max_hops or narrow rel_types."),
    ("/api/v1/paths?src=abc&dst=def", " Reduce max_hops or narrow rel_types."),
])
def test_timeout_text_and_thread_context(path, advice, open_client):
    app = main.create_app(request_timeout_s=2)
    app.state.graph = Mock()

    def fail(_):
        assert 0 < remaining() <= 2
        raise RequestTimeout()

    app.state.graph.get_entity.side_effect = fail
    response = open_client(app).get(path)
    assert response.json() == {"error": {"code": "TIMEOUT",
                                         "message": "Request exceeded the 2 second limit." + advice}}
    assert response.status_code == 504


def make_graph():
    driver = MagicMock()
    cfg = Settings(_env_file=None, neo4j_uri="bolt://example.invalid:7687", neo4j_user="test", neo4j_password="fake")
    return GraphService(cfg, driver=driver), driver.session.return_value.__enter__.return_value


def test_exposure_legacy_fallback_uses_shared_time(open_client, monkeypatch):
    app = main.create_app()
    app.state.graph, session = make_graph()
    now = [100]
    monkeypatch.setattr(deadline, "monotonic", lambda: now[0])
    monkeypatch.setattr("kgraph.query.paths.MAX_PATH_ROWS", 1)
    record = Mock()
    record.data.return_value = {"p": {"entity_id": "abc", "kind": "ORG", "name_ko": "가온"}}
    compact = Mock()
    compact.data.return_value = {"path_ids": ["abc", "def"], "slots": [[]], "n": 2}
    responses = iter([[record], [compact], [], []])

    def run(*args, **kwargs):
        now[0] += 1
        return next(responses)

    session.run.side_effect = run
    response = open_client(app).get("/api/v1/entities/abc/exposure")
    assert response.status_code == 200
    assert [call.args[0].timeout for call in session.run.call_args_list] == [10, 9, 8, 7]


@pytest.mark.parametrize(("neo4j_code", "expected"), [
    ("Neo.ClientError.Transaction.TransactionTimedOutClientConfiguration", 504),
    ("Neo.ClientError.Schema.IndexNotFound", 200),
])
def test_fulltext_timeout_is_not_fallback(open_client, neo4j_code, expected):
    app = main.create_app()
    app.state.graph, session = make_graph()
    session.run.side_effect = [[], Neo4jError._hydrate_neo4j(code=neo4j_code, message="synthetic")]
    assert open_client(app).get("/api/v1/entities", params={"q": "가온"}).status_code == expected


def test_exempt_routes_keep_no_time_budget_and_log_errors(open_client, caplog):
    app = main.create_app(request_timeout_s=0)
    app.state.loader = Mock()
    app.state.driver = Mock()

    def verify():
        assert remaining() is None
        raise ServiceUnavailable()

    def coverage():
        assert remaining() is None
        return {}

    app.state.driver.verify_connectivity.side_effect = verify
    app.state.loader.coverage.side_effect = coverage
    client = open_client(app)
    assert client.get("/api/v1/health").status_code == 503
    assert client.get("/api/v1/meta/coverage").status_code == 200
    assert json.loads(caplog.records[-1].message)["limit_s"] is None


def test_slow_success_is_logged_without_converting_to_timeout(open_client, monkeypatch, caplog):
    app = main.create_app()
    app.state.graph = Mock()
    now = [100]
    monkeypatch.setattr(deadline, "monotonic", lambda: now[0])
    monkeypatch.setattr(main, "monotonic", lambda: now[0])

    def search(*_):
        now[0] += 11
        return []

    app.state.graph.search_entities.side_effect = search
    assert open_client(app).get("/api/v1/entities", params={"q": "가온"}).status_code == 200
    assert json.loads(caplog.records[-1].message)["kind"] == "SLOW"
