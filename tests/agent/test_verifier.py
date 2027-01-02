import copy

import pytest

from kgraph.agent.verifier import FIXED_SENTENCES, Claim, EvidenceVerifier
from kgraph.common.models import Evidence, Path, PathEdge


@pytest.fixture
def verifier():
    return EvidenceVerifier()


@pytest.fixture
def registry():
    evidence = Evidence(
        evidence_id="ev:a", source_type="DART_DOC", rcept_no=None, report_name=None, rcept_dt=None,
        bsns_year=None, api_endpoint=None, doc_locator=None, snippet=None, url=None,
    )
    edge = PathEdge(
        relation_id="rel:a", rel_type="GUARANTEES", src_id="a", dst_id="b", traversed="FORWARD",
        props={}, confidence=1, method="RULE", evidence_ids=["ev:a"],
    )
    return {
        "ev:a": evidence,
        "ev:b_2-1": evidence.model_copy(update={"evidence_id": "ev:b_2-1"}),
        "path:a": Path(path_id="path:a", node_ids=["a", "b"], edges=[edge], hops=1),
        "rel:a": edge,
        "ev:edge": edge,
        "path:wrong": evidence,
    }


@pytest.mark.parametrize("answer", [
    "가온은 보증을 제공했다. [ev:a]",
    "관계가 있다[path:a].",
    "- 매출이 증가했다 [ev:a][path:a].",
    "요약 | 값\n--- | ---\n가온 | 100 [ev:b_2-1]",
    "[ev:a][ev:a][ev:b_2-1][path:a]",
])
def test_normal(answer, verifier, registry):
    assert verifier.verify(verifier.split_claims(answer), registry).passed


@pytest.mark.parametrize("answer", [
    "가온은 보증을 제공했다.",
    "가온은 납품처다",
    "- 매출이 늘었다",
    "| 회사 | 값 |\n| --- | --- |\n| 가온 | 100 |",
    "공시 근거 없음만 적었다",
])
def test_missing_citation(answer, verifier, registry):
    claims = verifier.split_claims(answer)
    result = verifier.verify(claims, registry)
    assert not result.passed
    assert result.unsupported_claims == [claims[0].text]
    assert result.unknown_ids == []


@pytest.mark.parametrize(("citations", "unknown"), [
    ("[ev:missing]", ["ev:missing"]),
    ("[path:missing]", ["path:missing"]),
    ("[ev:edge]", ["ev:edge"]),
    ("[path:wrong]", ["path:wrong"]),
    ("[ev:a][rel:a]", ["[rel:a]"]),
    ("[ev:a][ev:a, ev:b]", ["[ev:a, ev:b]"]),
    ("(ev:a)", ["ev:a"]),
    ("[ev:a 외", ["ev:a"]),
    ("[fin:a]", ["[fin:a]"]),
    ("[path:]", ["[path:]"]),
    ("[path:missing][ev:a][ev:missing][path:missing]", ["path:missing", "ev:missing"]),
])
def test_fake_id(citations, unknown, verifier, registry):
    answer = f"가온은 거래했다 {citations}"
    result = verifier.verify(verifier.split_claims(answer), registry)
    assert not result.passed
    assert result.unsupported_claims == [answer]
    assert result.unknown_ids == unknown


@pytest.mark.parametrize("answer", [
    "이 답변은 투자 권유가 아닙니다.",
    "이 답변은 투자 조언이 아닙니다.",
    "이 답변은 투자 자문이 아닙니다.",
    "이 답변은 참고용입니다.",
    "이 답변은 참고 자료입니다.",
])
def test_disclaimer_group(answer, verifier, registry):
    assert verifier.split_claims(answer) == []
    assert verifier.verify([], registry).passed


