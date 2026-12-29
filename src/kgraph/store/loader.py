"""그래프 적재기 GraphLoader (F-09). 저장 스키마는 `ontology/neo4j_mapping.md`를 따른다.

- APOC 미사용(D-55): 레이블은 kind별 `SET n:Label` 질의로 붙인다.
- Enterprise 전용 제약 미사용: 필수 속성·타입 검사는 Python에서 한다(거부 사유는 LoadStats.reject_reasons).
- 모든 적재는 멱등(MERGE). 관계는 relation_id 기준.
- valid_to는 수집 단계에서 받지 않고 `compute_valid_to()`가 적재 후 전체 재계산한다(D-30, CR-03).
"""
from __future__ import annotations

import json
import logging
import math
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Iterator, Mapping
from datetime import date
from pathlib import Path
from typing import Any, TypeVar

from neo4j import Driver, GraphDatabase
from pydantic import BaseModel

from kgraph.common.config import Settings
from kgraph.common.models import Entity, Event, Evidence, ExtractionActivity, FinancialFact, Relation

from . import schema

log = logging.getLogger(__name__)

BATCH_SIZE = 2000
LISTED_MARKETS = frozenset({"KOSPI", "KOSDAQ", "KONEX"})
# kind -> kind 전용 레이블 (neo4j_mapping.md 1.1). 허용 목록 밖 문자열은 Cypher에 넣지 않는다.
KIND_LABEL = {
    "ORG": "Organization",
    "PERSON": "Person",
    "GROUP": "BusinessGroup",
    "ANONYMOUS": "AnonymousCounterparty",
}
REL_TYPES = schema.RELATION_TYPES
RESERVED_RELATION_PROPS = {
    "relation_id", "rel_type", "src_id", "dst_id", "basis_date", "disclosed_at",
    "valid_to", "method", "confidence", "evidence_ids",
}
SHARE_CLASSES = frozenset({"COMMON", "PREFERRED", "OTHER"})
HOLDER_ROLES = frozenset({"LARGEST_SHAREHOLDER", "RELATED_PARTY"})
MAX_REJECT_EXAMPLES = 5
EXTRACTION_ID = re.compile(r"ext:[0-9a-f]{16}")
ENHANCEMENT_TYPES = {"DEBT_ASSUMPTION", "FUNDING_SUPPLEMENT", "COMPLETION_GUARANTEE", "OTHER"}
M2_DATE_PROPS = {"start_date", "end_date"}
M2_FLOAT_PROPS = {"amount_orig", "sales_ratio", "purchase_ratio"}
M2_STRING_PROPS = {"currency", "amount_basis", "creditor_name", "enhancement_type", "product", "extraction_id"}

T = TypeVar("T")


class LoadStats(BaseModel):
    inserted: int = 0
    updated: int = 0
    rejected: int = 0
    reject_reasons: dict[str, int] = {}
    reject_examples: dict[str, list[str]] = {}   # 사유별 앞 5건의 id (진단용, 인터페이스 추가 필드)


class ValidToStats(BaseModel):
    closed: int = 0       # 새로 값이 정해졌거나 값이 바뀐 수
    opened: int = 0       # 이전 값이 지워진 수
    unchanged: int = 0


def load_ftc_completeness(path: Path) -> dict[str, dict[str, bool]]:
    """Summarize completeness by endpoint and designation month."""
    completeness: dict[str, dict[str, bool]] = {}
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            months = completeness.setdefault(row["endpoint"], {})
            month = row["presentn_ym"]
            months[month] = months.get(month, True) and row["status"] in {"OK", "EMPTY"}
    return completeness


def _ftc_valid_to(basis: date, months: Mapping[str, bool]) -> date | None:
    current = f"{basis.year:04d}{basis.month:02d}"
    following = min((month for month in months if month > current), default=None)
    if following is None or months[following] is not True:
        return None
    return date(int(following[:4]), int(following[4:]), 1)


