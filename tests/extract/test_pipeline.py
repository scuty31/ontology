"""T-79 R2: the offline post-processing runner is deterministic and calls nothing."""
from pathlib import Path

import pytest

from kgraph.extract.pipeline import run_pipeline

LIST = Path("data/work/t79/dev_rcept_list.txt")
pytestmark = pytest.mark.skipif(not LIST.is_file(), reason="T-79 local list absent")


def _one_doc(tmp_path: Path) -> Path:
    path = tmp_path / "one.txt"
    path.write_text(LIST.read_text().split()[0] + "\n", encoding="utf-8")
    return path


def _mock_cache(tmp_path: Path, rcept: Path) -> Path:
    """Synthetic cache (no real ledger or cache is read): the first chunk carries one candidate relation."""
    import json
    from kgraph.extract.llm import ExtractionResult
    from kgraph.extract.run import load_chunks
    root = tmp_path / "mock_cache"
    folder = root / "v2" / "claude-haiku-5-5"
    folder.mkdir(parents=True)
    chunks, _ = load_chunks(rcept, Path("data/normalized/docs"))
    for number, chunk in enumerate(chunks):
        relations = []
        if number == 0:
            relations = [{
                "subject_name": "삼성전자", "object_name": "현대자동차", "is_anonymous": False,
                "creditor_name": None, "amount": None, "amount_unit_raw": None, "currency": None,
                "amount_basis": None, "ratio_pct": None, "product": None, "enhancement_type": "채무보증",
                "start_date": None, "end_date": None, "basis_date": None,
                "evidence_text": chunk.text.strip()[:40], "confidence": 0.9, "rel_type": "GUARANTEES"}]
        result = ExtractionResult(chunk_id=chunk.chunk_id, model="claude-haiku-5-5", prompt_version="v2",
                                  status="OK", relations=relations)
        payload = {"model": "claude-haiku-5-5", "prompt_version": "v2", "chunk_id": chunk.chunk_id,
                   "allow_member_of_group": False, "result": result.model_dump(mode="json")}
        (folder / f"{chunk.chunk_id}.json").write_text(json.dumps(payload), encoding="utf-8")
    return root


def test_same_input_gives_identical_bytes(tmp_path):
    docs = Path("data/normalized/docs")
    manifest = Path("data/normalized/manifests/documents_m2.manifest.jsonl")
    rcept = _one_doc(tmp_path)
    cache = _mock_cache(tmp_path, rcept)
    for name in ("a", "b"):
        summary = run_pipeline(rcept, docs, manifest, "claude-haiku-5-5", "v2", tmp_path / name, "t",
                               cache_root=cache)
        assert summary["missing"] == []
    rows = (tmp_path / "a" / "relations" / "llm_t.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(rows) >= 1 and "UNR:" not in rows[0]
    for kind in ("relations", "evidence", "entities", "extraction_activities"):
        left = (tmp_path / "a" / kind / "llm_t.jsonl").read_bytes()
        assert left == (tmp_path / "b" / kind / "llm_t.jsonl").read_bytes()
    assert (tmp_path / "a" / "postprocess_report_t.json").read_bytes() == (
        tmp_path / "b" / "postprocess_report_t.json").read_bytes()


def test_missing_cache_is_reported_not_called(tmp_path):
    docs = Path("data/normalized/docs")
    manifest = Path("data/normalized/manifests/documents_m2.manifest.jsonl")
    summary = run_pipeline(_one_doc(tmp_path), docs, manifest, "claude-haiku-5-5", "v2", tmp_path / "o", "t",
                           cache_root=tmp_path / "empty")
    assert summary["cached"] == 0 and len(summary["missing"]) == summary["chunks"]


# ----- T-119: --source rules
DOCS = Path("data/normalized/docs")
MANIFEST = Path("data/normalized/manifests/documents_m2.manifest.jsonl")
OUTPUTS = [f"{kind}/llm_t.jsonl" for kind in ("relations", "evidence", "entities", "extraction_activities")] + [
    "review_queue.jsonl", "postprocess_report_t.json", "rules_pending_t.jsonl", "rules_report_t.json"]


@pytest.fixture
def no_llm(monkeypatch):
    """Creating an extractor or any Anthropic client fails the test (R10)."""
    import anthropic
    from kgraph.extract import llm, pipeline

    def refuse(*_, **__):
        raise AssertionError("an LLM client was created")

    monkeypatch.setattr(pipeline, "LlmExtractor", refuse)
    monkeypatch.setattr(llm.LlmExtractor, "__init__", refuse)
    for name in ("Anthropic", "AsyncAnthropic"):
        monkeypatch.setattr(anthropic, name, refuse)


def _rules(tmp_path, out):
    from kgraph.extract.pipeline import main
    return main(["--source", "rules", "--rcept-list", str(_one_doc(tmp_path)), "--docs-dir", str(DOCS),
                 "--manifest", str(MANIFEST), "--out-dir", str(out), "--tag", "t"])


def test_rules_run_creates_no_client_and_is_deterministic(tmp_path, no_llm):
    import json
    for name in ("a", "b"):
        assert _rules(tmp_path, tmp_path / name) == 0
    for name in OUTPUTS:
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes(), name
    report = json.loads((tmp_path / "a" / "rules_report_t.json").read_text(encoding="utf-8"))
    counts = report["table_counts"]
    assert set(counts) == {"READ", "AMBIGUOUS", "UNSUPPORTED_SHAPE", "IRRELEVANT"}
    assert sum(counts.values()) == report["tables"] > 0
    pending = (tmp_path / "a" / "rules_pending_t.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(pending) == counts["AMBIGUOUS"] + counts["UNSUPPORTED_SHAPE"]
    assert sum(report["skipped_rows_by_reason"].values()) == len(report["skipped_rows"])
    assert report["guarantee_kind_unstated"] >= 0
    assert len(report["owner_default_with_heading"]) <= report["owner_tables_by_source"].get("DEFAULT", 0)


def test_rules_report_lists_how_the_other_side_was_found():
    from kgraph.extract.pipeline import rules_report
    from kgraph.extract.rules import extract_rules
    from tests.extract.test_rules import SELL, chunk
    here = chunk(f"[수출]\n{SELL}", "II.4")
    out = extract_rules(here, filer_name="가상전자㈜", section_chunks=[here])
    report = rules_report({here.chunk_id: out}, {here.chunk_id: "II.4"})
    assert report["owner_tables_by_source"] == {"DEFAULT": 1} and report["owner_from_heading"] == []
    assert [(row["table_index"], row["heading"]) for row in report["owner_default_with_heading"]] == [(0, "수출")]


def test_the_no_client_check_would_notice_a_client(tmp_path, no_llm):
    with pytest.raises(AssertionError, match="LLM client"):
        run_pipeline(_one_doc(tmp_path), DOCS, MANIFEST, "claude-haiku-5-5", "v2", tmp_path / "o", "t",
                     cache_root=tmp_path / "empty")


@pytest.mark.parametrize("extra", [["--source", "rules", "--model", "m"], ["--source", "rules", "--prompt-version", "v4"],
                                   ["--source", "rules", "--request-context"], ["--model", "m"],
                                   ["--prompt-version", "v4"], []])
def test_model_and_prompt_belong_to_the_llm_source(tmp_path, extra, no_llm):
    from kgraph.extract.pipeline import main
    with pytest.raises(SystemExit) as stopped:
        main(["--rcept-list", "x", "--out-dir", str(tmp_path / "o"), "--tag", "t", *extra])
    assert stopped.value.code == 2 and not (tmp_path / "o").exists()
