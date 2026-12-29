"""공통 데이터 모델 (docs/02_features.md 0.4절, v0.2). 인터페이스는 문서 그대로."""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

EntityKind = Literal["ORG", "PERSON", "GROUP", "ANONYMOUS"]
Market = Literal["KOSPI", "KOSDAQ", "KONEX", "UNLISTED", "UNKNOWN"]
GroupCategory = Literal["CROSS_SHAREHOLDING_RESTRICTED", "DISCLOSURE_SUBJECT", "NOT_DESIGNATED", "UNKNOWN"]


class Entity(BaseModel):
    entity_id: str
    kind: EntityKind
    name_ko: str
    name_en: str | None = None
    aliases: list[str] = []
    stock_code: str | None = None
    market: Market = "UNKNOWN"
    induty_code: str | None = None
    corp_reg_no: str | None = None
    biz_reg_no: str | None = None
    is_resolved: bool = True
    evidence_ids: list[str] = []
    controlling_person_name: str | None = None
    group_category: GroupCategory | None = None


SourceType = Literal["DART_API", "DART_DOC", "FTC_API", "DERIVED", "USER"]


class Evidence(BaseModel):
    evidence_id: str
    source_type: SourceType
    rcept_no: str | None
    report_name: str | None
    rcept_dt: date | None
    bsns_year: int | None
    api_endpoint: str | None
    doc_locator: str | None
    snippet: str | None = Field(max_length=500)  # 원문 발췌 최대 500자
    url: str | None
    filer_id: str | None = None
    section_id: str | None = None
    source_text_sha1: str | None = None


RelType = Literal[
    "HOLDS_SHARES",
    "MEMBER_OF_GROUP",
    "GUARANTEES",
    "CREDIT_ENHANCEMENT",
    "SUPPLIES_TO",
]
Method = Literal["STRUCTURED_API", "LLM", "RULE"]
ShareClass = Literal["COMMON", "PREFERRED", "OTHER"]
HolderRole = Literal["LARGEST_SHAREHOLDER", "RELATED_PARTY"]
AmountBasis = Literal["LIMIT", "BALANCE", "UNSPECIFIED"]
EnhancementType = Literal["DEBT_ASSUMPTION", "FUNDING_SUPPLEMENT", "COMPLETION_GUARANTEE", "OTHER"]


class Relation(BaseModel):
    relation_id: str
    rel_type: RelType
    src_id: str
    dst_id: str
    props: dict[str, float | int | str | None] = {}
    basis_date: date
    disclosed_at: date
    valid_to: date | None = None
    method: Method
    confidence: float = Field(ge=0, le=1)
    evidence_ids: list[str] = Field(min_length=1)


EventType = Literal[
    "DEFAULT", "BUSINESS_SUSPENSION", "REHABILITATION_FILING", "DISSOLUTION",
    "CREDITOR_MGMT_START", "CREDITOR_MGMT_END", "LITIGATION",
    "GUARANTEE_DECISION", "USER_HYPOTHETICAL",
]


class Event(BaseModel):
    event_id: str
    event_type: EventType
    entity_id: str
    event_date: date
    disclosed_at: date | None
    summary: str | None = None
    evidence_ids: list[str] = []


FinAccount = Literal[
    "REVENUE", "OPERATING_INCOME", "NET_INCOME",
    "TOTAL_ASSETS", "TOTAL_LIABILITIES", "TOTAL_EQUITY",
]


class FinancialFact(BaseModel):
    fact_id: str
    entity_id: str
    fiscal_year: int
    account: FinAccount
    value_krw: float
    fs_div: Literal["CFS", "OFS"]
    disclosed_at: date
    evidence_ids: list[str] = Field(min_length=1)


class ExtractionActivity(BaseModel):
    extraction_id: str
    model_id: str | None = None
    prompt_version: str | None = None
    pipeline_version: str
    rule_version: str | None = None

    @staticmethod
    def check_versions(model: str | None, prompt_version: str | None, rule_version: str | None,
                       *others: str) -> None:
        """[CR-22] A(규칙만), B(모델·프롬프트·규칙), C(모델·프롬프트) 세 조합만 받는다."""
        if (model is None) != (prompt_version is None) or (model is None and rule_version is None):
            raise ValueError("versions must be rule only, model+prompt+rule, or model+prompt")
        values = [value for value in (model, prompt_version, rule_version, *others) if value is not None]
        if any(not value or "|" in value for value in values):
            raise ValueError("versions must not be empty or contain '|'")

    @model_validator(mode="after")
    def _check_versions(self) -> "ExtractionActivity":
        self.check_versions(self.model_id, self.prompt_version, self.rule_version, self.pipeline_version)
        return self


class ExposureRatio(BaseModel):
    book_value_krw: int
    guarantee_krw: int
    guarantee_krw_by_basis: dict[AmountBasis, int]
    exposure_krw: int
    equity_krw: int | None
    equity_fiscal_year: int | None
    ratio: float | None
    foreign_guarantee_count: int


# ---- 질의 결과 모델 (F-11~F-13, F-17, F-22 공용) ----
class PathEdge(BaseModel):
    relation_id: str
    rel_type: RelType
    src_id: str
    dst_id: str
    traversed: Literal["FORWARD", "BACKWARD"]
    props: dict
    confidence: float
    method: Method
    evidence_ids: list[str]


class Path(BaseModel):
    path_id: str
    node_ids: list[str]
    edges: list[PathEdge]
    hops: int
    score: float | None = None


class ExposureItem(BaseModel):
    entity: Entity
    hops: int
    paths: list[Path]
    side: Literal["UPSTREAM", "DOWNSTREAM", "MIXED"]


class ImpactItem(BaseModel):
    entity: Entity
    direction: Literal["NEGATIVE", "POSITIVE_HYPOTHESIS", "UNCERTAIN"]
    score: float
    hops: int
    best_path: Path | None
    contributions: list[dict]
    rationale: list[str]


class ImpactResult(BaseModel):
    event: Event
    as_of: date
    params: dict
    items: list[ImpactItem]
    limitations: list[str]
    computed_at: datetime
