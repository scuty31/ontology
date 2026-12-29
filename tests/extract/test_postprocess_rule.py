"""T-119 R3, R3-1: rule provenance and same-merge-key merging in F-16 (spec 17.5, case 1)."""
import hashlib
import itertools
from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from kgraph.common.ids import make_extraction_id
from kgraph.extract import postprocess as pp
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta

ROW = "|가상 매출처|은행|100|"
SENTENCES = [f"문장 {i}: 가상 매출처에 100원을 보증한다." for i in range(8)]
NEW_KEYS = ("merged_relation_count", "merged_relation_ids", "discarded_activity_count", "discarded_activities",
            "discarded_value_count", "discarded_values", "lost_enhancement_type_count", "lost_enhancement_types")
RULE = {"rule_version": "rules-test"}
COLUMNS = {"model": "m", "prompt_version": "columns", "rule_version": "rules-test"}
LLM = {"model": "m", "prompt_version": "v4"}


@pytest.fixture
def context():
    text = "\n".join([ROW, *SENTENCES])
    chunk = Chunk(chunk_id="chunk.1", rcept_no="20260331000001", section_id="XI.2", section_title="우발부채",
                  text=text, char_start=0, char_end=len(text), target_rel_types=["GUARANTEES"],
                  text_sha1=hashlib.sha1(text.encode()).hexdigest())
    filing = FilingMeta(rcept_no=chunk.rcept_no, corp_code="00000001", corp_name="가상 공급사",
                        report_nm="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 31))
    resolver = Mock()
    resolver.resolve.side_effect = lambda ref, **_: SimpleNamespace(
        entity_id={"가상 공급사": "00000001"}.get(ref.name_raw, "00000002"), score=1, kind="ORG",
        name_clean=ref.name_raw)
    return chunk, filing, resolver


def raw(**fields):
    return dict(rel_type="GUARANTEES", subject_name="가상 공급사", object_name="가상 매출처", is_anonymous=False,
                creditor_name=None, amount=100, amount_unit_raw="원", currency=None, amount_basis="LIMIT",
                ratio_pct=None, product=None, enhancement_type=None, start_date=None, end_date=None,
                basis_date=None, evidence_text=ROW, confidence=1.0) | fields


def run(context, *items):
    chunk, filing, resolver = context
    results = [ExtractionResult(chunk_id=chunk.chunk_id, relations=rows, **versions) for versions, rows in items]
    return pp.postprocess(results, {chunk.chunk_id: chunk}, resolver, pp.load_policy(),
                          filings={filing.rcept_no: filing})


def test_rule_method_and_activity(context):
    out = run(context, (RULE, [raw()]))
    relation, activity = out.relations[0], out.extraction_activities[0]
    assert relation.method == "RULE" and relation.confidence == 1.0
    assert relation.props["extraction_id"] == activity.extraction_id == make_extraction_id(
        None, None, pp.PIPELINE_VERSION, "rules-test")
    assert (activity.model_id, activity.prompt_version, activity.rule_version) == (None, None, "rules-test")
    assert out.evidence[0].source_type == "DART_DOC" and out.evidence[0].section_id == "XI.2"


def test_rule_wins_over_llm_whatever_the_evidence_order(context):
    alone = run(context, (RULE, [raw()])).relations[0]
    smaller = 0
    for sentence in SENTENCES:
        text = raw(evidence_text=sentence, amount_basis="BALANCE", confidence=0.9)
        merged = run(context, (RULE, [raw()]), (LLM, [text]))
        assert len(merged.relations) == 1 and len(merged.extraction_activities) == 2
        relation = merged.relations[0]
        assert relation.model_copy(update={"evidence_ids": alone.evidence_ids}) == alone
        assert relation.evidence_ids[0] == alone.evidence_ids[0] and len(relation.evidence_ids) == 2
        assert {ev.evidence_id for ev in merged.evidence} == set(relation.evidence_ids)
        smaller += relation.evidence_ids[1] < relation.evidence_ids[0]
        report = pp.drop_report(merged)
        assert report["merged_relation_ids"] == [relation.relation_id]
        assert report["discarded_activity_count"] == 1
        assert {(item["field"], item["value"]) for item in report["discarded_values"]} == {
            ("amount_basis", "BALANCE"), ("confidence", 0.9)}
    assert smaller  # at least one LLM evidence ID sorts before the rule evidence ID


def test_input_order_and_route_priority(context):
    items = [(RULE, [raw()]), (COLUMNS, [raw(evidence_text=SENTENCES[0], confidence=0.8)]),
             (LLM, [raw(evidence_text=SENTENCES[1], confidence=0.9)]), (LLM, [raw(evidence_text=SENTENCES[2])])]
    outputs = [run(context, *order) for order in itertools.permutations(items)]
    assert all(out == outputs[0] and pp.drop_report(out) == pp.drop_report(outputs[0]) for out in outputs)
    assert len(outputs[0].relations[0].evidence_ids) == 4
    without_rule = run(context, *items[1:]).relations[0]
    assert without_rule.method == "RULE" and without_rule.confidence == 0.8  # no bonus from agreeing routes
    assert without_rule.props["extraction_id"] == make_extraction_id("m", "columns", pp.PIPELINE_VERSION,
                                                                     "rules-test")


def test_lost_enhancement_type_is_reported(context):
    rows = [raw(rel_type="CREDIT_ENHANCEMENT", enhancement_type=kind) for kind in ("책임준공", "자금보충")]
    for order in (rows, rows[::-1]):
        out = run(context, (RULE, order))
        report = pp.drop_report(out)
        assert len(out.relations) == 1 and report["lost_enhancement_type_count"] == 1
        assert report["lost_enhancement_types"] == [{
            "relation_id": out.relations[0].relation_id, "kept": "COMPLETION_GUARANTEE",
            "lost": "FUNDING_SUPPLEMENT", "evidence_ids": out.relations[0].evidence_ids}]


def test_guarantee_and_completion_stay_separate(context):
    out = run(context, (RULE, [raw(rel_type="CREDIT_ENHANCEMENT", enhancement_type=kind)
                               for kind in ("채무보증", "책임준공")]))
    assert {rel.rel_type for rel in out.relations} == {"GUARANTEES", "CREDIT_ENHANCEMENT"}
    report = pp.drop_report(out)
    assert report["lost_enhancement_type_count"] == report["merged_relation_count"] == 0


def test_llm_only_leaves_new_keys_empty(context):
    rows = [raw(rel_type="CREDIT_ENHANCEMENT", enhancement_type=kind, product=kind)
            for kind in ("책임준공", "자금보충")]
    out = run(context, (LLM, rows), (LLM | {"prompt_version": "v5"}, rows))
    assert len(out.relations) == 1 and out.relations[0].method == "LLM"
    report = pp.drop_report(out)
    assert all(report[key] in (0, []) for key in NEW_KEYS)


def test_different_documents_never_merge(context):
    chunk, filing, resolver = context
    other = chunk.model_copy(update={"chunk_id": "chunk.2", "rcept_no": "20260331000002"})
    chunks = {item.chunk_id: item for item in (chunk, other)}
    filings = {item.rcept_no: filing.model_copy(update={"rcept_no": item.rcept_no}) for item in chunks.values()}
    results = [ExtractionResult(chunk_id=chunk.chunk_id, relations=[raw()], **RULE),
               ExtractionResult(chunk_id=other.chunk_id, relations=[raw()], **LLM)]
    assert len(pp.postprocess(results, chunks, resolver, pp.load_policy(), filings=filings).relations) == 2
