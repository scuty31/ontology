"""T-20a: F-08 보완(D-75~D-79, D-84) 테스트. 실데이터·네트워크 미사용 — 사례는 T-18 원문을 줄인 픽스처.

D-75 share_class_from_name 기본 켬 / D-76 FUZZY pool 기본 master·이름표는 EXACT·ALIAS만·tie-break·candidate_source /
D-77 UNR 정리명 / D-78 동명이인 개인 분리 / D-79 otr 합>100 최댓값·완전 중복 1회 / names 각주 꼬리표·(우1,2) /
SC-03 시트 candidate_source 층화.
"""
from __future__ import annotations

import pytest

from kgraph.common.ids import make_person_id, make_unresolved_id
from kgraph.ingest.dart.ownership import EntityRef
from kgraph.resolve import ResolveLog, Resolver, resolve_relations
from kgraph.resolve import sc03
from kgraph.resolve.__main__ import build_parser
from kgraph.resolve.names import clean_name
from kgraph.resolve.report import REPORT_COLUMNS, report_rows, summarize
from kgraph.resolve.resolver import FuzzyParams

DOOSAN = "00159616"      # 두산에너빌리티(픽스처용 코드)
KAKAO = "00258801"
KOLON = "00105271"


def org(name: str) -> EntityRef:
    return EntityRef(corp_code=None, name_raw=name, kind_hint="ORG")


@pytest.fixture
def resolver(master, directory) -> Resolver:
    return Resolver(master, None, directory=directory)


# ---------------------------------------------------------------- D-75
def test_share_class_from_name_default_on_lotte_two_relations(mk):
    """롯데칠성음료 보통주 45 / 우선주 21.14 -> 기본값으로 보통·우선 2관계(합산 66.14 아님)."""
    r = Resolver([mk.ent("00125150", "롯데칠성음료(주)")], directory=[])
    rows = [mk.inv("00120526", "롯데지주", "롯데칠성음료 보통주", ratio=45.0, shares=4_000_000),
            mk.inv("00120526", "롯데지주", "롯데칠성음료 우선주", ratio=21.14, shares=50_000)]
    rels, _, _ = resolve_relations(rows, r)
    assert [x.dst_id for x in rels] == ["00125150", "00125150"]
    assert [x.props["share_class"] for x in rels] == ["COMMON", "PREFERRED"]
    assert [x.props["share_ratio"] for x in rels] == [45.0, 21.14]
    assert rels[0].relation_id != rels[1].relation_id


def test_share_class_none_when_no_marker(resolver, mk):
    (rel,), _, _ = resolve_relations([mk.inv("00164742", "현대자동차", "충주보라매㈜", ratio=1.0)], resolver)
    assert rel.props.get("share_class") is None


def test_cli_defaults_and_off_switches():
    p = build_parser()
    a = p.parse_args(["--in", "x", "--out", "y"])
    assert a.share_class_from_name is True and a.fuzzy_pool == "master" and a.no_directory is False
    b = p.parse_args(["--in", "x", "--out", "y", "--no-share-class-from-name", "--no-directory"])
    assert b.share_class_from_name is False and b.no_directory is True


# ---------------------------------------------------------------- D-76
def test_fuzzy_pool_default_master_excludes_directory(resolver):
    assert FuzzyParams().pool == "master"
    res = resolver.resolve(org("㈜코크랩서면위탁관리부동산투자회사"))      # 이름표 "코크렙…"과 오타 1자
    assert res.method == "UNRESOLVED" and res.candidate_source is None
    assert all(not i.startswith("01") for i, _ in res.candidates)          # 이름표 후보가 유사도 후보로 안 나옴


def test_fuzzy_result_is_always_master(mk):
    master = [mk.ent("00000101", "코크렙서면위탁관리부동산투자회사(주)", market="KOSPI")]
    directory = [mk.ent("01000107", "코크렙서면위탁관리부동산투자회사", market="UNLISTED")]
    r = Resolver(master, directory=directory)
    res = r.resolve(org("㈜코크랩서면위탁관리부동산투자회사"))
    assert res.method == "FUZZY" and res.entity_id == "00000101" and res.candidate_source == "MASTER"


