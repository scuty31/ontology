"""T-119 2.2 (6): the evaluation tool accepts rule predictions. All inputs are synthetic."""
import csv
import json
import zipfile
from datetime import date
from pathlib import Path

import pytest

from eval.extraction import gold_tools, run
from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Entity, Relation
from kgraph.extract.llm import ExtractionResult
from kgraph.extract.postprocess import load_policy, postprocess, write_outputs
from kgraph.extract.sections import select_chunks
from kgraph.ingest.dart.document import ParsedDoc
from kgraph.ingest.dart.filings import FilingMeta
from kgraph.resolve.resolver import Resolver

RECEIPT = "20260331000001"
SOURCE, TARGET = ("00123456", "가상 공급사"), ("00123457", "가상 고객")
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/extraction_eval/parsed.json"
LLM = {"model": "mock", "prompt_version": "v4"}
RULE = {"rule_version": "rules-test"}
COLUMNS = {"model": "mock", "prompt_version": "columns", "rule_version": "rules-test"}


@pytest.fixture
def world(tmp_path, monkeypatch):
    """Gold has one supply relation; `predict` writes F-16 output for (versions, candidates) pairs."""
    docs_dir = tmp_path / "normalized/docs"
    docs_dir.mkdir(parents=True)
    (docs_dir / f"{RECEIPT}.json").write_bytes(FIXTURE.read_bytes())
    doc = ParsedDoc.model_validate_json(FIXTURE.read_bytes())
    chunk = select_chunks(doc)[0]
    filing = FilingMeta(rcept_no=RECEIPT, corp_code=SOURCE[0], corp_name=SOURCE[1], report_nm=doc.report_nm,
                        rcept_dt=date(2026, 3, 31))
    (tmp_path / "receipts.txt").write_text(RECEIPT + "\n", encoding="utf-8")
    (tmp_path / "manifest.jsonl").write_text(json.dumps(filing.model_dump(mode="json") | {"status": "OK"}),
                                             encoding="utf-8")
    raw = dict(rel_type="SUPPLIES_TO", subject_name=SOURCE[1], object_name=TARGET[1], is_anonymous=False,
               creditor_name=None, amount=None, amount_unit_raw=None, currency=None, amount_basis=None,
               ratio_pct=None, product="시험 부품", enhancement_type=None, start_date=None, end_date=None,
               basis_date=None, evidence_text=chunk.text, confidence=1.0)
    gold_doc = gold_tools.GoldDoc(doc_key="D01", rcept_no=RECEIPT, corp_code=SOURCE[0], corp_name=SOURCE[1],
                                  stratum="construction", fiscal_year=2025, report_nm=doc.report_nm,
                                  rcept_dt="2026-03-31", chunk_count=1, drafted_by="test",
                                  drafted_at="2026-12-28", doc_status="REVIEWED")
    gold_rel = gold_tools.GoldRelation(**raw, gold_id=f"G-{RECEIPT}-001", rcept_no=RECEIPT, corp_code=SOURCE[0],
                                       section_id=chunk.section_id, section_title=chunk.section_title,
                                       chunk_id=chunk.chunk_id, decision="O")
    gold_tools.write_gold(tmp_path / "gold", [gold_doc], [gold_rel])
    entities = [Entity(entity_id=ident, name_ko=name, kind="ORG") for ident, name in (SOURCE, TARGET)]
    master = tmp_path / "normalized/entities/dart_master.jsonl"
    master.parent.mkdir(parents=True)
    write_jsonl(master, entities)
    archive_dir = tmp_path / "raw/dart/corpCode"
    archive_dir.mkdir(parents=True)
    with zipfile.ZipFile(archive_dir / "fixture.zip", "w") as archive:
        archive.writestr("CORPCODE.xml", "<result>" + "".join(
            f"<list><corp_code>{ident}</corp_code><corp_name>{name}</corp_name><corp_eng_name></corp_eng_name>"
            "<stock_code> </stock_code><modify_date>20250101</modify_date></list>"
            for ident, name in (SOURCE, TARGET)) + "</result>")
    (tmp_path / "alias_overrides.csv").write_text("name_raw,entity_id,filer_id,note\n", encoding="utf-8")
    monkeypatch.setenv("KGRAPH_CONFIG_DIR", str(tmp_path))

    def predict(tag, *items):
        results = [ExtractionResult(chunk_id=chunk.chunk_id, relations=rows, **versions) for versions, rows in items]
        write_outputs(postprocess(results, {chunk.chunk_id: chunk}, Resolver(entities), load_policy(),
                                  filings={RECEIPT: filing}), tmp_path / "pred", tag)
        return tmp_path / "pred/relations" / f"llm_{tag}.jsonl"

    def evaluate(label, *paths):
        argv = ["--gold", tmp_path / "gold", "--manifest", tmp_path / "manifest.jsonl", "--docs-dir", docs_dir,
                "--rcept-list", tmp_path / "receipts.txt", "--label", label, "--out", tmp_path / "out"]
        for path in paths:
            argv += ["--pred", path]
        assert run.main([str(item) for item in argv]) == 0
        report = json.loads((tmp_path / f"out/extraction_eval_{label}.json").read_bytes())
        with (tmp_path / f"out/extraction_errors_{label}.csv").open(encoding="utf-8-sig", newline="") as stream:
            return report, list(csv.DictReader(stream))

    return raw, predict, evaluate


def test_rule_run_is_scored_and_errors_name_the_rule_version(world):
    raw, predict, evaluate = world
    good = predict("good", (RULE, [raw]))
    wrong = predict("wrong", (RULE | {"rule_version": "rules-wrong"},
                              [raw | {"subject_name": TARGET[1], "object_name": SOURCE[1]}]))
    report, errors = evaluate("rule", good, wrong)
    assert [row["key"] for row in report["runs"]] == [
        ["", "", "f16-0.2.0", "rules-test"], ["", "", "f16-0.2.0", "rules-wrong"]]
    assert [row["by_type"]["SUPPLIES_TO"]["f1"] for row in report["runs"]] == [1, 0]
    assert all(row["sc09"]["decision"] == "PASS" for row in report["runs"])
    assert [(row["error"], row["model_id"], row["prompt_version"], row["rule_version"]) for row in errors] == [
        ("FP", "", "", "rules-wrong"), ("FN", "", "", "rules-wrong")]


def test_llm_scores_do_not_change_when_other_routes_are_given(world):
    raw, predict, evaluate = world
    llm = predict("llm", (LLM, [raw, raw | {"product": None, "object_name": "다른 고객"}]))
    alone, _ = evaluate("alone", llm)
    mixed, _ = evaluate("mixed", llm, predict("rule", (RULE, [raw])), predict("columns", (COLUMNS, [raw])))
    assert len(mixed["runs"]) == 3
    assert alone["runs"][0]["key"] == ["mock", "v4", "f16-0.2.0", ""]
    assert next(row for row in mixed["runs"] if row["key"][1] == "v4") == alone["runs"][0]


def test_method_must_match_the_activity(world):
    raw, predict, _ = world
    path = predict("bad", (RULE, [raw]))
    rows = list(read_jsonl(path, Relation))
    for method, message in (("LLM", "does not match"), ("STRUCTURED_API", "not an extracted relation")):
        write_jsonl(path, [row.model_copy(update={"method": method}) for row in rows])
        with pytest.raises(ValueError, match=message):
            run.load_predictions(path)
