"""T-123 QA (qa-tester): independent samples and rule-breaking cases for F-19."""

import copy
import csv
import pathlib

import pytest

from kgraph.agent.verifier import EvidenceVerifier
from kgraph.common.models import Evidence

SAMPLES = pathlib.Path(__file__).parents[1] / "fixtures" / "agent" / "verifier_samples.csv"
with SAMPLES.open(encoding="utf-8", newline="") as handle:
    ROWS = list(csv.DictReader(handle))

# The fragment of each fact sample that must survive in some returned claim.
FACT_FRAGMENTS = {
    "F01": "공급합니다", "F02": "최대주주는", "F03": "34.5%", "F04": "종속회사임", "F05": "주요 고객사다",
    "F06": "1200억원", "F07": "타래금속", "F08": "가설입니다", "F09": "손실을 냈습니다", "F10": "500억원",
    "F11": "부도가 났습니다", "F12": "300억원", "F13": "합병을 결정했습니다", "F14": "최대주주입니다",
    "F15": "베어링을 납품합니다",
}


def test_sample_composition():
    labels = [row["label"] for row in ROWS]
    assert (labels.count("fact"), labels.count("nonfact")) == (15, 15)


@pytest.mark.parametrize("row", [r for r in ROWS if r["label"] == "fact"], ids=lambda r: r["sample_id"])
def test_no_missed_fact(row):
    claims = EvidenceVerifier().split_claims(row["markdown"])
    assert any(FACT_FRAGMENTS[row["sample_id"]] in claim.text for claim in claims)


@pytest.fixture
def registry():
    return {"ev:a": Evidence(
        evidence_id="ev:a", source_type="DART_DOC", rcept_no=None, report_name=None, rcept_dt=None,
        bsns_year=None, api_endpoint=None, doc_locator=None, snippet=None, url=None,
    )}


@pytest.mark.parametrize("broken", [
    "[rel:x]", "(ev:b)", "[ev:b", "ev:b", "[EV:b]", "[ ev:b]", "[근거 ev:b]", "【ev:b】",
])
@pytest.mark.parametrize("template", ["가람은 샀다 [ev:a]{}", "가람은 샀다 {}[ev:a]"])
def test_broken_citation_next_to_valid_one(template, broken, registry):
    verifier = EvidenceVerifier()
    result = verifier.verify(verifier.split_claims(template.format(broken)), registry)
    assert not result.passed and result.unknown_ids


@pytest.mark.parametrize("answer", ["", "   \n\n", "---\n***\n___", "\r\n"])
def test_empty_input(answer):
    verifier = EvidenceVerifier()
    assert verifier.split_claims(answer) == []
    assert verifier.verify([], {}).passed


def test_empty_registry_fails_cited_claim():
    verifier = EvidenceVerifier()
    result = verifier.verify(verifier.split_claims("가람은 샀다 [ev:a]."), {})
    assert not result.passed and result.unknown_ids == ["ev:a"]


@pytest.mark.parametrize("answer", [
    "가람은 샀다. 이 답변은 투자 권유가 아닙니다.",
    "이 답변은 투자 권유가 아닙니다. 가람은 샀다.",
    "가람은 부도가 났지만 원인은 공시 데이터에서 확인되지 않습니다.",
    "가람은 부도가 났고 원인은 공시 데이터에서 확인되지 않습니다.",
    "가람 매출 3억이 늘었다는 가설은 공시 근거 없음",
    "## 가람 직원 2024명",
    "## 1. 가람이 나래를 인수했다",
    "다음은 (주)가람 결과입니다.",
])
def test_uncited_fact_is_reported(answer):
    verifier = EvidenceVerifier()
    assert not verifier.verify(verifier.split_claims(answer), {}).passed


@pytest.mark.parametrize("sentence", [
    "가람의 지분은 3.5%입니다.",
    "가람은 2023.12.27. 인수했습니다.",
    "(주)가람은 샀습니다.",
    "Gaon Co., Ltd.는 샀습니다.",
    "Gaon Inc. 와 Sol Corp. 는 거래했습니다.",
])
def test_no_false_boundary(sentence):
    answer = f"{sentence} 나래는 팔았습니다."
    texts = [claim.text for claim in EvidenceVerifier().split_claims(answer)]
    assert texts == [sentence, "나래는 팔았습니다."]


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["sample_id"])
def test_substring_deterministic_and_unmutated(row, registry):
    verifier = EvidenceVerifier()
    claims = verifier.split_claims(row["markdown"])
    assert all(claim.text in row["markdown"] for claim in claims)
    before = copy.deepcopy((claims, registry))
    assert verifier.verify(claims, registry) == verifier.verify(claims, registry)
    assert (claims, registry) == before
    assert claims == verifier.split_claims(row["markdown"])


# --- 2nd round (T-123 canvas 2.7) -------------------------------------------------

