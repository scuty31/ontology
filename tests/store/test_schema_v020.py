from pathlib import Path

import pytest

from kgraph.store import schema


def schema_statements():
    return [
        schema.MIGRATION_DDL, *schema.NODE_CONSTRAINT_DDL, *schema.RELATION_UNIQUE_DDL,
        *schema.NODE_INDEX_DDL, schema.fulltext_ddl(schema.FULLTEXT_ANALYZER), *schema.RELATION_DDL,
    ]


def test_expected_schema_counts():
    assert len(schema.EXPECTED_CONSTRAINTS) == 9
    assert len(schema.EXPECTED_INDEXES | schema.EXPECTED_CONSTRAINTS) == 16


def test_schema_matches_mapping():
    mapping = Path(__file__).resolve().parents[2] / "ontology" / "neo4j_mapping.md"
    section = mapping.read_text(encoding="utf-8").split("## 4. ", 1)[1]
    block = section.split("```cypher", 1)[1].split("```", 1)[0]
    statements = "\n".join(line for line in block.splitlines() if not line.lstrip().startswith("//"))
    expected = {" ".join(stmt.split()) for stmt in statements.split(";") if stmt.strip()}
    assert len(expected) == len(schema_statements()) == 17
    assert {" ".join(stmt.split()) for stmt in schema_statements()} == expected


@pytest.mark.neo4j
def test_m1_upgrade_preserves_legacy_financial_fact(loader, neo4j_driver):
    query = neo4j_driver.execute_query
    for statement in schema_statements():
        if not any(name in statement for name in ("extraction_id_unique", "financial_fact_id_unique")):
            query(statement)
    query("CREATE (:FinancialFact {entity_id: 'M1', fiscal_year: 2022, account: 'REVENUE', fs_div: 'CFS'})"
          "-[:FACT_OF]->(:Entity {entity_id: 'M1'})")

    def counts():
        constraints = query("SHOW CONSTRAINTS YIELD name RETURN count(*) AS n").records[0]["n"]
        indexes = query("SHOW INDEXES YIELD type WHERE type <> 'LOOKUP' RETURN count(*) AS n").records[0]["n"]
        return constraints, indexes

    assert counts() == (7, 14)
    for _ in range(2):
        loader.ensure_schema()
    assert counts() == (9, 16)
    assert query("MATCH (n) RETURN count(n) AS n").records[0]["n"] == 2
    assert query("MATCH ()-[r]->() RETURN count(r) AS n").records[0]["n"] == 1
    assert query("MATCH (f:FinancialFact) RETURN f.fact_id AS id").records[0]["id"] is None
