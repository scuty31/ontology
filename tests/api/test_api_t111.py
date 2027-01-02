"""T-111 (F-22): 관계 건수 헤더와 X-KGraph-Missing."""
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import pytest

from kgraph.api import main
from kgraph.common.config import Settings
from kgraph.common.models import Entity, FinancialFact, PathEdge, Relation
from kgraph.query.service import RelationPage
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader

ROOT = Path(__file__).resolve().parents[2]
P = "/api/v1"
URL = P + "/entities/E1/relations"
FIN = P + "/entities/E1/financials"
ENTITY = Entity(entity_id="E1", kind="ORG", name_ko="회사")
EDGE = PathEdge(relation_id="r", rel_type="HOLDS_SHARES", src_id="E1", dst_id="E2", traversed="FORWARD",
                props={}, confidence=1, method="STRUCTURED_API", evidence_ids=["ev"])
RELATION_NAMES = {"X-KGraph-Result-Total", "X-KGraph-Result-Limit", "X-KGraph-Result-Limited",
                  "X-KGraph-Truncated", "X-KGraph-Missing"}


def fact(year):
    return FinancialFact(fact_id=f"f{year}", entity_id="E1", fiscal_year=year, account="REVENUE", value_krw=1,
                         fs_div="CFS", disclosed_at=date(year + 1, 3, 20), evidence_ids=["ev"])


@pytest.fixture
def client(open_client):
    graph = Mock()
    graph.get_entity.side_effect = lambda i: ENTITY if i == "E1" else None
    graph.get_relations_page.return_value = RelationPage(items=[], total=0)
    graph.get_financials.return_value = []
    app = main.create_app()
    app.state.graph = graph
    return open_client(app), graph


@pytest.mark.parametrize(("total", "limited"), [(0, "false"), (199, "false"), (200, "false"), (201, "true")])
def test_relation_count_headers(client, total, limited):
    http, graph = client
    items = [EDGE] * min(total, 200)
    graph.get_relations_page.return_value = RelationPage(items=items, total=total)
    result = http.get(URL, params={"as_of": "2026-01-01"})
    assert result.status_code == 200 and len(result.json()) == len(items)
    assert result.headers["X-KGraph-Result-Total"] == str(total)
    assert result.headers["X-KGraph-Result-Limit"] == "200"
    assert result.headers["X-KGraph-Result-Limited"] == limited
    assert result.headers["X-KGraph-Truncated"] == "false"
    assert "X-KGraph-Rows" not in result.headers
    assert graph.get_relations_page.call_args.kwargs == {"limit": 200}


def test_lower_bound_headers(client):
    http, graph = client
    graph.get_relations_page.return_value = RelationPage(items=[EDGE], total=200, total_is_lower_bound=True)
    headers = http.get(URL).headers
    assert (headers["X-KGraph-Result-Total"], headers["X-KGraph-Result-Limited"],
            headers["X-KGraph-Truncated"]) == ("200", "true", "true")


@pytest.mark.parametrize(("params", "expected"), [
    ({"as_of": "2021-03-31"}, "HOLDS_SHARES=OUT_OF_RANGE,MEMBER_OF_GROUP=OUT_OF_RANGE"),
    ({"as_of": "2021-04-30"}, "HOLDS_SHARES=OUT_OF_RANGE,MEMBER_OF_GROUP=OUT_OF_RANGE"),
    ({"as_of": "2021-05-01"}, "HOLDS_SHARES=OUT_OF_RANGE"),
    ({"as_of": "2021-05-09"}, "HOLDS_SHARES=OUT_OF_RANGE"),
    ({"as_of": "2021-05-10"}, "none"),
    ({"as_of": "2027-01-02"}, "none"),
    ({"as_of": "2027-01-02", "rel_types": ["GUARANTEES"]}, "GUARANTEES=OUT_OF_RANGE"),
    ({"as_of": "2021-03-31", "rel_types": ["GUARANTEES", "MEMBER_OF_GROUP", "GUARANTEES", "HOLDS_SHARES"]},
     "HOLDS_SHARES=OUT_OF_RANGE,MEMBER_OF_GROUP=OUT_OF_RANGE,GUARANTEES=OUT_OF_RANGE"),
    ({"as_of": "2021-05-05", "rel_types": ["MEMBER_OF_GROUP"]}, "none"),
])
def test_relations_missing(client, params, expected):
    http, _ = client
    assert http.get(URL, params=params).headers["X-KGraph-Missing"] == expected


@pytest.mark.parametrize(("years", "present", "as_of", "expected"), [
    ([2023, 2024, 2025], [], "2027-01-02", "2023=NO_DATA,2024=NO_DATA,2025=NO_DATA"),
    ([2026, 2020, 2025, 2026], [], "2027-01-02", "2020=OUT_OF_RANGE,2025=NO_DATA,2026=OUT_OF_RANGE"),
    ([2021, 2022], [2021], "2027-01-02", "2022=NO_DATA"),
    ([2021], [], "2021-06-09", "2021=OUT_OF_RANGE"),
    ([2021], [], "2021-06-10", "2021=NO_DATA"),
    (None, [2021, 2022], "2027-01-02", "2023=NO_DATA,2024=NO_DATA,2025=NO_DATA"),
    (None, [2021, 2022, 2023, 2024, 2025], "2027-01-02", "none"),
    ([2022], [2022], "2027-01-02", "none"),
])
def test_financials_missing(client, years, present, as_of, expected):
    http, graph = client
    graph.get_financials.return_value = [fact(year) for year in present]
    params = {"as_of": as_of, **({"years": years} if years else {})}
    result = http.get(FIN, params=params)
    assert result.headers["X-KGraph-Missing"] == expected
    assert [row["fiscal_year"] for row in result.json()] == present
    graph.get_financials.assert_called_once()


