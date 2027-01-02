"""Rule-based relation extraction from filing tables (F-33 step 1). No LLM call is made here.

Every table falls into exactly one class: READ, AMBIGUOUS, UNSUPPORTED_SHAPE or IRRELEVANT.
Only READ tables yield relations. The dictionary is config/extract_rules.yaml.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, model_validator

from kgraph.common.models import RelType
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.postprocess import load_policy
from kgraph.extract.sections import Chunk

RULES_VERSION = "rules-0.3.0"
_CONFIG_DIR = Path(__file__).resolve().parents[3] / "config"
RULES_CONFIG = _CONFIG_DIR / "extract_rules.yaml"
TABLE_CLASSES = ("READ", "AMBIGUOUS", "UNSUPPORTED_SHAPE", "IRRELEVANT")
TYPE_NAMES = {"G": "GUARANTEES", "CE": "CREDIT_ENHANCEMENT", "S": "SUPPLIES_TO"}
Role = Literal["SUBJECT", "OBJECT"]


# --------------------------------------------------------------------------- interface (F-33)
class ColumnReading(BaseModel):
    """What each column of one table means."""

    rel_type: RelType
    counterparty_col: int
    counterparty_role: Role
    other_party_col: int | None = None  # None: the other side is the filer
    attr_cols: dict[str, int] = Field(default_factory=dict)  # F-15 field name -> column


class PendingTable(BaseModel):
    """A table that yields no relation."""

    chunk_id: str
    table_index: int
    reason: Literal["AMBIGUOUS", "UNSUPPORTED_SHAPE"]
    header: list[list[str]]
    row_count: int
    ambiguous_names: list[str]
    candidate: ColumnReading | None = None  # recorded only, never read in step 1
    # "OWNER_UNCLEAR: <nearest heading>" or "OWNER_UNCLEAR: 앞 문장 <company>": the columns were clear, the company was not
    note: str | None = None


class RuleOutput(BaseModel):
    result: ExtractionResult
    pending: list[PendingTable]
    table_counts: dict[str, int]
    # chunk_id, table_index, row_index (0 = first line of the table, header included), reason
    skipped_rows: list[dict]
    _blanked: Counter = PrivateAttr(default_factory=Counter)  # values left empty, by reason
    _unstated: int = PrivateAttr(default=0)  # rows read as debt guarantees though no kind is written
    _owners: list[dict] = PrivateAttr(default_factory=list)  # how the other side was chosen, by table

    @property
    def blanked_values(self) -> dict[str, int]:
        return dict(sorted(self._blanked.items()))

    @property
    def guarantee_kind_unstated(self) -> int:
        return self._unstated

    @property
    def owners(self) -> list[dict]:
        """chunk_id, table_index, source (see _Owner), heading, name, other."""
        return self._owners


# --------------------------------------------------------------------------- dictionary
class _Entry(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Counterparty(_Entry):
    types: list[Literal["G", "CE", "S"]] = Field(min_length=1)
    role: Role
    exclusive: bool = False


class Attribute(_Entry):
    types: list[Literal["G", "CE", "S"]] = Field(min_length=1)
    field: Literal["amount", "amount_unit_raw", "currency", "ratio_pct", "product", "creditor_name",
                   "enhancement_type", "start_date", "end_date", "period", "description"]
    exclusive: bool = False
    rank: int = 3
    basis: Literal["LIMIT", "BALANCE", "UNSPECIFIED"] | None = None
    side: Role | None = None  # which side the counterparty is on for a sales or purchase amount
    completion: bool = False
    drawn: bool = False  # drawn amount: used only for a received guarantee with no other amount (v4)


class Ambiguous(_Entry):
    roles: list[Literal["SUBJECT", "OBJECT", "CREDITOR"]] = Field(min_length=1)
    creditor: bool = False


class RuleBook(_Entry):
    rules_version: str
    counterparties: dict[str, Counterparty]
    attributes: dict[str, Attribute]
    ambiguous: dict[str, Ambiguous]
    periods: dict[Literal["current", "previous"], list[str]]
    split_currency: list[str]
    order_backlog: list[str]
    labels: dict[Literal["counterparty", "product", "period", "other"], list[str]]
    foreign_forms: list[str]
    korean_forms: list[str]
    totals: list[str]
    unidentified_names: list[str]
    unidentified_words: list[str]
    person_words: list[str]
    performance_words: list[str]
    payment_words: list[str]
    guarantee_words: list[str]
    joint_words: list[str]
    unstated_kinds: list[str]
    enhancement_words: dict[Literal["채무인수", "자금보충", "책임준공"], list[str]]
    not_supply_words: list[str]
    supply_words: list[str]

    @model_validator(mode="after")
    def _check(self):
        if self.rules_version != RULES_VERSION:
            raise ValueError("rules_version must equal RULES_VERSION")
        groups = [set(self.counterparties), set(self.attributes), set(self.ambiguous)]
        if len(set.union(*groups)) != sum(map(len, groups)):
            raise ValueError("a header name may belong to only one category")
        if any(name != header_name(name) for group in groups for name in group):
            raise ValueError("dictionary names must be normalized")
        return self


def load_rulebook(path: Path = RULES_CONFIG) -> RuleBook:
    return RuleBook.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


@lru_cache(maxsize=1)
def _book() -> RuleBook:
    return load_rulebook()


@lru_cache(maxsize=1)
def _self_names() -> frozenset[str]:
    return frozenset(load_policy(_CONFIG_DIR / "extract_policy.yaml").self_reference_names)


@lru_cache(maxsize=1)
def _units() -> tuple[dict[str, str], dict[str, frozenset[str]]]:
    policy = load_policy(_CONFIG_DIR / "extract_policy.yaml")
    return ({unit: currency for unit, (currency, _) in policy.units.items()},
            {unit: frozenset(row) for unit, row in policy.row_currency_units.items()})


# --------------------------------------------------------------------------- tables (T-104 2.1, 2.2)
_BRACKETS = re.compile(r"\([^()[\]]*\)|\[[^()[\]]*\]")
_VALUE = re.compile(r"\(?\s*[-△▲]?\s*(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\s*(?:억원|백만원|천원|원|%)?\s*\)?")
_YEARLIKE = re.compile(r"(?:19|20)\d{2}(?:\.\d{2}(?:\.\d{2})?)?")
_RULER = re.compile(r":?-{3,}:?")  # narrower than T-104 2.1, so a row of "-" stays a data row (D-427)


@dataclass
class Table:
    rows: list[tuple[str, list[str]]]  # source line, cells
    before: list[str] = field(default_factory=list)  # text lines above the table
    notes: list[str] = field(default_factory=list)  # cells of a "(단위 : …)" table right above it
    line: int = 0  # line number of the first row in the chunk


def nfkc(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def header_name(text: str) -> str:
    text = nfkc(text)
    while _BRACKETS.search(text):
        text = _BRACKETS.sub("", text)
    return re.sub(r"[\s*※]", "", text)


def is_value(text: str) -> bool:
    text = nfkc(text).strip()
    return bool(_VALUE.fullmatch(text) and not _YEARLIKE.fullmatch(text)
                and text.startswith("(") == text.endswith(")"))


def _cells(line: str) -> list[str]:
    body = line[1:-1] if line.endswith("|") and not line.endswith(r"\|") else line[1:]
    return [cell.replace(r"\|", "|").strip() for cell in re.split(r"(?<!\\)\|", body)]


def split_tables(text: str) -> list[Table]:
    """Tables of a serialized chunk: the row above a ruler line starts a table.

    A row whose cells are single dashes is data, not a ruler.
    """
    tables: list[Table] = []
    current: Table | None = None
    pending = None
    before: list[str] = []
    for number, line in enumerate(text.splitlines()):
        if not line.startswith("|"):
            current, pending = None, None
            if line.strip():
                before.append(line.strip())
            continue
        row = _cells(line)
        if row and all(map(_RULER.fullmatch, row)):
            if current is not None and len(current.rows) > 1:
                current.rows.pop()
            current = Table([pending], before, line=number - 1) if pending else None
            if current is not None:
                tables.append(current)
                before = []
            pending = None
        else:
            pending = (line, row)
            if current is not None:
                current.rows.append(pending)
    for previous, table in zip(tables, tables[1:]):
        cells = [cell for _, row in previous.rows for cell in row if cell]
        if not table.before and len(previous.rows) <= 2 and any(re.search("단위|기준일", nfkc(c)) for c in cells):
            table.before, table.notes = previous.before, previous.notes + cells
    return tables


def header_candidates(table: Table) -> list[list[str]]:
    """At most three leading rows, stopping before the first row that holds a value."""
    result = []
    for _, row in table.rows[:3]:
        if any(map(is_value, row)):
            break
        result.append(row)
    return result


# --------------------------------------------------------------------------- table view
class _View:
    """Header names of one table by column, limited to the rows that count as its header."""

    def __init__(self, table: Table, book: RuleBook):
        self.table, self.book = table, book
        known = book.counterparties.keys() | book.attributes.keys() | book.ambiguous.keys()
        candidates = header_candidates(table)
        self.has_candidates = bool(candidates)
        used = [i for i, row in enumerate(candidates) if any(header_name(cell) in known for cell in row)]
        self.header = candidates[:used[-1] + 1] if used else []
        self.width = max(len(row) for _, row in table.rows)
        self.names: list[list[str]] = []
        for column in range(self.width):
            names: list[str] = []
            for row in self.header:
                name = header_name(row[column]) if column < len(row) else ""
                if name and name not in names:
                    names.append(name)
            self.names.append(names)

    @property
    def data(self) -> list[tuple[int, str, list[str]]]:
        start = len(self.header)
        return [(i, line, row) for i, (line, row) in enumerate(self.table.rows) if i >= start]

    def last(self, column: int) -> str:
        return self.names[column][-1] if self.names[column] else ""

    def all_names(self) -> set[str]:
        return {name for names in self.names for name in names}

    def parties(self) -> dict[int, Counterparty]:
        return {c: self.book.counterparties[self.last(c)] for c in range(self.width)
                if self.last(c) in self.book.counterparties}

    def unclear(self) -> dict[int, Ambiguous]:
        return {c: self.book.ambiguous[self.last(c)] for c in range(self.width)
                if self.last(c) in self.book.ambiguous}

    def attributes(self, column: int) -> list[Attribute]:
        return [self.book.attributes[name] for name in self.names[column] if name in self.book.attributes]

    def has_party_and_attribute(self) -> bool:
        party = {c for c in range(self.width) for name in self.names[c]
                 if name in self.book.counterparties or name in self.book.ambiguous}
        attribute = {c for c in range(self.width) if self.attributes(c)}
        return any(p != a for p in party for a in attribute)

    # ----- choosing value columns
    def _period(self, column: int) -> tuple | None:
        """Sort key of the reporting period of a value column; None if it is not the current one."""
        key = (0,)
        for name in self.names[column]:
            if name in self.book.attributes or name in self.book.split_currency:
                continue
            if name in self.book.periods["current"]:
                key = max(key, (1,))
            elif match := re.fullmatch(r"제(\d+)기(?:연간|말)?", name):
                key = max(key, (2, int(match[1])))
            elif match := re.fullmatch(r"((?:19|20)\d{2})(?:년도?|\.12\.31\.?|년12월31일|년말)?(?:연간)?", name):
                key = max(key, (3, int(match[1])))
            else:
                return None
        return key

    def value_columns(self, field_name: str, family: str, drawn: bool = False) -> list[tuple[int, Attribute]]:
        """Current-period columns of a field, best first. One column per rank; unclear ranks are left out."""
        by_rank: dict[int, list[tuple[tuple, int, Attribute]]] = {}
        for column in range(self.width):
            entries = [entry for entry in self.attributes(column)
                       if entry.field == field_name and family in entry.types]
            if any(entry.drawn for entry in self.attributes(column)) != drawn:
                continue
            others = [entry for entry in self.attributes(column) if entry.field not in {field_name, "description"}]
            period = self._period(column)
            if not entries or others or period is None:
                continue
            entry = min(entries, key=lambda item: item.rank)
            if entry.completion:
                continue
            by_rank.setdefault(entry.rank, []).append((period, column, entry))
        chosen = []
        for _, options in sorted(by_rank.items()):
            newest = max(period for period, _, _ in options)
            options = [option for option in options if option[0] == newest]
            if len(options) > 1:
                won = [option for option in options
                       if {"원화", "원화금액"} & set(self.names[option[1]])]
                options = won if len(won) == 1 else options
            if len(options) == 1:
                chosen.append((options[0][1], options[0][2]))
        return chosen

    def single(self, field_name: str, family: str) -> int | None:
        columns = [c for c in range(self.width) if any(
            entry.field == field_name and family in entry.types
            and (entry.exclusive or len(self.attributes(c)) == len(self.names[c]))
            for entry in self.attributes(c)[-1:])]
        exact = [c for c in columns if self.attributes(c)[-1].exclusive]
        columns = exact or columns
        if len(columns) > 1:  # a colspan repeats the same name; take it only if the cells agree
            same = all(len({row[c] for c in columns if c < len(row)}) == 1 for _, _, row in self.data)
            columns = columns[:1] if same else []
        return columns[0] if columns else None


def _spaced(word: str) -> str:
    return r"\s*".join(map(re.escape, word))


@lru_cache(maxsize=None)
def _label(kind: str) -> re.Pattern:
    words = sorted(_book().labels[kind], key=len, reverse=True)
    return re.compile("(?:" + "|".join(map(_spaced, words)) + r")\s*[:：]\s*")


@lru_cache(maxsize=1)
def _any_label() -> re.Pattern:
    words = sorted({word for group in _book().labels.values() for word in group}, key=len, reverse=True)
    return re.compile(r"\s*(?:[-·•]\s*|\(?\d[).]\s*|[①-⑳]\s*)?(?:" + "|".join(map(_spaced, words)) + r")\s*[:：]")


def _until_label(text: str) -> str:
    """Text before the next label. "(500" + "1)" belongs together, it is not item number 1)."""
    stop = _any_label().search(text)
    if stop is None:
        return text
    head = text[:stop.start()]
    if head.count("(") > head.count(")") and (closing := re.match(r"\d\)", text[stop.start():])):
        head += closing[0]
    return head


def _labelled(text: str, kind: str) -> str | None:
    """Text after the first label of this kind, up to the next label."""
    match = _label(kind).search(text)
    if match is None:
        return None
    return _until_label(text[match.end():]).strip(" -·,")


# --------------------------------------------------------------------------- direction and title
_RECEIVED = re.compile(r"제공\s*받[은는]|받은\s*(?:지급|채무)?\s*보증|보증(?:을|를)?\s*(?:제공)?\s*받")
_GIVEN = re.compile(r"제공\s*(?:한|하는|하고|하여|중인|된\s*바)|제공하|보증(?:을|를)?\s*(?:하고|한)\s")
_THIRD_PARTY_GIVES = re.compile(
    r"(?:종속\s*(?:기업|회사)|자회사|계열\s*(?:회사|사)|관계\s*(?:기업|회사)|특수\s*관계자|대표이사|대주주|임원|타인|제3자)"
    r"(?:들)?\s*(?:이|가)\s*(?:[^.]{0,40})(?:제공|보증)")


_UNIT_LINE = re.compile(r"[\[(<]?\s*단위.*")


def _title(table: Table) -> str:
    """The sentence nearest to the table that says anything about direction, else the last one."""
    return _title_of(table.before)


def _sentences(lines: Iterable[str]) -> list[str]:
    return [part for line in lines for part in re.split(r"(?<=[다음])\.\s*|\s/\s", nfkc(line)) if part.strip()]


def _title_of(before: Sequence[str]) -> str:
    sentences = _sentences([line for line in before if not _UNIT_LINE.fullmatch(nfkc(line))][-3:])
    for sentence in reversed(sentences):
        if _RECEIVED.search(sentence) or _GIVEN.search(sentence):
            return sentence
    return sentences[-1] if sentences else ""


def _title_conflicts(title: str, role: Role) -> bool:
    """One party column only: the filer is the other side. Does the title say otherwise?"""
    received, given = bool(_RECEIVED.search(title)), bool(_GIVEN.search(title))
    if role == "OBJECT":
        return (received and not given) or bool(_THIRD_PARTY_GIVES.search(title) and not received)
    return given and not received


# --------------------------------------------------------------------------- classification
def _section_kind(chunk: Chunk) -> str:
    title = "".join(chunk.section_title.split())
    if "공시내용" in title:
        return "DISCLOSURE"
    if "거래내용" in title:
        return "SHAREHOLDER"
    if "매출" in title or "수주" in title:
        return "SALES"
    return "OTHER"


def _targets(chunk: Chunk) -> set[str]:
    return {key for key, name in TYPE_NAMES.items() if name in chunk.target_rel_types}


def _family(view: _View) -> str | None:
    """G, CE or S, decided only by names used for a single type. None if none or both."""
    names = view.all_names()
    entries = [view.book.counterparties[n] for n in names if n in view.book.counterparties]
    entries += [view.book.attributes[n] for n in names if n in view.book.attributes]
    exclusive = [set(entry.types) for entry in entries if entry.exclusive]
    supply = any(types == {"S"} for types in exclusive)
    guarantee = any("S" not in types for types in exclusive)
    if supply == guarantee:
        return None
    if supply:
        return "S"
    kinds = [entry for n in names if (entry := view.book.attributes.get(n)) and entry.exclusive
             and entry.field == "enhancement_type"]
    return "CE" if any(entry.types == ["CE"] for entry in kinds) else "G"


def _label_columns(view: _View) -> list[int]:
    counts = Counter(c for _, _, row in view.data for c, cell in enumerate(row)
                     if _label("counterparty").search(cell))
    return [column for column, _ in counts.most_common()]


def _attr_cols(view: _View, family: str, party_cols: set[int], label_col: int | None,
               received: bool) -> dict[str, int]:
    attrs: dict[str, int] = {}
    amounts = view.value_columns("amount", family)
    if not amounts and family != "S" and received and not any(
            entry.field == "amount" and not entry.drawn for c in range(view.width) for entry in view.attributes(c)):
        amounts = view.value_columns("amount", family, drawn=True)
    if amounts:
        attrs["amount"] = amounts[0][0]
    if family == "S":
        if ratios := view.value_columns("ratio_pct", family):
            attrs["ratio_pct"] = ratios[0][0]
    fields = {"S": ("product",), "G": ("creditor_name", "enhancement_type"),
              "CE": ("creditor_name", "enhancement_type")}[family]
    for name in (*fields, "currency", "amount_unit_raw"):
        if (column := view.single(name, family)) is not None:
            attrs[name] = column
    if family == "CE":  # the column that names the enhancement wins over a guarantee description
        for column in range(view.width):
            if any(e.field == "enhancement_type" and e.types == ["CE"] for e in view.attributes(column)):
                attrs["enhancement_type"] = column
                break
    loan_table = any(name.startswith("대출") for name in view.all_names())
    period = view.single("period", family)
    for name in ("start_date", "end_date"):
        column = view.single(name, family)
        if column is not None and loan_table and view.last(column) in {"만기일", "만기", "만료일"}:
            column = None  # maturity of the loan, not of the guarantee
        column = period if column is None else column
        if column is not None:
            attrs[name] = column
    if label_col is not None:
        for name in ("product", "start_date", "end_date"):
            attrs.setdefault(name, label_col)
    return {name: column for name, column in attrs.items()
            if column not in party_cols or column == label_col}


def _is_backlog(view: _View) -> bool:
    return bool(view.all_names() & set(view.book.order_backlog))


def _reading(view: _View, chunk: Chunk) -> tuple[ColumnReading | None, bool]:
    """(best guess of the column meanings, whether it is certain enough to read)."""
    targets, title = _targets(chunk), _title(view.table)
    family = _family(view)
    certain = family is not None
    if family is None or not (targets & {"G", "CE"} if family != "S" else "S" in targets):
        return None, False
    fits = [(c, entry) for c, entry in view.parties().items() if family in entry.types]
    certain &= len(fits) == len(view.parties())
    label_col = None
    if family == "S" and not fits:
        labelled = _label_columns(view)
        certain &= len(labelled) == 1
        if labelled:
            label_col = labelled[0]
            fits = [(label_col, Counterparty(types=["S"], role="OBJECT"))]
    blocking = [c for c, entry in view.unclear().items() if not entry.creditor]
    certain &= not blocking and bool(fits)
    if not fits:  # a guess for T-120 and T-121 only
        options = blocking or list(view.unclear())
        if len(options) != 1 or _is_backlog(view):
            return None, False
        fits = [(options[0], Counterparty(types=[family], role=_guess_role(view, title, family)))]
    by_role: dict[str, list[int]] = {"SUBJECT": [], "OBJECT": []}
    for column, entry in fits:
        by_role[entry.role].append(column)
    if len(by_role["SUBJECT"]) > 1 or len(by_role["OBJECT"]) > 1:
        return None, False
    subject, obj = (by_role[role][0] if by_role[role] else None for role in ("SUBJECT", "OBJECT"))
    counterparty, role = (obj, "OBJECT") if obj is not None else (subject, "SUBJECT")
    other = subject if obj is not None else None
    if family == "S":
        sides = {entry.side for c in range(view.width) for entry in view.attributes(c) if entry.side}
        certain &= not sides or role in sides
    elif other is not None:
        # "제공한" above a column of guarantee institutions: v4 takes the filer as the guarantor there.
        certain &= not (view.last(other).endswith("기관") and _GIVEN.search(title))
    else:
        certain &= not _title_conflicts(title, role)
        # A table whose rows say both "given" and "received" has no single direction.
        opposite = _RECEIVED if role == "OBJECT" else _GIVEN
        certain &= not any(opposite.search(nfkc(cell)) for _, _, row in view.data
                           for c, cell in enumerate(row) if c != counterparty and len(cell) <= 20)
    party_cols = {column for column, _ in fits}
    received = role == "SUBJECT" if other is None else bool(_RECEIVED.search(title) and not _GIVEN.search(title))
    attrs = _attr_cols(view, family, party_cols, label_col, received)
    if family == "S" and _section_kind(chunk) in {"DISCLOSURE", "SHAREHOLDER"}:
        certain &= "amount" in attrs
    reading = ColumnReading(rel_type=TYPE_NAMES[family], counterparty_col=counterparty, counterparty_role=role,
                            other_party_col=other, attr_cols=attrs)
    apart = any(column not in party_cols and view.attributes(column) for column in range(view.width))
    return reading, bool(certain) and apart


def _guess_role(view: _View, title: str, family: str) -> Role:
    if family == "S":
        sides = [entry.side for c in range(view.width) for entry in view.attributes(c) if entry.side]
        return "SUBJECT" if sides and set(sides) == {"SUBJECT"} else "OBJECT"
    return "SUBJECT" if _RECEIVED.search(title) and not _GIVEN.search(title) else "OBJECT"


def _is_vertical(table: Table, view: _View) -> bool:
    """Dictionary names run down the first column, or down it and across the header."""
    book = view.book
    first = {header_name(row[0]) for _, row in table.rows if row}
    party = first & (book.counterparties.keys() | book.ambiguous.keys())
    attribute = first & book.attributes.keys()
    if len(party | attribute) >= 2:
        return True
    across = {header_name(cell) for row in header_candidates(table) for cell in row[1:]}
    return bool(attribute and across & (book.counterparties.keys() | book.ambiguous.keys())
                or party and across & book.attributes.keys())


def _names_below(view: _View) -> bool:
    """A dictionary name under the header that its column does not carry: the items run down the rows."""
    known = view.book.counterparties.keys() | view.book.attributes.keys() | view.book.ambiguous.keys()
    return any((name := header_name(row[0])) in known and name not in view.names[0] for _, _, row in view.data)


def classify_table(table: Table, chunk: Chunk) -> tuple[str, ColumnReading | None, _View]:
    view = _View(table, _book())
    if not view.has_candidates:
        return "UNSUPPORTED_SHAPE", None, view
    reading, certain = _reading(view, chunk) if view.header else (None, False)
    if certain and _names_below(view):
        return "UNSUPPORTED_SHAPE", None, view
    if certain:
        return "READ", reading, view
    if view.has_party_and_attribute() or (view.header and "S" in _targets(chunk) and _label_columns(view)):
        return "AMBIGUOUS", reading, view
    if _is_vertical(table, view):
        return "UNSUPPORTED_SHAPE", None, view
    return "IRRELEVANT", None, view


# --------------------------------------------------------------------------- cell values
class _Skip(ValueError):
    pass


_NOTE_MARK = re.compile(r"\(\s*(?:\*|※|주)\s*\d*\s*\)|(?<!\w)주\s*\d+\)|\*+\d*\)?|※")
_DASHES = {"", "-", "--", "–", "—", "―", "−", "_", "."}
_CURRENCIES = ("KRW", "USD", "EUR", "JPY", "CNY", "GBP", "INR", "IDR", "VND", "RUB", "MYR", "AUD", "CAD", "SAR",
               "BRL", "PLN", "AED", "SGD", "HKD", "THB", "MXN", "TRY", "CHF", "RMB")
_CELL_AMOUNT = re.compile(
    r"(?P<pre>[A-Z]{3}|US\$|\$|₩|₩|€)?\s*(?P<num>(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)\s*"
    r"(?P<post>[가-힣]{0,4}[A-Z]{3}|[가-힣]{1,4})?")
_SIGNS = {"US$": "USD", "$": "USD", "₩": "KRW", "₩": "KRW", "€": "EUR", "RMB": "CNY"}


def _plain(text: str) -> str:
    return " ".join(_NOTE_MARK.sub("", nfkc(text)).split())


def _is_dash(text: str) -> bool:
    return _plain(text).replace(" ", "") in _DASHES


def _is_zero(text: str) -> bool:
    return bool(re.fullmatch(r"(?:[A-Z]{3})?0+(?:\.0+)?%?", _plain(text).replace(" ", "")))


@dataclass
class _Units:
    """Units written for one column. More than one means that the currency of the row has to decide."""

    words: list[str] = field(default_factory=list)
    scales: list[tuple[str, bool]] = field(default_factory=list)  # "천"/"백만" without a currency, for foreign only?
    borrowed: bool = False  # from the unit table that ends the previous chunk
    notes: list[str] = field(default_factory=list, compare=False)  # the texts they were read from

    def __bool__(self) -> bool:
        return bool(self.words or self.scales)

    @property
    def count(self) -> int:
        return len(self.words) + len(self.scales)


_UNIT_LABEL = re.compile(r"(?P<side>원화|외화)?단위(?P<colon>[:：]?)|(?P<foreign>외화)[:：]")
_SCALE = re.compile(r"(천|백만)(?:단위)?")
_SCALED_CODE = re.compile(rf"(천|백만)({'|'.join(_CURRENCIES)})")


def _unit_words(text: str) -> _Units:
    """Monetary units of a "(단위 : …)" note. Percent, counts and tonnes are not units of an amount."""
    found = _Units()
    for match in re.finditer(r"(?:원화|외화)?\s*단위\s*[:：]?\s*([^)\]|]*)", nfkc(text)):
        group = "".join(match[0].split())
        labels = list(_UNIT_LABEL.finditer(group))
        for label, end in zip(labels, [*(item.start() for item in labels[1:]), len(group)]):
            parts = [part for part in re.split(r"[,、·]", group[label.end():end].rstrip("/")) if part]
            if len(labels) == 1 and len(parts) == 2:  # "단위 : 천, USD" is one unit, 천USD
                scale = [m[1] for part in parts if (m := _SCALE.fullmatch(part))]
                code = [part for part in parts if part in _CURRENCIES]
                if len(scale) == len(code) == 1:
                    parts = [scale[0] + code[0]]
            for part in parts:
                if scale := _SCALE.fullmatch(part):
                    if label["side"] != "원화" and (label["colon"] or label["foreign"]):
                        found.scales.append((scale[1], bool(label["foreign"]) or label["side"] == "외화"))
                elif re.search(r"원|달러|외화|엔화?$|위안|유로|" + "|".join(_CURRENCIES), part):
                    found.words.append(part)
    return found


def _merged(notes: Iterable[str]) -> _Units:
    found = [_unit_words(note) for note in notes]
    return _Units(sorted({word for item in found for word in item.words}),
                  sorted({scale for item in found for scale in item.scales}))


def _last_unit_note(line: str) -> str:
    """The bracket (or the tail) of a sentence that holds its last "단위"."""
    line = nfkc(line)
    last = line.rfind("단위")
    start = max(line.rfind(mark, 0, last) for mark in "([<")
    if start >= 0 and not re.search(r"[)\]>]", line[start:last]):
        return line[start + 1:]
    first = re.search(r"(?:(?:원화|외화)\s*)?단위\s*[:：]", line)
    return line[first.start():] if first and not re.search(r"[)\]>]", line[first.start():last]) else line[last:]


def _table_units(table: Table, header_rows: int, column: int, borrowed: Sequence[str] = ()) -> _Units:
    """Units in the order header cell, note right above the table, unit table that ends the previous chunk."""
    known, by_row = _units()
    for _, row in table.rows[:header_rows]:
        if column >= len(row):
            continue
        for inner in re.findall(r"[(\[]([^()\[\]]*)[)\]]", nfkc(row[column])):
            word = "".join(re.sub(r"단위\s*[:：]?", "", inner).split())
            if word in known or word in by_row or _SCALED_CODE.fullmatch(word):
                return _Units([word], notes=[inner])
            if found := _unit_words(inner):
                found.notes = [inner]
                return found
    notes = list(table.notes)
    notes += [cell for _, row in table.rows[:header_rows] for cell in row if "단위" in nfkc(cell)]
    if any("단위" in nfkc(note) for note in notes):
        if found := _merged(notes):
            found.notes = notes
            return found
    else:
        for line in reversed(table.before[-3:]):
            if "단위" in nfkc(line):
                found = _unit_words(_last_unit_note(line))
                found.notes = [_last_unit_note(line)]
                return found
    found = _merged(borrowed)
    found.borrowed = bool(found)
    found.notes = list(borrowed) if found else notes
    return found


# ----- unit rows further down a table (canvas 2.2 I). Only these compare whole words; _unit_words is looser.
_MULTIPLE = r"(?:[십백천]?[만억조]|[십백천])"
_MONEY = r"(?:US\$|[$₩€]|원|달러|엔|위안|유로|외화|" + "|".join(_CURRENCIES) + ")"
_BEFORE_UNIT = r"(?:(?:금액|한화|미화|(?:원화|외화)(?:\s*단위)?)\s*)*"
_AFTER_UNIT = r"(?:\s*(?:화|단위|임|입니다|이다|이며))*"
_UNIT_MARK = re.compile(rf"(?<!\w)(?<!\d\s){_BEFORE_UNIT}(?:(?P<scale>{_MULTIPLE})\s*(?P<money>{_MONEY})|"
                        rf"(?P<money2>{_MONEY})(?:\s*(?P<scale2>{_MULTIPLE}))?){_AFTER_UNIT}(?!\w)")
_BARE_MULTIPLE = re.compile(rf"(?P<before>{_BEFORE_UNIT})(?P<scale>{_MULTIPLE}){_AFTER_UNIT}")
_MARK_LABEL = re.compile(r"(?P<side>원화|외화)?\s*단위\s*[:;]")
_MARK_PLAIN = re.compile(r"단위(?:는)?\s*")


def _unit_marks(text: str) -> frozenset[tuple[str, str]]:
    """(multiple, currency) of every whole-word money unit a text states after "단위". A bare multiple has "" or "외화 :"."""
    text = re.sub(r"\s*/\s*", "/", nfkc(text))
    found: set[tuple[str, str]] = set()

    def mark(match: re.Match | None) -> bool:
        if match is None:
            return False
        rest = match.string[match.end():]
        if rest.startswith("/") and not rest.startswith("/부가세") and not _UNIT_MARK.match(match.string, match.end() + 1):
            return False  # a price, e.g. 원/톤
        money = match["money"] or match["money2"]
        found.add((match["scale"] or match["scale2"] or "", _SIGNS.get(money, money)))
        return True

    labels = list(_MARK_LABEL.finditer(text))
    for label, after in zip(labels, [*(item.start() for item in labels[1:]), len(text)]):
        note = re.split(r"[)\]]", text[label.end():after])[0]
        items = [item for part in re.split(r"[,、·]", note) if (item := part.strip(" /\t\n"))]
        bare = [match[1] for item in items if (match := re.fullmatch(rf"({_MULTIPLE})(?:\s*단위)?", item))]
        codes = [item for item in items if item in _CURRENCIES]
        if len(items) == 2 and len(bare) == len(codes) == 1:  # "단위 : 천, USD" is one unit
            items = [bare[0] + codes[0]]
        for item in items:
            side = re.match(r"(원화|외화)\s*:\s*", item)
            value = item[side.end():] if side else item
            if match := _BARE_MULTIPLE.fullmatch(value):
                sides = {label["side"], side and side[1], *match["before"].split()}
                found.add((match["scale"], "원" if sides & {"원화", "한화"} else "외화 :" if sides & {"외화", "미화"} else ""))
            else:
                for match in _UNIT_MARK.finditer(value):
                    mark(match)
    for label in _MARK_PLAIN.finditer(text):
        mark(_UNIT_MARK.match(text[label.end():]))
    return frozenset(found)


def _head_marks(units: _Units) -> frozenset[tuple[str, str]]:
    """The units of a head, written as _unit_marks writes those of a unit row."""
    stated = frozenset().union(*map(_unit_marks, units.notes))
    return stated or frozenset().union(*(_unit_marks(f"단위:{word}") for word in units.words))


def _unit_note_before(chunks: Sequence[Chunk], chunk: Chunk, tables: Sequence[Table]) -> list[str]:
    """Cells of a "(단위 : …)" table that ends the previous chunk of the section, for the first table of this one.

    Only the unit is taken from there; direction, company and kind never are.
    """
    at = next((i for i, item in enumerate(chunks) if item.chunk_id == chunk.chunk_id), 0)
    if not at or not tables or tables[0].before or chunks[at - 1].section_id != chunk.section_id:
        return []
    lines = [line for line in chunks[at - 1].text.splitlines() if line.strip()]
    above = split_tables(chunks[at - 1].text)
    if not above or not lines[-1].startswith("|") or len(above[-1].rows) > 2:
        return []
    cells = [cell for _, row in above[-1].rows for cell in row if cell]
    return cells if any(re.search("단위|기준일", nfkc(cell)) for cell in cells) else []


def _scaled(scale: str, currency: str) -> str | None:
    """The unit of the policy for a scale and a currency. None: unknown to it, so the amount stays empty."""
    known, by_row = _units()
    if scale + currency in known:
        return scale + currency
    return scale + "외화" if currency in by_row.get(scale + "외화", ()) else None


def _unit_for(units: _Units, currency: str) -> str | None:
    """The one unit that fits the currency of the row. None if there is none, or more than one."""
    known, by_row = _units()
    fits: list[str | None] = []
    for word in units.words:
        if code := _SCALED_CODE.fullmatch(word):
            if _SIGNS.get(code[2], code[2]) == currency:
                fits.append(_scaled(code[1], currency))
        elif known.get(word) == currency or currency in by_row.get(word, ()):
            fits.append(word)
    for scale, foreign in units.scales:
        if currency != "KRW":
            fits.append(_scaled(scale, currency))
        elif not foreign:
            fits.append(scale + "원")
    return fits[0] if len(set(fits)) == 1 else None


def _currency_code(cell: str | None) -> str | None:
    """A currency cell as written, with signs and "원" turned into codes."""
    stated = _plain(cell or "").upper().replace(" ", "") or None
    stated = _SIGNS.get(stated, stated)
    return "KRW" if stated == "원" else stated


def _amount(cell: str, units: _Units, currency_cell: str | None, unit_cell: str | None,
            blanked: Counter, row_currency: str | None = None,
            changed: bool = False) -> tuple[float | None, str | None, str | None]:
    """(amount, unit, currency). Anything unclear leaves the amount empty; nothing is guessed.

    row_currency: the currency of the row, used only to choose among several units or to complete a bare scale.
    changed: another unit was written further up the table, so only a unit of the row itself (in the amount cell or in
    its unit cell) still holds.
    """
    known, by_row = _units()
    match = _CELL_AMOUNT.fullmatch(_plain(cell))
    if match is None:
        if not _is_dash(cell):
            blanked["amount_unreadable"] += 1
        return None, None, None
    number = float(match["num"].replace(",", ""))
    if number <= 0:
        return None, None, None
    stated = _currency_code(currency_cell)
    marks = [_SIGNS.get(mark, mark) for mark in (match["pre"], match["post"]) if mark]
    if len(marks) > 1:
        blanked["amount_unreadable"] += 1
        return None, None, None
    unique, scales = list(dict.fromkeys(units.words)), units.scales
    own = False
    if units.borrowed and not _is_dash(unit_cell or ""):
        unique, scales = [], []  # the unit of the row itself comes first
    if marks and marks[0] not in _CURRENCIES:  # the cell carries its own unit, e.g. 180억원
        unique, scales, own = [marks[0]], [], True
    elif marks:
        said = {stated, row_currency} if scales or len(unique) > 1 else {stated}
        if said - {None, marks[0]}:
            blanked["amount_currency_conflict"] += 1
            return None, None, None
        stated = row_currency = marks[0]
        unique = unique if unique or scales else [stated]
    if scales or len(unique) > 1:
        if row_currency is not None and not changed:
            unit = _unit_for(_Units(unique, scales), row_currency)
            if unit is None:
                blanked["amount_unit_unknown" if len(unique) + len(scales) == 1 else "amount_unit_several"] += 1
                return None, None, None
            return number, unit, row_currency
        if row_currency is not None:
            blanked["amount_unit_changed"] += 1
            return None, None, None
        if units.borrowed and units.count > 1:
            blanked["amount_unit_several"] += 1
            return None, None, None
        stated = None  # whatever a currency column says, it is not certain to belong to this amount
    if not unique:
        word = "".join(_plain(unit_cell or "").split())
        own = word in known or bool(_SCALED_CODE.fullmatch(word))
        unique = [word] if own else [stated] if stated in known else []
    if changed and not own:
        blanked["amount_unit_changed"] += 1
        return None, None, None
    if len(unique) != 1:
        blanked["amount_unit_missing" if not unique else "amount_unit_several"] += 1
        return None, None, None
    unit = unique[0]
    if unit not in known and (code := _SCALED_CODE.fullmatch(unit)):  # 천MYR is 천외화 with MYR in the policy
        currency = _SIGNS.get(code[2], code[2])
        if stated is not None and stated != currency:
            blanked["amount_currency_conflict"] += 1
        elif unit := _scaled(code[1], currency):
            return number, unit, currency
        else:
            blanked["amount_unit_unknown"] += 1
        return None, None, None
    if unit in known:
        if stated is not None and stated != known[unit]:
            blanked["amount_currency_conflict"] += 1
            return None, None, None
        return number, unit, known[unit]
    stated = stated or row_currency
    if stated is not None and stated in by_row.get(unit, ()):
        return number, unit, stated
    blanked["amount_unit_unknown"] += 1
    return None, None, None


_DATE = re.compile(r"(?<!\d)((?:19|20)?\d{2})\s*(?:[-./]|년)\s*(\d{1,2})\s*(?:[-./]|월)\s*(\d{1,2})(?!\d)\s*(?:일|\.)?")


_DATE_PAIR = re.compile(r"(?P<start>{0})-(?P<end>{0})".format(re.sub(r"\((?!\?)", "(?:", _DATE.pattern)))


def _dates(text: str) -> list[date | None]:
    found = []
    for year, month, day in _DATE.findall(text):
        try:
            found.append(date(int(year) + (2000 if len(year) == 2 else 0), int(month), int(day)))
        except ValueError:
            found.append(None)
    return found


def _period(text: str, which: str) -> date | None:
    """One end of "start ~ end". A single date without a tilde does not say which end it is."""
    parts = re.split(r"[~∼〜～]|(?<=\d)\s+[-–]\s+(?=\d)|(?<=\d\.)\s+[-–]\s+(?=\d)", nfkc(text), maxsplit=1)
    if len(parts) != 2 and (whole := _DATE_PAIR.search(nfkc(text))):  # "2023.01.01-2024.12.31"
        parts = [nfkc(text)[:whole.end("start")], nfkc(text)[whole.start("end"):]]
        if not all(len(found := _dates(part)) == 1 and found[0] for part in parts):
            return None
    if len(parts) != 2:
        return None
    side = _dates(parts[0 if which == "start_date" else 1])
    return side[0] if len(side) == 1 else None


def _guarantee_kinds(text: str, *, book: RuleBook) -> tuple[list[str], str | None]:
    """(enhancement types named in the text, "PERFORMANCE" / "MIXED" / None)."""
    text = "".join(nfkc(text).split())
    # "책임준공 미이행 시 …" and "수분양자" are not performance or sale guarantees; "이행지급보증" is one.
    text = re.sub("미이행|수분양자|분양자", "", text).replace("이행지급", "이행")
    kinds = [kind for kind, words in book.enhancement_words.items() if any(word in text for word in words)]
    performs = any(word in text for word in book.performance_words)
    pays = any(word in text for word in book.payment_words) or (
        not performs and any(word in text for word in book.joint_words))
    if performs and not pays and not kinds:
        return [], "PERFORMANCE"
    # "자금보충(대출)" is one kind; "연대보증 및 자금보충" is two
    if pays and (not kinds or any(word in text for word in book.guarantee_words)):
        kinds.insert(0, "채무보증")
    return kinds, "MIXED" if performs else None


# --------------------------------------------------------------------------- names
@lru_cache(maxsize=1)
def _name_patterns() -> tuple[re.Pattern, re.Pattern, re.Pattern]:
    book = _book()
    foreign = "|".join(sorted((re.escape(word) for word in book.foreign_forms), key=len, reverse=True))
    korean = "|".join(re.escape(word) for word in book.korean_forms)
    return (re.compile(rf",(?!\s*(?:{foreign})(?![A-Za-z]))", re.IGNORECASE),
            re.compile(rf"(?:(?<![A-Za-z])(?:{foreign})(?![A-Za-z])[\s.,/]*)+(?![a-z])"),
            re.compile(korean))


_TAIL = re.compile(r"[\s,]*(?:(?<!해)외|(?<=[\s\w).])등)\s*(?:\d+\s*(?:개|곳|인|명|건|사)?\s*(?:사|업체|은행|회사|기관)?|다수)?\s*$")
_ANONYMOUS = re.compile(
    r"[A-Z]{1,2}\s?(?:사|社|업체|기업|법인|은행)|(?:주요\s*)?(?:고객사?|거래처|매출처|매입처|업체|회사)\s*[-#_]?\s*"
    r"(?:[A-Z]{1,2}|\d{1,3})\s*사?")


def _form_count(text: str) -> int:
    _, foreign, korean = _name_patterns()
    text = text.replace("(주)", "㈜").replace("（주）", "㈜")
    keep = {"(유)", "(재)"}
    text = _BRACKETS.sub(lambda m: m[0] if m[0] in keep else " ", text)
    return len(korean.findall(text)) + len(foreign.findall(text))


def _split_names(cell: str, *, every_comma: bool) -> tuple[list[str], bool]:
    """(names, whether the row stands for more companies than each name). Raises _Skip if unsplittable."""
    text = " ".join(cell.split())
    short = _TAIL.sub("", text)
    combined = short != text
    text = short.strip(" ,")
    masked = list(text)
    depth = 0
    for i, char in enumerate(text):
        depth += char in "([（［"
        depth -= char in ")]）］" and depth > 0
        if depth and char in ",，":
            masked[i] = " "
    comma, _, _ = _name_patterns()
    cuts = [match.start() for match in comma.finditer("".join(masked).replace("，", ","))]
    parts = [text[a:b].strip(" ,") for a, b in zip([0, *(cut + 1 for cut in cuts)], [*cuts, len(text)])]
    parts = [part for part in parts if part]
    counts = [_form_count(part) for part in parts]
    if any(count > 1 for count in counts) or (len(parts) > 1 and not every_comma and not all(counts)):
        raise _Skip("MULTI_NAME_UNSPLIT")
    return parts, combined or len(parts) > 1


def _check_name(name: str, book: RuleBook) -> bool:
    """True if the name is an anonymous but distinguishable label. Raises _Skip if it names nobody."""
    plain = _plain(name)
    key = header_name(name)
    if not key or key in book.unidentified_names or not re.search(r"[A-Za-z가-힣]", key):
        raise _Skip("UNIDENTIFIED_NAME")
    parts = key.split("/")
    if len(parts) > 1 and all(part in book.unidentified_names for part in parts):
        raise _Skip("UNIDENTIFIED_NAME")
    if any(word in key for word in book.unidentified_words):
        raise _Skip("UNIDENTIFIED_NAME")
    if any(word in key for word in book.person_words):
        raise _Skip("PERSON")
    return bool(_ANONYMOUS.fullmatch(plain))


def _bare_name(name: str) -> str:
    """Company name without legal forms, spaces and punctuation, to tell whether two spellings are one."""
    _, foreign, korean = _name_patterns()
    text = foreign.sub("", korean.sub("", nfkc(name).replace("(주)", "㈜")))
    return re.sub(r"[\W_]", "", text).casefold()


_ROLES = frozenset({"종속기업", "종속회사", "관계기업", "관계회사", "계열회사", "계열사", "자회사", "손자회사", "공동기업",
                    "지배기업", "지배회사", "모회사"})


def _without_role(name: str) -> str:
    """"가나 Ltd.(종속기업)" without the bracket that tells how the company is related to the filer."""
    match = re.fullmatch(r"(.*?)\s*[(（]([^()（）]*)[)）]\s*", name, re.DOTALL)
    if match is None or "".join(nfkc(match[2]).split()) not in _ROLES or not _bare_name(match[1]):
        return name
    return match[1]


# --------------------------------------------------------------------------- the other side (canvas 2.8 1)
_OPEN = str.maketrans("［］＜＞（）", "[]<>()")
_ORDER = "가나다라마바사아자차카타파하"
_CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
_MARKS = re.compile(
    rf"(?P<wrap>\[(?P<w1>[^\[\]]*)\]|<(?P<w2>[^<>]*)>|【(?P<w3>[^【】]*)】)"
    rf"|(?P<bullet>[□■◆◇▶▷◎●]|(?<!\w)[○ㅇ])(?![□■◆◇▶▷◎●○ㅇ])"
    rf"|\((?P<n2>\d{{1,2}})\)|(?<![\d.\-*※주(])(?P<n1>\d{{1,2}})\)"
    rf"|(?<!\S)(?<!\d\.\s)(?P<n3>\d{{1,2}})\.(?=\s*[가-힣A-Za-z\[])"
    rf"|(?<![가-힣A-Za-z\d])(?P<k1>[{_ORDER}])\.(?!\d)|\((?P<k2>[{_ORDER}])\)|(?P<k3>[{_ORDER}])\)"
    rf"|(?P<c1>[{_CIRCLED}])")
_HEADING_LIMIT = 40
_SUBSIDIARY = re.compile(r"자\s*회사|종속\s*(?:회사|기업)")
# Words that make a heading a description, not a bare name. Matched against the end of each word.
_DESCRIBES = re.compile(r"(?:현황|내역|내용|관련|부문|매출|매입|매출처|매입처|제품|사업|주요|종속|종속회사|종속기업|자회사|계열사|"
                        r"계열회사|관계회사|보증|계약|공시|대한|관한|거래|실적|당사|연결|생산|판매|수주|원재료|및|등|외|의|와|과)$")


@dataclass
class _Heading:
    text: str
    name: str | None = None  # set if the heading is one company name and nothing else
    seen: set[str] = field(default_factory=set)
    ended: bool = False


def _legal_name(text: str) -> bool:
    """One company name with a legal form, and nothing else."""
    _, foreign, korean = _name_patterns()
    text = nfkc(text).replace("(주)", "㈜").strip()
    plain = " ".join(_BRACKETS.sub(lambda m: m[0] if m[0] in {"(유)", "(재)"} else " ", text).split())
    if _form_count(text) != 1:
        return False
    match = korean.search(plain) or foreign.search(plain)
    if match is None or (plain[:match.start()].strip() and plain[match.end():].strip()):
        return False
    rest = (plain[:match.start()] + " " + plain[match.end():]).strip(" ,.")
    if not re.search(r"[A-Za-z가-힣]", rest) or re.search(r"[:;,→~]", rest):
        return False
    if korean.search(plain) is None and re.search("[가-힣]", rest) and not re.search(
            r"(?i)co|ltd|inc|llc|corp|company|limited|gmbh", match[0]):
        return False  # "고객 AS" is a service, not a company
    return not any(_DESCRIBES.search(word) for word in rest.split())


def _marks(line: str) -> Iterable[tuple[str, int, str]]:
    """("HEADING", 0, text) and (number shape, position in its order, text up to the next mark)."""
    line = line.translate(_OPEN)
    outside = list(line)  # the line without the marks, to see whether a ")" closes a bracket
    found = []
    for match in _MARKS.finditer(line):
        shape = match.lastgroup if match.lastgroup not in {"w1", "w2", "w3"} else "wrap"
        if shape in {"n1", "k3"}:
            head = "".join(outside[:match.start()])
            if head.count("(") > head.count(")"):
                continue
        outside[match.start():match.end()] = " " * (match.end() - match.start())
        found.append((shape, match))
    for (shape, match), following in zip(found, [match.start() for _, match in found[1:]] + [len(line)]):
        tail = line[match.end():following].strip(" -·:")
        if shape == "wrap":
            text = next(group for group in match.group("w1", "w2", "w3") if group is not None).strip()
            if not nfkc(text).startswith("단위"):  # a unit note is not a heading
                yield "HEADING", 0, text
        elif shape == "bullet":
            yield "HEADING", 0, tail
        else:
            mark = match[shape]
            order = (_CIRCLED.index(mark) + 1 if shape == "c1" else
                     _ORDER.index(mark) + 1 if shape.startswith("k") else int(mark))
            yield shape, order, tail


class _Owner(BaseModel):
    # OTHER_COMPANY: the text above the table names another company, so nothing is decided (D-430)
    source: Literal["DEFAULT", "HEADING", "SELF_REFERENCE", "UNCLEAR", "OTHER_COMPANY"]
    name: str | None
    heading: str | None
    other: str | None = None

    @property
    def note(self) -> str:
        return "OWNER_UNCLEAR: " + (f"앞 문장 {self.other}" if self.other else self.heading or "없음")


def _without_note(text: str) -> str:
    return re.sub(r"(?:\s*\((?!주\)|유\)|재\))[^()]*\))+$", "", text).strip()


class _Section:
    """Headings of one section of one filing, across its chunks, in document order."""

    def __init__(self, chunks: Sequence[Chunk], filer_name: str):
        self.filer = filer_name
        self.several = False  # a sign that the section covers more companies than the filer
        self.at: dict[tuple[str, int], tuple[_Heading | None, bool]] = {}
        # Text above each table since the last company heading, one block for each gap between tables.
        self.above: dict[tuple[str, int], list[list[str]]] = {}
        heading: _Heading | None = None
        blocks: list[list[str]] = [[]]
        for chunk in chunks:
            for number, line in enumerate(chunk.text.splitlines()):
                if line.startswith("|"):
                    self.at[chunk.chunk_id, number] = (heading, heading is not None and not heading.ended)
                    if blocks[-1]:
                        blocks = [*blocks, []]
                    self.above[chunk.chunk_id, number] = blocks[:-1]
                    continue
                if not line.strip():
                    continue
                before = heading
                for shape, order, text in _marks(line):
                    text = text if len(text) <= _HEADING_LIMIT else ""
                    self.several |= bool(_SUBSIDIARY.search(text))
                    name = text if shape == "HEADING" else _without_note(text)
                    legal = bool(name) and _legal_name(name)
                    if legal:
                        self.several |= _bare_name(name) != _bare_name(filer_name)
                    if text and (shape == "HEADING" or legal):
                        heading = _Heading(text, name if legal else None)
                    elif shape != "HEADING" and heading is not None:
                        if shape not in heading.seen and order != 1:
                            heading.ended = True
                        heading.seen.add(shape)
                if heading is not before and heading.name is not None:
                    blocks = [[]]  # what stands above a company heading is not about this company
                blocks[-1].append(line.strip())

    def owner(self, chunk: Chunk, table: Table) -> _Owner:
        """The company a table is about. Also decides whom "당사" in a cell means (D-428)."""
        heading, live = self.at[chunk.chunk_id, table.line]
        shown = heading.text if heading else None
        same = [self.filer] + ([heading.name] if live and heading.name is not None else [])
        if other := _other_company(self._text_above(chunk, table), self.filer, same):
            return _Owner(source="OTHER_COMPANY", name=None, heading=shown, other=other)
        if not self.several:
            return _Owner(source="DEFAULT", name=self.filer, heading=shown)
        own = _mentions_self(_nearest_sentence(table))
        if live:
            if heading.name is not None and _bare_name(heading.name) == _bare_name(self.filer):
                return _Owner(source="HEADING", name=self.filer, heading=shown)
            if heading.name is not None and not own:
                return _Owner(source="HEADING", name=heading.name, heading=shown)
        elif own:
            return _Owner(source="SELF_REFERENCE", name=self.filer, heading=shown)
        return _Owner(source="UNCLEAR", name=None, heading=shown)

    def _text_above(self, chunk: Chunk, table: Table) -> list[str]:
        """The title and the last sentence above a table, without bracketed headings.

        If nothing is written right above it, the nearest text further up in the section is used. That text
        decides nothing but the company: direction, unit and kind never come from it.
        """
        for block in reversed(self.above[chunk.chunk_id, table.line]):
            lines = [_without_headings(line) for line in block]
            written = [text for text in _sentences(line for line in lines if not _UNIT_LINE.fullmatch(line))
                       if _LETTER.search(text)]
            texts = [_last_item(_without_headings(text)) for text in (_title_of(block), *written[-1:])]
            if texts := [text for text in texts if _LETTER.search(text)]:
                return list(dict.fromkeys(texts))
        return []


_LETTER = re.compile("[A-Za-z가-힣]")


def _last_item(text: str) -> str:
    """The text from its last number or bullet on: earlier items may be about another company."""
    starts = [match.start() for match in _MARKS.finditer(text) if match["wrap"] is None]
    return text[starts[-1]:] if starts else text


def _nearest_sentence(table: Table) -> str:
    return _last_item(_title(table))


def _without_headings(line: str) -> str:
    return re.sub(r"\[[^\[\]]*\]|<[^<>]*>|【[^【】]*】", " ", nfkc(line).translate(_OPEN)).strip()


# ----- companies named in a sentence (canvas 2.9 1)
_WORD = r"(?:[\w&.\-·']|\([^()]{1,30}\))+"
_PARTICLE = r"(?:에서는|에서도|에게는|에게|에서|으로부터|로부터|으로|에는|에|이|가|은|는|의|을|를|과|와|및|도)"
_FOOTNOTE = r"(?:\(\s*(?:\*|※|주)\s*\d*\s*\)|주\s*\d+\)|\*+\d*\)?)"  # "㈜가나는(*1)", "㈜가나는주1)"
_SUBJECT = re.compile(rf"(?:\s*\([^()]*\))?\s?(?:이|가|은|는|도|에서[는도]?)(?:{_FOOTNOTE}|(?![\w(]))")
_SUBJECT_END = re.compile(r"(?:에서[는도]?|(?<!에게)(?<!에)(?<!으로)[은는도]|[이가])$")
_TRAILING_NOTE = re.compile(rf"(?<=[은는이가도서]){_FOOTNOTE}+$")


def _spelled(name: str) -> str:
    """Pattern of a company name whatever its spaces and punctuation."""
    return r"[\W_]*".join(map(re.escape, _bare_name(name)))


def _company_mentions(text: str, same: Sequence[str]) -> list[tuple[int, int, str, bool, bool]]:
    """(start, end, name, is one of `same`, is the subject) of every name with a legal form in a sentence.

    A form without a name counts as a company of unknown name.
    """
    _, foreign, korean = _name_patterns()
    text = text.replace("(주)", "㈜")
    known = [_spelled(name) for name in same if _bare_name(name)]
    found = []
    for match in sorted([*korean.finditer(text), *foreign.finditer(text)], key=lambda m: m.start()):
        head, tail = text[:match.start()], text[match.end():]
        is_foreign = match.re is foreign
        if is_foreign:
            english = re.search(r"[A-Za-z][A-Za-z\d&.,\-' ()]*$", head)
            full = re.search(r"(?i)co|ltd|inc|llc|corp|company|limited|gmbh", match[0])
            left = english or (full and re.search(rf"{_WORD}\s*$", head))
            if not left:
                continue  # "제품 AS" is a service, not a company
        else:
            left = re.search(rf"{_WORD}\s*$", head)
        # The form stands before the name if it opens a word: "㈜가나", "당사는 주식회사 가나를".
        joined = bool(left) and not left[0][-1].isspace()
        right = re.match(rf"\s*({_WORD})", tail)
        only_particle = right and re.fullmatch(_PARTICLE, right[1])
        loose = bool(left) and not joined and right and tail[:1].isspace() and not re.search(
            rf"(?:[은는이가을를의]|에서|에게|및|한|된|인)$", left[0].strip())
        before_name = not is_foreign and right and not only_particle and not joined and not loose
        if before_name:
            exact = next((m for name in known if (m := re.match(
                rf"\s*{name}(?:\s*\([^()]*\))*(?={_PARTICLE}{{0,2}}(?!\w))", tail, re.IGNORECASE))), None)
            if exact:
                end = match.end() + exact.end()
                found.append((match.start(), end, match[0] + exact[0], True, bool(_SUBJECT.match(text[end:]))))
                continue
            word, end = right[1], match.end() + right.end()
            closed = word + ")" if tail[right.end():right.end() + 1] == ")" else word  # "가나는주1" + ")"
            subject = bool(_SUBJECT_END.search(word) or _SUBJECT_END.search(_TRAILING_NOTE.sub("", closed))
                           or _SUBJECT.match(text[end:]))
            name = re.sub(rf"(?<=\w\w|\w\)){_PARTICLE}$", "", word).strip(".-'") or word
            gap = " " if tail[:1].isspace() else ""
            found.append((match.start(), end, match[0] + gap + name, False, subject))
            continue
        subject = bool(_SUBJECT.match(tail))
        exact = next((m for name in known if (m := re.search(rf"(?<!\w){name}\W*$", head, re.IGNORECASE))), None)
        span = exact or left
        name = text[span.start():match.end()].strip(" ,.") if span else match[0].strip()
        found.append((span.start() if span else match.start(), match.end(), name, exact is not None, subject))
    return found


def _other_company(texts: Sequence[str], filer: str, same: Sequence[str]) -> str | None:
    """The other company the text above a table is about, if the text does not leave it with the filer.

    It is never used as the other side: "㈜가나은행이 제공한 보증" names the counterparty.
    """
    others, own = [], False
    for text in texts:
        text = text.replace("(주)", "㈜")
        rest = list(text)
        for start, end, name, known, subject in _company_mentions(text, same):
            rest[start:end] = " " * (end - start)
            if known:
                own |= re.fullmatch(rf"\W*{_spelled(filer)}\W*", _bare_name(name), re.IGNORECASE) is not None
            else:
                others.append((not subject, name))
        plain = "".join(rest)
        own |= _mentions_self(text) or bool(_bare_name(filer) and re.search(
            rf"(?<!\w){_spelled(filer)}(?={_PARTICLE}{{0,2}}(?!\w))", plain, re.IGNORECASE))
    if not others:
        return None
    not_subject, name = min(others, key=lambda item: item[0])
    return None if not_subject and own else name


def _mentions_self(text: str) -> bool:
    words = "|".join(sorted(map(re.escape, _self_names()), key=len, reverse=True))
    return bool(re.search(
        rf"(?<![가-힣])(?<!다른 )(?<!타 )(?<!해당 )(?<!각 )(?<!상대 )(?:{words})"
        r"(?=[\s,)(]|[은는이가의와과를을]|에게|에서|로부터|및|$)", nfkc(text)))


# --------------------------------------------------------------------------- rows
class _RowReader:
    """owner: the company opposite the counterparty column, or None if it could not be told.

    "당사" in a cell becomes the filer only if the owner is the filer.
    """

    def __init__(self, table: Table, chunk: Chunk, reading: ColumnReading, filer_name: str, owner: str | None,
                 borrowed: Sequence[str] = ()):
        self.table, self.chunk, self.reading, self.filer = table, chunk, reading, filer_name
        self.owner = owner
        self.owned_by_filer = owner is not None and _bare_name(owner) == _bare_name(filer_name)
        self.unstated = 0
        self.view = _View(table, _book())
        self.book = self.view.book
        self.blanked: Counter = Counter()
        self.skipped: list[tuple[int, str]] = []
        self.later_units: frozenset[tuple[str, str]] | None = None  # from a "(단위 : …)" row further down the table
        columns = [reading.counterparty_col, *reading.attr_cols.values()]
        columns += [] if reading.other_party_col is None else [reading.other_party_col]
        if any(not 0 <= column < self.view.width for column in columns):
            raise ValueError("column index outside the table")
        self.supply = reading.rel_type == "SUPPLIES_TO"
        self.family = {name: key for key, name in TYPE_NAMES.items()}.get(reading.rel_type)
        if self.family is None:
            raise ValueError(f"rules cannot read {reading.rel_type}")
        self.section = _section_kind(chunk)
        self.targets = set(chunk.target_rel_types)
        self.header_rows = max(len(self.view.header), 1)
        self.units = {column: _table_units(table, self.header_rows, column, borrowed)
                      for column in range(self.view.width)}
        self.amounts = self._amount_columns()
        self.currencies = {column: self._currency_column(column) for column in range(self.view.width)}
        self.completion = next((c for c in range(self.view.width)
                                if any(entry.completion for entry in self.view.attributes(c))), None)
        # columns that tell what a disclosure is about: description, title, contract name
        self.described = {c for c in range(self.view.width) for entry in self.view.attributes(c)
                          if entry.field in {"description", "product"}}
        self.described |= {reading.attr_cols["product"]} if "product" in reading.attr_cols else set()
        self.closing = [c for c in range(self.view.width) if not self.supply
                        and _CLOSING & set(self.view.names[c])]
        self.history = self._history_column()

    def _heads(self, column: int) -> tuple[str, ...]:
        """The header cells above the last header row."""
        return tuple(header_name(row[column]) if column < len(row) else "" for row in self.view.header[:-1])

    def _currency_column(self, column: int) -> int | None:
        """The currency column that belongs to an amount column. None if that is not certain."""
        found = [c for c in range(self.view.width) if (entry := self.book.attributes.get(self.view.last(c)))
                 and entry.field == "currency"]
        beside = [c for c in found if self._heads(c) == self._heads(column)]
        if len(beside) == 1:
            return beside[0]
        rows = [row for _, _, row in self.view.data]
        if len(found) > 1 and any(len({row[c] if c < len(row) else "" for c in found}) > 1 for row in rows):
            return None
        return self.reading.attr_cols.get("currency")

    def _history_column(self) -> int | None:
        """The closing column of a guarantee's 거래내역, if no column holds a guarantee amount."""
        names = self.view.names
        found = [c for c in range(self.view.width) if "거래내역" in names[c] and self.view.last(c) in _CLOSING]
        stated = any("보증" in name and re.search("금액|한도|잔액", name)
                     for c in range(self.view.width) if c not in found for name in names[c])
        return found[0] if not self.supply and not self.amounts and len(found) == 1 and not stated else None

    def _row_currency(self, row: list[str], column: int) -> str | None:
        """Currency of a row by its currency column, else by a header that says won."""
        source = self.currencies[column]
        stated = None if source is None else _currency_code(row[source])
        return stated or ("KRW" if {"원화", "원화금액"} & set(self.view.names[column]) else None)

    def _foreign(self, row: list[str], column: int) -> tuple[int, str | None] | None:
        """Column and currency code of the foreign amount that a won column repeats, if currency and unit are certain."""
        beside = self._foreign_columns(column)
        codes = {code for c in beside if (code := _currency_code(row[c])) in _CURRENCIES}
        filled = [c for c in beside if not _ended(row[c]) and _currency_code(row[c]) not in _CURRENCIES]
        if len(filled) != 1 or len(codes) > 1 or not self.units[filled[0]]:
            return None
        code = next(iter(codes), None)
        amount, _, currency = _amount(row[filled[0]], self.units[filled[0]], code, self._attr(row, "amount_unit_raw"),
                                      Counter(), code)
        marked = code or (match := _CELL_AMOUNT.fullmatch(_plain(row[filled[0]]))) and (match["pre"] or match["post"])
        return (filled[0], code) if amount is not None and marked and currency != "KRW" else None

    def _unit_changed(self, column: int) -> bool:
        """Whether the nearest "(단위 : …)" row above says something else than the head of an amount column."""
        return self.later_units is not None and self.later_units != _head_marks(self.units[column])

    def _foreign_columns(self, column: int) -> list[int]:
        """외화 columns under the same head as a 원화 column."""
        if self.view.last(column) not in {"원화", "원화금액"}:
            return []
        return [c for c in range(self.view.width)
                if self.view.last(c) == "외화" and self._heads(c) == self._heads(column)]

    def _amount_columns(self) -> list[tuple[int, str]]:
        column = self.reading.attr_cols.get("amount")
        if column is None:
            return []
        entries = [entry for entry in self.view.attributes(column) if entry.field == "amount"]
        if entries:
            best = min(entries, key=lambda entry: entry.rank)
            first, rank = best.basis or "UNSPECIFIED", best.rank
        else:  # a column meaning that came from outside the dictionary
            name = "".join(self.view.names[column])
            first = "BALANCE" if "잔액" in name else "LIMIT" if re.search("한도|약정", name) else "UNSPECIFIED"
            rank = 1
        result = [(column, first)]
        if not self.supply:  # guarantee balance first, then the limit
            result += [(c, entry.basis or "UNSPECIFIED")
                       for c, entry in self.view.value_columns("amount", self.family)
                       if c != column and entry.rank == 2 and rank < 2]
        return result

    def read(self) -> list[dict]:
        relations = []
        for index, line, row in [(i, line, cells) for i, (line, cells) in enumerate(self.table.rows)
                                 if i >= self.header_rows]:
            row = row + [""] * (self.view.width - len(row))
            filled = {" ".join(nfkc(cell).split()) for cell in row} - {""}
            if len(filled) == 1 and (units := _unit_marks(*filled)):
                self.later_units = units
            try:
                relations += self._row(line, row)
            except _Skip as reason:
                self.skipped.append((index, str(reason)))
        return relations

    def _attr(self, row: list[str], name: str) -> str | None:
        column = self.reading.attr_cols.get(name)
        return None if column is None else row[column]

    def _text(self, row: list[str], name: str) -> str | None:
        cell = self._attr(row, name)
        return None if cell is None or _is_dash(cell) else " ".join(cell.split())

    def _own(self, cell: str) -> str:
        if "".join(_plain(cell).split()) not in _self_names():
            return cell
        if not self.owned_by_filer:
            raise _Skip("SELF_NAME_UNCLEAR")
        return self.filer

    def _named(self, name: str) -> str:
        """The name without a bracket such as "(종속기업)". "당사(지배기업)" is the filer if the table is about it."""
        short = _without_role(name)
        if short != name and "".join(_plain(short).split()) in _self_names():
            return self.filer if self.owned_by_filer else name
        return short

    def _row(self, line: str, row: list[str]) -> list[dict]:
        self._check_row(row)
        cell = row[self.reading.counterparty_col]
        labelled = _labelled(cell, "counterparty")
        cell = self._own(cell if labelled is None else labelled)
        if labelled is None and self.reading.counterparty_col in {
                self.reading.attr_cols.get("product"), self.reading.attr_cols.get("start_date")}:
            raise _Skip("NO_PARTY_LABEL")
        if _is_dash(cell):
            raise _Skip("BLANK_PARTY")
        names, combined = _split_names(cell, every_comma=self.supply and self.section == "SALES")
        names = [self._named(name) for name in names]
        if not names:
            raise _Skip("UNIDENTIFIED_NAME")
        anonymous = [_check_name(name, self.book) for name in names]
        other, other_anonymous = self.owner, False
        if self.reading.other_party_col is not None:
            other = self._own(row[self.reading.other_party_col])
            if _is_dash(other):
                raise _Skip("BLANK_PARTY")
            others, grouped = _split_names(other, every_comma=False)
            if len(others) != 1:
                raise _Skip("MULTI_NAME_UNSPLIT")
            other = self._named(others[0])
            other_anonymous = _check_name(other, self.book)
            combined |= grouped
        if {_bare_name(other), *map(_bare_name, names)} == {_bare_name(self.filer)}:
            raise _Skip("SELF_PAIR")
        object_side = self.reading.counterparty_role == "OBJECT"
        # F-16 applies is_anonymous to the object only, so an unnamed provider cannot be stored.
        if (other_anonymous if object_side else any(anonymous)):
            raise _Skip("ANONYMOUS_SUBJECT")
        kinds = [(None, False)] if self.supply else self._kinds(row)
        relations = []
        for kind, mixed in kinds:
            values = self._values(row, kind, combined or mixed)
            for name, hidden in zip(names, anonymous):
                subject, obj = (other, name) if object_side else (name, other)
                rel_type = ("SUPPLIES_TO" if self.supply else
                            "GUARANTEES" if kind == "채무보증" else "CREDIT_ENHANCEMENT")
                relations.append({"rel_type": rel_type, "subject_name": subject, "object_name": obj,
                                  "is_anonymous": hidden if object_side else other_anonymous,
                                  "enhancement_type": kind, "basis_date": None, "evidence_text": line,
                                  "confidence": 1.0, **values})
        return relations

    def _check_row(self, row: list[str]) -> None:
        filled = [cell for cell in row if not _is_dash(cell)]
        if not filled:
            raise _Skip("BLANK_ROW")
        keys = [header_name(cell) for cell in row]
        leading = keys[:max(self.reading.counterparty_col, 1) + 1]
        if (any(key in self.book.totals or re.search(r"(?:합계|소계|총계)$", key) for key in leading)
                or any(re.search(r"\s계$", cell) for cell in row[:len(leading)])):
            raise _Skip("TOTAL")
        if len(row) > 1 and len(set(keys)) == 1:
            raise _Skip("SECTION_ROW")
        repeated = sum(bool(key) and key in names for key, names in zip(keys, self.view.names))
        if repeated >= 2:
            raise _Skip("REPEATED_HEADER")
        if self.supply and _is_backlog(self.view):
            raise _Skip("ORDER_BACKLOG")
        # A merged cell fills several columns with one text, so what stands in the party column is not a name.
        party = keys[self.reading.counterparty_col]
        kinds = {self.reading.attr_cols.get(name) for name in ("amount", "enhancement_type")}
        same = [column for column, key in enumerate(keys)
                if party not in _DASHES and key == party and column != self.reading.counterparty_col]
        if kinds & set(same) or len(same) >= 3:
            raise _Skip("SECTION_ROW")
        if self.supply and self.section == "DISCLOSURE" and any(
                self._not_supply(row[column]) for column in self.described):
            raise _Skip("NOT_SUPPLY_CONTRACT")

    def _not_supply(self, cell: str) -> bool:
        """The disclosure is about something other than a supply contract (v4, D-430)."""
        text = "".join(nfkc(cell).split())
        return any(word in text for word in self.book.not_supply_words) and not any(
            word in text for word in self.book.supply_words)

    def _kinds(self, row: list[str]) -> list[tuple[str, bool]]:
        """Enhancement types of one row, each with whether other guarantees are bundled in."""
        named = self._attr(row, "enhancement_type")
        stated = bool(named) and not _is_dash(named) and header_name(named) not in self.book.unstated_kinds
        if stated:
            kinds, scope = _guarantee_kinds(named, book=self.book)
            if not kinds and scope is None:
                raise _Skip("UNKNOWN_GUARANTEE_KIND")
        else:
            kinds, scope = self._unstated_kind(row)
        if scope == "PERFORMANCE":
            raise _Skip("PERFORMANCE_GUARANTEE")
        allowed = [kind for kind in kinds
                   if ("GUARANTEES" if kind == "채무보증" else "CREDIT_ENHANCEMENT") in self.targets]
        if not allowed:
            raise _Skip("TYPE_NOT_TARGET")
        return [(kind, scope == "MIXED") for kind in allowed]

    def _unstated_kind(self, row: list[str]) -> tuple[list[str], str | None]:
        """No kind column, or nothing in it: a debt guarantee unless the row, the title or a header says otherwise.

        In a table of credit enhancements a debt guarantee would be a guess, so the row is skipped (D-430).
        """
        parties = {self.reading.counterparty_col, self.reading.other_party_col}
        cells = " ".join(cell for c, cell in enumerate(row) if c not in parties)
        kinds, scope = _guarantee_kinds(cells, book=self.book)
        if not kinds and scope is None and self.family == "CE":
            raise _Skip("UNKNOWN_GUARANTEE_KIND")
        if not kinds and scope is None:  # the row is silent
            title, heads = _title(self.table), " ".join(name for names in self.view.names for name in names)
            said, about = _guarantee_kinds(title, book=self.book)
            if about == "PERFORMANCE" or not said and _guarantee_kinds(heads, book=self.book)[1] == "PERFORMANCE":
                return [], "PERFORMANCE"
            kinds = ["채무보증"]
        self.unstated += scope != "PERFORMANCE"
        return kinds, scope

    def _values(self, row: list[str], kind: str | None, combined: bool) -> dict:
        amount = unit = currency = basis = None
        columns = self.amounts
        if kind == "책임준공" and self.completion is not None:
            columns = [(self.completion, "LIMIT"), *columns]
        if self.supply:
            if self.section in {"DISCLOSURE", "SHAREHOLDER"}:
                match = _CELL_AMOUNT.fullmatch(_plain(row[columns[0][0]])) if columns else None
                if match is None or float(match["num"].replace(",", "")) <= 0:
                    raise _Skip("NO_CURRENT_AMOUNT")
        elif kind != "책임준공":
            closing = [row[c] for c in self.closing]
            shown = [row[c] for c, _ in columns]
            if (closing and all(map(_ended, closing))) or (
                    any(_ended(cell) and not _blank(cell) for cell in shown) and all(map(_ended, shown))):
                raise _Skip("TERMINATED")
        if self.history is not None:
            columns = [*columns, (self.history, "UNSPECIFIED")]
        for column, column_basis in columns:
            foreign = self._foreign(row, column)
            if _ended(row[column]) and foreign is None:
                continue
            if combined:
                self.blanked["amount_combined"] += 1
                break
            paired = bool(self._foreign_columns(column))
            row_currency = "KRW" if paired else self._row_currency(row, column)
            stated = "KRW" if paired else row_currency if column == self.history else self._attr(row, "currency")
            if foreign is not None:
                column, stated = foreign
                row_currency = stated
            amount, unit, currency = _amount(row[column], self.units[column], stated, self._attr(row, "amount_unit_raw"),
                                             self.blanked, row_currency, self._unit_changed(column))
            basis = column_basis if amount is not None else None
            break
        ratio = None
        ratio_cell = self._attr(row, "ratio_pct")
        if ratio_cell and not _is_dash(ratio_cell):
            match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%?", _plain(ratio_cell))
            if combined:
                self.blanked["ratio_combined"] += 1
            elif match and float(match[1]) <= 100:
                ratio = float(match[1])
            else:
                self.blanked["ratio_unreadable"] += 1
        start, end = (self._date(row, name) for name in ("start_date", "end_date"))
        if start and end and start > end:
            self.blanked["period_reversed"] += 1
            start = end = None
        return {"amount": amount, "amount_unit_raw": unit, "currency": currency, "amount_basis": basis,
                "ratio_pct": ratio, "product": self._product(row) if self.supply else None,
                "creditor_name": None if self.supply else self._text(row, "creditor_name"),
                "start_date": start.isoformat() if start else None, "end_date": end.isoformat() if end else None}

    def _product(self, row: list[str]) -> str | None:
        text = self._text(row, "product")
        if text is None or self.reading.attr_cols["product"] != self.reading.counterparty_col:
            return text
        named = _labelled(text, "product")
        if named is None:  # "cable project - 계약상대방 : A": the title stands before the first label
            named = _until_label(text)
        return named.strip(" -·,") or None

    def _date(self, row: list[str], name: str) -> date | None:
        cell = self._text(row, name)
        if cell is None:
            return None
        attrs = self.reading.attr_cols
        if attrs[name] == self.reading.counterparty_col:
            cell = _labelled(cell, "period") or ""
            found = _period(cell, name)
        elif attrs.get("start_date") == attrs.get("end_date"):
            found = _period(cell, name)
        else:
            days = _dates(nfkc(cell))
            found = days[0] if len(days) == 1 else None
        if found is None and cell:
            self.blanked["date_unreadable"] += 1
        return found


