"""T-94 (f16-0.1.4): fixed foreign units 천CNY, 천EUR, GBP, 천BRL. No external calls."""
from types import SimpleNamespace

import pytest

from kgraph.extract import postprocess as pp

NEW = {"천CNY": ("CNY", 1000), "천EUR": ("EUR", 1000), "GBP": ("GBP", 1), "천BRL": ("BRL", 1000)}


def amt(amount, unit, currency):
    f = SimpleNamespace(amount=amount, amount_unit_raw=unit, currency=currency, amount_basis=None)
    return pp._amount(f, pp.load_policy())


@pytest.mark.parametrize("unit", list(NEW))
@pytest.mark.parametrize("variant", ["plain", "spaced"])
def test_a1_units_multiplier_no_krw(unit, variant):
    cur, mult = NEW[unit]
    raw = unit if variant == "plain" else unit.replace("천", "천 ")
    p = amt(12.5, raw, cur)
    assert p["currency"] == cur and p["amount_orig"] == 12.5 * mult
    assert "amount_krw" not in p


@pytest.mark.parametrize(("unit", "wrong"), [("천CNY", "EUR"), ("천EUR", "USD"), ("GBP", "EUR"), ("천BRL", "KRW")])
def test_a2_conflict(unit, wrong):
    with pytest.raises(pp._Drop) as e:
        amt(1, unit, wrong)
    assert e.value.reason == "CURRENCY_CONFLICT"


@pytest.mark.parametrize("unit", list(NEW))
def test_a2_missing_currency_uses_unit_currency(unit):
    cur, mult = NEW[unit]
    p = amt(3, unit, None)
    assert p["currency"] == cur and p["amount_orig"] == 3 * mult and "amount_krw" not in p


def test_a3_policy_shape():
    pol = pp.load_policy()
    assert len(pol.units) == 27
    for k, (c, m) in NEW.items():
        assert pol.units[k] == (c, m) or tuple(pol.units[k]) == (c, m)
    assert set(pol.row_currency_units) == {"천외화", "백만외화"}
    assert len(pol.row_currency_units["천외화"]) == 7 and len(pol.row_currency_units["백만외화"]) == 7
    assert amt(2, "천USD", "USD")["amount_orig"] == 2000
    assert amt(2, "백만원", "KRW")["amount_krw"] == 2_000_000


@pytest.mark.parametrize("unit", ["백만", "PLN", "백만PLN", "백만GBP", "천GBP"])
def test_a3_still_unknown(unit):
    with pytest.raises(pp._Drop) as e:
        amt(1, unit, "USD")
    assert e.value.reason == "UNKNOWN_UNIT"


def test_a4_version(tmp_path):
    assert pp.PIPELINE_VERSION == "f16-0.2.0" == pp.load_policy().pipeline_version
    bad = tmp_path / "p.yaml"
    bad.write_text(pp.DEFAULT_POLICY.read_text(encoding="utf-8").replace("f16-0.2.0", "f16-0.1.4"), encoding="utf-8")
    with pytest.raises(ValueError):
        pp.load_policy(bad)
