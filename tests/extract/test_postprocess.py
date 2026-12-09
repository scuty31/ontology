import hashlib
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity
from kgraph.extract import postprocess as pp
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta
from kgraph.resolve.resolver import Resolver

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/extract/postprocess/candidate.json"


@pytest.fixture
def sample():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    text = "공시\n본문  발췌 " + "가" * 600
    chunk = Chunk(chunk_id="chunk.1", rcept_no="20260331000001", section_id="XI",
                  section_title="가상 공시", text=text, char_start=0, char_end=len(text),
                  target_rel_types=["GUARANTEES"], text_sha1=hashlib.sha1(text.encode()).hexdigest())
    filing = FilingMeta(rcept_no=chunk.rcept_no, corp_code="00000001", corp_name="가상 공급사",
                        report_nm="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 31))
    resolver = Mock()
    resolver.resolve.side_effect = lambda ref, **_: SimpleNamespace(
        entity_id={"가상 공급사": "00000001", "가상 매출처": "00000002"}.get(ref.name_raw, "UNR:example"),
        score=1, kind="ORG", name_clean=ref.name_raw)
    return raw, chunk, filing, resolver


def result(chunk, *rows, **kwargs):
    return ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version="v1",
                            relations=list(rows), **kwargs)


def run(sample, *rows):
    raw, chunk, filing, resolver = sample
    return pp.postprocess([result(chunk, *(rows or [raw]))], {chunk.chunk_id: chunk}, resolver,
                          pp.load_policy(), filings={filing.rcept_no: filing})


@pytest.mark.parametrize(("unit", "factor", "currency"), [
    ("원", 1, "KRW"), ("천원", 1000, "KRW"), ("백만원", 1000000, "KRW"),
    ("억원", 100000000, "KRW"), ("조원", 1000000000000, "KRW"), ("USD", 1, "USD"),
    ("천달러", 1000, "USD"), ("백만달러", 1000000, "USD"), ("엔", 1, "JPY"),
    ("천엔", 1000, "JPY"), ("위안", 1, "CNY"), ("EUR", 1, "EUR"),
])
def test_amount_units(sample, unit, factor, currency):
    output = run(sample, {**sample[0], "amount_unit_raw": unit})
    props = output.relations[0].props
    assert (props["amount_orig"], props["currency"], props["amount_basis"]) == (
        2.5 * factor, currency, "UNSPECIFIED")
    if currency == "KRW":
        assert props["amount_krw"] == int(2.5 * factor)
    else:
        assert "amount_krw" not in props


def test_evidence_provenance_and_no_match(sample):
    raw, chunk, filing, _ = sample
    output = run(sample, {**raw, "evidence_text": "가" * 600},
                 {**raw, "evidence_text": "원문에 없는 문장"})
    assert [item["reason"] for item in output.dropped] == ["NO_EVIDENCE_MATCH"]
    relation, evidence, activity = output.relations[0], output.evidence[0], output.extraction_activities[0]
    assert relation.props["extraction_id"] == activity.extraction_id
    assert (relation.basis_date, relation.disclosed_at) == (date(2025, 12, 31), filing.rcept_dt)
    assert evidence.snippet == "가" * 500
    assert evidence.snippet in chunk.text
    assert (evidence.section_id, evidence.source_text_sha1, evidence.filer_id) == (
        chunk.section_id, chunk.text_sha1, filing.corp_code)
    assert chunk.section_id in evidence.doc_locator


@pytest.mark.parametrize(("enhancement", "kind", "code"), [
    ("채무보증", "GUARANTEES", None), ("채무인수", "CREDIT_ENHANCEMENT", "DEBT_ASSUMPTION"),
    ("자금보충", "CREDIT_ENHANCEMENT", "FUNDING_SUPPLEMENT"),
    ("책임준공", "CREDIT_ENHANCEMENT", "COMPLETION_GUARANTEE"), ("기타", "CREDIT_ENHANCEMENT", "OTHER"),
])
def test_enhancement_mapping(sample, enhancement, kind, code):
    relation = run(sample, {**sample[0], "enhancement_type": enhancement}).relations[0]
    assert relation.rel_type == kind
    assert relation.props.get("enhancement_type") == code


def test_review_and_drop_reasons(sample):
    raw = sample[0]
    output = run(sample, {**raw, "confidence": 0.5}, {**raw, "amount_unit_raw": "모름"},
                 {**raw, "currency": "USD"}, {**raw, "rel_type": "CREDIT_ENHANCEMENT"},
                 {**raw, "start_date": "2025-02-30"}, {**raw, "object_name": raw["subject_name"]},
                 {**raw, "rel_type": "HOLDS_SHARES"}, {**raw, "rel_type": "MEMBER_OF_GROUP"})
    assert output.relations == []
    assert pp.drop_report(output)["dropped"] == {
        "CURRENCY_CONFLICT": 1, "LOW_CONFIDENCE": 1, "REL_TYPE_NOT_ALLOWED": 2,
        "SCHEMA_ERROR": 2, "SELF_RELATION": 1, "UNKNOWN_UNIT": 1,
    }
    assert {item["reason"] for item in pp.review_queue_items(output)} == {
        "CURRENCY_CONFLICT", "LOW_CONFIDENCE", "UNKNOWN_UNIT"}


