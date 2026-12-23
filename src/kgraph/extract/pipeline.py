"""Offline post-processing runner (T-79 R2): cached extraction results -> evaluation inputs.

No network or paid call is made. Chunks without a cached result are passed on as FAILED
so that the post-processor records them as EXTRACTION_FAILED drops.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from kgraph.common.config import get_settings
from kgraph.extract.budget import PRICING, load_pricing
from kgraph.extract.llm import CACHE_ROOT, ExtractionResult, LlmExtractor
from kgraph.extract.postprocess import PIPELINE_VERSION, load_policy, postprocess, write_outputs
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rcept-list", type=Path, required=True)
    parser.add_argument("--docs-dir", type=Path, default=Path("data/normalized/docs"))
    parser.add_argument("--manifest", type=Path,
                        default=Path("data/normalized/manifests/documents_m2.manifest.jsonl"))
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompt-version", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--request-context", action="store_true")
    args = parser.parse_args(argv)
    try:
        summary = run_pipeline(args.rcept_list, args.docs_dir, args.manifest, args.model,
                               args.prompt_version, args.out_dir, args.tag, request_context=args.request_context)
    except (ValueError, OSError, KeyError) as error:
        print(f"Pipeline stopped ({type(error).__name__}).")
        return 1
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