def test_directory_exact_and_alias_with_source(resolver):
    a = resolver.resolve(org("충주보라매㈜(주1)"))
    assert a.method == "EXACT" and a.entity_id == "01000001" and a.candidate_source == "DIRECTORY"
    b = resolver.resolve(org("와이디엘제3차"))                       # 변형 키(제삼차) 완전 일치 = ALIAS
    assert b.method == "ALIAS" and b.entity_id == "01000010" and b.candidate_source == "DIRECTORY"
    c = resolver.resolve(org("삼성전자"))
    assert c.candidate_source == "MASTER"
    assert resolver.resolve(org("없는회사")).candidate_source is None
    p = resolver.resolve(EntityRef(corp_code=None, name_raw="홍길동", kind_hint="PERSON"), "00126380")
    assert p.method == "PERSON" and p.candidate_source is None


def test_tiebreak_order_form_then_listed_then_unr(mk):
    d = [mk.ent("01000201", "대원유한회사", market="UNLISTED"), mk.ent("01000202", "대원", market="UNLISTED"),
         mk.ent("01000203", "대원", market="UNLISTED")]
    r = Resolver([], directory=d)
    a = r.resolve(org("대원(유)"))                                      # 법인 형태 일치 1개
    assert a.entity_id == "01000201" and "tiebreak_form" in a.detail
    b = r.resolve(org("대원"))                                          # 형태 표기 없음, 상장 0 -> 모호 UNR
    assert b.method == "UNRESOLVED" and "ambiguous" in b.detail and len(b.candidates) == 3
    r2 = Resolver([mk.ent("00000202", "대원(주)", market="KOSDAQ")], directory=d)
    c = r2.resolve(org("대원(주)"))                                     # STOCK 3개 -> 상장사 1개
    assert c.entity_id == "00000202" and "tiebreak_listed" in c.detail and c.candidate_source == "MASTER"


def test_latin_only_name_not_resolved_by_directory(mk):
    r = Resolver([], directory=[mk.ent("01000301", "SESK", market="UNLISTED")])
    res = r.resolve(org("SESK"))
    assert res.method == "UNRESOLVED" and res.detail == "latin_only" and res.candidate_source is None


def test_new_entities_never_master(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "충주보라매"), mk.inv("00164742", "현대자동차", "삼성전자"),
            mk.inv("00164742", "현대자동차", "없는회사")]
    _, ents, _ = resolve_relations(rows, resolver)
    ids = {e.entity_id for e in ents}
    assert "00126380" not in ids and "01000001" in ids and make_unresolved_id("없는회사") in ids


def test_report_has_candidate_source_and_rates_by_source(resolver, mk):
    log = ResolveLog()
    rows = [mk.inv("00164742", "현대자동차", "충주보라매"), mk.inv("00164742", "현대자동차", "삼성전자"),
            mk.inv("00164742", "현대자동차", "없는회사")]
    resolve_relations(rows, resolver, log=log)
    out = report_rows(log, resolver)
    assert "candidate_source" in REPORT_COLUMNS
    dst = {r["name_raw"]: r["candidate_source"] for r in out if r["role"] == "dst"}
    assert dst == {"충주보라매": "DIRECTORY", "삼성전자": "MASTER", "없는회사": ""}
    s = summarize(out)["otrCprInvstmntSttus/dst"]
    assert s["resolved_by_source_edges"] == {"DIRECTORY": 1, "MASTER": 1}
    assert s["resolution_rate_by_source_edges"] == {"DIRECTORY": round(1 / 3, 4), "MASTER": round(1 / 3, 4)}


# ---------------------------------------------------------------- D-77
def test_unr_id_is_clean_name_footnote_variants_merge(resolver, mk):
    rows = [mk.inv("00164742", "현대자동차", "경포올림픽카운티(주) (주1)", ratio=10.0, shares=1),
            mk.inv("00164742", "현대자동차", "경포올림픽카운티㈜(주2)", ratio=10.0, shares=2)]
    (rel,), ents, _ = resolve_relations(rows, resolver)
    uid = make_unresolved_id(clean_name("경포올림픽카운티(주) (주1)").main)
    assert rel.dst_id == uid == make_unresolved_id("경포올림픽카운티(주)")
    (e,) = [x for x in ents if x.entity_id == uid]
    assert e.name_ko == "경포올림픽카운티(주)" and rel.props["shares"] == 3


