"""Claude cross-QA for T-91 (f16-0.1.3, 백만외화). No external calls."""
import csv
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from kgraph.extract import postprocess as pp

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "data/work/t74/b_prime_combined"
TSV = ROOT / "data/work/t74/d47_million_currency_candidates.tsv"
CURS = ("USD", "INR", "CNY", "EUR", "PLN", "IDR", "GBP")


def amt(amount, unit, currency):
    f = SimpleNamespace(amount=amount, amount_unit_raw=unit, currency=currency, amount_basis=None)
    return pp._amount(f, pp.load_policy())


@pytest.mark.parametrize("cur", CURS)
@pytest.mark.parametrize("unit", ["백만외화", "백만 외화", " 백만  외화 "])
def test_million_foreign(unit, cur):
    p = amt(3.5, unit, cur)
    assert p["currency"] == cur and p["amount_orig"] == 3_500_000.0
    assert "amount_krw" not in p


@pytest.mark.parametrize("cur", ["JPY", "KRW", "MYR", "AUD", None, ""])
def test_million_unlisted_unknown(cur):
    with pytest.raises(pp._Drop) as e:
        amt(1, "백만외화", cur)
    assert e.value.reason == "UNKNOWN_UNIT"
    assert "백만외화" in str(e.value)


def test_missing_currency_detail():
    with pytest.raises(pp._Drop) as e:
        amt(1, "백만외화", None)
    assert str(e.value) == "백만외화 / missing currency"


@pytest.mark.parametrize("unit", ["백만", "PLN", "GBP", "백만PLN", "백만GBP"])
def test_no_bare_or_fixed_keys(unit):
    pol = pp.load_policy()
    assert unit not in pol.units and unit not in pol.row_currency_units
    with pytest.raises(pp._Drop) as e:
        amt(1, unit, "USD")
    assert e.value.reason == "UNKNOWN_UNIT"


def test_policy_shape_and_regression():
    pol = pp.load_policy()
    assert pol.pipeline_version == pp.PIPELINE_VERSION == "f16-0.1.3"
    assert set(pol.row_currency_units) == {"천외화", "백만외화"}
    assert pol.row_currency_units["백만외화"] == {c: 1_000_000 for c in CURS}
    assert pol.row_currency_units["천외화"] == {c: 1000 for c in ("USD", "INR", "MYR", "EUR", "AUD", "SAR", "BRL")}
    assert len(pol.units) == 22
    assert amt(2, "천외화", "USD")["amount_orig"] == 2000
    assert amt(2, "천USD", "USD")["amount_orig"] == 2000
    assert amt(2, "백만원", "KRW")["amount_krw"] == 2_000_000


def test_conflict_and_lowercase_kept():
    with pytest.raises(pp._Drop) as e:
        amt(1, "천USD", "EUR")
    assert e.value.reason == "CURRENCY_CONFLICT"


def test_old_version_rejected(tmp_path):
    text = pp.DEFAULT_POLICY.read_text(encoding="utf-8")
    bad = tmp_path / "p.yaml"
    bad.write_text(text.replace("f16-0.1.3", "f16-0.1.2"), encoding="utf-8")
    with pytest.raises(ValueError):
        pp.load_policy(bad)


@pytest.mark.skipif(not TSV.exists(), reason="tsv absent")
def test_d47_tsv_33():
    rows = list(csv.DictReader(TSV.open(encoding="utf-8-sig"), delimiter="\t"))
    assert len(rows) == 33
    for r in rows:
        assert r["raw_unit"] == "백만"
        p = amt(float(r["amount"]), "백만외화", r["currency"])
        assert p["currency"] == r["currency"]
        assert p["amount_orig"] == float(r["amount"]) * 1_000_000
        assert "amount_krw" not in p


@pytest.mark.skipif(not WORK.exists(), reason="work copy absent")
def test_work_copy_no_errors():
    n = 0
    for f in sorted(WORK.glob("*.jsonl")):
        if f.name == "index.jsonl":
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("amount") is None:
                continue
            n += 1
            p = amt(r["amount"], r["amount_unit_raw"], r["currency"])
            if p["currency"] != "KRW":
                assert "amount_krw" not in p
    print("amount rows", n)
    assert n > 0
