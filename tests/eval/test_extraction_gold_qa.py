"""T-73 QA 보강: 독립 엑셀 변형 사례, 전부 아니면 없음, _RelationFields 일치, CLI 필수 옵션."""
import csv
import io
import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from eval.extraction import gold_tools as gold
from kgraph.extract.llm import _RelationFields

FIX = Path(__file__).resolve().parents[1] / "fixtures/extraction_gold"
RECEIPT = "20260331000001"
TODAY = date(2026, 12, 10)


@pytest.fixture
def sample(tmp_path):
    doc, = gold.read_index(FIX / "gold")
    rel, = gold.read_relations(FIX / "gold", RECEIPT)
    root = tmp_path / "gold"
    gold.write_gold(root, [doc], [rel])
    return root, doc, rel


def snap(root):
    return {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}


def cells(path):
    return list(csv.DictReader(io.StringIO(path.read_bytes().decode("utf-8-sig"), newline="")))


def put(path, rows, encoding="utf-8-sig"):
    with path.open("w", encoding=encoding, newline="") as s:
        w = csv.DictWriter(s, fieldnames=gold.COLUMNS)
        w.writeheader()
        w.writerows(rows)


def exported(root, tmp_path):
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    doc, row = cells(out)
    return out, doc, row


REAL_GOLD = Path(__file__).resolve().parents[2] / "eval" / "extraction_gold"


def _gold_state(root):
    """(존재 여부, 하위 파일 (상대 경로, 크기, mtime_ns) 정렬 목록) — 읽기만 한다."""
    if not root.exists():
        return (False, ())
    files = sorted((p.relative_to(root).as_posix(), p.stat().st_size, p.stat().st_mtime_ns)
                   for p in root.rglob("*") if p.is_file())
    return (True, tuple(files))


@pytest.fixture(scope="module", autouse=True)
def real_gold_state_guard():
    """T-86: T-74 가 실제 정답셋 폴더를 만들었으므로 '없음' 대신 '이 모듈 실행 전후 상태 같음'을 지킨다.
    모듈 끝(teardown)에서 시작 스냅샷과 비교한다 — 테스트 순서와 무관."""
    before = _gold_state(REAL_GOLD)
    yield before
    after = _gold_state(REAL_GOLD)
    assert after == before, "T-73 테스트 모듈이 실제 정답셋 경로(eval/extraction_gold)를 바꿨다"


def test_real_gold_dir_state_unchanged_during_module(real_gold_state_guard):
    # 옛 ID: test_no_real_gold_dir_created. 모듈 시작 이후 지금까지의 변화도 즉시 잡는다(끝 비교는 fixture teardown).
    assert _gold_state(REAL_GOLD) == real_gold_state_guard


def test_gold_state_snapshot_detects_create_change_delete(tmp_path):
    root = tmp_path / "g"
    s0 = _gold_state(root)
    assert s0 == (False, ())
    root.mkdir()
    s1 = _gold_state(root)
    assert s1 != s0
    f = root / "a.jsonl"
    f.write_text("x", encoding="utf-8")
    s2 = _gold_state(root)
    assert s2 != s1
    f.write_text("xy", encoding="utf-8")
    assert _gold_state(root) != s2
    f.unlink()
    assert _gold_state(root) == s1


def test_export_import_roundtrip_all_o_keeps_values_and_bytes_deterministic(sample, tmp_path):
    root, _, rel = sample
    out, doc, row = exported(root, tmp_path)
    assert row["rcept_no"] == f'="{RECEIPT}"' and row["corp_code"] == '="00123456"'
    assert row["chunk_id"] == "" and out.read_bytes().startswith(b"\xef\xbb\xbf")
    doc["doc_done"] = "Y"
    row["decision"] = "O"
    put(out, [doc, row])
    # 엑셀이 ="값" 껍질을 벗기고 저장한 모사: 값만 남음
    for k in ("rcept_no", "corp_code", "section_id"):
        row[k] = gold._unwrap(row[k])
    put(out, [doc, row])
    r = gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY)
    assert not r.errors and not r.warnings
    _, rels = gold.load_gold(root, require_reviewed=True)
    assert rels[0].model_dump(exclude={"decision", "reviewer", "reviewed_at"}) == \
        rel.model_dump(exclude={"decision", "reviewer", "reviewed_at"})
    assert rels[0].decision == "O" and rels[0].reviewer == "QA" and rels[0].reviewed_at == TODAY


