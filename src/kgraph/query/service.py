"""그래프 질의 서비스 (F-11). 상위 기능(F-12~F-22)은 이 계층만 통해 Neo4j에 접근한다.

- 질의 근거: `ontology/neo4j_mapping.md` 5장, `ontology/cq_queries/*.cypher`. as_of 규칙은 02_features 0.5절.
- `$as_of` 는 항상 DATE: None 은 `date.today()` 로 바꿔 넘긴다(datetime 이 오면 date 로 자른다).
- 스냅샷 선택(CR-04): (rel_type, src, dst, share_class | 'UNSPECIFIED') 그룹마다
  basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC 첫 건. 평행 출처는 키가 달라 둘 다 나온다.
- M2는 같은 유형·방향·공시 출처에서 최신 보고서에 속한 관계를 모두 반환한다(CR-17).
- 반환 PathEdge.props: 저장명 `share_count` 를 0.4절 이름 `shares` 로 되돌린다(CR-07). 값이 없는 일반 속성은 넣지 않는다.
  basis_date / disclosed_at / valid_to 는 PathEdge 필드에 없으므로 props 에 `datetime.date` 로 항상 담는다(D-73; 열린 관계의 valid_to 는 None).
- 집계(최소 홉, 대표 경로 등)는 하지 않는다(D-32, F-12 몫).
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from datetime import date, datetime
from time import monotonic
from typing import Any, Literal, get_args

from neo4j import GraphDatabase, NotificationDisabledClassification, Query
from neo4j.exceptions import Neo4jError

from kgraph.common.config import Settings, get_settings
from kgraph.common.models import (
    AmountBasis, Entity, Event, EventType, Evidence, ExposureRatio, ExtractionActivity,
    FinancialFact, PathEdge, RelType,
)
from kgraph.query.deadline import RequestTimeout, current_budget, is_database_timeout, remaining

log = logging.getLogger(__name__)

REL_TYPES: tuple[str, ...] = tuple(get_args(RelType))
_REL_UNION = "|".join(REL_TYPES)
_STOCK_CODE_RE = re.compile(r"^[0-9A-Za-z]{6}$")   # 종목코드: 숫자 6자리 + 영숫자 혼합 78건([0-9A-Z]{6}, T-11 발견)
_LUCENE_SPECIAL = re.compile(r'([+\-&|!(){}\[\]^"~*?:\\/])')
_FULLTEXT_NAME = "entity_name_ft"
_CANDIDATE_CAP = 1000   # 부분일치 후보 상한(순위 계산용)

# 관계 속성 중 PathEdge 최상위 필드로 가는 것 / props 로 가는 날짜
_EDGE_FIELDS = {"relation_id", "method", "confidence", "evidence_ids"}
_DATE_PROPS = ("basis_date", "disclosed_at", "valid_to")

_VISIBLE = "r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)"

# 가시성 후 스냅샷 선택(neo4j_mapping.md 5.2). 입력 행: a, r (a는 질의 기준 노드 또는 null 허용 아님)
_SNAPSHOT = (
    "WITH startNode(r) AS s, endNode(r) AS e, type(r) AS t, coalesce(r.share_class, 'UNSPECIFIED') AS sc, "
    "r.holder_role IS NOT NULL AS from_holder_report, r "   # 출처 구분(v0.1.2, D-75): 최대주주현황(holder_role) vs 타법인출자
    "ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC "
    "WITH t, s, e, sc, from_holder_report, collect(r)[0] AS r "
    "WHERE r.confidence >= $min_confidence "
)
_MIXED_SNAPSHOT = (
    "WITH startNode(r) AS s, endNode(r) AS e, type(r) AS t, r "
    "OPTIONAL MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]}) WHERE t <> 'HOLDS_SHARES' "
    "WITH t, s, e, r, "
    "CASE WHEN t = 'HOLDS_SHARES' THEN coalesce(r.share_class, 'UNSPECIFIED') END AS sc, "
    "CASE WHEN t = 'HOLDS_SHARES' THEN r.holder_role IS NOT NULL END AS from_holder_report, "
    "CASE WHEN t <> 'HOLDS_SHARES' THEN coalesce(ev.filer_id, ev.source_type) END AS source_key "
    "ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC "
    "WITH t, s, e, sc, from_holder_report, source_key, collect(r) AS relations "
    "UNWIND CASE WHEN t = 'HOLDS_SHARES' THEN [relations[0]] ELSE "
    "[item IN relations WHERE item.basis_date = relations[0].basis_date "
    "AND item.disclosed_at = relations[0].disclosed_at] END AS r "
    "WITH t, s, e, sc, r WHERE r.confidence >= $min_confidence "
)
_EDGE_RETURN = (
    "RETURN t AS rel_type, s.entity_id AS src_id, e.entity_id AS dst_id, properties(r) AS props "
    "ORDER BY rel_type, src_id, dst_id, sc, r.relation_id "
)
_FINANCIAL_PREFERENCE = (
    "CASE f.fs_div WHEN 'CFS' THEN 0 ELSE 1 END, f.disclosed_at DESC, f.fact_id ASC"
)


@dataclass(frozen=True)
class RelationPage:
    items: list[PathEdge]
    total: int               # 자르기 전 건수
    total_is_lower_bound: bool = False


def _py(v: Any) -> Any:
    """neo4j.time.Date/DateTime -> datetime.date, 리스트는 재귀."""
    if hasattr(v, "to_native"):
        n = v.to_native()
        return n.date() if isinstance(n, datetime) else n
    if isinstance(v, list):
        return [_py(x) for x in v]
    return v


def _as_date(as_of: date | None) -> date:
    if as_of is None:
        return date.today()
    if isinstance(as_of, datetime):
        return as_of.date()
    return as_of


def _lucene_phrase(q: str) -> str:
    return '"' + _LUCENE_SPECIAL.sub(r"\\\1", q) + '"'


class GraphService:
    def __init__(self, settings: Settings | None = None, driver: Any = None, database: str | None = None):
        settings = settings or get_settings()
        settings.require("neo4j_uri", "neo4j_user", "neo4j_password")
        self._owns_driver = driver is None
        if driver is None:
            driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password.get_secret_value()),  # type: ignore[union-attr]
                # M1에는 없는 관계 유형·속성 경고(01N51/01N52) 억제: UNRECOGNIZED 분류만 끈다(neo4j_mapping 4.4)
                notifications_disabled_classifications=[NotificationDisabledClassification.UNRECOGNIZED],
            )
        self._driver = driver
        self._database = database

    # ------------------------------------------------------------------ 공통
    def close(self) -> None:
        if self._owns_driver:
            self._driver.close()

    def __enter__(self) -> "GraphService":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _run(self, query: str, **params: Any) -> list[dict[str, Any]]:
        left = remaining()
        if left is not None and left <= 0:
            raise RequestTimeout("Request deadline exhausted before sending a graph query")
        budget = current_budget()
        session = self._driver.session(database=self._database) if self._database else self._driver.session()
        with session as s:
            database_query = query
            if left is not None:
                left = remaining()
                if left <= 0:
                    raise RequestTimeout("Request deadline exhausted before sending a graph query")
                database_query = Query(query, timeout=left, metadata={"app": "kgraph-api",
                                                                      "request_id": budget.request_id})
            started = monotonic()
            if budget is not None:
                budget.query_count += 1
                budget.last_query_text = query
            try:
                return [r.data() for r in s.run(database_query, **params)]
            except Neo4jError as error:
                if is_database_timeout(error):
                    raise RequestTimeout("Database ended the graph query at its deadline") from error
                raise
            finally:
                if budget is not None:
                    budget.last_query_ms = (monotonic() - started) * 1000

    @staticmethod
    def _entity(props: dict[str, Any]) -> Entity:
        data = {k: props.get(k) for k in Entity.model_fields if props.get(k) is not None}
        return Entity(**data)

    @staticmethod
    def _edge(rec: dict[str, Any], traversed: str = "FORWARD") -> PathEdge:
        raw = dict(rec["props"])
        props: dict[str, Any] = {}
        for k, v in raw.items():
            if k in _EDGE_FIELDS or v is None:
                continue
            if k == "share_count":   # CR-07: 저장명 -> 0.4절 이름
                k = "shares"
            props[k] = _py(v)
        for k in _DATE_PROPS:   # D-73: 시점 키는 항상 존재, 열린 관계의 valid_to 는 None
            props.setdefault(k, None)
        return PathEdge(
            relation_id=raw["relation_id"], rel_type=rec["rel_type"], src_id=rec["src_id"], dst_id=rec["dst_id"],
            traversed=traversed, props=props, confidence=raw["confidence"], method=raw["method"],
            evidence_ids=list(raw.get("evidence_ids") or []),
        )

    @staticmethod
    def _check_rel_types(rel_types: list[RelType] | None) -> str:
        if not rel_types:
            return _REL_UNION
        bad = [t for t in rel_types if t not in REL_TYPES]
        if bad:
            raise ValueError(f"unknown rel_type: {bad}")
        return "|".join(dict.fromkeys(rel_types))

    # ------------------------------------------------------------------ 검색·단건
    def search_entities(self, query: str, limit: int = 10, listed_only: bool = False) -> list[Entity]:
        """이름(name_ko/name_en/aliases) 부분일치·전문검색 + 종목코드 정확 일치.

        순위: 종목코드 일치 > 이름 완전 일치 > 이름 접두 > 부분일치 > 전문검색만 일치. 같은 순위에서는 상장사 우선,
        전문검색 점수, 짧은 이름, entity_id 순(결정론).
        """
        q = (query or "").strip()
        if not q or limit <= 0:
            return []
        limit = min(int(limit), 1000)   # D-73
        ql = q.lower()
        cands: dict[str, dict[str, Any]] = {}
        flt = "AND n:Listed " if listed_only else ""

        if _STOCK_CODE_RE.match(q):
            for r in self._run(f"MATCH (n:Entity {{stock_code: $code}}) WHERE true {flt}RETURN properties(n) AS p",
                               code=q.upper()):
                cands[r["p"]["entity_id"]] = {"p": r["p"], "code": True, "score": 0.0}

        for r in self._run(
            f"MATCH (n:Entity) WHERE toLower(n.search_text) CONTAINS $q {flt}"
            f"RETURN properties(n) AS p "
            f"ORDER BY (CASE WHEN toLower(n.name_ko) = $q THEN 0 WHEN toLower(n.name_ko) STARTS WITH $q THEN 1 ELSE 2 END), "
            f"(CASE WHEN n.market IN ['KOSPI','KOSDAQ','KONEX'] THEN 0 ELSE 1 END), "
            f"size(coalesce(n.name_ko, '')), n.entity_id LIMIT {_CANDIDATE_CAP}", q=ql):
            cands.setdefault(r["p"]["entity_id"], {"p": r["p"], "code": False, "score": 0.0})

        try:
            ft = self._run(
                f"CALL db.index.fulltext.queryNodes('{_FULLTEXT_NAME}', $q) YIELD node AS n, score "
                f"WHERE true {flt}RETURN properties(n) AS p, score LIMIT {_CANDIDATE_CAP}", q=_lucene_phrase(q))
        except Neo4jError as e:   # 인덱스 없음·질의 구문 오류: 부분일치 결과만 사용
            if is_database_timeout(e):
                raise
            log.warning("fulltext 검색 실패(%s) - 부분일치 결과만 사용", getattr(e, "code", type(e).__name__))
            ft = []
        for r in ft:
            c = cands.setdefault(r["p"]["entity_id"], {"p": r["p"], "code": False, "score": 0.0})
            c["score"] = max(c["score"], float(r["score"]))

        def tier(c: dict[str, Any]) -> int:
            p = c["p"]
            if c["code"]:
                return 0
            names = [x.lower() for x in [p.get("name_ko"), p.get("name_en"), *(p.get("aliases") or [])] if x]
            if ql in names:
                return 1
            if any(x.startswith(ql) for x in names):
                return 2
            if ql in (p.get("search_text") or "").lower():
                return 3
            return 4

        ranked = sorted(
            cands.values(),
            key=lambda c: (tier(c), 0 if c["p"].get("market") in ("KOSPI", "KOSDAQ", "KONEX") else 1,
                           -c["score"], len(c["p"].get("name_ko") or ""), c["p"]["entity_id"]))
        return [self._entity(c["p"]) for c in ranked[:limit]]

    def get_entity(self, entity_id: str) -> Entity | None:
        rows = self._run("MATCH (n:Entity {entity_id: $id}) RETURN properties(n) AS p", id=entity_id)
        return self._entity(rows[0]["p"]) if rows else None

    def get_industry_peers(self, entity_id: str, limit: int | None = None) -> list[Entity]:
        """[CQ-09, 인터페이스 확장] 같은 KSIC 중분류(ksic_div2) 상장사(자기 자신 제외), name_ko -> entity_id 오름차순(D-73)."""
        lim = f" LIMIT {int(limit)}" if limit else ""
        rows = self._run(
            "MATCH (x:Entity {entity_id: $id}) WHERE x.ksic_div2 IS NOT NULL "
            "MATCH (peer:Listed {ksic_div2: x.ksic_div2}) WHERE peer <> x "
            f"RETURN properties(peer) AS p ORDER BY peer.name_ko, peer.entity_id{lim}", id=entity_id)
        return [self._entity(r["p"]) for r in rows]

    # ------------------------------------------------------------------ 관계
    def get_relations(self, entity_id: str, rel_types: list[RelType] | None = None,
                      direction: Literal["OUT", "IN", "BOTH"] = "BOTH", as_of: date | None = None,
                      min_confidence: float = 0.0, limit: int = 200) -> list[PathEdge]:
        return self.get_relations_page(entity_id, rel_types, direction, as_of, min_confidence, limit).items

    def get_relations_page(self, entity_id: str, rel_types: list[RelType] | None = None,
                           direction: Literal["OUT", "IN", "BOTH"] = "BOTH", as_of: date | None = None,
                           min_confidence: float = 0.0, limit: int = 200) -> RelationPage:
        """목록(앞에서 limit건)과 자르기 전 건수를 질의 한 번으로 얻는다(F-22)."""
        if int(limit) < 0:
            raise ValueError(f"limit must be 0 or more: {limit!r}")
        if direction not in ("OUT", "IN", "BOTH"):
            raise ValueError(f"direction must be OUT/IN/BOTH: {direction!r}")
        types = self._check_rel_types(rel_types)
        pat = {"OUT": f"(a)-[r:{types}]->(b)", "IN": f"(a)<-[r:{types}]-(b)", "BOTH": f"(a)-[r:{types}]-(b)"}[direction]
        match = f"MATCH (a:Entity {{entity_id: $id}}) MATCH {pat} WHERE b:Entity AND {_VISIBLE} "
        selection = f"{_SNAPSHOT}" if types == "HOLDS_SHARES" else f"{_MIXED_SNAPSHOT}"
        # 정렬은 _EDGE_RETURN 과 같다. 건수를 세려면 자르기 전에 모아야 하므로 LIMIT 대신 목록을 자른다.
        result = self._run(
            f"{match}{selection}"
            "WITH t, s, e, sc, r ORDER BY t, s.entity_id, e.entity_id, sc, r.relation_id "
            "WITH collect({t: t, s: s, e: e, r: r}) AS matched "
            "RETURN size(matched) AS total, [m IN matched[..$limit] | "
            "{rel_type: m.t, src_id: m.s.entity_id, dst_id: m.e.entity_id, props: properties(m.r)}] AS rows",
            id=entity_id, as_of=_as_date(as_of), min_confidence=float(min_confidence), limit=int(limit))
        if not result:
            return RelationPage(items=[], total=0)
        items = [self._edge(r, "FORWARD" if r["src_id"] == entity_id else "BACKWARD") for r in result[0]["rows"]]
        return RelationPage(items=items, total=result[0]["total"])

    def get_relation(self, relation_id: str) -> PathEdge | None:
        """[CQ-06, 인터페이스 확장] relation_id 로 단건 조회. as_of 없음: 종료된 스냅샷도 조회(valid_to가 props에 표시)."""
        rows = self._run(
            f"MATCH (s:Entity)-[r:{_REL_UNION}]->(e:Entity) WHERE r.relation_id = $rid "
            "RETURN type(r) AS rel_type, s.entity_id AS src_id, e.entity_id AS dst_id, properties(r) AS props LIMIT 1",
            rid=relation_id)
        return self._edge(rows[0]) if rows else None

    def subgraph(self, entity_ids: list[str], as_of: date | None = None) -> tuple[list[Entity], list[PathEdge]]:
        """주어진 엔터티들과 그들 사이에 as_of 시점에 보이는 관계(스냅샷 선택 적용). 없는 ID는 무시."""
        ids = list(dict.fromkeys(entity_ids))
        if not ids:
            return [], []
        ents = self._run("MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN properties(n) AS p ORDER BY n.entity_id",
                         ids=ids)
        rows = self._run(
            f"MATCH (a:Entity)-[r:{_REL_UNION}]->(b:Entity) WHERE a.entity_id IN $ids AND b.entity_id IN $ids "
            f"AND {_VISIBLE} {_MIXED_SNAPSHOT}{_EDGE_RETURN}",
            ids=ids, as_of=_as_date(as_of), min_confidence=0.0)
        return [self._entity(r["p"]) for r in ents], [self._edge(r) for r in rows]

    # ------------------------------------------------------------------ 근거·재무·이벤트
    def get_evidence(self, evidence_ids: list[str]) -> list[Evidence]:
        """입력 순서대로 반환(중복 제거). 없는 ID는 건너뛴다."""
        ids = list(dict.fromkeys(evidence_ids))
        if not ids:
            return []
        rows = self._run("MATCH (ev:Evidence) WHERE ev.evidence_id IN $ids RETURN properties(ev) AS p", ids=ids)
        by_id = {r["p"]["evidence_id"]: r["p"] for r in rows}
        out = []
        for i in ids:
            p = by_id.get(i)
            if p is not None:
                out.append(Evidence(**{k: _py(p.get(k)) for k in Evidence.model_fields}))
        return out

    def get_financials(self, entity_id: str, years: list[int] | None = None,
                       as_of: date | None = None) -> list[FinancialFact]:
        """조회 시점에 공개된 연도·계정별 재무 사실. 연결재무제표를 우선한다."""
        rows = self._run(
            "MATCH (f:FinancialFact {entity_id: $id}) "
            "WHERE f.disclosed_at <= $as_of AND ($years IS NULL OR f.fiscal_year IN $years) "
            "WITH f.fiscal_year AS fiscal_year, f.account AS account, f "
            f"ORDER BY {_FINANCIAL_PREFERENCE} "
            "WITH fiscal_year, account, head(collect(f)) AS f "
            "RETURN properties(f) AS p ORDER BY fiscal_year, account",
            id=entity_id, years=list(years) if years is not None else None, as_of=_as_date(as_of))
        return [FinancialFact(**{k: _py(r["p"].get(k)) for k in FinancialFact.model_fields}) for r in rows]

    def get_extraction_activity(self, extraction_id: str) -> ExtractionActivity | None:
        rows = self._run("MATCH (a:ExtractionActivity {extraction_id: $id}) RETURN properties(a) AS p",
                         id=extraction_id)
        return ExtractionActivity.model_validate(rows[0]["p"]) if rows else None

    def get_exposure_ratio(self, entity_id: str, counterparty_id: str,
                           as_of: date | None = None) -> ExposureRatio:
        rows = self._run(
            "MATCH (x:Entity {entity_id: $id}), (z:Entity {entity_id: $target}) "
            "CALL (x, z) { "
            "MATCH (x)-[r:HOLDS_SHARES]->(z) WHERE r.holder_role IS NULL AND r.book_value_krw IS NOT NULL "
            f"AND {_VISIBLE} {_SNAPSHOT}"
            "RETURN coalesce(sum(r.book_value_krw), 0) AS book_value_krw "
            "} "
            "CALL (x, z) { "
            "MATCH (x)-[r:GUARANTEES]->(z) "
            f"WHERE {_VISIBLE} AND r.amount_orig IS NOT NULL "
            "MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]}) WHERE ev.filer_id = $id "
            "WITH r ORDER BY r.basis_date DESC, r.disclosed_at DESC "
            "WITH collect(r) AS guarantees "
            "RETURN [r IN guarantees WHERE r.basis_date = guarantees[0].basis_date "
            "AND r.disclosed_at = guarantees[0].disclosed_at | "
            "{amount_krw: r.amount_krw, amount_basis: r.amount_basis}] AS latest "
            "} "
            "CALL (x) { "
            "MATCH (x)<-[:FACT_OF]-(f:FinancialFact {account: 'TOTAL_EQUITY'}) WHERE f.disclosed_at <= $as_of "
            f"WITH f ORDER BY f.fiscal_year DESC, {_FINANCIAL_PREFERENCE} "
            "WITH head(collect(f)) AS f RETURN f.value_krw AS equity_krw, f.fiscal_year AS equity_fiscal_year "
            "} "
            "RETURN book_value_krw, latest, equity_krw, equity_fiscal_year",
            id=entity_id, target=counterparty_id, as_of=_as_date(as_of), min_confidence=0.0,
        )
        row = rows[0] if rows else {}
        by_basis: dict[AmountBasis, int] = {"LIMIT": 0, "BALANCE": 0, "UNSPECIFIED": 0}
        foreign = 0
        for guarantee in row.get("latest", []):
            amount = guarantee["amount_krw"]
            if amount is None:
                foreign += 1
                continue
            basis = guarantee["amount_basis"] or "UNSPECIFIED"
            by_basis[basis] += amount
        book_value = row.get("book_value_krw", 0)
        guarantee_total = sum(by_basis.values())
        exposure = book_value + guarantee_total
        equity = row.get("equity_krw")
        return ExposureRatio(book_value_krw=book_value, guarantee_krw=guarantee_total,
                             guarantee_krw_by_basis=by_basis, exposure_krw=exposure,
                             equity_krw=equity, equity_fiscal_year=row.get("equity_fiscal_year"),
                             ratio=exposure / equity if equity is not None and equity > 0 else None,
                             foreign_guarantee_count=foreign)

    def get_events(self, entity_id: str | None = None, since: date | None = None,
                   types: list[EventType] | None = None) -> list[Event]:
        """M1 적재분이 없으면 빈 리스트. event_date 내림차순, event_id 오름차순. since 는 event_date >= since."""
        rows = self._run(
            "MATCH (n:Event)-[:EVENT_OF]->(e:Entity) "
            "WHERE ($id IS NULL OR e.entity_id = $id) AND ($since IS NULL OR n.event_date >= $since) "
            "AND ($types IS NULL OR n.event_type IN $types) "
            "RETURN properties(n) AS p, e.entity_id AS entity_id ORDER BY n.event_date DESC, n.event_id",
            id=entity_id, since=since, types=list(types) if types is not None else None)
        out = []
        for r in rows:
            p = r["p"]
            out.append(Event(event_id=p["event_id"], event_type=p["event_type"], entity_id=r["entity_id"],
                             event_date=_py(p["event_date"]), disclosed_at=_py(p.get("disclosed_at")),
                             summary=p.get("summary"), evidence_ids=list(p.get("evidence_ids") or [])))
        return out
