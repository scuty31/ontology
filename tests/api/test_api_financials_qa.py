"""T-105 단계 1 QA 보강: /entities/{id}/financials 경계값·잘못된 입력."""
from datetime import date
from unittest.mock import Mock

import pytest

from kgraph.api.main import create_app
from kgraph.common.models import Entity

P = "/api/v1"


@pytest.fixture
def client(open_client):
    graph = Mock()
    graph.get_entity.side_effect = lambda i: Entity(entity_id="E1", kind="ORG", name_ko="가상") if i == "E1" else None
    graph.get_financials.return_value = []
    api = create_app()
    api.state.graph = graph
    return open_client(api), graph


def test_years_boundaries_1990_and_2100_accepted(client):
    http, graph = client
    r = http.get(f"{P}/entities/E1/financials", params=[("years", 1990), ("years", 2100)])
    assert r.status_code == 200
    graph.get_financials.assert_called_once_with("E1", [1990, 2100], None)


@pytest.mark.parametrize("params", [
    [("years", "1989")], [("years", "2.5")], [("years", "")], [("years", "-1")],
    [("as_of", "2024-02-30")], [("as_of", "")], [("as_of", "20240101")], [("as_of", "abc")],
])
def test_invalid_inputs_422_without_service_call(client, params):
    http, graph = client
    r = http.get(f"{P}/entities/E1/financials", params=params)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "INVALID_ARG"
    graph.get_financials.assert_not_called()


def test_unknown_param_does_not_change_service_call(client):
    http, graph = client
    r = http.get(f"{P}/entities/E1/financials", params={"limit": 5})
    assert r.status_code == 200
    graph.get_financials.assert_called_once_with("E1", None, None)


def test_unknown_entity_404_even_with_invalid_years_checked_first_is_422(client):
    http, graph = client
    r = http.get(f"{P}/entities/NOPE/financials", params={"years": "abc"})
    assert r.status_code == 422
    graph.get_financials.assert_not_called()


def test_as_of_date_passed_as_date(client):
    http, graph = client
    http.get(f"{P}/entities/E1/financials", params={"as_of": "2024-01-31"})
    assert graph.get_financials.call_args.args[2] == date(2024, 1, 31)
