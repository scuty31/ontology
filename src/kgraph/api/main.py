"""F-22 REST API. Start with uvicorn kgraph.api.main:app."""
from __future__ import annotations

import json
import logging
import re
from collections.abc import Mapping
from contextlib import asynccontextmanager, ExitStack
from datetime import date
from time import monotonic
from typing import Annotated, Literal, get_args

from fastapi import APIRouter, FastAPI, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from neo4j import GraphDatabase
from neo4j.exceptions import (
    AuthError, ClientError, ConfigurationError, ConnectionAcquisitionTimeoutError, DriverError,
    Forbidden, Neo4jError, ServiceUnavailable, SessionExpired, TransientError,
)
from pydantic import BaseModel, BeforeValidator, Field
from starlette.exceptions import HTTPException

from kgraph.common.config import Settings, get_settings
from kgraph.common.models import Entity, Evidence, ExposureItem, FinancialFact, Path, PathEdge, RelType
from kgraph.query.deadline import RequestTimeout, current_budget, is_database_timeout, request_deadline
from kgraph.query.foreign_currency import load_foreign_currency_years
from kgraph.query.paths import (
    DEFAULT_EXPOSURE_LIMIT, DEFAULT_PATH_LIMIT, MAX_EXPOSURE_LIMIT, MAX_PATH_LIMIT,
    MAX_PATH_ROWS, PathFinder, Side,
)
from kgraph.query.service import GraphService
from kgraph.store.loader import GraphLoader

REQUEST_TIMEOUT_S = 10.0
_CONNECTION_TIMEOUT_S = 5.0
_EXEMPT_ROUTES = {"/api/v1/health", "/api/v1/meta/coverage"}
_LOG_PARAMETERS = frozenset(
    "id src dst max_hops rel_types direction as_of sides min_share_ratio limit offset years".split()
)
_CYPHER_LINE = re.compile(r"\b(?:MATCH|OPTIONAL|UNWIND|RETURN|CALL|YIELD|WITH|CREATE|MERGE)\b")
_LOG = logging.getLogger("kgraph.api")

RelTypes = Annotated[list[RelType] | None, Query(description="미지정 시 전 관계 유형을 조회합니다.")]
PathRelTypes = Annotated[list[RelType] | None, Query(description=(
    "미지정 시 MEMBER_OF_GROUP을 뺀 전 관계 유형을 조회합니다. 기업집단 소속 노드를 거치면 "
    "같은 집단 계열사가 모두 2홉이 되므로 필요하면 명시적으로 지정하세요. 평행 관계 중 confidence가 가장 높은 관계가 대표이며 "
    "다른 유형을 포함한 나머지는 props.alt_relation_ids와 props.alt_evidence_ids에 표시합니다."
))]
PATH_HEADERS = {
    "X-KGraph-Truncated": {"description": "Cypher 행 상한(20,000)으로 후보 탐색이 잘리면 true입니다. 반환 상한과 독립입니다.",
                           "schema": {"type": "boolean"}},
    "X-KGraph-Rows": {"description": "상한 적용 후 처리한 Cypher 행 수입니다.", "schema": {"type": "integer"}},
    "X-KGraph-Result-Limited": {"description": "필터 뒤 후보 수가 offset + limit보다 크면 true입니다(다음 페이지가 있음).",
                                "schema": {"type": "boolean"}},
    "X-KGraph-Result-Limit": {"description": "이 요청에 적용한 반환 상한(limit)입니다. 기본 경로 10·노출 100, 최대 경로 50·노출 500.",
                              "schema": {"type": "integer"}},
    "X-KGraph-Result-Total": {"description": "필터 적용 후 페이지 분할 전 후보 수입니다. X-KGraph-Truncated=true이면 이 값은 하한입니다.",
                              "schema": {"type": "integer"}},
}

RELATIONS_LIMIT = 200
# 적재 범위. 새로 적재하는 작업은 이 표도 고친다.
RELATIONS_LOADED_FROM = {"HOLDS_SHARES": date(2021, 5, 10), "MEMBER_OF_GROUP": date(2021, 5, 1)}
FINANCIALS_LOADED_FROM = date(2021, 6, 10)
FINANCIAL_LOADED_YEARS = range(2021, 2026)

