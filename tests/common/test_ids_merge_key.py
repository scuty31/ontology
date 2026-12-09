"""T-83: make_relation_id merge_key / llm_merge_key (CR-20)."""
import json
import re
from datetime import date, datetime
from decimal import Decimal

import pytest

from kgraph.common.ids import _sha1, llm_merge_key, make_relation_id

D = date(2025, 1, 1)
ARGS = ("GUARANTEES", "corp:A", "corp:B", D, None, "ev:1")
BASE = (1000, "KRW", "국민은행", date(2025, 1, 1), date(2026, 1, 1))


def rid(key=None):
    return make_relation_id(*ARGS, merge_key=key)


def test_omitted_none_empty_same_and_matches_six_part_formula():
    expected = "rel:" + _sha1("|".join(
        ["GUARANTEES", "corp:A", "corp:B", "2025-01-01", "", "ev:1"]))[:16]
    assert make_relation_id(*ARGS) == rid(None) == rid("") == expected


@pytest.mark.parametrize("i,alt", [(0, 2000), (1, "USD"), (2, "신한은행"),
                                   (3, date(2025, 2, 1)), (4, date(2027, 1, 1))])
def test_each_field_changes_id(i, alt):
    other = list(BASE)
    other[i] = alt
    assert rid(llm_merge_key(*BASE)) != rid(llm_merge_key(*other))


def test_deterministic():
    assert rid(llm_merge_key(*BASE)) == rid(llm_merge_key(*BASE))


def test_numeric_types_equal():
    k = [llm_merge_key(a, "KRW", "x", None, None)
         for a in (100, 100.0, Decimal("100"))]
    assert k[0] == k[1] == k[2]


@pytest.mark.parametrize("v,exp", [(100, "100"), (100.0, "100"), (Decimal("100"), "100"),
                                   (1.5e8, "150000000"), (1e20, "100000000000000000000"),
                                   (0.1, "0.1"), (-0.0, "0")])
def test_amount_examples(v, exp):
    assert json.loads(llm_merge_key(v, None, None, None, None))[0] == exp


def test_special_chars_creditor():
    names = ['a|b', 'a,b', 'a"b', '한글은행', 'a\b']
    keys = [llm_merge_key(1, "KRW", n, None, None) for n in names]
    assert len(set(keys)) == len(names)
    for n, k in zip(names, keys):
        assert json.loads(k) == ["1", "KRW", n, "", ""]


def test_all_none():
    k = llm_merge_key(None, None, None, None, None)
    assert k == '["","","","",""]'
    assert rid(k) != rid()


@pytest.mark.parametrize("args,exc", [
    ((True, None, None, None, None), TypeError),
    ((float("nan"), None, None, None, None), ValueError),
    ((float("inf"), None, None, None, None), ValueError),
    ((None, None, None, "2025-01-01", None), TypeError),
    ((None, None, None, None, datetime(2025, 1, 1)), TypeError),
    ((None, 410, None, None, None), TypeError),
])
def test_errors(args, exc):
    with pytest.raises(exc):
        llm_merge_key(*args)


def test_id_format():
    assert re.fullmatch(r"rel:[0-9a-f]{16}", rid(llm_merge_key(*BASE)))
