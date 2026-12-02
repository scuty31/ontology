"""CQ Cypher(ontology/cq_queries/CQ-0N.cypher)를 테스트 인스턴스의 mini_graph 픽스처에서 실행해
CQ-0N.expected.json 과 대조한다(원본 Cypher 파일 그대로). 그리고 같은 답이 GraphService API로 나오는지 확인한다.
CQ-01/02/06/07/08/09 (M1 대상)."""
from __future__ import annotations

import json
import re
from datetime import date

import pytest

pytestmark = pytest.mark.neo4j

CQS = ["CQ-01", "CQ-02", "CQ-06", "CQ-07", "CQ-08", "CQ-09"]
_COL_ALIAS = {"rceptDate": "rcept_dt", "viewerUrl": "url", "ksicCode": "ksic_code"}


def _snake(name: str) -> str:
    return _COL_ALIAS.get(name) or re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), name)


def _norm(v):
    if hasattr(v, "to_native"):
        v = v.to_native()
    if isinstance(v, date):
        return v.isoformat()
    return v


def _cases():
    from pathlib import Path
    d = Path(__file__).resolve().parents[2] / "ontology" / "cq_queries"
    out = []
    for cq in CQS:
        exp = json.loads((d / f"{cq}.expected.json").read_text(encoding="utf-8"))
        for i, case in enumerate(exp["cases"]):
            out.append(pytest.param(cq, exp["columns"], case, id=f"{cq}-{i}"))
    return out


@pytest.mark.parametrize("cq,columns,case", _cases())
def test_cq_cypher_matches_expected(cq, columns, case, loaded, run_cypher, cq_dir):
    cypher = (cq_dir / f"{cq}.cypher").read_text(encoding="utf-8")
    params = {_snake(k): (date.fromisoformat(v) if k == "asOf" else v) for k, v in case["params"].items()}
    rows = run_cypher(cypher, **params)
    cols = [_snake(c) for c in columns]
    got = [[_norm(r[c]) for c in cols] for r in rows]
    assert got == case["expected"]


# ---------------------------------------------------------------- API 로 같은 답
def test_cq01_via_api(svc):
    edges = svc.get_relations("99990001", rel_types=["HOLDS_SHARES"], direction="OUT", as_of=date(2026, 12, 1))
    got = sorted((e.dst_id, e.props.get("share_class", "UNSPECIFIED"), e.props["share_ratio"], e.props["shares"],
                  e.props.get("book_value_krw"), e.props["basis_date"].isoformat(), e.relation_id) for e in edges)
    assert got == [
        ("99990002", "COMMON", 40.0, 8000000, None, "2025-12-31", "rel:0102202520000002"),
        ("99990002", "UNSPECIFIED", 40.0, 8000000, 120000000000, "2025-12-31", "rel:0102202510000001"),
    ]
    old = svc.get_relations("99990001", rel_types=["HOLDS_SHARES"], direction="OUT", as_of=date(2023, 12, 27))
    assert [(e.dst_id, e.props["share_ratio"], e.relation_id) for e in old] == [("99990002", 45.0, "rel:0102202210000001")]


def test_cq02_via_api(svc):
    edges = svc.get_relations("99990001", rel_types=["HOLDS_SHARES"], direction="IN", as_of=date(2026, 12, 1))
    holders = [e for e in edges if e.props.get("holder_role")]
    assert sorted((e.src_id, e.props["share_class"], e.props["share_ratio"], e.props["holder_role"],
                   e.props["holder_relation_raw"]) for e in holders) == [
        ("PER:a1a1a1a1a1a1", "COMMON", 35.0, "LARGEST_SHAREHOLDER", "본인"),
        ("PER:a1a1a1a1a1a1", "PREFERRED", 10.0, "LARGEST_SHAREHOLDER", "본인"),
        ("PER:a2a2a2a2a2a2", "COMMON", 3.0, "RELATED_PARTY", "친인척"),
    ]
    # CQ-02 합계 지분율은 보통주(COMMON)만 더한다 = 38
    assert sum(e.props["share_ratio"] for e in holders if e.props["share_class"] == "COMMON") == 38.0
    # 가온전자: 법인 최대주주 라온홀딩스(최대주주현황 출처). 마루소재 5%(타법인출자현황)는 holder_role 없어 제외
    g = svc.get_relations("99990002", rel_types=["HOLDS_SHARES"], direction="IN", as_of=date(2026, 12, 1))
    assert [(e.src_id, e.props["share_ratio"]) for e in g if e.props.get("holder_role")] == [("99990001", 40.0)]