@pytest.mark.parametrize("key,value", [
    ("rcept_no", "2.02603E+13"), ("rcept_no", "20,260,331,000,001"), ("rcept_no", "2.026033E+13"),
    ("corp_code", "123456"), ("corp_code", "1.23456E+5"), ("section_id", "XI.2"),
])
def test_key_variants_restored_or_equal(sample, tmp_path, key, value):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    row[key] = value
    put(out, [doc, row])
    r = gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY)
    if key == "section_id":
        assert [i.code for i in r.errors] == []
    elif key == "corp_code" and value == "1.23456E+5":
        # 지수 표기가 원본(00123456 = 123456)과 값이 같으므로 복구 허용
        assert not r.errors
    else:
        assert not r.errors and [i.code for i in r.warnings] == ["KEY_RESTORED"]


@pytest.mark.parametrize("key,value", [
    ("rcept_no", "20260331000002"), ("rcept_no", "2.1E+13"), ("corp_code", "99999999"),
    ("corp_name", "다른"), ("stratum", "group"), ("fiscal_year", "2024"),
    ("section_title", "변경"), ("gold_id", "G-20260331000001-009"), ("doc_key", "D02"),
])
def test_locked_changes_rejected_and_nothing_written(sample, tmp_path, key, value):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    row.update(decision="M", amount="999")
    row[key] = value
    put(out, [doc, row])
    before = snap(root)
    r = gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY)
    assert r.errors
    assert snap(root) == before
    assert out.with_name(out.name + ".import_report.json").exists()


def test_all_or_nothing_valid_edit_plus_one_bad_date(sample, tmp_path):
    root, _, rel = sample
    second = rel.model_copy(update={"gold_id": f"G-{RECEIPT}-002"})
    d, = gold.read_index(root)
    gold.write_gold(root, [d], [rel, second])
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    doc, r1, r2 = cells(out)
    doc["doc_done"] = "Y"
    r1.update(decision="M", amount="777")
    r2.update(decision="M", start_date="2023-13-45")
    put(out, [doc, r1, r2])
    before = snap(root)
    rep = gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY)
    assert [i.code for i in rep.errors] == ["CSV_VALUE"] and rep.errors[0].gold_id == f"G-{RECEIPT}-002"
    assert snap(root) == before


@pytest.mark.parametrize("field,value", [
    ("amount", "abc"), ("amount", "NaN"), ("amount", "1e999"), ("ratio_pct", "101%"),
    ("is_anonymous", "maybe"), ("start_date", "2023-3-31x"), ("start_date", "2023/3-31"),
    ("end_date", "20230331"), ("confidence", "1.5"), ("enhancement_type", "자금보충"),
    ("amount_unit_raw", ""),
])
def test_bad_values_are_errors(sample, tmp_path, field, value):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    row.update(decision="M")
    row[field] = value
    put(out, [doc, row])
    before = snap(root)
    assert gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors
    assert snap(root) == before


def test_start_after_end_is_error(sample, tmp_path):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    row.update(decision="M", start_date="2024/5/1", end_date="2024.4.30")
    put(out, [doc, row])
    assert gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors


def test_header_reordered_ok_missing_column_error_and_undecodable(sample, tmp_path):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    cols = list(reversed(gold.COLUMNS))
    row["decision"] = "O"
    with out.open("w", encoding="utf-8-sig", newline="") as s:
        w = csv.DictWriter(s, fieldnames=cols)
        w.writeheader()
        w.writerows([doc, row])
    assert not gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors
    bad = tmp_path / "bad.csv"
    bad.write_text("row_type,doc_key\nDOC,D01\n", encoding="utf-8")
    assert [i.code for i in gold.import_review_csv(bad, root, reviewer="QA", reviewed_at=TODAY).errors] == ["CSV_HEADER"]
    junk = tmp_path / "junk.csv"
    junk.write_bytes(b"\xff\xfe\x81\x00\xff\xff" * 4)
    assert gold.import_review_csv(junk, root, reviewer="QA", reviewed_at=TODAY).errors


