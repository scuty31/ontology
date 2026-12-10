from collections import Counter
from datetime import date
from decimal import Decimal
import json
import re

import pytest
from rdflib import Graph, Literal
from rdflib.namespace import RDF, SKOS, XSD

from kgraph.common.config import Settings
from kgraph.query.service import GraphService
from kgraph.store.loader import load_ftc_completeness
from kgraph.store.rdf_export import KG, ONTOLOGY, ROOT, _code, _iri, build_graph, export_rdf, validate_shacl, write_turtle

CQ_DIR = ROOT / "ontology/cq_queries"
M1_ALIASES = {"rceptDate": "rcept_dt", "viewerUrl": "url", "ksicCode": "ksic_code"}


def test_mapper_iris_datatypes_and_ksic(mini):
    rows = {kind: [item.model_dump() for item in mini[kind]] for kind in ("entities", "evidence", "financials")}
    rows["activities"] = [item.model_dump() for item in mini["extraction_activities"]]
    rows["relations"] = [item.model_dump(exclude={"props"}) | item.props | (
        {"share_count": item.props["shares"]} if "shares" in item.props else {}
    ) for item in mini["relations"]]
    graph = build_graph(**rows)
    company = _iri("entity", "99990002")
    assert (company, RDF.type, KG.Organization) in graph and (company, RDF.type, KG.ListedCompany) in graph
    sector = graph.value(company, KG.industry)
    assert (sector, SKOS.broader, _code("ksic", "26")) in graph
    activity = rows["activities"][0]
    node = _iri("extraction", activity["extraction_id"])
    assert (node, RDF.type, KG.ExtractionActivity) in graph
    assert any(graph.triples((None, KG.extractedBy, node)))
    fact = rows["financials"][0]
    ident = _iri("financial-fact", fact["fact_id"])
    assert (ident, KG.account, _code("account", fact["account"])) in graph
    assert graph.value(ident, KG.valueKrw).datatype == XSD.integer
    assert all(value.datatype == XSD.date for value in graph.objects(None, KG.disclosedAt))
    assert not any(graph.triples((None, KG.hasSource, None)))
    assert not any(graph.triples((None, KG.hasTarget, None)))


def test_shacl_merges_ontology_and_separates_warnings(tmp_path):
    first = {"entity_id": "99990001", "kind": "ORG", "name_ko": "가상 A", "market": "UNKNOWN"}
    second = {**first, "entity_id": "99990002", "name_ko": "가상 B"}
    relation = dict(relation_id="rel:0000000000000001", rel_type="HOLDS_SHARES", src_id=first["entity_id"],
                    dst_id=second["entity_id"], basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 1),
                    method="STRUCTURED_API", confidence=1, evidence_ids=["ev:0000000000000001"])
    proof = dict(evidence_id="ev:0000000000000001", source_type="DART_API", rcept_no="20260301990001",
                 rcept_dt=date(2026, 3, 1), api_endpoint="otrCprInvstmntSttus", filer_id=first["entity_id"],
                 report_name="사업보고서 (2025.12)", bsns_year=2025)
    path = tmp_path / "test.ttl"
    graph = build_graph(entities=[first, second], relations=[relation], evidence=[proof])
    write_turtle(graph, path)
    report = validate_shacl(path)
    assert report.conforms and not report.violations and report.warnings
    graph.set((_iri("entity", first["entity_id"]), KG.market, _code("market", "KOSPI")))
    write_turtle(graph, path)
    report = validate_shacl(path)
    assert not report.conforms
    assert any("ListedCompany" in item.message for item in report.violations)


def _normalize(value):
    if isinstance(value, Literal):
        value = value.toPython()
    if hasattr(value, "to_native"):
        value = value.to_native()
    if isinstance(value, (float, Decimal)):
        return round(value, 9) if isinstance(value, float) else round(float(value), 9)
    return value.isoformat() if isinstance(value, date) else value


