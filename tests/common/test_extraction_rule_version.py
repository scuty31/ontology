"""T-119 R1: extraction activity IDs and version combinations (spec 17.2-17.4)."""
import hashlib
import json

import pytest
from pydantic import ValidationError

from kgraph.common.ids import make_extraction_id
from kgraph.common.models import ExtractionActivity
from kgraph.extract.llm import ExtractionResult

PIPE, RULE = "f16-0.2.0", "rules-0.1.0"


def ext(text):
    return "ext:" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


@pytest.mark.parametrize(("args", "source"), [
    (("m", "v4", PIPE), f"m|v4|{PIPE}"),
    (("m", "v4", PIPE, None), f"m|v4|{PIPE}"),
    (("m", "cols1", PIPE, RULE), f"m|cols1|{PIPE}|{RULE}"),
    ((None, None, PIPE, RULE), f"||{PIPE}|{RULE}"),
])
def test_id_formula(args, source):
    assert make_extraction_id(*args) == ext(source)


@pytest.mark.parametrize("args", [
    ("m|x", "p", PIPE), ("m", "p|x", PIPE), ("m", "p", "f|x"), (None, None, PIPE, "r|x")])
def test_separator_is_rejected(args):
    with pytest.raises(ValueError):
        make_extraction_id(*args)


@pytest.mark.parametrize(("model", "prompt", "rule", "valid"), [
    (None, None, RULE, True), ("m", "p", RULE, True), ("m", "p", None, True),
    (None, None, None, False), ("m", None, None, False), (None, "p", None, False),
    ("m", None, RULE, False), (None, "p", RULE, False),
    ("", "", RULE, False), ("m", "p", "", False), ("m|n", "p", None, False), (None, None, "r|s", False),
])
def test_only_three_combinations(model, prompt, rule, valid):
    def activity():
        return ExtractionActivity(extraction_id="ext:1", model_id=model, prompt_version=prompt,
                                  pipeline_version=PIPE, rule_version=rule)

    def result():
        return ExtractionResult(chunk_id="c", model=model, prompt_version=prompt, rule_version=rule)

    for build in (activity, result):
        if valid:
            assert build().rule_version == rule
        else:
            with pytest.raises(ValidationError):
                build()


def test_cache_payload_has_no_rule_version_and_old_cache_is_readable(tmp_path):
    from kgraph.common.config import Settings
    from kgraph.extract.llm import LlmExtractor

    extractor = LlmExtractor(Settings(_env_file=None), "claude-haiku-5-5", "v4", client=object(),
                             cache_root=tmp_path)
    extractor.save_success({"content": []}, extractor._result("chunk.1"))
    payload = json.loads(extractor.cache_path("chunk.1").read_text(encoding="utf-8"))
    assert "rule_version" not in payload and "rule_version" not in payload["result"]
    assert extractor.cached("chunk.1").rule_version is None
