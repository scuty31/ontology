"""T-79 R2: the offline post-processing runner is deterministic and calls nothing."""
from pathlib import Path

import pytest

from kgraph.extract.pipeline import run_pipeline

LIST = Path("data/work/t79/dev_rcept_list.txt")
CACHE = Path("data/raw/llm/v2/claude-haiku-5-5")
pytestmark = pytest.mark.skipif(not (LIST.is_file() and CACHE.is_dir()), reason="T-79 local data absent")


def _one_doc(tmp_path: Path) -> Path:
    path = tmp_path / "one.txt"
    path.write_text(LIST.read_text().split()[0] + "\n", encoding="utf-8")
    return path


def test_same_input_gives_identical_bytes(tmp_path):
    docs = Path("data/normalized/docs")
    manifest = Path("data/normalized/manifests/documents_m2.manifest.jsonl")
    rcept = _one_doc(tmp_path)
    for name in ("a", "b"):
        run_pipeline(rcept, docs, manifest, "claude-haiku-5-5", "v2", tmp_path / name, "t")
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
