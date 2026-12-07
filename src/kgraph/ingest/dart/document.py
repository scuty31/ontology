"""F-05 공시 원문(`document.xml` ZIP) 수집·섹션 파서 (T-70).

공개 함수
- `fetch_document(client, rcept_no) -> bytes`: `client.get_binary("document", {"rcept_no": ...})`. 원문은 DartClient
  캐시 한 벌(`{cache_dir}/document/{sha1(params)}.zip` + `.meta.json`)만 남긴다(`{rcept_no}.zip` 복사본 없음, D-194 (7)).
- `parse_document(raw_zip, rcept_no) -> ParsedDoc`: 아래 규칙으로 섹션 트리를 만든다. 예외 대신 폴백(규칙 6).
- `save_parsed(doc, out_dir) -> Path`: `{out_dir}/{rcept_no}.json` = `doc.model_dump_json()` UTF-8 바이트.
- `plain_text(doc) -> str`: `plain_text_sha1`·`char_offset`의 기준 평문을 다시 만든다.

파싱 규칙 (T-70 보고서 3장과 같음. 바꾸면 F-14 `text_sha1` 재현이 깨지므로 버전 관리 대상)

1. 본문 파일 선택: ZIP 항목 중 확장자 `.xml`·`.htm`·`.html`(대소문자 무시)만 후보.
   (a) 이름이 `{rcept_no}.xml`인 항목이 있으면 그것, (b) 없으면 확장자를 뗀 이름에 `_`가 없는 후보 중 가장 큰 것,
   (c) 그래도 없으면 후보 중 가장 큰 것(크기가 같으면 이름 사전순 첫 번째). 나머지 후보는 첨부(감사보고서 등 —
   DART는 `{rcept_no}_{5자리}.xml` 이름을 쓴다)로 보고 파싱하지 않는다. 후보가 없으면 폴백 `no_body`.
2. 인코딩: BOM → XML 선언 `encoding` → UTF-8 → CP949 순서로 처음 성공한 것. 모두 실패하면 UTF-8 `replace`.
3. 해석기: 표준 라이브러리 `html.parser`(DART 원문은 `&` 미이스케이프 등으로 well-formed XML이 아닐 때가 있어
   XML 파서 대신 관대한 토크나이저를 쓴다). 태그 이름은 소문자로 비교한다.
   `DOCUMENT-NAME`(→ `ParsedDoc.report_nm`)·`FORMULA-VERSION`·`COMPANY-NAME`·`SUMMARY` 안 내용은 본문에서 뺀다.
4. 섹션 트리: `SECTION-n` 태그 하나 = 섹션 하나, `level = n`(SECTION-1 = 대목차 1, SECTION-2 = 중목차 2,
   SECTION-3 이하 = 3·4…). 닫는 태그가 빠져도 새 `SECTION-n`이 열리면 열린 섹션 중 번호가 n 이상인 것을 닫는다.
   제목 = 섹션이 열린 뒤 처음 나오는 `TITLE` 요소 텍스트(공백 정규화). 섹션 목록 순서 = 원문에서 섹션이 열린 순서
   (전위 순회). 섹션 `text`는 자기 직속 내용만(하위 섹션 내용 제외). 하위 섹션이 닫힌 뒤 부모에 다시 나오는 내용은
   부모 `text` 끝에 붙는다(원문 순서와 평문 순서가 다를 수 있는 유일한 경우).
   첫 `SECTION-1` 앞 내용(표지 `COVER` 등)은 비어 있지 않을 때 `section_id="COVER"`, `title="표지"`, `level=0`
   섹션 하나로 맨 앞에 둔다(대목차 집계 `level == 1`에서 빠진다).
   정정 보고서의 `CORRECTION` 블록(섹션 밖, 첫 `SECTION-1` 앞 — T-70 실물 5건에서 확인)은 `section_id="CORRECTION"`,
   `level=0`, 제목 = 그 안 첫 `TITLE`(예 `정 정 신 고 (보고)`) 섹션으로 따로 둔다(대목차 순번에 넣지 않음).
   `LIBRARY`는 투명하게 다룬다(안의 `SECTION-n`도 같은 규칙 — 실물에서 `LIBRARY` 안 `SECTION-1`
   `【 대표이사 등의 확인 】`·`SECTION-2` 묶음 확인). `TABLE-GROUP` 안 `TITLE`(재무제표 표 제목 등)은 본문 줄이 된다.
5. `section_id`: 제목 앞 번호에서 토큰을 뽑는다 — 로마 숫자 `II.`(전각 `Ⅱ`도 ASCII로), 아라비아 숫자 `3.`·`3)`·`(3)`,
   원문자 `③`→`3`, 한글 `가.`·`가)`. 토큰이 없으면 같은 부모 아래 순번(1부터, 번호 있는 형제도 셈).
   `section_id = 부모 section_id + "." + 토큰`(대목차는 토큰만, 예 `"II"`, `"II.3"`, `"II.3.가"`).
   같은 ID가 이미 있으면 `_2`, `_3`…을 붙인다. 모두 원문만으로 정해지므로 같은 ZIP이면 항상 같다.
6. 표: 가장 바깥 `TABLE` 하나 = `Section.tables` 원소 하나(섹션 안 0부터 번호). 본문에는 표 자리에 한 줄
   `[TABLE:k]`(k = 그 섹션 `tables` 인덱스, 0부터). 행 = `TR`, 셀 = `TD`·`TH`·`TE`·`TU`.
   - 병합 셀: `COLSPAN`·`ROWSPAN`을 펼쳐 **덮는 모든 칸에 같은 값을 반복**한다. 값이 1 미만·숫자 아님 → 1,
     1000 초과 → 1000. 표 끝을 넘는 ROWSPAN은 버린다. 결과 표는 직사각형(짧은 행은 오른쪽을 `""`로 채움).
   - 셀 텍스트: 셀 안 모든 공백·줄바꿈(`BR`·`P` 경계 포함)을 공백 1개로 바꾸고 앞뒤 공백 제거. 쉼표·괄호·`-`·
     `△` 등 숫자 표기는 원문 그대로(해석은 F-16). 표 안의 표(중첩)는 바깥 셀 텍스트에 이어 붙인다.
   - 표 안이지만 셀 밖에 있는 글자(드묾)는 `[TABLE:k]` 다음 줄에 본문으로 둔다.
7. 본문 텍스트: 블록 요소(`P`·`BR`·`TITLE`·`TABLE`·`SECTION-n` 등 인라인 태그 `SPAN`·`A`·`B`·`I`·`U`·`FONT`·
   `SUP`·`SUB`·`STRONG`·`EM`·`USERMARK` 외 모든 태그) 경계에서 줄을 나눈다. 줄마다 공백 문자(`\\s`, NBSP·전각
   공백 포함) 연속을 공백 1개로 바꾸고 앞뒤 공백 제거, 빈 줄 제거. `Section.text = "\\n".join(줄)`.
8. 평문: 섹션마다 블록 = `title`과 `text` 중 비어 있지 않은 것을 `"\\n"`으로 이음. 문서 평문 = 블록들을
   섹션 순서대로 `"\\n\\n"`으로 이음(표는 자리표시 `[TABLE:k]`만 포함, 셀 내용은 미포함).
   `plain_text_sha1` = 평문 UTF-8 sha1 소문자 16진 40자. `char_offset` = 평문에서 그 섹션 블록이 시작하는
   위치(파이썬 문자열 인덱스 = 코드포인트 단위).
9. 폴백(예외 대신, `logging.warning`에 rcept_no와 원인 종류만): `bad_zip`(손상 ZIP)·`no_body`(후보 없음) →
   빈 문자열 섹션 1개, `parse_error`(해석기 예외) → 태그를 지운 전체 텍스트 섹션 1개, `no_sections`(SECTION
   태그 없음) → 수집한 전체 본문·표 섹션 1개. 폴백 섹션은 `section_id="ALL"`, `title=""`, `level=0`.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import logging
import os
import re
import sys
import time
import zipfile
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Protocol

from pydantic import BaseModel

logger = logging.getLogger(__name__)

DOC_ENDPOINT = "document"
FALLBACK_ID = "ALL"
COVER_ID = "COVER"
CORRECTION_ID = "CORRECTION"
MAX_SPAN = 1000

_BODY_EXTS = (".xml", ".htm", ".html")
_META_TAGS = {"document-name", "formula-version", "company-name", "summary"}
_INLINE_TAGS = {"span", "a", "b", "i", "u", "font", "sup", "sub", "strong", "em", "usermark"}
_CELL_TAGS = {"td", "th", "te", "tu"}
_SECTION_RE = re.compile(r"^section-(\d+)$")
_WS_RE = re.compile(r"\s+")
_TAG_RE = re.compile(r"<[^>]*>")


# ---------------------------------------------------------------------------
# 모델 (F-05 필드 그대로 — F-14 계약)
# ---------------------------------------------------------------------------
class Section(BaseModel):
    section_id: str
    title: str
    level: int
    text: str
    tables: list[list[list[str]]]
    char_offset: int


class ParsedDoc(BaseModel):
    rcept_no: str
    report_nm: str
    sections: list[Section]
    plain_text_sha1: str


class _BinaryClient(Protocol):
    def get_binary(self, endpoint: str, params: dict, use_cache: bool = True) -> bytes: ...


# ---------------------------------------------------------------------------
# 수집
# ---------------------------------------------------------------------------
def fetch_document(client: _BinaryClient, rcept_no: str) -> bytes:
    """원문 ZIP 바이트. DartClient 캐시가 있으면 네트워크 0회(캐시 = 원문 저장소 한 벌)."""
    return client.get_binary(DOC_ENDPOINT, {"rcept_no": rcept_no})


def cache_path(cache_dir: Path, endpoint: str, params: dict, ext: str) -> Path:
    """DartClient 캐시 경로 규칙(client._cache_base와 같음): {cache_dir}/{endpoint}/{sha1(정렬 params, 키 제외)}{ext}."""
    clean = {str(k): str(v) for k, v in sorted(params.items()) if str(k) != "crtfc_key" and v is not None}
    digest = hashlib.sha1(json.dumps(clean, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return Path(cache_dir) / endpoint / f"{digest}{ext}"


# ---------------------------------------------------------------------------
# 텍스트 정규화
# ---------------------------------------------------------------------------
def _norm(s: str) -> str:
    return _WS_RE.sub(" ", s).strip()


def _sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def plain_text(doc: ParsedDoc) -> str:
    """규칙 8의 문서 평문."""
    return "\n\n".join(_block(s.title, s.text) for s in doc.sections)


def _block(title: str, text: str) -> str:
    return "\n".join(p for p in (title, text) if p)


# ---------------------------------------------------------------------------
# 본문 파일 선택·디코딩
# ---------------------------------------------------------------------------
@dataclass
class ZipInfo:
    """본문 선택 결과(통계·보고용). parse_document 결과에는 들어가지 않는다."""

    ok: bool
    body_name: str | None = None
    body_size: int = 0
    member_count: int = 0
    candidate_count: int = 0
    attachment_names: list[str] = field(default_factory=list)
    error: str | None = None


def select_body(zf: zipfile.ZipFile, rcept_no: str) -> ZipInfo:
    infos = sorted((i for i in zf.infolist() if not i.is_dir()), key=lambda i: i.filename)
    cands = [i for i in infos if i.filename.lower().endswith(_BODY_EXTS)]
    zi = ZipInfo(ok=False, member_count=len(infos), candidate_count=len(cands))
    if not cands:
        zi.error = "no_body"
        return zi
    exact = [i for i in cands if Path(i.filename).name.lower() == f"{rcept_no}.xml".lower()]
    if exact:
        chosen = exact[0]
    else:
        plain = [i for i in cands if "_" not in Path(i.filename).stem]
        pool = plain or cands
        chosen = sorted(pool, key=lambda i: (-i.file_size, i.filename))[0]
    zi.ok = True
    zi.body_name = chosen.filename
    zi.body_size = chosen.file_size
    zi.attachment_names = [i.filename for i in cands if i.filename != chosen.filename]
    return zi


def inspect_zip(raw_zip: bytes, rcept_no: str) -> ZipInfo:
    """본문 선택 결과만 돌려준다(통계용, 경고 로그 없음)."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
            return select_body(zf, rcept_no)
    except (zipfile.BadZipFile, OSError, ValueError, EOFError):
        return ZipInfo(ok=False, error="bad_zip")