def test_blank_reviewer_or_datetime_rejected(sample, tmp_path):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    row["decision"] = "M"
    row["amount"] = "5"
    put(out, [doc, row])
    before = snap(root)
    assert gold.import_review_csv(out, root, reviewer="  ", reviewed_at=TODAY).errors
    from datetime import datetime
    assert gold.import_review_csv(out, root, reviewer="QA", reviewed_at=datetime(2026, 12, 10)).errors
    assert snap(root) == before


def test_doc_not_reviewed_when_relation_undecided_or_doc_done_blank(sample, tmp_path):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    doc["doc_done"] = "Y"
    put(out, [doc, row])
    assert not gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors
    assert gold.read_index(root)[0].doc_status == "DRAFT"
    doc["doc_done"] = ""
    row["decision"] = "O"
    put(out, [doc, row])
    assert not gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors
    d = gold.read_index(root)[0]
    assert d.doc_status == "DRAFT" and d.reviewer is None


def test_add_rows_numbering_and_requirements(sample, tmp_path):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    a1 = row | {"decision": "A", "gold_id": "", "object_name": "신규1", "rcept_no": "", "corp_code": "", "confidence": ""}
    a2 = a1 | {"object_name": "신규2"}
    put(out, [doc, row, a1, a2])
    assert not gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors
    ids = [r.gold_id for r in gold.read_relations(root, RECEIPT)]
    assert ids == [f"G-{RECEIPT}-00{i}" for i in (1, 2, 3)]
    # 새 gold_id 비어 있고 decision 이 A 가 아니면 오류, 알 수 없는 doc_key 도 오류
    for patch in ({"decision": "O"}, {"doc_key": "D77"}, {"section_id": ""}):
        put(out, [doc, a1 | patch | {"object_name": "또"}])
        before = snap(root)
        assert gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY).errors, patch
        assert snap(root) == before


def test_formula_like_note_and_evidence_roundtrip(sample, tmp_path):
    root, doc, rel = sample
    odd = rel.model_copy(update={"review_note": "+1 확인", "evidence_text": "-5% 감소\r\n  둘째 줄 ",
                                 "subject_name": "'따옴표"})
    gold.write_gold(root, [doc], [odd])
    out = tmp_path / "r.csv"
    gold.export_review_csv(root, out)
    d, r = cells(out)
    r["decision"] = "O"
    put(out, [d, r])
    rep = gold.import_review_csv(out, root, reviewer="QA", reviewed_at=TODAY)
    assert not rep.errors and not rep.warnings
    got, = gold.read_relations(root, RECEIPT)
    assert (got.review_note, got.evidence_text, got.subject_name) == (odd.review_note, odd.evidence_text, odd.subject_name)


@pytest.mark.parametrize("update", [
    {"rel_type": "CREDIT_ENHANCEMENT", "enhancement_type": None},
    {"rel_type": "SUPPLIES_TO", "enhancement_type": "채무보증"},
    {"rel_type": "GUARANTEES", "enhancement_type": "자금보충"},
    {"rel_type": "MEMBER_OF_GROUP"}, {"start_date": "2025-05-01", "end_date": "2025-04-01"},
    {"gold_id": "G-20260331000002-001"}, {"gold_id": "G-20260331000001-1"},
    {"chunk_id": None, "section_id": ""},
])
def test_g5_rules(sample, update):
    with pytest.raises(ValidationError):
        gold.GoldRelation.model_validate(sample[2].model_dump() | update)


@pytest.mark.parametrize("update", [
    {"confidence": 1.5}, {"ratio_pct": -1}, {"amount": float("nan")}, {"subject_name": ""},
    {"currency": "ZZZ"}, {"amount_basis": "X"}, {"start_date": "2025-1-1"}, {"is_anonymous": 1},
    {"evidence_text": ""}, {"amount": "5"}, {"ratio_pct": 100.01}, {"amount": 5.5},
    {"amount_unit_raw": None}, {"start_date": "2025-02-30"}, {"currency": None},
])
def test_f15_fields_agree_with_relation_fields(sample, update):
    base = {k: v for k, v in sample[2].model_dump().items() if k in _RelationFields.model_fields}
    def ok(model, data):
        try:
            model.model_validate(data)
            return True
        except ValidationError:
            return False
    want = ok(_RelationFields, base | update)
    full = sample[2].model_dump() | update
    got = ok(gold.GoldRelation, full)
    # 골드 전용 규칙(금액-단위)이 더 엄격할 수는 있으나 _RelationFields 가 거부하면 골드도 거부
    assert (not want) <= (not got)
    if want and not got:  # 골드가 더 엄격한 경우: 금액-단위 규칙, 존재하지 않는 날짜
        assert set(update) & {"amount_unit_raw", "start_date"}


