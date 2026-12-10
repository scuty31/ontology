"""Compare the original M2 Cypher queries with their ordered fixture expectations."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pytest
from neo4j.exceptions import Neo4jError

from kgraph.store.loader import load_ftc_completeness

ROOT = Path(__file__).resolve().parents[2]
CQ_DIR = ROOT / "ontology/cq_queries"
CQS = tuple(f"CQ-{number}" for number in range(10, 18))
MANIFEST = ROOT / "tests/fixtures/store/ftc_manifest_m2.jsonl"
PARAMS = {"asOf": "as_of", "relationId": "relation_id", "x": "x", "z": "z", "year": "year"}
COL_ALIAS = {}
XFAIL = {"CQ-17-1": "feedback T-67 #1"}


class CypherMismatch(AssertionError):
    """A difference observed between the query output and its golden fixture."""


def _cases():
    for cq in CQS:
        data = json.loads((CQ_DIR / f"{cq}.expected.json").read_text(encoding="utf-8"))
        for index, case in enumerate(data["cases"]):
            yield f"{cq}-{index}", cq, data["columns"], case


def _parametrize():
    for ident, cq, columns, case in _cases():
        marks = []
        if ident in XFAIL:
            marks.append(pytest.mark.xfail(strict=True, raises=CypherMismatch, reason=XFAIL[ident]))
        yield pytest.param(cq, columns, case, id=ident, marks=marks)


def _normalize(value):
    if hasattr(value, "to_native"):
        value = value.to_native()
    return value.isoformat() if isinstance(value, date) else value


def _execute(run_cypher, cq, case):
    params = {
        PARAMS[name]: date.fromisoformat(value) if name == "asOf" else int(value) if name == "year" else value
        for name, value in case["params"].items()
    }
    return run_cypher((CQ_DIR / f"{cq}.cypher").read_text(encoding="utf-8"), **params)


@pytest.fixture
def loaded_m2(loaded):
    loaded.compute_valid_to(ftc_completeness=load_ftc_completeness(MANIFEST))
    return loaded


def test_m2_case_inventory():
    identifiers = [ident for ident, *_ in _cases()]
    assert len(identifiers) == len(set(identifiers)) == 25
    assert set(XFAIL) <= set(identifiers)


@pytest.mark.neo4j
def test_m2_fixture_prerequisites(loaded_m2, run_cypher):
    expected = {"rel:01c1202540000001": "2026-05-01", "rel:02c1202540000001": "2026-05-01",
                "rel:0508202260000001": "2026-03-25"}
    rows = run_cypher("MATCH ()-[r]->() WHERE r.relation_id IN $ids "
                      "RETURN r.relation_id AS id, r.valid_to AS valid_to", ids=list(expected))
    assert len(rows) == len(expected)
    assert {row["id"]: _normalize(row["valid_to"]) for row in rows} == expected
    assert run_cypher("MATCH (a:ExtractionActivity) RETURN count(a) AS count") == [{"count": 2}]


@pytest.mark.neo4j
@pytest.mark.parametrize("cq,columns,case", tuple(_parametrize()))
def test_m2_cypher_matches_expected(cq, columns, case, loaded_m2, run_cypher):
    try:
        rows = _execute(run_cypher, cq, case)
    except Neo4jError as error:
        raise CypherMismatch(f"{error.code}: {error.message}") from None
    keys = [COL_ALIAS.get(column, re.sub(r"([A-Z])", lambda match: "_" + match[1].lower(), column))
            for column in columns]
    for row in rows:
        missing = sorted(set(keys) - row.keys())
        extra = sorted(row.keys() - set(keys) - {"evidence_ids"})
        if missing or extra:
            raise CypherMismatch(f"missing columns={missing}, extra columns={extra}; actual={rows[:3]!r}")
    actual = [[_normalize(row[key]) for key in keys] for row in rows]
    if actual != case["expected"]:
        raise CypherMismatch(f"expected {len(case['expected'])} rows {case['expected'][:3]!r}; "
                             f"actual {len(actual)} rows {actual[:3]!r}")


@pytest.mark.neo4j
def test_m2_cypher_evidence_exists(loaded_m2, run_cypher):
    evidence_ids, errors = set(), set()
    for ident, cq, _, case in _cases():
        try:
            rows = _execute(run_cypher, cq, case)
        except Neo4jError:
            errors.add(ident)
            continue
        for row in rows:
            evidence_ids.update(row.get("evidence_ids") or [])
    assert evidence_ids, "No evidence returned from the successfully executed queries"
    existing = run_cypher("MATCH (e:Evidence) WHERE e.evidence_id IN $ids RETURN e.evidence_id AS id",
                          ids=sorted(evidence_ids))
    assert {row["id"] for row in existing} == evidence_ids
    assert errors <= XFAIL.keys(), f"Unexpected Cypher errors: {sorted(errors - XFAIL.keys())}"
    print(f"SC-06 checked {len(evidence_ids)} evidence IDs; Cypher errors excluded: {sorted(errors)}")
