"""Validate and normalize F-15 candidates into F-09 interchange records."""
from __future__ import annotations

import json
import math
from calendar import monthrange
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, DecimalException
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, PrivateAttr, PositiveInt, field_validator

from kgraph.common.ids import llm_merge_key, make_anonymous_id, make_evidence_id, make_extraction_id, make_relation_id
from kgraph.common.io import write_jsonl
from kgraph.common.models import Entity, Evidence, ExtractionActivity, Relation
from kgraph.extract.budget import write_json
from kgraph.extract.llm import ExtractionResult, _RelationFields
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta, annual_report_period
from kgraph.ingest.dart.ownership import EntityRef
from kgraph.resolve.resolver import Resolver

PIPELINE_VERSION = "f16-0.2.0"
DEFAULT_POLICY = Path("config/extract_policy.yaml")
REVIEW_REASONS = ("LOW_CONFIDENCE", "UNKNOWN_UNIT", "CURRENCY_CONFLICT", "RELATION_ID_CONFLICT", "SELF_REFERENCE")
ENHANCEMENTS = {
    "채무인수": "DEBT_ASSUMPTION",
    "자금보충": "FUNDING_SUPPLEMENT",
    "책임준공": "COMPLETION_GUARANTEE",
    "기타": "OTHER",
}
RULE_ONLY, LLM_COLUMNS, LLM_ONLY = 0, 1, 2  # representative route order A > B > C (spec 17.5)
# Values outside the merge key: only the representative candidate's value survives a merge.
UNKEYED_PROPS = ("amount_basis", "enhancement_type", "product", "purchase_ratio", "sales_ratio")


class ExtractPolicy(BaseModel):
    """Bump both pipeline versions when changing rules or policy values."""

    pipeline_version: str
    min_confidence: float = Field(default=0.6, ge=0, le=1)
    allow_member_of_group: bool = False
    review_reasons: tuple[str, ...] = REVIEW_REASONS
    units: dict[str, tuple[str, PositiveInt]]
    row_currency_units: dict[str, dict[str, PositiveInt]] = Field(default_factory=dict)
    self_reference_names: tuple[str, ...] = ()

    @field_validator("pipeline_version")
    @classmethod
    def check_version(cls, value: str) -> str:
        if value != PIPELINE_VERSION:
            raise ValueError("pipeline_version must equal PIPELINE_VERSION")
        return value

    @field_validator("allow_member_of_group")
    @classmethod
    def check_group_policy(cls, value: bool) -> bool:
        if value:
            raise ValueError("Q7 (b) path not implemented")
        return value


def load_policy(path: Path = DEFAULT_POLICY) -> ExtractPolicy:
    return ExtractPolicy.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


class PostprocessOutput(BaseModel):
    relations: list[Relation] = Field(default_factory=list)
    entities: list[Entity] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    dropped: list[dict] = Field(default_factory=list)
    extraction_activities: list[ExtractionActivity] = Field(default_factory=list)
    _review: list[dict] = PrivateAttr(default_factory=list)
    _observations: Counter = PrivateAttr(default_factory=Counter)
    _ratio_mismatch_ids: set[str] = PrivateAttr(default_factory=set)
    # Merge losses, recorded only for groups with at least one rule candidate
    _merged_ids: list[str] = PrivateAttr(default_factory=list)
    _discarded_activities: list[dict] = PrivateAttr(default_factory=list)
    _discarded_values: list[dict] = PrivateAttr(default_factory=list)
    _lost_enhancements: list[dict] = PrivateAttr(default_factory=list)


class CandidateFields(_RelationFields):
    rel_type: str
    product: str | None = None


class _Drop(ValueError):
    def __init__(self, reason: str, detail: str):
        super().__init__(detail)
        self.reason = reason


@dataclass(frozen=True)
class _Candidate:
    relation: Relation
    evidence: Evidence
    entities: tuple[Entity, ...]
    merge_key: str
    raw: dict
    chunk_id: str
    ratio_mismatch: bool
    route: int