def test_ratios(sample):
    raw = {**sample[0], "rel_type": "SUPPLIES_TO", "ratio_pct": 20, "product": "부품"}
    sale = run(sample, raw).relations[0]
    assert sale.props["sales_ratio"] == 20 and "purchase_ratio" not in sale.props
    purchase = run(sample, {**raw, "subject_name": raw["object_name"], "object_name": raw["subject_name"]})
    assert purchase.relations[0].props["purchase_ratio"] == 20
    mismatch = run(sample, {**raw, "subject_name": "미확인 회사"})
    assert pp.drop_report(mismatch)["ratio_filer_mismatch_relation_ids"] == [mismatch.relations[0].relation_id]
    for bad in (101, -1):
        output = run(sample, {**raw, "ratio_pct": bad})
        assert "sales_ratio" not in output.relations[0].props
        assert pp.drop_report(output)["observations"] == {"ratio_out_of_range": 1}
    for bad in (True, "101", float("inf"), float("nan")):
        assert run(sample, {**raw, "ratio_pct": bad}).dropped[0]["reason"] == "SCHEMA_ERROR"


def test_anonymous_and_unresolved(sample):
    output = run(sample, {**sample[0], "subject_name": "미확인 회사", "is_anonymous": True})
    assert [item.kind for item in output.entities] == ["ANONYMOUS", "ORG"]
    assert not output.entities[1].is_resolved
    assert sample[3].resolve.call_count == 1


def test_resolver_contract(sample):
    raw, chunk, filing, _ = sample
    resolver = Resolver(read_jsonl(FIXTURE.with_name("entities.jsonl"), Entity))
    out = pp.postprocess([result(chunk, raw)], {chunk.chunk_id: chunk}, resolver,
                         pp.load_policy(), filings={filing.rcept_no: filing})
    assert not out.dropped
    relation = out.relations[0]
    assert (relation.src_id, relation.dst_id, relation.confidence) == ("00000001", "00000002", 1.0)


def test_merge_deterministic_and_id_discriminator(sample, tmp_path):
    raw, chunk, filing, resolver = sample
    other = chunk.model_copy(update={"chunk_id": "chunk.2"})
    rows = [result(chunk, raw, {**raw, "amount": 3}, {**raw, "creditor_name": "가상 은행"}),
            result(other, {**raw, "confidence": 0.8}), result(chunk, raw)]
    chunks = {item.chunk_id: item for item in (chunk, other)}
    for index, order in enumerate((rows, reversed(rows))):
        out = pp.postprocess(order, chunks, resolver, pp.load_policy(), filings={filing.rcept_no: filing})
        assert len(out.relations) == len({rel.relation_id for rel in out.relations}) == 3
        merged = next(rel for rel in out.relations if len(rel.evidence_ids) == 2)
        assert merged.evidence_ids == sorted(merged.evidence_ids)
        assert merged.confidence == 1
        assert pp.review_queue_items(out) == []
        pp.write_outputs(out, tmp_path / str(index), "fixture")
    for path in (tmp_path / "0").rglob("*.*"):
        assert path.read_bytes() == (tmp_path / "1" / path.relative_to(tmp_path / "0")).read_bytes()


def test_conflict_defense(sample, monkeypatch):
    monkeypatch.setattr(pp, "make_relation_id", lambda *args, **kwargs: "rel:collision")
    raw = sample[0]
    out = run(sample, raw, {**raw, "amount": 3})
    assert out.relations == []
    assert pp.drop_report(out)["dropped"] == {"RELATION_ID_CONFLICT": 2}
    assert len(pp.review_queue_items(out)) == 2


def test_input_errors_and_policy(sample):
    raw, chunk, _, resolver = sample
    missing = chunk.model_copy(update={"chunk_id": "absent"})
    out = pp.postprocess([result(chunk, status="FAILED"), result(missing, raw), result(chunk, raw)],
                         {chunk.chunk_id: chunk}, resolver, pp.load_policy(), filings={})
    assert set(pp.drop_report(out)["dropped"]) == {"EXTRACTION_FAILED", "CHUNK_NOT_FOUND", "MISSING_FILING"}
    with pytest.raises(ValueError, match="Q7"):
        pp.ExtractPolicy(**{**pp.load_policy().model_dump(), "allow_member_of_group": True})
