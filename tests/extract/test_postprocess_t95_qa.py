"""T-95 QA additions (f16-0.1.5, CAD). No external calls, no git-HEAD dependence."""
from types import SimpleNamespace

import pytest
import yaml

from kgraph.extract import postprocess as pp

EXPECTED_ORDER_TAIL = ["GBP", "천BRL", "CAD"]


def amt(amount, unit, currency):
    f = SimpleNamespace(amount=amount, amount_unit_raw=unit, currency=currency, amount_basis=None)
    return pp._amount(f, pp.load_policy())


def test_yaml_cad_line_after_cheonbrl_and_version():
    data = yaml.safe_load(pp.DEFAULT_POLICY.read_text(encoding="utf-8"))
    assert data["pipeline_version"] == "f16-0.2.0" == pp.PIPELINE_VERSION
    keys = list(data["units"])
    assert keys[-3:] == EXPECTED_ORDER_TAIL
    assert data["units"]["CAD"] == ["CAD", 1]


def test_cad_zero_and_fraction_no_krw():
    for a, exp in ((0, 0), (0.5, 0.5), (1, 1)):
        p = amt(a, "CAD", "CAD")
        assert p["amount_orig"] == exp and p["currency"] == "CAD" and "amount_krw" not in p


def test_lowercase_unit_unknown_and_lowercase_currency_not_accepted():
    with pytest.raises(pp._Drop) as e:
        amt(1, "cad", "CAD")
    assert e.value.reason == "UNKNOWN_UNIT"
    # lowercase currency is rejected at the candidate schema (D-295); _amount alone treats it as a conflict, never accepts it
    with pytest.raises(pp._Drop):
        amt(1, "CAD", "cad")


@pytest.mark.parametrize("unit", ["천외화", "백만외화"])
def test_row_currency_units_reject_cad(unit):
    with pytest.raises(pp._Drop):
        amt(1, unit, "CAD")


def test_other_fixed_units_still_work():
    assert amt(3, "GBP", "GBP")["amount_orig"] == 3
    assert amt(3, "천BRL", "BRL")["amount_orig"] == 3000
    assert amt(3, "백만원", "KRW")["amount_krw"] == 3_000_000