_MISSING_DOC = "빠진 자료와 이유입니다. 키=이유를 쉼표로 이은 ASCII 문자열이며 빠진 것이 없으면 none입니다. "
RELATION_HEADERS = {
    "X-KGraph-Result-Total": {"description": (
        "요청 조건(rel_types, direction, as_of, min_confidence)에 맞는 관계 수입니다. 200건으로 자르기 전의 수입니다."),
        "schema": {"type": "integer"}},
    "X-KGraph-Result-Limit": {"description": "반환 상한이며 200입니다.", "schema": {"type": "integer"}},
    "X-KGraph-Result-Limited": {"description": "전체가 200건보다 많으면 true입니다. 정확히 200건이면 false입니다.",
                                "schema": {"type": "boolean"}},
    "X-KGraph-Truncated": {"description": "X-KGraph-Result-Total이 하한이면 true입니다.",
                           "schema": {"type": "boolean"}},
    "X-KGraph-Missing": {"description": _MISSING_DOC + "키는 관계 유형이며 이유 OUT_OF_RANGE는 적재하지 않음을 뜻합니다.",
                         "schema": {"type": "string"}},
}
FINANCIALS_HEADERS = {
    "X-KGraph-Missing": {"description": _MISSING_DOC + (
        "키는 사업연도입니다. OUT_OF_RANGE는 적재하지 않음, FOREIGN_CURRENCY는 외화로 공시한 연도라 싣지 않음(환산한 값도 없음), "
        "NO_DATA는 자료 없음(이유는 모르며 공시가 없다는 뜻이 아님)입니다."),
        "schema": {"type": "string"}},
}
EXPOSED_HEADERS = [*PATH_HEADERS, "X-KGraph-Missing"]


def _missing_header(items: list[tuple[object, str]]) -> str:
    return ",".join(f"{key}={reason}" for key, reason in items) or "none"


def missing_relations(rel_types: list[str] | None, as_of: date) -> str:
    wanted = set(rel_types or RELATIONS_LOADED_FROM)
    return _missing_header([
        (rel_type, "OUT_OF_RANGE") for rel_type in get_args(RelType)
        if rel_type in wanted and (rel_type not in RELATIONS_LOADED_FROM or as_of < RELATIONS_LOADED_FROM[rel_type])
    ])


def missing_financials(facts: list[FinancialFact], years: list[int] | None, as_of: date,
                       foreign: Mapping[int, date] = {}) -> str:
    """foreign: 외화 공시 연도 → 접수일. 접수일 전에는 외화 공시를 알 수 없으므로 NO_DATA다."""
    def reason(year: int) -> str:
        if as_of < FINANCIALS_LOADED_FROM or year not in FINANCIAL_LOADED_YEARS:
            return "OUT_OF_RANGE"
        return "FOREIGN_CURRENCY" if year in foreign and foreign[year] <= as_of else "NO_DATA"

    present = {fact.fiscal_year for fact in facts}
    return _missing_header([
        (year, reason(year)) for year in sorted(set(years or FINANCIAL_LOADED_YEARS)) if year not in present
    ])


def set_path_headers(response: Response, finder: PathFinder, limit: int, returned_count: int = 0) -> None:
    info = finder.last_query_info
    response.headers["X-KGraph-Result-Limited"] = str(info.get("result_limited", False)).lower()
    response.headers["X-KGraph-Result-Limit"] = str(limit)
    response.headers["X-KGraph-Truncated"] = str(info.get("truncated", False)).lower()
    response.headers["X-KGraph-Rows"] = str(info.get("rows", 0))
    response.headers["X-KGraph-Result-Total"] = str(info.get("result_candidates", returned_count))


