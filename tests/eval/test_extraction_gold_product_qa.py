"""T-85 QA 보강: product 칸 경계 사례(수식 접두 왕복, 앞뒤 공백, 비 SUPPLIES 가져오기 경고, 키 순서)."""
import csv
import io
import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from eval.extraction import gold_tools as gold

FIX = Path(__file__).resolve().parents[1] / "fixtures/extraction_gold"
RECEIPT = "20260331000001"
TODAY = date(2026, 12, 10)


@pytest.fixture
def root(tmp_path):
    target = tmp_path / "gold"
    shutil.copytree(FIX / "gold_product", target)
    return target


def decide_all(root):
    rels = [r.model_copy(update={"decision": "O"}) for r in gold.read_relations(root, RECEIPT)]
    gold.write_gold(root, gold.read_index(root), rels)


def snap(root):
    return {p.name: p.read_bytes() for p in root.glob("*.jsonl")}


@pytest.mark.parametrize("value", ["=SUM(A1)", "+양극재", "-음극재", "@품목", "'따옴표 시작"])
def test_formula_prefix_product_roundtrips_unchanged(root, tmp_path, value):
    rels = gold.read_relations(root, RECEIPT)
    rels[1] = rels[1].model_copy(update={"product": value})
    gold.write_gold(root, gold.read_index(root), rels)
    decide_all(root)
    before = snap(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    rep = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert not rep.errors
    assert snap(root) == before
    assert gold.read_relations(root, RECEIPT)[1].product == value


def test_product_non_supplies_added_row_warns_but_imports(root, tmp_path):
    decide_all(root)
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    rows = list(csv.DictReader(io.StringIO(out.read_text(encoding="utf-8-sig"), newline="")))
    doc, *rels = rows
    added = rels[0] | {"decision": "A", "gold_id": "", "rel_type": "GUARANTEES", "object_name": "보증 대상",
                       "rcept_no": "", "corp_code": "", "product": "엉뚱한 값", "confidence": ""}
    with out.open("w", encoding="utf-8-sig", newline="") as s:
        w = csv.DictWriter(s, fieldnames=gold.COLUMNS)
        w.writeheader()
        w.writerows([doc, *rels, added])
    rep = gold.import_review_csv(out, root, reviewer="검수자", reviewed_at=TODAY)
    assert not rep.errors
    assert [i.code for i in rep.warnings].count("PRODUCT_NOT_SUPPLY") >= 2  # existing 004 + added row
    kept = [r for r in gold.read_relations(root, RECEIPT) if r.decision == "A"]
    assert kept and kept[0].product == "엉뚱한 값"


def test_whitespace_only_product_in_jsonl_is_rejected_or_kept_documented(root):
    """JSONL의 공백 product는 검증 모델이 None으로 바꾼다(T-84 R2)."""
    rels = gold.read_relations(root, RECEIPT)
    line = json.loads((root / f"{RECEIPT}.jsonl").read_text(encoding="utf-8").splitlines()[1])
    line["product"] = "   "
    lines = (root / f"{RECEIPT}.jsonl").read_text(encoding="utf-8").splitlines()
    lines[1] = json.dumps(line, ensure_ascii=False)
    (root / f"{RECEIPT}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert gold.read_relations(root, RECEIPT)[1].product is None
    assert len(rels) == 4


def test_non_string_product_in_jsonl_is_error(root):
    lines = (root / f"{RECEIPT}.jsonl").read_text(encoding="utf-8").splitlines()
    rec = json.loads(lines[1])
    rec["product"] = 123
    lines[1] = json.dumps(rec, ensure_ascii=False)
    (root / f"{RECEIPT}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    report = gold.validate_gold(root)
    assert report.errors


def test_existing_fixtures_unchanged_and_not_locked():
    assert "product" not in gold.LOCKED and "product" in gold.COLUMNS
    assert len(gold.COLUMNS) == len(set(gold.COLUMNS)) == 31