def _route(result: ExtractionResult) -> int:
    if result.rule_version is None:
        return LLM_ONLY
    return RULE_ONLY if result.model is None else LLM_COLUMNS


def _normalize(text: str) -> str:
    return " ".join(text.split())


def _self_ref_key(name: str) -> str:
    text = "".join(name.split())
    for left, right in (("(", ")"), ("（", "）")):
        if len(text) >= 2 and text[0] == left and text[-1] == right:
            return text[1:-1]
    return text


def _is_self_reference(name: str, names: tuple[str, ...]) -> bool:
    return _self_ref_key(name) in {_self_ref_key(item) for item in names}


def _json_key(item: dict) -> str:
    return json.dumps(item, sort_keys=True, ensure_ascii=False, default=str)


def _drop(out: PostprocessOutput, policy: ExtractPolicy, reason: str, detail: str,
          chunk_id: str, rcept_no: str | None = None, raw: dict | None = None) -> None:
    raw = raw or {}
    item = {
        "reason": reason,
        "chunk_id": chunk_id,
        "rcept_no": rcept_no,
        "rel_type": raw.get("rel_type"),
        "subject_name": raw.get("subject_name"),
        "object_name": raw.get("object_name"),
        "detail": detail,
    }
    out.dropped.append(item)
    if reason in policy.review_reasons:
        out._review.append({**item, "candidate": {
            **raw, "evidence_text": str(raw.get("evidence_text", ""))[:200],
        }})


def _amount(fields: CandidateFields, policy: ExtractPolicy) -> dict:
    if fields.amount is None:
        return {}
    unit = _normalize(fields.amount_unit_raw or "").replace(" ", "")
    if unit in policy.units:
        unit_currency, multiplier = policy.units[unit]
        currency = fields.currency or unit_currency
        if currency != unit_currency:
            raise _Drop("CURRENCY_CONFLICT", f"{currency} / {unit_currency}")
    else:
        currency = fields.currency
        multiplier = policy.row_currency_units.get(unit, {}).get(currency) if currency else None
        if multiplier is None:
            detail = f"{unit} / {currency or 'missing currency'}" if unit in policy.row_currency_units else unit
            raise _Drop("UNKNOWN_UNIT", detail)
    amount = Decimal(str(fields.amount)) * multiplier
    amount_orig = float(amount)
    if not math.isfinite(amount_orig):
        raise ValueError("normalized amount must be finite")
    props = {"amount_orig": amount_orig, "currency": currency,
             "amount_basis": fields.amount_basis or "UNSPECIFIED"}
    if currency == "KRW":
        props["amount_krw"] = int(amount)
    return props


def _resolve(resolver: Resolver, name: str, filer_id: str) -> tuple[str, float, Entity | None]:
    match = resolver.resolve(EntityRef(corp_code=None, name_raw=name, kind_hint=None),
                             context_corp_code=filer_id)
    entity = None
    score = match.score
    if getattr(match, "method", None) == "UNRESOLVED" or match.entity_id.startswith("UNR:"):
        score = 1.0  # F-16 (4): unresolved endpoints are not a confidence penalty
    if match.entity_id.startswith("UNR:"):
        entity = Entity(entity_id=match.entity_id, kind=match.kind, name_ko=match.name_clean or name,
                        is_resolved=False)
    return match.entity_id, score, entity


