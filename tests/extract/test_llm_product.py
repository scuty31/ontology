"""T-84: optional F-15 field `product` (mock only, no live calls)."""
from copy import deepcopy

import pytest

from kgraph.extract import postprocess as pp
from kgraph.extract.llm import PROMPTS, _RelationFields, _tool_model, tool_schema
from kgraph.extract.sections import Chunk
from kgraph.ingest.dart.filings import FilingMeta

ORIGINAL_FIELDS = [
    "subject_name", "object_name", "is_anonymous", "creditor_name", "amount", "amount_unit_raw",
    "currency", "amount_basis", "ratio_pct", "enhancement_type", "start_date", "end_date",
    "basis_date", "evidence_text", "confidence",
]


def supply_row(**extra):
    row = {"rel_type": "SUPPLIES_TO", "subject_name": "가상 공급사", "object_name": "가상 매출처",
           "is_anonymous": False, "creditor_name": None, "amount": None, "amount_unit_raw": None,
           "currency": None, "amount_basis": None, "ratio_pct": 12.5, "enhancement_type": None,
           "start_date": None, "end_date": None, "basis_date": None,
           "evidence_text": "가상 공급사는 가상 매출처에 부품을 납품한다", "confidence": 0.8}
    return row | extra


def reply_with(chunk, reply, row):
    response = reply(chunk)
    response["content"][0]["input"]["relations"] = [row]
    return response


def test_t1_schema_optional():
    for flag in (False, True):
        item = tool_schema(flag)["input_schema"]["$defs"]["ExtractedRelation"]
        assert "product" in item["properties"] and "product" not in item["required"]
        assert {t.get("type") for t in item["properties"]["product"]["anyOf"]} == {"string", "null"}
    assert list(item["properties"]).index("product") == list(item["properties"]).index("ratio_pct") + 1


def test_t2_blank_to_none_and_verbatim():
    def supply_row(**extra):
        row = globals()["supply_row"](**extra)
        row.pop("rel_type")
        return row

    assert _RelationFields.model_validate(supply_row(product="")).product is None
    assert _RelationFields.model_validate(supply_row(product="   ")).product is None
    raw = " 2차전지용 양극재, 음극재 \n(비고) "
    assert _RelationFields.model_validate(supply_row(product=raw)).product == raw
    with pytest.raises(ValueError):
        _RelationFields.model_validate(supply_row(product=123))


@pytest.mark.parametrize("flag", [False, True])
def test_t3_any_rel_type_passes(flag):
    model = _tool_model(flag)
    rels = [supply_row(rel_type="GUARANTEES", product="무관 값")]
    if flag:
        rels.append(supply_row(rel_type="MEMBER_OF_GROUP", product="무관 값"))
    parsed = model.model_validate({"chunk_id": "c", "relations": rels})
    assert all(r.product == "무관 값" for r in parsed.relations)


def test_t4_prompt_line():
    lines = (PROMPTS / "v1.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 10
    hit = [line for line in lines if "product" in line]
    assert len(hit) == 1
    for phrase in ("원문 표기 그대로", "요약·번역·분류 금지", "그 칸 그대로", "null"):
        assert phrase in hit[0]
    assert lines[0].startswith("사업보고서 청크에서") and lines[-1].startswith("chunk_id는")


def test_t5_mock_responses(harness, client, chunk_factory, reply):
    chunk = chunk_factory()
    client.messages.create.return_value = reply_with(chunk, reply, supply_row(product="2차전지 소재 / 장비"))
    result = harness(client=client).extract(chunk)
    assert result.status == "OK" and result.attempts == 1 and client.messages.create.call_count == 1
    assert result.relations[0]["product"] == "2차전지 소재 / 장비"

    chunk2 = chunk_factory(2)
    client.messages.create.reset_mock()
    client.messages.create.return_value = reply_with(chunk2, reply, supply_row())
    result = harness(client=client).extract(chunk2)
    assert result.status == "OK" and client.messages.create.call_count == 1
    assert "product" in result.relations[0] and result.relations[0]["product"] is None

    for index, blank in enumerate(("", "  "), 3):
        c = chunk_factory(index)
        client.messages.create.return_value = reply_with(c, reply, supply_row(product=blank))
        out = harness(client=client).extract(c)
        assert out.status == "OK" and out.relations[0]["product"] is None

    c = chunk_factory(5)
    client.messages.create.return_value = reply_with(c, reply, supply_row(rel_type="GUARANTEES", product="무관"))
    out = harness(client=client).extract(c)
    assert out.status == "OK" and out.relations[0]["product"] == "무관"

    bad = chunk_factory(6)
    client.messages.create.reset_mock()
    client.messages.create.return_value = reply_with(bad, reply, supply_row(product=123))
    out = harness(client=client).extract(bad)
    assert out.status == "FAILED" and out.failure_reason == "SCHEMA_ERROR"
    assert out.attempts == 2 and client.messages.create.call_count == 2  # retried once


def test_t6_field_names_and_order():
    names = list(_RelationFields.model_fields)
    assert len(names) == 16
    expected = ORIGINAL_FIELDS[:]
    expected.insert(expected.index("ratio_pct") + 1, "product")
    assert names == expected
    assert [n for n in names if n != "product"] == ORIGINAL_FIELDS
    assert _RelationFields.model_config["extra"] == "forbid" and _RelationFields.model_config["strict"]


def test_t7_postprocess_keeps_product_for_supplies_only(tmp_path):
    import hashlib
    from datetime import date
    from types import SimpleNamespace
    from unittest.mock import Mock

    from kgraph.extract.llm import ExtractionResult

    text = "공시\n본문 발췌 " + "가" * 600
    chunk = Chunk(chunk_id="chunk.1", rcept_no="20260331000001", section_id="XI", section_title="가상 공시",
                  text=text, char_start=0, char_end=len(text), target_rel_types=["GUARANTEES"],
                  text_sha1=hashlib.sha1(text.encode()).hexdigest())
    filing = FilingMeta(rcept_no=chunk.rcept_no, corp_code="00000001", corp_name="가상 공급사",
                        report_nm="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 31))
    resolver = Mock()
    resolver.resolve.side_effect = lambda ref, **_: SimpleNamespace(
        entity_id={"가상 공급사": "00000001", "가상 매출처": "00000002"}.get(ref.name_raw, "UNR:example"),
        score=1, kind="ORG", name_clean=ref.name_raw)
    evidence = text[3:20]
    rows = [supply_row(product="양극재", evidence_text=evidence),
            supply_row(rel_type="GUARANTEES", product="버려질 값", evidence_text=evidence,
                       amount=10, amount_unit_raw="원", amount_basis="LIMIT", ratio_pct=None)]
    validated = _tool_model(False).model_validate({"chunk_id": chunk.chunk_id, "relations": rows})
    dumped = validated.model_dump(mode="json")["relations"]
    result = ExtractionResult(chunk_id=chunk.chunk_id, model="mock", prompt_version="v1", relations=deepcopy(dumped))
    out = pp.postprocess([result], {chunk.chunk_id: chunk}, resolver, pp.load_policy(),
                         filings={filing.rcept_no: filing})
    by_type = {r.rel_type: r for r in out.relations}
    assert by_type["SUPPLIES_TO"].props["product"] == "양극재"
    if "GUARANTEES" in by_type:
        assert "product" not in by_type["GUARANTEES"].props
