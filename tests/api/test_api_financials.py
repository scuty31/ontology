"""T-105 R9·R10: GET /entities/{id}/financials."""
import json
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import pytest

from kgraph.api.main import app, create_app
from kgraph.common.config import Settings
from kgraph.common.models import Entity, FinancialFact
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader

P = "/api/v1"
ROOT = Path(__file__).resolve().parents[2]
FACT = FinancialFact(fact_id="fin:1", entity_id="E1", fiscal_year=2023, account="REVENUE", value_krw=1000.0,
                     fs_div="CFS", disclosed_at=date(2024, 3, 19), evidence_ids=["ev:1"])
ENTITY = Entity(entity_id="E1", kind="ORG", name_ko="가상")


@pytest.fixture
def client(open_client):
    graph = Mock()
    graph.get_entity.side_effect = lambda i: ENTITY if i == "E1" else None
    graph.get_financials.return_value = [FACT]
    api = create_app()
    api.state.graph = graph
    return open_client(api), graph


def test_financials_ok_passes_arguments(client):
    http, graph = client
    r = http.get(f"{P}/entities/E1/financials", params={"years": [2023, 2025], "as_of": "2025-06-30"})
    assert r.status_code == 200
    assert r.json() == [json.loads(FACT.model_dump_json())]
    graph.get_financials.assert_called_once_with("E1", [2023, 2025], date(2025, 6, 30))


def test_financials_defaults_are_none(client):
    http, graph = client
    assert http.get(f"{P}/entities/E1/financials").status_code == 200
    graph.get_financials.assert_called_once_with("E1", None, None)


def test_financials_empty_is_200_empty_list(client):
    http, graph = client
    graph.get_financials.return_value = []
    r = http.get(f"{P}/entities/E1/financials")
    assert r.status_code == 200 and r.json() == []


def test_financials_unknown_entity_404(client):
    http, graph = client
    r = http.get(f"{P}/entities/NOPE/financials")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "NOT_FOUND"
    graph.get_financials.assert_not_called()


@pytest.mark.parametrize("params", [
    [("years", "abc")], [("years", "1800")], [("years", "2101")],
    [("years", str(2015 + i)) for i in range(11)], [("as_of", "2024-1-1")],
])
def test_financials_invalid_args_422(client, params):
    http, graph = client
    r = http.get(f"{P}/entities/E1/financials", params=params)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "INVALID_ARG"
    graph.get_financials.assert_not_called()


def test_financials_ten_years_allowed(client):
    http, graph = client
    r = http.get(f"{P}/entities/E1/financials", params=[("years", 2015 + i) for i in range(10)])
    assert r.status_code == 200


def test_financials_openapi():
    op = app.openapi()["paths"][P + "/entities/{id}/financials"]["get"]
    schema = op["responses"]["200"]["content"]["application/json"]["schema"]
    assert schema["items"]["$ref"] == "#/components/schemas/FinancialFact"
    for code in ("404", "422"):
        assert op["responses"][code]["content"]["application/json"]["schema"]["$ref"].endswith("/ErrorBody")
    params = {x["name"]: x for x in op["parameters"]}
    assert set(params) == {"id", "years", "as_of"}
    text = op["description"] + params["as_of"]["description"] + params["years"]["description"]
    for word in ("연결", "disclosed_at", "자료 없음", "원 단위", "OFS"):
        assert word in text, word
    assert "valid_to" not in text


@pytest.mark.neo4j
def test_fixture_financials_api(neo4j_empty_db, neo4j_settings):
    from fastapi.testclient import TestClient
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    fixture = ROOT / "tests/fixtures/mini_graph"
    with GraphLoader(settings) as loader:
        run_all(loader, fixture, hub_file=None)
    rows = [json.loads(line) for line in (fixture / "financials.jsonl").read_text(encoding="utf-8").splitlines() if line]

    def expected(entity_id, years, as_of):
        best = {}
        for r in rows:
            if r["entity_id"] != entity_id or r["fiscal_year"] not in years or r["disclosed_at"] > as_of:
                continue
            key = (r["fiscal_year"], r["account"])
            if key not in best or (r["fs_div"] == "CFS" and best[key]["fs_div"] != "CFS"):
                best[key] = r
        return [best[k] for k in sorted(best)]

    with TestClient(create_app(settings)) as client:
        def get(path, **params):
            return client.get(P + path, params=params or None)

        r = get("/entities/99990002/financials", years=[2023, 2025], as_of="2030-01-01")
        assert r.status_code == 200
        want = expected("99990002", [2023, 2025], "2030-01-01")
        assert len(want) == 12
        assert [(f["fiscal_year"], f["account"], f["value_krw"], f["fs_div"]) for f in r.json()] == \
               [(w["fiscal_year"], w["account"], w["value_krw"], w["fs_div"]) for w in want]
        early = get("/entities/99990002/financials", years=[2023, 2025], as_of="2026-03-18")
        assert early.status_code == 200
        assert {f["fiscal_year"] for f in early.json()} == {2023}
        assert get("/entities/NOPE/financials").status_code == 404