Confidence = Annotated[float, Query(ge=0, le=1)]
Hops = Annotated[int, Query(ge=1, le=6)]
Offset = Annotated[int, Query(ge=0, le=MAX_PATH_ROWS)]
PathLimit = Annotated[int, Query(ge=1, le=MAX_PATH_LIMIT)]
ExposureLimit = Annotated[int, Query(ge=1, le=MAX_EXPOSURE_LIMIT)]
MinShareRatio = Annotated[float | None, Query(ge=0, le=100, description=(
    "경로 내 모든 HOLDS_SHARES 관계의 지분율(%)이 이 값 이상인 경로만 씁니다(같은 값 포함). "
    "두 회사 사이에 관계가 여러 개면 조건을 만족하는 관계를 찾아 보여 줍니다. "
    "홉끼리 곱하거나 주식 종류별 지분율을 더하지 않습니다. 양수이면 None과 '-'는 제외합니다. "
    "다른 관계 유형은 이 조건과 무관하게 통과하므로 지분만 보려면 rel_types=HOLDS_SHARES를 함께 지정하세요. "
    "미지정 또는 0이면 전부 포함합니다. 웹 UI 기본 숨김은 이 인자로 구현합니다."
))]
Sides = Annotated[list[Side] | None, Query(description=(
    "조회 기업에서 본 경로 방향입니다. UPSTREAM은 상대가 조회 기업 쪽으로 출자한 경로, "
    "DOWNSTREAM은 조회 기업이 상대 쪽으로 출자한 경로, MIXED는 두 방향이 섞인 경우입니다. "
    "다른 관계 유형도 관계의 출발에서 도착 방향으로 같은 규칙을 씁니다. "
    "max_hops 안에 그 방향의 경로가 있으면 포함하므로 한 기업이 여러 방향의 조회에 나올 수 있습니다. "
    "여러 값을 주면 합집합이며 기업마다 한 방향으로 보여 줍니다. "
    "min_share_ratio와 함께 주면 같은 경로가 두 조건을 모두 만족해야 합니다. 미지정이면 전부 포함합니다."
))]


def iso_date(value: object) -> date:
    if isinstance(value, str) and len(value) == 10 and value[4] == value[7] == "-":
        return date.fromisoformat(value)
    raise ValueError("expected YYYY-MM-DD")


AsOf = Annotated[date, BeforeValidator(iso_date)]
AsOfQuery = Annotated[AsOf | None, Query(description=(
    "기준 시점(YYYY-MM-DD)이며 미지정 시 오늘 날짜를 씁니다. disclosed_at ≤ as_of 이고 "
    "valid_to가 없거나 valid_to > as_of인 관계를 조회합니다. 지분 관계의 valid_to는 같은 제출회사·같은 API·"
    "같은 관계 유형의 다음 정기보고서 접수일이고, 기업집단 소속 관계의 valid_to는 다음 지정년월 1일입니다. "
    "적재 범위는 지분 관계 FY2021~FY2025(최소 disclosed_at 2021-05-10), "
    "기업집단 소속 관계 지정년월 2021-05~2026-05입니다. "
    "이후 사업연도 자료가 없는 과거 지분 관계는 열린 채 보일 수 있습니다. "
    "기업 속성은 시점과 무관한 최신값입니다. README의 ‘데이터 범위·시점’을 참조하세요."
))]
FinYears = Annotated[list[Annotated[int, Field(ge=1990, le=2100)]] | None, Query(max_length=10, description=(
    "조회할 사업연도(1990~2100)입니다. ?years=2023&years=2024처럼 반복해 최대 10개까지 줍니다. "
    "미지정이면 공개된 전 사업연도를 반환합니다."
))]
FinAsOfQuery = Annotated[AsOf | None, Query(description=(
    "기준 시점(YYYY-MM-DD)이며 미지정 시 오늘 날짜를 씁니다. disclosed_at ≤ as_of 인 재무 사실만 "
    "반환하며 disclosed_at이 없는 사실은 제외합니다. 기준 시점까지 공시되지 않은 연도는 응답에 없습니다."
))]
FINANCIALS_DESCRIPTION = (
    "기업의 연도·계정별 재무 사실을 사업연도, 계정 순으로 반환합니다. "
    "(1) disclosed_at ≤ as_of 인 사실만 포함하고, disclosed_at이 없는 사실은 제외합니다. "
    "(2) (사업연도, 계정)마다 1건이며 연결재무제표(CFS)가 있으면 연결, 없으면 별도(OFS)를 쓰고 응답 fs_div로 구분합니다. "
    "(3) 계정은 REVENUE·OPERATING_INCOME·NET_INCOME·TOTAL_ASSETS·TOTAL_LIABILITIES·TOTAL_EQUITY 6개이며 "
    "값 value_krw는 원 단위입니다. "
    "(4) 빈 목록이나 빠진 연도는 이 시스템에 자료 없음을 뜻합니다. 0이 아니며, 공시가 없다는 뜻도 아닙니다(404도 아님). "
    "연도별 이유는 X-KGraph-Missing에 표시합니다. 없는 기업만 404입니다. "
    "(5) 원화로 공시한 값만 싣습니다. 외화로 공시한 연도는 환산하지 않고 빼며 이유는 FOREIGN_CURRENCY입니다."
)
RELATIONS_DESCRIPTION = (
    "한 기업의 관계를 관계 유형 이름순으로 최대 200건 반환합니다. 조건에 맞는 전체 건수는 X-KGraph-Result-Total이며, "
    "X-KGraph-Truncated가 true이면 하한입니다. X-KGraph-Result-Limited가 true이면 200건에서 잘린 것이므로 "
    "rel_types와 direction으로 나눠 조회하세요. 적재 범위 밖의 관계 유형은 X-KGraph-Missing에 표시합니다."
)
RESULT_COMPLETENESS = (
    " 결과가 완전하려면 offset이 0이고 X-KGraph-Result-Limited와 X-KGraph-Truncated가 모두 false여야 합니다. "
    "후보 수는 X-KGraph-Result-Total(행 상한 도달 시 하한)로 주며, 행 상한과 무관한 정확한 전체 건수는 제공하지 않습니다."
)
EXPOSURE_FILTERS = (
    "\nsides나 min_share_ratio를 주면 조건을 만족하는 경로만으로 hops, side, paths, 정렬과 건수를 계산합니다. "
    "두 헤더가 모두 false이고 offset이 0이면 적재된 공시와 요청 범위 안에서 조건을 만족하는 기업이 모두 들어 있습니다. "
    "두 회사 사이에 관계가 여러 개면 paths에는 노드열마다 하나만 보이고, 그 값이 가장 큰 지분이라는 보장은 없습니다. "
    "나머지는 props.alt_relation_ids에 있습니다."
)


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    graph: Literal["ok"] = "ok"