def _m2_reject_reason(relation: Relation, activities: Mapping[str, str | None] | set[str],
                      sources: Mapping[str, str | None] | None = None) -> str | None:
    """activities: 활동 ID -> rule_version(집합이면 모두 규칙 버전 없음), sources: 근거 ID -> source_type."""
    props = relation.props
    extraction_id = props.get("extraction_id")
    cited = {(sources or {}).get(ident) for ident in relation.evidence_ids}
    from_text = relation.method == "RULE" and not cited & {"DERIVED", "USER"}  # 원문 규칙 추출(spec 17.7)
    if (relation.method == "LLM" or from_text) != (extraction_id is not None):
        return "extraction_id_rule"
    if from_text and cited != {"DART_DOC"}:
        return "rule_evidence_source"
    if extraction_id is not None:
        if str(extraction_id) not in activities:
            return "extraction_not_found"
        rule_version = activities[str(extraction_id)] if isinstance(activities, Mapping) else None
        if (relation.method == "RULE") != (rule_version is not None):
            return "extraction_activity_mismatch"
    if props.get("amount_krw") is not None and props.get("currency") != "KRW":
        return "amount_krw_non_krw"
    if relation.rel_type == "CREDIT_ENHANCEMENT" and props.get("enhancement_type") not in ENHANCEMENT_TYPES:
        return "missing_enhancement_type"
    return None


def _valid_versions(item: ExtractionActivity) -> bool:
    """모델 검증을 거치지 않은 값(model_copy 등)도 있으므로 세 조합을 다시 본다."""
    versions = (item.model_id, item.prompt_version, item.rule_version)
    try:
        item.check_versions(*versions, item.pipeline_version)
    except ValueError:
        return False
    return all(value.strip() for value in (*versions, item.pipeline_version) if value is not None)


class _Rejects:
    def __init__(self) -> None:
        self.reasons: Counter[str] = Counter()
        self.examples: dict[str, list[str]] = defaultdict(list)

    def add(self, reason: str, ident: str) -> None:
        self.reasons[reason] += 1
        if len(self.examples[reason]) < MAX_REJECT_EXAMPLES:
            self.examples[reason].append(ident)

    @property
    def total(self) -> int:
        return sum(self.reasons.values())

    def stats(self, inserted: int, updated: int) -> LoadStats:
        return LoadStats(inserted=inserted, updated=updated, rejected=self.total,
                         reject_reasons=dict(self.reasons), reject_examples=dict(self.examples))


def _batches(items: Iterable[T], size: int = BATCH_SIZE) -> Iterator[list[T]]:
    buf: list[T] = []
    for it in items:
        buf.append(it)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf


def _native_date(v: Any) -> date | None:
    if v is None:
        return None
    return v.to_native() if hasattr(v, "to_native") else v


def _to_int(v: Any) -> int:
    """정수로 변환. 불가능하면 ValueError."""
    if isinstance(v, bool):
        raise ValueError("bool")
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        if v.is_integer():
            return int(v)
        raise ValueError("non-integral float")
    if isinstance(v, str):
        return int(v.replace(",", "").strip())
    raise ValueError(type(v).__name__)


def next_valid_to(
    items: Iterable[tuple[str, tuple, date, str, date, date]],
) -> dict[str, date | None]:
    """valid_to 계산(순수 함수, v0.1.3). items = (relation_id, 범위 키, basis_date, rcept_no, rcept_dt, disclosed_at).

    범위 키 안 (basis_date, rcept_no) 쌍을 정렬해 관계 쌍 R의 바로 다음 쌍 N이 있으면
    max(N.rcept_dt, disclosed_at), 없으면 None. 관계가 하나도 없는 보고서는 items에 없으므로 N이 되지 않는다.
    """
    items = list(items)
    pairs: dict[tuple, dict[tuple[date, str], date]] = defaultdict(dict)
    for _rid, key, basis, rcept_no, rcept_dt, _disc in items:
        pairs[key][(basis, rcept_no)] = rcept_dt
    order = {k: sorted(v) for k, v in pairs.items()}
    pos = {k: {p: i for i, p in enumerate(v)} for k, v in order.items()}
    out: dict[str, date | None] = {}
    for rid, key, basis, rcept_no, _rcept_dt, disc in items:
        i = pos[key][(basis, rcept_no)] + 1
        if i >= len(order[key]):
            out[rid] = None
        else:
            out[rid] = max(pairs[key][order[key][i]], disc)
    return out


