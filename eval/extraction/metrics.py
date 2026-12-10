"""Deterministic, offline scoring of normalized extraction relations."""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal

TYPES = ("GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO")
STRATA = ("construction", "battery", "group")
THRESHOLDS = {"GUARANTEES": (0.90, 0.75), "SUPPLIES_TO": (0.85, 0.70)}
FIELDS = ("amount_basis", "creditor_name", "start_date", "end_date", "enhancement_type", "ratio", "product")


def norm_name(name: str) -> str:
    normalized = unicodedata.normalize("NFKC", name)
    normalized = re.sub(r"\(\s*주\s*\)|주식회사|\(\s*유\s*\)|유한회사", "", normalized)
    return "".join(normalized.split()).casefold()


@dataclass(frozen=True)
class Endpoint:
    entity_id: str
    name: str
    resolved: bool = True

    @property
    def key(self) -> tuple[str, str]:
        if self.entity_id.startswith("ANO:"):
            return "ANON", norm_name(self.name)
        if self.entity_id.startswith("UNR:") or not self.resolved:
            return "NAME", norm_name(self.name)
        return "ID", self.entity_id


@dataclass(frozen=True)
class ScoredRelation:
    relation_id: str
    receipt: str
    kind: str
    source: Endpoint
    target: Endpoint
    props: dict
    evidence: str
    gold_id: str | None = None
    in_chunk: bool = True

    @property
    def match_key(self) -> tuple:
        return self.receipt, self.kind, self.source.key, self.target.key


@dataclass(frozen=True)
class GoldNormalized:
    relations: list[ScoredRelation]
    dropped: list[dict]


@dataclass(frozen=True)
class EvalResult:
    by_type: dict
    by_stratum: dict
    combined_guarantees: dict
    fields: dict
    decisions: dict
    false_positives: list[ScoredRelation]
    false_negatives: list[ScoredRelation]
    outside_gold: int
    prediction_count: int


def _amount_distance(gold: ScoredRelation, pred: ScoredRelation) -> Decimal | None:
    expected = gold.props.get("amount_orig")
    actual = pred.props.get("amount_orig")
    if expected is None:
        return Decimal(0)
    if actual is None or pred.props.get("currency") != gold.props.get("currency"):
        return None
    expected, actual = Decimal(str(expected)), Decimal(str(actual))
    difference = abs(actual - expected)
    if difference > abs(expected) * Decimal("0.01"):
        return None
    return difference / abs(expected) if expected else Decimal(0)


def _assign(gold: list[ScoredRelation], preds: list[ScoredRelation]) -> tuple[list, list, list]:
    buckets = defaultdict(list)
    for index, pred in enumerate(preds):
        buckets[pred.match_key].append((index, pred))
    used = set()
    pairs, missing = [], []
    for row in sorted(gold, key=lambda item: (item.relation_id, item.gold_id or "")):
        options = []
        for index, pred in buckets[row.match_key]:
            if index not in used:
                distance = _amount_distance(row, pred)
                if distance is not None:
                    options.append((distance, pred.relation_id, index))
        if options:
            _, _, index = min(options)
            used.add(index)
            pairs.append((row, preds[index]))
        else:
            missing.append(row)
    return pairs, [pred for index, pred in enumerate(preds) if index not in used], missing


def _divide(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _scores(pairs: list, fp: list, fn: list) -> dict:
    tp = len(pairs)
    chunk_tp = sum(gold.in_chunk for gold, _ in pairs)
    chunk_total = chunk_tp + sum(gold.in_chunk for gold in fn)
    return {"tp": tp, "fp": len(fp), "fn": len(fn), "gold_count": tp + len(fn),
            "precision": _divide(tp, tp + len(fp)), "recall": _divide(tp, tp + len(fn)),
            "f1": _divide(2 * tp, 2 * tp + len(fp) + len(fn)),
            "in_chunk_recall": _divide(chunk_tp, chunk_total)}


def _field_value(row: ScoredRelation, field: str):
    if field == "ratio":
        return row.props.get("sales_ratio", row.props.get("purchase_ratio"))
    value = row.props.get(field)
    if value is None:
        return None
    if field == "creditor_name":
        return norm_name(str(value))
    if field == "product":
        return " ".join(str(value).split())
    return value


def _fields(pairs: list) -> dict:
    result = {}
    for field in FIELDS:
        counts = {"match": 0, "both": 0, "one_side": 0}
        for gold, pred in pairs:
            if field == "product" and gold.kind != "SUPPLIES_TO":
                continue
            expected, actual = _field_value(gold, field), _field_value(pred, field)
            if expected is None or actual is None:
                counts["one_side"] += (expected is None) != (actual is None)
                continue
            counts["both"] += 1
            if field == "ratio":
                counts["match"] += abs(Decimal(str(expected)) - Decimal(str(actual))) <= Decimal("0.1")
            else:
                counts["match"] += expected == actual
        counts["agreement"] = _divide(counts["match"], counts["both"])
        result[field] = counts
    return result


def _decision(kind: str, score: dict, doc_count: int, dropped_count: int) -> str:
    if dropped_count:
        return f"보류(정답 결함 {dropped_count}건)"
    if doc_count < 50:
        return f"판정 불가: 정답셋 {doc_count}건"
    if not score["gold_count"]:
        return "판정 불가: 유형 정답 0건"
    precision, recall = THRESHOLDS[kind]
    return "PASS" if (score["precision"] or 0) >= precision and score["recall"] >= recall else "FAIL"


def evaluate(gold: GoldNormalized, preds: list[ScoredRelation], *, docs: dict[str, str]) -> EvalResult:
    inside = sorted((row for row in preds if row.receipt in docs), key=lambda row: row.relation_id)
    pairs, fp, fn = _assign(gold.relations, inside)

    def subset(kinds, stratum=None):
        def includes(row):
            return row.kind in kinds and (stratum is None or docs[row.receipt] == stratum)
        return _scores([pair for pair in pairs if includes(pair[0])],
                       [row for row in fp if includes(row)], [row for row in fn if includes(row)])

    by_type = {kind: subset((kind,)) for kind in TYPES}
    by_stratum = {stratum: {kind: subset((kind,), stratum) for kind in TYPES} for stratum in STRATA}
    decisions = {sc: _decision(kind, by_type[kind], len(docs), len(gold.dropped))
                 for sc, kind in (("SC-07", "GUARANTEES"), ("SC-08", "SUPPLIES_TO"))}
    return EvalResult(by_type, by_stratum, subset(TYPES[:2]), _fields(pairs), decisions, fp, fn,
                      len(preds) - len(inside), len(preds))
