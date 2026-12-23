"""T-97 request context, tested only with mock clients and temporary caches."""
import json
import math
from pathlib import Path

import pytest

from kgraph.common.config import Settings
from kgraph.extract.budget import Ledger
from kgraph.extract.llm import ExtractionResult, LlmExtractor, REQUEST_CONTEXT_VERSION
from kgraph.extract.pipeline import run_pipeline
from kgraph.extract.run import collect_batch, load_chunks, main, run_sync, submit_batch
from kgraph.ingest.dart.filings import FilingMeta
from tests.extract.test_llm import _cli_fixture


@pytest.fixture
def filing():
    return FilingMeta(rcept_no="20260331990001", corp_code="12345678", corp_name="(주) 원문 회사",
                      report_nm="[기재정정]사업보고서 (2024.02)", rcept_dt="2026-03-31")


@pytest.fixture
def build(tmp_path, fake_pricing, client):
    def make(filings=None):
        return LlmExtractor(Settings(_env_file=None), "test-a", "v1", client=client,
                            pricing=fake_pricing, ledger=Ledger(tmp_path / "ledger.jsonl"),
                            cache_root=tmp_path / "cache", budget_usd="1", filings=filings)
    return make


def test_exact_header_and_token_estimate(build, chunk_factory, filing):
    chunk = chunk_factory().model_copy(update={"section_title": "(원문) 제목"})
    off = build()
    on = build({filing.rcept_no: filing})
    assert off.request_context is None and on.request_context == REQUEST_CONTEXT_VERSION == "ctx1"
    original = f"chunk_id: {chunk.chunk_id}\n\n{chunk.text}"
    header = ("보고 회사: (주) 원문 회사\n보고서: [기재정정]사업보고서 (2024.02)\n"
              "결산일: 2024-02-29\n섹션: X.1 (원문) 제목\n")
    without = off.request(chunk, 4096)
    with_context = on.request(chunk, 4096)
    assert without["messages"][0]["content"].encode() == original.encode()
    assert with_context["messages"][0]["content"].encode() == (header + original).encode()
    assert {k:v for k,v in without.items() if k != "messages"} == {k:v for k,v in with_context.items() if k != "messages"}
    schema = json.dumps(off.tool, ensure_ascii=False, separators=(",", ":"))
    base = len(off.prompt) + len(schema) + len(chunk.text)
    factor = off.pricing.chars_to_tokens
    assert on.estimate(chunk)[0] - off.estimate(chunk)[0] == math.ceil((base + len(header))*factor) - math.ceil(base*factor)
    assert on.estimate(chunk_factory(size=40001))[2] == "CHUNK_TOO_LARGE"


@pytest.mark.parametrize("report", [None, "분기보고서 (2024.02)", "사업보고서 (2024.13)"])
def test_invalid_context_before_client(build, chunk_factory, filing, client, report):
    chunk = chunk_factory()
    filings = {} if report is None else {filing.rcept_no: filing.model_copy(update={"report_nm": report})}
    ex = build(filings)
    for operation in (lambda: ex.extract(chunk), lambda: ex.request(chunk, 4096), lambda: ex.estimate(chunk)):
        with pytest.raises(ValueError, match=chunk.rcept_no):
            operation()
    with pytest.raises(ValueError, match="1 receipt"):
        run_sync(ex, [chunk], 1)
    with pytest.raises(ValueError, match="1 receipt"):
        submit_batch(ex, [chunk], 1)
    assert not client.mock_calls and not ex.ledger.path.exists()


def test_context_cache_compatibility(build, chunk_factory, filing, client, reply):
    chunk = chunk_factory()
    off, on = build(), build({filing.rcept_no: filing})
    client.messages.create.return_value = reply(chunk)
    off.extract(chunk)
    path = off.cache_path(chunk.chunk_id)
    payload = json.loads(path.read_bytes())
    assert payload.pop("request_context") is None
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert off.cached(chunk.chunk_id).cache_hit
    assert on.cached(chunk.chunk_id) is None
    on.extract(chunk)
    assert json.loads(path.read_bytes())["request_context"] == "ctx1"
    assert on.cached(chunk.chunk_id).cache_hit and off.cached(chunk.chunk_id) is None
    assert client.messages.create.call_count == 2


