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
