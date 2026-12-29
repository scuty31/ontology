"""Exhaustive header-name inventory of the development filings (T-119 2.3).

--write: extract every name and its document count, keeping the classification already in the CSV.
--check: extract again and compare. Exit code 1 on any missing, extra or unclassified name, on an
EXCLUDED name without a reason, or if the rule dictionary disagrees with the CSV.
Only filings on the development list are opened; anything else is refused before it is opened.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
from collections.abc import Iterable
from pathlib import Path

from kgraph.extract.rules import RULES_CONFIG, RuleBook, header_candidates, header_name, load_rulebook, split_tables
from kgraph.extract.sections import Chunk, select_chunks
from kgraph.ingest.dart.document import ParsedDoc

ROOT = Path(__file__).resolve().parents[2]
RCEPT_LIST = ROOT / "data/work/t79/dev_rcept_list.txt"
DOCS = ROOT / "data/normalized/docs"
GOLD = ROOT / "eval/extraction_gold"
CSV_PATH = ROOT / "docs/reports/t119_header_names.csv"
COLUMNS = ("name", "doc_count", "first_rcept_no", "category", "types", "role_or_field", "reason")
CATEGORIES = ("COUNTERPARTY", "ATTRIBUTE", "AMBIGUOUS", "EXCLUDED")
REASONS = ("ROW_LABEL", "PERIOD", "DATA_VALUE", "ENTITY_NAME", "BODY_TEXT", "OTHER_TOPIC", "OTHER")


class BlockedOpen(PermissionError):
    pass


def make_guard(allowed: Iterable[Path], docs: Path = DOCS, gold: Path = GOLD):
    """Audit hook refusing filings outside the list, all gold files and listings of both folders."""
    allowed = {Path(os.path.abspath(path)) for path in allowed}
    closed = [Path(os.path.abspath(folder)) for folder in (docs, gold)]

    def guard(event, args):
        if event not in {"open", "os.listdir", "os.scandir", "glob.glob"} or not args:
            return
        if isinstance(args[0], int) or args[0] is None:
            return
        target = Path(os.path.abspath(os.fsdecode(args[0])))
        inside = any(folder == target or folder in target.parents for folder in closed)
        if inside and not (event == "open" and target in allowed):
            raise BlockedOpen("only filings on the development list may be opened")

    return guard


def read_receipts(path: Path = RCEPT_LIST) -> list[str]:
    receipts = path.read_text(encoding="utf-8").split()
    if not receipts or len(set(receipts)) != len(receipts) or not all(
            re.fullmatch(r"\d{14}", item) for item in receipts):
        raise ValueError("invalid development receipt list")
    return sorted(receipts)


def load_chunks(receipts: Iterable[str], docs: Path = DOCS) -> Iterable[Chunk]:
    for receipt in receipts:
        doc = ParsedDoc.model_validate_json((docs / f"{receipt}.json").read_bytes())
        yield from select_chunks(doc)


def inventory(chunks: Iterable[Chunk]) -> tuple[dict[str, set[str]], int]:
    """name -> receipts holding it in a header candidate row, and the number of tables."""
    seen: dict[str, set[str]] = {}
    tables = 0
    for chunk in chunks:
        for table in split_tables(chunk.text):
            tables += 1
            for row in header_candidates(table):
                for cell in row:
                    if name := header_name(cell):
                        seen.setdefault(name, set()).add(chunk.rcept_no)
    return seen, tables


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError("unexpected columns in the header name CSV")
        return list(reader)


def write_csv(path: Path, seen: dict[str, set[str]]) -> int:
    """Rewrite the inventory columns, keep the judgements. Returns the number of unclassified names."""
    old = {row["name"]: row for row in read_csv(path)} if path.exists() else {}
    path.parent.mkdir(parents=True, exist_ok=True)
    blank = 0
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, COLUMNS, lineterminator="\n")
        writer.writeheader()
        for name, receipts in sorted(seen.items(), key=lambda item: (-len(item[1]), item[0])):
            kept = {key: old.get(name, {}).get(key, "") for key in COLUMNS[3:]}
            blank += not kept["category"]
            writer.writerow({"name": name, "doc_count": len(receipts), "first_rcept_no": min(receipts), **kept})
    return blank


def dictionary_rows(book: RuleBook) -> dict[str, tuple[str, str, str]]:
    """What the CSV must say about each dictionary name: category, types, role_or_field."""
    rows = {name: ("COUNTERPARTY", "/".join(e.types), e.role) for name, e in book.counterparties.items()}
    rows |= {name: ("ATTRIBUTE", "/".join(e.types), e.field) for name, e in book.attributes.items()}
    rows |= {name: ("AMBIGUOUS", "", "/".join(e.roles)) for name, e in book.ambiguous.items()}
    return rows


def check(rows: list[dict[str, str]], seen: dict[str, set[str]], book: RuleBook) -> list[str]:
    problems = []
    listed: dict[str, dict[str, str]] = {}
    for row in rows:
        if row["name"] in listed:
            problems.append(f"duplicate name: {row['name']}")
        listed[row["name"]] = row
    problems += [f"missing name: {name}" for name in sorted(seen.keys() - listed.keys())]
    problems += [f"extra name: {name}" for name in sorted(listed.keys() - seen.keys())]
    for name, row in listed.items():
        if name in seen and (row["doc_count"] != str(len(seen[name])) or row["first_rcept_no"] != min(seen[name])):
            problems.append(f"document count or first receipt differs: {name}")
        if row["category"] not in CATEGORIES:
            problems.append(f"unclassified name: {name}")
        elif row["category"] == "EXCLUDED":
            code, _, detail = row["reason"].partition(":")
            if code not in REASONS or (code == "OTHER" and not detail.strip()):
                problems.append(f"excluded without a reason: {name}")
    expected = dictionary_rows(book)
    actual = {name: (row["category"], row["types"], row["role_or_field"]) for name, row in listed.items()
              if row["category"] in CATEGORIES[:3]}
    problems += [f"dictionary and CSV differ: {name}" for name in sorted(expected.keys() | actual.keys())
                 if expected.get(name) != actual.get(name)]
    # These words only qualify value columns that the dictionary already found.
    for name in {*book.periods["current"], *book.periods["previous"], *book.split_currency, *book.order_backlog}:
        if name in listed and listed[name]["category"] != "EXCLUDED":
            problems.append(f"qualifier is not EXCLUDED in the CSV: {name}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--rcept-list", type=Path, default=RCEPT_LIST)
    parser.add_argument("--docs-dir", type=Path, default=DOCS)
    parser.add_argument("--csv", type=Path, default=CSV_PATH)
    parser.add_argument("--rules", type=Path, default=RULES_CONFIG)
    args = parser.parse_args(argv)
    receipts = read_receipts(args.rcept_list)
    sys.addaudithook(make_guard((args.docs_dir / f"{item}.json" for item in receipts), args.docs_dir))
    seen, tables = inventory(load_chunks(receipts, args.docs_dir))
    print(f"documents {len(receipts)}, tables {tables}, names {len(seen)}")
    if args.write:
        blank = write_csv(args.csv, seen)
        print(f"written, unclassified {blank}")
        return 0
    problems = check(read_csv(args.csv), seen, load_rulebook(args.rules))
    for problem in problems[:50]:
        print(problem)
    print(f"problems {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
