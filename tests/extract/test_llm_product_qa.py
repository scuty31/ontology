"""T-84 QA 보강: 도구 스키마 필드 순서·required·strict 경계."""
import pytest
from pydantic import ValidationError

from kgraph.extract.llm import PROMPTS, _RelationFields, _tool_model, tool_schema


def base(**extra):
    row = {"subject_name": "가", "object_name": "나", "is_anonymous": False, "creditor_name": None, "amount": None,
           "amount_unit_raw": None, "currency": None, "amount_basis": None, "ratio_pct": None,
           "enhancement_type": None, "start_date": None, "end_date": None, "basis_date": None,
           "evidence_text": "근거", "confidence": 0.5}
    return row | extra


def test_missing_product_defaults_none_and_other_required_still_required():
    assert _RelationFields.model_validate(base()).product is None
    row = base()
    row.pop("evidence_text")
    with pytest.raises(ValidationError):
        _RelationFields.model_validate(row)


@pytest.mark.parametrize("bad", [True, 1.5, ["a"], {"a": 1}, b"x"])
def test_non_string_product_rejected(bad):
    with pytest.raises(ValidationError):
        _RelationFields.model_validate(base(product=bad))


@pytest.mark.parametrize("val", ["\t\n", "　"])
def test_unicode_blank_becomes_none(val):
    assert _RelationFields.model_validate(base(product=val)).product is None


def test_extra_key_still_forbidden_and_leading_space_preserved():
    with pytest.raises(ValidationError):
        _RelationFields.model_validate(base(products="x"))
    assert _RelationFields.model_validate(base(product="  양극재 ")).product == "  양극재 "


def test_prompt_file_unchanged_name_and_no_v2():
    assert (PROMPTS / "v1.md").exists() and not (PROMPTS / "v2.md").exists()


def test_schema_required_lacks_product_both_flags():
    for flag in (False, True):
        schema = tool_schema(flag)["input_schema"]
        text = str(schema)
        assert "product" in text
        assert "product" not in schema["required"]
    assert "product" in _tool_model(True).model_json_schema()["$defs"]["ExtractedRelation"]["properties"]
