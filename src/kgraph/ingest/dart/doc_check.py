"""F-05 대목차 인식 검사 (T-71 R8, D-202 (2)).

`check_toc(raw_zip, doc)`: 파서(`parse_document`)와 독립적으로 원문 본문 XML에서 `<TITLE>` 문자열을 정규식으로 전수 검색해
로마 숫자 대목차 제목 목록(`I. 회사의 개요` … `XII. 상세표`)을 뽑고, 파싱 결과 `level == 1` 섹션 중 로마 숫자 제목과
제목·순서를 대조한다. `【…】` 대목차는 대조 대상이 아니고 개수만 기록한다. 폴백 문서는 `NA`.
네트워크·DART 호출 없음(원문 ZIP 바이트와 `ParsedDoc`만 입력).
"""
from __future__ import annotations

import html
import io
import re
import unicodedata
import zipfile
from dataclasses import asdict, dataclass, field

from kgraph.ingest.dart.document import ParsedDoc, decode_body, is_fallback, select_body

_TITLE_RE = re.compile(r"<TITLE\b[^>]*>(.*?)</TITLE\s*>", re.IGNORECASE | re.DOTALL)
_TAG_RE = re.compile(r"<[^>]*>")
_WS_RE = re.compile(r"\s+")
_ROMAN_RE = re.compile(r"^[IVXⅠ-Ⅻⅰ-ⅻ]+\s*[.．]\s*\S")
_SECTION_TAG_RE = re.compile(r"<SECTION-\d", re.IGNORECASE)


@dataclass
class TocCheck:
    status: str                      # MATCH / MISMATCH / NA
    expected: list[str] = field(default_factory=list)   # 원문 TITLE 로마 숫자 제목(순서)
    parsed: list[str] = field(default_factory=list)     # 파싱 level 1 로마 숫자 제목(순서)
    diffs: list[str] = field(default_factory=list)
    bracket_count: int = 0           # `【…】` 대목차 수(원문 TITLE 기준)
    fallback_reason: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def _clean(s: str) -> str:
    return _WS_RE.sub(" ", html.unescape(_TAG_RE.sub("", s))).strip()


def _key(title: str) -> str:
    """비교 키: NFKC(전각 로마 숫자 → ASCII) 후 모든 공백 제거."""
    return _WS_RE.sub("", unicodedata.normalize("NFKC", title))


def _is_roman(title: str) -> bool:
    return bool(_ROMAN_RE.match(unicodedata.normalize("NFKC", title.strip())))


def _read_body(raw_zip: bytes, rcept_no: str) -> tuple[str | None, str | None]:
    """(본문 문자열, 실패 원인). 본문 파일 고르기는 파서와 같은 규칙, 제목 추출은 독립 정규식."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
            zi = select_body(zf, rcept_no)
            if not zi.ok or zi.body_name is None:
                return None, "no_body"
            return decode_body(zf.read(zi.body_name)), None
    except Exception:
        return None, "bad_zip"


def fallback_reason(raw_zip: bytes, doc: ParsedDoc) -> str | None:
    """폴백이 아니면 None, 맞으면 원인 종류(bad_zip·no_body·no_sections·parse_error)."""
    if not is_fallback(doc):
        return None
    body, err = _read_body(raw_zip, doc.rcept_no)
    if body is None:
        return err
    if not _SECTION_TAG_RE.search(body):
        return "no_sections"
    return "parse_error"


def check_toc(raw_zip: bytes, doc: ParsedDoc) -> TocCheck:
    if is_fallback(doc):
        return TocCheck(status="NA", fallback_reason=fallback_reason(raw_zip, doc))
    body, err = _read_body(raw_zip, doc.rcept_no)
    if body is None:
        return TocCheck(status="MISMATCH", diffs=[f"body_unreadable:{err}"])
    titles = [_clean(m) for m in _TITLE_RE.findall(body)]
    expected = [t for t in titles if _is_roman(t)]
    bracket = sum(1 for t in titles if t.startswith("【"))
    parsed = [s.title for s in doc.sections if s.level == 1 and _is_roman(s.title)]
    diffs: list[str] = []
    if not expected:
        diffs.append("expected_none: no roman-numeral TITLE found in source")
    ek, pk = [_key(t) for t in expected], [_key(t) for t in parsed]
    if ek != pk:
        for t, k in zip(expected, ek):
            if k not in pk:
                diffs.append(f"missing_in_parsed: {t}")
        for t, k in zip(parsed, pk):
            if k not in ek:
                diffs.append(f"extra_in_parsed: {t}")
        if not diffs or sorted(ek) == sorted(pk):
            diffs.append("order_or_count_differs")
        elif len(ek) != len(pk):
            diffs.append(f"count_differs: expected {len(ek)} parsed {len(pk)}")
    status = "MATCH" if not diffs else "MISMATCH"
    return TocCheck(status=status, expected=expected, parsed=parsed, diffs=diffs, bracket_count=bracket)