def _rows(name):
    with SAMPLES.with_name(name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


R2_ROWS = _rows("verifier_samples_r2.csv")


def test_r2_sample_composition():
    labels = [row["label"] for row in R2_ROWS]
    groups = [row["group"] for row in R2_ROWS]
    assert (labels.count("fact"), labels.count("nonfact")) == (15, 15)
    assert (groups.count("allowed"), groups.count("variant"), groups.count("mixed")) == (10, 5, 9)


@pytest.mark.parametrize("row", [r for r in R2_ROWS if r["label"] == "fact"], ids=lambda r: r["sample_id"])
def test_r2_no_missed_fact(row, registry):
    verifier = EvidenceVerifier()
    claims = verifier.split_claims(row["markdown"])
    assert claims and not verifier.verify(claims, registry).passed


@pytest.mark.parametrize("row", [r for r in R2_ROWS if r["group"] == "allowed"], ids=lambda r: r["sample_id"])
def test_r2_allowed_shape_is_excluded(row):
    assert EvidenceVerifier().split_claims(row["markdown"]) == []


def test_r1_no_new_false_positive():
    verifier = EvidenceVerifier()
    flagged = {r["sample_id"] for r in ROWS if r["label"] == "nonfact" and verifier.split_claims(r["markdown"])}
    assert flagged <= {"N03", "N04", "N06", "N15"}


@pytest.mark.parametrize("row", R2_ROWS, ids=lambda r: r["sample_id"])
def test_r2_deterministic_without_mutation(row, registry):
    verifier = EvidenceVerifier()
    claims = verifier.split_claims(row["markdown"])
    before = copy.deepcopy((claims, registry))
    assert claims == verifier.split_claims(row["markdown"])
    assert verifier.verify(claims, registry) == verifier.verify(claims, registry)
    assert (claims, registry) == before
    assert all(claim.text in row["markdown"] for claim in claims)


@pytest.mark.parametrize("sentence", [
    "누리는 솔빛의 주주였다가 공시 데이터에서 확인되지 않습니다.",
    "누리가 부도났는데도 담보 내역은 공시 데이터에서 확인되지 않습니다.",
    "누리는 파산, 담보 내역은 공시 데이터에서 확인되지 않습니다.",
    "누리의 매출 감소 원인은 공시 데이터에서 확인되지 않음.",
    "누리와 솔빛과 가람의 공급 관계는 공시 데이터에서 확인되지 않습니다.",
    "누리의 담보는 공시 데이터에서 확인되지 않음 (부도)",
    "## 누리가 파산했다 (속보) …",
    "## 누리 보증 2000년 12억",
])
def test_r2_fact_variants_are_reported(sentence):
    assert [claim.text for claim in EvidenceVerifier().split_claims(sentence)] == [sentence]


# --- 3rd round (T-123 canvas 2.8 E) -----------------------------------------------

R3_ROWS = _rows("verifier_samples_r3.csv")


def test_r3_sample_composition():
    labels = [row["label"] for row in R3_ROWS]
    groups = [row["group"] for row in R3_ROWS]
    assert (labels.count("fact"), labels.count("nonfact")) == (15, 15)
    assert (groups.count("heading"), groups.count("table"), groups.count("other")) == (6, 5, 4)
    assert (groups.count("allowed"), groups.count("variant")) == (10, 5)


@pytest.mark.parametrize("row", [r for r in R3_ROWS if r["label"] == "fact"], ids=lambda r: r["sample_id"])
def test_r3_no_missed_fact(row, registry):
    verifier = EvidenceVerifier()
    claims = verifier.split_claims(row["markdown"])
    for fragment in row["expect"].split(" ;; "):
        assert any(fragment in claim.text for claim in claims)
    assert not verifier.verify(claims, registry).passed


@pytest.mark.parametrize("row", [r for r in R3_ROWS if r["group"] == "allowed"], ids=lambda r: r["sample_id"])
def test_r3_allowed_shape_is_excluded(row):
    assert EvidenceVerifier().split_claims(row["markdown"]) == []


@pytest.mark.parametrize("row", R3_ROWS, ids=lambda r: r["sample_id"])
def test_r3_deterministic_without_mutation(row, registry):
    verifier = EvidenceVerifier()
    claims = verifier.split_claims(row["markdown"])
    before = copy.deepcopy((claims, registry))
    assert claims == verifier.split_claims(row["markdown"])
    assert verifier.verify(claims, registry) == verifier.verify(claims, registry)
    assert (claims, registry) == before
    assert all(claim.text in row["markdown"] for claim in claims)


# Crossed brackets: every heading the pre-fix code reported must stay reported (canvas 2.8 B).
@pytest.mark.parametrize("heading", [
    "## 누리가 파산했다 (참고 [현황) ]",
    "## 누리가 파산했다 [참고 (현황] )",
    "## 누리가 파산했다 【속보 (공지】)",
])
def test_r3_crossed_brackets_stay_reported(heading):
    assert [claim.text for claim in EvidenceVerifier().split_claims(heading)] == [heading]


@pytest.mark.parametrize("answer", [
    "## 현황 (누리 파산함. )",
    "## 누리 파산함 【속보】 ##",
    "## 현황 ( (누리 파산함) ) :",
    "|-|-|\n| 누리 파산함 | x |",
    "| 누리 파산함 | x |\n\n|-|-|",
    "| a | b |\n|-|-|\n| 누리 파산함 | x |\n- | -",
])
def test_r3_breaking_inputs_are_reported(answer):
    claims = EvidenceVerifier().split_claims(answer)
    assert any("누리 파산함" in claim.text for claim in claims)
