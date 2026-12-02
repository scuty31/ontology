"""F-08 resolve_relations·합산(D-68) 테스트.

AC: FUZZY confidence 반영, relation_id 중복 0(합산 후) / 합산 후 중복이면 오류·행 리포트, valid_to 미기입,
make_relation_id 사용. T-17 지정 케이스: 반복 지분율, 행별 지분율, None 혼재, 최대주주 API 동명 2행,
각주 꼬리표만 다른 이름, 자기 루프 제거.
"""
from __future__ import annotations

import pytest

from kgraph.common.ids import make_relation_id, make_unresolved_id
from kgraph.resolve import DuplicateRelationError, MergeRule, ResolveLog, Resolver, resolve_relations
from kgraph.resolve.relations import merge_duplicate_relations


@pytest.fixture
def resolver(master, directory) -> Resolver:
    return Resolver(master, None, directory=directory)


def test_relation_ids_from_ids_function_and_no_valid_to(resolver, mk):
    rr = mk.inv("00164742", "현대자동차", "충주보라매㈜(주1)", ratio=10.0, shares=100)
    rels, ents, evs = resolve_relations([rr], resolver)
    (r,) = rels
    assert r.src_id == "00164742" and r.dst_id == "01000001"
    assert r.relation_id == make_relation_id("HOLDS_SHARES", "00164742", "01000001", rr.basis_date, None,
                                             rr.evidence.evidence_id)
    assert r.valid_to is None and r.method == "STRUCTURED_API" and r.confidence == 1.0
    assert r.evidence_ids == [rr.evidence.evidence_id]
    assert [e.entity_id for e in ents] == ["01000001"]          # 이름표 법인은 신규 엔터티로 나간다
    assert [e.evidence_id for e in evs] == [rr.evidence.evidence_id]


def test_share_class_feeds_relation_id(resolver, mk):
    a = mk.maj("00126380", "삼성전자", "홍길동", share_class="COMMON", ratio=1.0)
    b = mk.maj("00126380", "삼성전자", "홍길동", share_class="PREFERRED", ratio=2.0)
    rels, _, _ = resolve_relations([a, b], resolver)
    assert len(rels) == 2 and rels[0].relation_id != rels[1].relation_id     # 보통·우선 2행 유지


def test_fuzzy_confidence(master, directory, mk):
    from kgraph.resolve.resolver import FuzzyParams
    resolver = Resolver(master, None, directory=directory, fuzzy=FuzzyParams(pool="all"))   # 이름표 FUZZY는 옵션
    rr = mk.inv("00164742", "현대자동차", "㈜코크랩서면위탁관리부동산투자회사")
    (r,), _, _ = resolve_relations([rr], resolver)
    assert r.method == "STRUCTURED_API" and 0.9 <= r.confidence < 1.0


def test_both_endpoints_fuzzy_takes_min(mk):
    from kgraph.resolve.relations import _confidence
    from kgraph.resolve.resolver import Resolution
    a = Resolution(entity_id="a", method="FUZZY", score=0.95, candidates=[])
    b = Resolution(entity_id="b", method="FUZZY", score=0.91, candidates=[])
    c = Resolution(entity_id="c", method="EXACT", score=1.0, candidates=[])
    assert _confidence(a, b) == 0.91 and _confidence(a, c) == 0.95 and _confidence(c, c) == 1.0


def test_new_entities_unr_and_per(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "없는회사(주1)"), mk.inv("00164742", "현대자동차", "없는회사㈜(*2)"),
            mk.maj("00164742", "현대자동차", "정 의 선")]
    rels, ents, _ = resolve_relations(rows, resolver)
    by_id = {e.entity_id: e for e in ents}
    unr = by_id[make_unresolved_id("없는회사")]       # "(주)" 유무·각주가 달라도 같은 UNR: (ids 정규화)
    assert len(rels) == 2 and rels[0].dst_id == unr.entity_id
    assert unr.kind == "ORG" and not unr.is_resolved and unr.aliases       # 원문 변형을 별칭으로
    per = next(e for e in ents if e.entity_id.startswith("PER:"))
    assert per.kind == "PERSON" and per.name_ko == "정의선" and not per.is_resolved
    assert not any(e.entity_id == "00164742" for e in ents)                 # 마스터는 다시 내보내지 않음