@pytest.mark.parametrize("url", [URL, FIN])
def test_errors_have_no_headers(client, url):
    http, _ = client
    for result in (http.get(url.replace("E1", "NOPE")), http.get(url, params={"as_of": "bad"})):
        assert result.status_code in (404, 422)
        assert not any(name.lower().startswith("x-kgraph-") for name in result.headers)


def test_cors_exposes_missing_and_path_headers_stay_five(client):
    http, _ = client
    result = http.get(URL, headers={"Origin": "http://localhost:5173"})
    exposed = set(result.headers["Access-Control-Expose-Headers"].split(", "))
    assert exposed == set(main.PATH_HEADERS) | {"X-KGraph-Missing"}
    assert len(main.PATH_HEADERS) == 5 and "X-KGraph-Missing" not in main.PATH_HEADERS


def test_openapi_headers_and_descriptions():
    paths = main.app.openapi()["paths"]

    def operation(route):
        return paths[P + route]["get"]

    def headers(route, status="200"):
        return set(operation(route)["responses"][status].get("headers", {}))

    relations, financials = "/entities/{id}/relations", "/entities/{id}/financials"
    assert headers(relations) == RELATION_NAMES
    assert headers(financials) == {"X-KGraph-Missing"}
    for route in ("/paths", "/entities/{id}/exposure"):
        assert headers(route) == set(main.PATH_HEADERS)
    for route in (relations, financials):
        for status in ("404", "422", "500", "503", "504"):
            assert headers(route, status) == set()
    assert {p["name"] for p in operation(relations)["parameters"]} == {
        "id", "rel_types", "direction", "as_of", "min_confidence"}
    assert operation(relations)["description"] == (
        "한 기업의 관계를 관계 유형 이름순으로 최대 200건 반환합니다. 조건에 맞는 전체 건수는 X-KGraph-Result-Total이며, "
        "X-KGraph-Truncated가 true이면 하한입니다. X-KGraph-Result-Limited가 true이면 200건에서 잘린 것이므로 "
        "rel_types와 direction으로 나눠 조회하세요. 적재 범위 밖의 관계 유형은 X-KGraph-Missing에 표시합니다.")
    assert (
        "(4) 빈 목록이나 빠진 연도는 이 시스템에 자료 없음을 뜻합니다. 0이 아니며, 공시가 없다는 뜻도 아닙니다"
        "(404도 아님). 연도별 이유는 X-KGraph-Missing에 표시합니다. 없는 기업만 404입니다."
    ) in operation(financials)["description"]
    assert operation("/paths")["description"].startswith(
        "두 기업 사이의 경로를 방향과 무관하게 기본 10개(limit으로 최대 50개) 반환합니다.")
    assert operation("/entities/{id}/exposure")["description"].startswith(
        "max_hops 이내의 기업을 기본 100개(limit으로 최대 500개) 반환합니다.")
    for route in ("/paths", "/entities/{id}/exposure"):
        assert ("결과가 완전하려면 offset이 0이고 X-KGraph-Result-Limited와 X-KGraph-Truncated가 모두 false여야 합니다."
                in operation(route)["description"])
    for path, item in paths.items():
        assert ("FOREIGN_CURRENCY" in str(item)) == (path == P + financials), path


@pytest.mark.neo4j
def test_headers_against_database(neo4j_empty_db, neo4j_settings, open_client):
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    targets = [f"87{i:06d}" for i in range(1, 202)]
    with GraphLoader(settings) as loader:
        run_all(loader, ROOT / "tests/fixtures/mini_graph", hub_file=None)
        loader.load_entities([Entity(entity_id=x, kind="ORG", name_ko=f"회사{x}") for x in ["87000000", *targets]])
        loader.load_relations([
            Relation(relation_id=f"rel:t111api_{x}", rel_type="HOLDS_SHARES", src_id="87000000", dst_id=x,
                     basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 20), method="STRUCTURED_API",
                     confidence=1.0, evidence_ids=["ev:f012025100000000"], props={"share_ratio": 1.0})
            for x in targets
        ])
    app = main.create_app(settings)
    graph = main.GraphService(settings)
    try:
        app.state.graph = graph
        result = open_client(app).get(P + "/entities/87000000/relations", params={"as_of": "2026-12-01"})
    finally:
        graph.close()
    assert result.status_code == 200 and len(result.json()) == 200
    assert result.headers["X-KGraph-Result-Total"] == "201"
    assert result.headers["X-KGraph-Result-Limited"] == "true"
    assert result.headers["X-KGraph-Missing"] == "none"
