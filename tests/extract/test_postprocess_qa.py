"""QA supplement for T-77 (F-16 postprocess). No external calls."""
import hashlib
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from kgraph.common.models import Relation
from kgraph.extract import postprocess as pp
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta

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


def run(sample, *rows, filing=None):
    raw, chunk, f, resolver = sample
    f = filing or f
    res = ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version="v1", relations=list(rows or [raw]))
    return pp.postprocess([res], {chunk.chunk_id: chunk}, resolver, pp.load_policy(), filings={f.rcept_no: f})


def test_version_constants():
    assert pp.PIPELINE_VERSION == "f16-0.2.0"
    assert pp.load_policy().pipeline_version == "f16-0.2.0"


@pytest.mark.parametrize(("unit", "currency", "expected_currency", "multiplier"), [
    ("천 USD", None, "USD", 1000),
    ("백만IDR", "IDR", "IDR", 1000000),
    ("VND", "VND", "VND", 1),
    ("INR", "INR", "INR", 1),
    ("천 JPY", "JPY", "JPY", 1000),
    ("RUB", None, "RUB", 1),
    ("천외화", "USD", "USD", 1000),
    ("천외화", "INR", "INR", 1000),
    ("천외화", "MYR", "MYR", 1000),
    ("천외화", "EUR", "EUR", 1000),
    ("천외화", "AUD", "AUD", 1000),
    ("천외화", "SAR", "SAR", 1000),
    ("천외화", "BRL", "BRL", 1000),
    ("백만외화", "USD", "USD", 1000000),
    ("백만외화", "INR", "INR", 1000000),
    ("백만외화", "CNY", "CNY", 1000000),
    ("백만외화", "EUR", "EUR", 1000000),
    ("백만외화", "PLN", "PLN", 1000000),
    ("백만외화", "IDR", "IDR", 1000000),
    ("백만외화", "GBP", "GBP", 1000000),
    ("백만 외화", "USD", "USD", 1000000),
])
def test_extended_foreign_units(sample, unit, currency, expected_currency, multiplier):
    raw = {**sample[0], "amount": 12.5, "amount_unit_raw": unit, "currency": currency}
    out = run(sample, raw)
    assert not out.dropped
    props = out.relations[0].props
    assert props["amount_orig"] == 12.5 * multiplier
    assert props["currency"] == expected_currency
    assert "amount_krw" not in props


@pytest.mark.parametrize(("unit", "currency", "reason"), [
    ("천외화", None, "UNKNOWN_UNIT"),
    ("천외화", "KRW", "UNKNOWN_UNIT"),
    ("백만외화", None, "UNKNOWN_UNIT"),
    ("백만외화", "KRW", "UNKNOWN_UNIT"),
    ("백만외화", "JPY", "UNKNOWN_UNIT"),
    ("천USD", "EUR", "CURRENCY_CONFLICT"),
    ("천JPY", "USD", "CURRENCY_CONFLICT"),
])
def test_extended_unit_errors_reach_review_queue(sample, unit, currency, reason):
    raw = {**sample[0], "amount": 12.5, "amount_unit_raw": unit, "currency": currency}
    out = run(sample, raw)
    assert out.dropped[0]["reason"] == reason
    assert pp.review_queue_items(out)[0]["reason"] == reason


def test_million_unit_lowercase_currency_preserves_schema_error(sample):
    raw = {**sample[0], "amount": 12.5, "amount_unit_raw": "백만외화", "currency": "usd"}
    out = run(sample, raw)
    assert not out.relations
    assert out.dropped[0]["reason"] == "SCHEMA_ERROR"
    assert not pp.review_queue_items(out)


@pytest.mark.parametrize("bad", [0, 100, 0.0, 100.0])
def test_ratio_boundaries_kept(sample, bad):
    raw = {**sample[0], "rel_type": "SUPPLIES_TO", "ratio_pct": bad}
    out = run(sample, raw)
    assert out.relations[0].props["sales_ratio"] == bad
    assert pp.drop_report(out)["observations"] == {}


