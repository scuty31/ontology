"""T-70 QA 보강: 빈/잘못된 입력 경계 (qa-tester)."""
import io
import json
import logging
import zipfile

from kgraph.ingest.dart.document import parse_document, plain_text
import hashlib


def _zip(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for k, v in files.items():
            zf.writestr(k, v)
    return buf.getvalue()


def test_empty_bytes_falls_back_without_exception(caplog):
    with caplog.at_level(logging.WARNING):
        d = parse_document(b"", "20240101000001")
    assert len(d.sections) == 1 and d.rcept_no == "20240101000001"
    assert d.plain_text_sha1 == hashlib.sha1(plain_text(d).encode("utf-8")).hexdigest()
    assert any("20240101000001" in r.getMessage() for r in caplog.records)


def test_empty_body_file_falls_back():
    d = parse_document(_zip({"20240101000002.xml": b""}), "20240101000002")
    assert len(d.sections) == 1


def test_binary_garbage_body_no_exception_and_deterministic():
    z = _zip({"20240101000003.xml": bytes(range(256)) * 20})
    a, b = parse_document(z, "20240101000003"), parse_document(z, "20240101000003")
    assert a.model_dump_json() == b.model_dump_json()
    json.loads(a.model_dump_json())


def test_only_attachment_member_is_not_crash():
    z = _zip({"20240101000004_00760.xml": b"<DOCUMENT><BODY><SECTION-1><TITLE>I. A</TITLE>x</SECTION-1></BODY></DOCUMENT>"})
    d = parse_document(z, "20240101000004")
    assert len(d.sections) >= 1
