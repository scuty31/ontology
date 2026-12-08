import hashlib
import json
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace, RDF

from kgraph.common.ids import make_extraction_id, make_fact_id, make_group_id, make_unresolved_id
from kgraph.common.models import Entity, Evidence, ExtractionActivity, FinancialFact

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "mini_graph"


@pytest.mark.parametrize(("filename", "model", "optional"), [
    ("entities.jsonl", Entity, ("controlling_person_name", "group_category")),
    ("evidence.jsonl", Evidence, ("section_id", "source_text_sha1")),
])
def test_m1_jsonl_roundtrip(filename, model, optional):
    llm_evidence_ids = set()
    if model is Evidence:
        for relation_line in (FIXTURES / "relations.jsonl").read_text(encoding="utf-8").splitlines():
            relation = json.loads(relation_line)
            if relation["method"] == "LLM":
                llm_evidence_ids.update(relation["evidence_ids"])
    m2_count = 0
    for line in (FIXTURES / filename).read_text(encoding="utf-8").splitlines():
        item = model.model_validate_json(line)
        is_m2 = (item.entity_id.startswith("GRP:") if isinstance(item, Entity)
                 else item.evidence_id in llm_evidence_ids)
        m2_count += is_m2
        if is_m2:
            assert all(getattr(item, field) is not None for field in optional)
        else:
            assert all(getattr(item, field) is None for field in optional)
        assert item.model_dump(mode="json", exclude_unset=True) == json.loads(line)
        assert model.model_validate_json(item.model_dump_json()) == item
    assert m2_count > 0


def test_extraction_activity_roundtrip():
    item = ExtractionActivity(extraction_id="ext:1", model_id="model", prompt_version="v1",
                              pipeline_version="v2")
    assert ExtractionActivity.model_validate_json(item.model_dump_json()) == item


def test_m2_ids():
    fact_digest = hashlib.sha1(b"99990002|2025|TOTAL_ASSETS|CFS").hexdigest()
    assert make_fact_id("99990002", 2025, "TOTAL_ASSETS", "CFS") == "fin:" + fact_digest[:16]
    extraction_digest = hashlib.sha1(b"model|v1|v2").hexdigest()
    assert make_extraction_id("model", "v1", "v2") == "ext:" + extraction_digest[:16]
    group_digest = hashlib.sha1("가나그룹".encode()).hexdigest()
    assert make_group_id("G9001", "가나그룹") == "GRP:G9001"
    assert make_group_id(None, "(주)가나그룹") == make_group_id("", "가나그룹") == "GRP:NAME-" + group_digest[:12]
    assert make_unresolved_id("(주)가나그룹") == "UNR:" + group_digest[:12]


@pytest.mark.parametrize(("code", "name"), [(None, None), ("", ""), (None, " ")])
def test_group_id_needs_code_or_name(code, name):
    with pytest.raises(ValueError):
        make_group_id(code, name)


def test_fixture_fact_ids_match_ontology():
    graph = Graph()
    for filename in ("examples.ttl", "examples_m2.ttl"):
        graph.parse(ROOT / "ontology" / filename, format="turtle")
    kg = Namespace("https://w3id.org/kgraph/ontology/")
    entities = Namespace("https://w3id.org/kgraph/id/entity/")
    accounts = Namespace("https://w3id.org/kgraph/code/account/")
    facts = [FinancialFact.model_validate_json(line)
             for line in (FIXTURES / "financials.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(facts) == len({fact.fact_id for fact in facts}) == 18
    for fact in facts:
        subject = graph.value(predicate=kg.factId, object=Literal(fact.fact_id), any=False)
        assert subject is not None
        assert (subject, RDF.type, kg.FinancialFact) in graph
        assert (subject, kg.reportingEntity, entities[fact.entity_id]) in graph
        assert (subject, kg.account, accounts[fact.account]) in graph
        assert (subject, kg.fsDiv, Literal(fact.fs_div)) in graph
        assert int(graph.value(subject, kg.fiscalYear)) == fact.fiscal_year