@pytest.mark.parametrize("bad", [100.01, -0.01, 1e9])
def test_ratio_out_of_range_non_supplies_no_double_count(sample, bad):
    out = run(sample, {**sample[0], "rel_type": "GUARANTEES", "ratio_pct": bad})
    assert pp.drop_report(out)["observations"] == {"ratio_out_of_range": 1}
    assert not {"sales_ratio", "purchase_ratio"} & set(out.relations[0].props)


def test_ratio_ignored_for_non_supplies(sample):
    out = run(sample, {**sample[0], "rel_type": "GUARANTEES", "ratio_pct": 30})
    assert pp.drop_report(out)["observations"] == {"ratio_ignored": 1}
    assert not {"sales_ratio", "purchase_ratio"} & set(out.relations[0].props)


def test_enhancement_ignored_on_supplies(sample):
    out = run(sample, {**sample[0], "rel_type": "SUPPLIES_TO", "enhancement_type": "기타"})
    assert out.relations[0].rel_type == "SUPPLIES_TO"
    assert "enhancement_type" not in out.relations[0].props
    assert pp.drop_report(out)["observations"]["enhancement_type_ignored"] == 1


def test_ratio_out_of_range_still_checks_other_fields(sample):
    out = run(sample, {**sample[0], "rel_type": "SUPPLIES_TO", "ratio_pct": 150, "confidence": 2})
    assert out.dropped[0]["reason"] == "SCHEMA_ERROR"


def test_missing_key_schema_error_no_exception(sample):
    raw = dict(sample[0])
    del raw["confidence"]
    out = run(sample, raw, {**sample[0], "unknown_key": 1})
    assert [d["reason"] for d in out.dropped] == ["SCHEMA_ERROR", "SCHEMA_ERROR"]


def test_evidence_whitespace_normalized_match_and_boundaries(sample):
    raw = sample[0]
    ok = run(sample, {**raw, "evidence_text": "  공시 \n\n 본문   발췌  "})
    assert ok.relations and ok.evidence[0].snippet == "공시 본문 발췌"
    for text in ("공시본문", "   ", "가" * 601):
        out = run(sample, {**raw, "evidence_text": text})
        assert out.relations == [] and out.dropped[0]["reason"] in {"NO_EVIDENCE_MATCH", "SCHEMA_ERROR"}
    out = run(sample, {**raw, "evidence_text": "가" * 601})
    assert out.dropped[0]["reason"] == "NO_EVIDENCE_MATCH"


def test_no_match_100_percent(sample):
    raw = sample[0]
    rows = [{**raw, "evidence_text": f"없는 문장 {i}"} for i in range(20)]
    out = run(sample, *rows)
    assert out.relations == [] and len(out.dropped) == 20
    assert {d["reason"] for d in out.dropped} == {"NO_EVIDENCE_MATCH"}


def test_basis_date_ignored_and_counted(sample):
    out = run(sample, {**sample[0], "basis_date": "2020-01-01"})
    assert out.relations[0].basis_date == date(2025, 12, 31)
    assert pp.drop_report(out)["observations"]["llm_basis_date_differs"] == 1


@pytest.mark.parametrize("name", ["보고서", "사업보고서", "분기보고서 (2025.09)"])
def test_bad_report_name_schema_error(sample, name):
    raw, chunk, f, _ = sample
    out = run(sample, raw, filing=f.model_copy(update={"report_nm": name}))
    assert out.relations == [] and out.dropped[0]["reason"] == "SCHEMA_ERROR"


def test_basis_date_leap_month(sample):
    raw, chunk, f, _ = sample
    out = run(sample, raw, filing=f.model_copy(update={"report_nm": "사업보고서 (2024.02)"}))
    assert out.relations[0].basis_date == date(2024, 2, 29)


def test_dates_start_gt_end_and_equal(sample):
    raw = sample[0]
    out = run(sample, {**raw, "start_date": "2025-05-01", "end_date": "2025-04-01"},
              {**raw, "start_date": "2025-05-01", "end_date": "2025-05-01"})
    assert [d["reason"] for d in out.dropped] == ["SCHEMA_ERROR"]
    assert out.relations[0].props["start_date"] == "2025-05-01"