class ErrorDetail(BaseModel):
    code: Literal["NOT_FOUND", "INVALID_ARG", "UPSTREAM", "INTERNAL", "TIMEOUT"]
    message: str


class ErrorBody(BaseModel):
    error: ErrorDetail


def error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": message}})


def get_entity_or_404(graph: GraphService, entity_id: str) -> Entity:
    entity = graph.get_entity(entity_id)
    if entity is None:
        raise HTTPException(404)
    return entity


def _classify_db_error(exc: Exception) -> tuple[int, str]:
    if isinstance(exc, RequestTimeout) or is_database_timeout(exc):
        return 504, "TIMEOUT"
    if isinstance(exc, (ServiceUnavailable, SessionExpired, ConnectionAcquisitionTimeoutError)):
        return 503, "DB_UNAVAILABLE"
    if isinstance(exc, TransientError):
        return 503, "DB_TRANSIENT"
    if isinstance(exc, (AuthError, Forbidden, ConfigurationError)):
        return 503, "DB_AUTH"
    if isinstance(exc, ClientError):
        return 500, "DB_QUERY"
    return 503, "DB_OTHER"


def _log_graph(request: Request, status: int, kind: str, exc: Exception | None = None) -> None:
    budget = current_budget()
    if budget is None:
        return
    route = getattr(request.scope.get("route"), "path", None)
    params = {}
    for name, value in request.query_params.multi_items():
        if name in _LOG_PARAMETERS:
            params.setdefault(name, []).append(value)
    params.update({key: [str(value)] for key, value in request.path_params.items() if key in _LOG_PARAMETERS})
    actual = exc.__cause__ if isinstance(exc, RequestTimeout) and exc.__cause__ else exc
    message = str(actual) if actual is not None else ""
    for forbidden in [getattr(request.app.state, "graph_password", ""), *request.query_params.getlist("q")]:
        if forbidden:
            pattern = re.compile(re.escape(forbidden), re.IGNORECASE)
            message = pattern.sub("[redacted]", message)
            params = {name: [pattern.sub("[redacted]", value) for value in items] for name, items in params.items()}
    if budget.last_query_text:
        message = message.replace(budget.last_query_text, "[query redacted]")
    message = " ".join("[query redacted]" if _CYPHER_LINE.search(line) else line for line in message.splitlines())
    payload = dict(
        request_id=budget.request_id, method=request.method, route=route,
        params={key: values[0] if len(values) == 1 else values for key, values in params.items()},
        status=status, kind=kind, exc_class=type(actual).__name__ if actual is not None else None,
        neo4j_code=getattr(actual, "code", None), message=message[:300],
        elapsed_ms=round((monotonic() - budget.started) * 1000, 2), limit_s=budget.limit_s,
        query_count=budget.query_count,
        last_query_ms=None if budget.last_query_ms is None else round(budget.last_query_ms, 2),
    )
    _LOG.warning("%s", json.dumps(payload, ensure_ascii=False))


