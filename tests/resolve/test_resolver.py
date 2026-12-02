"""F-08 Resolver 단위 테스트: 규칙 1~5 우선순위, 별칭, 동명이인, PERSON/해외, FUZZY 가드, 보정 파일."""
from __future__ import annotations

import pytest

from kgraph.common.ids import make_person_id, make_unresolved_id
from kgraph.ingest.dart.ownership import EntityRef
from kgraph.resolve import Resolution, Resolver
from kgraph.resolve.resolver import RESOLVER_VERSION, FuzzyParams, edit_similarity


def org(name: str) -> EntityRef:
    return EntityRef(corp_code=None, name_raw=name, kind_hint="ORG")


@pytest.fixture
def resolver(master, directory) -> Resolver:
    return Resolver(master, None, directory=directory)


@pytest.fixture
def resolver_all(master, directory) -> Resolver:
    """FUZZY 후보 풀 = 마스터 + 이름표(옵션 all). 기본은 master(D-76) — 가드 테스트용."""
    return Resolver(master, None, directory=directory, fuzzy=FuzzyParams(pool="all"))


def test_interface_signature_and_resolution_model(master):
    r = Resolver(master)                                    # 명세 시그니처(entities, alias_file=None)
    res = r.resolve(org("삼성전자"))
    assert isinstance(res, Resolution)
    assert set(Resolution.model_fields) >= {"entity_id", "method", "score", "candidates"}


# ---------------------------------------------------------------- (1) corp_code
def test_corp_code_given_wins(resolver):
    res = resolver.resolve(EntityRef(corp_code="00126380", name_raw="전혀 다른 이름", kind_hint="ORG"))
    assert (res.entity_id, res.method, res.score) == ("00126380", "CORP_CODE", 1.0)


def test_corp_code_unknown_still_trusted(resolver):
    res = resolver.resolve(EntityRef(corp_code="9999", name_raw="X", kind_hint="ORG"))
    assert res.entity_id == "00009999" and res.method == "CORP_CODE" and res.detail == "unknown_corp_code"


# ---------------------------------------------------------------- (2) EXACT
@pytest.mark.parametrize("name", ["삼성전자", "삼성전자㈜", "삼성전자 주식회사", "(주)삼성전자(*1)", "삼성전자(주)(주3)",
                                  "삼성전자\n(비상장)"])
def test_exact_after_normalization(resolver, name):
    res = resolver.resolve(org(name))
    assert (res.entity_id, res.method, res.score) == ("00126380", "EXACT", 1.0)


def test_exact_directory_unlisted(resolver):
    res = resolver.resolve(org("충주보라매㈜"))
    assert (res.entity_id, res.method) == ("01000001", "EXACT")


# ---------------------------------------------------------------- 동명이인(동명 법인)
def test_homonym_ambiguous_goes_unresolved_with_candidates(resolver):
    res = resolver.resolve(org("대원"))
    assert res.method == "UNRESOLVED" and res.detail == "ambiguous"
    assert res.entity_id == make_unresolved_id("대원")
    assert [c[0] for c in res.candidates] == ["01000002", "01000003"]


def test_homonym_listed_tiebreak(resolver):
    # 신·구 삼성물산(KOSPI / E) -> 상장 1개로 결정
    res = resolver.resolve(org("삼성물산㈜"))
    assert (res.entity_id, res.method, res.detail) == ("00149655", "EXACT", "tiebreak_listed")


def test_homonym_form_tiebreak(resolver):
    assert resolver.resolve(org("송도랜드마크시티(유)")).entity_id == "01000004"
    assert resolver.resolve(org("송도랜드마크시티㈜")).entity_id == "01000005"
    assert resolver.resolve(org("송도랜드마크시티")).method == "UNRESOLVED"     # 형태 표기 없으면 모호


# ---------------------------------------------------------------- (3) ALIAS
def test_alias_from_entity_aliases(master):
    r = Resolver(master)
    res = r.resolve(org("NAVER"))
    assert res.entity_id == "00266961" and res.method in ("EXACT", "ALIAS") and res.foreign_like


