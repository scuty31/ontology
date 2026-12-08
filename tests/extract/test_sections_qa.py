import pytest

from kgraph.extract.sections import load_rules, rebuild_section_chunks, select_chunks, serialize_table
from kgraph.ingest.dart.document import ParsedDoc
from hashlib import sha1
from pathlib import Path

from kgraph.ingest.dart.document import plain_text


def load_doc(name="filing"):
    doc = ParsedDoc.model_validate_json((Path(__file__).parents[1] / "fixtures" / "extract" / f"{name}.json").read_bytes())
    doc.plain_text_sha1 = sha1(plain_text(doc).encode()).hexdigest()
    return doc


def test_default_rules_follow_canvas():
    rules = {r.name: r for r in load_rules()}
    assert not rules["affiliates"].enabled
    assert rules["affiliates"].target_rel_types == ["MEMBER_OF_GROUP"]
    assert all("HOLDS_SHARES" not in r.target_rel_types for r in rules.values())
    assert rules["major_shareholder_transactions"].level == 1


@pytest.mark.parametrize("bad", [0, -5])
def test_invalid_max_chars_rejected(bad):
    with pytest.raises(ValueError):
        select_chunks(load_doc(), max_chars=bad)


def test_ragged_and_empty_tables():
    assert serialize_table([]) == ""
    assert serialize_table([["a"], ["b", "c"]]).splitlines() == ["|a||", "|---|---|", "|b|c|"]


def test_small_max_chars_never_cuts_table_and_is_deterministic():
    doc = load_doc()
    first = select_chunks(doc, max_chars=10)
    assert first == select_chunks(doc, max_chars=10)
    assert all(c.text.strip() for c in first)
    for c in first:
        assert c.chunk_id.replace("_", "").replace(".", "").replace("-", "").isalnum()
    for c in first:
        rows = [ln for ln in c.text.split("\n") if ln.startswith("|")]
        if rows:  # a table row never appears without its header and separator
            assert rows[0].startswith("|") and rows[1].startswith("|---") or len(rows) == 1
