"""F-08 정규화 단위 테스트 (AC: 정규화 케이스). 실데이터 표본(T-16)에서 본 변형을 그대로 쓴다."""
from __future__ import annotations

import pytest

from kgraph.common.ids import make_unresolved_id, normalize_corp_name
from kgraph.resolve.names import (
    clean_name,
    foreign_like,
    match_key,
    name_form,
    person_like,
    person_name,
    variant_key,
)


@pytest.mark.parametrize("raw,main", [
    ("원주에너지㈜(*21)", "원주에너지(주)"),
    ("㈜파파모빌리티(주8)", "(주)파파모빌리티"),
    ("티아이부산피에프브이(주1,5)", "티아이부산피에프브이"),
    ("솔루스첨단소재(우1,2)(주6)(주7)", "솔루스첨단소재"),
    ("롯데컬처웍스(비상장)", "롯데컬처웍스"),
    ("㈜카카오 (상장)", "(주)카카오"),
    ("Celltrion USA, Inc. (*)", "Celltrion USA, Inc"),
    ("(주) 휴레이포지티브", "(주)휴레이포지티브"),
    ("건설공제조합\n(주1)", "건설공제조합"),
    ("최용석 (주1)", "최용석"),
    ("에스에스차저(주)주3)", "에스에스차저(주)"),
    ("하이스테이션 주식회사*", "하이스테이션 주식회사"),
    ("HD Hyundai Asia Holdings PTE.LTD\n(주5)", "HD Hyundai Asia Holdings PTE.LTD"),
])
def test_clean_name_strips_footnotes_and_status(raw, main):
    assert clean_name(raw).main == main


def test_footnote_variants_collapse_to_same_key_and_unr_id():
    variants = ["원주에너지㈜(*21)", "원주에너지㈜", "원주에너지(주)(주3)", " 원주에너지㈜ \n"]
    keys = {match_key(clean_name(v).main) for v in variants}
    ids = {make_unresolved_id(clean_name(v).main) for v in variants}
    assert keys == {"원주에너지"} and len(ids) == 1


def test_descriptive_parenthetical_kept_in_identity_dropped_in_core():
    # 국가·도시 괄호는 서로 다른 법인을 구분한다(T-20 표본: 롯데백화점 선양/청두)
    a = clean_name("Lotte Department Store (Shenyang) Co., Ltd(비상장)(*1)")
    b = clean_name("Lotte Department Store (Chengdu) Co., Ltd(비상장)(*1)(*7)")
    assert a.main != b.main
    assert make_unresolved_id(a.main) != make_unresolved_id(b.main)
    c = clean_name("(주)콜롬보코리아(서울)")
    assert c.main == "(주)콜롬보코리아 (서울)" and c.core == "(주)콜롬보코리아"


@pytest.mark.parametrize("raw,sc,core", [
    ("롯데칠성음료 보통주", "COMMON", "롯데칠성음료"),
    ("롯데칠성음료 우선주", "PREFERRED", "롯데칠성음료"),
    ("에어플러그(보통주)", "COMMON", "에어플러그"),
    ("모프인터렉티브(우선주)", "PREFERRED", "모프인터렉티브"),
    ("지엘옥정피에프브이(제1종종류주)", "OTHER", "지엘옥정피에프브이"),
    ("바른인천가좌피에프브이(3종)", "OTHER", "바른인천가좌피에프브이"),
    ("대구남부순환도로（주）우선주", "PREFERRED", "대구남부순환도로(주)"),
    ("두산퓨얼셀㈜ 우선주2(주1)", "PREFERRED", "두산퓨얼셀(주)"),
    ("한화갤러리아㈜ - 보통주", "COMMON", "한화갤러리아(주)"),
    ("코오롱인더스트리\n우선주 (주1)", "PREFERRED", "코오롱인더스트리"),
    ("아이엠디티(RCPS)", "PREFERRED", "아이엠디티"),
    ("충주보라매", None, "충주보라매"),
])
def test_share_class_hint(raw, sc, core):
    cn = clean_name(raw)
    assert cn.share_class_hint == sc and cn.core == core


