import csv
import json
import subprocess
import sys
import zipfile
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from eval.extraction import gold_tools, run
from eval.extraction.metrics import Endpoint, GoldNormalized, ScoredRelation, evaluate
from kgraph.common.io import write_jsonl
from kgraph.common.models import Entity
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.postprocess import _normalize, load_policy, postprocess, write_outputs
from kgraph.extract.sections import select_chunks
from kgraph.ingest.dart.document import ParsedDoc
from kgraph.ingest.dart.filings import FilingMeta
from kgraph.resolve.resolver import Resolver

RECEIPT = "20260331000001"
DOCS = {RECEIPT: "construction"}
SOURCE = Endpoint("00123456", "가상 공급사")
TARGET = Endpoint("00123457", "가상 고객")
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/extraction_eval/parsed.json"


def relation(ident="gold", **fields):
    row = ScoredRelation(ident, RECEIPT, "GUARANTEES", SOURCE, TARGET,
                         {"amount_orig": 100, "currency": "KRW"}, "근거", "G-test")
    return replace(row, **fields)


@pytest.mark.parametrize(("amount", "currency", "reverse", "tp"), [
    (100, "KRW", False, 1), (100.99, "KRW", False, 1), (101, "KRW", False, 1),
    (101.01, "KRW", False, 0), (99, "KRW", False, 1), (98.99, "KRW", False, 0),
    (100, "USD", False, 0), (100, "KRW", True, 0),
])
def test_amount_boundary_currency_and_direction(amount, currency, reverse, tp):
    pred = relation("pred", props={"amount_orig": amount, "currency": currency})
    if reverse:
        pred = replace(pred, source=TARGET, target=SOURCE)
    result = evaluate(GoldNormalized([relation()], []), [pred], docs=DOCS)
    assert result.by_type["GUARANTEES"]["tp"] == tp
    assert result.by_type["SUPPLIES_TO"]["precision"] is None
    assert result.by_type["SUPPLIES_TO"]["recall"] is None


@pytest.mark.parametrize(("left", "right"), [
    (Endpoint("ANO:1", "㈜고객 A"), Endpoint("ANO:2", "(주) 고객 a")),
    (Endpoint("UNR:1", "유한회사 새 고객"), Endpoint("X", "새고객", resolved=False)),
])
def test_name_keys_and_one_to_one(left, right):
    gold = relation(target=left)
    far = relation("a", target=right, props={"amount_orig": 100.5, "currency": "KRW"})
    close = relation("b", target=right)
    result = evaluate(GoldNormalized([gold], []), [far, close], docs=DOCS)
    assert result.by_type["GUARANTEES"]["tp"] == 1
    assert result.false_positives == [far]


def test_outside_gold_and_outside_chunk_denominators():
    outside = relation("gold-2", target=Endpoint("3", "다른 고객"), in_chunk=False)
    result = evaluate(GoldNormalized([relation(), outside], []),
                      [relation("pred"), relation("excluded", receipt="20260331000002")], docs=DOCS)
    assert result.outside_gold == 1
    score = result.by_type["GUARANTEES"]
    assert (score["recall"], score["in_chunk_recall"]) == (0.5, 1.0)
    assert result.decisions["SC-07"] == "판정 불가: 정답셋 1건"


def test_field_agreement_only_on_tp_and_product_only_on_supply():
    rows = [
        relation("1", kind="SUPPLIES_TO", props={"product": " 시험 \t부품 ", "sales_ratio": 10.1}),
        relation("2", kind="SUPPLIES_TO", target=Endpoint("3", "셋"), props={"product": "원문"}),
        relation("3", props={"product": "집계 제외", "creditor_name": "㈜가상 은행"}),
    ]
    preds = [replace(rows[0], props={"product": "시험 부품", "sales_ratio": 10.2}),
             replace(rows[1], props={}), replace(rows[2], props={"product": "다른 값", "creditor_name": "가상은행"})]
    fields = evaluate(GoldNormalized(rows, []), preds, docs=DOCS).fields
    assert fields["product"] == {"match": 1, "both": 1, "one_side": 1, "agreement": 1}
    assert fields["ratio"]["match"] == fields["creditor_name"]["match"] == 1


