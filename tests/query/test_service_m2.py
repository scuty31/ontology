"""Prepared 7688 integration tests for the F-11 M2 query contract."""
import json
from datetime import date
from pathlib import Path

import pytest

from kgraph.store.loader import load_ftc_completeness

ROOT = Path(__file__).resolve().parents[2]
CQ_DIR = ROOT / "ontology/cq_queries"
AS_OF = date(2026, 12, 1)
pytestmark = pytest.mark.neo4j


@pytest.fixture
def m2_service(svc, loaded):
    loaded.compute_valid_to(ftc_completeness=load_ftc_completeness(ROOT / "tests/fixtures/store/ftc_manifest_m2.jsonl"))
    return svc


@pytest.mark.parametrize(("cq", "kind", "direction"), [
    ("CQ-10", "GUARANTEES", "OUT"), ("CQ-11", "GUARANTEES", "IN"),
    ("CQ-12", "SUPPLIES_TO", "BOTH"), ("CQ-14", "CREDIT_ENHANCEMENT", "OUT"),
])
def test_m2_relationship_queries_match_fixtures(m2_service, cq, kind, direction):
    fixture = json.loads((CQ_DIR / f"{cq}.expected.json").read_text(encoding="utf-8"))
    for case in fixture["cases"]:
        params = case["params"]
        as_of = date.fromisoformat(params["asOf"])
        x = params["x"]
        edges = m2_service.get_relations(x, [kind], direction=direction, as_of=as_of)
        rows = []
        for edge in edges:
            outward = edge.src_id == x
            peer = m2_service.get_entity(edge.dst_id if outward else edge.src_id)
            evidence = m2_service.get_evidence(edge.evidence_ids)[0]
            props = edge.model_dump(mode="json")["props"]
            values = {
                "guaranteedId": peer.entity_id, "guarantorId": peer.entity_id, "beneficiaryId": peer.entity_id,
                "counterpartyId": peer.entity_id, "guaranteedName": peer.name_ko, "guarantorName": peer.name_ko,
                "beneficiaryName": peer.name_ko, "counterpartyName": peer.name_ko, "market": peer.market,
                "isAnonymous": peer.kind == "ANONYMOUS", "role": "CUSTOMER" if outward else "SUPPLIER",
                "amountOriginal": props.get("amount_orig"), "currency": props.get("currency"),
                "amountKrw": props.get("amount_krw"), "amountBasis": props.get("amount_basis"),
                "creditorName": props.get("creditor_name"), "startDate": props.get("start_date"),
                "endDate": props.get("end_date"), "basisDate": props.get("basis_date"),
                "method": edge.method, "confidence": edge.confidence, "filerId": evidence.filer_id,
                "relationId": edge.relation_id, "salesRatio": props.get("sales_ratio"),
                "purchaseRatio": props.get("purchase_ratio"), "product": props.get("product"),
                "enhancementType": props.get("enhancement_type"),
            }
            rows.append([values[column] for column in fixture["columns"]])
        if cq == "CQ-12":
            rows.sort(key=lambda row: (row[0], row[1], row[-1]))
        assert rows == case["expected"], case["name"]


def test_group_membership_and_extraction_activity(m2_service):
    fixture = json.loads((CQ_DIR / "CQ-13.expected.json").read_text(encoding="utf-8"))
    for case in fixture["cases"]:
        params = case["params"]
        as_of = date.fromisoformat(params["asOf"])
        group_ids = sorted({edge.dst_id for edge in m2_service.get_relations(
            params["x"], ["MEMBER_OF_GROUP"], direction="OUT", as_of=as_of,
        )})
        result = []
        for group_id in group_ids:
            group = m2_service.get_entity(group_id)
            for edge in m2_service.get_relations(group_id, ["MEMBER_OF_GROUP"], direction="IN", as_of=as_of):
                member = m2_service.get_entity(edge.src_id)
                evidence = m2_service.get_evidence(edge.evidence_ids)[0]
                result.append([group_id, group.name_ko, group.controlling_person_name, group.group_category,
                               member.entity_id, member.name_ko, member.market, member.is_resolved, edge.method,
                               evidence.source_type, edge.props["basis_date"].isoformat(), edge.relation_id])
        assert result == case["expected"], case["name"]

    fixture = json.loads((CQ_DIR / "CQ-15.expected.json").read_text(encoding="utf-8"))
    for case in fixture["cases"]:
        edge = m2_service.get_relation(case["params"]["relationId"])
        extraction_id = edge.props.get("extraction_id")
        activity = m2_service.get_extraction_activity(extraction_id) if extraction_id else None
        activity_columns = ([activity.extraction_id, activity.model_id, activity.prompt_version, activity.pipeline_version]
                            if activity else [None] * 4)
        rows = [[edge.rel_type, edge.method, edge.confidence, *activity_columns, e.evidence_id, e.source_type,
                 e.rcept_no, e.report_name, e.api_endpoint, e.section_id, e.doc_locator, e.snippet,
                 e.source_text_sha1, e.filer_id] for e in sorted(m2_service.get_evidence(edge.evidence_ids),
                                                                key=lambda item: item.evidence_id)]
        assert rows == case["expected"], case["name"]