_DECL_RE = re.compile(rb"""encoding\s*=\s*["']([A-Za-z0-9._-]+)["']""")


def decode_body(data: bytes) -> str:
    if data.startswith(b"\xef\xbb\xbf"):
        return data[3:].decode("utf-8", errors="replace")
    encs: list[str] = []
    m = _DECL_RE.search(data[:300])
    if m:
        enc = m.group(1).decode("ascii").lower()
        encs.append("cp949" if enc in ("euc-kr", "euc_kr", "ks_c_5601-1987", "ksc5601") else enc)
    encs += ["utf-8", "cp949"]
    for enc in encs:
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="replace")


# ---------------------------------------------------------------------------
# 해석기
# ---------------------------------------------------------------------------
class _SecB:
    __slots__ = ("tagnum", "level", "parent", "title", "lines", "tables", "line")

    def __init__(self, tagnum: int, level: int, parent: "_SecB | None"):
        self.tagnum = tagnum
        self.level = level
        self.parent = parent
        self.title: str | None = None
        self.lines: list[str] = []
        self.tables: list[list[list[str]]] = []
        self.line: list[str] = []

    def flush(self) -> None:
        if self.line:
            s = _norm("".join(self.line))
            if s:
                self.lines.append(s)
            self.line = []


class _TableB:
    __slots__ = ("owner", "index", "rows", "row", "cell", "span", "stray")

    def __init__(self, owner: _SecB, index: int):
        self.owner = owner
        self.index = index
        self.rows: list[list[tuple[str, int, int]]] = []
        self.row: list[tuple[str, int, int]] | None = None
        self.cell: list[str] | None = None
        self.span = (1, 1)
        self.stray: list[str] = []


