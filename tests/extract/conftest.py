from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import Mock

import anthropic
import pytest

from kgraph.common.config import Settings
from kgraph.extract.budget import Ledger, load_pricing
from kgraph.extract.llm import LlmExtractor, TOOL_NAME
from kgraph.extract.sections import Chunk


@pytest.fixture(autouse=True)
def no_anthropic_network(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    def blocked(*args, **kwargs):
        pytest.fail("Attempted to create a live Anthropic client")

    monkeypatch.setattr(anthropic, "Anthropic", blocked)


@pytest.fixture
def chunk_factory():
    def make(index=1, size=10):
        import hashlib

        text = "가" * size
        return Chunk(chunk_id=f"test.1_{index}", rcept_no="20260331990001", section_id="X.1",
                     section_title="가상 보고서", text=text, char_start=0, char_end=size,
                     text_sha1=hashlib.sha1(text.encode()).hexdigest(), target_rel_types=["GUARANTEES"])
    return make


@pytest.fixture
def fake_pricing():
    pricing = load_pricing()
    first = pricing.models[0].model_copy(update={"model_id": "test-a", "max_output_tokens": 16384,
                                                 "context_tokens": 300000})
    other = first.model_copy(update={"model_id": "test-b"})
    return pricing.model_copy(update={"models": [first, other]})


@pytest.fixture
def harness(tmp_path, fake_pricing):
    def build(*, client=None, budget="10", pricing=None, model="test-a", ledger=None):
        return LlmExtractor(Settings(_env_file=None), model, "v1", client=client, pricing=pricing or fake_pricing,
                            ledger=ledger or Ledger(tmp_path / "cost.jsonl"), cache_root=tmp_path / "cache",
                            budget_usd=budget, wait=lambda _: None)
    return build


@pytest.fixture
def reply():
    payload = json.loads((Path(__file__).parents[1] / "fixtures" / "extract" / "llm" /
                          "guarantee.json").read_text(encoding="utf-8"))

    def make(chunk, *, inputs=100, outputs=50, stop="tool_use", valid=True):
        return {"id": "msg_test_1", "stop_reason": stop,
                "usage": {"input_tokens": inputs, "output_tokens": outputs},
                "content": [{"type": "tool_use", "name": TOOL_NAME,
                             "input": {"chunk_id": chunk.chunk_id, "relations": [deepcopy(payload)]}}] if valid else []}
    return make


@pytest.fixture
def client():
    return Mock()


@pytest.fixture
def api_error():
    class MockError(Exception):
        def __init__(self, status, message="", kind=""):
            super().__init__(message)
            self.status_code = status
            self.body = {"error": {"type": kind, "message": message}}
    return MockError

