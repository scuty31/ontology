"""F-00 M2 examples fidelity and reference checks."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import get_args

import pytest
from rdflib import Graph, Namespace, RDF

from kgraph.common.io import read_jsonl
from kgraph.common.models import (
    EnhancementType, Entity, Evidence, ExtractionActivity, FinancialFact, Relation,
)

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests" / "fixtures" / "mini_graph"
KG = Namespace("https://w3id.org/kgraph/ontology/")
M2_RELATIONS = {
    "GuaranteeRelation": ("GUARANTEES", "guarantor", "guaranteedParty"),
    "CreditEnhancementRelation": ("CREDIT_ENHANCEMENT", "enhancementProvider", "enhancementBeneficiary"),
    "SupplyRelation": ("SUPPLIES_TO", "supplier", "customer"),
    "GroupMembership": ("MEMBER_OF_GROUP", "groupMember", "group"),
}


@pytest.fixture(scope="module")
def ttl():
    return Graph().parse(ROOT / "ontology" / "examples.ttl").parse(ROOT / "ontology" / "examples_m2.ttl")


def _ref(ttl, node, predicate, identifier):
    return str(ttl.value(ttl.value(node, KG[predicate]), KG[identifier]))


def test_m2_relations_match_combined_ttl(ttl):
    relations = {row.relation_id: row for row in read_jsonl(FIX / "relations.jsonl", Relation)
                 if row.rel_type != "HOLDS_SHARES"}
    expected_ids = set()
    for rdf_class, (rel_type, src, dst) in M2_RELATIONS.items():
        for node in ttl.subjects(RDF.type, KG[rdf_class]):
            relation_id = str(ttl.value(node, KG.relationId))
            expected_ids.add(relation_id)
            row = relations[relation_id]
            assert row.rel_type == rel_type
            assert (row.src_id, row.dst_id) == (_ref(ttl, node, src, "entityId"), _ref(ttl, node, dst, "entityId"))
            assert row.basis_date == ttl.value(node, KG.basisDate).toPython()
            assert row.disclosed_at == ttl.value(node, KG.disclosedAt).toPython()
            assert row.method == str(ttl.value(node, KG.method)).rsplit("/", 1)[-1]
            assert row.confidence == float(ttl.value(node, KG.confidence))
            assert set(row.evidence_ids) == {str(ttl.value(ev, KG.evidenceId)) for ev in ttl.objects(node, KG.hasEvidence)}
    assert set(relations) == expected_ids
    for row in map(json.loads, (FIX / "relations.jsonl").read_text(encoding="utf-8").splitlines()):
        if row["relation_id"] in expected_ids:
            assert "valid_to" not in row


def test_extraction_evidence_and_m2_properties(ttl):
    activity = {row.extraction_id: row for row in read_jsonl(FIX / "extraction_activities.jsonl", ExtractionActivity)}
    assert len(activity) == 2
    assert set(activity) == {str(value) for value in ttl.objects(None, KG.extractionId)}
    evidence = {row.evidence_id: row for row in read_jsonl(FIX / "evidence.jsonl", Evidence)}
    rdf_evidence = {str(eid): node for node, eid in ttl.subject_objects(KG.evidenceId)}
    rdf_relations = {str(rid): node for node, rid in ttl.subject_objects(KG.relationId)}
    for row in read_jsonl(FIX / "relations.jsonl", Relation):
        if row.rel_type == "CREDIT_ENHANCEMENT":
            assert row.props["enhancement_type"] in get_args(EnhancementType)
        if row.props.get("currency") not in (None, "KRW"):
            assert "amount_krw" not in row.props
        if row.rel_type == "MEMBER_OF_GROUP":
            assert set(row.props) <= {"extraction_id"}
        if row.method != "LLM":
            assert "extraction_id" not in row.props
            continue
        assert row.props["extraction_id"] in activity
        rdf_relation = rdf_relations[row.relation_id]
        assert row.props["extraction_id"] == _ref(ttl, rdf_relation, "extractedBy", "extractionId")
        for eid in row.evidence_ids:
            ev = evidence[eid]
            assert ev.source_type == "DART_DOC" and ev.snippet and ev.section_id and ev.filer_id
            assert re.fullmatch(r"[0-9a-f]{40}", ev.source_text_sha1 or "")
            assert ev.source_text_sha1 == str(ttl.value(rdf_evidence[eid], KG.sourceTextSha1))
            assert ev.section_id == str(ttl.value(rdf_evidence[eid], KG.sectionId))
    assert all(ev.api_endpoint in {"appnGroupSttusList", "affiliationCompSttusList"}
               for ev in evidence.values() if ev.source_type == "FTC_API")


def test_financial_fact_ids_and_group_attributes(ttl):
    facts = list(read_jsonl(FIX / "financials.jsonl", FinancialFact))
    assert len(facts) == len({row.fact_id for row in facts}) == 18
    assert {r.fact_id for r in facts} == {str(value) for value in ttl.objects(None, KG.factId)}
    group = next(row for row in read_jsonl(FIX / "entities.jsonl", Entity) if row.entity_id == "GRP:G9001")
    assert group.controlling_person_name == "김가온"
    assert group.group_category == "DISCLOSURE_SUBJECT"
    assert group.evidence_ids == ["ev:fc22026500000000"]

