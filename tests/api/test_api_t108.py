"""T-108 R9: `/exposure` 거르기 설명 문구(F-22 "거르기 설명") — 명세 전문과 글자까지 같다. DB 불필요."""
from kgraph.api.main import RESULT_COMPLETENESS, create_app

MIN_SHARE_RATIO = (
    "경로 내 모든 HOLDS_SHARES 관계의 지분율(%)이 이 값 이상인 경로만 씁니다(같은 값 포함). 두 회사 사이에 관계가 여러 개면 조건을 만족하는 관계를 찾아 보여 줍니다. "
    "홉끼리 곱하거나 주식 종류별 지분율을 더하지 않습니다. "
    "양수이면 None과 '-'는 제외합니다. "
    "다른 관계 유형은 이 조건과 무관하게 통과하므로 지분만 보려면 rel_types=HOLDS_SHARES를 함께 지정하세요. 미지정 또는 0이면 전부 포함합니다. "
    "웹 UI 기본 숨김은 이 인자로 구현합니다."
)
SIDES = (
    "조회 기업에서 본 경로 방향입니다. "
    "UPSTREAM은 상대가 조회 기업 쪽으로 출자한 경로, DOWNSTREAM은 조회 기업이 상대 쪽으로 출자한 경로, MIXED는 두 방향이 섞인 경우입니다. "
    "다른 관계 유형도 관계의 출발에서 도착 방향으로 같은 규칙을 씁니다. "
    "max_hops 안에 그 방향의 경로가 있으면 포함하므로 한 기업이 여러 방향의 조회에 나올 수 있습니다. "
    "여러 값을 주면 합집합이며 기업마다 한 방향으로 보여 줍니다. "
    "min_share_ratio와 함께 주면 같은 경로가 두 조건을 모두 만족해야 합니다. "
    "미지정이면 전부 포함합니다."
)
EXPOSURE_TAIL = (
    "\nsides나 min_share_ratio를 주면 조건을 만족하는 경로만으로 hops, side, paths, 정렬과 건수를 계산합니다. "
    "두 헤더가 모두 false이고 offset이 0이면 적재된 공시와 요청 범위 안에서 조건을 만족하는 기업이 모두 들어 있습니다. "
    "두 회사 사이에 관계가 여러 개면 paths에는 노드열마다 하나만 보이고, 그 값이 가장 큰 지분이라는 보장은 없습니다. "
    "나머지는 props.alt_relation_ids에 있습니다."
)


def _get(path):
    return create_app().openapi()["paths"]["/api/v1" + path]["get"]


def _param(op, name):
    return next(p for p in op["parameters"] if p["name"] == name)


def test_filter_parameter_descriptions():
    op = _get("/entities/{id}/exposure")
    assert _param(op, "min_share_ratio")["description"] == MIN_SHARE_RATIO
    assert _param(op, "sides")["description"] == SIDES


def test_exposure_description_ends_with_filter_text():
    assert _get("/entities/{id}/exposure")["description"].endswith(RESULT_COMPLETENESS + EXPOSURE_TAIL)


def test_paths_description_has_no_filter_text():
    description = _get("/paths")["description"]
    assert description.endswith(RESULT_COMPLETENESS)
    assert "min_share_ratio" not in description and "sides" not in description


def test_filter_parameters_schema_unchanged():
    op = _get("/entities/{id}/exposure")
    ratio = _param(op, "min_share_ratio")["schema"]["anyOf"][0]
    assert (ratio["minimum"], ratio["maximum"]) == (0, 100)
    sides = _param(op, "sides")
    assert sides["required"] is False
    assert sides["schema"]["anyOf"][0]["items"]["enum"] == ["UPSTREAM", "DOWNSTREAM", "MIXED"]
