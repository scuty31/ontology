"""Read, validate and review F-29 extraction gold records."""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
from collections import Counter, defaultdict
from collections.abc import Iterable
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, ValidationError, model_validator

from kgraph.common.io import write_jsonl
from kgraph.extract.llm import _RelationFields
from kgraph.extract.sections import select_chunks, serialize_table
from kgraph.ingest.dart.document import ParsedDoc

GOLD_DIR = Path("eval/extraction_gold")
RECEIPT = r"[0-9]{14}"
CORP_CODE = r"[0-9]{8}"
GOLD_ID = r"G-[0-9]{14}-[0-9]{3}"
RceptNo = Annotated[str, Field(strict=True, pattern=f"^{RECEIPT}$")]
CorpCode = Annotated[str, Field(strict=True, pattern=f"^{CORP_CODE}$")]
Decision = Literal["O", "M", "X", "A"]
TYPES = Literal["GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO"]
ACCEPTED = {"O", "M", "A"}
KEY_CELLS = {"rcept_no", "corp_code", "section_id", "chunk_id"}
COLUMNS = (
    "row_type", "doc_key", "gold_id", "decision", "doc_done", "rcept_no", "corp_code", "corp_name",
    "stratum", "fiscal_year", "chunk_id", "section_id", "section_title", "rel_type", "subject_name",
    "object_name", "is_anonymous", "creditor_name", "amount", "amount_unit_raw", "currency",
    "amount_basis", "ratio_pct", "product", "enhancement_type", "start_date", "end_date", "basis_date",
    "confidence", "evidence_text", "review_note",
)
LOCKED = KEY_CELLS | {"row_type", "doc_key", "gold_id", "corp_name", "stratum", "fiscal_year", "section_title"}
VALUE_FIELDS = ("rel_type", *_RelationFields.model_fields, "review_note")


def _iso_date(value) -> date:
    if type(value) is date:
        return value
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(value)


IsoDate = Annotated[date, BeforeValidator(_iso_date)]


class GoldDoc(BaseModel):
    model_config = ConfigDict(extra="forbid")
    doc_key: str = Field(pattern=r"^D(?:0[1-9]|[1-9][0-9])$")
    rcept_no: RceptNo
    corp_code: CorpCode
    corp_name: str
    stratum: Literal["construction", "battery", "group"]
    fiscal_year: int = Field(strict=True)
    report_nm: str
    rcept_dt: IsoDate
    chunk_count: int = Field(strict=True, ge=0)
    drafted_by: str
    drafted_at: IsoDate
    doc_status: Literal["DRAFT", "REVIEWED"] = "DRAFT"
    reviewer: str | None = None
    reviewed_at: IsoDate | None = None


class GoldRelation(_RelationFields):
    gold_id: str = Field(pattern=f"^{GOLD_ID}$")
    rcept_no: RceptNo
    corp_code: CorpCode
    chunk_id: str | None
    section_id: str = Field(min_length=1)
    section_title: str
    rel_type: TYPES
    decision: Decision | None = None
    reviewer: str | None = None
    reviewed_at: IsoDate | None = None
    review_note: str | None = None

    @model_validator(mode="after")
    def check_relation(self):
        if not self.gold_id.startswith(f"G-{self.rcept_no}-"):
            raise ValueError("gold_id must encode rcept_no")
        if self.amount is not None and not (self.amount_unit_raw or "").strip():
            raise ValueError("amount requires amount_unit_raw")
        allowed = {
            "GUARANTEES": {None, "채무보증"},
            "CREDIT_ENHANCEMENT": {"채무인수", "자금보충", "책임준공", "기타"},
            "SUPPLIES_TO": {None},
        }
        if self.enhancement_type not in allowed[self.rel_type]:
            raise ValueError("enhancement_type does not match rel_type")
        parsed = [date.fromisoformat(value) if value is not None else None
                  for value in (self.start_date, self.end_date, self.basis_date)]
        if parsed[0] and parsed[1] and parsed[0] > parsed[1]:
            raise ValueError("start_date is after end_date")
        return self


class Issue(BaseModel):
    path: str
    line: int | None
    gold_id: str | None
    code: str
    severity: Literal["error", "warning"]
    message: str