@pytest.mark.parametrize("raw,main,old", [
    ("파스토 (구 에프에스에스)", "파스토", ["에프에스에스"]),
    ("아이피엑스 주식회사 (구, 라인프렌즈)", "아이피엑스 주식회사", ["라인프렌즈"]),
    ("서암윤세영재단\n(구.서암학술장학재단)", "서암윤세영재단", ["서암학술장학재단"]),
    ("제주풍력㈜(舊한라풍력㈜)", "제주풍력(주)", ["한라풍력(주)"]),
    ("(주)피엠씨텍(現 포스코MC머티리얼즈)", "(주)피엠씨텍", ["포스코MC머티리얼즈"]),
    ("구미그린워터㈜", "구미그린워터(주)", []),
])
def test_old_names_extracted(raw, main, old):
    cn = clean_name(raw)
    assert cn.main == main and cn.old_names == old


def test_match_key_builds_on_normalize_corp_name_without_changing_it():
    # D-47: ids.normalize_corp_name 은 (유)/(재)를 남기고, F-08 키만 더 벗긴다
    assert normalize_corp_name("송도랜드마크시티(유)") == "송도랜드마크시티(유)"
    assert match_key("송도랜드마크시티(유)") == match_key("송도랜드마크시티유한회사") == "송도랜드마크시티"
    assert match_key("(재)롯데장학재단") == match_key("재단법인 롯데장학재단") == "롯데장학재단"
    assert match_key("삼성전자 주식회사") == match_key("㈜삼성전자") == "삼성전자"
    assert match_key("KT&G") == "ktg"


def test_name_form_groups():
    assert name_form("송도랜드마크시티(유)") == name_form("송도랜드마크시티유한회사") == "LLC"
    assert name_form("㈜에스마크") == name_form("에스마크 주식회사") == "STOCK"
    assert name_form("농업회사법인보람찬") == "AGRI"
    assert name_form("에스마크") is None


@pytest.mark.parametrize("a,b", [
    ("LG화학", "엘지화학"), ("SK(주)", "에스케이"), ("CJ나눔재단", "씨제이나눔재단"), ("KT&G", "케이티앤지"),
    ("HD한국조선해양", "에이치디한국조선해양"), ("와이디엘제3차", "와이디엘제삼차"), ("이지스제18호", "이지스18호"),
])
def test_variant_key_equivalences(a, b):
    assert variant_key(a) == variant_key(b)


def test_variant_key_keeps_different_ordinals_apart():
    assert variant_key("와이디엘제삼차") != variant_key("와이디엘제사차")
    assert variant_key("에스티엘제18호사모투자") != variant_key("에스티엘제15호사모투자")


@pytest.mark.parametrize("raw,expected", [
    ("LG Energy Solution China Co., Ltd.", (True, True)),
    ("Sensifree LTD", (True, True)),
    ("PT LOTTE RND CENTER INDONESIA", (True, True)),
    ("KOLON China (HK)\n(주2),(주4)", (True, True)),            # 괄호 국가 표기
    ("위해삼우전자유한공사", (True, True)),                      # 중국 법인 한글 표기
    ("삼성전자 베트남법인", (True, True)),
    ("SEHK", (True, False)),                                    # 영문 전용, 접미사 없음 -> 약한 해외 표시
    ("KT&G", (True, False)),
    ("SK㈜", (False, False)),                                   # 국내 형태 표기가 있는 영문명
    ("(주)LG", (False, False)),
    ("충주보라매", (False, False)),
])
def test_foreign_like(raw, expected):
    assert foreign_like(clean_name(raw)) == expected


def test_person_helpers():
    assert person_like("김현모") and person_like("Eugene M. Ohr") and person_like("HUH ALICE YOONYOUNG")
    assert not person_like("인바이츠지노믹스") and not person_like("PRIMAX MANAGEMENT, INC.")
    assert person_name("이 재 용") == "이재용"
    assert person_name("Eugene M.  Ohr") == "Eugene M. Ohr"