def create_app(settings: Settings | None = None, *, request_timeout_s: float | None = REQUEST_TIMEOUT_S) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        cfg = settings or get_settings()
        cfg.require("neo4j_uri", "neo4j_user", "neo4j_password")
        password = cfg.neo4j_password.get_secret_value()
        with ExitStack() as stack:
            driver = stack.enter_context(GraphDatabase.driver(
                cfg.neo4j_uri, auth=(cfg.neo4j_user, password),
                connection_timeout=_CONNECTION_TIMEOUT_S,
                connection_acquisition_timeout=_CONNECTION_TIMEOUT_S,
            ))
            app.state.graph_password = password
            app.state.driver = driver
            app.state.graph = GraphService(cfg, driver=driver)
            app.state.loader = GraphLoader(cfg, driver=driver)
            app.state.foreign_currency_years = load_foreign_currency_years(
                cfg.data_dir / "normalized" / "manifests", FINANCIAL_LOADED_YEARS)
            yield

    app = FastAPI(title="kgraph API", version="1", lifespan=lifespan)
    app.state.foreign_currency_years = {}
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_methods=["GET"],
        allow_credentials=False,
        expose_headers=EXPOSED_HEADERS,
    )

    @app.middleware("http")
    async def graph_request(request: Request, call_next):
        path = request.scope["path"].rstrip("/")
        if not path.startswith("/api/v1/"):
            return await call_next(request)
        limit = None if path in _EXEMPT_ROUTES else request_timeout_s
        with request_deadline(limit) as budget:
            response = await call_next(request)
            if response.status_code == 200 and monotonic() - budget.started > REQUEST_TIMEOUT_S / 2:
                _log_graph(request, response.status_code, "SLOW")
            return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        return error(422, "INVALID_ARG", "Invalid request parameters")

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        if exc.status_code == 404:
            return error(404, "NOT_FOUND", "Resource not found")
        return error(exc.status_code, "INVALID_ARG", "Request cannot be processed")

    @app.exception_handler(DriverError)
    @app.exception_handler(Neo4jError)
    @app.exception_handler(RequestTimeout)
    async def graph_error(request: Request, exc: Exception):
        status, kind = _classify_db_error(exc)
        _log_graph(request, status, kind, exc)
        if status == 504:
            budget = current_budget()
            seconds = request_timeout_s if budget is None or budget.limit_s is None else budget.limit_s
            if seconds is None:
                return error(504, "TIMEOUT", "The graph query exceeded its transaction time limit.")
            message = f"Request exceeded the {seconds:g} second limit."
            route = getattr(request.scope.get("route"), "path", "")
            if route.endswith(("/paths", "/exposure")):
                message += " Reduce max_hops or narrow rel_types."
            return error(504, "TIMEOUT", message)
        if status == 500:
            return error(500, "INTERNAL", "Internal server error")
        return error(503, "UPSTREAM", "Graph is unavailable")

    @app.exception_handler(Exception)
    async def internal_error(request: Request, exc: Exception):
        return error(500, "INTERNAL", "Internal server error")

    router = APIRouter(prefix="/api/v1", responses={
        422: {"model": ErrorBody}, 503: {"model": ErrorBody}, 500: {"model": ErrorBody}, 504: {"model": ErrorBody},
    })
    missing = {404: {"model": ErrorBody}}

    @router.get("/entities")
    def search(request: Request, q: Annotated[str, Query(min_length=1)],
               limit: Annotated[int, Query(ge=1, le=100)] = 10,
               listed_only: bool = False) -> list[Entity]:
        if not q.strip():
            raise HTTPException(422)
        return request.app.state.graph.search_entities(q, limit, listed_only)

    @router.get("/entities/{id}", responses=missing)
    def entity(request: Request, id: str) -> Entity:
        return get_entity_or_404(request.app.state.graph, id)

    relation_responses = {**missing, 200: {"headers": RELATION_HEADERS}}
    @router.get("/entities/{id}/relations", responses=relation_responses, description=RELATIONS_DESCRIPTION)
    def relations(request: Request, response: Response, id: str, rel_types: RelTypes = None,
                  direction: Literal["OUT", "IN", "BOTH"] = "BOTH", as_of: AsOfQuery = None,
                  min_confidence: Confidence = 0) -> list[PathEdge]:
        graph = request.app.state.graph
        get_entity_or_404(graph, id)
        page = graph.get_relations_page(id, rel_types, direction, as_of, min_confidence, limit=RELATIONS_LIMIT)
        limited = page.total_is_lower_bound or page.total > RELATIONS_LIMIT
        response.headers["X-KGraph-Result-Total"] = str(page.total)
        response.headers["X-KGraph-Result-Limit"] = str(RELATIONS_LIMIT)
        response.headers["X-KGraph-Result-Limited"] = str(limited).lower()
        response.headers["X-KGraph-Truncated"] = str(page.total_is_lower_bound).lower()
        response.headers["X-KGraph-Missing"] = missing_relations(rel_types, as_of or date.today())
        return page.items

    financial_responses = {**missing, 200: {"headers": FINANCIALS_HEADERS}}
    @router.get("/entities/{id}/financials", responses=financial_responses, description=FINANCIALS_DESCRIPTION)
    def financials(request: Request, response: Response, id: str, years: FinYears = None,
                   as_of: FinAsOfQuery = None) -> list[FinancialFact]:
        graph = request.app.state.graph
        get_entity_or_404(graph, id)
        facts = graph.get_financials(id, years, as_of)
        response.headers["X-KGraph-Missing"] = missing_financials(
            facts, years, as_of or date.today(), request.app.state.foreign_currency_years.get(id, {}))
        return facts

    path_responses = {**missing, 200: {"headers": PATH_HEADERS}}
    @router.get("/paths", responses=path_responses, description=(
        "두 기업 사이의 경로를 방향과 무관하게 기본 10개(limit으로 최대 50개) 반환합니다. 홉 수 오름차순, "
        "score(대표 엣지 confidence의 곱) 내림차순, 노드열 순으로 정렬합니다." + RESULT_COMPLETENESS
    ))
    def paths(request: Request, response: Response, src: str, dst: str, max_hops: Hops = 4,
              rel_types: PathRelTypes = None, as_of: AsOfQuery = None,
              limit: PathLimit = DEFAULT_PATH_LIMIT, offset: Offset = 0) -> list[Path]:
        graph = request.app.state.graph
        get_entity_or_404(graph, src)
        get_entity_or_404(graph, dst)
        # PathFinder keeps query diagnostics on the instance.
        finder = PathFinder(graph)
        result = finder.find_paths(src, dst, max_hops, rel_types, as_of, limit=limit, offset=offset)
        set_path_headers(response, finder, limit, len(result))
        return result

    @router.get("/entities/{id}/exposure", responses=path_responses, description=(
        "max_hops 이내의 기업을 기본 100개(limit으로 최대 500개) 반환합니다. 최소 홉 수 오름차순, 같은 홉에서 경로(노드열) 수 "
        "내림차순, entity_id 순으로 정렬합니다. 기업마다 대표 경로는 최대 3개입니다." + RESULT_COMPLETENESS + EXPOSURE_FILTERS
    ))
    def exposure(request: Request, response: Response, id: str, max_hops: Hops = 3, rel_types: PathRelTypes = None,
                 as_of: AsOfQuery = None, listed_only: bool = True,
                 sides: Sides = None,
                 min_share_ratio: MinShareRatio = None,
                 limit: ExposureLimit = DEFAULT_EXPOSURE_LIMIT, offset: Offset = 0) -> list[ExposureItem]:
        graph = request.app.state.graph
        get_entity_or_404(graph, id)
        finder = PathFinder(graph)
        result = finder.exposure(id, max_hops, rel_types, as_of, listed_only,
                                 limit=limit, sides=sides, min_share_ratio=min_share_ratio, offset=offset)
        set_path_headers(response, finder, limit, len(result))
        return result

    @router.get("/evidence/{id}", responses=missing)
    def evidence(request: Request, id: str) -> Evidence:
        items = request.app.state.graph.get_evidence([id])
        if not items:
            raise HTTPException(404)
        return items[0]

    @router.get("/meta/coverage")
    def coverage(request: Request) -> dict:
        return request.app.state.loader.coverage()

    @router.get("/health")
    def health(request: Request) -> Health:
        request.app.state.driver.verify_connectivity()
        return Health()

    app.include_router(router)
    return app


app = create_app()
