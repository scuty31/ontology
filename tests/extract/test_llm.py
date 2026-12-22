from decimal import Decimal
import json
from pathlib import Path
from shutil import copyfile

import pytest
import yaml

from kgraph.common.config import MissingSettingError
from kgraph.extract.budget import load_pricing
from kgraph.extract.llm import PROMPTS, tool_schema
from kgraph.extract.run import main, run_sync
from kgraph.extract.sections import ParsedDoc, select_chunks


def test_t1_t2_tool_and_prompt():
    allowed = tool_schema()["input_schema"]["$defs"]["ExtractedRelation"]["properties"]
    optional = tool_schema(True)["input_schema"]["$defs"]["ExtractedRelation"]["properties"]
    assert allowed["rel_type"]["enum"] == ["GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO"]
    assert optional["rel_type"]["enum"] == allowed["rel_type"]["enum"] + ["MEMBER_OF_GROUP"]
    assert allowed["amount_basis"]["anyOf"][0]["enum"] == ["LIMIT", "BALANCE", "UNSPECIFIED"]
    assert allowed["enhancement_type"]["anyOf"][0]["enum"] == ["채무보증", "채무인수", "자금보충", "책임준공", "기타"]
    prompt = (PROMPTS / "v1.md").read_text(encoding="utf-8")
    for phrase in ("원문에 없는 관계를 만들지 않는다", "실명을 추정하지 않는다", "HOLDS_SHARES 출력 금지",
                   "원문 그대로 복사", "원문 숫자·단위 그대로", "ISO"):
        assert phrase in prompt


def test_t3_cache(harness, client, chunk_factory, reply, tmp_path, monkeypatch):
    chunk = chunk_factory()
    client.messages.create.return_value = reply(chunk)
    extractor = harness(client=client)
    first = extractor.extract(chunk)
    second = extractor.extract(chunk)
    assert first.status == second.status == "OK" and second.cache_hit
    assert extractor.calls == len(extractor.ledger.entries()) == 1
    another = harness(client=client, model="test-b")
    assert not another.extract(chunk).cache_hit
    from kgraph.extract import llm

    (tmp_path / "v2.md").write_text("다른 프롬프트", encoding="utf-8")
    monkeypatch.setattr(llm, "PROMPTS", tmp_path)
    newer = llm.LlmExtractor(extractor.settings, "test-a", "v2", client=client,
                             pricing=extractor.pricing, ledger=extractor.ledger,
                             cache_root=extractor.cache_root, budget_usd="10")
    assert not newer.extract(chunk).cache_hit
    assert client.messages.create.call_count == len(extractor.ledger.entries()) == 3


def test_t4_invalid_schema_and_continue(harness, client, chunk_factory, reply):
    a, b = chunk_factory(), chunk_factory(2)
    wrong = reply(a)
    wrong["content"][0]["input"]["relations"][0]["rel_type"] = "HOLDS_SHARES"
    client.messages.create.side_effect = [wrong, reply(a, valid=False), reply(b)]
    extractor = harness(client=client)
    summary, code = run_sync(extractor, [a, b], 1)
    assert code == 0 and summary["failure_counts"] == {"SCHEMA_ERROR": 1}
    assert summary["retries"] == 1 and summary["calls"] == 3
    assert not extractor.cache_path(a.chunk_id).exists() and extractor.cache_path(b.chunk_id).is_file()
    assert len(extractor.ledger.entries()) == 3  # invalid but billable replies


@pytest.mark.parametrize(("status", "message", "kind"), [
    (400, "Insufficient Credit Balance", ""), (402, "", "billing_error"),
    (400, "billing rejected", "billing_error"),
])
def test_t6_credit_stops(harness, client, chunk_factory, reply, api_error, status, message, kind):
    chunks = [chunk_factory(i) for i in range(4)]
    client.messages.create.side_effect = [reply(chunks[0]), reply(chunks[1]), api_error(status, message, kind)]
    extractor = harness(client=client)
    summary, code = run_sync(extractor, chunks, 1)
    assert code == 3 and summary["status"] == "CREDIT_EXHAUSTED" and summary["calls"] == 3
    assert summary["remaining_chunks"] == [item.chunk_id for item in chunks[2:]]
    assert len(extractor.ledger.entries()) == 2
    assert all(extractor.cache_path(item.chunk_id).exists() for item in chunks[:2])


def test_t9_unconfigured_model_rejected(harness, fake_pricing):
    shipping = load_pricing()
    haiku, *others = shipping.models
    assert (haiku.family, haiku.model_id, haiku.context_tokens, haiku.max_output_tokens) == (
        "Haiku 5.5", "claude-haiku-5-5", 1000000, 128000)
    assert others and all(item.model_id is item.context_tokens is item.max_output_tokens is None for item in others)
    assert shipping.models[0].price_tier_max_input_tokens == 100000
    with pytest.raises(ValueError):
        harness(pricing=shipping)
    for field in ("context_tokens", "max_output_tokens"):
        invalid_model = fake_pricing.models[0].model_copy(update={field: None})
        with pytest.raises(ValueError):
            harness(pricing=fake_pricing.model_copy(update={"models": [invalid_model]}))


