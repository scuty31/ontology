import json
from datetime import date
from pathlib import Path

import pytest
from rdflib import Graph, Namespace

from kgraph.common.models import Evidence
from kgraph.store.load import main
from kgraph.store.loader import load_ftc_completeness

pytestmark = pytest.mark.neo4j
ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "tests/fixtures/store/ftc_manifest_m2.jsonl"


def query(loader, cypher, **params):
    return loader._run(cypher, **params)


def dates(loader):
    rows = query(loader, "MATCH ()-[r]->() RETURN r.relation_id AS id, r.valid_to AS vt")
    return {row["id"]: row["vt"].to_native() for row in rows if row["vt"] is not None}


def test_activity_and_m2_properties(loaded, mini):
    stats = loaded.load_extraction_activities(mini["extraction_activities"] * 2)
    assert (stats.inserted, stats.updated, stats.rejected) == (0, 2, 0)
    assert query(loaded, "MATCH (n:ExtractionActivity) RETURN count(n) AS n") == [{"n": 2}]
    counts = query(loaded, "MATCH (n:Entity:BusinessGroup) WHERE n.group_category IS NOT NULL RETURN count(n) AS n")
    assert counts[0]["n"] > 0
    assert query(loaded, "MATCH (n:Entity:AnonymousCounterparty) RETURN count(n) AS n") == [{"n": 2}]
    rows = query(loaded, "MATCH (e:Evidence) WHERE e.source_type = 'DART_DOC' "
                 "RETURN e.section_id IS NOT NULL AND e.source_text_sha1 IS NOT NULL AS present")
    assert rows and all(row["present"] for row in rows)
    assert query(loaded, "MATCH (e:Evidence) WHERE e.source_type = 'DART_API' "
                        "AND (e.section_id IS NOT NULL OR e.source_text_sha1 IS NOT NULL) RETURN e") == []
    assert query(loaded, "MATCH ()-[r {relation_id:'rel:0511202570000001'}]->() "
                         "RETURN r.start_date IS :: DATE AS d, r.amount_krw IS :: INTEGER AS i, "
                         "r.amount_orig IS :: FLOAT AS f") == [{"d": True, "i": True, "f": True}]
    assert query(loaded, "MATCH ()-[r:SUPPLIES_TO]->() WHERE r.sales_ratio IS NOT NULL "
                         "AND NOT (r.sales_ratio IS :: FLOAT) RETURN r") == []


def test_relation_rejections_are_not_written(loaded, mini):
    base = next(rel for rel in mini["relations"] if rel.method == "LLM" and rel.rel_type == "GUARANTEES")
    examples = [
        {"props": {}},
        {"props": {"extraction_id": "ext:0000000000000000"}},
        {"props": {**base.props, "currency": "USD", "amount_krw": 1}},
        {"rel_type": "CREDIT_ENHANCEMENT", "props": base.props},
    ]
    rows = [base.model_copy(update=update | {"relation_id": f"rel:reject-{i}"})
            for i, update in enumerate(examples)]
    stats = loaded.load_relations(rows)
    assert stats.reject_reasons == {
        "extraction_id_rule": 1, "extraction_not_found": 1, "amount_krw_non_krw": 1,
        "missing_enhancement_type": 1,
    }
    assert query(loaded, "MATCH ()-[r]->() WHERE r.relation_id IN $ids RETURN r",
                 ids=[row.relation_id for row in rows]) == []


def test_combined_ttl_periods_and_ftc_completeness(loaded):
    graph = Graph()
    for path in ("examples.ttl", "examples_m2.ttl"):
        graph.parse(ROOT / "ontology" / path, format="turtle")
    ns = Namespace(dict(graph.namespaces())["kg"])
    expected = {str(graph.value(subject, ns.relationId)): value.toPython()
                for subject, value in graph.subject_objects(ns.validTo)}
    assert len(expected) == 10
    summary = load_ftc_completeness(MANIFEST)
    loaded.compute_valid_to(ftc_completeness=summary)
    assert dates(loaded) == expected
    stats = loaded.compute_valid_to(ftc_completeness=summary)
    assert (stats.closed, stats.opened) == (0, 0)
    loaded.compute_valid_to()
    assert dates(loaded) == expected
    summary["affiliationCompSttusList"]["202605"] = False
    stats = loaded.compute_valid_to(ftc_completeness=summary)
    assert (stats.closed, stats.opened) == (0, 2)
    assert dates(loaded) == {key: value for key, value in expected.items() if value != date(2026, 5, 1)}


def test_evidence_only_report_and_other_sources_untouched(loaded, mini):
    current = next(rel for rel in mini["relations"] if rel.relation_id == "rel:0508202560000001")
    primary = next(ev for ev in mini["evidence"] if ev.evidence_id == current.evidence_ids[0])
    ghost = primary.model_copy(update={"evidence_id": "ev:ghost", "rcept_no": "20270325990505",
                                       "rcept_dt": date(2027, 3, 25)})
    loaded.load_evidence([ghost])
    for source in ("DERIVED", "USER"):
        ident = f"ev:{source}"
        ev = Evidence(**(primary.model_dump() | {"evidence_id": ident, "source_type": source}))
        loaded.load_evidence([ev])
        r = current.model_copy(update={"relation_id": f"rel:{source}", "evidence_ids": [ident]})
        assert loaded.load_relations([r]).inserted == 1
    query(loaded, "MATCH ()-[r]->() WHERE r.relation_id IN ['rel:DERIVED','rel:USER'] "
                  "SET r.valid_to = date('2030-01-01')")
    stats = loaded.compute_valid_to()
    assert (stats.closed, stats.opened) == (0, 0)
    valid_to = dates(loaded)
    assert current.relation_id not in valid_to
    assert valid_to["rel:DERIVED"] == valid_to["rel:USER"] == date(2030, 1, 1)


def test_cli_ftc_manifest_and_repeat(loader, fixture_dir, monkeypatch, capsys, neo4j_settings):
    from kgraph.common.config import get_settings

    monkeypatch.setenv("NEO4J_URI", neo4j_settings.uri)
    monkeypatch.setenv("NEO4J_USER", neo4j_settings.user)
    monkeypatch.setenv("NEO4J_PASSWORD", neo4j_settings.password)
    get_settings.cache_clear()
    args = ["--all", "--input-dir", str(fixture_dir), "--no-hubs", "--ftc-manifest", str(MANIFEST)]
    try:
        assert main(args) == 0
        first = json.loads(capsys.readouterr().out)
        assert first["extraction_activities"]["inserted"] == 2
        assert first["valid_to"]["closed"] == 10
        assert main(args) == 0
        second = json.loads(capsys.readouterr().out)
        assert second["extraction_activities"]["updated"] == 2
        assert second["valid_to"]["closed"] == 0
    finally:
        get_settings.cache_clear()
