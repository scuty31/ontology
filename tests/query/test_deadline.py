from unittest.mock import MagicMock

import pytest
from neo4j import Query
from neo4j.exceptions import Neo4jError

from kgraph.common.config import Settings
from kgraph.query import deadline
from kgraph.query.deadline import RequestTimeout, remaining, request_deadline
from kgraph.query.service import GraphService


@pytest.fixture
def graph():
    driver = MagicMock()
    session = driver.session.return_value.__enter__.return_value
    session.run.return_value = []
    settings = Settings(_env_file=None, neo4j_uri="bolt://example.invalid:7687",
                        neo4j_user="test", neo4j_password="fake")
    return GraphService(settings, driver=driver), driver, session


def test_no_deadline_preserves_driver_call(graph):
    service, _, session = graph
    assert remaining() is None
    service._run("RETURN $value", value=3)
    session.run.assert_called_once_with("RETURN $value", value=3)


@pytest.mark.parametrize("seconds", [0, -1])
def test_expired_context_never_creates_session(graph, monkeypatch, seconds):
    service, driver, session = graph
    monkeypatch.setattr(deadline, "monotonic", lambda: 100)
    with request_deadline(seconds), pytest.raises(RequestTimeout):
        service._run("RETURN 1")
    driver.session.assert_not_called()
    session.run.assert_not_called()
    assert remaining() is None


def test_expiry_after_opening_session_still_does_not_send(graph, monkeypatch):
    service, _, session = graph
    fake_clock = iter([100, 101, 110])
    monkeypatch.setattr(deadline, "monotonic", lambda: next(fake_clock))
    with request_deadline(10), pytest.raises(RequestTimeout):
        service._run("RETURN 1")
    session.run.assert_not_called()


def test_queries_share_deadline_and_metadata(graph, monkeypatch):
    service, _, session = graph
    now = [100]
    monkeypatch.setattr(deadline, "monotonic", lambda: now[0])
    with request_deadline(10) as budget:
        service._run("RETURN 1")
        now[0] += 3
        service._run("RETURN 2")
    sent = [args.args[0] for args in session.run.call_args_list]
    assert all(isinstance(query, Query) for query in sent)
    assert [query.timeout for query in sent] == [10, 7]
    assert all(query.metadata == {"app": "kgraph-api", "request_id": budget.request_id} for query in sent)
    assert budget.query_count == 2 and budget.last_query_ms >= 0


@pytest.mark.parametrize(("code", "elapsed", "raises_timeout"), [
    ("Neo.ClientError.Transaction.TransactionTimedOutClientConfiguration", 2, True),
    ("Neo.ClientError.Transaction.Terminated", 11, True),
    ("Neo.ClientError.Transaction.Terminated", 2, False),
])
def test_database_termination_classification(graph, monkeypatch, code, elapsed, raises_timeout):
    service, _, session = graph
    now = [100]
    monkeypatch.setattr(deadline, "monotonic", lambda: now[0])
    failure = Neo4jError._hydrate_neo4j(code=code, message="synthetic failure")

    def fail(*args, **kwargs):
        now[0] += elapsed
        raise failure

    session.run.side_effect = fail
    with request_deadline(10), pytest.raises(RequestTimeout if raises_timeout else Neo4jError):
        service._run("RETURN 1")
