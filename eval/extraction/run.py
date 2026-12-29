"""Evaluate local F-16 outputs against the F-29 gold set."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Evidence, ExtractionActivity, Relation
from kgraph.extract.llm import ExtractionResult, _RelationFields
from kgraph.extract.postprocess import DEFAULT_POLICY, _normalize, load_policy, postprocess
from kgraph.extract.sections import Chunk, rebuild_section_chunks, select_chunks
from kgraph.ingest.dart.document import ParsedDoc
from kgraph.ingest.dart.filings import FilingMeta
from kgraph.ingest.ftc.groups import load_resolution_inputs
from kgraph.ingest.dart.ownership import config_dir
from kgraph.resolve.directory import find_corpcode_zip

from .gold_tools import RECEIPT, load_gold
from .metrics import Endpoint, GoldNormalized, ScoredRelation, evaluate

# model, prompt, pipeline and rule versions. A version the run did not use is an empty string.
RunKey = tuple[str, str, str, str]
ERROR_COLUMNS = ("model_id", "prompt_version", "pipeline_version", "rule_version", "doc_key", "rcept_no",
                 "rel_type", "error", "subject", "object", "amount", "currency", "evidence", "relation_id", "gold_id")


@dataclass
class PredRun:
    key: RunKey
    relations: list[ScoredRelation] = field(default_factory=list)
    evidence: dict[str, Evidence] = field(default_factory=dict)


@dataclass
class Sc09Result:
    passed: int
    failed: int
    unverifiable: int
    issues: list[dict]

    @property
    def total(self) -> int:
        return self.passed + self.failed + self.unverifiable

    @property
    def decision(self) -> str:
        return "FAIL" if self.failed or self.unverifiable else "PASS"


def _endpoint(ident: str, entity: Entity | None, fallback: str | None = None) -> Endpoint:
    if entity is None and ident.startswith(("ANO:", "UNR:")) and fallback is None:
        raise ValueError(f"Missing endpoint name for {ident}")
    name = entity.name_ko if entity else fallback or ident
    return Endpoint(ident, name, entity.is_resolved if entity else True)


def normalize_gold(gold_rels, docs_index, filings, resolver, policy) -> GoldNormalized:
    """Preserve the cardinality of gold annotations while sharing T-77 normalization."""
    allowed = {doc.rcept_no for doc in docs_index}
    gold_policy = policy.model_copy(update={"min_confidence": 0.0})
    normal, dropped = [], []
    for row in sorted(gold_rels, key=lambda rel: rel.gold_id):
        if row.rcept_no not in allowed:
            raise ValueError(f"Gold relation outside its index: {row.gold_id}")
        text = row.evidence_text
        chunk = Chunk(chunk_id=row.gold_id, rcept_no=row.rcept_no, section_id=row.section_id,
                      section_title=row.section_title, text=text, char_start=0, char_end=len(text),
                      target_rel_types=[row.rel_type], text_sha1=hashlib.sha1(text.encode()).hexdigest())
        raw = row.model_dump(include=set(_RelationFields.model_fields) | {"rel_type"})
        result = ExtractionResult(chunk_id=row.gold_id, model="gold", prompt_version="gold",
                                  status="OK", relations=[raw | {"confidence": 1.0}])
        out = postprocess([result], {chunk.chunk_id: chunk}, resolver, gold_policy, filings=filings)
        if not out.relations:
            reasons = [{"reason": item["reason"], "detail": item["detail"]} for item in out.dropped]
            dropped.append({"code": "GOLD_DROPPED", "gold_id": row.gold_id, "rcept_no": row.rcept_no,
                            "reasons": reasons})
            continue
        rel = out.relations[0]
        entities = {entity.entity_id: entity for entity in out.entities}
        normal.append(ScoredRelation(
            rel.relation_id, row.rcept_no, rel.rel_type,
            _endpoint(rel.src_id, entities.get(rel.src_id) or resolver.get_entity(rel.src_id), row.subject_name),
            _endpoint(rel.dst_id, entities.get(rel.dst_id) or resolver.get_entity(rel.dst_id), row.object_name),
            rel.props, text, row.gold_id, row.chunk_id is not None,
        ))
    return GoldNormalized(normal, dropped)


def _prediction_files(relations_path: Path) -> dict[str, Path]:
    return {kind: relations_path if kind == "relations" else relations_path.parent.parent / kind / relations_path.name
            for kind in ("relations", "evidence", "entities", "extraction_activities")}


def _prediction_drop_report(path: Path) -> Path:
    return path.parent.parent / f"postprocess_report_{path.stem.removeprefix('llm_')}.json"


def _read_indexed(path, model, attr):
    items = {}
    for row in read_jsonl(path, model):
        ident = getattr(row, attr)
        if ident in items and items[ident] != row:
            raise ValueError(f"Conflicting duplicate {ident} in {path}")
        items[ident] = row
    return items


def load_predictions(relations_path: Path) -> list[PredRun]:
    paths = _prediction_files(relations_path)
    entities = _read_indexed(paths["entities"], Entity, "entity_id")
    evidence = _read_indexed(paths["evidence"], Evidence, "evidence_id")
    activities = _read_indexed(paths["extraction_activities"], ExtractionActivity, "extraction_id")
    run_keys = {key: (item.model_id or "", item.prompt_version or "", item.pipeline_version, item.rule_version or "")
                for key, item in activities.items()}
    runs = {key: PredRun(key) for key in run_keys.values()}
    for rel in _read_indexed(paths["relations"], Relation, "relation_id").values():
        if rel.method not in {"LLM", "RULE"}:
            raise ValueError(f"Prediction {rel.relation_id} is not an extracted relation")
        try:
            run = runs[run_keys[rel.props.get("extraction_id")]]
            relation_evidence = [evidence[ident] for ident in rel.evidence_ids]
        except KeyError as error:
            raise ValueError(f"Prediction {rel.relation_id} has missing provenance: {error}") from error
        if (rel.method == "RULE") != bool(run.key[3]):
            raise ValueError(f"Prediction {rel.relation_id} does not match its extraction activity")
        primary = relation_evidence[0]
        run.relations.append(ScoredRelation(rel.relation_id, primary.rcept_no or "", rel.rel_type,
                                           _endpoint(rel.src_id, entities.get(rel.src_id)),
                                           _endpoint(rel.dst_id, entities.get(rel.dst_id)),
                                           rel.props, primary.snippet or ""))
        for item in relation_evidence:
            if item.source_type == "DART_DOC":
                run.evidence[item.evidence_id] = item
    return [runs[key] for key in sorted(runs)]


def _read_doc(docs_dir: Path, receipt: str) -> ParsedDoc:
    if not re.fullmatch(RECEIPT, receipt):
        raise ValueError(f"Invalid receipt: {receipt!r}")
    doc = ParsedDoc.model_validate_json((docs_dir / f"{receipt}.json").read_bytes())
    if doc.rcept_no != receipt:
        raise ValueError(f"Source file receipt differs from {receipt}")
    return doc


def _allowed_receipts(source: Path | set[str]) -> set[str]:
    return set(source.read_text(encoding="utf-8-sig").split()) if isinstance(source, Path) else source


def check_sc09(pred_run: PredRun, docs_dir: Path, rcept_list: Path | set[str], max_chars: int) -> Sc09Result:
    allowed = _allowed_receipts(rcept_list)
    documents = {}
    chunks = {}
    counts = Counter()
    issues = []
    for ident, evidence in sorted(pred_run.evidence.items()):
        receipt, section = evidence.rcept_no, evidence.section_id
        key = receipt, section
        reason = "receipt not in selected list"
        if receipt in allowed:
            reason = "missing section, snippet, or source digest"
            if section and evidence.snippet and evidence.source_text_sha1:
                if receipt not in documents:
                    try:
                        documents[receipt] = _read_doc(docs_dir, receipt)
                    except (OSError, ValueError):
                        documents[receipt] = None
                if key not in chunks:
                    doc = documents[receipt]
                    chunks[key] = defaultdict(list)
                    if doc is not None:
                        for chunk in rebuild_section_chunks(doc, section, max_chars):
                            chunks[key][chunk.text_sha1].append(chunk.text)
                texts = chunks[key].get(evidence.source_text_sha1, [])
                snippet = _normalize(evidence.snippet)
                if texts and snippet:
                    if any(snippet in _normalize(text) for text in texts):
                        counts["PASS"] += 1
                        continue
                    reason = "normalized snippet absent from rebuilt chunk"
                    status = "FAIL"
                else:
                    reason, status = "matching source chunk unavailable", "UNVERIFIABLE"
            else:
                status = "UNVERIFIABLE"
        else:
            status = "UNVERIFIABLE"
        counts[status] += 1
        issues.append({"status": status, "evidence_id": ident, "rcept_no": receipt,
                       "section_id": section, "reason": reason})
    return Sc09Result(counts["PASS"], counts["FAIL"], counts["UNVERIFIABLE"], issues)


def section_recall(gold_rels, docs_dir: Path, rcept_list: Path | set[str], max_chars: int) -> dict:
    allowed = _allowed_receipts(rcept_list)
    selected = {}
    sections = sorted({(rel.rcept_no, rel.section_id) for rel in gold_rels})
    for receipt, _ in sections:
        if receipt not in selected:
            if receipt not in allowed:
                raise ValueError(f"Gold receipt absent from selection: {receipt}")
            selected[receipt] = {chunk.section_id for chunk in select_chunks(_read_doc(docs_dir, receipt), max_chars)}
    rows = [{"rcept_no": receipt, "section_id": section, "selected": section in selected[receipt]}
            for receipt, section in sections]
    covered = sum(row["selected"] for row in rows)
    return {"selected": covered, "total": len(rows), "recall": covered / len(rows) if rows else None, "sections": rows}


def _merge_runs(pred_paths):
    runs = {}
    relations = defaultdict(dict)
    for path in pred_paths:
        for incoming in load_predictions(path):
            run = runs.setdefault(incoming.key, PredRun(incoming.key))
            for row in incoming.relations:
                previous = relations[run.key].setdefault(row.relation_id, row)
                if previous != row:
                    raise ValueError(f"Conflicting prediction {row.relation_id} in run {run.key}")
            for ident, item in incoming.evidence.items():
                if run.evidence.setdefault(ident, item) != item:
                    raise ValueError(f"Conflicting evidence {ident} in run {run.key}")
    for key, run in runs.items():
        run.relations = [relations[key][ident] for ident in sorted(relations[key])]
    return [runs[key] for key in sorted(runs)]


def _error_rows(key, result, docs):
    for kind, items in (("FP", result.false_positives), ("FN", result.false_negatives)):
        for row in sorted(items, key=lambda item: (item.receipt, item.kind, item.relation_id)):
            yield dict(zip(ERROR_COLUMNS, (*key, docs[row.receipt].doc_key, row.receipt, row.kind, kind,
                                           row.source.name, row.target.name, row.props.get("amount_orig"),
                                           row.props.get("currency"), row.evidence[:200],
                                           row.relation_id if kind == "FP" else None, row.gold_id), strict=True))


def _fmt(value):
    return "N/A" if value is None else f"{value:.4f}"


def _prf(score):
    return " / ".join(_fmt(score[key]) for key in ("precision", "recall", "f1"))


def _md(value) -> str:
    return str(value).replace("|", r"\|").replace("\r", " ").replace("\n", " ")


def _run_label(key: RunKey) -> str:
    return " / ".join(part for part in key if part)


def _markdown(report, errors):
    lines = ["# 추출 평가", "", "## 1. 판정 요약", "",
             f"정답 문서 {report['gold_documents']}건 · 정답 결함 {len(report['gold_dropped'])}건."]
    if report["draft"]:
        lines.append("초안 기준 — 판정 무효")
    lines.extend(["정답 ID 순서의 탐욕 배정은 전체 TP를 최대화한다고 보장하지 않는다.", "",
                  "## 2. 프롬프트 버전 비교", "",
                  "| 모델 | 프롬프트 | 파이프라인 | 규칙 | GUARANTEES P/R/F1 | CREDIT_ENHANCEMENT P/R/F1 | SUPPLIES_TO P/R/F1 | SC-07 | SC-08 | SC-09 | SC-09 통과율 | 예측 | 대상 문서 |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---:|---:|"])
    for run in report["runs"]:
        values = (*run["key"], *map(_prf, run["by_type"].values()), *run["decisions"].values(),
                  run["sc09"]["decision"], _fmt(run["sc09"]["rate"]), run["prediction_count"], report["gold_documents"])
        lines.append("| " + " | ".join(map(_md, values)) + " |")
    lines.extend(["", "## 3. 층별 지표와 섹션 진단", "",
                  "| 실행 | 층 | 유형 | P/R/F1 | 청크 안 R |", "|---|---|---|---|---|"])
    for run in report["runs"]:
        label = _md(_run_label(run["key"]))
        for stratum, scores in run["by_stratum"].items():
            for kind, score in scores.items():
                lines.append(f"| {label} | {stratum} | {kind} | {_prf(score)} | {_fmt(score['in_chunk_recall'])} |")
        combined = run["combined_guarantees"]
        lines.append(f"| {label} | 전체 | 보증+신용보강(참고) | {_prf(combined)} | {_fmt(combined['in_chunk_recall'])} |")
    sections = report["section_recall"]
    lines.extend(["", f"F-14 섹션 재현율 {_fmt(sections['recall'])} ({sections['selected']}/{sections['total']}).",
                  "공식 재현율 분모에는 청크 밖 정답도 포함한다. 전체 문서·섹션 목록은 JSON에 있다.",
                  "", "## 4. TP 쌍 필드 일치율", "",
                  "| 실행 | 필드 | 일치 | 양쪽 값 있음 | 한쪽만 있음 | 일치율 |", "|---|---|---:|---:|---:|---:|"])
    for run in report["runs"]:
        label = _md(_run_label(run["key"]))
        for name, counts in run["fields"].items():
            lines.append(f"| {label} | {name} | {counts['match']} | {counts['both']} | {counts['one_side']} | {_fmt(counts['agreement'])} |")
    lines.extend(["", "## 5. SC-09 근거 대조", ""])
    for run in report["runs"]:
        sc09 = run["sc09"]
        lines.append(f"- {_md(_run_label(run['key']))} · PASS {sc09['passed']}, FAIL {sc09['failed']}, "
                     f"UNVERIFIABLE {sc09['unverifiable']}, 정답셋 밖 예측 {run['outside_gold']}.")
        for issue in sc09["issues"]:
            lines.append(f"  - {issue['status']} · {_md(issue['evidence_id'])} · {_md(issue['rcept_no'])} · {_md(issue['reason'])}")
    for item in report["postprocess_drops"]:
        count = item["no_evidence_match"]
        lines.append(f"- {_md(item['prediction'])} · NO_EVIDENCE_MATCH {'N/A' if count is None else count}건.")
    lines.extend(["", "## 6. 오류 사례 상위 20", ""])
    for row in errors[:20]:
        lines.append(f"- {row['error']} {row['doc_key']} {row['rel_type']} · {_md(row['subject'])} → {_md(row['object'])} · {_md(row['evidence'])}")
    return "\n".join(lines) + "\n"


def _output_numbers(value):
    if isinstance(value, float):
        return round(value, 4)
    if isinstance(value, dict):
        return {key: _output_numbers(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_output_numbers(item) for item in value]
    return value


def _evaluate(args):
    docs, gold_rels = load_gold(args.gold, require_reviewed=not args.allow_draft)
    index = {doc.rcept_no: doc for doc in docs}
    allowed = _allowed_receipts(args.rcept_list)
    if missing := set(index) - allowed:
        raise ValueError(f"Gold receipt absent from selection: {min(missing)}")
    manifest = [json.loads(line) for line in args.manifest.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    filings = {row["rcept_no"]: FilingMeta.model_validate(row) for row in manifest
               if row.get("status") == "OK" and row.get("rcept_no") in index}
    runs = _merge_runs(args.pred)
    data_dir = args.docs_dir.parent.parent
    _, resolver = load_resolution_inputs(data_dir)
    normalized = normalize_gold(gold_rels, docs, filings, resolver, load_policy())
    sections = section_recall(gold_rels, args.docs_dir, allowed, args.max_chars)
    paths = {args.rcept_list, args.manifest, args.gold / "index.jsonl", DEFAULT_POLICY,
             data_dir / "normalized/entities/dart_master.jsonl"}
    for resolver_input in (config_dir() / "alias_overrides.csv", find_corpcode_zip(data_dir)):
        if resolver_input is not None and resolver_input.is_file():
            paths.add(resolver_input)
    paths.update(args.gold / f"{doc.rcept_no}.jsonl" for doc in docs)
    paths.update(path for pred in args.pred for path in _prediction_files(pred).values())
    drop_reports = []
    for pred in sorted(set(args.pred)):
        source = _prediction_drop_report(pred)
        count = None
        if source.is_file():
            paths.add(source)
            count = json.loads(source.read_text(encoding="utf-8"))["dropped"].get("NO_EVIDENCE_MATCH", 0)
        drop_reports.append({"prediction": pred.as_posix(), "no_evidence_match": count})
    receipts = {rel.rcept_no for rel in gold_rels}
    receipts.update(item.rcept_no for run in runs for item in run.evidence.values() if item.rcept_no in allowed)
    paths.update(path for receipt in receipts if re.fullmatch(RECEIPT, receipt)
                 and (path := args.docs_dir / f"{receipt}.json").is_file())
    report = {"draft": args.allow_draft, "gold_documents": len(docs), "gold_dropped": normalized.dropped,
              "section_recall": sections, "runs": [], "postprocess_drops": drop_reports,
              "input_md5": {path.as_posix(): hashlib.md5(path.read_bytes()).hexdigest() for path in sorted(paths)}}
    errors = []
    for run in runs:
        predictions = []
        for row in run.relations:
            source = resolver.get_entity(row.source.entity_id) if row.source.name == row.source.entity_id else None
            target = resolver.get_entity(row.target.entity_id) if row.target.name == row.target.entity_id else None
            predictions.append(replace(row, source=_endpoint(row.source.entity_id, source) if source else row.source,
                                       target=_endpoint(row.target.entity_id, target) if target else row.target))
        result = evaluate(normalized, predictions, docs={key: doc.stratum for key, doc in index.items()})
        errors.extend(_error_rows(run.key, result, index))
        sc09 = check_sc09(run, args.docs_dir, allowed, args.max_chars)
        row = asdict(result)
        del row["false_positives"], row["false_negatives"]
        sc09_output = asdict(sc09) | {"total": sc09.total, "rate": sc09.passed / sc09.total if sc09.total else None,
                                     "decision": sc09.decision}
        if args.allow_draft:
            invalid = "초안 기준 — 판정 무효"
            row["decisions"] = dict.fromkeys(result.decisions, invalid)
            sc09_output["decision"] = invalid
        report["runs"].append({"key": run.key, **row, "sc09": sc09_output})
    return report, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("gold", "docs-dir", "rcept-list", "manifest", "out"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--pred", required=True, action="append", type=Path)
    parser.add_argument("--label", required=True)
    parser.add_argument("--max-chars", type=int, default=12000)
    parser.add_argument("--allow-draft", action="store_true")
    args = parser.parse_args(argv)
    if args.max_chars < 1 or not args.label.strip() or re.search(r'[<>:"/\\|?*\x00-\x1f]', args.label):
        parser.error("Invalid --max-chars or --label")
    try:
        report, errors = _evaluate(args)
        args.out.mkdir(parents=True, exist_ok=True)
        stem = args.out / f"extraction_eval_{args.label}"
        stem.with_name(stem.name + ".json").write_text(
            json.dumps(_output_numbers(report), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        stem.with_name(stem.name + ".md").write_text(_markdown(report, errors), encoding="utf-8", newline="\n")
        with (args.out / f"extraction_errors_{args.label}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=ERROR_COLUMNS)
            writer.writeheader()
            writer.writerows(errors)
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({"runs": len(report["runs"]), "errors": len(errors)}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