def test_cq06_via_api(svc):
    e = svc.get_relation("rel:0102202510000001")
    assert (e.rel_type, e.src_id, e.dst_id, e.method, e.confidence) == ("HOLDS_SHARES", "99990001", "99990002",
                                                                         "STRUCTURED_API", 1.0)
    assert e.props["basis_date"] == date(2025, 12, 31) and e.props["disclosed_at"] == date(2026, 3, 18)
    assert "valid_to" in e.props and e.props["valid_to"] is None   # D-73
    ev = svc.get_evidence(e.evidence_ids)
    assert [(x.evidence_id, x.rcept_no, x.report_name, x.bsns_year, x.api_endpoint, x.filer_id) for x in ev] == [
        ("ev:f012025100000000", "20260318990101", "사업보고서 (2025.12)", 2025, "otrCprInvstmntSttus", "99990001")]
    assert ev[0].url == "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318990101"
    # 종료된 스냅샷도 ID로 직접 조회, valid_to 표시
    old = svc.get_relation("rel:0406202210000001")
    assert old.props["valid_to"] == date(2026, 3, 20)
    # M2 골격: 채무보증(LLM)도 같은 경로
    g = svc.get_relation("rel:0508202560000001")
    assert g.rel_type == "GUARANTEES" and g.method == "LLM" and g.confidence == 0.88
    assert svc.get_evidence(g.evidence_ids)[0].snippet.startswith("당사는 사랑개발피에프브이")
    assert svc.get_relation("rel:nope") is None


def test_cq07_via_api(svc):
    e = svc.get_entity("99990003")
    assert (e.name_ko, e.market, e.stock_code, e.induty_code, e.corp_reg_no, e.is_resolved) == (
        "마루소재", "KOSDAQ", "X00030", "26291", "1101119000003", True)
    p = svc.get_entity("99990008")
    assert (p.market, p.stock_code, p.induty_code, p.corp_reg_no) == ("UNLISTED", None, None, None)
    u = svc.get_entity("UNR:9a1b2c3d4e5f")
    assert u.is_resolved is False and u.market == "UNKNOWN"
    assert svc.get_entity("nope") is None


def test_cq08_via_api(svc):
    def listed_holders(as_of):
        edges = svc.get_relations("99990008", rel_types=["HOLDS_SHARES"], direction="IN", as_of=as_of)
        ids = {e.src_id for e in edges}
        ents = {i: svc.get_entity(i) for i in ids}
        return sorted(((e.src_id, e.props["share_ratio"], e.confidence) for e in edges
                       if ents[e.src_id].market in ("KOSPI", "KOSDAQ", "KONEX")), key=lambda t: -t[1])
    latest = listed_holders(date(2026, 12, 1))
    assert latest == [("99990005", 30.0, 1.0), ("99990004", 10.0, 0.93)]   # 비상장 아라테크 제외
    old = listed_holders(date(2023, 12, 27))
    assert old == [("99990004", 10.0, 0.93)]
    # Z가 상장사면 결과 없음 = IN 관계 중 상장사 출자자가 있어도 Z가 Listed이면 호출자가 제외(여기서는 Z 시장 확인)
    assert svc.get_entity("99990002").market == "KOSPI"


def test_cq09_via_api(svc):
    assert [e.entity_id for e in svc.get_industry_peers("99990002")] == ["99990003"]   # 비상장 아라테크(26) 제외
    assert svc.get_industry_peers("99990005") == []
    assert svc.get_industry_peers("99990008") == []   # induty_code 없음


# ---------------------------------------------------------------- T-14b: 스냅샷 키 출처 구분 (CR-11/D-75)
def test_snapshot_key_has_source_split_unit():
    from kgraph.query.service import _SNAPSHOT
    assert "r.holder_role IS NOT NULL AS from_holder_report" in _SNAPSHOT
    assert "WITH t, s, e, sc, from_holder_report, collect(r)[0] AS r" in _SNAPSHOT


def test_same_pair_common_from_two_sources_gives_two_rows(svc, loader):
    """같은 (주주, 피출자) 쌍에 타법인출자 COMMON + 최대주주현황 COMMON -> 2행(출처 구분). 픽스처는 건드리지 않고 임시 적재."""
    from kgraph.common.models import Relation

    def rel(rid, role, ratio):
        props = {"share_ratio": ratio, "shares": 1000, "share_class": "COMMON"}
        if role:
            props["holder_role"] = role
        return Relation(relation_id=rid, rel_type="HOLDS_SHARES", src_id="99990003", dst_id="99990002", props=props,
                        basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 24), method="STRUCTURED_API",
                        confidence=1.0, evidence_ids=["ev:f032025100000000"])

    loader.load_relations([rel("rel:t14b-invest", None, 5.0), rel("rel:t14b-holder", "LARGEST_SHAREHOLDER", 6.0)])
    edges = svc.get_relations("99990003", rel_types=["HOLDS_SHARES"], direction="OUT", as_of=date(2026, 12, 1))
    commons = sorted((e.relation_id, e.props["share_ratio"]) for e in edges
                     if e.dst_id == "99990002" and e.props.get("share_class") == "COMMON")
    assert commons == [("rel:t14b-holder", 6.0), ("rel:t14b-invest", 5.0)]