def test_variant_spelling_is_alias(resolver):
    res = resolver.resolve(org("엘지화학"))
    assert (res.entity_id, res.method, res.detail) == ("00356361", "ALIAS", "variant")


def test_old_name_is_alias(resolver):
    res = resolver.resolve(org("(주)피엠씨텍(現 포스코MC머티리얼즈)"))
    assert (res.entity_id, res.method, res.detail) == ("01000012", "ALIAS", "old_name,variant")


def test_no_listed_variant_promotion_without_override(resolver):
    # D-95(b): 보정 행이 없으면 "씨제이(주)"는 이름표 "씨제이"(EXACT)로 해소된다. variant_listed_over_directory 는 없다.
    res = resolver.resolve(org("씨제이(주)"))
    assert (res.entity_id, res.method) == (res.entity_id, "EXACT")
    assert res.entity_id != "00148540" and "variant_listed_over_directory" not in res.detail


def test_filer_scoped_override_resolves_to_cj(tmp_path, master, directory):
    f = tmp_path / "alias_overrides.csv"
    f.write_text("name_raw,entity_id,filer_id,note\n씨제이(주),00148540,00303873,D-95 테스트 사유 문장\n",
                 encoding="utf-8-sig")
    r = Resolver(master, f, directory=directory)
    hit = r.resolve(org("씨제이(주)"), "00303873")
    assert (hit.entity_id, hit.method, hit.detail) == ("00148540", "ALIAS", "override_filer")
    other = r.resolve(org("씨제이(주)"), "00000001")
    assert other.entity_id != "00148540" and other.method == "EXACT"


def test_preferred_ticker_name(resolver):
    res = resolver.resolve(org("삼성전자우"))
    assert res.entity_id == "00126380" and res.method == "ALIAS" and res.share_class_hint == "PREFERRED"


# ---------------------------------------------------------------- PERSON
def test_person_hint_creates_per_id_without_matching(resolver):
    res = resolver.resolve(EntityRef(corp_code=None, name_raw="이 재 용", kind_hint="PERSON"),
                           context_corp_code="00126380")
    assert res.method == "PERSON" and res.kind == "PERSON"
    assert res.entity_id == make_person_id("00126380", "이재용")


def test_person_same_name_other_company_is_other_person(resolver):
    a = resolver.resolve(EntityRef(corp_code=None, name_raw="김철수", kind_hint="PERSON"), "00000001")
    b = resolver.resolve(EntityRef(corp_code=None, name_raw="김철수", kind_hint="PERSON"), "00000002")
    assert a.entity_id != b.entity_id


def test_person_hint_weak_master_match_wins(resolver):
    # T-16: 삼성전자·기아 같은 법인 주주가 PERSON 힌트를 받는다 -> 마스터 완전 일치 우선
    assert resolver.resolve(EntityRef(corp_code=None, name_raw="기아", kind_hint="PERSON"), "x").entity_id == "00106641"
    res = resolver.resolve(EntityRef(corp_code=None, name_raw="삼성전자", kind_hint="PERSON"), "x")
    assert res.method == "EXACT" and res.detail.startswith("person_hint_master")


def test_person_hint_does_not_match_directory(resolver):
    res = resolver.resolve(EntityRef(corp_code=None, name_raw="파스토", kind_hint="PERSON"), "00000001")
    assert res.method == "PERSON"


# ---------------------------------------------------------------- 해외
def test_foreign_name_not_attempted(resolver):
    res = resolver.resolve(org("Samsung Electronics America, Inc."))
    assert res.method == "UNRESOLVED" and res.detail == "foreign" and res.foreign_like
    assert res.entity_id == make_unresolved_id("Samsung Electronics America, Inc")


def test_latin_only_master_exact_but_no_transliteration(resolver):
    assert resolver.resolve(org("D-ID")).method == "UNRESOLVED"        # (주)디아이디로 읽지 않는다
    assert resolver.resolve(org("SEHK")).detail == "latin_only"


