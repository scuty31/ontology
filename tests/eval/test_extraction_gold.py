import csv
import io
import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from eval.extraction import gold_tools as gold
from kgraph.extract.sections import select_chunks
from kgraph.ingest.dart.document import ParsedDoc

FIX = Path(__file__).resolve().parents[1] / "fixtures/extraction_gold"
RECEIPT = "20260331000001"
TODAY = date(2026, 12, 9)


@pytest.fixture
def sample(tmp_path):
    doc, = gold.read_index(FIX / "gold")
    rel, = gold.read_relations(FIX / "gold", RECEIPT)
    root = tmp_path / "gold"
    gold.write_gold(root, [doc], [rel])
    return root, doc, rel


def snapshot(root):
    return {path.name: path.read_bytes() for path in root.glob("*.jsonl")}


def cells(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))


def write_cells(path, rows, encoding="utf-8-sig"):
    with path.open("w", encoding=encoding, newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=gold.COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def test_layout_empty_document_and_filters(sample):
    root, doc, rel = sample
    second = doc.model_copy(update={"doc_key": "D02", "rcept_no": "20260331000002"})
    rel = rel.model_copy(update={"evidence_text": "가상\u2028공시"})
    gold.write_gold(root, [second, doc], [rel])
    original = snapshot(root)
    gold.write_gold(root, [doc, second], [rel])
    assert snapshot(root) == original
    assert gold.read_relations(root, rel.rcept_no) == [rel]
    assert original[f"{second.rcept_no}.jsonl"] == b""
    assert gold.load_gold(root, require_reviewed=False) == ([doc, second], [])
    with pytest.raises(ValueError, match="UNREVIEWED"):
        gold.load_gold(root, require_reviewed=True)


@pytest.mark.parametrize(("field", "value"), [
    ("ratio_pct", 101), ("is_anonymous", "true"), ("amount", "12"),
    ("amount_unit_raw", ""), ("enhancement_type", "기타"),
    ("rel_type", "HOLDS_SHARES"), ("start_date", "2025-02-30"),
    ("corp_code", 123456), ("unexpected", 1),
])
def test_model_validation_shared_and_gold_specific(sample, field, value):
    with pytest.raises(ValidationError):
        gold.GoldRelation.model_validate(sample[2].model_dump() | {field: value})


def test_validate_collects_format_orphan_duplicates_and_warning(sample):
    root, _, rel = sample
    path = root / f"{RECEIPT}.jsonl"
    with path.open("a", encoding="utf-8") as stream:
        stream.write(rel.model_dump_json() + "\n")
        stream.write(json.dumps(rel.model_dump(mode="json") | {"corp_code": 123456}) + "\n")
        stream.write("broken JSON\n")
        stream.write(rel.model_copy(update={"corp_code": "00000001"}).model_dump_json() + "\n")
    (root / "20260101000000.jsonl").touch()
    (root / "other.txt").touch()
    issues = gold.validate_gold(root).issues
    assert {"KEY_FORMAT", "JSON_ERROR", "DOCUMENT_MISMATCH", "DUPLICATE_GOLD_ID",
            "ORPHAN_RELATIONS", "DUPLICATE", "UNEXPECTED_FILE"} <= {issue.code for issue in issues}
    assert next(issue for issue in issues if issue.code == "KEY_FORMAT").line == 3


def test_source_match_selected_and_nonselected_section(sample, tmp_path):
    root, doc, rel = sample
    source = tmp_path / "source"
    source.mkdir()
    text = (FIX / "parsed.json").read_text(encoding="utf-8")
    (source / f"{RECEIPT}.json").write_text(text, encoding="utf-8")
    (source / "ignored.json").write_text("invalid JSON", encoding="utf-8")
    allowed = tmp_path / "receipts.txt"
    allowed.write_text(RECEIPT, encoding="utf-8")
    chunk = select_chunks(ParsedDoc.model_validate_json(text))[0]
    selected = rel.model_copy(update={"chunk_id": chunk.chunk_id, "evidence_text": "공시\n본문 발췌"})
    table = rel.model_copy(update={"gold_id": f"G-{RECEIPT}-002", "evidence_text": "|가상 공급사|200|"})
    gold.write_gold(root, [doc], [selected, table])
    assert not gold.validate_gold(root, docs_dir=source, rcept_list=allowed).errors
    allowed.write_text("20260101000000", encoding="utf-8")
    assert gold.validate_gold(root, docs_dir=source, rcept_list=allowed).errors[0].code == "RECEIPT_NOT_ALLOWED"


def test_export_keys_formula_text_and_subset(sample, tmp_path):
    root, doc, rel = sample
    edited = rel.model_copy(update={"review_note": '=literal("가상")', "section_id": "001"})
    gold.write_gold(root, [doc], [edited])
    out = tmp_path / "review.csv"
    assert gold.export_review_csv(root, out, doc_keys=["D01"]) == 1
    raw = out.read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf") and b"\r\n" in raw
    first, row = cells(out)
    assert first["row_type"] == "DOC"
    assert row["corp_code"] == '="00123456"' and row["section_id"] == '="001"'
    assert row["review_note"] == '\'=literal("가상")'
    assert gold.export_review_csv(root, tmp_path / "empty.csv", doc_keys=[]) == 0


def test_cp949_excel_conversion_and_idempotent_o_edit(sample, tmp_path):
    root, _, _ = sample
    out = tmp_path / "review.csv"
    gold.export_review_csv(root, out)
    document, row = cells(out)
    document["doc_done"] = "Y"
    row.update(decision="O", corp_code="123456", rcept_no="2.02603E+13",
               amount="2.5E3", start_date="2023/3/31", basis_date="2023.3.31",
               ratio_pct="15%", is_anonymous="1", confidence="")
    write_cells(out, [document, row], "cp949")
    report = gold.import_review_csv(out, root, reviewer="가상 검수자", reviewed_at=TODAY)
    assert not report.errors
    assert [i.code for i in report.warnings].count("KEY_RESTORED") == 2
    assert {i.code for i in report.warnings} == {"ENCODING_CP949", "KEY_RESTORED", "EDIT_MARKED_M"}
    docs, rels = gold.load_gold(root, require_reviewed=True)
    assert docs[0].doc_status == "REVIEWED"
    rel = rels[0]
    assert (rel.decision, rel.corp_code, rel.amount, rel.start_date, rel.basis_date,
            rel.ratio_pct, rel.is_anonymous, rel.confidence) == (
        "M", "00123456", 2500, "2023-03-31", "2023-03-31", 15, True, 0.9)
    original = snapshot(root)
    again = gold.import_review_csv(out, root, reviewer="다른 검수자", reviewed_at=date(2026, 12, 10))
    assert not again.errors and again.changed_documents == []
    assert snapshot(root) == original


def test_add_exclude_and_repeat(sample, tmp_path):
    root, _, _ = sample
    out = tmp_path / "review.csv"
    gold.export_review_csv(root, out)
    document, row = cells(out)
    document["doc_done"] = "Y"
    row["decision"] = "X"
    added = row | {"decision": "A", "gold_id": "", "object_name": "새 거래처", "rcept_no": "",
                   "corp_code": "", "confidence": ""}
    write_cells(out, [document, row, added])
    assert not gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY).errors
    _, relations = gold.load_gold(root, require_reviewed=True)
    assert [(rel.gold_id, rel.confidence) for rel in relations] == [(f"G-{RECEIPT}-002", 1.0)]
    before = snapshot(root)
    assert not gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY).errors
    assert snapshot(root) == before