# ---------------------------------------------------------------- D-78
def test_person_split_doosan_park_sanghyun(resolver, mk):
    """두산에너빌리티 박상현: 특수관계인 131주 / 등기임원 17,270주 -> 2명."""
    log = ResolveLog()
    rows = [mk.maj(DOOSAN, "두산에너빌리티", "박상현", relate="특수관계인", shares=131, ratio=0.0),
            mk.maj(DOOSAN, "두산에너빌리티", "박상현", relate="등기 임원", shares=17270, ratio=0.0)]
    rels, ents, _ = resolve_relations(rows, resolver, log=log)
    assert len(rels) == 2
    assert {r.src_id for r in rels} == {make_person_id(DOOSAN, "박상현#특수관계인|"),
                                        make_person_id(DOOSAN, "박상현#등기임원|")}
    assert make_person_id(DOOSAN, "박상현") not in {r.src_id for r in rels}
    pers = [e for e in ents if e.kind == "PERSON"]
    assert len(pers) == 2 and {e.name_ko for e in pers} == {"박상현"}           # 표시명은 구분자 없음
    (g,) = log.person_groups
    assert g["decision"] == "split" and g["rows"] == 2
    report = report_rows(log, resolver)
    assert len([r for r in report if r["role"] == "src"]) == 2                   # 리포트에도 2행
    assert all("person_split" in r["detail"] for r in report if r["role"] == "src")


def test_person_split_kakao_footnotes(resolver, mk):
    """카카오 최용석 (주1)/(주2): 같은 relate, 각주만 다름 -> 2명."""
    rows = [mk.maj(KAKAO, "카카오", "최용석 (주1)", hint=None, relate="계열회사임원", shares=0),
            mk.maj(KAKAO, "카카오", "최용석(주2)", hint=None, relate="계열회사 임원", shares=9296)]
    rels, ents, _ = resolve_relations(rows, resolver)
    assert {r.src_id for r in rels} == {make_person_id(KAKAO, "최용석#계열회사임원|(주1)"),
                                        make_person_id(KAKAO, "최용석#계열회사임원|(주2)")}
    assert {e.name_ko for e in ents if e.kind == "PERSON"} == {"최용석"}


def test_person_indistinct_kolon_kim_merged(resolver, mk):
    """코오롱글로벌 김종하 계열사임원 2행(같은 표기) -> 1명, 같은 종류 합산 + '구분 불가' 기록."""
    log = ResolveLog()
    rows = [mk.maj(KOLON, "코오롱글로벌", "김종하", relate="계열사임원", shares=100, ratio=0.01),
            mk.maj(KOLON, "코오롱글로벌", "김종하", relate="계열사임원", shares=50, ratio=0.0)]
    (rel,), _, _ = resolve_relations(rows, resolver, log=log)
    assert rel.src_id == make_person_id(KOLON, "김종하")
    assert rel.props["shares"] == 150 and rel.props["source_row_count"] == 2
    assert log.person_groups[0]["decision"] == "same_person_indistinct"


def test_person_same_combo_two_classes_one_person(resolver, mk):
    """두산 박상현(친인척, 보통주식 + 종류주식) -> 1명, 종류별 2관계."""
    log = ResolveLog()
    rows = [mk.maj(DOOSAN, "두산", "박상현", relate="친인척", share_class="COMMON", shares=10),
            mk.maj(DOOSAN, "두산", "박상현", relate="친인척", share_class="OTHER", shares=5)]
    rels, _, _ = resolve_relations(rows, resolver, log=log)
    assert len(rels) == 2 and {r.src_id for r in rels} == {make_person_id(DOOSAN, "박상현")}
    assert log.person_groups[0]["decision"] == "same_person"


def test_person_split_only_within_same_report(resolver, mk):
    rows = [mk.maj(DOOSAN, "두산에너빌리티", "박상현", relate="특수관계인", rcept_no="20260318000010"),
            mk.maj(DOOSAN, "두산에너빌리티", "박상현", relate="등기임원", rcept_no="20260318000011")]
    rels, _, _ = resolve_relations(rows, resolver)
    assert {r.src_id for r in rels} == {make_person_id(DOOSAN, "박상현")}      # 보고서가 다르면 기본 이름키


def test_person_split_can_be_turned_off(resolver, mk):
    rows = [mk.maj(DOOSAN, "두산에너빌리티", "박상현", relate="특수관계인", shares=1),
            mk.maj(DOOSAN, "두산에너빌리티", "박상현", relate="등기임원", shares=2)]
    (rel,), _, _ = resolve_relations(rows, resolver, split_persons=False)
    assert rel.props["shares"] == 3


# ---------------------------------------------------------------- D-79
def test_otr_over_100_takes_max_paradise(resolver, mk):
    log = ResolveLog()
    rows = [mk.inv("00139834", "파라다이스", "파라다이스호텔부산", ratio=69.52, shares=1),
            mk.inv("00139834", "파라다이스", "파라다이스호텔부산", ratio=100.0, shares=2)]
    (rel,), _, _ = resolve_relations(rows, resolver, log=log)
    assert rel.props["share_ratio"] == 100.0 and rel.props["shares"] == 3
    (a,) = log.anomalies
    assert a["type"] == "share_ratio_over_cap_max" and a["share_ratio_out"] == 100.0


