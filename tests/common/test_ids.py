from __future__ import annotations

import hashlib
import re
from datetime import date

import pytest

from kgraph.common.ids import (
    make_anonymous_id, make_evidence_id, make_id, make_path_id, make_person_id,
    make_relation_id, make_unresolved_id, normalize_corp_name,
)


def _sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def test_make_id_format_and_determinism():
    out = make_id("x", "a", "b")
    assert out == "x:" + _sha1("a|b")[:16]
    assert out == make_id("x", "a", "b")
    assert re.fullmatch(r"x:[0-9a-f]{16}", out)
    assert make_id("x", "a", "b") != make_id("x", "b", "a")


def _rid(share_class, ev="ev:1"):
    return make_relation_id("HOLDS_SHARES", "PER:a", "99990001", date(2025, 12, 31), share_class, ev)


def test_relation_id_formula():
    assert _rid("COMMON") == make_id("rel", "HOLDS_SHARES", "PER:a", "99990001", "2025-12-31",
                                     "COMMON", "ev:1")


def test_relation_id_differs_by_share_class():
    """CR-02 회귀: 같은 주주·같은 보고서 근거의 보통주/우선주가 충돌하지 않아야 한다."""
    assert _rid("COMMON") != _rid("PREFERRED")
    assert _rid("COMMON") != _rid(None)
    assert _rid("PREFERRED") != _rid("OTHER")


def test_relation_id_none_equals_empty_string():
    assert _rid(None) == _rid("")


def test_relation_id_v01_formula_would_collide():
    """v0.1 공식(share_class 없음)은 보통/우선을 구분하지 못했다. v0.2 ID는 그 값과도 다르다."""
    v01 = make_id("rel", "HOLDS_SHARES", "PER:a", "99990001", "2025-12-31", "ev:1")
    assert _rid("COMMON") != v01 and _rid("PREFERRED") != v01


@pytest.mark.parametrize("other", [
    dict(rel_type="GUARANTEES"), dict(src_id="PER:b"), dict(dst_id="99990002"),
    dict(basis_date=date(2022, 12, 31)), dict(primary_evidence_id="ev:2"),
])
def test_relation_id_sensitive_to_each_input(other):
    base = dict(rel_type="HOLDS_SHARES", src_id="PER:a", dst_id="99990001",
                basis_date=date(2025, 12, 31), share_class="COMMON", primary_evidence_id="ev:1")
    changed = {**base, **other}
    assert make_relation_id(**base) != make_relation_id(**changed)


def test_anonymous_id():
    a = make_anonymous_id("99990003", "A사")
    assert a == "ANO:" + _sha1("99990003A사")[:12]
    assert re.fullmatch(r"ANO:[0-9a-f]{12}", a)
    # 보고 회사별 고유
    assert a != make_anonymous_id("99990004", "A사")
    assert a != make_anonymous_id("99990003", "B사")


def test_other_id_helpers():
    assert make_person_id("99990001", "김가온") == "PER:" + _sha1("99990001김가온")[:12]
    assert make_unresolved_id("(주)Gaon America") == make_unresolved_id("gaon america 주식회사")
    assert make_unresolved_id("x").startswith("UNR:") and len(make_unresolved_id("x")) == 16
    ev = make_evidence_id("DART_API", "2026", "ep", None, None)
    assert ev == "ev:" + _sha1("DART_API|2026|ep||")[:16]
    assert make_path_id(["rel:1", "rel:2"]) == "path:" + _sha1("rel:1|rel:2")[:16]


# ---- normalize_corp_name ----
EQUAL_PAIRS = [
    ("(주)한국 전자 ", "주식회사 한국전자"),
    ("(주)한국전자", "한국전자(주)"),
    ("㈜한국전자", "(주)한국전자"),
    ("㈜한국전자", "주식회사한국전자"),
    ("（주）한국전자", "(주)한국전자"),          # 전각 괄호
    ("( 주 )한국전자", "한국전자"),              # 괄호 안 공백
    ("[주]한국전자", "한국전자"),
    ("한국　전자", "한국전자"),               # 전각 공백
    ("한국\t전자\n", "한국전자"),
    ("ＬＧ전자", "LG전자"),                      # 전각 영문
    ("LG전자", "lg전자"),                        # 대소문자
    ("ＳＫ하이닉스(주)", "sk하이닉스"),
    ("１２３테크", "123테크"),                    # 전각 숫자
    ("삼성 SDI", "삼성SDI"),
    ("사랑개발PFV(주)", "사랑개발pfv"),
    ("Gaon America Inc.", "gaon america inc."),
    ("  ", ""),
    ("주식회사", ""),
    ("(주)", ""),
    ("주식회사 가온 전자 (주)", "가온전자"),
]


@pytest.mark.parametrize("a,b", EQUAL_PAIRS)
def test_normalize_equal(a, b):
    assert normalize_corp_name(a) == normalize_corp_name(b)


def test_normalize_exact_values():
    assert normalize_corp_name("(주)한국 전자 ") == "한국전자"
    assert normalize_corp_name("Ｇａｏｎ Ｅｌｅｃｔｒｏｎｉｃｓ") == "gaonelectronics"


DIFFERENT = [
    ("한국전자", "한국전기"),
    ("(유)한국전자", "한국전자"),        # 유한회사는 제거하지 않음
    ("한국전자", "한국전자홀딩스"),
]


@pytest.mark.parametrize("a,b", DIFFERENT)
def test_normalize_different(a, b):
    assert normalize_corp_name(a) != normalize_corp_name(b)


def test_normalize_idempotent():
    for a, _ in EQUAL_PAIRS:
        once = normalize_corp_name(a)
        assert normalize_corp_name(once) == once


def test_normalize_case_count():
    assert len(EQUAL_PAIRS) + len(DIFFERENT) >= 20


def test_normalize_casefold_and_legal_forms_kept():
    assert normalize_corp_name("GAON Electronics") == "gaonelectronics"
    assert normalize_corp_name("(유)가온") == "(유)가온"
    assert normalize_corp_name("(재)가온") != normalize_corp_name("가온")
    assert normalize_corp_name("유한회사 가온") != normalize_corp_name("가온")