# ---------------------------------------------------------------- (4) FUZZY
def test_fuzzy_typo_accepted_with_score_below_one(resolver_all):
    res = resolver_all.resolve(org("㈜코크랩서면위탁관리부동산투자회사"))
    assert res.method == "FUZZY" and res.entity_id == "01000007"
    assert 0.9 <= res.score < 1.0 and res.candidates[0][0] == "01000007"


def test_fuzzy_digit_guard(resolver_all):
    res = resolver_all.resolve(org("에스티엘제18호 사모투자합자회사"))
    assert res.method == "UNRESOLVED" and res.detail == "fuzzy_digits"


def test_fuzzy_prefix_guard():
    r = Resolver([], directory=[], fuzzy=FuzzyParams(threshold=0.8))
    r2 = Resolver([], directory=[__import__("kgraph.common.models", fromlist=["Entity"]).Entity(
        entity_id="01000009", kind="ORG", name_ko="피에이디개발산업", market="UNLISTED")],
        fuzzy=FuzzyParams(threshold=0.8, pool="all"))
    assert r.resolve(org("에이디개발산업")).method == "UNRESOLVED"
    res = r2.resolve(org("에이디개발산업"))      # 유사도 0.875 >= 0.8 이지만 앞 글자가 달라 거부
    assert res.method == "UNRESOLVED" and res.detail == "fuzzy_prefix"


def test_fuzzy_gap_guard(mk):
    d = [mk.ent("01", "가나다라마바사아자차카", market="UNLISTED"), mk.ent("02", "가나다라마바사아자차타", market="UNLISTED")]
    res = Resolver([], directory=d, fuzzy=FuzzyParams(pool="all")).resolve(org("가나다라마바사아자차파"))
    assert res.method == "UNRESOLVED" and res.detail == "fuzzy_gap"


def test_edit_similarity():
    assert edit_similarity("abc", "abc") == 1.0
    assert edit_similarity("코크랩", "코크렙") == pytest.approx(2 / 3)


# ---------------------------------------------------------------- (5) UNRESOLVED
def test_unresolved_uses_ids_function(resolver):
    res = resolver.resolve(org("없는회사이름(주1)"))
    assert res.method == "UNRESOLVED" and res.score == 0.0
    assert res.entity_id == make_unresolved_id("없는회사이름")


# ---------------------------------------------------------------- 보정 파일
def test_alias_overrides(tmp_path, master, directory):
    f = tmp_path / "alias_overrides.csv"
    f.write_text("name_raw,entity_id,filer_id,note\n"
                 "KT&G,00244455,,\n"
                 "대원,01000003,00164742,현대차 보고서의 대원\n"
                 "충주보라매,UNRESOLVED,,오매칭 차단\n"
                 "# 주석,00000000,,\n", encoding="utf-8-sig")
    r = Resolver(master, f, directory=directory)
    assert r.resolve(org("KT&G")).entity_id == "00244455"
    assert r.resolve(org("KT&G")).detail == "override"
    assert r.resolve(org("대원(주1)"), "00164742").entity_id == "01000003"
    assert r.resolve(org("대원"), "00000001").method == "UNRESOLVED"           # 범위 밖 제출회사
    assert r.resolve(org("충주보라매")).detail == "override_unresolved"
    assert r.version.startswith(f"{RESOLVER_VERSION}+ov.") and "none" not in r.version


def test_alias_overrides_rejects_unknown_id(tmp_path, master):
    f = tmp_path / "a.csv"
    f.write_text("name_raw,entity_id\nX,12345678\n", encoding="utf-8")
    with pytest.raises(ValueError, match="알 수 없는 entity_id"):
        Resolver(master, f)


def test_resolution_is_deterministic_and_cached(master, directory):
    a = Resolver(master, directory=directory).resolve(org("대원"))
    b = Resolver(list(reversed(master)), directory=list(reversed(directory))).resolve(org("대원"))
    assert a == b
