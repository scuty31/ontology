"""QA(T-04): 픽스처를 ontology/shapes.ttl 규칙(코드로 옮김)과 CQ expected.json에 대조."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

import pytest

from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Event, Evidence, FinancialFact, Relation

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests" / "fixtures" / "mini_graph"
CQ = ROOT / "ontology" / "cq_queries"
LISTED = {"KOSPI", "KOSDAQ", "KONEX"}


@pytest.fixture(scope="module")
def g():
    return dict(
        ent={e.entity_id: e for e in read_jsonl(FIX / "entities.jsonl", Entity)},
        rel=list(read_jsonl(FIX / "relations.jsonl", Relation)),
        ev={e.evidence_id: e for e in read_jsonl(FIX / "evidence.jsonl", Evidence)},
        events=list(read_jsonl(FIX / "events.jsonl", Event)),
        fin=list(read_jsonl(FIX / "financials.jsonl", FinancialFact)),
    )


def _is_org(e: Entity) -> bool:
    return e.kind == "ORG"


# ---- shapes.ttl: 엔터티 ----
def test_shacl_entity_rules(g):
    for e in g["ent"].values():
        assert e.name_ko.strip(), e.entity_id
        if e.kind == "ORG":
            assert re.fullmatch(r"[0-9]{8}|UNR:[0-9a-f]{12,16}", e.entity_id), e.entity_id
            assert e.market in {"KOSPI", "KOSDAQ", "KONEX", "UNLISTED", "UNKNOWN"}
            if e.stock_code:
                assert re.fullmatch(r"[0-9A-Z]{6}", e.stock_code), e.entity_id
            if e.market in LISTED:  # ListedCompanyShape: 8자리 corp_code + 종목코드 필수
                assert e.stock_code and re.fullmatch(r"[0-9]{8}", e.entity_id), e.entity_id
            if e.corp_reg_no:
                assert re.fullmatch(r"[0-9]{13}", e.corp_reg_no)
            if e.biz_reg_no:
                assert re.fullmatch(r"[0-9]{10}", e.biz_reg_no)
        elif e.kind == "PERSON":
            assert re.fullmatch(r"PER:[0-9a-f]{12,16}", e.entity_id)
            assert e.stock_code is None and e.corp_reg_no is None
        elif e.kind == "GROUP":
            assert re.fullmatch(r"GRP:.+", e.entity_id)
        elif e.kind == "ANONYMOUS":
            assert re.fullmatch(r"ANO:[0-9a-f]{12,16}", e.entity_id)
        if e.entity_id.startswith("UNR:"):
            assert e.is_resolved is False


def test_listed_iff_market_listed(g):
    """상장 시장 <-> stock_code 보유 (비상장·미해소에 종목코드가 붙어 있지 않다)."""
    for e in g["ent"].values():
        if e.kind == "ORG" and e.market not in LISTED:
            assert e.stock_code is None, e.entity_id


# ---- shapes.ttl: 근거 ----
def test_shacl_evidence_rules(g):
    cited = {i for r in g["rel"] for i in r.evidence_ids}
    for ev in g["ev"].values():
        assert re.fullmatch(r"ev:[0-9a-f]{16}", ev.evidence_id), ev.evidence_id
        if ev.rcept_no:
            assert re.fullmatch(r"[0-9]{14}", ev.rcept_no)
            assert ev.rcept_dt and ev.rcept_no[:8] == ev.rcept_dt.strftime("%Y%m%d")
        if ev.bsns_year is not None:
            assert 1990 <= ev.bsns_year <= 2100
        if ev.snippet:
            assert len(ev.snippet) <= 500
        if ev.source_type == "DART_API":
            assert ev.api_endpoint, ev.evidence_id
        if ev.source_type == "DART_DOC":
            assert ev.doc_locator and ev.snippet, ev.evidence_id
        if ev.source_type in ("DART_API", "DART_DOC"):
            assert ev.filer_id in g["ent"] and g["ent"][ev.filer_id].kind == "ORG", ev.evidence_id
            if ev.evidence_id in cited:  # 관계가 인용하는 DART 근거는 접수번호·접수일·제출인 필수
                assert ev.rcept_no and ev.rcept_dt and ev.filer_id, ev.evidence_id
        if ev.url:
            assert ev.rcept_no and ev.url.endswith("rcpNo=" + ev.rcept_no)


def test_every_evidence_is_used_by_someone(g):
    used = {i for r in g["rel"] for i in r.evidence_ids}
    used |= {i for e in g["ent"].values() for i in e.evidence_ids}
    used |= {i for e in g["events"] for i in e.evidence_ids}
    used |= {i for f in g["fin"] for i in f.evidence_ids}
    assert set(g["ev"]) - used == set(), "고아 Evidence"


# ---- shapes.ttl: 관계 ----
def test_shacl_relation_common_rules(g):
    for r in g["rel"]:
        assert re.fullmatch(r"rel:[0-9a-f]{16}", r.relation_id), r.relation_id
        assert r.basis_date <= r.disclosed_at, r.relation_id
        assert r.valid_to is None
        assert 0 <= r.confidence <= 1
        assert r.evidence_ids and len(set(r.evidence_ids)) == len(r.evidence_ids)
        evs = [g["ev"][i] for i in r.evidence_ids]
        if r.method == "LLM":
            assert all(e.snippet for e in evs), r.relation_id
        if r.method == "STRUCTURED_API":
            assert any(e.source_type in ("DART_API", "FTC_API") for e in evs), r.relation_id
        # 근거의 접수일이 관계의 disclosed_at과 같다(0.4절: 근거 공시 접수일)
        dts = {e.rcept_dt for e in evs if e.rcept_dt}
        assert not dts or r.disclosed_at in dts, r.relation_id


def test_shacl_shareholding_rules(g):
    for r in g["rel"]:
        if r.rel_type != "HOLDS_SHARES":
            continue
        src, dst = g["ent"][r.src_id], g["ent"][r.dst_id]
        assert src.kind in ("ORG", "PERSON") and dst.kind == "ORG", r.relation_id
        assert r.src_id != r.dst_id
        p = r.props
        if p.get("share_ratio") is not None:
            assert 0 <= p["share_ratio"] <= 100
        for k in ("shares", "book_value_krw"):
            if p.get(k) is not None:
                assert isinstance(p[k], int) and not isinstance(p[k], bool) and p[k] >= 0, (r.relation_id, k)
        if "holder_role" in p:
            assert p["holder_role"] in ("LARGEST_SHAREHOLDER", "RELATED_PARTY")
            assert p.get("share_class") in ("COMMON", "PREFERRED", "OTHER")  # SHACL: holderRole -> shareClass
        if "share_class" in p:
            assert p["share_class"] in ("COMMON", "PREFERRED", "OTHER")
        assert "share_ratio" in p, f"{r.relation_id}: 지분율 결측(경고 대상)"


def test_m2_relation_endpoints(g):
    for r in g["rel"]:
        if r.rel_type == "MEMBER_OF_GROUP":
            assert g["ent"][r.src_id].kind == "ORG" and g["ent"][r.dst_id].kind == "GROUP"


def test_events_and_financials_refs(g):
    for e in g["events"]:
        assert e.entity_id in g["ent"]
        if e.event_type != "USER_HYPOTHETICAL":
            assert e.evidence_ids
    for f in g["fin"]:
        assert g["ent"][f.entity_id].kind == "ORG"  # FinancialFactShape: reportingEntity는 Organization
        assert f.evidence_ids and f.disclosed_at


def test_fixture_has_no_real_company_or_real_rcept_dates_conflict(g):
    """가상 접수번호: 모두 '99'로 시작하는 6자리 일련 부분을 가진다(실제 접수번호와 구분)."""
    for ev in g["ev"].values():
        if ev.rcept_no:
            assert ev.rcept_no[8:10] == "99", ev.rcept_no
    for e in g["ent"].values():
        if re.fullmatch(r"[0-9]{8}", e.entity_id):
            assert e.entity_id.startswith("9999")


# ---- 중복·고아 ----
def test_no_duplicate_semantic_rows(g):
    seen = {}
    for r in g["rel"]:
        k = (r.rel_type, r.src_id, r.dst_id, r.basis_date, r.props.get("share_class"), r.evidence_ids[0])
        assert k not in seen, f"{r.relation_id} == {seen[k]}"
        seen[k] = r.relation_id


def test_every_entity_ref_resolves_and_isolated_nodes_are_exactly_two(g):
    touched = {r.src_id for r in g["rel"]} | {r.dst_id for r in g["rel"]}
    touched |= {e.entity_id for e in g["events"]} | {f.entity_id for f in g["fin"]}
    assert set(g["ent"]) - touched == {"99990009", "99990010"}


# ---- CQ expected.json과의 대응 ----
def _walk_strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, list):
        for i in x:
            yield from _walk_strings(i)
    elif isinstance(x, dict):
        for i in x.values():
            yield from _walk_strings(i)


@pytest.mark.parametrize("n", range(1, 10))
def test_cq_expected_ids_exist_in_fixture(g, n):
    d = json.loads((CQ / f"CQ-0{n}.expected.json").read_text(encoding="utf-8"))
    rel_ids = {r.relation_id for r in g["rel"]}
    for case in d["cases"]:
        for s in _walk_strings([case["params"], case["expected"]]):
            for tok in re.findall(r"rel:[0-9a-f]{16}", s):
                assert tok in rel_ids, (d["cq"], tok)
            for tok in re.findall(r"\b(?:9999\d{4}|UNR:[0-9a-f]{12}|PER:[0-9a-f]{12}|GRP:\w+|ANO:[0-9a-f]{12})\b", s):
                assert tok in g["ent"], (d["cq"], tok)
            for tok in re.findall(r"ev:[0-9a-f]{16}", s):
                assert tok in g["ev"], (d["cq"], tok)


def test_cq01_rows_match_fixture_values(g):
    d = json.loads((CQ / "CQ-01.expected.json").read_text(encoding="utf-8"))
    cols = d["columns"]
    by_id = {r.relation_id: r for r in g["rel"]}
    for case in d["cases"]:
        for row in case["expected"]:
            row = dict(zip(cols, row))
            r = by_id[row["relationId"]]
            assert r.src_id == case["params"]["x"] and r.dst_id == row["investeeId"]
            assert r.props.get("share_ratio") == row["shareRatio"]
            assert r.props.get("shares") == row["shareCount"]
            assert r.props.get("book_value_krw") == row["bookValueKrw"]
            assert r.basis_date == date.fromisoformat(row["basisDate"])
            assert (r.props.get("share_class") or "UNSPECIFIED") == row["shareClass"]
            assert g["ent"][r.dst_id].name_ko == row["investeeName"]
            assert g["ent"][r.dst_id].market == row["market"]


def test_cq02_rows_match_fixture_values(g):
    d = json.loads((CQ / "CQ-02.expected.json").read_text(encoding="utf-8"))
    cols = d["columns"]
    by_id = {r.relation_id: r for r in g["rel"]}
    for case in d["cases"]:
        for row in case["expected"]:
            row = dict(zip(cols, row))
            r = by_id[row["relationId"]]
            assert r.src_id == row["holderId"] and r.dst_id == case["params"]["x"]
            assert r.props.get("share_ratio") == row["shareRatio"]
            assert r.props.get("shares") == row["shareCount"]
            assert r.props.get("share_class") == row["shareClass"]
            assert r.props.get("holder_role") == row["holderRole"]
            assert r.props.get("holder_relation_raw") == row["relateRaw"]


def test_cq08_confidence_matches_fixture(g):
    d = json.loads((CQ / "CQ-08.expected.json").read_text(encoding="utf-8"))
    cols = d["columns"]
    by_id = {r.relation_id: r for r in g["rel"]}
    for case in d["cases"]:
        for row in case["expected"]:
            row = dict(zip(cols, row))
            r = by_id[row["relationId"]]
            assert r.confidence == row["confidence"]
            assert r.props.get("share_ratio") == row["shareRatio"]
            assert r.props.get("book_value_krw") == row["bookValueKrw"]


def test_valid_to_expected_set_derivable_from_fixture(g):
    """F-09 규칙(0.5절)을 픽스처에 적용했을 때 README의 기대 valid_to 7건과 일치(규칙 자체의 교차 검증).

    범위 키 (filer_id, api_endpoint, rel_type); 같은 키에서 basis_date가 더 늦은 보고서 중
    가장 이른 것의 접수일을 valid_to로 한다.
    """
    def key(r):
        ev = g["ev"][r.evidence_ids[0]]
        return (ev.filer_id, ev.api_endpoint, r.rel_type)

    expected = {}
    rows = [r for r in g["rel"] if r.rel_type == "HOLDS_SHARES"]
    for r in rows:
        later = sorted((o for o in rows if key(o) == key(r) and o.basis_date > r.basis_date),
                       key=lambda o: o.basis_date)
        if later:
            expected[r.relation_id] = later[0].disclosed_at.isoformat()
    assert expected == {
        "rel:a101202220000001": "2026-03-18", "rel:0102202210000001": "2026-03-18",
        "rel:0302202210000001": "2026-03-24", "rel:0207202210000001": "2026-03-19",
        "rel:0708202210000001": "2026-03-30", "rel:0408202210000001": "2026-03-20",
        "rel:0406202210000001": "2026-03-20",
    }
