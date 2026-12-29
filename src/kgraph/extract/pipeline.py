"""Offline post-processing runner (T-79 R2, T-119): cached LLM results or table rules -> evaluation inputs.

No network or paid call is made. Chunks without a cached result are passed on as FAILED
so that the post-processor records them as EXTRACTION_FAILED drops.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from kgraph.common.config import get_settings
from kgraph.common.io import write_jsonl
from kgraph.extract.budget import PRICING, load_pricing, write_json
from kgraph.extract.llm import CACHE_ROOT, ExtractionResult, LlmExtractor
from kgraph.extract.postprocess import PIPELINE_VERSION, load_policy, postprocess, write_outputs
from kgraph.extract.rules import RULES_VERSION, TABLE_CLASSES, RuleOutput, extract_rules
from kgraph.extract.run import load_chunks, load_filings
from kgraph.ingest.ftc.groups import load_resolution_inputs


def run_pipeline(rcept_list: Path, docs_dir: Path, manifest: Path, model: str, prompt_version: str,
                 out_dir: Path, tag: str, *, cache_root: Path = CACHE_ROOT, pricing: Path = PRICING,
                 request_context: bool = False) -> dict:
    chunks, documents = load_chunks(rcept_list, docs_dir)
    receipts = {chunk.rcept_no for chunk in chunks}
    filings = load_filings(manifest, receipts)
    # Cache lookup only: the extractor never calls the client here.
    extractor = LlmExtractor(get_settings(env_file=None), model, prompt_version,
                             pricing=load_pricing(pricing), cache_root=cache_root, client=object(),
                             filings=filings if request_context else None)
    results, missing = [], []
    for chunk in chunks:
        cached = extractor.cached(chunk.chunk_id)
        if cached is None:
            missing.append(chunk.chunk_id)
            cached = ExtractionResult(chunk_id=chunk.chunk_id, model=model, prompt_version=prompt_version,
                                      status="FAILED", failure_reason="NOT_CACHED")
        results.append(cached)
    _, resolver = load_resolution_inputs(docs_dir.parent.parent)
    out = postprocess(results, {chunk.chunk_id: chunk for chunk in chunks}, resolver, load_policy(),
                      filings=filings)
    write_outputs(out, out_dir, tag)
    return {"documents": documents, "chunks": len(chunks), "cached": len(chunks) - len(missing),
            "missing": missing, "relations": len(out.relations), "evidence": len(out.evidence),
            "dropped": len(out.dropped), "pipeline_version": PIPELINE_VERSION}


def _counts(values) -> dict[str, int]:
    return dict(sorted(Counter(values).items()))


def rules_report(outputs: dict[str, RuleOutput], sections: dict[str, str]) -> dict:
    """What the rules read and what they left out. Relation counts are before F-16."""
    skipped = [row for out in outputs.values() for row in out.skipped_rows]
    blanked: Counter = Counter()
    classes = {section: dict.fromkeys(TABLE_CLASSES, 0) for section in sorted(set(sections.values()))}
    for chunk_id, out in outputs.items():
        blanked.update(out.blanked_values)
        for name, count in out.table_counts.items():
            classes[sections[chunk_id]][name] += count
    totals = {name: sum(row[name] for row in classes.values()) for name in TABLE_CLASSES}
    relations = [(sections[chunk_id], relation["rel_type"]) for chunk_id, out in outputs.items()
                 for relation in out.result.relations]
    owners = [owner for out in outputs.values() for owner in out.owners]
    return {
        "rule_version": RULES_VERSION, "chunks": len(outputs), "tables": sum(totals.values()),
        "table_counts": totals, "table_counts_by_section": classes,
        "relations_by_type": _counts(kind for _, kind in relations),
        "relations_by_section": _counts(f"{section} {kind}" for section, kind in relations),
        "skipped_rows_by_reason": _counts(row["reason"] for row in skipped),
        "multi_name_unsplit_by_section": _counts(
            sections[row["chunk_id"]] for row in skipped if row["reason"] == "MULTI_NAME_UNSPLIT"),
        "blanked_values_by_reason": dict(sorted(blanked.items())),
        "guarantee_kind_unstated": sum(out.guarantee_kind_unstated for out in outputs.values()),
        # Tables with one company column: how the company on the other side was found (canvas 2.8).
        "owner_tables_by_source": _counts(owner["source"] for owner in owners),
        "owner_from_heading": [owner for owner in owners if owner["source"] == "HEADING"],
        "owner_default_with_heading": [
            {"rcept_no": owner["chunk_id"][:14], "chunk_id": owner["chunk_id"],
             "table_index": owner["table_index"], "heading": owner["heading"]}
            for owner in owners if owner["source"] == "DEFAULT" and owner["heading"]],
        "skipped_rows": skipped,
    }


def run_rules(rcept_list: Path, docs_dir: Path, manifest: Path, out_dir: Path, tag: str) -> dict:
    """Route A of F-33: table rules only. No LLM extractor or client is created and no cache is read."""
    chunks, documents = load_chunks(rcept_list, docs_dir)
    filings = load_filings(manifest, {chunk.rcept_no for chunk in chunks})
    if missing := {chunk.rcept_no for chunk in chunks} - filings.keys():
        raise ValueError(f"Filing metadata missing: {len(missing)} receipt(s).")
    sections: dict[tuple[str, str], list] = {}
    for chunk in chunks:  # select_chunks keeps the source order within a section
        sections.setdefault((chunk.rcept_no, chunk.section_id), []).append(chunk)
    outputs = {chunk.chunk_id: extract_rules(chunk, filer_name=filings[chunk.rcept_no].corp_name,
                                             section_chunks=sections[chunk.rcept_no, chunk.section_id])
               for chunk in chunks}
    _, resolver = load_resolution_inputs(docs_dir.parent.parent)
    out = postprocess([item.result for item in outputs.values()], {chunk.chunk_id: chunk for chunk in chunks},
                      resolver, load_policy(), filings=filings)
    write_outputs(out, out_dir, tag)
    pending = [table for item in outputs.values() for table in item.pending]
    write_jsonl(out_dir / f"rules_pending_{tag}.jsonl", pending)
    report = rules_report(outputs, {chunk.chunk_id: chunk.section_id for chunk in chunks})
    write_json(out_dir / f"rules_report_{tag}.json", report)
    return {"documents": documents, "chunks": len(chunks), "tables": report["tables"],
            "table_counts": report["table_counts"], "pending": len(pending),
            "relations": len(out.relations), "evidence": len(out.evidence), "dropped": len(out.dropped),
            "rule_version": RULES_VERSION, "pipeline_version": PIPELINE_VERSION}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rcept-list", type=Path, required=True)
    parser.add_argument("--docs-dir", type=Path, default=Path("data/normalized/docs"))
    parser.add_argument("--manifest", type=Path,
                        default=Path("data/normalized/manifests/documents_m2.manifest.jsonl"))
    parser.add_argument("--source", choices=("llm", "rules"), default="llm")
    parser.add_argument("--model", help="llm only, required")
    parser.add_argument("--prompt-version", help="llm only, required")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--request-context", action="store_true")
    args = parser.parse_args(argv)
    if args.source == "llm" and (args.model is None or args.prompt_version is None):
        parser.error("--model and --prompt-version are required with --source llm")
    if args.source == "rules" and (args.model is not None or args.prompt_version is not None
                                   or args.request_context):
        parser.error("--model, --prompt-version and --request-context cannot be used with --source rules")
    try:
        if args.source == "rules":
            summary = run_rules(args.rcept_list, args.docs_dir, args.manifest, args.out_dir, args.tag)
        else:
            summary = run_pipeline(args.rcept_list, args.docs_dir, args.manifest, args.model, args.prompt_version,
                                   args.out_dir, args.tag, request_context=args.request_context)
    except (ValueError, OSError, KeyError) as error:
        print(f"Pipeline stopped ({type(error).__name__}).")
        return 1
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
