"""QA supplement for T-76: boundary and failure paths, mock client only."""
from decimal import Decimal
import json
from pathlib import Path

import pytest

from kgraph.extract.run import collect_batch, main, run_sync, submit_batch
from tests.extract.test_llm import _cli_fixture


_DEFAULT_ARTIFACTS = [Path("data/cache/llm_cost_ledger.jsonl"), Path("data/raw/llm")]


def _artifact_state(paths):
    """None when missing, else (st_mtime_ns, st_size). Uses stat only."""
    return [(path.stat().st_mtime_ns, path.stat().st_size) if path.exists() else None for path in paths]


_DEFAULT_ARTIFACTS_AT_COLLECTION = _artifact_state(_DEFAULT_ARTIFACTS)


def test_five_consecutive_api_errors_stop_with_code_1(harness, client, chunk_factory, api_error):
    chunks = [chunk_factory(i) for i in range(7)]
    client.messages.create.side_effect = api_error(400, "bad request")
    extractor = harness(client=client)
    summary, code = run_sync(extractor, chunks, 1)
    assert code == 1 and summary["calls"] == 5 and not extractor.ledger.entries()


def test_alert_exactly_at_threshold_and_not_repeated_across_runs(harness, client, chunk_factory, reply, fake_pricing):
    price = fake_pricing.models[0].model_copy(update={"output_per_mtok": Decimal("1000")})
    pricing = fake_pricing.model_copy(update={"models": [price]})
    extractor = harness(client=client, budget="15", pricing=pricing)
    # reply cost: 100 in * 0.10/M + 100 out * 1000/M = 0.1000100 -> pre-load so total == 150 exactly
    cost = price.cost(100, 100)
    extractor.ledger._append({"kind": "CALL", "usd": str(Decimal(150) - cost)})
    chunk = chunk_factory()
    client.messages.create.return_value = reply(chunk, outputs=100)
    run_sync(extractor, [chunk], 1)
    assert [r["kind"] for r in extractor.ledger.entries()].count("ALERT_50PCT") == 1
    other = harness(client=client, budget="15", pricing=pricing, ledger=extractor.ledger)
    second = chunk_factory(2)
    client.messages.create.return_value = reply(second, outputs=100)
    summary, _ = run_sync(other, [second], 1)
    assert not summary["alert_50pct"]
    assert [r["kind"] for r in other.ledger.entries()].count("ALERT_50PCT") == 1


def test_budget_equal_to_upper_bound_is_allowed(harness, client, chunk_factory, reply):
    chunk = chunk_factory()
    ex = harness(client=client)
    i, o, _ = ex.estimate(chunk)
    client.messages.create.return_value = reply(chunk)
    lim = harness(client=client, budget=ex.price.cost(i, o))
    _, code = run_sync(lim, [chunk], 1)
    assert code == 0 and client.messages.create.call_count == 1


def test_credit_error_during_schema_retry_is_not_retried(harness, client, chunk_factory, reply, api_error):
    chunk = chunk_factory()
    client.messages.create.side_effect = [reply(chunk, valid=False), api_error(402, kind="billing_error")]
    extractor = harness(client=client)
    summary, code = run_sync(extractor, [chunk], 1)
    assert code == 3 and client.messages.create.call_count == 2 and len(extractor.ledger.entries()) == 1


def test_cli_cap_refused_makes_no_call(tmp_path, fake_pricing, client):
    args, ledger, cache, _ = _cli_fixture(tmp_path, fake_pricing)
    ledger.write_text(json.dumps({"kind": "CALL", "usd": "290", "run_id": "x", "chunk_id": "y"}) + "\n")
    assert main([*args, "--budget-usd", "20"], client=client, cache_root=cache) == 4
    assert client.messages.create.call_count == 0