@pytest.mark.parametrize("text", ["", " 가 ", "가  나", "가\t나", "가\n나", "가\r\n나", "가　나",
                                 "\t가  나\n", "가\u00a0나", "가\v나\f다"])
def test_gold_and_postprocess_whitespace_agree(text):
    assert gold_tools.normalize_ws(text) == _normalize(text)


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    docs_dir = tmp_path / "normalized/docs"
    docs_dir.mkdir(parents=True)
    (docs_dir / f"{RECEIPT}.json").write_bytes(FIXTURE.read_bytes())
    doc = ParsedDoc.model_validate_json(FIXTURE.read_bytes())
    chunk = select_chunks(doc)[0]
    receipts = tmp_path / "receipts.txt"
    receipts.write_text(RECEIPT + "\n", encoding="utf-8")
    normalized_doc = gold_tools.GoldDoc(
        doc_key="D01", rcept_no=RECEIPT, corp_code=SOURCE.entity_id, corp_name=SOURCE.name,
        stratum="construction", fiscal_year=2025, report_nm=doc.report_nm, rcept_dt="2026-03-31",
        chunk_count=1, drafted_by="test", drafted_at="2026-12-10", doc_status="REVIEWED",
    )
    filing = FilingMeta(rcept_no=RECEIPT, corp_code=SOURCE.entity_id, corp_name=SOURCE.name,
                        report_nm=doc.report_nm, rcept_dt=date(2026, 3, 31))
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text(json.dumps(filing.model_dump(mode="json") | {"status": "OK"}), encoding="utf-8")
    raw = dict(rel_type="SUPPLIES_TO", subject_name=SOURCE.name, object_name=TARGET.name,
               is_anonymous=False, creditor_name=None, amount=None, amount_unit_raw=None,
               currency=None, amount_basis=None, ratio_pct=None, product="시험 부품", enhancement_type=None,
               start_date=None, end_date=None, basis_date=None, evidence_text=chunk.text, confidence=1.0)
    gold = gold_tools.GoldRelation(**raw, gold_id=f"G-{RECEIPT}-001", rcept_no=RECEIPT,
                                   corp_code=SOURCE.entity_id, section_id=chunk.section_id,
                                   section_title=chunk.section_title, chunk_id=chunk.chunk_id, decision="O")
    gold_dir = tmp_path / "gold"
    gold_tools.write_gold(gold_dir, [normalized_doc], [gold])
    entities = [Entity(entity_id=entity.entity_id, name_ko=entity.name, kind="ORG") for entity in (SOURCE, TARGET)]
    resolver = Resolver(entities)
    master = tmp_path / "normalized/entities/dart_master.jsonl"
    master.parent.mkdir(parents=True)
    write_jsonl(master, entities)
    directory = tmp_path / "raw/dart/corpCode"
    directory.mkdir(parents=True)
    with zipfile.ZipFile(directory / "fixture.zip", "w") as archive:
        rows = "".join(f"<list><corp_code>{item.entity_id}</corp_code><corp_name>{item.name_ko}</corp_name>"
                       "<corp_eng_name></corp_eng_name><stock_code> </stock_code>"
                       "<modify_date>20250101</modify_date></list>" for item in entities)
        archive.writestr("CORPCODE.xml", f"<result>{rows}</result>")
    (tmp_path / "alias_overrides.csv").write_text("name_raw,entity_id,filer_id,note\n", encoding="utf-8")
    monkeypatch.setenv("KGRAPH_CONFIG_DIR", str(tmp_path))
    policy = load_policy()
    outputs = []
    for version in ("v1", "v2"):
        prediction = raw if version == "v1" else raw | {"subject_name": TARGET.name, "object_name": SOURCE.name}
        result = ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version=version, relations=[prediction])
        processed = postprocess([result], {chunk.chunk_id: chunk}, resolver, policy, filings={RECEIPT: filing})
        tag = version
        write_outputs(processed, tmp_path / "pred", tag)
        outputs.append((tmp_path / "pred" / "relations" / f"llm_{tag}.jsonl", processed))
    argv = ["--gold", str(gold_dir), "--manifest", str(manifest), "--docs-dir", str(docs_dir),
            "--rcept-list", str(receipts), "--label", "test", "--out", str(tmp_path / "out")]
    for path, _ in outputs:
        argv.extend(["--pred", str(path)])
    return normalized_doc, gold, filing, resolver, policy, outputs, argv, docs_dir, receipts