def _span(attrs: list[tuple[str, str | None]], name: str) -> int:
    for k, v in attrs:
        if k == name:
            try:
                n = int(str(v).strip())
            except (TypeError, ValueError):
                return 1
            return min(max(n, 1), MAX_SPAN)
    return 1


def build_grid(rows: list[list[tuple[str, int, int]]]) -> list[list[str]]:
    """(text, rowspan, colspan) 행 목록 → 병합을 펼친 직사각형 2차원 배열(규칙 6, 같은 값 반복)."""
    grid: list[dict[int, str]] = []
    pending: dict[int, tuple[str, int]] = {}
    for row in rows:
        line: dict[int, str] = {col: t for col, (t, _) in pending.items()}
        nxt = {col: (t, rem - 1) for col, (t, rem) in pending.items() if rem - 1 > 0}
        c = 0
        for text, rs, cs in row:
            while c in line:
                c += 1
            for k in range(cs):
                line[c + k] = text
                if rs > 1:
                    nxt[c + k] = (text, rs - 1)
            c += cs
        pending = nxt
        grid.append(line)
    width = max((max(line) + 1 for line in grid if line), default=0)
    return [[line.get(i, "") for i in range(width)] for line in grid]


class _DocParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.front = _SecB(0, 0, None)
        self.sections: list[_SecB] = []
        self.stack: list[_SecB] = []
        self.meta_depth = 0
        self.meta_tag: str | None = None
        self.doc_name: list[str] = []
        self.in_title = False
        self.title_buf: list[str] = []
        self.title_target: _SecB | None = None
        self.table: _TableB | None = None
        self.table_depth = 0

    # -- 현재 대상 --
    @property
    def cur(self) -> _SecB:
        return self.stack[-1] if self.stack else self.front

    # -- 태그 --
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if self.meta_depth:
            if tag in _META_TAGS:
                self.meta_depth += 1
            return
        if tag in _META_TAGS:
            self.meta_depth = 1
            self.meta_tag = tag
            return
        if tag == "correction" and not self.stack:
            self._close_table_forced()
            self._end_title()
            self.cur.flush()
            sec = _SecB(0, 0, None)
            self.sections.append(sec)
            self.stack.append(sec)
            return
        m = _SECTION_RE.match(tag)
        if m:
            self._close_table_forced()
            self._end_title()
            n = int(m.group(1))
            self.cur.flush()
            while self.stack and (self.stack[-1].tagnum >= n or self.stack[-1].tagnum == 0):
                self.stack.pop()
            parent = self.stack[-1] if self.stack else None
            sec = _SecB(n, n, parent)
            self.sections.append(sec)
            self.stack.append(sec)
            return
        if self.table is not None:
            self._table_start(tag, attrs)
            return
        if tag == "title" and self.cur.title is None and self.stack:
            self.cur.flush()
            self.in_title = True
            self.title_buf = []
            self.title_target = self.cur
            return
        if tag == "table":
            self.cur.flush()
            sec = self.cur
            self.table = _TableB(sec, len(sec.tables))
            self.table_depth = 1
            sec.tables.append([])
            sec.lines.append(f"[TABLE:{self.table.index}]")
            return
        if tag in _INLINE_TAGS:
            return
        self._block_break()

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if self.meta_depth:
            if tag in _META_TAGS:
                self.meta_depth -= 1
                if self.meta_depth == 0:
                    self.meta_tag = None
            return
        if tag == "correction" and any(x.tagnum == 0 for x in self.stack):
            self._close_table_forced()
            self._end_title()
            self.cur.flush()
            while self.stack:
                if self.stack.pop().tagnum == 0:
                    break
            return
        m = _SECTION_RE.match(tag)
        if m:
            self._close_table_forced()
            self._end_title()
            n = int(m.group(1))
            self.cur.flush()
            while self.stack and self.stack[-1].tagnum >= n:
                self.stack.pop()
            return
        if self.table is not None:
            self._table_end(tag)
            return
        if tag == "title" and self.in_title:
            self._end_title()
            return
        if tag in _INLINE_TAGS:
            return
        self._block_break()

    def handle_data(self, data: str) -> None:
        if self.meta_depth:
            if self.meta_tag == "document-name":
                self.doc_name.append(data)
            return
        if self.in_title:
            self.title_buf.append(data)
            return
        if self.table is not None:
            t = self.table
            if t.cell is not None:
                t.cell.append(data)
            elif data.strip():
                t.stray.append(data)
            return
        self.cur.line.append(data)

    def unknown_decl(self, data: str) -> None:
        if data.startswith("CDATA["):
            self.handle_data(data[6:])

    # -- 보조 --
    def _block_break(self) -> None:
        if self.in_title:
            self.title_buf.append(" ")
        else:
            self.cur.flush()

    def _end_title(self) -> None:
        if self.in_title and self.title_target is not None:
            self.title_target.title = _norm(_TAG_RE.sub(" ", "".join(self.title_buf)))
        self.in_title = False
        self.title_buf = []
        self.title_target = None

    def _table_start(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = self.table
        assert t is not None
        if tag == "table":
            self.table_depth += 1
            if t.cell is not None:
                t.cell.append(" ")
            return
        if self.table_depth > 1:  # 중첩 표: 바깥 셀 텍스트로
            if t.cell is not None and tag not in _INLINE_TAGS:
                t.cell.append(" ")
            return
        if tag == "tr":
            self._end_row()
            t.row = []
        elif tag in _CELL_TAGS:
            self._end_cell()
            if t.row is None:
                t.row = []
            t.cell = []
            t.span = (_span(attrs, "rowspan"), _span(attrs, "colspan"))
        elif t.cell is not None and tag not in _INLINE_TAGS:
            t.cell.append(" ")

    def _table_end(self, tag: str) -> None:
        t = self.table
        assert t is not None
        if tag == "table":
            self.table_depth -= 1
            if self.table_depth == 0:
                self._finish_table()
            elif t.cell is not None:
                t.cell.append(" ")
            return
        if self.table_depth > 1:
            if t.cell is not None and tag not in _INLINE_TAGS:
                t.cell.append(" ")
            return
        if tag in _CELL_TAGS:
            self._end_cell()
        elif tag == "tr":
            self._end_row()
        elif t.cell is not None and tag not in _INLINE_TAGS:
            t.cell.append(" ")

    def _end_cell(self) -> None:
        t = self.table
        if t is None or t.cell is None:
            return
        if t.row is None:
            t.row = []
        rs, cs = t.span
        t.row.append((_norm("".join(t.cell)), rs, cs))
        t.cell = None

    def _end_row(self) -> None:
        t = self.table
        if t is None:
            return
        self._end_cell()
        if t.row is not None:
            t.rows.append(t.row)
            t.row = None

    def _finish_table(self) -> None:
        t = self.table
        assert t is not None
        self._end_row()
        t.owner.tables[t.index] = build_grid(t.rows)
        stray = _norm("".join(t.stray))
        if stray:
            t.owner.lines.append(stray)
        self.table = None
        self.table_depth = 0

    def _close_table_forced(self) -> None:
        if self.table is not None:
            self.table_depth = 1
            self._finish_table()

    def finish(self) -> None:
        self.close()
        self._close_table_forced()
        self._end_title()
        self.front.flush()
        for s in self.sections:
            s.flush()


# ---------------------------------------------------------------------------
# section_id
# ---------------------------------------------------------------------------
_ROMAN_FW = {chr(0x2160 + i): r for i, r in enumerate(
    ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"])}
_ROMAN_FW.update({chr(0x2170 + i): r for i, r in enumerate(
    ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"])})
_CIRCLED = {chr(0x2460 + i): str(i + 1) for i in range(20)}
_TOKEN_RES = (
    re.compile(r"^([IVXL]+)\s*[.．]"),
    re.compile(r"^(\d+)\s*[.．)]"),
    re.compile(r"^\(\s*(\d+)\s*\)"),
    re.compile(r"^([가나다라마바사아자차카타파하])\s*[.．)]"),
    re.compile(r"^\(\s*([가나다라마바사아자차카타파하])\s*\)"),
)


def title_token(title: str) -> str | None:
    """제목 앞 번호 토큰(규칙 5). 없으면 None."""
    t = title.strip()
    if not t:
        return None
    if t[0] in _ROMAN_FW:
        t = _ROMAN_FW[t[0]] + t[1:]
    if t[0] in _CIRCLED:
        return _CIRCLED[t[0]]
    for rx in _TOKEN_RES:
        m = rx.match(t)
        if m:
            return m.group(1)
    return None


def _assign_ids(secs: list[_SecB]) -> list[str]:
    ids: dict[int, str] = {}
    used: set[str] = {COVER_ID, FALLBACK_ID}
    child_count: dict[int, int] = {}
    out: list[str] = []
    for s in secs:
        if s.tagnum == 0:  # CORRECTION(정정신고) 앞부분 — 순번에 넣지 않음
            base = CORRECTION_ID
        else:
            pkey = id(s.parent) if s.parent is not None else 0
            child_count[pkey] = child_count.get(pkey, 0) + 1
            tok = title_token(s.title or "") or str(child_count[pkey])
            base = f"{ids[id(s.parent)]}.{tok}" if s.parent is not None else tok
        sid, k = base, 1
        while sid in used:
            k += 1
            sid = f"{base}_{k}"
        used.add(sid)
        ids[id(s)] = sid
        out.append(sid)
    return out


# ---------------------------------------------------------------------------
# 조립
# ---------------------------------------------------------------------------
def _make_doc(rcept_no: str, report_nm: str, raw: list[tuple[str, str, int, str, list[list[list[str]]]]]) -> ParsedDoc:
    sections: list[Section] = []
    offset = 0
    for i, (sid, title, level, text, tables) in enumerate(raw):
        if i:
            offset += 2
        sections.append(Section(section_id=sid, title=title, level=level, text=text, tables=tables, char_offset=offset))
        offset += len(_block(title, text))
    doc = ParsedDoc(rcept_no=rcept_no, report_nm=report_nm, sections=sections, plain_text_sha1="")
    doc.plain_text_sha1 = _sha1(plain_text(doc))
    return doc


def _fallback(rcept_no: str, reason: str, report_nm: str = "", text: str = "",
              tables: list[list[list[str]]] | None = None) -> ParsedDoc:
    logger.warning("parse_document fallback: rcept_no=%s reason=%s", rcept_no, reason)
    return _make_doc(rcept_no, report_nm, [(FALLBACK_ID, "", 0, text, tables or [])])


def _strip_text(body: str) -> str:
    lines = (_norm(html.unescape(x)) for x in _TAG_RE.sub("\n", body).split("\n"))
    return "\n".join(x for x in lines if x)


def parse_document(raw_zip: bytes, rcept_no: str) -> ParsedDoc:
    """원문 ZIP → `ParsedDoc`(모듈 docstring 규칙 1~9). 예외를 올리지 않고 폴백한다."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
            zi = select_body(zf, rcept_no)
            if not zi.ok or zi.body_name is None:
                return _fallback(rcept_no, "no_body")
            data = zf.read(zi.body_name)
    except (zipfile.BadZipFile, OSError, ValueError, EOFError, RuntimeError, NotImplementedError):
        return _fallback(rcept_no, "bad_zip")
    except Exception:  # zlib.error 등 압축 해제 오류
        return _fallback(rcept_no, "bad_zip")

    body = decode_body(data)
    p = _DocParser()
    try:
        p.feed(body)
        p.finish()
    except Exception as exc:  # 해석기 예외 → 태그 제거 평문 1섹션
        logger.debug("parser exception type=%s", type(exc).__name__)
        return _fallback(rcept_no, "parse_error", "", _strip_text(body))
    report_nm = _norm("".join(p.doc_name))

    if not p.sections:
        return _fallback(rcept_no, "no_sections", report_nm, "\n".join(p.front.lines), p.front.tables)

    raw: list[tuple[str, str, int, str, list[list[list[str]]]]] = []
    if p.front.lines or p.front.tables:
        raw.append((COVER_ID, "표지", 0, "\n".join(p.front.lines), p.front.tables))
    for sid, s in zip(_assign_ids(p.sections), p.sections):
        raw.append((sid, s.title or "", s.level, "\n".join(s.lines), s.tables))
    return _make_doc(rcept_no, report_nm, raw)


def is_fallback(doc: ParsedDoc) -> bool:
    return len(doc.sections) == 1 and doc.sections[0].section_id == FALLBACK_ID


# ---------------------------------------------------------------------------
# 저장
# ---------------------------------------------------------------------------
def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def save_parsed(doc: ParsedDoc, out_dir: Path) -> Path:
    """`{out_dir}/{rcept_no}.json` = `doc.model_dump_json()` UTF-8. 같은 입력이면 바이트 동일."""
    if not re.fullmatch(r"[0-9A-Za-z_-]+", doc.rcept_no):
        raise ValueError("rcept_no has unexpected characters")
    path = Path(out_dir) / f"{doc.rcept_no}.json"
    _atomic_write(path, doc.model_dump_json().encode("utf-8"))
    return path


def doc_stats(doc: ParsedDoc, raw_zip: bytes, seconds: float | None = None) -> dict[str, Any]:
    """R11 실측 통계 한 줄."""
    zi = inspect_zip(raw_zip, doc.rcept_no)
    levels: dict[str, int] = {}
    for s in doc.sections:
        levels[str(s.level)] = levels.get(str(s.level), 0) + 1
    tables = [t for s in doc.sections for t in s.tables]
    return {
        "rcept_no": doc.rcept_no,
        "report_nm": doc.report_nm,
        "zip_size": len(raw_zip),
        "zip_members": zi.member_count,
        "body_name": zi.body_name,
        "body_size": zi.body_size,
        "attachments": len(zi.attachment_names),
        "plain_chars": len(plain_text(doc)),
        "table_cell_chars": sum(len(c) for t in tables for r in t for c in r),
        "sections_by_level": dict(sorted(levels.items())),
        "tables": len(tables),
        "fallback": is_fallback(doc),
        "parse_seconds": None if seconds is None else round(seconds, 3),
    }


# ---------------------------------------------------------------------------
# 표본 수집 CLI (R8 — DART 호출은 사용자 승인 뒤에만 실행)
# ---------------------------------------------------------------------------
def load_plan(path: Path) -> dict[str, Any]:
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    samples = plan.get("samples")
    if not isinstance(samples, list) or not samples:
        raise ValueError("sample plan has no samples")
    for s in samples:
        if not re.fullmatch(r"\d{8}", str(s.get("corp_code", ""))) or not isinstance(s.get("fiscal_year"), int):
            raise ValueError("each sample needs corp_code(8 digits) and fiscal_year(int)")
    return plan


def plan_list_window(plan: dict[str, Any], corp_code: str) -> tuple[date, date]:
    """회사별 list.json 기간: 계획 파일 `list_bgn_de`·`list_end_de`(YYYY-MM-DD)가 있으면 그것,
    없으면 (그 회사 최소 사업연도+1)년 1월 1일 ~ (최대 사업연도+1)년 12월 31일."""
    fys = [int(s["fiscal_year"]) for s in plan["samples"] if s["corp_code"] == corp_code]
    bgn = date.fromisoformat(plan["list_bgn_de"]) if plan.get("list_bgn_de") else date(min(fys) + 1, 1, 1)
    end = date.fromisoformat(plan["list_end_de"]) if plan.get("list_end_de") else date(max(fys) + 1, 12, 31)
    return bgn, end


def plan_calls(plan: dict[str, Any], cache_dir: Path) -> dict[str, Any]:
    """네트워크 없이 캐시만 보고 예상 호출 수(하한·상한)를 센다. 목록 응답이 캐시에 없으면 쪽수를 1로 가정."""
    from kgraph.ingest.dart.filings import LIST_ENDPOINT, PAGE_COUNT

    pblntf_ty = plan.get("pblntf_ty", "A")
    corps = list(dict.fromkeys(s["corp_code"] for s in plan["samples"]))
    list_calls = 0
    for cc in corps:
        bgn, end = plan_list_window(plan, cc)
        params = {"bgn_de": bgn.strftime("%Y%m%d"), "end_de": end.strftime("%Y%m%d"), "page_count": str(PAGE_COUNT),
                  "corp_code": cc, "pblntf_ty": pblntf_ty, "page_no": "1"}
        if not cache_path(cache_dir, LIST_ENDPOINT, params, ".json").exists():
            list_calls += 1
    doc_calls = len(plan["samples"])  # 접수번호를 모르면 캐시 여부를 미리 알 수 없음 → 상한으로 셈
    return {"companies": len(corps), "list_calls_min": list_calls, "document_calls_max": doc_calls,
            "expected_total": list_calls + doc_calls}


def run_sample(plan: dict[str, Any], client: Any, docs_dir: Path, log_path: Path) -> dict[str, Any]:
    """표본 계획 실행(R8 순서). 각 단계 호출 수 = client.usage_today() 차이(다른 작업 동시 실행 금지 전제)."""
    from kgraph.ingest.dart.errors import DartApiError, DartRateLimitError
    from kgraph.ingest.dart.filings import list_filings, pick_annual_report

    pblntf_ty = plan.get("pblntf_ty", "A")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    u0 = client.usage_today()
    results: list[dict[str, Any]] = []

    def log(rec: dict[str, Any]) -> None:
        rec = {"ts": datetime.now(timezone.utc).isoformat(), **rec}
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    log({"event": "start", "usage_before": u0, "daily_limit": client.daily_limit, "samples": len(plan["samples"])})
    filings_by_corp: dict[str, list] = {}
    stopped = None
    for s in plan["samples"]:
        cc, fy = s["corp_code"], int(s["fiscal_year"])
        rec: dict[str, Any] = {"corp_code": cc, "corp_name": s.get("corp_name"), "fiscal_year": fy}
        try:
            if cc not in filings_by_corp:
                bgn, end = plan_list_window(plan, cc)
                before = client.usage_today()
                filings_by_corp[cc] = list_filings(client, cc, bgn, end, pblntf_ty)
                log({"event": "list", "corp_code": cc, "bgn_de": bgn.isoformat(), "end_de": end.isoformat(),
                     "count": len(filings_by_corp[cc]), "calls": client.usage_today() - before})
            pick = pick_annual_report(filings_by_corp[cc], fy)
            if pick is None:
                rec["status"] = "no_annual_report"
                log({"event": "pick", **rec})
                results.append(rec)
                continue
            rec.update(rcept_no=pick.rcept_no, report_nm=pick.report_nm, rcept_dt=pick.rcept_dt.isoformat())
            before = client.usage_today()
            raw = fetch_document(client, pick.rcept_no)
            log({"event": "document", "rcept_no": pick.rcept_no, "size": len(raw),
                 "calls": client.usage_today() - before})
            t0 = time.perf_counter()
            doc = parse_document(raw, pick.rcept_no)
            dt = time.perf_counter() - t0
            save_parsed(doc, docs_dir)
            rec.update(status="fallback" if is_fallback(doc) else "ok", stats=doc_stats(doc, raw, dt))
            log({"event": "parsed", "rcept_no": pick.rcept_no, "status": rec["status"]})
        except DartRateLimitError as exc:
            rec["status"] = "rate_limit"
            rec["error"] = type(exc).__name__
            stopped = "rate_limit"
        except DartApiError as exc:
            rec["status"] = "api_error"
            rec["error"] = f"{type(exc).__name__} status={getattr(exc, 'status', None)}"
        results.append(rec)
        if stopped:
            break
    u1 = client.usage_today()
    summary = {"event": "end", "usage_before": u0, "usage_after": u1, "network_calls": u1 - u0,
               "ok": sum(r.get("status") == "ok" for r in results), "stopped": stopped}
    log(summary)
    return {"summary": summary, "results": results}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="F-05 사업보고서 원문 표본 수집·파싱 (T-70)")
    ap.add_argument("--sample", type=Path, help="표본 계획 JSON (data/work/t70/sample_plan.json)")
    ap.add_argument("--daily-cap", type=int, help="DartClient daily_limit 절대값 = min(18000, u + 60)")
    ap.add_argument("--out-dir", type=Path, help="로그·통계 폴더 (기본 {data_dir}/work/t70)")
    ap.add_argument("--docs-dir", type=Path, help="ParsedDoc 저장 폴더 (기본 {data_dir}/normalized/docs)")
    ap.add_argument("--dry-run", action="store_true", help="네트워크 없이 캐시만 보고 예상 호출 수 출력")
    ap.add_argument("--parse-zip", type=Path, help="(오프라인) ZIP 하나를 파싱해 통계만 출력")
    ap.add_argument("--rcept-no", help="--parse-zip 과 함께 쓰는 접수번호")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    if args.parse_zip:
        raw = args.parse_zip.read_bytes()
        rno = args.rcept_no or args.parse_zip.stem
        t0 = time.perf_counter()
        doc = parse_document(raw, rno)
        print(json.dumps(doc_stats(doc, raw, time.perf_counter() - t0), ensure_ascii=False))
        return 0
    if not args.sample:
        ap.error("--sample is required")

    from kgraph.common.config import get_settings

    settings = get_settings()
    data_dir = Path(settings.data_dir)
    cache_dir = data_dir / "raw" / "dart"
    out_dir = args.out_dir or data_dir / "work" / "t70"
    docs_dir = args.docs_dir or data_dir / "normalized" / "docs"
    plan = load_plan(args.sample)
    if args.dry_run:
        print(json.dumps(plan_calls(plan, cache_dir), ensure_ascii=False))
        return 0
    if args.daily_cap is None or args.daily_cap <= 0 or args.daily_cap > 18000:
        ap.error("--daily-cap (1..18000) is required for a DART run")

    from kgraph.ingest.dart.client import DartClient

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    with DartClient(settings, cache_dir, daily_limit=args.daily_cap) as client:
        res = run_sample(plan, client, docs_dir, out_dir / f"run_{stamp}.log")
    (out_dir / f"results_{stamp}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res["summary"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