def test_validate_missing_relations_file_and_int_keys(sample):
    root, _, _ = sample
    (root / f"{RECEIPT}.jsonl").unlink()
    assert {i.code for i in gold.validate_gold(root).errors} == {"READ_ERROR"}
    idx = root / "index.jsonl"
    row = json.loads(idx.read_text(encoding="utf-8"))
    row["rcept_no"] = 20260331000001
    idx.write_text(json.dumps(row) + "\n", encoding="utf-8")
    assert "KEY_FORMAT" in {i.code for i in gold.validate_gold(root).errors}


def test_v9_source_checks(sample, tmp_path):
    root, doc, rel = sample
    src = tmp_path / "src"
    src.mkdir()
    (src / f"{RECEIPT}.json").write_text((FIX / "parsed.json").read_text(encoding="utf-8"), encoding="utf-8")
    lst = tmp_path / "l.txt"
    lst.write_text(RECEIPT + "\n", encoding="utf-8")
    ok = gold.validate_gold(root, docs_dir=src, rcept_list=lst)
    assert not ok.errors
    cases = [rel.model_copy(update={"evidence_text": "없는 문장"}),
             rel.model_copy(update={"section_id": "0"}),      # level 0 섹션
             rel.model_copy(update={"section_id": "ZZ"}),
             rel.model_copy(update={"chunk_id": "nope", "section_id": "XI.2"})]
    for bad in cases:
        gold.write_gold(root, [doc], [bad])
        codes = {i.code for i in gold.validate_gold(root, docs_dir=src, rcept_list=lst).errors}
        assert codes == {"EVIDENCE_NOT_FOUND"}, bad
    gold.write_gold(root, [doc], [rel])
    only = gold.validate_gold(root, docs_dir=src)
    assert "SOURCE_OPTIONS" in {i.code for i in only.errors}
    nolist = tmp_path / "l2.txt"
    nolist.write_text("", encoding="utf-8")
    assert gold.validate_gold(root, docs_dir=src, rcept_list=nolist).errors[0].code == "RECEIPT_NOT_ALLOWED"


def test_write_gold_rejects_orphan_relation_and_duplicates(sample):
    root, doc, rel = sample
    with pytest.raises(ValueError):
        gold.write_gold(root, [doc, doc], [rel])
    with pytest.raises(ValueError):
        gold.write_gold(root, [doc], [rel.model_copy(update={"rcept_no": "20260331000009"})])


def test_export_unknown_doc_key_and_subset(sample, tmp_path):
    root, _, _ = sample
    with pytest.raises(ValueError):
        gold.export_review_csv(root, tmp_path / "x.csv", doc_keys=["D09"])
    n = gold.export_review_csv(root, tmp_path / "y.csv", doc_keys=["D01"])
    assert n == 1 and len(cells(tmp_path / "y.csv")) == 2


@pytest.mark.parametrize("args", [
    ["import-csv", "--gold", "G", "--csv", "C", "--reviewed-at", "2026-12-10"],
    ["import-csv", "--gold", "G", "--csv", "C", "--reviewer", "QA"],
    ["import-csv", "--gold", "G", "--csv", "C", "--reviewer", "QA", "--reviewed-at", "12/10/2026"],
])
def test_cli_requires_reviewer_and_date(args):
    with pytest.raises(SystemExit) as e:
        gold.main(args)
    assert e.value.code == 2


def test_cli_import_error_exit_1_and_validate_error(sample, tmp_path, capsys):
    root, _, _ = sample
    out, doc, row = exported(root, tmp_path)
    row.update(decision="M", corp_code="1")
    put(out, [doc, row])
    assert gold.main(["import-csv", "--gold", str(root), "--csv", str(out), "--reviewer", "QA",
                      "--reviewed-at", "2026-12-10"]) == 1
    (root / "20260101000000.jsonl").touch()
    assert gold.main(["validate", "--gold", str(root)]) == 1
    assert gold.main(["export-csv", "--gold", str(root / "nope"), "--out", str(tmp_path / "z.csv")]) == 1
    capsys.readouterr()