def test_t10_large_chunk_and_truncation(harness, client, chunk_factory, reply):
    chunk = chunk_factory(size=15085)
    client.messages.create.return_value = reply(chunk, stop="max_tokens")
    extractor = harness(client=client)
    result = extractor.extract(chunk)
    assert [call.kwargs["max_tokens"] for call in client.messages.create.call_args_list] == [8192, 16384]
    assert all(chunk.text in call.kwargs["messages"][0]["content"] for call in client.messages.create.call_args_list)
    assert result.failure_reason == "TRUNCATED" and result.attempts == 2
    assert extractor.extract(chunk_factory(2, 40001)).failure_reason == "CHUNK_TOO_LARGE"
    assert client.messages.create.call_count == 2


@pytest.mark.parametrize(("field", "value", "reason", "calls"), [
    ("max_output_tokens", 8192, "TRUNCATED", 1),
    ("context_tokens", 1000, "CONTEXT_LIMIT", 0),
    ("price_tier_max_input_tokens", 1000, "PRICE_TIER_EXCEEDED", 0),
])
def test_t10_model_limits(harness, client, chunk_factory, reply, fake_pricing, field, value, reason, calls):
    chunk = chunk_factory(size=15085)
    price = fake_pricing.models[0].model_copy(update={field: value})
    client.messages.create.return_value = reply(chunk, stop="max_tokens")
    extractor = harness(client=client, pricing=fake_pricing.model_copy(update={"models": [price]}))
    assert extractor.extract(chunk).failure_reason == reason
    assert client.messages.create.call_count == calls


def test_t12_missing_key(harness, chunk_factory):
    with pytest.raises(MissingSettingError):
        harness().extract(chunk_factory())


def test_t13_usage_and_summary(harness, client, chunk_factory, reply):
    chunks = [chunk_factory(i) for i in range(2)]
    responses = [reply(chunks[0], inputs=200, outputs=100), reply(chunks[1], inputs=300, outputs=150)]
    responses[0]["usage"]["cache_creation_input_tokens"] = 20
    responses[1]["usage"]["cache_read_input_tokens"] = 30
    client.messages.create.side_effect = responses
    extractor = harness(client=client)
    summary, code = run_sync(extractor, chunks, 2)
    assert code == 0 and summary["input_tokens"] == 550 and summary["output_tokens"] == 250
    assert summary["mean_tokens_per_document"] == 400
    assert Decimal(summary["cost_usd"]) == extractor.price.cost(550, 250)
    assert summary["completed_chunks"] == [chunk.chunk_id for chunk in chunks]


def test_t14_api_error_retries_and_auth(harness, client, chunk_factory, reply, api_error):
    chunks = [chunk_factory(i) for i in range(4)]
    client.messages.create.side_effect = [api_error(429), reply(chunks[0]), *[api_error(529)]*3,
                                          api_error(401, "should not be logged"), reply(chunks[3])]
    extractor = harness(client=client)
    summary, code = run_sync(extractor, chunks, 1)
    assert code == 1 and summary["calls"] == 6 and summary["retries"] == 3
    assert summary["failure_counts"] == {"API_ERROR": 1, "AUTH_ERROR": 1}
    assert len(extractor.ledger.entries()) == 1


def _cli_fixture(tmp_path, fake_pricing):
    fixture = Path(__file__).parents[1] / "fixtures" / "extract" / "filing.json"
    docs = tmp_path / "docs"
    docs.mkdir()
    copyfile(fixture, docs / "20260331990001.json")
    receipts = tmp_path / "receipts"
    receipts.write_text("20260331990001\n", encoding="utf-8")
    price = tmp_path / "prices.yaml"
    price.write_text(yaml.safe_dump(fake_pricing.model_dump(mode="json"), allow_unicode=True), encoding="utf-8")
    ledger = tmp_path / "usage.jsonl"
    cache = tmp_path / "llm"
    args = ["--rcept-list", str(receipts), "--docs-dir", str(docs), "--pricing", str(price),
            "--model", "test-a", "--ledger", str(ledger)]
    return args, ledger, cache, fixture


def test_t6_cli_credit_summary(tmp_path, fake_pricing, capsys, client, api_error, reply):
    args, ledger, cache, fixture = _cli_fixture(tmp_path, fake_pricing)
    chunks = select_chunks(ParsedDoc.model_validate_json(fixture.read_bytes()))
    client.messages.create.side_effect = [
        reply(chunks[0]), reply(chunks[1]), api_error(402, kind="billing_error"),
    ]
    assert main([*args, "--budget-usd", "1"], client=client, cache_root=cache) == 3
    captured = capsys.readouterr()
    assert "Anthropic credit exhausted" in captured.err
    assert "recharge" not in captured.err.casefold()
    summary = json.loads(next((cache / "runs").glob("*.json")).read_bytes())
    assert summary["status"] == "CREDIT_EXHAUSTED" and len(summary["remaining_chunks"]) == 3
    assert len(ledger.read_text().splitlines()) == 2


def test_t15_dry_run_has_no_ledger_or_client(tmp_path, fake_pricing, capsys):
    args, ledger, cache, _ = _cli_fixture(tmp_path, fake_pricing)
    code = main([*args, "--dry-run"], cache_root=cache)
    output = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert code == 0 and output["chunks"] == 5 and output["input_tokens_estimated"] > 0
    assert Decimal(output["batch_upper_usd"]) == Decimal(output["sync_upper_usd"]) / 2
    assert not ledger.exists() and not cache.exists()

