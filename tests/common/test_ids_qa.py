"""QA(T-04): ids.py 경계값 (normalize_corp_name 등)."""
from __future__ import annotations

import hashlib
import re
from datetime import date

import pytest

from kgraph.common.ids import (
    make_anonymous_id, make_evidence_id, make_id, make_path_id, make_person_id,
    make_relation_id, make_unresolved_id, normalize_corp_name as n,
)


@pytest.mark.parametrize("raw,expected", [
    ("(주)", ""),
    ("주식회사", ""),
    ("㈜", ""),
    ("[주]", ""),
    ("( 주 )가온", "가온"),            # 괄호 안 공백
    ("", ""),
    (" \t\n　", ""),               # 공백만(탭·개행·전각 공백)
    ("한국주식회사전자", "한국전자"),    # 이름 중간의 '주식회사'
    ("가온(주)전자", "가온전자"),        # 이름 중간의 (주)
    ("(주)(주)가온", "가온"),
    ("주식회사주식회사", ""),
    ("Gaon Electronics Co., Ltd.", "gaonelectronicsco.,ltd."),
    ("GAON", "gaon"),
    ("ＬＧ전자", "lg전자"),             # 전각 영문
    ("（주）가온", "가온"),             # 전각 괄호
    ("１２３", "123"),
    ("주식 회사 가온", "가온"),          # 공백 제거 후 '주식회사'가 되는 경우
    ("(주)가온(주)", "가온"),
    ("한국전자(주) ", "한국전자"),
    ("(유)가온", "(유)가온"),
    ("(재)가온", "(재)가온"),
    ("가온 홀딩스", "가온홀딩스"),
    ("A&B(주)", "a&b"),
    ("가온-전자", "가온-전자"),          # 하이픈은 유지
])
def test_normalize_boundaries(raw, expected):
    assert n(raw) == expected


def test_normalize_idempotent_on_edge_cases():
    for raw in ["(주)", "주식회사 가온", "ＬＧ전자", "", "  ", "(주)(주)", "주 식 회 사"]:
        assert n(n(raw)) == n(raw)


def test_normalize_keeps_names_that_only_contain_part_of_form():
    assert n("주식") == "주식"
    assert n("회사") == "회사"


def test_normalize_casefold_behavior_recorded():
    assert n("Straße") == "strasse"


def test_normalize_rejects_non_str():
    with pytest.raises((TypeError, AttributeError)):
        n(None)  # type: ignore[arg-type]


# ---- make_* ----
def test_make_id_matches_spec_formula():
    assert make_id("x", "a", "b") == "x:" + hashlib.sha1("a|b".encode()).hexdigest()[:16]
    assert make_id("x") == "x:" + hashlib.sha1(b"").hexdigest()[:16]


def test_make_relation_id_spec_formula_and_pattern():
    rid = make_relation_id("HOLDS_SHARES", "1", "2", date(2025, 12, 31), "COMMON", "ev:1")
    assert rid == make_id("rel", "HOLDS_SHARES", "1", "2", "2025-12-31", "COMMON", "ev:1")
    assert re.fullmatch(r"rel:[0-9a-f]{16}", rid)  # shapes.ttl 패턴


def test_make_relation_id_share_class_cases():
    a = make_relation_id("HOLDS_SHARES", "1", "2", date(2025, 12, 31), "COMMON", "ev:1")
    b = make_relation_id("HOLDS_SHARES", "1", "2", date(2025, 12, 31), "PREFERRED", "ev:1")
    n0 = make_relation_id("HOLDS_SHARES", "1", "2", date(2025, 12, 31), None, "ev:1")
    e0 = make_relation_id("HOLDS_SHARES", "1", "2", date(2025, 12, 31), "", "ev:1")
    assert a != b and n0 == e0 and n0 != a


def test_id_patterns_match_shapes():
    assert re.fullmatch(r"ANO:[0-9a-f]{12}", make_anonymous_id("99990003", "A사"))
    assert re.fullmatch(r"UNR:[0-9a-f]{12}", make_unresolved_id("Gaon America Inc."))
    assert re.fullmatch(r"PER:[0-9a-f]{12}", make_person_id("99990001", "김가온"))
    assert re.fullmatch(r"ev:[0-9a-f]{16}", make_evidence_id("DART_API", "1" * 14, "x", None, None))
    assert re.fullmatch(r"path:[0-9a-f]{16}", make_path_id(["rel:1", "rel:2"]))


def test_anonymous_id_is_per_reporter_and_deterministic():
    assert make_anonymous_id("1", "A사") != make_anonymous_id("2", "A사")
    assert make_anonymous_id("1", "A사") == make_anonymous_id("1", "A사")


def test_unresolved_id_uses_normalized_name():
    assert make_unresolved_id("(주)가온 전자") == make_unresolved_id("주식회사가온전자")


def test_evidence_id_none_equals_empty_and_endpoint_sensitive():
    assert make_evidence_id("DART_API", None, None, None, None) == make_evidence_id("DART_API", "", "", "", "")
    assert make_evidence_id("DART_API", "1", "a", None, None) != make_evidence_id("DART_API", "1", "b", None, None)