def _candidate(raw: dict, chunk: Chunk, filing: FilingMeta, basis: date, extraction_id: str,
               route: int, resolver: Resolver, policy: ExtractPolicy, observations: Counter) -> _Candidate:
    text = raw.get("evidence_text")
    if isinstance(text, str) and (not _normalize(text) or _normalize(text) not in _normalize(chunk.text)):
        raise _Drop("NO_EVIDENCE_MATCH", "candidate evidence absent from normalized chunk")
    ratio = raw.get("ratio_pct")
    if type(ratio) in (float, int) and math.isfinite(ratio) and not 0 <= ratio <= 100:
        observations["ratio_out_of_range"] += 1
        fields = CandidateFields.model_validate({**raw, "ratio_pct": None})
    else:
        fields = CandidateFields.model_validate(raw)
    rel_type = fields.rel_type
    if rel_type in {"HOLDS_SHARES", "MEMBER_OF_GROUP"}:
        raise _Drop("REL_TYPE_NOT_ALLOWED", rel_type)
    if rel_type not in {"GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO"}:
        raise ValueError("unknown relation type")
    props = _amount(fields, policy)
    filer = filing.corp_code
    for side, name in (("subject", fields.subject_name), ("object", fields.object_name)):
        if _is_self_reference(name, policy.self_reference_names):
            raise _Drop("SELF_REFERENCE", side)
    src, src_score, src_entity = _resolve(resolver, fields.subject_name, filer)
    if fields.is_anonymous:
        dst = make_anonymous_id(filer, fields.object_name)
        dst_score = 1.0
        dst_entity = Entity(entity_id=dst, kind="ANONYMOUS", name_ko=fields.object_name)
    else:
        dst, dst_score, dst_entity = _resolve(resolver, fields.object_name, filer)
    if src == dst:
        raise _Drop("SELF_RELATION", "identical resolved endpoints")
    start = date.fromisoformat(fields.start_date) if fields.start_date else None
    end = date.fromisoformat(fields.end_date) if fields.end_date else None
    if start and end and start > end:
        raise ValueError("start_date after end_date")
    if fields.basis_date and date.fromisoformat(fields.basis_date) != basis:
        observations["llm_basis_date_differs"] += 1
    ratio_mismatch = False
    creditor = None
    if rel_type == "SUPPLIES_TO":
        if fields.enhancement_type is not None:
            observations["enhancement_type_ignored"] += 1
        if fields.product is not None:
            props["product"] = fields.product
        if fields.ratio_pct is not None:
            if filer == src:
                props["sales_ratio"] = fields.ratio_pct
            elif filer == dst:
                props["purchase_ratio"] = fields.ratio_pct
            else:
                observations["ratio_filer_mismatch"] += 1
                ratio_mismatch = True
    else:
        if fields.enhancement_type == "채무보증":
            rel_type = "GUARANTEES"
        elif fields.enhancement_type is not None:
            rel_type = "CREDIT_ENHANCEMENT"
            props["enhancement_type"] = ENHANCEMENTS[fields.enhancement_type]
        elif rel_type == "CREDIT_ENHANCEMENT":
            raise ValueError("missing enhancement_type")
        if fields.ratio_pct is not None:
            observations["ratio_ignored"] += 1
        creditor = fields.creditor_name
        if creditor is not None:
            props["creditor_name"] = creditor
    for key, value in (("start_date", start), ("end_date", end)):
        if value is not None:
            props[key] = value.isoformat()
    confidence = fields.confidence * min(src_score, dst_score)
    if confidence < policy.min_confidence:
        raise _Drop("LOW_CONFIDENCE", f"{confidence:g}")
    locator = f"{chunk.section_id} {chunk.section_title}/{chunk.chunk_id}"
    snippet = _normalize(fields.evidence_text)[:500]
    evidence_id = make_evidence_id("DART_DOC", chunk.rcept_no, None, locator, snippet)
    evidence = Evidence(evidence_id=evidence_id, source_type="DART_DOC", rcept_no=chunk.rcept_no,
                        report_name=filing.report_nm, rcept_dt=filing.rcept_dt, bsns_year=basis.year,
                        api_endpoint=None, doc_locator=locator, snippet=snippet, url=None, filer_id=filer,
                        section_id=chunk.section_id, source_text_sha1=chunk.text_sha1)
    mk = llm_merge_key(props.get("amount_orig"), props.get("currency"), creditor, start, end)
    props["extraction_id"] = extraction_id
    relation = Relation(relation_id="", rel_type=rel_type, src_id=src, dst_id=dst, props=props,
                        basis_date=basis, disclosed_at=filing.rcept_dt,
                        method="LLM" if route == LLM_ONLY else "RULE",
                        confidence=confidence, evidence_ids=[evidence_id])
    return _Candidate(relation, evidence, tuple(e for e in (src_entity, dst_entity) if e is not None),
                      mk, raw, chunk.chunk_id, ratio_mismatch, route)