@pytest.mark.parametrize(("excluded", "included"), [
    ("다음은 조회 15건 결과입니다.", "다음은 가온 조회 결과입니다."),
    ("아래는 2023-12-27 기준 검색 결과입니다.", "아래는 15억 검색 결과입니다."),
    ("이 답변은 투자 권유가 아닙니다.", "이 답변은 투자 권유가 아닙니다 [ev:a]."),
    ("투자의견과 목표주가는 제공하지 않습니다.", "목표주가 20원은 제공하지 않습니다."),
    ("어느 회사를 말씀하시나요?", "가온이 보증을 제공했나요?"),
    ("가온은 2023-12-27 기준 공시 데이터에서 확인되지 않습니다.",
     "가온이 보증했고 나래는 공시 데이터에서 확인되지 않습니다."),
    ("가온은 공시 데이터에서 확인되지 않음",
     "가온이 보증했다, 나래는 공시 데이터에서 확인되지 않습니다."),
    ("수혜 가설은 공시 근거 없음.", "가설로 수혜를 예상한다."),
    ("수혜 가설은 공시 근거 없음.", "수혜에는 공시 근거 없음."),
    ("수혜 가설은 공시 근거 없음.", "가온٣ 수혜 가설은 공시 근거 없음."),
    ("수혜 가설은 공시 근거 없음.", "수혜 가설은 공시 근거 없음 [ev:a]."),
    ("수혜 가설은 공시 근거 없음.", "수혜 가설은 공시 근거 없음 (ev:a)."),
    ("# 1. 2023년 관계 현황", "# 가온이 거래했다"),
    ("# 2023-12-27 조회", "# 관계 15건"),
    ("| 15 | 3 |\n| --- | --- |", "| 15 [ev:a] | 3 |\n| --- | --- |"),
])
def test_exclusion_pairs(excluded, included, verifier):
    assert verifier.split_claims(excluded) == []
    assert verifier.split_claims(included)


@pytest.mark.parametrize(("answer", "texts"), [
    ("가온 3.5% 거래. 나래는 보증했다.", ["가온 3.5% 거래.", "나래는 보증했다."]),
    ("2023.12.27. (주)가온은 납품했다.", ["2023.12.27. (주)가온은 납품했다."]),
    ("Gaon Co., Ltd. 및 Narae Inc. 및 Sol Corp. 거래.", [
        "Gaon Co., Ltd. 및 Narae Inc. 및 Sol Corp. 거래.",
    ]),
    ("1. 가온은 매입했다. 나래는 납품했다. [ev:a]", [
        "가온은 매입했다.", "나래는 납품했다. [ev:a]",
    ]),
    ("가온 거래.[ev:a][path:a] 나래 거래!", ["가온 거래.[ev:a][path:a]", "나래 거래!"]),
    ("가온 거래. (ev:a) 나래 거래!", ["가온 거래. (ev:a)", "나래 거래!"]),
    ("   | 기업 | 값 |\n| --- | --- |\n   | 가온. 나래. | 100 |  ", ["   | 가온. 나래. | 100 |  "]),
    ("가온 거래\n[ev:a]\n---\n\n나래 거래", ["가온 거래", "[ev:a]", "나래 거래"]),
    ("```\n가온 거래. 나래 거래.\n```", ["```", "가온 거래.", "나래 거래.", "```"]),
])
def test_sentence_boundaries(answer, texts, verifier):
    claims = verifier.split_claims(answer)
    assert [claim.text for claim in claims] == texts
    assert all(claim.text in answer for claim in claims)
    assert [claim.claim_id for claim in claims] == [f"c{i}" for i in range(1, len(texts) + 1)]


def test_only_cited_list_sentence_passes(verifier, registry):
    claims = verifier.split_claims("- 가온은 거래했다. 나래는 공급했다. [ev:a]")
    assert verifier.verify(claims, registry).unsupported_claims == ["가온은 거래했다."]


def test_deterministic_without_input_mutations(verifier, registry):
    answer = "  가온 [path:a][ev:b_2-1][ev:a][ev:b_2-1]. 나래 [ev:missing]."
    claims = verifier.split_claims(answer)
    old_claims, old_registry = copy.deepcopy((claims, registry))
    assert claims == verifier.split_claims(answer)
    assert claims[0].evidence_ids == ["ev:b_2-1", "ev:a"]
    assert claims[0].path_ids == ["path:a"]
    assert verifier.verify(claims, registry) == verifier.verify(claims, registry)
    assert (claims, registry) == (old_claims, old_registry)