def test_amount_decimal_precision_and_none(sample):
    raw = sample[0]
    out = run(sample, {**raw, "amount": 0.1, "amount_unit_raw": "백만원"},
              {**raw, "amount": None, "amount_unit_raw": None, "amount_basis": None})
    props = {r.props.get("amount_krw"): r.props for r in out.relations}
    assert 100000 in props
    none = [r for r in out.relations if "amount_orig" not in r.props]
    assert len(none) == 1 and not {"currency", "amount_basis", "amount_krw"} & set(none[0].props)


def test_unit_none_with_amount_is_unknown_unit(sample):
    out = run(sample, {**sample[0], "amount": 5, "amount_unit_raw": None})
    assert out.dropped[0]["reason"] == "UNKNOWN_UNIT"
    assert len(pp.review_queue_items(out)) == 1


def test_confidence_threshold_boundary(sample):
    raw = sample[0]
    out = run(sample, {**raw, "confidence": 0.6}, {**raw, "confidence": 0.5999, "amount": 9})
    assert len(out.relations) == 1 and out.dropped[0]["reason"] == "LOW_CONFIDENCE"


def test_merge_keys_differ_ids_differ(sample):
    raw = sample[0]
    for variant in ({"creditor_name": "다른 은행"}, {"amount": 7}, {"start_date": "2025-01-01"}, {"currency": "USD", "amount_unit_raw": "USD"}):
        out = run(sample, raw, {**raw, **variant})
        assert len(out.relations) == 2, variant
        assert len({r.relation_id for r in out.relations}) == 2
        assert not any(d["reason"] == "RELATION_ID_CONFLICT" for d in out.dropped)
        assert pp.review_queue_items(out) == []


def test_duplicate_same_evidence_merges_to_one_evidence(sample):
    raw = sample[0]
    out = run(sample, raw, raw, {**raw, "confidence": 0.7})
    assert len(out.relations) == 1 and len(out.evidence) == 1
    assert out.relations[0].confidence == 1.0 or out.relations[0].confidence == max(raw["confidence"], 0.7)


def test_conflict_drops_unused_evidence(sample, monkeypatch):
    monkeypatch.setattr(pp, "make_relation_id", lambda *a, **k: "rel:same")
    out = run(sample, sample[0], {**sample[0], "amount": 3})
    assert out.evidence == [] and out.relations == []


def test_dropped_evidence_text_truncated_in_review(sample):
    raw = {**sample[0], "evidence_text": "가" * 300, "confidence": 0.1}
    out = run(sample, raw)
    assert len(pp.review_queue_items(out)[0]["candidate"]["evidence_text"]) == 200
    assert set(out.dropped[0]) == {"reason", "chunk_id", "rcept_no", "rel_type", "subject_name", "object_name", "detail"}


def test_anonymous_object_id_and_no_resolve(sample):
    out = run(sample, {**sample[0], "is_anonymous": True, "object_name": "A사"})
    rel = out.relations[0]
    assert rel.dst_id.startswith("ANO:")
    assert any(e.entity_id == rel.dst_id and e.kind == "ANONYMOUS" and e.name_ko == "A사" for e in out.entities)


def test_empty_inputs(sample):
    out = pp.postprocess([], {}, sample[3], pp.load_policy(), filings={})
    assert out.relations == [] and out.dropped == [] and out.extraction_activities == []
    assert pp.drop_report(out)["dropped"] == {}


def test_write_outputs_bad_tag(sample, tmp_path):
    out = run(sample)
    for tag in ("", "../x", "a/b"):
        with pytest.raises(ValueError):
            pp.write_outputs(out, tmp_path, tag)


def test_relation_model_valid(sample):
    out = run(sample)
    Relation.model_validate(out.relations[0].model_dump())
    assert out.relations[0].props["extraction_id"] == out.extraction_activities[0].extraction_id


def test_product_preserved_only_when_present(sample):
    out = run(sample, {**sample[0], "rel_type": "SUPPLIES_TO"})
    assert "product" not in out.relations[0].props
