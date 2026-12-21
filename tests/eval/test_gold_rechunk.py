import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from eval.extraction import gold_rechunk, gold_tools


FIX = Path(__file__).resolve().parents[1] / "fixtures/extraction_gold/gold"


@pytest.fixture
def records():
    doc, = gold_tools.read_index(FIX)
    rel, = gold_tools.read_relations(FIX, doc.rcept_no)
    return doc, rel


def test_rechunk_first_same_section_and_null(records):
    _, rel = records
    chunks = [SimpleNamespace(section_id=section, chunk_id=cid, text=rel.evidence_text)
              for section, cid in [("other", "wrong"), (rel.section_id, "first"), (rel.section_id, "second")]]
    assert list(gold_rechunk.rechunk([rel], chunks)) == [rel.model_copy(update={"chunk_id": "first"})]
    assert list(gold_rechunk.rechunk([rel], chunks[:1])) == [rel.model_copy(update={"chunk_id": None})]


def test_merge_model_fields_and_index_ignored(tmp_path, records):
    doc, rel = records
    new = rel.model_copy(update={"gold_id": rel.gold_id[:-3] + "999", "object_name": "different"})
    raw = new.model_dump(mode="json") | {"stage1b_change_type": "test", "amount_blank_reason": "test",
                                        "stage3b_change_type": "test", "review_note": "test", "decision": "O"}
    (tmp_path / "index.jsonl").write_text("ignored", encoding="utf-8")
    (tmp_path / f"{doc.rcept_no}.jsonl").write_text(json.dumps(raw), encoding="utf-8")
    assert gold_rechunk.merge_supplements([doc], [rel], [tmp_path]) == [new.model_copy(update={
        "review_note": None, "decision": None, "reviewer": None, "reviewed_at": None})]


@pytest.mark.parametrize("collision", ["gold_id", "relationship"])
def test_merge_rejects_collisions(tmp_path, records, collision):
    doc, rel = records
    new = rel if collision == "gold_id" else rel.model_copy(update={"gold_id": rel.gold_id[:-3] + "999"})
    (tmp_path / f"{doc.rcept_no}.jsonl").write_text(new.model_dump_json(), encoding="utf-8")
    with pytest.raises(ValueError, match=f"duplicate {collision}"):
        gold_rechunk.merge_supplements([doc], [rel], [tmp_path])


def test_transform_repeated_bytes(tmp_path, records):
    doc, rel = records
    gold_tools.write_gold(tmp_path, [doc], [rel])
    source = tmp_path / f"{doc.rcept_no}.json"
    source.write_bytes((FIX.parent / "parsed.json").read_bytes())
    gold_rechunk.transform(tmp_path, tmp_path)
    first = {p.name: p.read_bytes() for p in tmp_path.glob("*.jsonl")}
    gold_rechunk.transform(tmp_path, tmp_path)
    assert {p.name: p.read_bytes() for p in tmp_path.glob("*.jsonl")} == first
