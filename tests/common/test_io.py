from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Entity, Relation


def _entities():
    return [Entity(entity_id="1", kind="ORG", name_ko="가온전자", aliases=["가온"]),
            Entity(entity_id="2", kind="PERSON", name_ko="김나래")]


def test_roundtrip_and_utf8(tmp_path):
    p = tmp_path / "sub" / "e.jsonl"
    assert write_jsonl(p, _entities()) == 2
    raw = p.read_bytes()
    assert "가온전자".encode("utf-8") in raw          # 이스케이프 없이 UTF-8
    assert b"\r\n" not in raw and raw.endswith(b"\n")
    assert list(read_jsonl(p, Entity)) == _entities()


def test_write_accepts_generator_and_empty(tmp_path):
    p = tmp_path / "e.jsonl"
    assert write_jsonl(p, (e for e in _entities())) == 2
    assert write_jsonl(p, []) == 0
    assert list(read_jsonl(p, Entity)) == []


def test_blank_lines_ignored(tmp_path):
    p = tmp_path / "e.jsonl"
    write_jsonl(p, _entities())
    p.write_text(p.read_text(encoding="utf-8") + "\n\n", encoding="utf-8")
    assert len(list(read_jsonl(p, Entity))) == 2


def test_read_is_lazy_iterator(tmp_path):
    p = tmp_path / "e.jsonl"
    write_jsonl(p, _entities())
    it = read_jsonl(p, Entity)
    assert iter(it) is it


def test_invalid_line_reports_location(tmp_path):
    p = tmp_path / "r.jsonl"
    p.write_text('{"relation_id":"r","rel_type":"HOLDS_SHARES","src_id":"a","dst_id":"b",'
                 '"basis_date":"2025-12-31","disclosed_at":"2026-01-01","method":"LLM",'
                 '"confidence":1,"evidence_ids":[]}\n', encoding="utf-8")
    with pytest.raises(ValidationError) as ei:
        list(read_jsonl(p, Relation))
    assert f"{p}:1" in "".join(getattr(ei.value, "__notes__", []))


def test_deterministic_output(tmp_path):
    a, b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    write_jsonl(a, _entities())
    write_jsonl(b, _entities())
    assert a.read_bytes() == b.read_bytes()


def test_no_tmp_file_left(tmp_path):
    write_jsonl(tmp_path / "e.jsonl", _entities())
    assert [x.name for x in tmp_path.iterdir()] == ["e.jsonl"]


def test_date_serialized_iso(tmp_path):
    r = Relation(relation_id="r", rel_type="HOLDS_SHARES", src_id="a", dst_id="b",
                 basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18),
                 method="STRUCTURED_API", confidence=1.0, evidence_ids=["e"])
    p = tmp_path / "r.jsonl"
    write_jsonl(p, [r])
    assert '"basis_date":"2025-12-31"' in p.read_text(encoding="utf-8")
    assert next(read_jsonl(p, Relation)) == r
