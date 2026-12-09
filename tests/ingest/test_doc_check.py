"""T-71 R8 대목차 인식 검사(`check_toc`) 단위 테스트 — 네트워크 없음."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

from kgraph.ingest.dart.doc_check import check_toc, fallback_reason
from kgraph.ingest.dart.document import ParsedDoc, parse_document

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "dart" / "document"
RNO = "20990315000001"


def make_zip(members: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in members:
            z.writestr(zipfile.ZipInfo(name, date_time=(2024, 3, 15, 9, 0, 0)), data)
    return buf.getvalue()


def sample() -> tuple[bytes, ParsedDoc]:
    raw = make_zip([(f"{RNO}.xml", (FIX / f"{RNO}.xml").read_bytes())])
    return raw, parse_document(raw, RNO)


def test_u5_match():
    raw, doc = sample()
    tc = check_toc(raw, doc)
    assert tc.status == "MATCH" and tc.diffs == []
    assert tc.expected == tc.parsed and len(tc.expected) >= 2 and tc.expected[0].startswith("I.")


def test_u5_mismatch_when_parsed_loses_section():
    raw, doc = sample()
    doc2 = doc.model_copy(update={"sections": [s for s in doc.sections if not s.title.startswith("II.")]})
    tc = check_toc(raw, doc2)
    assert tc.status == "MISMATCH"
    assert any(d.startswith("missing_in_parsed: II.") for d in tc.diffs)


def test_u5_mismatch_on_order_change():
    raw, doc = sample()
    secs = list(doc.sections)
    i = [k for k, s in enumerate(secs) if s.level == 1 and s.title.startswith("I.")][0]
    j = [k for k, s in enumerate(secs) if s.level == 1 and s.title.startswith("II.")][0]
    secs[i], secs[j] = secs[j], secs[i]
    tc = check_toc(raw, doc.model_copy(update={"sections": secs}))
    assert tc.status == "MISMATCH" and "order_or_count_differs" in tc.diffs


def test_u5_fallback_is_na_with_reason():
    raw = (FIX / "broken.zip").read_bytes()
    doc = parse_document(raw, RNO)
    tc = check_toc(raw, doc)
    assert tc.status == "NA" and tc.fallback_reason == "bad_zip"

    ns = make_zip([(f"{RNO}.xml", (FIX / "no_sections.xml").read_bytes())])
    d2 = parse_document(ns, RNO)
    assert check_toc(ns, d2).fallback_reason == "no_sections"
    assert fallback_reason(*sample()) is None


def test_u5_bracket_toc_counted_not_compared():
    body = ("<DOCUMENT><BODY>"
            "<SECTION-1><TITLE>【 대표이사 등의 확인 】</TITLE><P>x</P></SECTION-1>"
            "<SECTION-1><TITLE>I. 회사의 개요</TITLE><P>y</P></SECTION-1>"
            "<SECTION-1><TITLE>Ⅱ. 사업의 내용</TITLE><P>z</P></SECTION-1>"
            "</BODY></DOCUMENT>").encode("utf-8")
    raw = make_zip([(f"{RNO}.xml", body)])
    tc = check_toc(raw, parse_document(raw, RNO))
    assert tc.status == "MATCH" and tc.bracket_count == 1 and len(tc.expected) == 2


def test_u5_no_roman_toc_is_mismatch():
    body = b"<DOCUMENT><BODY><SECTION-1><TITLE>1. foo</TITLE><P>y</P></SECTION-1></BODY></DOCUMENT>"
    raw = make_zip([(f"{RNO}.xml", body)])
    tc = check_toc(raw, parse_document(raw, RNO))
    assert tc.status == "MISMATCH" and tc.diffs[0].startswith("expected_none")