def test_refine_hint_for_footnoted_person(resolver, mk):
    rr = mk.maj("00126380", "삼성전자", "김현모 (주1)", hint=None)
    (r,), ents, _ = resolve_relations([rr], resolver)
    assert r.src_id.startswith("PER:") and ents[0].name_ko == "김현모"


def test_self_loop_dropped_and_logged(resolver, mk):
    log = ResolveLog()
    rr = mk.maj("00126380", "삼성전자", "삼성전자(주)", hint="ORG")
    ok = mk.maj("00126380", "삼성전자", "홍길동")
    rels, ents, _ = resolve_relations([rr, ok], resolver, log=log)
    assert len(rels) == 1 and log.self_loops == 1 and log.relation_count == 2
    assert log.self_loop_rows[0]["entity_id"] == "00126380"


# ---------------------------------------------------------------- D-68 합산 (T-17 지정 케이스)
def test_merge_repeated_ratio_investment(resolver, mk):
    """반복 지분율: 강릉엘앤디 일반투자 109,000 + 경영참여 891,000, 지분율 둘 다 50.0 -> 50.0"""
    rows = [mk.inv("00164742", "현대자동차", "충주보라매㈜", ratio=50.0, shares=109000, book=10, purpose="일반투자"),
            mk.inv("00164742", "현대자동차", "충주보라매㈜", ratio=50.0, shares=891000, book=90, purpose="경영참여")]
    log = ResolveLog()
    (r,), _, _ = resolve_relations(rows, resolver, log=log)
    assert r.props["share_ratio"] == 50.0 and r.props["shares"] == 1_000_000 and r.props["book_value_krw"] == 100
    assert r.props["acquisition_purpose"] == "일반투자 / 경영참여" and r.props["source_row_count"] == 2
    assert len(log.merge_groups) == 1


def test_merge_per_row_ratio_investment(resolver, mk):
    """행별 지분율: 모프인터렉티브 2.7% + 10.7% -> 13.4"""
    rows = [mk.inv("00164742", "현대자동차", "충주보라매", ratio=2.7, shares=300),
            mk.inv("00164742", "현대자동차", "충주보라매", ratio=10.7, shares=1200)]
    (r,), _, _ = resolve_relations(rows, resolver)
    assert r.props["share_ratio"] == pytest.approx(13.4) and r.props["shares"] == 1500


def test_merge_none_mixed(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "충주보라매", ratio=None, shares=None, book=5, purpose=None),
            mk.inv("00164742", "현대자동차", "충주보라매", ratio=3.0, shares=7, book=None, purpose="단순투자"),
            mk.inv("00164742", "현대자동차", "충주보라매", ratio=None, shares=None, book=None, purpose=None)]
    (r,), _, _ = resolve_relations(rows, resolver)
    assert r.props == {"share_ratio": 3.0, "shares": 7, "book_value_krw": 5, "acquisition_purpose": "단순투자",
                       "source_row_count": 3}
    all_none = [mk.inv("00164742", "현대자동차", "충주보라매"), mk.inv("00164742", "현대자동차", "충주보라매")]
    (r2,), _, _ = resolve_relations(all_none, resolver)
    assert r2.props["share_ratio"] is None and r2.props["shares"] is None and r2.props["book_value_krw"] is None


def test_merge_same_name_two_rows_major_shareholder(resolver, mk):
    """최대주주 API 동명 2행(삼성생명보험㈜ + (특별계정)): 지분율 합, LARGEST 우선, relate 원문 연결"""
    master_extra = [mk.ent("00126256", "삼성생명보험(주)", aliases=["삼성생명"])]
    r = Resolver(master_extra, directory=[])
    rows = [mk.maj("00126380", "삼성전자", "삼성생명보험㈜", hint="ORG", ratio=8.51, shares=100,
                   role="LARGEST_SHAREHOLDER", relate="최대주주"),
            mk.maj("00126380", "삼성전자", "삼성생명보험㈜\n(특별계정)", hint="ORG", ratio=0.17, shares=2,
                   role="RELATED_PARTY", relate="특수관계인")]
    (rel,), _, _ = resolve_relations(rows, r)
    assert rel.src_id == "00126256"
    assert rel.props["share_ratio"] == pytest.approx(8.68) and rel.props["shares"] == 102
    assert rel.props["holder_role"] == "LARGEST_SHAREHOLDER"
    assert rel.props["holder_relation_raw"] == "최대주주 / 특수관계인"
    assert rel.props["share_class"] == "COMMON" and rel.props["source_row_count"] == 2