class ValidationReport(BaseModel):
    issues: list[Issue] = Field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [issue for issue in self.issues if issue.severity == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [issue for issue in self.issues if issue.severity == "warning"]

    def add(self, path: Path, code: str, message: str, *, line: int | None = None,
            gold_id: str | None = None, severity: Literal["error", "warning"] = "error") -> None:
        self.issues.append(Issue(path=str(path), line=line, gold_id=gold_id, code=code,
                                 severity=severity, message=message))


class ImportReport(ValidationReport):
    row_count: int = 0
    decisions: dict[str, int] = Field(default_factory=dict)
    changed_documents: list[str] = Field(default_factory=list)


def normalize_ws(text: str) -> str:
    return " ".join(text.split())


def _records(path: Path, model, report: ValidationReport):
    try:
        lines = path.read_text(encoding="utf-8").split("\n")
    except (OSError, UnicodeError) as error:
        report.add(path, "READ_ERROR", str(error))
        return []
    records = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except ValueError as error:
            report.add(path, "JSON_ERROR", str(error), line=number)
            continue
        try:
            records.append((number, model.model_validate(raw)))
        except ValidationError as error:
            identifier = raw.get("gold_id") if isinstance(raw, dict) else None
            for detail in error.errors(include_input=False, include_url=False):
                key = detail["loc"][0] if detail["loc"] else None
                code = "KEY_FORMAT" if key in {"rcept_no", "corp_code"} else "MODEL_ERROR"
                report.add(path, code, f"{key or 'record'}: {detail['msg']}", line=number,
                           gold_id=identifier if isinstance(identifier, str) else None)
    return records


def _read(path: Path, model):
    report = ValidationReport()
    records = _records(path, model, report)
    if report.errors:
        raise ValueError(report.errors[0].model_dump_json())
    return [record for _, record in records]


def read_index(gold_dir: Path) -> list[GoldDoc]:
    return _read(Path(gold_dir) / "index.jsonl", GoldDoc)


def read_relations(gold_dir: Path, rcept_no: str) -> list[GoldRelation]:
    if not isinstance(rcept_no, str) or re.fullmatch(RECEIPT, rcept_no) is None:
        raise ValueError("rcept_no must be a 14-digit string")
    return _read(Path(gold_dir) / f"{rcept_no}.jsonl", GoldRelation)


def load_gold(gold_dir: Path, *, require_reviewed: bool) -> tuple[list[GoldDoc], list[GoldRelation]]:
    report = validate_gold(gold_dir, require_reviewed=require_reviewed)
    if report.errors:
        raise ValueError(report.errors[0].model_dump_json())
    docs = read_index(gold_dir)
    return docs, [rel for doc in docs for rel in read_relations(gold_dir, doc.rcept_no)
                  if rel.decision in ACCEPTED]


def write_gold(gold_dir: Path, docs: Iterable[GoldDoc], relations: Iterable[GoldRelation]) -> None:
    root = Path(gold_dir)
    docs = sorted(docs, key=lambda doc: doc.doc_key)
    by_receipt = {doc.rcept_no: [] for doc in docs}
    if len(by_receipt) != len(docs) or len({doc.doc_key for doc in docs}) != len(docs):
        raise ValueError("duplicate document key or receipt")
    for rel in relations:
        if rel.rcept_no not in by_receipt:
            raise ValueError(f"unknown relation receipt {rel.rcept_no}")
        by_receipt[rel.rcept_no].append(rel)
    for doc in docs:
        write_jsonl(root / f"{doc.rcept_no}.jsonl", sorted(by_receipt[doc.rcept_no], key=lambda rel: rel.gold_id))
    write_jsonl(root / "index.jsonl", docs)


def _source(doc: GoldDoc, docs_dir: Path, allowed: set[str], report: ValidationReport):
    path = docs_dir / f"{doc.rcept_no}.json"
    if doc.rcept_no not in allowed:
        report.add(path, "RECEIPT_NOT_ALLOWED", "receipt absent from selected list")
        return None
    try:
        parsed = ParsedDoc.model_validate_json(path.read_text(encoding="utf-8"))
        if parsed.rcept_no != doc.rcept_no:
            raise ValueError("source receipt differs from document receipt")
        chunks = {chunk.chunk_id: chunk.text for chunk in select_chunks(parsed)}
        sections = {section.section_id: section for section in parsed.sections if section.level >= 1}
        return chunks, sections
    except (ValueError, OSError) as error:
        report.add(path, "SOURCE_ERROR", str(error).splitlines()[0])
        return None


def _source_match(rel: GoldRelation, source) -> bool:
    chunks, sections = source
    if rel.chunk_id is not None:
        body = chunks.get(rel.chunk_id)
    else:
        section = sections.get(rel.section_id)
        body = None
        if section is not None:
            def render(match):
                index = int(match.group(1))
                return serialize_table(section.tables[index]) if index < len(section.tables) else match[0]
            body = re.sub(r"\[TABLE:([0-9]+)\]", render, section.text)
    evidence = normalize_ws(rel.evidence_text)
    return bool(evidence and body is not None and evidence in normalize_ws(body))


def _validate_records(root: Path, docs, groups, report, *, docs_dir=None, rcept_list=None,
                      require_reviewed=False):
    allowed = None
    if (docs_dir is None) != (rcept_list is None):
        report.add(root, "SOURCE_OPTIONS", "docs_dir and rcept_list must be supplied together")
    elif rcept_list is not None:
        try:
            allowed = set(Path(rcept_list).read_text(encoding="utf-8-sig").split())
        except (OSError, UnicodeError) as error:
            report.add(Path(rcept_list), "READ_ERROR", str(error))
    receipts, doc_keys, gold_ids = set(), set(), set()
    for line, doc in docs:
        receipt = doc.rcept_no
        path = root / f"{receipt}.jsonl"
        if receipt in receipts or doc.doc_key in doc_keys:
            report.add(root / "index.jsonl", "DUPLICATE_DOC", "duplicate receipt or doc_key", line=line)
        receipts.add(receipt)
        doc_keys.add(doc.doc_key)
        if require_reviewed and doc.doc_status != "REVIEWED":
            report.add(root / "index.jsonl", "UNREVIEWED", "document is still a draft", line=line)
        source = _source(doc, Path(docs_dir), allowed, report) if allowed is not None else None
        duplicates = set()
        for number, rel in groups.get(receipt, []):
            location = {"line": number, "gold_id": rel.gold_id}
            if rel.rcept_no != receipt or rel.corp_code != doc.corp_code:
                report.add(path, "DOCUMENT_MISMATCH", "relation keys do not match document", **location)
            if rel.gold_id in gold_ids:
                report.add(path, "DUPLICATE_GOLD_ID", "gold_id is already in use", **location)
            gold_ids.add(rel.gold_id)
            if require_reviewed and rel.decision is None:
                report.add(path, "UNREVIEWED", "relation decision is missing", **location)
            signature = (rel.rel_type, rel.subject_name, rel.object_name, rel.amount, rel.amount_unit_raw,
                         rel.start_date, rel.end_date, normalize_ws(rel.evidence_text))
            if signature in duplicates:
                report.add(path, "DUPLICATE", "repeated relationship candidate", severity="warning", **location)
            duplicates.add(signature)
            if rel.rel_type != "SUPPLIES_TO" and rel.product is not None:
                report.add(path, "PRODUCT_NOT_SUPPLY", "product is only used for SUPPLIES_TO rows",
                           severity="warning", **location)
            if source is not None and not _source_match(rel, source):
                report.add(path, "EVIDENCE_NOT_FOUND", "evidence absent from the selected source", **location)


def validate_gold(gold_dir: Path, *, docs_dir: Path | None = None, rcept_list: Path | None = None,
                  require_reviewed: bool = False) -> ValidationReport:
    root = Path(gold_dir)
    report = ValidationReport()
    docs = _records(root / "index.jsonl", GoldDoc, report)
    receipts = {doc.rcept_no for _, doc in docs}
    groups = {receipt: _records(root / f"{receipt}.jsonl", GoldRelation, report) for receipt in sorted(receipts)}
    if root.is_dir():
        for path in sorted(root.iterdir()):
            if path.name in {"index.jsonl", "selection.json", "REVIEW_GUIDE.md", "review"}:
                continue
            if re.fullmatch(f"{RECEIPT}\\.jsonl", path.name):
                if path.stem not in receipts:
                    report.add(path, "ORPHAN_RELATIONS", "receipt missing from index.jsonl")
            else:
                report.add(path, "UNEXPECTED_FILE", "outside gold-set layout", severity="warning")
    _validate_records(root, docs, groups, report, docs_dir=docs_dir, rcept_list=rcept_list,
                      require_reviewed=require_reviewed)
    return report


def _row(doc: GoldDoc, rel: GoldRelation | None = None) -> dict:
    row = {field: getattr(doc, field) for field in
           ("doc_key", "rcept_no", "corp_code", "corp_name", "stratum", "fiscal_year")}
    if rel is None:
        return row | {"row_type": "DOC", "section_title": doc.report_nm,
                      "doc_done": "Y" if doc.doc_status == "REVIEWED" else ""}
    return row | {key: value for key, value in rel.model_dump().items() if key in COLUMNS} | {"row_type": "REL"}


def _formula_prefix(value: str) -> bool:
    return value.lstrip().startswith(("=", "+", "-", "@"))


def _excel_cell(key: str, value):
    if value is None:
        return ""
    if key in KEY_CELLS and value != "":
        return '="' + str(value).replace('"', '""') + '"'
    if isinstance(value, str) and (_formula_prefix(value) or value.startswith("'")):
        return "'" + value
    return value


def export_review_csv(gold_dir: Path, out_csv: Path, *, doc_keys: Iterable[str] | None = None) -> int:
    docs = sorted(read_index(gold_dir), key=lambda doc: doc.doc_key)
    selected = set(doc_keys) if doc_keys is not None else {doc.doc_key for doc in docs}
    if selected - {doc.doc_key for doc in docs}:
        raise ValueError("unknown doc_key in document selection")
    count = 0
    out_csv = Path(out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS)
        writer.writeheader()
        for doc in docs:
            if doc.doc_key not in selected:
                continue
            relations = sorted(read_relations(gold_dir, doc.rcept_no), key=lambda rel: rel.gold_id)
            count += len(relations)
            for row in [_row(doc), *(_row(doc, rel) for rel in relations)]:
                writer.writerow({key: _excel_cell(key, value) for key, value in row.items()})
    return count


def _unwrap(value: str) -> str:
    if value.startswith('="') and value.endswith('"'):
        return value[2:-1].replace('""', '"')
    if value.startswith("''") or (value.startswith("'") and _formula_prefix(value[1:])):
        return value[1:]
    return value


def _excel_changed(value: str, original: str) -> bool:
    if value.isascii() and value.isdigit() and original.isascii() and original.isdigit():
        return len(value) < len(original) and value.zfill(len(original)) == original
    if not original.isascii() or not original.isdigit():
        return False
    if re.fullmatch(r"[0-9]{1,3}(?:,[0-9]{3})+", value):
        return int(value.replace(",", "")) == int(original)
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?[eE]\+?[0-9]+", value):
        rounded = Decimal(value)
        tolerance = Decimal(1).scaleb(rounded.as_tuple().exponent) / 2
        return abs(Decimal(original) - rounded) <= tolerance
    return False


def _check_locked(row, expected, report, path, number):
    for key in sorted(LOCKED):
        actual = _unwrap(row[key])
        original = str(expected[key]) if expected.get(key) is not None else ""
        if actual == original:
            continue
        if key in KEY_CELLS and _excel_changed(actual, original):
            report.add(path, "KEY_RESTORED", f"{key} restored", line=number, severity="warning")
        else:
            report.add(path, "LOCKED_FIELD_CHANGED", f"{key} differs from the original", line=number)


def _parse_values(row, fallback):
    values = {}
    for key in VALUE_FIELDS:
        text = _unwrap(row[key] if key == "evidence_text" else row[key].strip())
        value = text if text != "" else None
        if key == "confidence" and value is None:
            value = fallback
        elif value is not None and key in {"start_date", "end_date", "basis_date"}:
            match = re.fullmatch(r"([0-9]{4})([-/.])([0-9]{1,2})\2([0-9]{1,2})", value)
            if match is None:
                raise ValueError(f"{key}: invalid date")
            value = date(*(int(match[i]) for i in (1, 3, 4))).isoformat()
        elif value is not None and key in {"amount", "ratio_pct", "confidence"}:
            text = value.removesuffix("%") if key == "ratio_pct" else value
            number = Decimal(text.replace(",", "") if key == "amount" else text)
            value = float(number)
            if not math.isfinite(value):
                raise ValueError(f"{key}: expected finite number")
            if key == "amount" and number == number.to_integral_value():
                value = int(number)
        elif key == "is_anonymous":
            if not isinstance(value, str) or value.lower() not in {"true", "false", "1", "0"}:
                raise ValueError("is_anonymous: use TRUE or FALSE")
            value = value.lower() in {"true", "1"}
        values[key] = value
    return values


def _review_csv(path, report):
    try:
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp949")
            report.add(path, "ENCODING_CP949", "read Excel CSV as CP949", severity="warning")
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        if (reader.fieldnames is None or set(COLUMNS) - set(reader.fieldnames)
                or len(set(reader.fieldnames)) != len(reader.fieldnames)):
            report.add(path, "CSV_HEADER", "required header missing or duplicated")
            return []
        return [(reader.line_num, row) for row in reader]
    except (OSError, UnicodeError, csv.Error) as error:
        report.add(path, "CSV_READ_ERROR", str(error))
        return []


def _import_rows(rows, docs, relations, reviewer, reviewed_at, report, path):
    by_key = {doc.doc_key: doc for doc in docs}
    by_receipt = {doc.rcept_no: doc for doc in docs}
    updated = dict(relations)
    next_number = defaultdict(int)
    prior_additions = defaultdict(list)
    add_occurrence = Counter()
    for rel in relations.values():
        next_number[rel.rcept_no] = max(next_number[rel.rcept_no], int(rel.gold_id[-3:]))
        if rel.decision == "A":
            prior_additions[_addition_key(rel)].append(rel)
    done, seen_rel, decisions = {}, set(), Counter()
    stamp = {"reviewer": reviewer, "reviewed_at": reviewed_at}
    for number, row in rows:
        if None in row or any(row.get(key) is None for key in COLUMNS):
            report.add(path, "CSV_ROW", "field count does not match header", line=number)
            continue
        kind, key, gold_id, decision = (row[name].strip() for name in ("row_type", "doc_key", "gold_id", "decision"))
        try:
            if kind == "DOC":
                doc = by_key[key]
                if key in done or row["doc_done"].strip() not in {"", "Y"}:
                    raise ValueError("duplicate DOC row or invalid doc_done")
                _check_locked(row, _row(doc), report, path, number)
                done[key] = row["doc_done"].strip() == "Y"
                continue
            if kind != "REL" or decision not in {"", "O", "M", "X", "A"}:
                raise ValueError("invalid row_type or decision")
            if gold_id:
                if gold_id in seen_rel:
                    raise ValueError("duplicate relation row")
                seen_rel.add(gold_id)
                original = relations[gold_id]
                doc = by_receipt[original.rcept_no]
                _check_locked(row, _row(doc, original), report, path, number)
                if not decision:
                    continue
                if decision == "A" and original.decision != "A":
                    raise ValueError("use an empty gold_id for a new A row")
                values = _parse_values(row, original.confidence)
                if decision == "O":
                    if any(values[key] != getattr(original, key) for key in VALUE_FIELDS):
                        decision = "M"
                        report.add(path, "EDIT_MARKED_M", "edited O row recorded as M", line=number,
                                   gold_id=gold_id, severity="warning")
                    elif original.decision == "M":
                        decision = "M"
                metadata = stamp if decision != original.decision else {}
                updated[gold_id] = GoldRelation.model_validate(original.model_dump() | values | metadata
                                                               | {"decision": decision})
            else:
                if decision != "A":
                    raise ValueError("missing gold_id")
                doc = by_key[key]
                for column in ("rcept_no", "corp_code"):
                    raw = _unwrap(row[column].strip())
                    if raw and raw != getattr(doc, column) and not _excel_changed(raw, getattr(doc, column)):
                        raise ValueError(f"{column} differs from document")
                count = next_number[doc.rcept_no] + 1
                item = GoldRelation.model_validate(_parse_values(row, 1.0) | stamp | {
                    "gold_id": f"G-{doc.rcept_no}-{min(count, 999):03d}",
                    "rcept_no": doc.rcept_no, "corp_code": doc.corp_code,
                    "chunk_id": _unwrap(row["chunk_id"].strip()) or None,
                    "section_id": _unwrap(row["section_id"].strip()),
                    "section_title": _unwrap(row["section_title"].strip()), "decision": "A",
                })
                signature = _addition_key(item)
                existing = prior_additions[signature]
                occurrence = add_occurrence[signature]
                add_occurrence[signature] += 1
                if occurrence >= len(existing):
                    if count > 999:
                        raise ValueError("document has no remaining gold_id numbers")
                    updated[item.gold_id] = item
                    next_number[doc.rcept_no] = count
            decisions[decision] += 1
        except (ValueError, KeyError, InvalidOperation, OverflowError) as error:
            report.add(path, "CSV_VALUE", str(error).splitlines()[0], line=number, gold_id=gold_id or None)
    report.decisions = dict(sorted(decisions.items()))
    grouped = defaultdict(list)
    for rel in updated.values():
        grouped[rel.rcept_no].append(rel)
    revised = []
    for doc in docs:
        if doc.doc_key not in done:
            revised.append(doc)
            continue
        reviewed = done[doc.doc_key] and all(rel.decision for rel in grouped[doc.rcept_no])
        if reviewed and doc.doc_status != "REVIEWED":
            doc = doc.model_copy(update={"doc_status": "REVIEWED", **stamp})
        elif not reviewed and doc.doc_status != "DRAFT":
            doc = doc.model_copy(update={"doc_status": "DRAFT", "reviewer": None, "reviewed_at": None})
        revised.append(doc)
    return revised, grouped


def _addition_key(rel: GoldRelation) -> tuple:
    fields = ("rcept_no", "chunk_id", "section_id", "section_title", *VALUE_FIELDS)
    return tuple(getattr(rel, key) for key in fields)


def import_review_csv(csv_path: Path, gold_dir: Path, *, reviewer: str, reviewed_at: date,
                      docs_dir: Path | None = None, rcept_list: Path | None = None) -> ImportReport:
    path, root = Path(csv_path), Path(gold_dir)
    report = ImportReport()
    if not reviewer.strip() or type(reviewed_at) is not date:
        report.add(path, "REVIEW_METADATA", "reviewer and review date are required")
    original = validate_gold(root)
    report.issues.extend(original.errors)
    rows = _review_csv(path, report)
    report.row_count = len(rows)
    if not report.errors:
        docs = read_index(root)
        before = {doc.rcept_no: read_relations(root, doc.rcept_no) for doc in docs}
        relations = {rel.gold_id: rel for group in before.values() for rel in group}
        revised, by_receipt = _import_rows(rows, docs, relations, reviewer, reviewed_at, report, path)
        _validate_records(root, list(enumerate(revised, 1)),
                          {receipt: list(enumerate(items, 1)) for receipt, items in by_receipt.items()},
                          report, docs_dir=docs_dir, rcept_list=rcept_list)
        if not report.errors:
            report.changed_documents = sorted(
                doc.doc_key for doc, previous in zip(revised, docs, strict=True)
                if doc != previous or sorted(by_receipt[doc.rcept_no], key=lambda rel: rel.gold_id)
                != sorted(before[doc.rcept_no], key=lambda rel: rel.gold_id)
            )
            if report.changed_documents:
                write_gold(root, revised, (rel for group in by_receipt.values() for rel in group))
    output = path.with_name(path.name + ".import_report.json")
    output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    validate = subs.add_parser("validate")
    export = subs.add_parser("export-csv")
    load = subs.add_parser("import-csv")
    for command in (validate, export, load):
        command.add_argument("--gold", type=Path, default=GOLD_DIR)
    for command in (validate, load):
        command.add_argument("--docs-dir", type=Path)
        command.add_argument("--rcept-list", type=Path)
    validate.add_argument("--require-reviewed", action="store_true")
    export.add_argument("--out", required=True, type=Path)
    export.add_argument("--doc-keys")
    load.add_argument("--csv", required=True, type=Path)
    load.add_argument("--reviewer", required=True)
    load.add_argument("--reviewed-at", required=True, type=date.fromisoformat)
    args = parser.parse_args(argv)
    try:
        if args.command == "export-csv":
            keys = args.doc_keys.split(",") if args.doc_keys else None
            print(json.dumps({"relations_exported": export_review_csv(args.gold, args.out, doc_keys=keys)}))
            return 0
        options = {"docs_dir": args.docs_dir, "rcept_list": args.rcept_list}
        if args.command == "validate":
            report = validate_gold(args.gold, require_reviewed=args.require_reviewed, **options)
        else:
            report = import_review_csv(args.csv, args.gold, reviewer=args.reviewer,
                                       reviewed_at=args.reviewed_at, **options)
        print(report.model_dump_json())
        return int(bool(report.errors))
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
