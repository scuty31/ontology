"""T-85: optional `product` in the F-29 gold tools (synthetic data only)."""
import csv
import io
import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from eval.extraction import gold_tools as gold
from kgraph.extract.llm import _RelationFields

FIX = Path(__file__).resolve().parents[1] / "fixtures/extraction_gold"
RECEIPT = "20260331000001"
TODAY = date(2026, 12, 10)
RICH = '2차전지용 양극재, "음극재"\n(비고) =원문'


@pytest.fixture
def root(tmp_path):
    target = tmp_path / "gold"
    shutil.copytree(FIX / "gold_product", target)
    return target


def decided(root, decision="O"):
    docs = gold.read_index(root)
    rels = [r.model_copy(update={"decision": decision}) for r in gold.read_relations(root, RECEIPT)]
    gold.write_gold(root, docs, rels)
    return docs, rels


def cells(path, encoding="utf-8-sig"):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding=encoding), newline="")))


def write_cells(path, rows, encoding="utf-8-sig"):
    with path.open("w", encoding=encoding, newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=gold.COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def snapshot(root):
    return {p.name: p.read_bytes() for p in root.glob("*.jsonl")}


def test_t1_field_count_and_inheritance():
    names = ["rel_type", *_RelationFields.model_fields]
    assert len(names) == 17 and "product" in names
    assert "product" not in gold.GoldRelation.__annotations__  # inherited, not redeclared
    assert gold.GoldRelation.model_fields["product"] is not None
    assert "product" in gold.VALUE_FIELDS


def test_t2_present_null_omitted_and_write_always(root):
    rels = gold.read_relations(root, RECEIPT)
    assert [r.product for r in rels] == [RICH, None, None, "무관 품목"]
    docs, _ = gold.load_gold(root, require_reviewed=False)
    assert not gold.validate_gold(root).errors
    omitted = json.loads((root / f"{RECEIPT}.jsonl").read_text(encoding="utf-8").splitlines()[2])
    assert "product" not in omitted
    gold.write_gold(root, gold.read_index(root), rels)
    first = snapshot(root)
    for line in (root / f"{RECEIPT}.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        assert "product" in record
        keys = list(record)
        assert keys.index("product") == keys.index("ratio_pct") + 1
    gold.write_gold(root, gold.read_index(root), gold.read_relations(root, RECEIPT))
    assert snapshot(root) == first
    # the pre-existing fixture stays in omitted form (backward compatibility)
    old = (FIX / "gold" / f"{RECEIPT}.jsonl").read_text(encoding="utf-8")
    assert "product" not in old and gold.read_relations(FIX / "gold", RECEIPT)[0].product is None


def test_t3_product_not_supply_warning_validate_and_import(root, tmp_path):
    report = gold.validate_gold(root)
    hits = [i for i in report.warnings if i.code == "PRODUCT_NOT_SUPPLY"]
    assert [h.gold_id for h in hits] == [f"G-{RECEIPT}-004"] and not report.errors
    assert gold.read_relations(root, RECEIPT)[3].product == "무관 품목"  # value untouched
    decided(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    rep = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert not rep.errors
    assert [i.code for i in rep.warnings] == ["PRODUCT_NOT_SUPPLY"]
    # non-SUPPLIES row with null product: no warning
    rels = gold.read_relations(root, RECEIPT)
    gold.write_gold(root, gold.read_index(root), [rels[0], rels[1], rels[2], rels[3].model_copy(update={"product": None})])
    assert not gold.validate_gold(root).warnings


def test_t4_csv_column_value_cell_not_locked(root, tmp_path):
    assert len(gold.COLUMNS) == 31
    i = gold.COLUMNS.index("ratio_pct")
    assert gold.COLUMNS[i:i + 3] == ("ratio_pct", "product", "enhancement_type")
    assert "product" not in gold.LOCKED
    out = tmp_path / "r.csv"
    assert gold.export_review_csv(root, out) == 4
    doc, *rels = cells(out)
    assert doc["product"] == ""
    assert [r["product"] for r in rels] == [RICH, "", "", "무관 품목"]
    assert next(csv.reader(io.StringIO(out.read_text(encoding="utf-8-sig"))))[i + 1] == "product"
    # formula-looking value is protected like other text cells
    rel = gold.read_relations(root, RECEIPT)[1].model_copy(update={"product": "=SUM(A1)"})
    others = [r for r in gold.read_relations(root, RECEIPT) if r.gold_id != rel.gold_id]
    gold.write_gold(root, gold.read_index(root), [rel, *others])
    gold.export_review_csv(root, out)
    assert cells(out)[2]["product"] == "'=SUM(A1)"


def test_t5_parsing_edit_marked_m_and_addition(root, tmp_path):
    decided(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    doc, *rels = cells(out)
    rels[1]["product"] = "  가상 부품  "   # O row edited -> M, stripped
    rels[0]["product"] = ""                # cleared -> null
    added = rels[1] | {"decision": "A", "gold_id": "", "object_name": "새 거래처", "rcept_no": "",
                       "corp_code": "", "product": " 신규 품목 ", "confidence": ""}
    write_cells(out, [doc, *rels, added])
    rep = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert not rep.errors
    assert [i.code for i in rep.warnings].count("EDIT_MARKED_M") == 2
    got = {r.gold_id: r for r in gold.read_relations(root, RECEIPT)}
    assert got[f"G-{RECEIPT}-001"].product is None and got[f"G-{RECEIPT}-001"].decision == "M"
    assert got[f"G-{RECEIPT}-002"].product == "가상 부품" and got[f"G-{RECEIPT}-002"].decision == "M"
    new = got[f"G-{RECEIPT}-005"]
    assert new.decision == "A" and new.product == "신규 품목"


@pytest.mark.parametrize("encoding", ["utf-8-sig", "cp949"])
def test_t6_roundtrip_bytes_and_excel_encodings(root, tmp_path, encoding):
    decided(root)
    before = snapshot(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    if encoding != "utf-8-sig":
        rows = cells(out)
        write_cells(out, rows, encoding)
    rep = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert not rep.errors and rep.changed_documents == []
    assert snapshot(root) == before
    assert gold.read_relations(root, RECEIPT)[0].product == RICH


def test_t6_old_csv_without_product_header_rejected(root, tmp_path):
    decided(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    rows = cells(out)
    columns = [c for c in gold.COLUMNS if c != "product"]
    with out.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    before = snapshot(root)
    rep = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert [i.code for i in rep.errors] == ["CSV_HEADER"] and snapshot(root) == before


def test_t7_duplicate_key_ignores_product_and_reimport_is_stable(root, tmp_path):
    # two relations differing only in product are reported as duplicates (product is not a key)
    rels = gold.read_relations(root, RECEIPT)
    twin = rels[0].model_copy(update={"gold_id": f"G-{RECEIPT}-009", "product": "다른 품목"})
    gold.write_gold(root, gold.read_index(root), [*rels, twin])
    codes = [i.code for i in gold.validate_gold(root).warnings]
    assert codes.count("DUPLICATE") == 1
    gold.write_gold(root, gold.read_index(root), rels)
    # re-import of an added row with product is idempotent
    decided(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    doc, *rs = cells(out)
    added = rs[1] | {"decision": "A", "gold_id": "", "object_name": "추가 거래처", "rcept_no": "",
                     "corp_code": "", "product": "추가 품목", "confidence": ""}
    write_cells(out, [doc, *rs, added])
    assert not gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY).errors
    after = snapshot(root)
    assert not gold.import_review_csv(out, root, reviewer="다른 검수자", reviewed_at=date(2026, 12, 11)).errors
    assert snapshot(root) == after