def _cypher_columns(cq, row, columns):
    if cq in ("CQ-03", "CQ-05"):
        return [row["listed_id"], row["listed_name"], row["hops"],
                *([row["side"]] if cq == "CQ-05" else []), "|".join(row["path_ids"])]
    if cq == "CQ-04":
        return [row["hops"], "|".join(row["path_ids"]), "".join(edge["traversed"][0] for edge in row["edges"]),
                "|".join(edge["relation_id"] for edge in row["edges"]),
                "|".join(edge["rcept_nos"][0] for edge in row["edges"])]
    return [row[M1_ALIASES.get(col, re.sub(r"[A-Z]", lambda m: "_" + m[0].lower(), col))] for col in columns]


@pytest.fixture
def source_graph(loaded, neo4j_driver, neo4j_settings, mini):
    loaded.compute_valid_to(ftc_completeness=load_ftc_completeness(ROOT / "tests/fixtures/store/ftc_manifest_m2.jsonl"))
    loaded.load_financials(mini["financials"])
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    return GraphService(settings, driver=neo4j_driver)


@pytest.mark.neo4j
def test_full_graph_shacl_and_all_cq(source_graph, tmp_path):
    path = tmp_path / "full.ttl"
    count = export_rdf(path, service=source_graph)
    report = validate_shacl(path)
    assert report.conforms and not report.violations, report.violations
    graph = Graph().parse(path)
    assert len(graph) == count
    graph.parse(ONTOLOGY)
    totals = Counter()
    for filename in sorted(CQ_DIR.glob("CQ-*.expected.json")):
        spec = json.loads(filename.read_text(encoding="utf-8"))
        cq = spec["cq"]
        query = (CQ_DIR / spec["sparql"]).read_text(encoding="utf-8")
        for case in spec["cases"]:
            raw = case["params"]
            bindings = {key: (_iri("entity", val) if key in {"x", "y", "z"} else
                              Literal(val, datatype=XSD.date) if key == "asOf" else Literal(val))
                        for key, val in raw.items()}
            result = graph.query(query, initBindings=bindings)
            assert [str(col) for col in result.vars] == spec["columns"]
            observed = Counter(tuple(_normalize(v) for v in row) for row in result)
            expected = Counter(tuple(_normalize(v) for v in row) for row in case["expected"])
            assert observed == expected, (cq, case["name"], observed - expected, expected - observed)
            if cq <= "CQ-09":
                cypher = (CQ_DIR / spec["cypher"]).read_text(encoding="utf-8")
                params = {re.sub(r"[A-Z]", lambda m: "_" + m[0].lower(), key):
                          (date.fromisoformat(val) if key == "asOf" else val) for key, val in raw.items()}
                if cq in ("CQ-03", "CQ-04", "CQ-05"):
                    params["hub_ids"] = []
                if cq == "CQ-04":
                    params["limit"] = 50
                rows = source_graph._run(cypher, **params)
                cypher_rows = Counter(tuple(_normalize(v) for v in _cypher_columns(cq, row, spec["columns"]))
                                      for row in rows)
                assert observed == cypher_rows, (cq, case["name"])
                totals["M1"] += 1
            else:
                totals["M2"] += 1
    assert totals == {"M1": 26, "M2": 25}
    print(f"triples={count}; SHACL violations=0 warnings={len(report.warnings)}; CQ={dict(totals)}")


@pytest.mark.neo4j
def test_subset_at_cutoff_preserves_required_references(source_graph, tmp_path):
    path = tmp_path / "subset.ttl"
    export_rdf(path, ["99990005", "99990008"], date(2025, 12, 31), service=source_graph)
    graph = Graph().parse(path)
    assert set(graph.objects(None, KG.relationId)) == {Literal("rel:0508202260000001")}
    assert set(graph.objects(None, KG.entityId)) == {Literal("99990005"), Literal("99990008")}
    assert len(list(graph.objects(None, KG.extractedBy))) == 1
    assert validate_shacl(path).conforms
    empty = tmp_path / "empty.ttl"
    assert export_rdf(empty, [], service=source_graph) == 0