def test_merge_major_shareholder_equal_ratios_are_summed(resolver, mk):
    rows = [mk.maj("00126380", "삼성전자", "홍길동", ratio=0.01, shares=10),
            mk.maj("00126380", "삼성전자", "홍길동", ratio=0.01, shares=12)]
    (rel,), _, _ = resolve_relations(rows, resolver)
    assert rel.props["share_ratio"] == pytest.approx(0.02)                # hyslr: 같아도 합


def test_merge_footnote_only_difference(resolver, mk):
    """각주 꼬리표만 다른 이름은 같은 엔터티 -> 같은 relation_id -> 합산"""
    rows = [mk.inv("00164742", "현대자동차", "없는회사㈜(*1)", ratio=10.0, shares=1),
            mk.inv("00164742", "현대자동차", "없는회사㈜(주3)", ratio=10.0, shares=2)]
    (r,), ents, _ = resolve_relations(rows, resolver)
    assert r.dst_id == make_unresolved_id("없는회사(주)") and r.props["shares"] == 3
    assert r.props["share_ratio"] == 10.0


def test_merge_ratio_cap_logged_major_shareholder(resolver, mk):
    """hyslr: 합>100이면 100으로 자른다(D-79에서도 유지)."""
    rows = [mk.maj("00126380", "삼성전자", "홍길동", ratio=74.6, shares=1),
            mk.maj("00126380", "삼성전자", "홍길동", ratio=56.76, shares=2)]
    log = ResolveLog()
    (r,), _, _ = resolve_relations(rows, resolver, log=log)
    assert r.props["share_ratio"] == 100.0 and log.anomalies[0]["type"] == "share_ratio_capped"


def test_merge_keeps_min_confidence_and_single_rows_untouched(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "충주보라매", ratio=1.0), mk.inv("00164742", "현대자동차", "대원㈜")]
    rels, _, _ = resolve_relations(rows, resolver)
    assert all("source_row_count" not in r.props for r in rels)
    from kgraph.common.models import Relation
    base = rels[0]
    other = base.model_copy(update={"confidence": 0.91})
    (m,) = merge_duplicate_relations([base, other])
    assert isinstance(m, Relation) and m.confidence == 0.91 and m.props["source_row_count"] == 2


def test_merge_rule_is_configurable(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "충주보라매", ratio=2.0, purpose="A"),
            mk.inv("00164742", "현대자동차", "충주보라매", ratio=3.0, purpose="B")]
    rule = MergeRule(ratio_mode_by_endpoint=(("otrCprInvstmntSttus", "max"),), text_join="|", count_key=None)
    (r,), _, _ = resolve_relations(rows, resolver, merge=rule)
    assert r.props == {"share_ratio": 3.0, "shares": None, "book_value_krw": None, "acquisition_purpose": "A|B"}


def test_duplicate_without_merge_raises_with_rows(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "충주보라매", ratio=1.0), mk.inv("00164742", "현대자동차", "충주보라매㈜",
                                                                   ratio=2.0)]
    with pytest.raises(DuplicateRelationError) as ei:
        resolve_relations(rows, resolver, merge=None)
    out = ei.value.rows()
    assert len(out) == 2 and {o["dst_name_raw"] for o in out} == {"충주보라매", "충주보라매㈜"}
    assert out[0]["relation_id"] == out[1]["relation_id"]


def test_no_duplicate_ids_after_merge(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", n, ratio=1.0) for n in
            ["충주보라매", "충주보라매(주1)", "삼성전자", "삼성전자우", "없는회사", "없는회사(*)"]]
    rels, _, _ = resolve_relations(rows, resolver)
    ids = [r.relation_id for r in rels]
    assert len(ids) == len(set(ids))


def test_share_class_from_name_option(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "충주보라매 보통주", ratio=45.0),
            mk.inv("00164742", "현대자동차", "충주보라매 우선주", ratio=21.14)]
    merged, _, _ = resolve_relations(rows, resolver, share_class_from_name=False)   # 끄면: share_class 없음 -> 합산
    assert len(merged) == 1 and merged[0].props["share_ratio"] == pytest.approx(66.14)
    split, _, _ = resolve_relations(rows, resolver)                        # 기본 켬(D-75)
    assert [r.props["share_class"] for r in split] == ["COMMON", "PREFERRED"]
    assert split[0].relation_id != split[1].relation_id