_CLOSING = frozenset({"기말", "당기말", "기말잔액", "기말금액"})


def _blank(cell: str) -> bool:
    return not _plain(cell)


def _ended(cell: str) -> bool:
    return _is_dash(cell) or _is_zero(cell)


def read_rows(chunk: Chunk, table_index: int, reading: ColumnReading, *, filer_name: str,
              other_party_name: str | None = None, section_chunks: Sequence[Chunk] | None = None) -> list[dict]:
    """Relations of one table, given its column meanings (from the rules or, in T-121, from the LLM).

    other_party_name: the company the table is about. None means the filer.
    section_chunks: as in extract_rules, to find a unit written at the end of the previous chunk.
    """
    tables = split_tables(chunk.text)
    if not 0 <= table_index < len(tables):
        raise ValueError("table index outside the chunk")
    borrowed = [] if table_index or section_chunks is None else _unit_note_before(
        _section_of(chunk, section_chunks), chunk, tables)
    return _RowReader(tables[table_index], chunk, reading, filer_name, other_party_name or filer_name, borrowed).read()


def _section_of(chunk: Chunk, section_chunks: Sequence[Chunk]) -> list[Chunk]:
    around = list(section_chunks)
    if chunk.chunk_id not in {item.chunk_id for item in around} or any(
            (item.rcept_no, item.section_id) != (chunk.rcept_no, chunk.section_id) for item in around):
        raise ValueError("section_chunks must be the chunks of this section, this one included")
    return around