def test_transaction_preserves_bytes_on_one_locked_edit(sample, tmp_path):
    root, _, _ = sample
    out = tmp_path / "review.csv"
    gold.export_review_csv(root, out)
    document, row = cells(out)
    document["doc_done"] = "Y"
    row.update(decision="M", amount="100", corp_code="654321")
    write_cells(out, [document, row])
    before = snapshot(root)
    report = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert [issue.code for issue in report.errors] == ["LOCKED_FIELD_CHANGED"]
    assert snapshot(root) == before
    assert json.loads(out.with_name(out.name + ".import_report.json").read_text(encoding="utf-8"))["issues"]


def test_cli_three_commands(sample, tmp_path, capsys):
    root, _, _ = sample
    out = tmp_path / "out.csv"
    assert gold.main(["validate", "--gold", str(root)]) == 0
    assert json.loads(capsys.readouterr().out) == {"issues": []}
    assert gold.main(["export-csv", "--gold", str(root), "--out", str(out)]) == 0
    assert json.loads(capsys.readouterr().out) == {"relations_exported": 1}
    assert gold.main(["import-csv", "--gold", str(root), "--csv", str(out), "--reviewer", "검수자",
                      "--reviewed-at", str(TODAY)]) == 0
    assert json.loads(capsys.readouterr().out)["row_count"] == 2
    assert gold.main(["validate", "--gold", str(root), "--require-reviewed"]) == 1