def postprocess(results: Iterable[ExtractionResult], chunks: dict[str, Chunk], resolver: Resolver,
                policy: ExtractPolicy, *, filings: Mapping[str, FilingMeta]) -> PostprocessOutput:
    out = PostprocessOutput()
    groups = defaultdict(list)
    activities = {}
    for result in results:
        chunk = chunks.get(result.chunk_id)
        receipt = chunk.rcept_no if chunk else None
        activity_id = make_extraction_id(result.model, result.prompt_version, PIPELINE_VERSION,
                                         result.rule_version)
        activities[activity_id] = ExtractionActivity(extraction_id=activity_id, model_id=result.model,
                                                     prompt_version=result.prompt_version,
                                                     pipeline_version=PIPELINE_VERSION,
                                                     rule_version=result.rule_version)
        if result.status != "OK":
            _drop(out, policy, "EXTRACTION_FAILED", result.status, result.chunk_id, receipt)
            continue
        if chunk is None:
            _drop(out, policy, "CHUNK_NOT_FOUND", "", result.chunk_id)
            continue
        filing = filings.get(receipt)
        if filing is None:
            _drop(out, policy, "MISSING_FILING", "", result.chunk_id, receipt)
            continue
        period = annual_report_period(filing.report_nm)
        for raw in result.relations:
            try:
                if period is None:
                    raise ValueError("invalid annual report name")
                year, month = period
                basis = date(year, month, monthrange(year, month)[1])
                item = _candidate(raw, chunk, filing, basis, activity_id, _route(result), resolver, policy,
                                  out._observations)
            except _Drop as error:
                _drop(out, policy, error.reason, str(error), result.chunk_id, receipt, raw)
            except (ValueError, DecimalException, OverflowError) as error:
                _drop(out, policy, "SCHEMA_ERROR", str(error).splitlines()[0], result.chunk_id, receipt, raw)
            else:
                rel = item.relation
                groups[receipt, rel.rel_type, rel.src_id, rel.dst_id, basis, item.merge_key].append(item)
    _merge(groups.values(), out, policy)
    out.extraction_activities = [activities[key] for key in sorted(activities)]
    out.dropped.sort(key=_json_key)
    out._review.sort(key=_json_key)
    return out


def _merge(groups: Iterable[list[_Candidate]], out: PostprocessOutput, policy: ExtractPolicy) -> None:
    by_id = defaultdict(list)
    for group in groups:
        group.sort(key=lambda item: (item.route, item.evidence.evidence_id, _json_key(item.relation.props)))
        primary = group[0]
        rel = primary.relation
        leading = [item for item in group if item.route == primary.route]
        # Representative-route evidence first, so later LLM evidence cannot change a rule relation's ID.
        evidence_ids = sorted({item.evidence.evidence_id for item in leading})
        evidence_ids += sorted({item.evidence.evidence_id for item in group} - set(evidence_ids))
        rid = make_relation_id(rel.rel_type, rel.src_id, rel.dst_id, rel.basis_date, None,
                               evidence_ids[0], merge_key=primary.merge_key)
        by_id[rid].append((group, rel.model_copy(update={
            "relation_id": rid, "evidence_ids": evidence_ids,
            "confidence": max(item.relation.confidence for item in leading),
        })))
    evidence, entities = {}, {}
    for rid, entries in sorted(by_id.items()):
        if len(entries) > 1:
            for group, _ in entries:
                for item in group:
                    _drop(out, policy, "RELATION_ID_CONFLICT", rid, item.chunk_id,
                          item.evidence.rcept_no, item.raw)
            continue
        group, relation = entries[0]
        out.relations.append(relation)
        if len(group) > 1 and group[0].route != LLM_ONLY:
            _record_merge(rid, group, out)
        if any(item.ratio_mismatch for item in group):
            out._ratio_mismatch_ids.add(rid)
        for item in group:
            evidence[item.evidence.evidence_id] = item.evidence
            for entity in item.entities:
                key = entity.entity_id
                if key not in entities or entity.name_ko < entities[key].name_ko:
                    entities[key] = entity
    out.evidence = [evidence[key] for key in sorted(evidence)]
    out.entities = [entities[key] for key in sorted(entities)]


