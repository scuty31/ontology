"""Claude cross-QA for T-90 (f16-0.1.2 foreign units). No external calls."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from kgraph.extract import postprocess as pp

WORK = Path(__file__).resolve().parents[2] / "data/work/t74/b_prime_combined"


def fields(amount, unit, currency):
    return SimpleNamespace(amount=amount, amount_unit_raw=unit, currency=currency,
                           amount_basis=None)


def amt(amount, unit, currency):
    return pp._amount(fields(amount, unit, currency), pp.load_policy())


@pytest.mark.parametrize(("unit", "cur", "out_cur", "mult"), [
    ("INR", "INR", "INR", 1), ("INR", None, "INR", 1),
    ("천JPY", "JPY", "JPY", 1000), ("천 JPY", None, "JPY", 1000),
    ("RUB", "RUB", "RUB", 1), ("RUB", None, "RUB", 1),
    ("천외화", "AUD", "AUD", 1000), ("천외화", "SAR", "SAR", 1000), ("천외화", "BRL", "BRL", 1000),
    ("천USD", "USD", "USD", 1000), ("백만IDR", "IDR", "IDR", 10**6), ("VND", "VND", "VND", 1),
    ("천외화", "USD", "USD", 1000), ("천외화", "INR", "INR", 1000),
    ("천외화", "MYR", "MYR", 1000), ("천외화", "EUR", "EUR", 1000),
])
def test_units_no_krw(unit, cur, out_cur, mult):
    p = amt(12.5, unit, cur)
    assert p["currency"] == out_cur
    assert p["amount_orig"] == 12.5 * mult
    assert "amount_krw" not in p


@pytest.mark.parametrize(("unit", "cur"), [
    ("INR", "USD"), ("천JPY", "USD"), ("RUB", "KRW"), ("천USD", "JPY"),
])
def test_conflict(unit, cur):
    with pytest.raises(pp._Drop) as e:
        amt(1, unit, cur)
    assert e.value.reason == "CURRENCY_CONFLICT"


@pytest.mark.parametrize(("unit", "cur"), [
    ("천외화", "JPY"), ("천외화", "RUB"), ("천외화", None), ("천외화", "KRW"), ("천외화", "aud"),
    ("천RUB", "RUB"), ("백만JPY", "JPY"),
])
def test_not_extended_unknown(unit, cur):
    with pytest.raises(pp._Drop) as e:
        amt(1, unit, cur)
    assert e.value.reason == "UNKNOWN_UNIT"


def test_krw_still_krw_and_t89_policy_kept():
    assert amt(5, "백만원", "KRW")["amount_krw"] == 5_000_000
    pol = pp.load_policy()
    assert pol.pipeline_version == pp.PIPELINE_VERSION == "f16-0.1.5"
    for k, v in {"천USD": ("USD", 1000), "백만IDR": ("IDR", 10**6), "VND": ("VND", 1)}.items():
        assert pol.units[k] == v
    assert set(pol.row_currency_units["천외화"]) == {"USD", "INR", "MYR", "EUR", "AUD", "SAR", "BRL"}


def _rows():
    for f in sorted(WORK.glob("*.jsonl")):
        if f.name == "index.jsonl":
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                yield json.loads(line)


@pytest.mark.skipif(not WORK.exists(), reason="work copy absent")
def test_real_candidates_normalize():
    n = 0
    seen = {}
    for r in _rows():
        if r.get("amount") is None:
            continue
        n += 1
        p = amt(r["amount"], r["amount_unit_raw"], r["currency"])
        if p["currency"] != "KRW":
            assert "amount_krw" not in p
        for key, cur, val in (("D20", "INR", 72_000_000), ("D47", "JPY", 7_000_000_000),
                              ("D49", "RUB", 178_000_000)):
            if p["currency"] == cur and p["amount_orig"] == val:
                seen[key] = (r["rcept_no"], r["amount_unit_raw"])
    print("amount rows", n, seen)
    assert n > 0
    assert set(seen) == {"D20", "D47", "D49"}, seen
