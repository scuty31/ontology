"""Reassign gold evidence to v2 chunks and merge reviewed supplement drafts."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

from eval.extraction.gold_tools import (
    GoldRelation, export_review_csv, normalize_ws, read_index, read_relations, write_gold,
)
from kgraph.extract.sections import select_chunks
from kgraph.ingest.dart.document import ParsedDoc


def rechunk(relations, chunks):
    by_section = defaultdict(list)
    for chunk in chunks:
        by_section[chunk.section_id].append((chunk.chunk_id, normalize_ws(chunk.text)))
    for rel in relations:
        evidence = normalize_ws(rel.evidence_text)
        chunk_id = next((cid for cid, body in by_section[rel.section_id]
                         if evidence and evidence in body), None)
        yield rel.model_copy(update={"chunk_id": chunk_id})


def signature(rel):
    return (rel.rcept_no, rel.rel_type, rel.subject_name, rel.object_name, rel.creditor_name,
            rel.amount, rel.amount_unit_raw, rel.start_date, rel.end_date,
            normalize_ws(rel.evidence_text))


def merge_supplements(docs, existing, supplements):
    by_receipt = {doc.rcept_no: doc for doc in docs}
    ids = set()
    signatures = set()
    for rel in existing:
        if rel.gold_id in ids:
            raise ValueError(f"duplicate gold_id: {rel.gold_id}")
        ids.add(rel.gold_id)
        signatures.add(signature(rel))
    added = []
    for root in supplements:
        for path in sorted(Path(root).glob("*.jsonl")):
            if path.name == "index.jsonl":
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                raw = json.loads(line)
                rel = GoldRelation.model_validate({k: v for k, v in raw.items()
                                                   if k in GoldRelation.model_fields}
                                                  | {"decision": None, "reviewer": None,
                                                     "reviewed_at": None, "review_note": None})
                if rel.gold_id in ids:
                    raise ValueError(f"duplicate gold_id: {rel.gold_id}")
                if signature(rel) in signatures:
                    raise ValueError(f"duplicate relationship: {rel.gold_id}")
                doc = by_receipt.get(rel.rcept_no)
                if doc is None or doc.corp_code != rel.corp_code or path.stem != rel.rcept_no:
                    raise ValueError(f"document mismatch: {rel.gold_id}")
                added.append(rel)
                ids.add(rel.gold_id)
                signatures.add(signature(rel))
    return added


def transform(gold_dir, docs_dir, supplements=(), review_csv=None):
    docs = read_index(gold_dir)
    existing = [rel for doc in docs for rel in read_relations(gold_dir, doc.rcept_no)]
    added = merge_supplements(docs, existing, supplements)
    groups = defaultdict(list)
    for rel in existing + added:
        groups[rel.rcept_no].append(rel)
    refreshed = []
    for doc in docs:
        source = ParsedDoc.model_validate_json((Path(docs_dir) / f"{doc.rcept_no}.json").read_text(encoding="utf-8"))
        if source.rcept_no != doc.rcept_no:
            raise ValueError(f"source receipt mismatch: {doc.rcept_no}")
        refreshed.extend(rechunk(groups[doc.rcept_no], select_chunks(source, rules_version="v2")))
    affected = {rel.rcept_no for rel in added}
    docs = [doc.model_copy(update={"doc_status": "DRAFT", "reviewer": None, "reviewed_at": None})
            if doc.rcept_no in affected and doc.doc_status == "REVIEWED" else doc for doc in docs]
    write_gold(gold_dir, docs, refreshed)
    if review_csv is not None:
        export_review_csv(gold_dir, review_csv)
        added_ids = {rel.gold_id for rel in added}
        with Path(review_csv).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            fields = reader.fieldnames
            rows = [row for row in reader if row["row_type"] == "DOC" or row["gold_id"] in added_ids]
        with Path(review_csv).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    return {"existing": len(existing), "added": len(added), "total": len(refreshed)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, required=True)
    parser.add_argument("--docs-dir", type=Path, required=True)
    parser.add_argument("--supplement", type=Path, action="append", default=[])
    parser.add_argument("--review-csv", type=Path)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(transform(args.gold, args.docs_dir, args.supplement, args.review_csv)))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