def test_gold_normalization_preserves_dupes_and_reports_bad_units(bundle):
    doc, gold, filing, resolver, policy, *_ = bundle
    duplicate = gold.model_copy(update={"gold_id": f"G-{RECEIPT}-002", "chunk_id": None})
    invalid = gold.model_copy(update={"gold_id": f"G-{RECEIPT}-003", "amount": 5, "amount_unit_raw": "불명"})
    guarantee = gold.model_copy(update={"gold_id": f"G-{RECEIPT}-004", "rel_type": "GUARANTEES"})
    result = run.normalize_gold([gold, duplicate, invalid, guarantee], [doc], {RECEIPT: filing}, resolver, policy)
    assert len(result.relations) == 3
    assert [row.in_chunk for row in result.relations] == [True, False, True]
    assert result.relations[0].props["product"] == "시험 부품"
    assert "product" not in result.relations[-1].props
    assert result.dropped[0]["reasons"][0]["reason"] == "UNKNOWN_UNIT"
    assert evaluate(result, [], docs=DOCS).decisions == {
        "SC-07": "보류(정답 결함 1건)", "SC-08": "보류(정답 결함 1건)"
    }


def test_sc09_three_outcomes_and_section_recall(bundle):
    _, gold, _, _, _, outputs, _, docs_dir, receipts = bundle
    evidence = outputs[0][1].evidence[0]
    run_data = run.PredRun(("mock", "v1", "pipeline"), evidence={
        "a": evidence,
        "b": evidence.model_copy(update={"snippet": "존재하지 않는 문장"}),
        "c": evidence.model_copy(update={"rcept_no": "20260331000002"}),
    })
    result = run.check_sc09(run_data, docs_dir, receipts, 12000)
    assert (result.passed, result.failed, result.unverifiable, result.decision) == (1, 1, 1, "FAIL")
    other = gold.model_copy(update={"section_id": "X", "chunk_id": None})
    assert run.section_recall([gold, other], docs_dir, receipts, 12000)["recall"] == .5


def test_cli_two_runs_and_deterministic_outputs(bundle, tmp_path):
    *_, argv, _, _ = bundle
    output = subprocess.run([sys.executable, "-m", "eval.extraction.run", *argv], capture_output=True)
    assert output.returncode == 0, output.stderr
    assert json.loads(output.stdout) == {"runs": 2, "errors": 2}
    artifacts = {p.name: p.read_bytes() for p in (tmp_path / "out").iterdir()}
    assert len(artifacts) == 3
    assert run.main(argv) == 0
    assert artifacts == {p.name: p.read_bytes() for p in (tmp_path / "out").iterdir()}
    report = json.loads(artifacts["extraction_eval_test.json"])
    assert [row["key"][1] for row in report["runs"]] == ["v1", "v2"]
    assert [row["by_type"]["SUPPLIES_TO"]["f1"] for row in report["runs"]] == [1, 0]
    assert all(row["sc09"]["decision"] == "PASS" for row in report["runs"])
    assert [row["no_evidence_match"] for row in report["postprocess_drops"]] == [0, 0]
    assert artifacts["extraction_errors_test.csv"].startswith(b"\xef\xbb\xbf")
    rows = list(csv.DictReader(artifacts["extraction_errors_test.csv"].decode("utf-8-sig").splitlines()))
    assert [(row["error"], row["prompt_version"], row["doc_key"]) for row in rows] == [
        ("FP", "v2", "D01"), ("FN", "v2", "D01"),
    ]
    assert run.main(argv + ["--allow-draft"]) == 0
    draft = json.loads((tmp_path / "out/extraction_eval_test.json").read_bytes())
    assert all(row["sc09"]["decision"] == "초안 기준 — 판정 무효" for row in draft["runs"])


def test_cli_missing_sibling_returns_2(bundle):
    *_, outputs, argv, _, _ = bundle
    path = outputs[0][0]
    (path.parent.parent / "evidence" / path.name).unlink()
    with pytest.raises(SystemExit) as error:
        run.main(argv)
    assert error.value.code == 2
