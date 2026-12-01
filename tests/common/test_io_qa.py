"""QA(T-04): io.py 경계값."""
from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Entity, Relation


def _e(i, name="가온"):
    return Entity(entity_id=str(i), kind="ORG", name_ko=name)


def test_empty_write_and_read(tmp_path):
    p = tmp_path / "a" / "b" / "e.jsonl"
    assert write_jsonl(p, []) == 0
    assert p.exists() and p.read_bytes() == b""
    assert list(read_jsonl(p, Entity)) == []
    assert not list(p.parent.glob("*.tmp"))


def test_generator_input_korean_and_lf(tmp_path):
    p = tmp_path / "e.jsonl"
    assert write_jsonl(p, (_e(i, "한글") for i in range(3))) == 3
    raw = p.read_bytes()
    assert b"\r" not in raw and raw.endswith(b"\n") and "한글".encode("utf-8") in raw  # ensure_ascii 아님
    assert [e.entity_id for e in read_jsonl(p, Entity)] == ["0", "1", "2"]


def test_overwrite_replaces_content(tmp_path):
    p = tmp_path / "e.jsonl"
    write_jsonl(p, [_e(1), _e(2)])
    write_jsonl(p, [_e(3)])
    assert [e.entity_id for e in read_jsonl(p, Entity)] == ["3"]


def test_failure_mid_write_keeps_old_file(tmp_path):
    p = tmp_path / "e.jsonl"
    write_jsonl(p, [_e(1)])

    def gen():
        yield _e(2)
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        write_jsonl(p, gen())
    assert [e.entity_id for e in read_jsonl(p, Entity)] == ["1"]


def test_blank_lines_ignored_and_bad_line_reports_location(tmp_path):
    p = tmp_path / "e.jsonl"
    p.write_text(_e(1).model_dump_json() + "\n\n   \n" + '{"entity_id": 1}\n', encoding="utf-8")
    it = read_jsonl(p, Entity)
    assert next(it).entity_id == "1"
    with pytest.raises(ValidationError) as ei:
        next(it)
    assert any(":4" in n for n in getattr(ei.value, "__notes__", []))


def test_invalid_json_line_raises(tmp_path):
    p = tmp_path / "e.jsonl"
    p.write_text("{not json}\n", encoding="utf-8")
    with pytest.raises(ValidationError):
        list(read_jsonl(p, Entity))


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        list(read_jsonl(tmp_path / "nope.jsonl", Entity))


def test_relation_with_empty_evidence_line_rejected_on_read(tmp_path):
    p = tmp_path / "r.jsonl"
    p.write_text('{"relation_id":"r","rel_type":"HOLDS_SHARES","src_id":"a","dst_id":"b","props":{},'
                 '"basis_date":"2025-12-31","disclosed_at":"2026-03-18","valid_to":null,'
                 '"method":"RULE","confidence":1.0,"evidence_ids":[]}\n', encoding="utf-8")
    with pytest.raises(ValidationError):
        list(read_jsonl(p, Relation))


def test_dates_roundtrip_iso(tmp_path):
    r = Relation(relation_id="r", rel_type="HOLDS_SHARES", src_id="a", dst_id="b",
                 basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18),
                 method="RULE", confidence=0.5, evidence_ids=["ev:1"])
    p = tmp_path / "r.jsonl"
    write_jsonl(p, [r])
    assert '"2025-12-31"' in p.read_text(encoding="utf-8")
    assert list(read_jsonl(p, Relation)) == [r]
