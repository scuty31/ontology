"""T-69 Claude cross QA (2026-12-13): independent edge/invalid/ontology-violation cases for RDF export."""
from datetime import date
from decimal import Decimal

import pytest
from rdflib import Graph, Literal
from rdflib.compare import isomorphic
from rdflib.namespace import RDF, SKOS, XSD

from kgraph.common.config import Settings
from kgraph.query.service import GraphService
from kgraph.store.loader import load_ftc_completeness
from kgraph.store.rdf_export import (KG, ROOT, _code, _iri, build_graph, export_rdf, validate_shacl,
                                     write_turtle)

ORG = {"entity_id": "99990001", "kind": "ORG", "name_ko": "가상 A", "market": "UNKNOWN"}


def _rel(**kw):
    base = dict(relation_id="rel:0000000000000001", rel_type="HOLDS_SHARES", src_id="99990001", dst_id="99990002",
                basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 1), method="STRUCTURED_API",
                confidence=1, evidence_ids=["ev:0000000000000001"])
    return base | kw


def test_empty_inputs_zero_triples(tmp_path):
    g = build_graph(entities=[], relations=[], evidence=[])
    assert len(g) == 0
    assert write_turtle(g, tmp_path / "sub" / "dir" / "e.ttl") == 0
    assert (tmp_path / "sub/dir/e.ttl").exists()


def test_unknown_relation_type_and_entity_kind_raise():
    with pytest.raises(KeyError):
        build_graph(entities=[], relations=[_rel(rel_type="NOPE")], evidence=[])
    with pytest.raises(KeyError):
        build_graph(entities=[{**ORG, "kind": "ROBOT"}], relations=[], evidence=[])


def test_non_integral_and_non_finite_numbers_rejected():
    with pytest.raises(ValueError):
        build_graph(entities=[], relations=[_rel(book_value_krw=1.5)], evidence=[])
    with pytest.raises(ValueError):
        build_graph(entities=[], relations=[_rel(share_ratio=float("nan"))], evidence=[])


def test_decimal_and_integer_literal_types_and_null_skipped():
    g = build_graph(entities=[], relations=[_rel(share_ratio=12.5, share_count=10, valid_to=None)], evidence=[])
    s = _iri("relation", "rel:0000000000000001")
    assert g.value(s, KG.shareRatio) == Literal(Decimal("12.5"), datatype=XSD.decimal)
    assert g.value(s, KG.shareCount).datatype == XSD.integer
    assert g.value(s, KG.validTo) is None


def test_ksic_two_digit_code_has_no_self_broader():
    g = build_graph(entities=[{**ORG, "induty_code": "26"}], relations=[], evidence=[])
    node = _code("ksic", "26")
    assert (node, SKOS.broader, node) not in g and (node, RDF.type, SKOS.Concept) in g


def test_org_without_market_is_unknown_not_listed():
    g = build_graph(entities=[{k: v for k, v in ORG.items() if k != "market"}], relations=[], evidence=[])
    e = _iri("entity", "99990001")
    assert (e, KG.market, _code("market", "UNKNOWN")) in g and (e, RDF.type, KG.ListedCompany) not in g


def test_iri_special_characters_are_quoted():
    assert str(_iri("evidence", "ev:a b/c")).endswith("evidence/a%20b%2Fc")
    assert str(_iri("entity", "dart:001")).endswith("entity/dart-001")


def test_shacl_detects_missing_name_and_bad_confidence(tmp_path):
    bad = {k: v for k, v in ORG.items() if k != "name_ko"}
    g = build_graph(entities=[bad, {**ORG, "entity_id": "99990002"}], relations=[_rel(confidence=1)],
                    evidence=[])
    p = tmp_path / "bad.ttl"
    write_turtle(g, p)
    r = validate_shacl(p)
    assert not r.conforms and any("nameKo" in (f.path or "") for f in r.violations)


def test_shacl_missing_method_is_violation(tmp_path):
    g = build_graph(entities=[ORG, {**ORG, "entity_id": "99990002"}], relations=[_rel()], evidence=[])
    g.remove((None, KG.method, None))
    p = tmp_path / "nomethod.ttl"
    write_turtle(g, p)
    r = validate_shacl(p)
    assert not r.conforms and any("method" in (f.path or "") for f in r.violations)


@pytest.mark.neo4j
class TestDb:
    @pytest.fixture
    def source(self, loaded, neo4j_driver, neo4j_settings, mini):
        loaded.compute_valid_to(ftc_completeness=load_ftc_completeness(ROOT / "tests/fixtures/store/ftc_manifest_m2.jsonl"))
        loaded.load_financials(mini["financials"])
        s = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                     neo4j_password=neo4j_settings.password)
        return GraphService(s, driver=neo4j_driver)

    def test_export_is_deterministic_and_cutoff_before_data_has_no_relations(self, source, tmp_path):
        a, b = tmp_path / "a.ttl", tmp_path / "b.ttl"
        assert export_rdf(a, service=source) == export_rdf(b, service=source)
        assert isomorphic(Graph().parse(a), Graph().parse(b))
        c = tmp_path / "c.ttl"
        export_rdf(c, as_of=date(2000, 1, 1), service=source)
        g = Graph().parse(c)
        assert not list(g.objects(None, KG.relationId)) and not list(g.objects(None, KG.valueKrw))
        assert validate_shacl(c).conforms

    def test_subset_is_closed_under_evidence_and_filer_references(self, source, tmp_path):
        p = tmp_path / "s.ttl"
        export_rdf(p, ["99990005", "99990008"], service=source)
        g = Graph().parse(p)
        defined = set(g.subjects(RDF.type, KG.Entity)) | set(g.subjects(RDF.type, KG.Evidence))
        for pred in (KG.filer, KG.hasEvidence, KG.shareholder, KG.investee, KG.guarantor, KG.guaranteedParty):
            assert set(g.objects(None, pred)) <= defined, pred
        assert validate_shacl(p).conforms

    def test_duplicate_and_unknown_entity_ids_are_tolerated(self, source, tmp_path):
        p = tmp_path / "d.ttl"
        n = export_rdf(p, ["99990005", "99990005", "does-not-exist"], service=source)
        assert n > 0 and len(Graph().parse(p)) == n

    def test_validate_does_not_mutate_input_file(self, source, tmp_path):
        p = tmp_path / "f.ttl"
        export_rdf(p, service=source)
        before = p.read_bytes()
        validate_shacl(p)
        assert p.read_bytes() == before
