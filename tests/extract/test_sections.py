from hashlib import sha1
from pathlib import Path

import pytest
import yaml

from kgraph.extract.sections import (
    load_rules,
    measure_document,
    normalize_title,
    rebuild_section_chunks,
    select_chunks,
    serialize_table,
)
from kgraph.ingest.dart.document import ParsedDoc, plain_text


FIXTURES = Path(__file__).parents[1] / "fixtures" / "extract"


def load_doc(name="filing"):
    doc = ParsedDoc.model_validate_json((FIXTURES / f"{name}.json").read_bytes())
    doc.plain_text_sha1 = sha1(plain_text(doc).encode()).hexdigest()
    return doc


@pytest.mark.parametrize("title", [
    "Ⅱ. 매출 현황", "3. 매출 현황", "(3) 매출 현황", "③ 매출 현황", "가. 매출 현황",
])
def test_title_normalization(title):
    assert normalize_title(title) == "매출현황"


def test_chunks_are_selected_by_title_and_regenerated():
    doc = load_doc()
    chunks = select_chunks(doc)
    assert [chunk.section_id for chunk in chunks] == ["II.3", "II.4", "III.3", "X", "XI.2"]
    assert select_chunks(doc) == chunks
    for chunk in chunks:
        digest = sha1(chunk.text.encode("utf-8")).hexdigest()
        assert chunk.text_sha1 == digest
        assert chunk.chunk_id == f"{doc.rcept_no}_{chunk.section_id}_000_{digest[:8]}"
        assert rebuild_section_chunks(doc, chunk.section_id) == [chunk]
    assert rebuild_section_chunks(doc, "IX") == []
    # A correction can change the section ID, including the major-section token.
    doc.sections[1].section_id = "14"
    doc.sections[2].section_id = "14.3"
    assert select_chunks(doc)[0].text == chunks[0].text
    assert select_chunks(doc)[0].section_id == "14.3"


def test_note_selection_fallback_and_sections_without_blocks():
    doc = load_doc()
    note = rebuild_section_chunks(doc, "III.3")[0]
    assert "가상 보증 설명" in note.text and "버림" not in note.text
    assert note.target_rel_types == ["CREDIT_ENHANCEMENT", "GUARANTEES"]
    assert rebuild_section_chunks(doc, "III.5") == []

    # Preserve source offsets while changing only the first note title's keyword.
    doc.sections[5].title = doc.sections[5].title.replace("연결재무제표 주석", "재무제표 일반조항")
    assert "별도 주석" in rebuild_section_chunks(doc, "III.5")[0].text

    doc = load_doc()
    note = doc.sections[5]
    # Same-length replacement keeps downstream source offsets valid.
    note.text = note.text.replace("1.", "가)").replace("2.", "나)").replace("3.", "다)")
    assert measure_document(doc)["no_note_blocks"] == ["III.3"]


def test_parent_scope_and_duplicate_rule_union(monkeypatch):
    from kgraph.extract import sections

    doc = load_doc()
    rules = load_rules()
    rules.append(rules[0].model_copy(update={"name": "second", "target_rel_types": ["GUARANTEES"]}))
    monkeypatch.setattr(sections, "load_rules", lambda path=sections.CONFIG: rules)
    sales = rebuild_section_chunks(doc, "II.4")
    assert len(sales) == 1 and sales[0].target_rel_types == ["GUARANTEES", "SUPPLIES_TO"]
    doc.sections[1].title = "동일 길이 제목"
    assert rebuild_section_chunks(doc, "II.4") == []


def test_markdown_and_offsets_across_oversize_table():
    doc = load_doc()
    raw = doc.sections[2]
    table = serialize_table(raw.tables[0])
    assert table.splitlines()[:5] == [
        "|분류|값|", "|---|---|", "|중복|중복|", r"|A\|B||", "|" + "너" * 55 + "|끝|",
    ]
    chunks = rebuild_section_chunks(doc, raw.section_id, max_chars=22)
    assert [c.text for c in chunks] == ["가상 업체 설명\n[표제]", table, "다음 문장"]
    text = plain_text(doc)
    assert [text[c.char_start:c.char_end] for c in chunks] == [
        "가상 업체 설명\n[표제]", "[TABLE:0]", "다음 문장",
    ]


def test_fallback_does_not_select_document(caplog):
    doc = load_doc("fallback")
    assert select_chunks(doc) == []
    assert caplog.messages == [f"{doc.rcept_no} no_sections"]
    result = measure_document(doc)
    assert result["fallback"] and result["ratio"] is None


@pytest.mark.parametrize("relation", ["HOLDS_SHARES", "UNKNOWN_RELATION"])
def test_dictionary_rejects_unsupported_relation(tmp_path, relation):
    path = tmp_path / "rules.yaml"
    text = yaml.safe_dump([{"name": "bad", "level": 1, "include": ["A"], "target_rel_types": [relation]}])
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        load_rules(path)

