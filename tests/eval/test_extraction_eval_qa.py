"""Independent acceptance cases for T-78 scoring thresholds and tie-breaking."""
from dataclasses import replace

import pytest

from eval.extraction.metrics import Endpoint, GoldNormalized, ScoredRelation, evaluate


def _relation(receipt, kind, index, *, ident=None, amount=100):
    return ScoredRelation(
        ident or str(index), receipt, kind, Endpoint("source", "가상 공급사"),
        Endpoint(str(index), f"가상 거래처 {index}"), {"amount_orig": amount, "currency": "KRW"}, "가상 근거",
        str(index),
    )


@pytest.mark.parametrize(
    "kind,criterion,correct,gold_count,false_positive,expected",
    [
        ("GUARANTEES", "SC-07", 9, 12, 1, "PASS"),
        ("GUARANTEES", "SC-07", 9, 13, 1, "FAIL"),
        ("GUARANTEES", "SC-07", 9, 12, 2, "FAIL"),
        ("SUPPLIES_TO", "SC-08", 17, 24, 3, "PASS"),
        ("SUPPLIES_TO", "SC-08", 17, 25, 3, "FAIL"),
        ("SUPPLIES_TO", "SC-08", 17, 24, 4, "FAIL"),
    ],
)
def test_published_thresholds_on_fifty_documents(kind, criterion, correct, gold_count, false_positive, expected):
    receipts = {f"{index:014d}": "construction" for index in range(1, 51)}
    receipt = next(iter(receipts))
    gold = [_relation(receipt, kind, index) for index in range(gold_count)]
    predicted = gold[:correct] + [_relation(receipt, kind, index + 100) for index in range(false_positive)]
    result = evaluate(GoldNormalized(gold, []), predicted, docs=receipts)
    assert result.decisions[criterion] == expected
    score = result.by_type[kind]
    assert (score["tp"], score["fp"], score["fn"]) == (correct, false_positive, gold_count - correct)
    assert score["precision"] == correct / (correct + false_positive)
    assert score["recall"] == correct / gold_count
    assert result.by_stratum["construction"][kind] == score
    assert result.by_stratum["group"][kind]["f1"] is None


def test_equal_amount_distance_prefers_prediction_id_and_gold_is_not_reused():
    gold = _relation("r1", "GUARANTEES", 0)
    first = replace(gold, relation_id="a", props={"amount_orig": 99, "currency": "KRW"})
    last = replace(gold, relation_id="z", props={"amount_orig": 101, "currency": "KRW"})
    result = evaluate(GoldNormalized([gold], []), [last, first], docs={"r1": "construction"})
    assert result.false_positives == [last]
    assert result.by_type["GUARANTEES"]["precision"] == 0.5