def test_verify_does_not_exclude_input_claims(verifier, registry):
    claim = Claim(claim_id="c1", text="어느 회사를 말씀하시나요?", evidence_ids=[], path_ids=[])
    assert verifier.verify([claim], registry).unsupported_claims == [claim.text]


def test_embedded_prefixes_are_not_citations(verifier, registry):
    claims = verifier.split_claims("가온은 prev:a와 xrel:b를 표기했다 [ev:a].")
    assert verifier.verify(claims, registry).passed


@pytest.mark.parametrize("prefix", [
    "가온은 ", "가온의 채무보증 내역은 ", "가온과 나래의 공급 관계는 ",
    "가온의 나래에 대한 담보는 ", "해당 내역은 ", "(주)가온은 ", "가온㈜가 ",
    "A&B·가온-나래의 공급처는 ", "가온의 2023-12-27 기준 채무보증 내역은 ", "",
])
def test_unconfirmed_allowed_shape(prefix, verifier):
    assert verifier.split_claims(prefix + "공시 데이터에서 확인되지 않습니다.") == []


@pytest.mark.parametrize("prefix", [
    "가람정밀은 나래전자의 최대주주이나 지분율은",
    "가람은 나래의 최대주주인데 지분은",
    "가람이 지분을 보유하나 비율은",
    "가람이 나래를 인수하면서 지분은",
    "가람이 나래를 인수해서 지분은",
    "가람이 나래를 인수했다; 지분은",
    "가람이 나래를 인수했습니다.그 지분은",
    "가람이 부도났다 — 원인은",
    "부도난 가람의 지분은",
    "가람의 부도 원인은",
    "가람의 최대주주 나래의 지분은",
    "가람의 지분율은", "가람2의 지분은", "가람 정밀의 지분은", "가람의  지분은",
])
def test_unconfirmed_facts_are_not_excluded(prefix, verifier, registry):
    sentence = prefix + " 공시 데이터에서 확인되지 않습니다."
    claims = verifier.split_claims(sentence)
    assert [claim.text for claim in claims] == [sentence]
    assert verifier.verify(claims, registry).unsupported_claims == [sentence]


@pytest.mark.parametrize("heading", [
    "## 가람 보증액 2000 억원", "## 가람 지분 2000%", "## 2023 현황",
    "## 가람은 나래의 최대주주이다:", "## 가람이 부도났다…",
    "## 가람이 부도났다 (속보)", '## 가람이 부도났다 (속보(공지)); *"',
    "## 현황 (2000 억원)", "## 2023 년 현황",
])
def test_heading_facts(heading, verifier):
    assert [claim.text for claim in verifier.split_claims(heading)] == [heading]


@pytest.mark.parametrize("heading", ["## 2023년 현황", "## 2023-12-27 현황", "## 2. 거래 현황 (참고)"])
def test_heading_allowed_numbers(heading, verifier):
    assert verifier.split_claims(heading) == []


@pytest.mark.parametrize(("syntax", "reported"), [
    ("[ev :b]", "[ev :b]"), ("[ ev:b]", "[ ev:b]"), ("[ev：b]", "[ev：b]"),
    ("(path :b)", "path :b"), ("[fin :x]", "[fin :x]"), ("(ev :b)", "ev :b"),
    ("[ ev ： b 뒤", "ev ： b"), ("[ path：a ]", "[ path：a ]"),
])
def test_malformed_citation_spacing(syntax, reported, verifier, registry):
    sentence = f"가람은 나래를 인수했다 [ev:a]{syntax}"
    result = verifier.verify(verifier.split_claims(sentence), registry)
    assert result.unsupported_claims == [sentence]
    assert result.unknown_ids == [reported]


def test_fixed_sentences_are_public_and_exact(verifier):
    assert FIXED_SENTENCES == {
        "이 답변은 투자 권유가 아닙니다.", "이 답변은 투자 조언이 아닙니다.",
        "이 답변은 투자 자문이 아닙니다.", "이 답변은 참고용입니다.", "이 답변은 참고 자료입니다.",
        "투자의견과 목표주가는 제공하지 않습니다.", "어느 회사를 말씀하시나요?",
    }
    assert all(verifier.split_claims(sentence) == [] for sentence in FIXED_SENTENCES)


