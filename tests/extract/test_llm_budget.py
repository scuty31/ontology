from decimal import Decimal

import pytest

from kgraph.extract.run import run_sync


def test_t5_budget_stops_before_first_or_third_call(harness, client, chunk_factory, reply):
    chunks = [chunk_factory(i) for i in range(3)]
    exemplar = harness(client=client)
    inputs, outputs, _ = exemplar.estimate(chunks[0])
    price = exemplar.price.cost(inputs, outputs)
    blocked, code = run_sync(harness(client=client, budget=price / 2), chunks, 1)
    assert code == 2 and blocked["calls"] == 0 and not exemplar.ledger.path.exists()
    client.messages.create.side_effect = [reply(chunk, inputs=inputs, outputs=outputs) for chunk in chunks]
    limited = harness(client=client, budget=price * 2)
    stopped, code = run_sync(limited, chunks, 1)
    assert code == 2 and stopped["calls"] == len(limited.ledger.entries()) == 2
    assert stopped["remaining_chunks"] == [chunks[-1].chunk_id]


def test_t5_retry_cost_is_checked(harness, client, chunk_factory, reply):
    chunk = chunk_factory()
    exemplar = harness(client=client)
    inputs, outputs, _ = exemplar.estimate(chunk)
    client.messages.create.return_value = reply(chunk, inputs=inputs, outputs=outputs, valid=False)
    limited = harness(client=client, budget=exemplar.price.cost(inputs, outputs))
    summary, code = run_sync(limited, [chunk], 1)
    assert code == 2 and summary["calls"] == len(limited.ledger.entries()) == 1


def test_t7_cumulative_alert_is_written_once(harness, client, chunk_factory, reply, fake_pricing, caplog):
    price = fake_pricing.models[0].model_copy(update={"output_per_mtok": Decimal("1000")})
    pricing = fake_pricing.model_copy(update={"models": [price]})
    extractor = harness(client=client, budget="15", pricing=pricing)
    extractor.ledger._append({"kind": "CALL", "usd": "149.90"})
    chunks = [chunk_factory(i) for i in range(2)]
    client.messages.create.side_effect = [reply(chunk, outputs=150) for chunk in chunks]
    summary, code = run_sync(extractor, chunks, 1)
    assert code == 0 and summary["alert_50pct"] and summary["calls"] == 2
    assert [row["kind"] for row in extractor.ledger.entries()] == ["CALL","CALL","ALERT_50PCT","CALL"]
    assert extractor.ledger.alert_path.is_file() and "cumulative spend" in caplog.text


def test_t8_cumulative_budget_refused(harness, client, chunk_factory):
    extractor = harness(client=client, budget="20")
    extractor.ledger._append({"kind": "CALL", "usd": "290"})
    summary, code = run_sync(extractor, [chunk_factory()], 1)
    assert code == 4 and summary["status"] == "CAP_REFUSED" and summary["calls"] == 0


def test_t10_truncation_retry_uses_larger_upper_bound(harness, client, chunk_factory, reply):
    chunk = chunk_factory(size=15085)
    example = harness(client=client)
    inputs, outputs, _ = example.estimate(chunk)
    client.messages.create.return_value = reply(chunk, inputs=inputs, outputs=outputs, stop="max_tokens")
    extractor = harness(client=client, budget=example.price.cost(inputs, outputs*2))
    summary, code = run_sync(extractor, [chunk], 1)
    assert code == 2 and summary["calls"] == 1


def test_usage_write_failure_stops_without_second_call(harness, client, chunk_factory, reply, monkeypatch):
    chunks = [chunk_factory(i) for i in range(2)]
    extractor = harness(client=client)
    client.messages.create.return_value = reply(chunks[0])

    def broken(_row):
        raise OSError("cannot append")

    monkeypatch.setattr(extractor.ledger, "_append", broken)
    with pytest.raises(OSError):
        run_sync(extractor, chunks, 1)
    assert client.messages.create.call_count == 1
    assert not extractor.cache_path(chunks[0].chunk_id).exists()