def _record_merge(rid: str, group: list[_Candidate], out: PostprocessOutput) -> None:
    """Record what the merge (case 1) did not keep. The first candidate is the representative."""
    out._merged_ids.append(rid)
    kept = group[0].relation.props
    activities = sorted({item.relation.props["extraction_id"] for item in group} - {kept["extraction_id"]})
    out._discarded_activities += [{"relation_id": rid, "extraction_id": ident} for ident in activities]
    values, lost = set(), defaultdict(set)
    for item in group[1:]:
        props = item.relation.props
        values.update((key, props[key]) for key in UNKEYED_PROPS
                      if props.get(key) is not None and props[key] != kept.get(key))
        if item.route != group[0].route:
            values.add(("confidence", item.relation.confidence))
        kind = props.get("enhancement_type")
        if kind != kept.get("enhancement_type"):
            lost[kind].add(item.evidence.evidence_id)
    out._discarded_values += [{"relation_id": rid, "field": key, "value": value}
                              for key, value in sorted(values, key=lambda pair: (pair[0], str(pair[1])))]
    out._lost_enhancements += [
        {"relation_id": rid, "kept": kept.get("enhancement_type"), "lost": kind, "evidence_ids": sorted(ids)}
        for kind, ids in sorted(lost.items())]


def review_queue_items(out: PostprocessOutput) -> list[dict]:
    return list(out._review)


def drop_report(out: PostprocessOutput) -> dict:
    unresolved = Counter(rel.rel_type for rel in out.relations
                         if rel.src_id.startswith("UNR:") or rel.dst_id.startswith("UNR:"))
    return {
        "unresolved_endpoint_relations": dict(sorted(unresolved.items())),
        "unresolved_entities": sum(1 for e in out.entities if e.entity_id.startswith("UNR:")),
        "dropped": dict(sorted(Counter(item["reason"] for item in out.dropped).items())),
        "observations": dict(sorted(out._observations.items())),
        "ratio_filer_mismatch_relation_ids": sorted(out._ratio_mismatch_ids),
        "merged_relation_count": len(out._merged_ids),
        "merged_relation_ids": sorted(out._merged_ids),
        "discarded_activity_count": len(out._discarded_activities),
        "discarded_activities": out._discarded_activities,
        "discarded_value_count": len(out._discarded_values),
        "discarded_values": out._discarded_values,
        "lost_enhancement_type_count": len(out._lost_enhancements),
        "lost_enhancement_types": out._lost_enhancements,
    }


def write_outputs(out: PostprocessOutput, out_dir: Path, tag: str) -> None:
    if not tag or any(character in tag for character in "/\\:") or tag in {".", ".."}:
        raise ValueError("tag must be a single filename component")
    for kind in ("relations", "evidence", "entities", "extraction_activities"):
        path = out_dir / kind / f"llm_{tag}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        write_jsonl(path, getattr(out, kind))
    review = out_dir / "review_queue.jsonl"
    review.write_text("".join(_json_key(item) + "\n" for item in review_queue_items(out)), encoding="utf-8")
    write_json(out_dir / f"postprocess_report_{tag}.json", drop_report(out))
