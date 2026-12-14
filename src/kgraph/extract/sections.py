"""Select filing sections and emit reproducible, table-preserving chunks."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import sha1
import json
import logging
from pathlib import Path
import re
from statistics import mean, median
from typing import get_args
import unicodedata

from pydantic import BaseModel, Field, ValidationError
import yaml

from kgraph.common.models import RelType
from kgraph.ingest.dart.document import ParsedDoc, Section, plain_text

logger = logging.getLogger(__name__)
CONFIG = Path(__file__).resolve().parents[3] / "config" / "extract_sections.yaml"
DEFAULT_RULES_VERSION = "v1"
RULES_CONFIG = {"v1": CONFIG, "v2": CONFIG.with_name("extract_sections_v2.yaml")}
_TABLE = re.compile(r"\[TABLE:([0-9]+)\]")
_PREFIX = re.compile(
    r"^\s*(?:\([0-9]+\)|[0-9]+(?:[.-][0-9]+)*[.)]|[IVXLCDM]+[.)]|[가-힣][.)]|[0-9]+\s+)",
    re.IGNORECASE,
)
_NOTE = re.compile(r"^\d{1,2}(?:\.[0-9]{1,2})*\.(?=\s*[^\d\s])\s*|^\d{1,2}(?:\.[0-9]{1,2})+\s+")
_NOTE_BODY = re.compile(
    r"\s+(?:\d{1,2}[.-]\d{1,2}\.|(?:연결실체|연결기업|당사|지배기업)(?:는|의|가)\s)"
    r"|[.!?](?:\s|$)"
)


class Chunk(BaseModel):
    """Offsets index document plain text, where tables are still placeholders."""

    chunk_id: str
    rcept_no: str
    section_id: str
    section_title: str
    text: str
    char_start: int
    char_end: int
    target_rel_types: list[RelType]
    text_sha1: str


class SectionRule(BaseModel):
    name: str
    level: int = Field(ge=1, le=2)
    parent: str | None = None
    include: list[str] = Field(min_length=1)
    exclude: list[str] = Field(default_factory=list)
    enabled: bool = True
    note_blocks: list[str] | None = None
    fallback_for: str | None = None
    min_untabled_chars: int | None = Field(default=None, ge=1)
    target_rel_types: list[RelType] = Field(min_length=1)

    def matches(self, section: Section, parent: str) -> bool:
        title = normalize_title(section.title)
        return (self.enabled and section.level == self.level
                and (self.parent is None or normalize_title(self.parent) in parent)
                and any(normalize_title(key) in title for key in self.include)
                and not any(normalize_title(key) in title for key in self.exclude)
                and (self.min_untabled_chars is None or bool(section.tables)
                     or len(section.text.strip()) >= self.min_untabled_chars))


def normalize_title(title: str) -> str:
    # Preserve the token boundary when NFKC turns a circled digit into a digit.
    marked = re.sub(r"^[\s]*([①-⑳])", r"\1.", title)
    normalized = unicodedata.normalize("NFKC", marked)
    return "".join(_PREFIX.sub("", normalized, count=1).split())


def load_rules(path: Path = CONFIG) -> list[SectionRule]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("The section dictionary must be a list of rules.")
    try:
        rules = [SectionRule.model_validate(item) for item in data]
    except ValidationError as error:
        raise ValueError("Invalid extraction section rule.") from error
    names = {rule.name for rule in rules}
    if len(names) != len(rules) or any(
        not set(rule.target_rel_types) <= (set(get_args(RelType)) - {"HOLDS_SHARES"})
        or (rule.fallback_for is not None and rule.fallback_for not in names - {rule.name})
        or not all(normalize_title(key) for key in rule.include + rule.exclude + (rule.note_blocks or []))
        for rule in rules
    ):
        raise ValueError("Invalid section rule name, keyword, fallback or relation type.")
    return rules


def _rules_for_version(version: str | None) -> list[SectionRule]:
    version = DEFAULT_RULES_VERSION if version is None else version
    if version not in RULES_CONFIG:
        raise ValueError(f"Unknown extraction section rules version: {version!r}")
    return load_rules() if version == "v1" else load_rules(RULES_CONFIG[version])


def serialize_table(table: list[list[str]]) -> str:
    width = max(map(len, table), default=0)
    if not width:
        return ""
    rows = [row + [""] * (width - len(row)) for row in table]
    rows.insert(1, ["---"] * width)
    return "\n".join("|" + "|".join(cell.replace("|", r"\|") for cell in row) + "|" for row in rows)


@dataclass(frozen=True)
class _Line:
    start: int
    end: int
    source: str
    rendered: str
    table_index: int | None = None


def _section_lines(section: Section) -> list[_Line]:
    offset = section.char_offset + (len(section.title) + 1 if section.title else 0)
    lines = []
    for source in section.text.split("\n"):
        match = _TABLE.fullmatch(source)
        index = int(match[1]) if match else None
        rendered = serialize_table(section.tables[index]) if index is not None else source
        lines.append(_Line(offset, offset + len(source), source, rendered, index))
        offset += len(source) + 1
    return lines


def _note_ranges(lines: list[_Line], keywords: list[str]) -> tuple[list[tuple[int, int]], bool]:
    boundaries = []
    for index, line in enumerate(lines):
        header = _NOTE.match(line.source)
        if header:
            # Inline subheadings and trailing explanatory sentences are not title text.
            title = _NOTE_BODY.split(line.source[header.end():], maxsplit=1)[0]
            boundaries.append((index, title))
    selected = []
    for (start, title), (end, _) in zip(boundaries, boundaries[1:] + [(len(lines), "")]):
        if any(normalize_title(key) in normalize_title(title) for key in keywords):
            selected.append((start, end))
    return selected, bool(boundaries)


def _matched_rules(doc: ParsedDoc, rules: list[SectionRule]) -> list[list[SectionRule]]:
    matches = []
    parent = ""
    for section in doc.sections:
        if section.level == 1:
            parent = normalize_title(section.title)
        matches.append([rule for rule in rules if rule.matches(section, parent)] if section.level else [])
    present = {rule.name for match in matches for rule in match}
    return [[rule for rule in match if rule.fallback_for not in present] for match in matches]


def _split(lines: list[_Line], max_chars: int):
    pending = []
    size = 0
    for line in lines:
        added = len(line.rendered) + bool(pending)
        if pending and size + added > max_chars:
            yield pending
            pending, size = [], 0
        pending.append(line)
        size += len(line.rendered) + (len(pending) > 1)
    if pending:
        yield pending


def _prepare(doc: ParsedDoc, rules: list[SectionRule], max_chars: int, only_id: str | None = None):
    if max_chars < 1:
        raise ValueError("max_chars must be positive.")
    if not any(section.level for section in doc.sections):
        if only_id is None:
            logger.warning("%s no_sections", doc.rcept_no)
        return [], [], []
    output, selected, without_notes = [], [], []
    for section, match in zip(doc.sections, _matched_rules(doc, rules)):
        if not match or (only_id is not None and only_id != section.section_id):
            continue
        lines = _section_lines(section)
        note_keywords = [keyword for rule in match for keyword in (rule.note_blocks or [])]
        if all(rule.note_blocks is not None for rule in match):
            ranges, has_blocks = _note_ranges(lines, note_keywords)
            if not has_blocks:
                without_notes.append(section.section_id)
        else:
            ranges = [(0, len(lines))]
        targets = sorted({target for rule in match for target in rule.target_rel_types})
        ordinal = 0
        for start, end in ranges:
            for part in _split(lines[start:end], max_chars):
                text = "\n".join(line.rendered for line in part)
                if not text.strip():
                    continue
                digest = sha1(text.encode("utf-8")).hexdigest()
                chunk_id = f"{doc.rcept_no}_{section.section_id}_{ordinal:03d}_{digest[:8]}"
                if not re.fullmatch(r"[A-Za-z0-9_.-]+", chunk_id):
                    raise ValueError("Filing and section IDs must be safe filename components.")
                chunk = Chunk(chunk_id=chunk_id, rcept_no=doc.rcept_no, section_id=section.section_id,
                              section_title=section.title, text=text, char_start=part[0].start,
                              char_end=part[-1].end, target_rel_types=targets, text_sha1=digest)
                output.append((chunk, part))
                ordinal += 1
        if ordinal:
            selected.append({"section_id": section.section_id, "title": section.title,
                             "rules": [rule.name for rule in match]})
    return output, selected, without_notes


def select_chunks(doc: ParsedDoc, max_chars: int = 12000, *,
                  rules_version: str | None = None) -> list[Chunk]:
    """Select by title and return chunks in section and source order."""
    output, _, _ = _prepare(doc, _rules_for_version(rules_version), max_chars)
    return [chunk for chunk, _ in output]


def rebuild_section_chunks(doc: ParsedDoc, section_id: str, max_chars: int = 12000, *,
                           rules_version: str | None = None) -> list[Chunk]:
    """Regenerate just the selected chunks for one section of the document."""
    output, _, _ = _prepare(doc, _rules_for_version(rules_version), max_chars, only_id=section_id)
    return [chunk for chunk, _ in output]


def measure_document(doc: ParsedDoc, max_chars: int = 12000, *,
                     rules_version: str | None = None) -> dict:
    planned, selected, missing_blocks = _prepare(doc, _rules_for_version(rules_version), max_chars)
    chunks = [chunk for chunk, _ in planned]
    repeated = select_chunks(doc, max_chars, rules_version=rules_version)
    rebuilt = [chunk for item in selected
               for chunk in rebuild_section_chunks(doc, item["section_id"], max_chars, rules_version=rules_version)]
    if chunks != repeated or chunks != rebuilt:
        raise ValueError(f"{doc.rcept_no}: non-deterministic chunk generation")
    section_by_id = {section.section_id: section for section in doc.sections}
    source = plain_text(doc)
    table_chars = tables_checked = oversize_prose = 0
    for chunk, part in planned:
        span = source[chunk.char_start:chunk.char_end]
        if span != "\n".join(line.source for line in part):
            raise ValueError(f"{chunk.chunk_id}: invalid source offsets")
        if len(chunk.text) > max_chars:
            if len(part) != 1:
                raise ValueError(f"{chunk.chunk_id}: oversized chunk is not a single line or table")
            oversize_prose += part[0].table_index is None
        for line in part:
            if line.table_index is not None:
                rendered = serialize_table(section_by_id[chunk.section_id].tables[line.table_index])
                if rendered != line.rendered or rendered not in chunk.text:
                    raise ValueError(f"{chunk.chunk_id}: incomplete table")
                tables_checked += 1
                table_chars += len(rendered)
    denominator = sum(len(s.text) + sum(len(serialize_table(table)) for table in s.tables) for s in doc.sections)
    lengths = [len(chunk.text) for chunk in chunks]
    numerator = sum(lengths)
    fallback = not any(section.level for section in doc.sections)
    return {"rcept_no": doc.rcept_no, "fallback": fallback, "selected_sections": selected,
            "no_note_blocks": missing_blocks, "numerator": numerator, "denominator": denominator,
            "ratio": numerator / denominator if denominator and not fallback else None,
            "plain_chars": numerator - table_chars, "table_chars": table_chars, "chunks": len(chunks),
            "oversize_chunks": sum(length > max_chars for length in lengths),
            "oversize_prose": oversize_prose,
            "max_chunk_chars": max(lengths, default=0), "chunk_lengths": lengths,
            "tables_checked": tables_checked, "deterministic": True, "rebuild_matches": True}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measure filing-section selection offline.")
    parser.add_argument("--docs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-chars", type=int, default=12000)
    parser.add_argument("--rules", choices=RULES_CONFIG, help=f"Section rules version (default: {DEFAULT_RULES_VERSION}).")
    args = parser.parse_args(argv)
    docs = sorted(args.docs.glob("*.json"))
    if not docs or args.max_chars < 1:
        parser.error("Provide a directory with ParsedDoc JSON files and a positive --max-chars.")
    measurements = [
        measure_document(ParsedDoc.model_validate_json(path.read_bytes()), args.max_chars, rules_version=args.rules)
        for path in docs
    ]
    valid = [row for row in measurements if row["ratio"] is not None]
    ratios = [row["ratio"] for row in valid]
    total_chars = sum(row["numerator"] for row in valid)
    available = sum(row["denominator"] for row in valid)
    summary = {"documents": len(measurements), "fallback_documents": sum(row["fallback"] for row in measurements),
               "mean_ratio": mean(ratios) if ratios else None, "total_ratio": total_chars / available if available else None,
               "median_ratio": median(ratios) if ratios else None, "max_ratio": max(ratios, default=None),
               "over_20_percent": sum(ratio > 0.2 for ratio in ratios),
               "median_selected_chars": median(row["numerator"] for row in valid) if valid else None,
               "chunks": sum(row["chunks"] for row in measurements),
               "oversize_chunks": sum(row["oversize_chunks"] for row in measurements)}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"summary": summary, "documents": measurements}, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