class GraphLoader:
    def __init__(self, settings: Settings, driver: Driver | None = None, database: str | None = None):
        settings.require("neo4j_uri", "neo4j_user", "neo4j_password")
        self._owns_driver = driver is None
        if driver is None:
            driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password.get_secret_value()),  # type: ignore[union-attr]
            )
        self._driver = driver
        self._database = database

    # ------------------------------------------------------------------ 공통
    def close(self) -> None:
        if self._owns_driver:
            self._driver.close()

    def __enter__(self) -> "GraphLoader":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _session(self):  # noqa: ANN202
        return self._driver.session(database=self._database) if self._database else self._driver.session()

    def _run(self, query: str, **params: Any) -> list[dict[str, Any]]:
        with self._session() as s:
            return [r.data() for r in s.run(query, **params)]

    def _existing(self, query: str, ids: list[str]) -> set[str]:
        if not ids:
            return set()
        return {r["id"] for r in self._run(query, ids=ids)}

    def _lookup(self, query: str, ids: list[str]) -> dict[str, str | None]:
        return {r["id"]: r["value"] for r in self._run(query, ids=ids)} if ids else {}

    # ------------------------------------------------------------------ 스키마
    def _fulltext_analyzer(self) -> str:
        names = {r["name"] for r in self._run("CALL db.index.fulltext.listAvailableAnalyzers() YIELD analyzer RETURN analyzer AS name")}
        if schema.FULLTEXT_ANALYZER in names:
            return schema.FULLTEXT_ANALYZER
        log.warning("fulltext 분석기 %s 미지원 -> %s 대체(부분일치는 CONTAINS 사용)",
                    schema.FULLTEXT_ANALYZER, schema.FULLTEXT_FALLBACK_ANALYZER)
        return schema.FULLTEXT_FALLBACK_ANALYZER

    def ensure_schema(self, include_m2: bool = False) -> None:
        """neo4j_mapping.md 4장 DDL 실행(IF NOT EXISTS, 재실행 안전). 전문검색은 cjk 불가 시 대체 분석기."""
        stmts = [*schema.NODE_CONSTRAINT_DDL, *schema.RELATION_UNIQUE_DDL, *schema.NODE_INDEX_DDL,
                 schema.fulltext_ddl(self._fulltext_analyzer()), *schema.RELATION_DDL]
        # include_m2 remains accepted by existing callers. D-71 requires all five constraints.
        with self._session() as s:
            s.run(schema.MIGRATION_DDL).consume()
            indexes = s.run("SHOW INDEXES YIELD name WHERE name IN $names RETURN name",
                            names=sorted(schema.LEGACY_OPTIONAL_INDEXES)).data()
            for name in sorted({row["name"] for row in indexes} & schema.LEGACY_OPTIONAL_INDEXES):
                s.run(f"DROP INDEX {name} IF EXISTS").consume()
            for stmt in stmts:
                s.run(stmt).consume()
            s.run("CALL db.awaitIndexes(300)").consume()

    def resample_indexes(self) -> None:
        """대량 적재 후 인덱스 통계 갱신(D-56 대안). 실패해도 적재 결과에는 영향 없음."""
        try:
            self._run("CALL db.resampleOutdatedIndexes()")
        except Exception as e:  # noqa: BLE001
            log.warning("resampleOutdatedIndexes 실패: %s", type(e).__name__)

    # ------------------------------------------------------------------ 엔터티
    @staticmethod
    def entity_props(e: Entity) -> dict[str, Any]:
        search_text = " ".join(p for p in [e.name_ko, e.name_en, *e.aliases] if p)
        props = {
            "kind": e.kind,
            "name_ko": e.name_ko,
            "name_en": e.name_en,
            "aliases": list(e.aliases),
            "search_text": search_text,
            "stock_code": e.stock_code,
            "market": e.market,
            "induty_code": e.induty_code,
            "ksic_div2": e.induty_code[:2] if e.induty_code else None,
            "corp_reg_no": e.corp_reg_no,
            "biz_reg_no": e.biz_reg_no,
            "is_resolved": e.is_resolved,
            "evidence_ids": list(e.evidence_ids),
        }
        props.update(
            controlling_person_name=e.controlling_person_name if e.kind == "GROUP" else None,
            group_category=e.group_category if e.kind == "GROUP" else None,
        )
        return props

    def load_entities(self, items: Iterable[Entity]) -> LoadStats:
        rej = _Rejects()
        inserted = updated = 0
        for batch in _batches(items):
            rows: dict[str, Entity] = {}
            for e in batch:
                if not e.entity_id or not e.entity_id.strip():
                    rej.add("empty_entity_id", repr(e.name_ko))
                    continue
                if e.kind not in KIND_LABEL:
                    rej.add("unknown_kind", e.entity_id)
                    continue
                if not e.name_ko or not e.name_ko.strip():
                    rej.add("empty_name", e.entity_id)
                    continue
                rows[e.entity_id] = e  # 같은 배치 중복은 뒤의 것이 이김
            existing = self._existing(
                "MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN n.entity_id AS id", list(rows))
            inserted += len(rows) - len(existing)
            updated += len(existing)
            # (kind, listed)별로 레이블 질의를 나눈다. 레이블 문자열은 허용 목록에서만 온다.
            groups: dict[tuple[str, bool], list[dict[str, Any]]] = defaultdict(list)
            for e in rows.values():
                groups[(e.kind, e.kind == "ORG" and e.market in LISTED_MARKETS)].append(
                    {"entity_id": e.entity_id, "props": self.entity_props(e)})
            for (kind, listed), grp in groups.items():
                label = KIND_LABEL[kind]
                other = ", ".join(f"n:{lb}" for k, lb in KIND_LABEL.items() if k != kind)
                listed_clause = "SET n:Listed" if listed else "REMOVE n:Listed"
                self._run(
                    "UNWIND $rows AS row "
                    "MERGE (n:Entity {entity_id: row.entity_id}) "
                    "SET n += row.props "
                    f"SET n:{label} "
                    f"REMOVE {other} "
                    f"{listed_clause}",
                    rows=grp,
                )
        return rej.stats(inserted, updated)

    # ------------------------------------------------------------------ 근거
    def load_evidence(self, items: Iterable[Evidence]) -> LoadStats:
        rej = _Rejects()
        inserted = updated = 0
        for batch in _batches(items):
            rows: dict[str, dict[str, Any]] = {}
            for ev in batch:
                if not ev.evidence_id or not ev.evidence_id.strip():
                    rej.add("empty_evidence_id", repr(ev.rcept_no))
                    continue
                props = ev.model_dump()  # rcept_dt 는 date -> Neo4j DATE, None 은 속성 제거
                props.pop("evidence_id")
                rows[ev.evidence_id] = {"evidence_id": ev.evidence_id, "props": props}
            existing = self._existing(
                "MATCH (n:Evidence) WHERE n.evidence_id IN $ids RETURN n.evidence_id AS id", list(rows))
            inserted += len(rows) - len(existing)
            updated += len(existing)
            self._run(
                "UNWIND $rows AS row MERGE (n:Evidence {evidence_id: row.evidence_id}) SET n += row.props",
                rows=list(rows.values()),
            )
        return rej.stats(inserted, updated)

    # ------------------------------------------------------------------ 관계
    def load_extraction_activities(self, items: Iterable[ExtractionActivity]) -> LoadStats:
        rejected = _Rejects()
        grouped: dict[str, list[ExtractionActivity]] = defaultdict(list)
        for item in items:
            grouped[item.extraction_id].append(item)
        accepted = []
        for ident, group in grouped.items():
            item = group[0]
            if any(other != item for other in group):
                for _ in group:
                    rejected.add("duplicate_extraction_id", ident)
            elif not EXTRACTION_ID.fullmatch(ident):
                rejected.add("invalid_extraction_id", ident)
            elif not _valid_versions(item):
                rejected.add("invalid_props", ident)
            else:
                accepted.append(item)
        inserted = updated = 0
        for batch in _batches(accepted):
            existing = self._existing(
                "MATCH (n:ExtractionActivity) WHERE n.extraction_id IN $ids RETURN n.extraction_id AS id",
                [item.extraction_id for item in batch],
            )
            self._run(
                "UNWIND $rows AS row MERGE (n:ExtractionActivity {extraction_id: row.extraction_id}) "
                "SET n.model_id = row.model_id, n.prompt_version = row.prompt_version, "
                "n.pipeline_version = row.pipeline_version, n.rule_version = row.rule_version",
                rows=[item.model_dump() for item in batch],
            )
            updated += len(existing)
            inserted += len(batch) - len(existing)
        return rejected.stats(inserted, updated)

    @staticmethod
    def relation_props(r: Relation) -> dict[str, Any]:
        """Relation.props -> Neo4j 속성(이름·타입 변환). 부적합하면 ValueError(메시지 = 거부 사유 코드)."""
        src = {key: value for key, value in r.props.items() if key not in RESERVED_RELATION_PROPS}
        src.pop("is_related_party", None)  # v0.2에서 삭제됨(holder_role로 대체)
        out: dict[str, Any] = {}
        if r.rel_type == "HOLDS_SHARES":
            out = {k: None for k in ("share_ratio", "share_count", "book_value_krw", "acquisition_purpose",
                                     "share_class", "holder_role", "holder_relation_raw", "source_row_count")}
            if "shares" in src:   # CR-07
                if "share_count" in src and src["share_count"] != src["shares"] and src["share_count"] is not None:
                    raise ValueError("invalid_props")
                src["share_count"] = src.pop("shares")
            try:
                if src.get("share_ratio") is not None:
                    ratio = float(src.pop("share_ratio"))
                    if not 0 <= ratio <= 100:
                        raise ValueError("invalid_share_ratio")
                    out["share_ratio"] = ratio
                for k in ("share_count", "book_value_krw"):
                    if src.get(k) is not None:
                        out[k] = _to_int(src.pop(k))
                if src.get("source_row_count") is not None:
                    count = _to_int(src.pop("source_row_count"))
                    if count < 2:
                        raise ValueError("invalid_props")
                    out["source_row_count"] = count
            except (TypeError, ValueError) as e:
                raise ValueError(str(e) if str(e) == "invalid_share_ratio" else "invalid_props") from e
            if src.get("share_class") is not None and src["share_class"] not in SHARE_CLASSES:
                raise ValueError("invalid_props")
            if src.get("holder_role") is not None and src["holder_role"] not in HOLDER_ROLES:
                raise ValueError("invalid_props")
        for k, v in src.items():
            if k in ("share_ratio", "share_count", "book_value_krw") and r.rel_type == "HOLDS_SHARES" and v is None:
                continue
            if r.rel_type == "HOLDS_SHARES":
                if isinstance(v, str) and k.endswith("_date"):
                    try:
                        v = date.fromisoformat(v)
                    except ValueError as error:
                        raise ValueError("invalid_props") from error
            elif v is not None:
                try:
                    if k in M2_DATE_PROPS:
                        v = date.fromisoformat(v)
                    elif k == "amount_krw":
                        v = _to_int(v)
                        if not -(2**63) <= v < 2**63:
                            raise ValueError("amount_krw outside Neo4j INTEGER range")
                    elif k in M2_FLOAT_PROPS:
                        v = float(v)
                        if not math.isfinite(v):
                            raise ValueError("non-finite float")
                    elif k in M2_STRING_PROPS:
                        v = str(v)
                except (ValueError, TypeError, OverflowError) as error:
                    raise ValueError("invalid_props") from error
            out[k] = v
        return out

    def load_relations(self, items: Iterable[Relation]) -> LoadStats:
        """evidence_ids가 비었거나 Evidence 노드·끝점 엔터티가 없으면 rejected. valid_to는 받지 않는다."""
        rej = _Rejects()
        inserted = updated = 0
        seen: set[str] = set()
        for batch in _batches(items):
            ev_ids = sorted({e for r in batch for e in r.evidence_ids})
            ent_ids = sorted({x for r in batch for x in (r.src_id, r.dst_id)})
            have_ev = self._existing(
                "MATCH (n:Evidence) WHERE n.evidence_id IN $ids RETURN n.evidence_id AS id", ev_ids)
            # 근거 출처는 RULE 관계만 본다(원문 규칙 추출과 파생·가설의 구분)
            sources = self._lookup(
                "MATCH (n:Evidence) WHERE n.evidence_id IN $ids "
                "RETURN n.evidence_id AS id, n.source_type AS value",
                sorted({e for r in batch if r.method == "RULE" for e in r.evidence_ids}))
            have_ent = self._existing(
                "MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN n.entity_id AS id", ent_ids)
            extraction_ids = sorted({str(r.props["extraction_id"]) for r in batch
                                     if r.method in {"LLM", "RULE"} and r.props.get("extraction_id") is not None})
            have_extractions = self._lookup(
                "MATCH (n:ExtractionActivity) WHERE n.extraction_id IN $ids "
                "RETURN n.extraction_id AS id, n.rule_version AS value", extraction_ids)
            by_type: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
            for r in batch:
                if not r.relation_id:
                    rej.add("empty_relation_id", f"{r.src_id}->{r.dst_id}")
                    continue
                if r.relation_id in seen:
                    rej.add("duplicate_relation_id", r.relation_id)
                    continue
                seen.add(r.relation_id)
                if r.rel_type not in REL_TYPES:
                    rej.add("unknown_rel_type", r.relation_id)
                elif not r.evidence_ids:
                    rej.add("no_evidence", r.relation_id)
                elif any(e not in have_ev for e in r.evidence_ids):
                    rej.add("evidence_not_found", r.relation_id)
                elif r.src_id not in have_ent:
                    rej.add("src_not_found", r.relation_id)
                elif r.dst_id not in have_ent:
                    rej.add("dst_not_found", r.relation_id)
                elif reason := _m2_reject_reason(r, have_extractions, sources):
                    rej.add(reason, r.relation_id)
                else:
                    try:
                        props = self.relation_props(r)
                    except ValueError as e:
                        rej.add(str(e), r.relation_id)
                        continue
                    props.update(
                        basis_date=r.basis_date, disclosed_at=r.disclosed_at, method=r.method,
                        confidence=float(r.confidence), evidence_ids=list(r.evidence_ids),
                    )
                    by_type[r.rel_type][r.relation_id] = {
                        "relation_id": r.relation_id, "src_id": r.src_id, "dst_id": r.dst_id, "props": props}
            for rel_type, rows in by_type.items():
                existing = self._existing(
                    f"MATCH ()-[r:{rel_type}]->() WHERE r.relation_id IN $ids RETURN r.relation_id AS id", list(rows))
                inserted += len(rows) - len(existing)
                updated += len(existing)
                self._run(
                    "UNWIND $rows AS row "
                    "MATCH (s:Entity {entity_id: row.src_id}), (t:Entity {entity_id: row.dst_id}) "
                    f"MERGE (s)-[r:{rel_type} {{relation_id: row.relation_id}}]->(t) "
                    "SET r += row.props",
                    rows=list(rows.values()),
                )
        return rej.stats(inserted, updated)

    # ------------------------------------------------------------------ valid_to (CR-03, neo4j_mapping 6장)
    def compute_valid_to(self, *, ftc_completeness: Mapping[str, Mapping[str, bool]] | None = None) -> ValidToStats:
        """전체 관계의 valid_to 재계산(멱등, 스키마 v0.1.3 규칙).

        범위 키 (filer_id, api_endpoint, rel_type)는 관계의 primary evidence(evidence_ids[0])에서 얻는다.
        범위 키 안 (basis_date, rcept_no) 쌍을 정렬해 바로 다음 쌍 N이 있으면
        valid_to = max(N.rcept_dt, r.disclosed_at), 없으면 valid_to 없음(`next_valid_to` 참조).
        FTC uses the next designation month in the supplied completeness summary.
        """
        rows = self._run(
            "MATCH (:Entity)-[r]->(:Entity) WHERE type(r) IN $types "
            "OPTIONAL MATCH (e:Evidence {evidence_id: r.evidence_ids[0]}) "
            "RETURN type(r) AS rel_type, r.relation_id AS rid, r.method AS method, r.basis_date AS basis_date, "
            "r.disclosed_at AS disclosed_at, "
            "r.valid_to AS valid_to, e.filer_id AS filer_id, e.api_endpoint AS api_endpoint, "
            "e.rcept_dt AS rcept_dt, e.rcept_no AS rcept_no, e.source_type AS source_type",
            types=list(REL_TYPES),
        )
        items: list[tuple[str, tuple, date, str, date, date]] = []
        meta: dict[str, tuple[str, date | None]] = {}
        computed: dict[str, date | None] = {}
        ftc_skipped = False
        for r in rows:
            source = r["source_type"]
            basis = _native_date(r["basis_date"])
            if source == "FTC_API":
                if ftc_completeness is None:
                    ftc_skipped = True
                elif basis and r["api_endpoint"]:
                    computed[r["rid"]] = _ftc_valid_to(basis, ftc_completeness.get(r["api_endpoint"], {}))
                    meta[r["rid"]] = (r["rel_type"], _native_date(r["valid_to"]))
                continue
            if source == "DART_DOC":
                endpoint = "DART_DOC"
            elif source == "DART_API" and r["method"] == "STRUCTURED_API":
                endpoint = r["api_endpoint"]
            else:
                continue
            rcept = _native_date(r["rcept_dt"])
            disclosed = _native_date(r["disclosed_at"])
            if not (r["filer_id"] and endpoint and r["rcept_no"] and basis and rcept and disclosed):
                continue
            key = (r["filer_id"], endpoint, r["rel_type"])
            items.append((r["rid"], key, basis, r["rcept_no"], rcept, disclosed))
            meta[r["rid"]] = (r["rel_type"], _native_date(r["valid_to"]))

        if ftc_skipped:
            log.warning("FTC valid_to unchanged because no completeness summary was supplied")
        computed.update(next_valid_to(items))
        stats = ValidToStats()
        set_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
        clear_rows: dict[str, list[str]] = defaultdict(list)
        for rid, new in computed.items():
            rel_type, old = meta[rid]
            if new == old:
                stats.unchanged += 1
            elif new is None:
                stats.opened += 1
                clear_rows[rel_type].append(rid)
            else:
                stats.closed += 1
                set_rows[rel_type].append({"rid": rid, "vt": new})
        for rel_type, batch_rows in set_rows.items():
            for b in _batches(batch_rows):
                self._run(
                    f"UNWIND $rows AS row MATCH ()-[r:{rel_type} {{relation_id: row.rid}}]->() SET r.valid_to = row.vt",
                    rows=b)
        for rel_type, rids in clear_rows.items():
            for b in _batches(rids):
                self._run(
                    f"UNWIND $rids AS rid MATCH ()-[r:{rel_type} {{relation_id: rid}}]->() REMOVE r.valid_to",
                    rids=b)
        return stats

    # ------------------------------------------------------------------ 이벤트·재무 (M2/M3 잠정 스키마)
    def load_events(self, items: Iterable[Event]) -> LoadStats:
        rej = _Rejects()
        inserted = updated = 0
        for batch in _batches(items):
            have_ev = self._existing(
                "MATCH (n:Evidence) WHERE n.evidence_id IN $ids RETURN n.evidence_id AS id",
                sorted({e for ev in batch for e in ev.evidence_ids}))
            have_ent = self._existing(
                "MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN n.entity_id AS id",
                sorted({ev.entity_id for ev in batch}))
            rows: dict[str, dict[str, Any]] = {}
            for ev in batch:
                if not ev.evidence_ids and ev.event_type != "USER_HYPOTHETICAL":
                    rej.add("no_evidence", ev.event_id)
                elif any(e not in have_ev for e in ev.evidence_ids):
                    rej.add("evidence_not_found", ev.event_id)
                elif ev.entity_id not in have_ent:
                    rej.add("entity_not_found", ev.event_id)
                else:
                    props = ev.model_dump()
                    props.pop("event_id")
                    props.pop("entity_id")
                    rows[ev.event_id] = {"event_id": ev.event_id, "entity_id": ev.entity_id, "props": props}
            existing = self._existing(
                "MATCH (n:Event) WHERE n.event_id IN $ids RETURN n.event_id AS id", list(rows))
            inserted += len(rows) - len(existing)
            updated += len(existing)
            self._run(
                "UNWIND $rows AS row MATCH (e:Entity {entity_id: row.entity_id}) "
                "MERGE (n:Event {event_id: row.event_id}) SET n += row.props "
                "MERGE (n)-[:EVENT_OF]->(e)",
                rows=list(rows.values()),
            )
        return rej.stats(inserted, updated)

    def load_financials(self, items: Iterable[FinancialFact]) -> LoadStats:
        rej = _Rejects()
        inserted = updated = 0
        for batch in _batches(items):
            have_ev = self._existing(
                "MATCH (n:Evidence) WHERE n.evidence_id IN $ids RETURN n.evidence_id AS id",
                sorted({e for f in batch for e in f.evidence_ids}))
            have_ent = self._existing(
                "MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN n.entity_id AS id",
                sorted({f.entity_id for f in batch}))
            rows: dict[str, dict[str, Any]] = {}
            for f in batch:
                ident = f.fact_id
                if not f.evidence_ids:
                    rej.add("no_evidence", ident)
                elif any(e not in have_ev for e in f.evidence_ids):
                    rej.add("evidence_not_found", ident)
                elif f.entity_id not in have_ent:
                    rej.add("entity_not_found", ident)
                else:
                    rows[ident] = f.model_dump()
            counts = self._run(
                """
                UNWIND $rows AS row
                MATCH (e:Entity {entity_id: row.entity_id})
                OPTIONAL MATCH (legacy:FinancialFact {entity_id: row.entity_id,
                    fiscal_year: row.fiscal_year, account: row.account, fs_div: row.fs_div})
                WHERE legacy.fact_id IS NULL
                FOREACH (node IN CASE WHEN legacy IS NULL THEN [] ELSE [legacy] END |
                    SET node.fact_id = row.fact_id)
                WITH DISTINCT row, e
                OPTIONAL MATCH (existing:FinancialFact {fact_id: row.fact_id})
                WITH row, e, existing IS NULL AS created
                MERGE (n:FinancialFact {fact_id: row.fact_id})
                SET n += row
                WITH row, e, n, created
                OPTIONAL MATCH (n)-[old:FACT_OF]->(previous:Entity) WHERE previous <> e
                DELETE old
                WITH DISTINCT row, e, n, created
                MERGE (n)-[:FACT_OF]->(e)
                RETURN count(CASE WHEN created THEN 1 END) AS inserted,
                       count(CASE WHEN NOT created THEN 1 END) AS updated
                """, rows=list(rows.values()))
            inserted += counts[0]["inserted"]
            updated += counts[0]["updated"]
        return rej.stats(inserted, updated)

    # ------------------------------------------------------------------ :Hub
    def apply_hubs(self, hub_ids: Iterable[str]) -> dict[str, Any]:
        """`:Hub` 레이블을 hub_ids의 엔터티에만 부여(나머지에서는 제거). 존재하지 않는 id는 missing으로 보고."""
        ids = sorted(set(hub_ids))
        self._run("MATCH (n:Hub) WHERE NOT n.entity_id IN $ids REMOVE n:Hub", ids=ids)
        found = {r["id"] for r in self._run(
            "MATCH (n:Entity) WHERE n.entity_id IN $ids SET n:Hub RETURN n.entity_id AS id", ids=ids)}
        return {"hubs": len(found), "missing": sorted(set(ids) - found)}

    # ------------------------------------------------------------------ coverage
    def coverage(self) -> dict[str, Any]:
        """F-22 `/meta/coverage`로 그대로 직렬화 가능한 dict(키는 모두 문자열, 값은 int)."""
        def counts(query: str) -> dict[str, int]:
            return {str(r["k"]): int(r["n"]) for r in self._run(query)}

        by_market = counts("MATCH (n:Entity) RETURN coalesce(n.market, 'UNKNOWN') AS k, count(*) AS n")
        by_kind = counts("MATCH (n:Entity) RETURN coalesce(n.kind, 'UNKNOWN') AS k, count(*) AS n")
        by_type = counts("MATCH (:Entity)-[r]->(:Entity) RETURN type(r) AS k, count(*) AS n")
        by_method = counts(
            "MATCH (:Entity)-[r]->(:Entity) RETURN type(r) + '/' + coalesce(r.method, 'UNKNOWN') AS k, count(*) AS n")
        by_year = counts("MATCH (:Entity)-[r]->(:Entity) RETURN toString(r.basis_date.year) AS k, count(*) AS n")
        closed = counts("MATCH (:Entity)-[r]->(:Entity) RETURN CASE WHEN r.valid_to IS NULL THEN 'open' "
                        "ELSE 'closed' END AS k, count(*) AS n")
        singles = {
            "listed_entities": "MATCH (n:Listed) RETURN count(n) AS n",
            "hub_entities": "MATCH (n:Hub) RETURN count(n) AS n",
            "evidence": "MATCH (n:Evidence) RETURN count(n) AS n",
            "events": "MATCH (n:Event) RETURN count(n) AS n",
            "financial_facts": "MATCH (n:FinancialFact) RETURN count(n) AS n",
        }
        extra = {k: int(self._run(q)[0]["n"]) for k, q in singles.items()}
        return {
            "entities": {"total": sum(by_market.values()), "by_market": by_market, "by_kind": by_kind,
                         "listed": extra["listed_entities"], "hub": extra["hub_entities"]},
            "relations": {"total": sum(by_type.values()), "by_type": by_type, "by_method": by_method,
                          "by_year": by_year, "valid_to": closed},
            "evidence": extra["evidence"],
            "events": extra["events"],
            "financial_facts": extra["financial_facts"],
        }


def load_hub_ids(path: Path) -> list[str]:
    """`config/hub_nodes.yaml` 읽기. 형식: `hubs:` 아래 문자열(entity_id) 또는 {entity_id, name, note} 목록."""
    import yaml  # noqa: PLC0415

    path = Path(path)
    if not path.exists():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    ids: list[str] = []
    for item in data.get("hubs") or []:
        ident = item.get("entity_id") if isinstance(item, dict) else item
        if ident is None or not str(ident).strip():
            raise ValueError(f"hub_nodes: entity_id 누락 항목 {item!r}")
        ids.append(str(ident).strip())
    return ids
