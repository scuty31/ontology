"""Anthropic tool-use extraction with validated responses and budget controls."""
from __future__ import annotations

from collections.abc import Mapping
from calendar import monthrange
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import re
from time import monotonic, sleep
from typing import Annotated, Literal
from uuid import uuid4

import anthropic
from pydantic import BaseModel, ConfigDict, Field, ValidationError, create_model, field_validator, model_validator

from kgraph.common.config import Settings
from kgraph.common.models import ExtractionActivity
from kgraph.extract.budget import Ledger, Pricing, Usage, ZERO, load_pricing, write_json
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta, annual_report_period

CACHE_ROOT = Path("data/raw/llm")
PROMPTS = Path(__file__).with_name("prompts")
TOOL_NAME = "record_relations"
REQUEST_CONTEXT_VERSION = "ctx1"
_BASE_TYPES = ("GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO")
_SAFE_NAME = re.compile(r"[A-Za-z0-9_.-]+")
DateText = Annotated[str, Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")]
Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$")]


class _RelationFields(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    subject_name: str = Field(min_length=1)
    object_name: str = Field(min_length=1)
    is_anonymous: bool
    creditor_name: str | None
    amount: float | None = Field(allow_inf_nan=False)
    amount_unit_raw: str | None
    currency: Currency | None
    amount_basis: Literal["LIMIT", "BALANCE", "UNSPECIFIED"] | None
    ratio_pct: float | None = Field(ge=0, le=100)
    product: str | None = None
    enhancement_type: Literal["채무보증", "채무인수", "자금보충", "책임준공", "기타"] | None
    start_date: DateText | None
    end_date: DateText | None
    basis_date: DateText | None
    evidence_text: str = Field(min_length=1)
    confidence: float = Field(ge=0, le=1)

    @field_validator("product", mode="before")
    @classmethod
    def _blank_product_is_none(cls, value):
        return None if isinstance(value, str) and not value.strip() else value


def _tool_model(allow_member_of_group: bool) -> type[BaseModel]:
    allowed = (*_BASE_TYPES, "MEMBER_OF_GROUP") if allow_member_of_group else _BASE_TYPES
    relation = create_model("ExtractedRelation", __base__=_RelationFields,
                            rel_type=(Literal[allowed], ...))
    return create_model("RelationToolInput", __config__=ConfigDict(extra="forbid", strict=True),
                        chunk_id=(str, ...), relations=(list[relation], ...))


def tool_schema(allow_member_of_group: bool = False) -> dict:
    return {"name": TOOL_NAME, "description": "Record relationships supported by the filing excerpt.",
            "input_schema": _tool_model(allow_member_of_group).model_json_schema()}


class ExtractionResult(BaseModel):
    chunk_id: str
    model: str | None = None
    prompt_version: str | None = None
    rule_version: str | None = None
    relations: list[dict] = Field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: int = 0
    raw_response_path: Path | None = None
    status: Literal["OK", "FAILED", "BUDGET_STOP", "CREDIT_EXHAUSTED", "ERROR"] = "OK"
    failure_reason: str | None = None
    attempts: int = 0
    cache_hit: bool = False
    usage: Usage = Field(default_factory=Usage)

    @model_validator(mode="after")
    def _check_versions(self):
        ExtractionActivity.check_versions(self.model, self.prompt_version, self.rule_version)
        return self


class Halt(RuntimeError):
    def __init__(self, status: Literal["BUDGET_STOP", "CREDIT_EXHAUSTED", "ERROR"], reason: str):
        self.status = status
        self.reason = reason
        super().__init__(reason)


def read_attr(value, key: str, default=None):
    return value.get(key, default) if isinstance(value, Mapping) else getattr(value, key, default)


def classify_api_error(error: Exception) -> str:
    status = getattr(error, "status_code", None)
    body = getattr(error, "body", None)
    payload = read_attr(body, "error", body)
    message = read_attr(payload, "message", str(error))
    if status == 402 or read_attr(payload, "type") == "billing_error" or (
        status == 400 and "credit balance" in str(message).casefold()
    ):
        return "CREDIT_EXHAUSTED"
    if status in (401, 403):
        return "AUTH_ERROR"
    if status == 429 or (isinstance(status, int) and 500 <= status < 600) or isinstance(
        error, (anthropic.APIConnectionError, ConnectionError, TimeoutError)
    ):
        return "RETRY"
    return "API_ERROR"


def safe_component(value: str) -> str:
    if value in ("", ".", "..") or not _SAFE_NAME.fullmatch(value):
        raise ValueError("Invalid extraction identifier.")
    return value


def _response_data(response) -> dict:
    if isinstance(response, dict):
        return response
    return response.model_dump(mode="json")


class LlmExtractor:
    def __init__(self, settings: Settings, model: str, prompt_version: str, *, client=None,
                 pricing: Pricing | None = None, ledger: Ledger | None = None,
                 allow_member_of_group: bool = False, budget_usd: Decimal | None = None,
                 cache_root: Path = CACHE_ROOT, wait=sleep, run_id: str | None = None,
                 pending_usd: Decimal = ZERO, filings: Mapping[str, FilingMeta] | None = None):
        self.pricing = pricing if pricing is not None else load_pricing()
        self.price = self.pricing.for_model(model)
        self.settings = settings
        self.model = model
        self.prompt_version = safe_component(prompt_version)
        self.prompt = (PROMPTS / f"{self.prompt_version}.md").read_text(encoding="utf-8")
        self._schema = _tool_model(allow_member_of_group)
        self.tool = tool_schema(allow_member_of_group)
        self.allow_member_of_group = allow_member_of_group
        self.filings = filings
        self.request_context = REQUEST_CONTEXT_VERSION if filings is not None else None
        self.ledger = ledger if ledger is not None else Ledger()
        self.cache_root = Path(cache_root)
        self.budget_usd = Decimal(str(budget_usd)) if budget_usd is not None else None
        self.pending_usd = pending_usd
        self.run_id = run_id or uuid4().hex
        self.wait = wait
        self._client = client
        self.spent = ZERO
        self.alerted = False
        self.calls = 0
        self.batch_retries = 0
        self.usage = Usage()
        self._started = False

    @property
    def client(self):
        if self._client is None:
            self.settings.require("anthropic_api_key")
            self._client = anthropic.Anthropic(
                api_key=self.settings.anthropic_api_key.get_secret_value(), max_retries=0,
            )
        return self._client

    def preflight(self) -> None:
        if self._started:
            return
        if self.budget_usd is None or not self.budget_usd.is_finite() or self.budget_usd <= 0:
            raise ValueError("A positive execution budget is required.")
        if self.ledger.total() + self.pending_usd + self.budget_usd > self.pricing.limits.cap_usd:
            raise Halt("ERROR", "CAP_REFUSED")
        self._started = True

    def check_budget(self, maximum: Decimal) -> None:
        if self.budget_usd is None or self.spent + maximum > self.budget_usd:
            raise Halt("BUDGET_STOP", "BUDGET_STOP")
        if self.ledger.total() + self.pending_usd + maximum > self.pricing.limits.cap_usd:
            raise Halt("BUDGET_STOP", "BUDGET_STOP")

    def context_header(self, chunk: Chunk) -> str:
        if self.filings is None:
            return ""
        filing = self.filings.get(chunk.rcept_no)
        period = annual_report_period(filing.report_nm) if filing is not None else None
        if period is None:
            raise ValueError(f"Missing filing context or invalid period: {chunk.rcept_no}")
        year, month = period
        try:
            closing_date = date(year, month, monthrange(year, month)[1])
        except ValueError:
            raise ValueError(f"Invalid filing period: {chunk.rcept_no}") from None
        return (f"보고 회사: {filing.corp_name}\n보고서: {filing.report_nm}\n"
                f"결산일: {closing_date.isoformat()}\n섹션: {chunk.section_id} {chunk.section_title}\n")

    def estimate(self, chunk: Chunk, max_tokens: int | None = None) -> tuple[int, int, str | None]:
        output = max_tokens if max_tokens is not None else (
            self.pricing.large_chunk_max_tokens
            if len(chunk.text) > self.pricing.large_chunk_chars else self.pricing.max_tokens
        )
        output = min(output, self.price.max_output_tokens)
        inputs = self.pricing.estimate_input(self.prompt, self.tool, self.context_header(chunk) + chunk.text)
        tier = self.price.price_tier_max_input_tokens
        if len(chunk.text) > self.pricing.max_input_chars:
            return inputs, output, "CHUNK_TOO_LARGE"
        if inputs + output > self.price.context_tokens:
            return inputs, output, "CONTEXT_LIMIT"
        if tier is not None and inputs > tier:
            return inputs, output, "PRICE_TIER_EXCEEDED"
        return inputs, output, None

    def request(self, chunk: Chunk, max_tokens: int) -> dict:
        content = f"{self.context_header(chunk)}chunk_id: {chunk.chunk_id}\n\n{chunk.text}"
        return {"model": self.model, "system": self.prompt,
                "max_tokens": max_tokens, "messages": [{"role": "user", "content": content}],
                "tools": [self.tool], "tool_choice": {"type": "tool", "name": TOOL_NAME}}

    def cache_path(self, chunk_id: str) -> Path:
        slug = re.sub(r"[^A-Za-z0-9_.-]", "_", self.model)
        return self.cache_root / self.prompt_version / safe_component(slug) / f"{safe_component(chunk_id)}.json"

    def _result(self, chunk_id: str, **kwargs) -> ExtractionResult:
        return ExtractionResult(chunk_id=chunk_id, model=self.model, prompt_version=self.prompt_version, **kwargs)

    def cached(self, chunk_id: str) -> ExtractionResult | None:
        path = self.cache_path(chunk_id)
        if not path.is_file():
            return None
        cached = json.loads(path.read_text(encoding="utf-8"))
        if (cached["model"], cached["prompt_version"], cached["chunk_id"]) != (
            self.model, self.prompt_version, chunk_id,
        ) or cached.get("allow_member_of_group", False) != self.allow_member_of_group or (
            cached.get("request_context") != self.request_context
        ):
            return None
        result = ExtractionResult.model_validate(cached["result"])
        return result.model_copy(update={"cache_hit": True, "attempts": 0, "usage": Usage(),
                                         "input_tokens": 0, "output_tokens": 0, "latency_ms": 0})

    def _parse(self, response: dict, chunk_id: str) -> list[dict]:
        blocks = [part for part in response.get("content", []) if part.get("type") == "tool_use"]
        if response.get("stop_reason") == "max_tokens" or len(blocks) != 1 or blocks[0].get("name") != TOOL_NAME:
            raise ValueError("Missing, unexpected or truncated extraction tool output.")
        parsed = self._schema.model_validate(blocks[0].get("input"))
        if parsed.chunk_id != chunk_id:
            raise ValueError("Tool output does not belong to the request.")
        return parsed.model_dump(mode="json")["relations"]

    def account(self, response: dict, chunk_id: str, *, mode: str = "sync") -> Usage:
        values = response.get("usage")
        if not isinstance(values, dict) or not {"input_tokens", "output_tokens"} <= values.keys():
            raise Halt("ERROR", "MISSING_USAGE")
        usage = Usage.model_validate({k: values.get(k) or 0 for k in Usage.model_fields})
        cost, alerted = self.ledger.record(run_id=self.run_id, mode=mode, price=self.price,
                                           prompt_version=self.prompt_version, chunk_id=chunk_id,
                                           usage=usage, alert_usd=self.pricing.limits.alert_usd)
        self.spent += cost
        self.alerted |= alerted
        self.usage = Usage(**{k: getattr(self.usage, k) + getattr(usage, k) for k in Usage.model_fields})
        return usage

    def save_success(self, response: dict, result: ExtractionResult) -> ExtractionResult:
        path = self.cache_path(result.chunk_id)
        result = result.model_copy(update={"raw_response_path": path})
        write_json(path, {"model": self.model, "prompt_version": self.prompt_version,
                          "chunk_id": result.chunk_id, "allow_member_of_group": self.allow_member_of_group,
                          "request_context": self.request_context,
                          "result": result.model_dump(mode="json", exclude={"rule_version"}),
                          "response": response})
        return result

    def batch_result(self, chunk_id: str, response) -> ExtractionResult:
        data = _response_data(response)
        usage = self.account(data, chunk_id, mode="batch")
        try:
            relations = self._parse(data, chunk_id)
        except (ValueError, ValidationError):
            return self._result(chunk_id, status="FAILED",
                                failure_reason="TRUNCATED" if data.get("stop_reason") == "max_tokens" else "SCHEMA_ERROR",
                                attempts=1, usage=usage, input_tokens=usage.billable_input,
                                output_tokens=usage.output_tokens)
        return self.save_success(data, self._result(chunk_id, relations=relations, attempts=1, usage=usage,
                                                   input_tokens=usage.billable_input, output_tokens=usage.output_tokens))

    def extract(self, chunk: Chunk) -> ExtractionResult:
        self.context_header(chunk)
        cached = self.cached(chunk.chunk_id)
        if cached is not None:
            return cached
        inputs, output, reason = self.estimate(chunk)
        if reason is not None:
            return self._result(chunk.chunk_id, status="FAILED", failure_reason=reason)
        self.preflight()
        started = monotonic()
        attempts = schema_retries = network_retries = 0
        sum_usage = Usage()
        while True:
            try:
                self.check_budget(self.price.cost(inputs, output))
            except Halt as error:
                return self._result(chunk.chunk_id, status=error.status, failure_reason=error.reason,
                                    attempts=attempts, usage=sum_usage,
                                    input_tokens=sum_usage.billable_input, output_tokens=sum_usage.output_tokens)
            client = self.client
            attempts += 1
            self.calls += 1
            try:
                message = client.messages.create(**self.request(chunk, output))
            except Exception as error:
                reason = classify_api_error(error)
                if reason == "RETRY" and network_retries < 2:
                    self.wait(2 ** network_retries)
                    network_retries += 1
                    continue
                status = {"CREDIT_EXHAUSTED": "CREDIT_EXHAUSTED", "AUTH_ERROR": "ERROR"}.get(reason, "FAILED")
                return self._result(chunk.chunk_id, status=status,
                                    failure_reason="API_ERROR" if reason == "RETRY" else reason,
                                    attempts=attempts, usage=sum_usage, input_tokens=sum_usage.billable_input,
                                    output_tokens=sum_usage.output_tokens, latency_ms=int((monotonic()-started)*1000))
            response = _response_data(message)
            usage = self.account(response, chunk.chunk_id)
            sum_usage = Usage(**{k: getattr(sum_usage, k) + getattr(usage, k) for k in Usage.model_fields})
            stats = {"input_tokens": sum_usage.billable_input, "output_tokens": sum_usage.output_tokens,
                     "latency_ms": int((monotonic()-started)*1000), "usage": sum_usage, "attempts": attempts}
            try:
                relations = self._parse(response, chunk.chunk_id)
            except (ValueError, ValidationError):
                truncated = response.get("stop_reason") == "max_tokens"
                retry_output = min(2 * output, self.pricing.retry_max_tokens,
                                   self.price.max_output_tokens) if truncated else output
                if schema_retries or (truncated and retry_output <= output):
                    return self._result(chunk.chunk_id, status="FAILED",
                                        failure_reason="TRUNCATED" if truncated else "SCHEMA_ERROR", **stats)
                inputs, output, reason = self.estimate(chunk, retry_output)
                if reason is not None:
                    return self._result(chunk.chunk_id, status="FAILED", failure_reason=reason, **stats)
                schema_retries += 1
                continue
            return self.save_success(response, self._result(chunk.chunk_id, relations=relations, **stats))

