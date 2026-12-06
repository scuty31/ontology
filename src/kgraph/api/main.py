"""F-22 REST API. Start with uvicorn kgraph.api.main:app."""
from __future__ import annotations

from contextlib import asynccontextmanager, ExitStack
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, FastAPI, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from neo4j import GraphDatabase
from neo4j.exceptions import DriverError, Neo4jError
from pydantic import BaseModel, BeforeValidator
from starlette.exceptions import HTTPException

from kgraph.common.config import Settings, get_settings
from kgraph.common.models import Entity, Evidence, ExposureItem, Path, PathEdge, RelType
from kgraph.query.paths import DEFAULT_EXPOSURE_LIMIT, DEFAULT_PATH_LIMIT, PathFinder
from kgraph.query.service import GraphService
from kgraph.store.loader import GraphLoader

RelTypes = Annotated[list[RelType] | None, Query(description="미지정 시 전 관계 유형을 조회합니다.")]
PathRelTypes = Annotated[list[RelType] | None, Query(description=(
    "미지정 시 전 관계 유형을 조회합니다. 평행 관계 중 confidence가 가장 높은 관계가 대표이며 "
    "다른 유형을 포함한 나머지는 props.alt_relation_ids와 props.alt_evidence_ids에 표시합니다."
))]
PATH_HEADERS = {
    "X-KGraph-Truncated": {"description": "Cypher 행 상한(20,000)으로 후보 탐색이 잘리면 true입니다. 반환 상한과 독립입니다.",
                           "schema": {"type": "boolean"}},
    "X-KGraph-Rows": {"description": "상한 적용 후 처리한 Cypher 행 수입니다.", "schema": {"type": "integer"}},
    "X-KGraph-Result-Limited": {"description": "처리한 후보 수가 반환 상한을 초과하면 true입니다.",
                                "schema": {"type": "boolean"}},
    "X-KGraph-Result-Limit": {"description": "경로는 10개, 노출 기업은 100개까지 반환합니다.",
                              "schema": {"type": "integer"}},
}


def set_path_headers(response: Response, finder: PathFinder, limit: int) -> None:
    info = finder.last_query_info
    response.headers["X-KGraph-Result-Limited"] = str(info.get("result_limited", False)).lower()
    response.headers["X-KGraph-Result-Limit"] = str(limit)
    response.headers["X-KGraph-Truncated"] = str(info.get("truncated", False)).lower()
    response.headers["X-KGraph-Rows"] = str(info.get("rows", 0))


Confidence = Annotated[float, Query(ge=0, le=1)]
Hops = Annotated[int, Query(ge=1, le=6)]


def iso_date(value: object) -> date:
    if isinstance(value, str) and len(value) == 10 and value[4] == value[7] == "-":
        return date.fromisoformat(value)
    raise ValueError("expected YYYY-MM-DD")


AsOf = Annotated[date, BeforeValidator(iso_date)]
AsOfQuery = Annotated[AsOf | None, Query(description=(
    "기준 시점(YYYY-MM-DD)이며 미지정 시 오늘 날짜를 씁니다. disclosed_at ≤ as_of 이고 "
    "valid_to가 없거나 valid_to > as_of인 관계를 조회합니다. valid_to는 같은 제출회사·같은 API·"
    "같은 관계 유형의 다음 정기보고서 접수일입니다. 적재 사업연도는 FY2022·FY2025이며 "
    "최소 disclosed_at은 2022-04-26입니다. FY2023·FY2024 미적재로 FY2022 관계가 열린 채 보일 수 있습니다. "
    "기업 속성은 시점과 무관한 최신값입니다. README의 ‘데이터 범위·시점’을 참조하세요."
))]
RESULT_COMPLETENESS = (
    " 결과가 완전하려면 X-KGraph-Result-Limited와 X-KGraph-Truncated가 모두 false여야 합니다. "
    "전체 건수는 제공하지 않습니다."
)


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    graph: Literal["ok"] = "ok"


class ErrorDetail(BaseModel):
    code: Literal["NOT_FOUND", "INVALID_ARG", "UPSTREAM", "INTERNAL"]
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


def create_app(settings: Settings | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        cfg = settings or get_settings()
        cfg.require("neo4j_uri", "neo4j_user", "neo4j_password")
        with ExitStack() as stack:
            driver = stack.enter_context(GraphDatabase.driver(
                cfg.neo4j_uri, auth=(cfg.neo4j_user, cfg.neo4j_password.get_secret_value()),
            ))
            app.state.driver = driver
            app.state.graph = GraphService(cfg, driver=driver)
            app.state.loader = GraphLoader(cfg, driver=driver)
            yield

    app = FastAPI(title="kgraph API", version="1", lifespan=lifespan)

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
    async def graph_error(request: Request, exc: Exception):
        return error(503, "UPSTREAM", "Graph is unavailable")

    @app.exception_handler(Exception)
    async def internal_error(request: Request, exc: Exception):
        return error(500, "INTERNAL", "Internal server error")

    router = APIRouter(prefix="/api/v1", responses={
        422: {"model": ErrorBody}, 503: {"model": ErrorBody}, 500: {"model": ErrorBody},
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

    @router.get("/entities/{id}/relations", responses=missing)
    def relations(request: Request, id: str, rel_types: RelTypes = None,
                  direction: Literal["OUT", "IN", "BOTH"] = "BOTH", as_of: AsOfQuery = None,
                  min_confidence: Confidence = 0) -> list[PathEdge]:
        graph = request.app.state.graph
        get_entity_or_404(graph, id)
        return graph.get_relations(id, rel_types, direction, as_of, min_confidence)

    path_responses = {**missing, 200: {"headers": PATH_HEADERS}}
    @router.get("/paths", responses=path_responses, description=(
        "두 기업 사이의 경로를 방향과 무관하게 최대 10개 반환합니다. 홉 수 오름차순, "
        "score(대표 엣지 confidence의 곱) 내림차순, 노드열 순으로 정렬합니다." + RESULT_COMPLETENESS
    ))
    def paths(request: Request, response: Response, src: str, dst: str, max_hops: Hops = 4,
              rel_types: PathRelTypes = None, as_of: AsOfQuery = None) -> list[Path]:
        graph = request.app.state.graph
        get_entity_or_404(graph, src)
        get_entity_or_404(graph, dst)
        # PathFinder keeps query diagnostics on the instance.
        finder = PathFinder(graph)
        result = finder.find_paths(src, dst, max_hops, rel_types, as_of)
        set_path_headers(response, finder, DEFAULT_PATH_LIMIT)
        return result

    @router.get("/entities/{id}/exposure", responses=path_responses, description=(
        "max_hops 이내의 기업을 최대 100개 반환합니다. 최소 홉 수 오름차순, 같은 홉에서 경로(노드열) 수 "
        "내림차순, entity_id 순으로 정렬합니다. 기업마다 대표 경로는 최대 3개입니다." + RESULT_COMPLETENESS
    ))
    def exposure(request: Request, response: Response, id: str, max_hops: Hops = 3, rel_types: PathRelTypes = None,
                 as_of: AsOfQuery = None, listed_only: bool = True) -> list[ExposureItem]:
        graph = request.app.state.graph
        get_entity_or_404(graph, id)
        finder = PathFinder(graph)
        result = finder.exposure(id, max_hops, rel_types, as_of, listed_only)
        set_path_headers(response, finder, DEFAULT_EXPOSURE_LIMIT)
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
