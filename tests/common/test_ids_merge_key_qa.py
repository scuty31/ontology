"""T-83 QA 보강: 구 6값 공식 대조, 경계값 (CR-20)."""
import json
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal

import pytest

from kgraph.common.io import read_jsonl
from kgraph.common.models import Relation
from kgraph.common.ids import _sha1, llm_merge_key, make_id, make_relation_id


def _old(rel_type, src, dst, bd, sc, ev):
    return make_id("rel", rel_type, src, dst, bd.isoformat(), sc or "", ev)


def test_matches_old_formula_grid():
    n = 0
    for rt in ("HOLDS_SHARES", "MEMBER_OF_GROUP", "GUARANTEES"):
        for sc in (None, "", "COMMON", "PREFERRED"):
            for ev in ("ev:1", "ev:한글"):
                for mk in (None, ""):
                    a = ("%s" % rt, "PER:a", "9999", date(2025, 12, 31), sc, ev)
                    assert make_relation_id(*a, merge_key=mk) == make_relation_id(*a) == _old(*a)
                    n += 1
    assert n == 48


def test_fixture_relations_ids_unchanged():
    fix = Path(__file__).resolve().parents[1] / "fixtures" / "mini_graph" / "relations.jsonl"
    rels = list(read_jsonl(fix, Relation))
    assert rels
    for r in rels:
        a = (r.rel_type, r.src_id, r.dst_id, r.basis_date, r.props.get("share_class"),
             r.evidence_ids[0])
        assert make_relation_id(*a) == make_relation_id(*a, merge_key=None) == _old(*a)


def test_seventh_part_is_pipe_joined():
    k = llm_merge_key(1, "KRW", "x", None, None)
    exp = "rel:" + _sha1("|".join(["R", "s", "d", "2025-01-01", "", "e", k]))[:16]
    assert make_relation_id("R", "s", "d", date(2025, 1, 1), None, "e", k) == exp


@pytest.mark.parametrize("v,exp", [
    (0, "0"), (Decimal("-0"), "0"), (Decimal("0.00"), "0"), (-5, "-5"), (1e-7, "0.0000001"),
    (1e22, "10000000000000000000000"), (Decimal("1E+3"), "1000"), (123456789012, "123456789012"),
    (0.30000000000000004, "0.30000000000000004"), (1.10, "1.1"), (Decimal("1.50"), "1.5"),
    (2**53 + 1, "9007199254740992"),
])
def test_amount_boundary(v, exp):
    assert json.loads(llm_merge_key(v, None, None, None, None))[0] == exp


def test_decimal_nan_inf_error():
    for v in (Decimal("NaN"), Decimal("Infinity"), float("-inf")):
        with pytest.raises(ValueError):
            llm_merge_key(v, None, None, None, None)


@pytest.mark.parametrize("v", ["100", [1], b"1", 1 + 2j])
def test_amount_bad_type(v):
    with pytest.raises(TypeError):
        llm_merge_key(v, None, None, None, None)


def test_str_and_date_edges():
    assert json.loads(llm_merge_key(None, "", " KRW ", None, None)) == ["", "", " KRW ", "", ""]
    assert llm_merge_key(None, "krw", None, None, None) != llm_merge_key(None, "KRW", None, None, None)
    with pytest.raises(TypeError):
        llm_merge_key(None, None, b"x", None, None)
    with pytest.raises(TypeError):
        llm_merge_key(None, None, None, datetime(2025, 1, 1), None)
    with pytest.raises(TypeError):
        llm_merge_key(None, None, None, 20250101, None)
    assert json.loads(llm_merge_key(None, None, None, date(2025, 1, 1), None))[3] == "2025-01-01"


def test_cell_boundary_no_collision():
    assert llm_merge_key(None, "A", "", None, None) != llm_merge_key(None, "", "A", None, None)
    assert llm_merge_key(None, 'A","B', None, None, None) != llm_merge_key(None, "A", "B", None, None)


def test_empty_vs_none_equal_and_unicode_unescaped():
    assert llm_merge_key(None, "", None, None, None) == llm_merge_key(None, None, "", None, None)
    assert "국민" in llm_merge_key(1, "KRW", "국민은행", None, None)
