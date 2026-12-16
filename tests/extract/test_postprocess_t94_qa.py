"""T-94 QA 보강: 기존 22종 불변, 4종 정확값, 단위 합집합 경계. 외부 호출 0."""
import pytest

from kgraph.extract import postprocess as pp

OLD22 = {
    "USD": ("USD", 1), "천USD": ("USD", 1000), "백만달러": ("USD", 10**6), "천JPY": ("JPY", 1000),
    "RUB": ("RUB", 1), "VND": ("VND", 1), "백만IDR": ("IDR", 10**6), "INR": ("INR", 1),
}
NEW4 = {"천CNY": ("CNY", 1000), "천EUR": ("EUR", 1000), "GBP": ("GBP", 1), "천BRL": ("BRL", 1000)}


def test_new_four_exact_and_old_subset_kept():
    pol = pp.load_policy()
    for k, v in {**OLD22, **NEW4}.items():
        assert tuple(pol.units[k]) == v
    assert len(pol.units) == 26 and set(NEW4) <= set(pol.units)


def test_krw_units_unchanged_and_no_new_foreign_krw():
    pol = pp.load_policy()
    assert tuple(pol.units["백만원"]) == ("KRW", 10**6)
    for k in NEW4:
        assert pol.units[k][0] != "KRW"


def test_row_currency_units_have_no_new_currencies():
    pol = pp.load_policy()
    assert "CNY" not in pol.row_currency_units["천외화"] and "GBP" not in pol.row_currency_units["천외화"]


@pytest.mark.parametrize("unit", ["gbp", "천cny", "천 eur", "천GBP", "천PLN"])
def test_near_miss_keys_not_added(unit):
    pol = pp.load_policy()
    assert unit.replace(" ", "") not in pol.units


def test_old_units_identical_to_e42e21e():
    """e42e21e(f16-0.1.3) 기준 정책의 units/row_currency_units 값이 그대로 보존되는지."""
    import subprocess

    import yaml

    head = subprocess.run(["git", "show", "e42e21e:config/extract_policy.yaml"], capture_output=True, check=True).stdout
    old = yaml.safe_load(head.decode("utf-8"))
    pol = pp.load_policy()
    assert len(old["units"]) == 22
    for k, v in old["units"].items():
        assert tuple(pol.units[k]) == tuple(v)
    assert {k: dict(v) for k, v in pol.row_currency_units.items()} == old["row_currency_units"]
