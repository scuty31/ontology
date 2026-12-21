"""T-89 independent QA: unit policy extension (F-16 f16-0.1.1)."""
import hashlib
import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from kgraph.extract import postprocess as pp
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/extract/postprocess/candidate.json"


@pytest.fixture
def sample():
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    text = "공시\n본문  발췌 " + "가" * 600
    chunk = Chunk(chunk_id="chunk.1", rcept_no="20260331000001", section_id="XI",
                  section_title="가상 공시", text=text, char_start=0, char_end=len(text),
                  target_rel_types=["GUARANTEES"], text_sha1=hashlib.sha1(text.encode()).hexdigest())
    filing = FilingMeta(rcept_no=chunk.rcept_no, corp_code="00000001", corp_name="가상 공급사",
                        report_nm="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 31))
    resolver = Mock()
    resolver.resolve.side_effect = lambda ref, **_: SimpleNamespace(
        entity_id={"가상 공급사": "00000001", "가상 매출처": "00000002"}.get(ref.name_raw, "UNR:example"),
        score=1, kind="ORG", name_clean=ref.name_raw)
    return raw, chunk, filing, resolver


def run(sample, unit, currency, amount=12.5):
    raw, chunk, f, resolver = sample
    row = {**raw, "amount": amount, "amount_unit_raw": unit, "currency": currency}
    res = ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version="v1", relations=[row])
    return pp.postprocess([res], {chunk.chunk_id: chunk}, resolver, pp.load_policy(),
                          filings={f.rcept_no: f})


@pytest.mark.parametrize(("unit", "cur", "exp_cur", "mult"), [
    ("천USD", "USD", "USD", 1000), ("천USD", None, "USD", 1000),
    ("백만IDR", "IDR", "IDR", 10**6), ("백만IDR", None, "IDR", 10**6),
    ("VND", "VND", "VND", 1), ("VND", None, "VND", 1),
    ("천 USD", "USD", "USD", 1000), ("천\u00a0USD", None, "USD", 1000),
    ("백만 IDR", None, "IDR", 10**6), (" VND ", None, "VND", 1),
])
def test_fixed_units(sample, unit, cur, exp_cur, mult):
    out = run(sample, unit, cur)
    assert not out.dropped
    p = out.relations[0].props
    assert p["amount_orig"] == 12.5 * mult and p["currency"] == exp_cur
    assert "amount_krw" not in p


@pytest.mark.parametrize(("unit", "cur"), [("천USD", "EUR"), ("백만IDR", "USD"), ("VND", "KRW")])
def test_fixed_unit_currency_conflict(sample, unit, cur):
    out = run(sample, unit, cur)
    assert not out.relations
    assert out.dropped[0]["reason"] == "CURRENCY_CONFLICT"
    assert pp.review_queue_items(out)[0]["reason"] == "CURRENCY_CONFLICT"


@pytest.mark.parametrize("cur", ["USD", "INR", "MYR", "EUR"])
@pytest.mark.parametrize("unit", ["천외화", "천 외화"])
def test_row_currency_units(sample, unit, cur):
    out = run(sample, unit, cur)
    assert not out.dropped
    p = out.relations[0].props
    assert p["amount_orig"] == 12500.0 and p["currency"] == cur
    assert "amount_krw" not in p


def test_row_currency_missing_detail(sample):
    out = run(sample, "천외화", None)
    assert out.dropped[0]["reason"] == "UNKNOWN_UNIT"
    assert "missing currency" in out.dropped[0]["detail"]
    assert pp.review_queue_items(out)[0]["reason"] == "UNKNOWN_UNIT"


@pytest.mark.parametrize("cur", ["KRW", "JPY", "CNY", "XXX"])
def test_row_currency_unsupported(sample, cur):
    out = run(sample, "천외화", cur)
    assert not out.relations
    assert out.dropped[0]["reason"] == "UNKNOWN_UNIT"
    assert cur in out.dropped[0]["detail"]


@pytest.mark.parametrize("unit", ["천통화", "외화", "", None])
def test_unknown_units_still_rejected(sample, unit):
    out = run(sample, unit, "USD")
    assert out.dropped[0]["reason"] == "UNKNOWN_UNIT"


def test_amount_none_skips_unit(sample):
    out = run(sample, "천외화", None, amount=None)
    assert not out.dropped


@pytest.mark.parametrize(("unit", "mult"), [
    ("원", 1), ("천원", 10**3), ("백만원", 10**6), ("억원", 10**8), ("조원", 10**12)])
def test_krw_units_unchanged(sample, unit, mult):
    out = run(sample, unit, "KRW", amount=3)
    p = out.relations[0].props
    assert p["amount_krw"] == 3 * mult and p["currency"] == "KRW"
    out = run(sample, unit, None, amount=3)
    assert out.relations[0].props["amount_krw"] == 3 * mult


@pytest.mark.parametrize(("unit", "cur", "mult"), [
    ("천달러", "USD", 10**3), ("백만달러", "USD", 10**6), ("천엔", "JPY", 10**3), ("유로", "EUR", 1)])
def test_existing_foreign_units_no_krw(sample, unit, cur, mult):
    p = run(sample, unit, cur, amount=2).relations[0].props
    assert p["amount_orig"] == 2 * mult and "amount_krw" not in p


def test_version_consistency_and_rejection(tmp_path):
    assert pp.PIPELINE_VERSION == "f16-0.1.5"
    assert pp.load_policy().pipeline_version == pp.PIPELINE_VERSION
    text = pp.DEFAULT_POLICY.read_text(encoding="utf-8")
    bad = tmp_path / "p.yaml"
    bad.write_text(text.replace(pp.PIPELINE_VERSION, "f16-0.1.1"), encoding="utf-8")
    with pytest.raises(ValueError):
        pp.load_policy(bad)


def test_policy_multipliers_positive_and_scoped():
    pol = pp.load_policy()
    assert pol.units["천USD"] == ("USD", 1000)
    assert pol.units["백만IDR"] == ("IDR", 10**6)
    assert pol.units["VND"] == ("VND", 1)
    assert pol.row_currency_units == {
        "천외화": {c: 1000 for c in ("USD", "INR", "MYR", "EUR", "AUD", "SAR", "BRL")},
        "백만외화": {c: 1000000 for c in ("USD", "INR", "CNY", "EUR", "PLN", "IDR", "GBP")},
    }


def test_lowercase_currency_rejected_by_schema(sample):
    out = run(sample, "천외화", "usd")
    assert not out.relations and out.dropped[0]["reason"] == "SCHEMA_ERROR"