@pytest.mark.parametrize("heading", [
    "## 누리가 파산했다 【속보】", "## 누리가 파산했다 [참고]",
    "## 누리가 파산했다 （속보）", "## 누리가 파산했다 「속보」 [참고]",
    "## 【누리가 파산했다】", "## 속보 [누리가 파산했다]", "## 현황 （누리가 파산했다）",
    "## 누리가 파산했다 (참고 [현황)]", "## 【누리가 파산했다.】",
    "## 【누리가 파산했다 (속보)】", "## 현황 (누리가 파산했다.)",
    "## 현황 (누리가 파산했다)", "## (누리가 파산했다)",
    "## 현황 ((누리가 파산했다))", "## 현황 (누리가 파산했다 [속보])",
    "## 현황 【속보 (누리가 파산했다)】", "## 현황 (누리가 파산했다) (속보)",
    "## 현황 (속보) (누리가 파산했다)", "## 재무 현황 (개요)",
])
def test_trailing_heading_groups(heading, verifier, registry):
    claims = verifier.split_claims(heading)
    assert [claim.text for claim in claims] == [heading]
    assert verifier.verify(claims, registry).unsupported_claims == [heading]


@pytest.mark.parametrize("pair", "() [] {} <> （） ［］ ｛｝ ＜＞ 【】 〔〕 「」 『』 〈〉 《》".split())
def test_heading_pair_endings(pair, verifier):
    left, right = pair
    for heading in (f"## 현황 {left}거래 중단함{right}", f"## 거래 중단함 {left}참고{right}"):
        assert [claim.text for claim in verifier.split_claims(heading)] == [heading]


@pytest.mark.parametrize("suffix", ["【요약】", "[참고]", "(요약)", "(요약) [참고]"])
def test_heading_group_labels(suffix, verifier):
    assert verifier.split_claims(f"## 재무 현황 {suffix}") == []


def test_cited_heading_group(verifier, registry):
    heading = "## 누리가 파산했다 [ev:a]"
    claims = verifier.split_claims(heading)
    assert [claim.text for claim in claims] == [heading]
    assert claims[0].evidence_ids == ["ev:a"]
    assert verifier.verify(claims, registry).unsupported_claims == []


@pytest.mark.parametrize("suffix", ["[fin:x]", "【ev:a】"])
def test_invalid_heading_citation(suffix, verifier, registry):
    heading = f"## 누리가 파산했다 {suffix}"
    claims = verifier.split_claims(heading)
    assert [claim.text for claim in claims] == [heading]
    result = verifier.verify(claims, registry)
    assert result.unknown_ids
    assert result.unsupported_claims == [heading]


@pytest.mark.parametrize("rule", ["|-|-|", "| -- | :-: |", "|---|---|"])
def test_table_second_line(rule, verifier):
    claims = verifier.split_claims(f"| a | b |\n{rule}\n| x | y |")
    assert [claim.text for claim in claims] == ["| x | y |"]


@pytest.mark.parametrize("rule", ["|---|---|", "| - | - |"])
def test_table_body_rule(rule, verifier, registry):
    claims = verifier.split_claims(f"| a | b |\n|-|-|\n| x | y |\n{rule}")
    assert verifier.verify(claims, registry).unsupported_claims == ["| x | y |", rule]


@pytest.mark.parametrize("answer", [
    "|---|---|\n| a | b |\n| x | y |",
    "| a | b |\n| x | y |\n|---|---|",
])
def test_misplaced_rule(answer, verifier):
    assert [claim.text for claim in verifier.split_claims(answer)] == answer.splitlines()


@pytest.mark.parametrize("gap", ["", "거래가 끝났다."])
def test_table_ends_at_gap(gap, verifier):
    claims = verifier.split_claims(f"| a | b |\n|-|-|\n{gap}\n| x | y |\n| z | w |")
    assert [claim.text for claim in claims] == ([gap] if gap else []) + ["| x | y |", "| z | w |"]
