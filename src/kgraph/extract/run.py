"""CLI orchestration for synchronous, Batch and offline extraction."""
from __future__ import annotations

import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import sys
from uuid import uuid4

import anthropic

from kgraph.common.config import get_settings
from kgraph.extract.budget import DEFAULT_LEDGER, PRICING, Ledger, ZERO, load_pricing, write_json
from kgraph.extract.llm import (
    CACHE_ROOT, ExtractionResult, Halt, LlmExtractor, classify_api_error, read_attr, safe_component,
)
from kgraph.extract.sections import Chunk, ParsedDoc, select_chunks
from kgraph.ingest.dart.filings import FilingMeta

DEFAULT_MANIFEST = Path("data/normalized/manifests/documents_m2.manifest.jsonl")


def load_filings(manifest: Path, receipts: set[str]) -> dict[str, FilingMeta]:
    rows = [json.loads(line) for line in manifest.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    return {row["rcept_no"]: FilingMeta.model_validate(row) for row in rows
            if row.get("status") == "OK" and row.get("rcept_no") in receipts}


def validate_context(extractor: LlmExtractor, chunks: list[Chunk]) -> None:
    invalid = set()
    for chunk in chunks:
        try:
            extractor.context_header(chunk)
        except ValueError:
            invalid.add(chunk.rcept_no)
    if invalid:
        raise ValueError(f"Invalid filing context: {len(invalid)} receipt(s).")


def load_chunks(rcept_list: Path, docs_dir: Path) -> tuple[list[Chunk], int]:
    chunks = []
    receipts = dict.fromkeys(line.strip() for line in rcept_list.read_text(encoding="utf-8-sig").splitlines()
                             if line.strip() and not line.lstrip().startswith("#"))
    if not receipts:
        raise ValueError("Supply at least one receipt number.")
    for receipt in receipts:
        if not re.fullmatch(r"[0-9]{14}", receipt):
            raise ValueError("Receipt numbers must contain 14 digits.")
        doc = ParsedDoc.model_validate_json((docs_dir / f"{receipt}.json").read_bytes())
        if doc.rcept_no != receipt:
            raise ValueError("Document receipt number does not match its filename.")
        chunks.extend(select_chunks(doc))
    if len({chunk.chunk_id for chunk in chunks}) != len(chunks):
        raise ValueError("Duplicate chunk identifiers.")
    return chunks, len(receipts)


def dry_run(extractor: LlmExtractor, chunks: list[Chunk], documents: int) -> dict:
    failures = Counter()
    input_tokens = output_max = 0
    for chunk in chunks:
        inputs, outputs, failure = extractor.estimate(chunk)
        if failure:
            failures[failure] += 1
            continue
        input_tokens += inputs
        output_max += outputs
    price = extractor.price
    return {"status": "DRY_RUN", "documents": documents, "chunks": len(chunks),
            "request_context": extractor.request_context,
            "input_tokens_estimated": input_tokens, "output_tokens_upper": output_max,
            "failure_counts": dict(failures), "central_output_assumption": "half_of_output_limit",
            "sync_upper_usd": str(price.cost(input_tokens, output_max)),
            "sync_central_usd": str(price.cost(input_tokens, output_max // 2)),
            "batch_upper_usd": str(price.cost(input_tokens, output_max, batch=True)),
            "batch_central_usd": str(price.cost(input_tokens, output_max // 2, batch=True))}


def summarize(extractor: LlmExtractor, results: list[ExtractionResult], documents: int,
              all_ids: list[str], status: str, *, batch_id: str | None = None,
              submitted: int = 0, reason: str | None = None) -> dict:
    completed = [item.chunk_id for item in results if item.status in ("OK", "FAILED")]
    done = set(completed)
    spent = extractor.spent
    usage = extractor.usage
    failures = Counter(item.failure_reason for item in results if item.failure_reason)
    if reason is not None and not failures[reason]:
        failures[reason] += 1
    return {"status": status, "documents": documents, "chunks": len(all_ids),
            "model": extractor.model, "prompt_version": extractor.prompt_version,
            "request_context": extractor.request_context,
            "calls": extractor.calls, "cache_hits": sum(item.cache_hit for item in results),
            "retries": extractor.batch_retries + sum(max(0, item.attempts - 1) for item in results),
            "failure_counts": dict(failures),
            "input_tokens": usage.billable_input, "output_tokens": usage.output_tokens,
            "cost_usd": str(spent), "cumulative_usd": str(extractor.ledger.total()),
            "mean_tokens_per_document": (usage.billable_input + usage.output_tokens) / documents if documents else 0,
            "mean_cost_per_document_usd": str(spent / documents) if documents else "0",
            "alert_50pct": extractor.alerted, "completed_chunks": completed,
            "remaining_chunks": [chunk_id for chunk_id in all_ids if chunk_id not in done],
            "batch_id": batch_id, "submitted_chunks": submitted,
            "results": [item.model_dump(mode="json", exclude={"relations"}) for item in results]}


def _halt_status(error: Halt) -> tuple[str, int]:
    if error.reason == "CAP_REFUSED":
        return "CAP_REFUSED", 4
    return error.status, {"ERROR": 1, "BUDGET_STOP": 2, "CREDIT_EXHAUSTED": 3}[error.status]


def run_sync(extractor: LlmExtractor, chunks: list[Chunk], documents: int) -> tuple[dict, int]:
    validate_context(extractor, chunks)
    results = []
    status, code, reason = "OK", 0, None
    consecutive_errors = 0
    try:
        extractor.preflight()
        for chunk in chunks:
            result = extractor.extract(chunk)
            results.append(result)
            consecutive_errors = consecutive_errors + 1 if result.failure_reason == "API_ERROR" else 0
            if result.status in ("BUDGET_STOP", "CREDIT_EXHAUSTED", "ERROR"):
                status = result.status
                code = {"BUDGET_STOP": 2, "CREDIT_EXHAUSTED": 3, "ERROR": 1}[status]
                break
            if consecutive_errors == 5:
                status, code, reason = "ERROR", 1, "CONSECUTIVE_API_ERRORS"
                break
    except Halt as error:
        status, code = _halt_status(error)
        reason = error.reason
    return summarize(extractor, results, documents, [chunk.chunk_id for chunk in chunks], status,
                     reason=reason), code


def _batch_path(extractor: LlmExtractor, batch_id: str) -> Path:
    return extractor.cache_root / "batches" / f"{safe_component(batch_id)}.json"


def _pending_cost(extractor: LlmExtractor) -> Decimal:
    ledger_path = str(extractor.ledger.path.resolve())
    batches = (json.loads(path.read_bytes()) for path in (extractor.cache_root / "batches").glob("*.json"))
    return sum((Decimal(batch["maximum_usd"]) for batch in batches
                if batch["ledger"] == ledger_path and not batch["collected"]), ZERO)


def _batch_attempt(extractor: LlmExtractor, operation, *args, **kwargs):
    for attempt in range(3):
        extractor.calls += 1
        try:
            return operation(*args, **kwargs)
        except Exception as error:
            reason = classify_api_error(error)
            if reason == "RETRY" and attempt < 2:
                extractor.batch_retries += 1
                extractor.wait(2 ** attempt)
                continue
            if reason == "CREDIT_EXHAUSTED":
                raise Halt("CREDIT_EXHAUSTED", reason) from None
            raise Halt("ERROR", "AUTH_ERROR" if reason == "AUTH_ERROR" else "API_ERROR") from None


def submit_batch(extractor: LlmExtractor, chunks: list[Chunk], documents: int) -> tuple[dict, int]:
    validate_context(extractor, chunks)
    ids = [chunk.chunk_id for chunk in chunks]
    results, requests = [], []
    pending = {}
    total = ZERO
    status, code, reason = "OK", 0, None
    batch_id = None
    try:
        extractor.preflight()
        for chunk in chunks:
            cached = extractor.cached(chunk.chunk_id)
            if cached is not None:
                results.append(cached)
                continue
            inputs, outputs, failure = extractor.estimate(chunk)
            if failure:
                results.append(ExtractionResult(chunk_id=chunk.chunk_id, model=extractor.model,
                                                prompt_version=extractor.prompt_version, status="FAILED",
                                                failure_reason=failure))
                continue
            custom_id = f"c{len(requests):06d}"
            pending[custom_id] = chunk.chunk_id
            requests.append({"custom_id": custom_id, "params": extractor.request(chunk, outputs)})
            total += extractor.price.cost(inputs, outputs, batch=True)
        if requests:
            extractor.check_budget(total)
            client = extractor.client
            metadata = {
                "run_id": extractor.run_id, "model": extractor.model, "prompt_version": extractor.prompt_version,
                "documents": documents, "custom_ids": pending,
                "allow_member_of_group": extractor.allow_member_of_group, "maximum_usd": str(total),
                "request_context": extractor.request_context,
                "ledger": str(extractor.ledger.path.resolve()), "collected": False,
            }
            reservation = _batch_path(extractor, f"pending-{extractor.run_id}")
            write_json(reservation, metadata)
            # A failed submission can have reached the server. Do not submit a second batch.
            extractor.calls += 1
            try:
                batch = client.messages.batches.create(requests=requests)
            except Exception as error:
                reason = classify_api_error(error)
                status_code = getattr(error, "status_code", None)
                if isinstance(status_code, int) and 400 <= status_code < 500 and status_code != 408:
                    reservation.unlink()
                if reason == "CREDIT_EXHAUSTED":
                    raise Halt("CREDIT_EXHAUSTED", reason) from None
                raise Halt("ERROR", "AUTH_ERROR" if reason == "AUTH_ERROR" else "BATCH_SUBMISSION_ERROR") from None
            batch_id = safe_component(read_attr(batch, "id", ""))
            reservation.replace(_batch_path(extractor, batch_id))
    except Halt as error:
        status, code = _halt_status(error)
        reason = error.reason
    return summarize(extractor, results, documents, ids, status, batch_id=batch_id,
                     submitted=len(requests) if batch_id else 0, reason=reason), code


def collect_batch(extractor: LlmExtractor, batch_id: str) -> tuple[dict, int]:
    path = _batch_path(extractor, batch_id)
    metadata = json.loads(path.read_bytes())
    if (metadata["model"], metadata["prompt_version"], metadata["ledger"]) != (
        extractor.model, extractor.prompt_version, str(extractor.ledger.path.resolve()),
    ) or metadata["allow_member_of_group"] != extractor.allow_member_of_group or (
        metadata.get("request_context") != extractor.request_context
    ):
        raise ValueError("Batch collection configuration does not match submission.")
    chunks = metadata["custom_ids"]
    documents = metadata["documents"]
    results, seen = [], set()
    status, code, reason = "OK", 0, None
    if metadata["collected"]:
        return metadata["summary"] | {"calls": 0, "cost_usd": "0", "alert_50pct": False,
                                      "request_context": extractor.request_context}, 0
    extractor.run_id = metadata["run_id"]
    batches = extractor.client.messages.batches
    processing = None
    try:
        batch = _batch_attempt(extractor, batches.retrieve, batch_id)
        processing = read_attr(batch, "processing_status")
        if processing == "ended":
            for entry in _batch_attempt(extractor, batches.results, batch_id):
                custom_id = read_attr(entry, "custom_id")
                if custom_id in seen or custom_id not in chunks:
                    raise ValueError("Unexpected or duplicate batch response identifier.")
                seen.add(custom_id)
                payload = read_attr(entry, "result")
                result_type = read_attr(payload, "type")
                if result_type == "succeeded":
                    result = extractor.batch_result(chunks[custom_id], read_attr(payload, "message"))
                else:
                    reason_code = {"errored": "BATCH_ERRORED", "expired": "BATCH_EXPIRED",
                                   "canceled": "BATCH_CANCELED"}.get(result_type, "BATCH_UNKNOWN_RESULT")
                    result = ExtractionResult(chunk_id=chunks[custom_id], model=extractor.model,
                                              prompt_version=extractor.prompt_version, status="FAILED",
                                              failure_reason=reason_code)
                results.append(result)
            if seen != set(chunks):
                raise ValueError("Batch response omitted submitted identifiers.")
    except Halt as error:
        status, code = _halt_status(error)
        reason = error.reason
        processing = None
    except anthropic.APIError as error:
        reason = classify_api_error(error)
        status, code = ("CREDIT_EXHAUSTED", 3) if reason == "CREDIT_EXHAUSTED" else ("ERROR", 1)
        processing = None
    summary = summarize(extractor, results, documents, list(chunks.values()), status, batch_id=batch_id, reason=reason)
    summary["batch_processing_status"] = processing
    if processing == "ended":
        write_json(path, metadata | {"collected": True, "summary": summary})
    return summary, code


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract relationships from filing chunks.")
    parser.add_argument("--rcept-list", type=Path)
    parser.add_argument("--docs-dir", type=Path, default=Path("data/normalized/docs"))
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompt-version", default="v1")
    parser.add_argument("--budget-usd", type=Decimal)
    parser.add_argument("--mode", choices=("sync", "batch"), default="sync")
    parser.add_argument("--collect")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--pricing", type=Path, default=PRICING)
    parser.add_argument("--allow-member-of-group", action="store_true")
    parser.add_argument("--request-context", action="store_true")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    return parser


def _print_summary(summary: dict) -> None:
    if summary["status"] == "DRY_RUN":
        keys = ("status", "documents", "chunks", "input_tokens_estimated", "output_tokens_upper",
                "sync_upper_usd", "sync_central_usd", "batch_upper_usd", "batch_central_usd")
    else:
        keys = ("status", "documents", "chunks", "input_tokens", "output_tokens", "cost_usd", "cumulative_usd")
    print(" | ".join(keys))
    print(" | ".join(str(summary.get(key, "")) for key in keys))
    print(json.dumps(summary, ensure_ascii=False))


def main(argv: list[str] | None = None, *, client=None, wait=None, cache_root: Path = CACHE_ROOT) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.collect and (args.dry_run or args.rcept_list):
        parser.error("Batch collection cannot be combined with a document list or dry run.")
    if not args.collect and args.rcept_list is None:
        parser.error("--rcept-list is required for extraction and dry-run.")
    if not args.dry_run and (args.budget_usd is None or not args.budget_usd.is_finite() or args.budget_usd <= 0):
        parser.error("--budget-usd must be positive for live modes.")
    run_id = uuid4().hex
    try:
        pricing = load_pricing(args.pricing)
        ledger = Ledger(args.ledger)
        settings = get_settings(env_file=None) if args.dry_run or client is not None else get_settings()
        chunks, documents = load_chunks(args.rcept_list, args.docs_dir) if not args.collect else ([], 0)
        filings = None
        if args.request_context:
            filings = load_filings(args.manifest, {chunk.rcept_no for chunk in chunks}) if not args.collect else {}
        extractor = LlmExtractor(settings, args.model, args.prompt_version, client=client,
                                 pricing=pricing, ledger=ledger, budget_usd=args.budget_usd,
                                 cache_root=cache_root, allow_member_of_group=args.allow_member_of_group,
                                 filings=filings, run_id=run_id, **({"wait": wait} if wait is not None else {}))
        try:
            validate_context(extractor, chunks)
        except ValueError as error:
            print(str(error), file=sys.stderr)
            return 1
        if args.dry_run:
            _print_summary(dry_run(extractor, chunks, documents))
            return 0
        with ledger.exclusive():
            extractor.pending_usd = _pending_cost(extractor)
            if args.collect:
                summary, code = collect_batch(extractor, args.collect)
            elif args.mode == "batch":
                summary, code = submit_batch(extractor, chunks, documents)
            else:
                summary, code = run_sync(extractor, chunks, documents)
            write_json(cache_root / "runs" / f"{run_id}.json", summary | {"run_id": run_id})
    except (ValueError, OSError, RuntimeError, InvalidOperation, KeyError, TypeError) as error:
        print(f"Extraction stopped ({type(error).__name__}).", file=sys.stderr)
        return 1
    if code == 3:
        print(f"Anthropic credit exhausted. Processed {len(summary['completed_chunks'])} chunks, "
              f"cumulative USD {summary['cumulative_usd']}.", file=sys.stderr)
    _print_summary(summary)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

