"""Select the T-74 sample and prepare source packets and empty gold records."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

from kgraph.extract.sections import select_chunks, serialize_table
from kgraph.ingest.dart.document import ParsedDoc

from .gold_tools import GoldDoc, RECEIPT, read_index, write_gold

ALLOCATION = {"construction": (7, 7, 6), "battery": (4, 3, 3), "group": (7, 7, 6)}
YEARS = (2023, 2024, 2025)
KEYWORDS = re.compile("채무보증|지급보증|보증|채무인수|자금보충|책임준공|신용보강|매출처|매입처|거래처")
TABLE_LINE = re.compile(r"\[TABLE:([0-9]+)\]")


@dataclass(frozen=True)
class SelectedDoc:
    doc_key: str
    rcept_no: str
    corp_code: str
    corp_name: str
    stratum: str
    fiscal_year: int
    report_nm: str
    rcept_dt: str
    is_correction: bool
    chunk_count: int
    selected_chars: int
    document_chars: int


@dataclass(frozen=True)
class Selection:
    input_md5: dict[str, str]
    rule: str
    population: dict[str, int]
    selected: list[SelectedDoc]
    skipped: list[dict[str, str]]

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, indent=2) + "\n"

    @classmethod
    def read(cls, path: Path) -> Selection:
        content = json.loads(path.read_text(encoding="utf-8"))
        content["selected"] = [SelectedDoc(**row) for row in content["selected"]]
        return cls(**content)


def _receipt_doc(docs_dir: Path, receipt: str) -> ParsedDoc:
    if not re.fullmatch(RECEIPT, receipt):
        raise ValueError(f"Invalid receipt number: {receipt!r}")
    doc = ParsedDoc.model_validate_json((docs_dir / f"{receipt}.json").read_bytes())
    if doc.rcept_no != receipt:
        raise ValueError(f"Source JSON receipt does not match {receipt}")
    return doc


def select_gold_docs(manifest_path: Path, rcept_list_path: Path, docs_dir: Path) -> Selection:
    manifest = manifest_path.read_bytes()
    receipts = rcept_list_path.read_bytes()
    eligible = set(receipts.decode("utf-8-sig").split())
    candidates = defaultdict(list)
    known_receipts = set()
    population = Counter()
    for line in manifest.decode("utf-8-sig").splitlines():
        row = json.loads(line)
        receipt = row.get("rcept_no")
        if row["status"] != "OK" or receipt not in eligible:
            continue
        stratum, year = row["stratum"], row["fiscal_year"]
        if receipt in known_receipts or stratum not in ALLOCATION or year not in YEARS:
            raise ValueError(f"Duplicate receipt or invalid stratum/year: {receipt}")
        known_receipts.add(receipt)
        candidates[stratum, year].append(row)
        population[stratum] += 1

    picked = {}
    companies = set()
    skipped = []
    for stratum in ("battery", "construction", "group"):
        for year, quota in zip(YEARS, ALLOCATION[stratum], strict=True):
            cell = []
            picked[stratum, year] = cell
            ranked = sorted(candidates[stratum, year], key=lambda row: (
                hashlib.sha1(f"T-74|{row['rcept_no']}".encode()).hexdigest(), row["rcept_no"]
            ))
            for row in ranked:
                if len(cell) == quota:
                    break
                receipt, company = row["rcept_no"], row["corp_code"]
                if company in companies:
                    skipped.append({"rcept_no": receipt, "reason": "duplicate_company"})
                    continue
                doc = _receipt_doc(docs_dir, receipt)
                chunks = select_chunks(doc, 12000)
                if not chunks:
                    skipped.append({"rcept_no": receipt, "reason": "no_selected_chunks"})
                    continue
                companies.add(company)
                fields = {name: row[name] for name in (
                    "rcept_no", "corp_code", "corp_name", "stratum", "fiscal_year",
                    "report_nm", "rcept_dt", "is_correction",
                )}
                cell.append(dict(
                    fields, chunk_count=len(chunks), selected_chars=sum(len(chunk.text) for chunk in chunks),
                    document_chars=sum(len(s.text) + sum(len(serialize_table(t)) for t in s.tables)
                                       for s in doc.sections),
                ))
            if len(cell) != quota:
                raise ValueError(f"{stratum} {year}: selected {len(cell)} of {quota} required documents")
    ordered = (row for stratum in ALLOCATION for year in YEARS for row in picked[stratum, year])
    return Selection(
        {"manifest": hashlib.md5(manifest).hexdigest(), "rcept_list": hashlib.md5(receipts).hexdigest()},
        "SHA-1 of T-74|rcept_no; battery, construction, group; ascending fiscal year; unique company",
        {stratum: population[stratum] for stratum in ALLOCATION},
        [SelectedDoc(doc_key=f"D{number:02d}", **row) for number, row in enumerate(ordered, 1)],
        skipped,
    )


def _keyword_context(section) -> tuple[list[str], int]:
    lines = section.text.splitlines()
    hits = set()
    tables = {}
    for index, line in enumerate(lines):
        placeholder = TABLE_LINE.fullmatch(line.strip())
        if placeholder:
            table = serialize_table(section.tables[int(placeholder[1])])
            tables[index] = table
            if KEYWORDS.search(table):
                hits.add(index)
        elif KEYWORDS.search(line):
            hits.add(index)
    nearby = {index for hit in hits for index in range(max(0, hit - 2), min(len(lines), hit + 3))}
    rendered = []
    previous = -2
    for index in sorted(nearby):
        if index > previous + 1 and rendered:
            rendered.append("")
        rendered.append(tables.get(index, lines[index]))
        previous = index
    return rendered, len(hits)


def build_packets(selection: Selection, docs_dir: Path, out_dir: Path) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = []
    for row in selection.selected:
        if not re.fullmatch(r"D[0-9]{2}", row.doc_key):
            raise ValueError(f"Invalid packet document key: {row.doc_key!r}")
        doc = _receipt_doc(docs_dir, row.rcept_no)
        chunks = select_chunks(doc, 12000)
        if (len(chunks), sum(len(chunk.text) for chunk in chunks)) != (row.chunk_count, row.selected_chars):
            raise ValueError(f"Selected chunks changed for {row.rcept_no}")
        lines = [f"# {row.doc_key} {row.corp_name} — {row.report_nm}", "", "## 선택 청크", ""]
        for chunk in chunks:
            lines.extend([f"### {chunk.chunk_id} · {chunk.section_id} · {chunk.section_title}", "", chunk.text, ""])
        lines.extend(["## 미선택 섹션의 키워드 문맥", ""])
        selected_sections = {chunk.section_id for chunk in chunks}
        hit_count = 0
        for section in doc.sections:
            if section.level < 1 or section.section_id in selected_sections:
                continue
            context, hits = _keyword_context(section)
            if hits:
                lines.extend([f"### {section.section_id} · {section.title}", "", *context, ""])
                hit_count += hits
        packet = "\n".join(lines)
        (out_dir / f"{row.doc_key}_{row.rcept_no}.md").write_text(packet, encoding="utf-8", newline="\n")
        summary.append({"doc_key": row.doc_key, "chunk_count": row.chunk_count,
                        "selected_chars": row.selected_chars, "packet_chars": len(packet), "keyword_hits": hit_count})
    return summary


def init_gold(selection: Selection, gold_dir: Path, *, drafted_by: str, drafted_at: date) -> None:
    docs = [
        GoldDoc(**{field: getattr(row, field) for field in SelectedDoc.__annotations__ if field in GoldDoc.model_fields},
                drafted_by=drafted_by, drafted_at=drafted_at)
        for row in selection.selected
    ]
    for row in docs:
        path = gold_dir / f"{row.rcept_no}.jsonl"
        if path.exists() and path.stat().st_size:
            raise ValueError(f"Refusing to reset nonempty relations: {path}")
    if (gold_dir / "index.jsonl").exists() and read_index(gold_dir) != docs:
        raise ValueError(f"Refusing to replace a different gold index: {gold_dir}")
    write_gold(gold_dir, docs, [])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    select = commands.add_parser("select")
    select.add_argument("--manifest", type=Path, required=True)
    select.add_argument("--rcept-list", type=Path, required=True)
    select.add_argument("--docs-dir", type=Path, required=True)
    select.add_argument("--out", type=Path, required=True)
    packets = commands.add_parser("packets")
    packets.add_argument("--selection", type=Path, required=True)
    packets.add_argument("--docs-dir", type=Path, required=True)
    packets.add_argument("--out-dir", type=Path, required=True)
    init = commands.add_parser("init")
    init.add_argument("--selection", type=Path, required=True)
    init.add_argument("--gold", type=Path, required=True)
    init.add_argument("--drafted-by", required=True)
    init.add_argument("--drafted-at", type=date.fromisoformat, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "select":
            selection = select_gold_docs(args.manifest, args.rcept_list, args.docs_dir)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(selection.to_json(), encoding="utf-8", newline="\n")
            summary = {"selected": len(selection.selected), "skipped": len(selection.skipped)}
        elif args.command == "packets":
            summary = build_packets(Selection.read(args.selection), args.docs_dir, args.out_dir)
        else:
            selection = Selection.read(args.selection)
            init_gold(selection, args.gold, drafted_by=args.drafted_by, drafted_at=args.drafted_at)
            summary = {"initialized": len(selection.selected)}
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(summary, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