def test_otr_over_100_takes_max_bookpal(resolver, mk):
    rows = [mk.inv("00000001", "제출사", "북팔", ratio=93.92), mk.inv("00000001", "제출사", "북팔", ratio=71.43)]
    (rel,), _, _ = resolve_relations(rows, resolver)
    assert rel.props["share_ratio"] == 93.92


def test_otr_sum_below_100_still_summed(resolver, mk):
    rows = [mk.inv("00000001", "제출사", "북팔", ratio=40.0), mk.inv("00000001", "제출사", "북팔", ratio=30.0)]
    (rel,), _, _ = resolve_relations(rows, resolver)
    assert rel.props["share_ratio"] == 70.0


def test_exact_duplicate_row_counted_once_kang(resolver, mk):
    """FY2022 코나솔 강윤근 본인 1,432,668주 2행(완전 동일) -> 1회만, source_row_count 없음."""
    row = mk.maj("00666329", "코나솔", "강윤근", ratio=24.6, shares=1_432_668, role="LARGEST_SHAREHOLDER",
                 relate="본인")
    log = ResolveLog()
    (rel,), _, _ = resolve_relations([row, row.model_copy(deep=True)], resolver, log=log)
    assert rel.props["shares"] == 1_432_668 and rel.props["share_ratio"] == 24.6
    assert "source_row_count" not in rel.props
    assert len(log.exact_duplicate_rows) == 1 and log.exact_duplicate_rows[0]["first_seq"] == 0
    assert log.relation_count == 2 and not log.merge_groups
    (rel2,), _, _ = resolve_relations([row, row], resolver, drop_exact_duplicates=False)
    assert rel2.props["shares"] == 2 * 1_432_668                                # 끄면 기존 합산


# ---------------------------------------------------------------- names
def test_footnote_tag_only_footnotes():
    assert clean_name("최용석 (주1)").footnote_tag == "(주1)"
    assert clean_name("김현모*1").footnote_tag == "*1"
    assert clean_name("홍길동(비상장)(보통주)").footnote_tag == ""            # 상태·종류는 제외
    cn = clean_name("솔루스첨단소재(우1,2)(주6)(주7)")
    assert cn.main == "솔루스첨단소재" and cn.share_class_hint == "PREFERRED"   # (우1,2) = 상장 우선주 표기
    assert cn.footnote_tag == "(주6)(주7)"


# ---------------------------------------------------------------- SC-03
def _rows(n_master: int, n_dir: int, n_unr: int) -> list[dict]:
    out = []
    for i, src in enumerate(["MASTER"] * n_master + ["DIRECTORY"] * n_dir + [""] * n_unr):
        out.append({"role": "dst", "endpoint": "otrCprInvstmntSttus", "filer_id": f"{i % 5:08d}",
                    "filer_name": "제출사", "name_raw": f"회사{i}", "name_clean": f"회사{i}", "kind_hint": "ORG",
                    "entity_id": f"{i:08d}", "entity_name": "", "entity_market": "", "candidate_source": src,
                    "method": "EXACT" if src else "UNRESOLVED", "detail": "", "score": "1", "foreign_like": "N",
                    "candidates": "", "relation_count": "1", "rcept_no": "1", "evidence_url": "u",
                    "resolver_version": "v"})
    return out


def test_sc03_sheet_stratified_by_candidate_source(tmp_path):
    rows, meta = sc03.make_sheet(_rows(170, 330, 500), n=200, seed=3)
    assert meta["population_directory_ratio"] == 0.33
    assert meta["sheet_sources"] == {"MASTER": 34, "DIRECTORY": 66, "": 100}
    assert all(r["sheet_directory_ratio"] == 0.33 and r["population_directory_ratio"] == 0.33 for r in rows)
    assert abs(meta["sheet_directory_ratio"] - meta["population_directory_ratio"]) <= sc03.DIRECTORY_TOLERANCE
    assert "candidate_source" in sc03.SHEET_COLUMNS
    path = sc03.write_sheet(rows, meta, tmp_path, "s")
    assert "candidate_source" in path.read_text(encoding="utf-8-sig").splitlines()[0]


def test_sc03_stratified_rounding(tmp_path):
    rows, meta = sc03.make_sheet(_rows(1, 1, 1), n=2, seed=1)
    assert len(rows) == 2 and sum(meta["sheet_sources"].values()) == 2
