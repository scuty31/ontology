from datetime import date, datetime
from unittest.mock import Mock

import pytest

from kgraph.query.service import GraphService, _MIXED_SNAPSHOT, _SNAPSHOT

AS_OF = date(2025, 12, 31)


@pytest.fixture
def service():
    result = object.__new__(GraphService)
    result._run = Mock(return_value=[])
    return result


def test_relationship_queries_select_appropriate_snapshot(service):
    service.get_relations("x", ["HOLDS_SHARES"], as_of=AS_OF)
    assert _SNAPSHOT in service._run.call_args.args[0]
    service.get_relations("x", ["HOLDS_SHARES", "GUARANTEES"], min_confidence=0.75, as_of=AS_OF)
    args = service._run.call_args
    assert _MIXED_SNAPSHOT in args.args[0]
    assert args.kwargs["min_confidence"] == 0.75
    assert args.args[0].index("r.disclosed_at <= $as_of") < args.args[0].index("collect(r)")
    assert args.args[0].index("collect(r)") < args.args[0].index("WHERE r.confidence >= $min_confidence")
    service.subgraph(["x", "z"], as_of=AS_OF)
    assert _MIXED_SNAPSHOT in service._run.call_args.args[0]


def test_financial_returns_typed_rows_and_forwards_date(service):
    service._run.return_value = [{"p": {
        "fact_id": "fin:1", "entity_id": "x", "fiscal_year": 2024, "account": "TOTAL_EQUITY",
        "value_krw": 1000, "fs_div": "CFS", "disclosed_at": date(2025, 3, 1), "evidence_ids": ["ev:1"],
    }}]
    assert service.get_financials("x", [2024], datetime(2025, 12, 31, 20))[0].fact_id == "fin:1"
    call = service._run.call_args
    assert call.kwargs == {"id": "x", "years": [2024], "as_of": AS_OF}
    assert call.args[0].index("disclosed_at <= $as_of") < call.args[0].index("head(collect(f))")
    assert "WHEN 'CFS' THEN 0" in call.args[0]


def test_activity_exists_and_missing(service):
    assert service.get_extraction_activity("missing") is None
    service._run.return_value = [{"p": {"extraction_id": "ext:1", "model_id": "fixture",
                                       "prompt_version": "v1", "pipeline_version": "p1"}}]
    assert service.get_extraction_activity("ext:1").prompt_version == "v1"
    assert service._run.call_args.kwargs == {"id": "ext:1"}


@pytest.mark.parametrize(("equity", "expected"), [(1000, 0.2), (0, None), (-1, None), (None, None)])
def test_exposure_preserves_basis_counts_and_exact_ratio(service, equity, expected):
    service._run.return_value = [{
        "book_value_krw": 150, "equity_krw": equity, "equity_fiscal_year": 2024,
        "latest": [{"amount_krw": 30, "amount_basis": "LIMIT"}, {"amount_krw": 15, "amount_basis": "BALANCE"},
                   {"amount_krw": 5, "amount_basis": None}, {"amount_krw": None, "amount_basis": "LIMIT"}],
    }]
    ratio = service.get_exposure_ratio("x", "z", AS_OF)
    assert ratio.guarantee_krw == 50
    assert ratio.guarantee_krw_by_basis == {"LIMIT": 30, "BALANCE": 15, "UNSPECIFIED": 5}
    assert (ratio.exposure_krw, ratio.ratio, ratio.foreign_guarantee_count) == (200, expected, 1)
    assert service._run.call_args.kwargs == {"id": "x", "target": "z", "as_of": AS_OF, "min_confidence": 0.0}


def test_exposure_missing_entities(service):
    ratio = service.get_exposure_ratio("missing", "z", AS_OF)
    assert ratio.exposure_krw == 0 and ratio.ratio is None and ratio.equity_fiscal_year is None