def extract_rules(chunk: Chunk, *, filer_name: str, section_chunks: Sequence[Chunk] | None = None) -> RuleOutput:
    """section_chunks: all chunks of this section of this filing in document order, this one included."""
    around = [chunk] if section_chunks is None else _section_of(chunk, section_chunks)
    section = _Section(around, filer_name)
    tables = split_tables(chunk.text)
    borrowed = _unit_note_before(around, chunk, tables)
    counts = dict.fromkeys(TABLE_CLASSES, 0)
    relations, pending, skipped, blanked, owners, unstated = [], [], [], Counter(), [], 0
    for index, table in enumerate(tables):
        kind, reading, view = classify_table(table, chunk)
        owner = note = None
        if kind == "READ":
            owner = section.owner(chunk, table)
            if reading.other_party_col is None:
                owners.append({"chunk_id": chunk.chunk_id, "table_index": index, **owner.model_dump()})
                if owner.name is None:
                    kind, note = "AMBIGUOUS", owner.note
        counts[kind] += 1
        if kind == "READ":
            reader = _RowReader(table, chunk, reading, filer_name, owner.name, [] if index else borrowed)
            relations += reader.read()
            blanked += reader.blanked
            unstated += reader.unstated
            skipped += [{"chunk_id": chunk.chunk_id, "table_index": index, "row_index": row, "reason": reason}
                        for row, reason in reader.skipped]
        elif kind != "IRRELEVANT":
            names = sorted(view.all_names() & view.book.ambiguous.keys())
            pending.append(PendingTable(
                chunk_id=chunk.chunk_id, table_index=index, reason=kind,
                header=view.header or header_candidates(table), row_count=len(table.rows) - len(view.header),
                ambiguous_names=names, candidate=reading, note=note))
    output = RuleOutput(
        result=ExtractionResult(chunk_id=chunk.chunk_id, rule_version=RULES_VERSION, relations=relations),
        pending=pending, table_counts=counts, skipped_rows=skipped)
    output._blanked, output._unstated, output._owners = blanked, unstated, owners
    return output
