"""T-95 (f16-0.1.5): fixed foreign unit CAD. No external calls."""
from types import SimpleNamespace

import pytest

from kgraph.extract import postprocess as pp


def amt(amount, unit, currency):
    f = SimpleNamespace(amount=amount, amount_unit_raw=unit, currency=currency, amount_basis=None)
    return pp._amount(f, pp.load_policy())


@pytest.mark.parametrize("unit", ["CAD", " CAD ", "C A D"])
@pytest.mark.parametrize("currency", ["CAD", None])
def test_a1_cad_multiplier_no_krw(unit, currency):
    p = amt(299562500, unit, currency)
    assert p["currency"] == "CAD" and p["amount_orig"] == 299562500
    assert "amount_krw" not in p


@pytest.mark.parametrize("wrong", ["USD", "EUR", "KRW"])
def test_a2_conflict(wrong):
    with pytest.raises(pp._Drop) as e:
        amt(1, "CAD", wrong)
    assert e.value.reason == "CURRENCY_CONFLICT"


def test_a3_policy_shape():
    pol = pp.load_policy()
    assert len(pol.units) == 27
    assert tuple(pol.units["CAD"]) == ("CAD", 1)
    assert tuple(pol.units["GBP"]) == ("GBP", 1) and tuple(pol.units["천BRL"]) == ("BRL", 1000)
    assert set(pol.row_currency_units) == {"천외화", "백만외화"}
    for k in ("천외화", "백만외화"):
        assert len(pol.row_currency_units[k]) == 7 and "CAD" not in pol.row_currency_units[k]


@pytest.mark.parametrize("unit", ["천CAD", "캐나다달러", "백만", "PLN", "천GBP"])
def test_a3_still_unknown(unit):
    with pytest.raises(pp._Drop) as e:
        amt(1, unit, "CAD")
    assert e.value.reason == "UNKNOWN_UNIT"


def test_a4_version(tmp_path):
    assert pp.PIPELINE_VERSION == "f16-0.1.5" == pp.load_policy().pipeline_version
    bad = tmp_path / "p.yaml"
    bad.write_text(pp.DEFAULT_POLICY.read_text(encoding="utf-8").replace("f16-0.1.5", "f16-0.1.4"), encoding="utf-8")
    with pytest.raises(ValueError):
        pp.load_policy(bad)