def test_cli_unconfigured_model_rejected_before_call(tmp_path, fake_pricing, client):
    args, ledger, cache, _ = _cli_fixture(tmp_path, fake_pricing)
    args[args.index("--model") + 1] = "not-priced"
    assert main([*args, "--budget-usd", "1"], client=client, cache_root=cache) == 1
    assert client.messages.create.call_count == 0 and not ledger.exists()


def test_cli_requires_budget_for_live(tmp_path, fake_pricing, client):
    args, _, cache, _ = _cli_fixture(tmp_path, fake_pricing)
    with pytest.raises(SystemExit):
        main(args, client=client, cache_root=cache)
    with pytest.raises(SystemExit):
        main([*args, "--budget-usd", "0"], client=client, cache_root=cache)
    assert client.messages.create.call_count == 0


def test_batch_recollect_after_interrupted_marking_does_not_rebill(harness, client, chunk_factory, reply):
    chunk = chunk_factory()
    ex = harness(client=client)
    client.messages.batches.create.return_value = {"id": "batch_q"}
    submit_batch(ex, [chunk], 1)
    client.messages.batches.retrieve.return_value = {"processing_status": "ended"}
    client.messages.batches.results.return_value = [
        {"custom_id": "c000000", "result": {"type": "succeeded", "message": reply(chunk)}}]
    c1 = harness(client=client, ledger=ex.ledger)
    collect_batch(c1, "batch_q")
    path = ex.cache_root / "batches" / "batch_q.json"
    meta = json.loads(path.read_bytes())
    meta["collected"] = False
    path.write_text(json.dumps(meta), encoding="utf-8")
    c2 = harness(client=client, ledger=ex.ledger)
    collect_batch(c2, "batch_q")
    assert len(ex.ledger.entries()) == 1


def test_batch_collect_credit_error_code_3_no_retry(harness, client, chunk_factory, api_error):
    ex = harness(client=client)
    client.messages.batches.create.return_value = {"id": "batch_c"}
    submit_batch(ex, [chunk_factory()], 1)
    client.messages.batches.retrieve.side_effect = api_error(402, kind="billing_error")
    summary, code = collect_batch(harness(client=client, ledger=ex.ledger), "batch_c")
    assert code == 3 and client.messages.batches.retrieve.call_count == 1


def test_batch_submit_auth_error_code_1(harness, client, chunk_factory, api_error):
    client.messages.batches.create.side_effect = api_error(401, "x")
    summary, code = submit_batch(harness(client=client), [chunk_factory()], 1)
    assert code == 1 and client.messages.batches.create.call_count == 1


def test_batch_oversize_and_cap(harness, client, chunk_factory):
    ex = harness(client=client, budget="20")
    ex.ledger._append({"kind": "CALL", "usd": "290"})
    _, code = submit_batch(ex, [chunk_factory()], 1)
    assert code == 4 and client.messages.batches.create.call_count == 0
    ex2 = harness(client=client)
    summary, code = submit_batch(ex2, [chunk_factory(size=40001)], 1)
    assert summary["failure_counts"] == {"CHUNK_TOO_LARGE": 1} and client.messages.batches.create.call_count == 0


def test_no_default_artifacts_created():
    # Compares with the snapshot taken when this module was collected (before any test of this session
    # ran): a test of this session that ran earlier and created or changed the default ledger or cache fails here.
    assert _artifact_state(_DEFAULT_ARTIFACTS) == _DEFAULT_ARTIFACTS_AT_COLLECTION


def test_artifact_state_detects_creation_and_change(tmp_path):
    target = tmp_path / "ledger.jsonl"
    folder = tmp_path / "cache"
    paths = [target, folder]
    before = _artifact_state(paths)
    assert before == [None, None]
    target.write_text("a", encoding="utf-8")
    created = _artifact_state(paths)
    assert created != before
    target.write_text("ab", encoding="utf-8")
    changed = _artifact_state(paths)
    assert changed != created
    folder.mkdir()
    assert _artifact_state(paths) != changed
