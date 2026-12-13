"""T-68 Claude cross QA (2026-12-13): independent edge/empty/invalid cases for the M2 query layer."""
from datetime import date
from unittest.mock import Mock

import pytest

from kgraph.common.models import ExposureRatio
from kgraph.query.service import GraphService
from kgraph.store.loader import load_ftc_completeness
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AS_OF = date(2026, 12, 1)
LONG_AGO = date(2000, 1, 1)


@pytest.fixture
def unit():
    s = object.__new__(GraphService)
    s._run = Mock(return_value=[])
    return s


def test_exposure_model_json_roundtrip_and_required_fields():
    item = ExposureRatio(book_value_krw=1, guarantee_krw=2, guarantee_krw_by_basis={"LIMIT": 2},
                         exposure_krw=3, equity_krw=None, equity_fiscal_year=None, ratio=None,
                         foreign_guarantee_count=0)
    assert ExposureRatio.model_validate_json(item.model_dump_json()) == item


def test_unit_empty_row_dict_gives_zero_exposure(unit):
    unit._run.return_value = [{}]
    r = unit.get_exposure_ratio("x", "z", AS_OF)
    assert (r.book_value_krw, r.guarantee_krw, r.exposure_krw, r.ratio, r.foreign_guarantee_count) == (0, 0, 0, None, 0)
    assert r.guarantee_krw_by_basis == {"LIMIT": 0, "BALANCE": 0, "UNSPECIFIED": 0}


def test_unit_ratio_is_unrounded_division(unit):
    unit._run.return_value = [{"book_value_krw": 1, "equity_krw": 3, "equity_fiscal_year": 2025,
                               "latest": []}]
    assert unit.get_exposure_ratio("x", "z", AS_OF).ratio == 1 / 3


def test_unit_get_financials_defaults_as_of_to_today(unit):
    unit.get_financials("x")
    assert unit._run.call_args.kwargs["as_of"] == date.today()


def test_unit_invalid_direction_and_unknown_rel_type(unit):
    with pytest.raises(ValueError):
        unit.get_relations("x", ["GUARANTEES"], direction="SIDEWAYS")
    with pytest.raises(Exception):
        unit.get_relations("x", ["NOT_A_REL"])


@pytest.mark.neo4j
class TestDb:
    @pytest.fixture
    def m2(self, svc, loaded):
        loaded.compute_valid_to(ftc_completeness=load_ftc_completeness(ROOT / "tests/fixtures/store/ftc_manifest_m2.jsonl"))
        return svc

    def test_financials_one_row_per_year_account_and_empty_cases(self, m2):
        facts = m2.get_financials("99990002", as_of=AS_OF)
        keys = [(f.fiscal_year, f.account) for f in facts]
        assert facts and len(keys) == len(set(keys)) and keys == sorted(keys)
        assert m2.get_financials("99990002", years=[], as_of=AS_OF) == []
        assert m2.get_financials("99990002", as_of=LONG_AGO) == []
        assert m2.get_financials("nope", as_of=AS_OF) == []

    def test_financials_default_as_of_equals_today(self, m2):
        assert m2.get_financials("99990002") == m2.get_financials("99990002", as_of=date.today())

    def test_exposure_before_any_disclosure_and_unknown_entity(self, m2):
        for x, z, when in (("99990005", "99990008", LONG_AGO), ("nope", "99990008", AS_OF)):
            r = m2.get_exposure_ratio(x, z, as_of=when)
            assert (r.book_value_krw, r.guarantee_krw, r.exposure_krw, r.ratio) == (0, 0, 0, None)

    def test_exposure_swapped_direction_excludes_other_side(self, m2):
        fwd = m2.get_exposure_ratio("99990005", "99990008", as_of=AS_OF)
        rev = m2.get_exposure_ratio("99990008", "99990005", as_of=AS_OF)
        assert fwd.exposure_krw > 0 and rev.guarantee_krw == 0 and rev.book_value_krw == 0

    def test_foreign_guarantee_counted_not_summed(self, m2, run_cypher):
        before = m2.get_exposure_ratio("99990005", "99990008", as_of=AS_OF)
        run_cypher(
            "MATCH (x:Entity {entity_id:'99990005'})-[r:GUARANTEES {relation_id:'rel:0508202560000001'}]->"
            "(z:Entity {entity_id:'99990008'}) CREATE (x)-[n:GUARANTEES]->(z) "
            "SET n = r {.*, relation_id:'test:t68x-fx', currency:'USD', amount_orig:1000, amount_krw:null}")
        after = m2.get_exposure_ratio("99990005", "99990008", as_of=AS_OF)
        assert after.foreign_guarantee_count == before.foreign_guarantee_count + 1
        assert after.guarantee_krw == before.guarantee_krw and after.exposure_krw == before.exposure_krw

    def test_relations_confidence_above_one_empty_and_deterministic(self, m2):
        assert m2.get_relations("99990005", ["GUARANTEES"], as_of=AS_OF, min_confidence=1.01) == []
        a = m2.get_relations("99990005", as_of=AS_OF)
        assert a == m2.get_relations("99990005", as_of=AS_OF)

    def test_subgraph_edges_are_subset_of_given_nodes(self, m2):
        ids = ["99990005", "99990008"]
        nodes, edges = m2.subgraph(ids, as_of=AS_OF)
        assert {n.entity_id for n in nodes} <= set(ids)
        assert all(e.src_id in ids and e.dst_id in ids for e in edges)

    def test_extraction_activity_missing_none(self, m2):
        assert m2.get_extraction_activity("ext:does-not-exist") is None