@pytest.mark.parametrize("enabled", [False, True])
def test_batch_context_compatibility(build, chunk_factory, filing, client, reply, enabled):
    chunk = chunk_factory()
    on, off = build({filing.rcept_no: filing}), build()
    submitted, mismatched = (on, off) if enabled else (off, on)
    client.messages.batches.create.return_value = {"id": "batch_ctx"}
    summary, code = submit_batch(submitted, [chunk], 1)
    assert code == 0 and summary["request_context"] == submitted.request_context
    path = submitted.cache_root / "batches" / "batch_ctx.json"
    metadata = json.loads(path.read_bytes())
    assert metadata["request_context"] == submitted.request_context
    if not enabled:
        del metadata["request_context"]
        path.write_text(json.dumps(metadata), encoding="utf-8")
    with pytest.raises(ValueError, match="configuration"):
        collect_batch(mismatched, "batch_ctx")
    client.messages.batches.retrieve.assert_not_called()
    assert not submitted.cache_path(chunk.chunk_id).exists()
    client.messages.batches.retrieve.return_value = {"processing_status": "ended"}
    client.messages.batches.results.return_value = [{"custom_id": "c000000", "result": {"type": "succeeded", "message": reply(chunk)}}]
    result, code = collect_batch(submitted, "batch_ctx")
    assert code == 0 and result["request_context"] == submitted.request_context
    assert json.loads(submitted.cache_path(chunk.chunk_id).read_bytes())["request_context"] == submitted.request_context


@pytest.mark.parametrize("mode", ["--dry-run", "sync", "batch"])
def test_cli_invalid_context(tmp_path, fake_pricing, filing, client, capsys, mode):
    args, ledger, cache, _ = _cli_fixture(tmp_path, fake_pricing)
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text(json.dumps(filing.model_dump(mode="json") | {"status": "FAILED"}), encoding="utf-8")
    mode_args = [mode] if mode == "--dry-run" else ["--mode", mode, "--budget-usd", "1"]
    assert main([*args,*mode_args,"--request-context","--manifest",str(manifest)], client=client, cache_root=cache) == 1
    assert "1 receipt(s)" in capsys.readouterr().err
    assert not client.mock_calls and not ledger.exists() and not cache.exists()


def test_cli_context_dry_run(tmp_path, fake_pricing, filing, client, capsys):
    args, ledger, cache, _ = _cli_fixture(tmp_path, fake_pricing)
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text(json.dumps(filing.model_dump(mode="json") | {"status": "OK"}), encoding="utf-8")
    assert main([*args,"--dry-run"], client=client, cache_root=cache) == 0
    off = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert main([*args,"--dry-run","--request-context","--manifest",str(manifest)], client=client, cache_root=cache) == 0
    on = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert off["request_context"] is None and on["request_context"] == "ctx1"
    assert on["input_tokens_estimated"] > off["input_tokens_estimated"]
    assert not client.mock_calls and not ledger.exists() and not cache.exists()


def test_pipeline_context_determinism(tmp_path):
    docs = Path("data/normalized/docs")
    manifest = Path("data/normalized/manifests/documents_m2.manifest.jsonl")
    rcept = tmp_path / "receipt.txt"
    rcept.write_text(Path("data/work/t79/gold_rcept_list.txt").read_text(encoding="utf-8-sig").split()[0] + "\n", encoding="utf-8")
    chunks, _ = load_chunks(rcept, docs)
    assert chunks
    cache = tmp_path / "cache"
    folder = cache / "v2" / "claude-haiku-5-5"
    folder.mkdir(parents=True)
    for enabled in (False, True):
        for chunk in chunks:
            result = ExtractionResult(chunk_id=chunk.chunk_id, model="claude-haiku-5-5", prompt_version="v2")
            payload = {"model": result.model, "prompt_version": result.prompt_version,
                       "chunk_id": chunk.chunk_id, "result": result.model_dump(mode="json")}
            if enabled:
                payload["request_context"] = "ctx1"
            (folder / f"{chunk.chunk_id}.json").write_text(json.dumps(payload), encoding="utf-8")
        for suffix in ("a", "b"):
            out = tmp_path / f"{enabled}-{suffix}"
            summary = run_pipeline(rcept, docs, manifest, "claude-haiku-5-5", "v2", out, "t",
                                   cache_root=cache, request_context=enabled)
            assert summary["cached"] == len(chunks) and not summary["missing"]
        left, right = (tmp_path / f"{enabled}-{suffix}" for suffix in ("a", "b"))
        assert {p.relative_to(left): p.read_bytes() for p in left.rglob("*") if p.is_file()} == {
            p.relative_to(right): p.read_bytes() for p in right.rglob("*") if p.is_file()}
        mismatch = run_pipeline(rcept, docs, manifest, "claude-haiku-5-5", "v2", tmp_path / f"mismatch-{enabled}", "t",
                                cache_root=cache, request_context=not enabled)
        assert mismatch["cached"] == 0 and len(mismatch["missing"]) == len(chunks)
