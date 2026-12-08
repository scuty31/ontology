from decimal import Decimal
import json

from kgraph.extract.run import _pending_cost, collect_batch, submit_batch


def test_t11_batch_budget_mapping_collection(harness, client, chunk_factory, reply):
    chunks = [chunk_factory(i) for i in range(3)]
    refused, code = submit_batch(harness(client=client, budget="0.0001"), chunks, 1)
    assert code == 2 and refused["calls"] == 0
    extractor = harness(client=client)
    batches = client.messages.batches
    batches.create.return_value = {"id": "batch_test"}
    summary, code = submit_batch(extractor, chunks, 1)
    assert code == 0 and summary["submitted_chunks"] == 3
    requests = batches.create.call_args.kwargs["requests"]
    assert [r["custom_id"] for r in requests] == ["c000000", "c000001", "c000002"]
    assert requests[0]["params"] == extractor.request(chunks[0], extractor.estimate(chunks[0])[1])
    assert not extractor.ledger.entries()
    metadata = json.loads((extractor.cache_root / "batches" / "batch_test.json").read_bytes())
    assert list(metadata["custom_ids"].values()) == [chunk.chunk_id for chunk in chunks]
    batches.retrieve.return_value = {"processing_status": "ended"}
    batches.results.return_value = [
        {"custom_id": "c000000", "result": {"type": "succeeded", "message": reply(chunks[0])}},
        {"custom_id": "c000001", "result": {"type": "errored"}},
        {"custom_id": "c000002", "result": {"type": "expired"}},
    ]
    collector = harness(client=client)
    collected, code = collect_batch(collector, "batch_test")
    assert code == 0 and collected["failure_counts"] == {"BATCH_ERRORED": 1, "BATCH_EXPIRED": 1}
    row, = collector.ledger.entries()
    assert row["kind"] == "BATCH_RESULT"
    assert Decimal(row["usd"]) == extractor.price.cost(100, 50, batch=True)
    assert collector.cache_path(chunks[0].chunk_id).exists()
    again, code = collect_batch(harness(client=client), "batch_test")
    assert code == 0 and again["calls"] == 0 and len(collector.ledger.entries()) == 1


def test_t11_credit_exhausted_at_submit(harness, client, chunk_factory, api_error):
    client.messages.batches.create.side_effect = api_error(402, kind="billing_error")
    summary, code = submit_batch(harness(client=client), [chunk_factory()], 1)
    assert code == 3 and summary["status"] == "CREDIT_EXHAUSTED" and summary["calls"] == 1
    assert len(summary["remaining_chunks"]) == 1


def test_batch_polls_once_without_results(harness, client, chunk_factory):
    client.messages.batches.create.return_value = {"id": "batch_test"}
    assert submit_batch(harness(client=client), [chunk_factory()], 1)[1] == 0
    client.messages.batches.retrieve.return_value = {"processing_status": "in_progress"}
    summary, code = collect_batch(harness(client=client), "batch_test")
    assert code == 0 and summary["batch_processing_status"] == "in_progress" and summary["calls"] == 1
    client.messages.batches.results.assert_not_called()


def test_batch_unknown_submission_retains_reservation(harness, client, chunk_factory, api_error):
    client.messages.batches.create.side_effect = api_error(529)
    extractor = harness(client=client)
    summary, code = submit_batch(extractor, [chunk_factory()], 1)
    assert code == 1 and summary["calls"] == 1
    assert summary["failure_counts"] == {"BATCH_SUBMISSION_ERROR": 1}
    assert _pending_cost(extractor) > 0