def test_financials_and_exposure_match_m2_scenarios(m2_service):
    data = json.loads((CQ_DIR / "CQ-16.expected.json").read_text(encoding="utf-8"))
    for case in data["cases"]:
        params = case["params"]
        facts = m2_service.get_financials(params["x"], list(range(params["year"] - 2, params["year"] + 1)),
                                          date.fromisoformat(params["asOf"]))
        assert [[f.fiscal_year, f.account, f.value_krw, f.fs_div, f.disclosed_at.isoformat(), f.fact_id]
                for f in facts] == case["expected"]
    data = json.loads((CQ_DIR / "CQ-17.expected.json").read_text(encoding="utf-8"))
    for case in data["cases"]:
        params = case["params"]
        item = m2_service.get_exposure_ratio(params["x"], params["z"], date.fromisoformat(params["asOf"]))
        book, guarantee, exposure, equity, year, _, foreign = case["expected"][0]
        assert (item.book_value_krw, item.guarantee_krw, item.exposure_krw, item.equity_krw,
                item.equity_fiscal_year, item.foreign_guarantee_count) == (book, guarantee, exposure, equity, year, foreign)
        assert item.ratio == (exposure / equity if equity else None)
        assert sum(item.guarantee_krw_by_basis.values()) == guarantee


def test_report_snapshot_preserves_ties_and_does_not_fall_back(m2_service, run_cypher):
    source, target = "99990005", "99990008"
    run_cypher(
        "MATCH (x:Entity {entity_id:$source})-[r:GUARANTEES {relation_id:'rel:0508202560000001'}]->"
        "(z:Entity {entity_id:$target}) "
        "CREATE (x)-[same:GUARANTEES]->(z), (x)-[old:GUARANTEES]->(z) "
        "SET same = r {.*, relation_id:'test:m2-same', confidence:0.8}, "
        "old = r {.*, relation_id:'test:m2-old', basis_date:date('2024-12-31'), "
        "disclosed_at:date('2025-03-25'), confidence:1.0}",
        source=source, target=target,
    )
    _, subgraph = m2_service.subgraph([source, target], as_of=AS_OF)
    same_report_ids = ["rel:0508202560000001", "test:m2-same"]
    assert [edge.relation_id for edge in subgraph if edge.rel_type == "GUARANTEES"] == same_report_ids
    edges = m2_service.get_relations(source, ["GUARANTEES"], as_of=AS_OF, min_confidence=0.9)
    assert not any(edge.dst_id == target for edge in edges)


def test_financials_fall_back_to_visible_ofs_until_cfs_is_disclosed(m2_service, run_cypher):
    entity_id = "99990002"
    run_cypher(
        "MATCH (x:Entity {entity_id:$id})<-[:FACT_OF]-"
        "(f:FinancialFact {fact_id:'fin:02f2025000000006'}) "
        "CREATE (o:FinancialFact)-[:FACT_OF]->(x) "
        "SET o = f {.*, fact_id:'test:m2-ofs', fs_div:'OFS', disclosed_at:date('2026-03-01'), "
        "value_krw:750000000000}",
        id=entity_id,
    )
    early = m2_service.get_financials(entity_id, [2025], date(2026, 3, 1))
    assert [(fact.account, fact.fs_div, fact.value_krw) for fact in early] == [
        ("TOTAL_EQUITY", "OFS", 750_000_000_000),
    ]
    latest = m2_service.get_financials(entity_id, [2025], AS_OF)
    assert [(fact.fs_div, fact.value_krw) for fact in latest if fact.account == "TOTAL_EQUITY"] == [
        ("CFS", 800_000_000_000),
    ]
