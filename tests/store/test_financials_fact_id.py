import pytest


pytestmark = pytest.mark.neo4j


@pytest.fixture
def fact(loader, mini):
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    return mini["financials"][0]


def test_reload_updates_fact_by_id(loader, fact, neo4j_driver):
    first = loader.load_financials([fact])
    revised = fact.model_copy(update={"value_krw": 123.0})
    second = loader.load_financials([revised])
    assert (first.inserted, first.updated) == (1, 0)
    assert (second.inserted, second.updated) == (0, 1)
    records, _, _ = neo4j_driver.execute_query(
        "MATCH (n:FinancialFact) RETURN n.fact_id AS id, n.value_krw AS amount")
    assert [(r["id"], r["amount"]) for r in records] == [(fact.fact_id, 123.0)]


def test_reload_backfills_legacy_node(loader, fact, neo4j_driver):
    legacy, _, _ = neo4j_driver.execute_query(
        "CREATE (n:FinancialFact {entity_id: $entity_id, fiscal_year: $fiscal_year, "
        "account: $account, fs_div: $fs_div}) RETURN elementId(n) AS node",
        parameters_=fact.model_dump(include={"entity_id", "fiscal_year", "account", "fs_div"}))
    stats = loader.load_financials([fact])
    assert (stats.inserted, stats.updated) == (0, 1)
    records, _, _ = neo4j_driver.execute_query(
        "MATCH (n:FinancialFact) RETURN elementId(n) AS node, n.fact_id AS id")
    assert [(r["node"], r["id"]) for r in records] == [(legacy[0]["node"], fact.fact_id)]
