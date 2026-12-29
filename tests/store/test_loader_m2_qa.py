"""T-66 QA 보강 (비DB): 경계값·빈 입력·잘못된 입력."""
from datetime import date
from unittest.mock import Mock

import pytest

from kgraph.common.models import ExtractionActivity, Relation
from kgraph.store.loader import GraphLoader, _ftc_valid_to, _m2_reject_reason, load_ftc_completeness

EXT = "ext:00000000000000ab"


def rel(**o):
    f = dict(relation_id="rel:q", rel_type="GUARANTEES", src_id="a", dst_id="b", props={},
             basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 31),
             method="STRUCTURED_API", confidence=1, evidence_ids=["ev:q"])
    return Relation(**(f | o))


@pytest.mark.parametrize("bad", ["ext:ABCDEF0123456789", "ext:0123456789abcde", "ext:0123456789abcdef0",
                                 "ext:0123456789abcdeg", " ext:0123456789abcdef", ""])
def test_invalid_extraction_id_formats(bad):
    a = ExtractionActivity(extraction_id=bad, model_id="m", prompt_version="p", pipeline_version="v")
    loader = Mock()
    stats = GraphLoader.load_extraction_activities(loader, [a])
    assert stats.reject_reasons == {"invalid_extraction_id": 1}
    loader._run.assert_not_called()


@pytest.mark.parametrize("field", ["model_id", "prompt_version", "pipeline_version"])
def test_blank_activity_field_rejected(field):
    kw = dict(extraction_id=EXT, model_id="m", prompt_version="p", pipeline_version="v") | {field: "   "}
    loader = Mock()
    stats = GraphLoader.load_extraction_activities(loader, [ExtractionActivity(**kw)])
    assert stats.reject_reasons == {"invalid_props": 1}


def test_empty_activity_input_is_noop():
    loader = Mock()
    stats = GraphLoader.load_extraction_activities(loader, [])
    assert (stats.inserted, stats.updated, stats.rejected) == (0, 0, 0)


@pytest.mark.parametrize("etype", [None, "", "BAD", "debt_assumption"])
def test_enhancement_type_invalid_values(etype):
    props = {} if etype is None else {"enhancement_type": etype}
    assert _m2_reject_reason(rel(rel_type="CREDIT_ENHANCEMENT", props=props), set()) == "missing_enhancement_type"


@pytest.mark.parametrize("etype", ["DEBT_ASSUMPTION", "FUNDING_SUPPLEMENT", "COMPLETION_GUARANTEE", "OTHER"])
def test_enhancement_type_valid_values(etype):
    assert _m2_reject_reason(rel(rel_type="CREDIT_ENHANCEMENT", props={"enhancement_type": etype}), set()) is None


def test_amount_krw_none_or_krw_not_rejected():
    assert _m2_reject_reason(rel(props={"amount_krw": None, "currency": "USD"}), set()) is None
    assert _m2_reject_reason(rel(props={"amount_krw": 5, "currency": "KRW"}), set()) is None
    assert _m2_reject_reason(rel(props={"amount_krw": 5}), set()) == "amount_krw_non_krw"


def test_llm_with_known_extraction_passes_and_non_llm_with_id_fails():
    assert _m2_reject_reason(rel(method="LLM", props={"extraction_id": EXT}), {EXT}) is None
    # T-119(spec 17.11): RULE은 근거 출처로 나눈다. 원문 규칙 추출은 활동 필수, 파생·가설과 정형 API는 금지.
    rule, plain = {EXT: "rules-0.1.0"}, {"ev:q": "DART_DOC"}
    assert _m2_reject_reason(rel(method="RULE", props={"extraction_id": EXT}), rule, plain) is None
    assert _m2_reject_reason(rel(method="RULE"), rule, plain) == "extraction_id_rule"
    assert _m2_reject_reason(rel(method="RULE", props={"extraction_id": EXT}), rule,
                             {"ev:q": "DERIVED"}) == "extraction_id_rule"
    assert _m2_reject_reason(rel(props={"extraction_id": EXT}), rule, plain) == "extraction_id_rule"


def test_none_m2_props_are_kept_none_and_holds_shares_untouched():
    p = GraphLoader.relation_props(rel(props={"amount_krw": None, "amount_orig": None, "start_date": None}))
    assert p["amount_krw"] is None and p["start_date"] is None


def test_ftc_year_rollover_and_gaps():
    months = {"202512": True, "202601": True, "202603": False}
    assert _ftc_valid_to(date(2025, 12, 1), months) == date(2026, 1, 1)
    assert _ftc_valid_to(date(2026, 1, 1), months) is None  # next = 202603, False
    assert _ftc_valid_to(date(2026, 3, 1), months) is None  # no next
    assert _ftc_valid_to(date(2025, 12, 1), {}) is None


def test_manifest_blank_lines_and_status_variants(tmp_path):
    m = tmp_path / "m.jsonl"
    m.write_text('\n{"endpoint":"e","presentn_ym":"202501","status":"EMPTY"}\n\n'
                 '{"endpoint":"e","presentn_ym":"202502","status":"NOT_TARGET"}\n', encoding="utf-8")
    assert load_ftc_completeness(m) == {"e": {"202501": True, "202502": False}}


def test_manifest_empty_file(tmp_path):
    m = tmp_path / "m.jsonl"
    m.write_text("", encoding="utf-8")
    assert load_ftc_completeness(m) == {}
