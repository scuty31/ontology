from datetime import date
from unittest.mock import Mock

import pytest

from kgraph.common.models import ExtractionActivity, Relation
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader, LoadStats, ValidToStats, _ftc_valid_to, _m2_reject_reason, load_ftc_completeness

EXT = "ext:0000000000000001"


def relation(**overrides):
    fields = dict(relation_id="rel:example", rel_type="GUARANTEES", src_id="a", dst_id="b",
                  props={}, basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 31),
                  method="STRUCTURED_API", confidence=1, evidence_ids=["ev:example"])
    return Relation(**(fields | overrides))


def test_activity_validation():
    loader = Mock()
    first = ExtractionActivity(extraction_id=EXT, model_id="m", prompt_version="p", pipeline_version="v")
    conflicting = first.model_copy(update={"model_id": "other"})
    invalid = first.model_copy(update={"extraction_id": "invalid"})
    empty = first.model_copy(update={"extraction_id": "ext:0000000000000002", "model_id": ""})
    stats = GraphLoader.load_extraction_activities(loader, [first, conflicting, invalid, empty])
    assert stats.reject_reasons == {"duplicate_extraction_id": 2, "invalid_extraction_id": 1, "invalid_props": 1}
    loader._run.assert_not_called()


def test_types():
    props = GraphLoader.relation_props(relation(props={
        "start_date": "2025-03-01", "end_date": None, "amount_krw": "100",
        "amount_orig": "100", "purchase_ratio": 3, "sales_ratio": "4.5", "product": 12,
    }))
    assert props == {"start_date": date(2025, 3, 1), "end_date": None, "amount_krw": 100,
                     "amount_orig": 100.0, "purchase_ratio": 3.0, "sales_ratio": 4.5, "product": "12"}
    assert type(props["amount_krw"]) is int
    assert type(props["amount_orig"]) is float


@pytest.mark.parametrize("props", [{"start_date": "bad"}, {"amount_krw": 1.5},
                                  {"amount_orig": "inf"}, {"amount_krw": 2**63}])
def test_invalid_conversion(props):
    with pytest.raises(ValueError, match="invalid_props"):
        GraphLoader.relation_props(relation(props=props))


@pytest.mark.parametrize(("rel", "reason"), [
    (relation(method="LLM"), "extraction_id_rule"),
    (relation(props={"extraction_id": EXT}), "extraction_id_rule"),
    (relation(method="LLM", props={"extraction_id": "other", "amount_krw": 10}), "extraction_not_found"),
    (relation(props={"amount_krw": 0, "currency": "USD"}), "amount_krw_non_krw"),
    (relation(rel_type="CREDIT_ENHANCEMENT"), "missing_enhancement_type"),
    (relation(rel_type="CREDIT_ENHANCEMENT", props={"enhancement_type": "OTHER"}), None),
])
def test_rejection_order(rel, reason):
    assert _m2_reject_reason(rel, {EXT}) == reason


def test_manifest_and_next_month(tmp_path):
    manifest = tmp_path / "ftc.jsonl"
    manifest.write_text('\n'.join([
        '{"endpoint":"e","presentn_ym":"202505","status":"OK"}',
        '{"endpoint":"e","presentn_ym":"202506","status":"EMPTY"}',
        '{"endpoint":"e","presentn_ym":"202506","status":"FAILED"}',
        '{"endpoint":"e","presentn_ym":"202601","status":"OK"}',
        '{"endpoint":"other","presentn_ym":"202506","status":"SKIPPED"}',
        '{"endpoint":"other","presentn_ym":"202601","status":"NOT_TARGET"}',
    ]), encoding="utf-8")
    summary = load_ftc_completeness(manifest)
    assert summary == {"e": {"202505": True, "202506": False, "202601": True},
                       "other": {"202506": False, "202601": False}}
    assert _ftc_valid_to(date(2025, 5, 1), summary["e"]) is None
    assert _ftc_valid_to(date(2025, 6, 1), summary["e"]) == date(2026, 1, 1)
    assert _ftc_valid_to(date(2026, 1, 1), summary["e"]) is None


def test_run_all_order(tmp_path):
    loader = Mock()
    for kind in ("entities", "evidence", "extraction_activities", "relations", "events", "financials"):
        (tmp_path / f"{kind}.jsonl").touch()
        getattr(loader, f"load_{kind}").return_value = LoadStats()
    loader.compute_valid_to.return_value = ValidToStats()
    out = run_all(loader, tmp_path, None)
    assert "extraction_activities" in out
    assert [call[0] for call in loader.method_calls] == [
        "ensure_schema", "load_entities", "load_evidence", "load_extraction_activities",
        "load_relations", "load_financials", "compute_valid_to", "load_events", "resample_indexes", "coverage",
    ]
