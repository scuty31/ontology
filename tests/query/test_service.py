"""F-11 GraphService 테스트. 단위(가짜 드라이버, Neo4j 불필요) + 통합(neo4j 마커, 테스트 인스턴스 7688)."""
from __future__ import annotations

from datetime import date, datetime

import pytest

from kgraph.common.config import MissingSettingError, Settings
from kgraph.common.models import Entity, Relation
from kgraph.query.service import GraphService, _lucene_phrase

LATEST = date(2026, 12, 1)
OLD = date(2023, 12, 27)


# =================================================================== 단위 (Neo4j 불필요)
class _FakeSession:
    def __init__(self, log):
        self.log = log

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def run(self, query, **params):
        self.log.append((query, params))
        return []


class _FakeDriver:
    def __init__(self):
        self.log = []

    def session(self, **kw):
        return _FakeSession(self.log)

    def close(self):
        pass


def _fake_service():
    drv = _FakeDriver()
    s = Settings(_env_file=None, neo4j_uri="bolt://x:1", neo4j_user="u", neo4j_password="p")
    return GraphService(s, driver=drv), drv


def test_constructor_requires_neo4j_settings():
    with pytest.raises(MissingSettingError) as ei:
        GraphService(Settings(_env_file=None))
    assert "NEO4J_URI" in str(ei.value) and "NEO4J_PASSWORD" in str(ei.value)


def test_as_of_none_becomes_today_date_param():
    svc, drv = _fake_service()
    svc.get_relations("a")
    params = drv.log[-1][1]
    assert type(params["as_of"]) is date and params["as_of"] == date.today()


def test_as_of_datetime_is_cut_to_date():
    svc, drv = _fake_service()
    svc.subgraph(["a", "b"], as_of=datetime(2025, 1, 2, 3, 4))
    assert type(drv.log[-1][1]["as_of"]) is date and drv.log[-1][1]["as_of"] == date(2025, 1, 2)


def test_invalid_args_rejected_before_query():
    svc, drv = _fake_service()
    with pytest.raises(ValueError):
        svc.get_relations("a", rel_types=["NOPE"])  # type: ignore[list-item]
    with pytest.raises(ValueError):
        svc.get_relations("a", direction="UP")  # type: ignore[arg-type]
    assert drv.log == []


def test_empty_inputs_do_not_query():
    svc, drv = _fake_service()
    assert svc.search_entities("   ") == [] and svc.get_evidence([]) == [] and svc.subgraph([]) == ([], [])
    assert drv.log == []


def test_lucene_phrase_escapes_specials():
    assert _lucene_phrase('a"b') == '"a\\"b"'
    assert _lucene_phrase("(주)A+B") == '"\\(주\\)A\\+B"'


# =================================================================== 통합
pytestmark_neo4j = pytest.mark.neo4j


@pytest.mark.neo4j
class TestAsOf:
    def test_as_of_rules_visibility(self, svc):
        """0.5절 가시성: FY2022 스냅샷은 FY2025 접수일(2026-03-18) 전까지만, FY2025는 접수일부터."""
        def ratio(as_of):
            es = svc.get_relations("99990001", ["HOLDS_SHARES"], "OUT", as_of)
            return sorted((e.relation_id, e.props["share_ratio"]) for e in es)
        assert ratio(OLD) == [("rel:0102202210000001", 45.0)]
        assert ratio(date(2026, 3, 17)) == [("rel:0102202210000001", 45.0)]      # 새 보고서 접수 전날: 아직 FY2022
        assert [r for r, _ in ratio(date(2026, 3, 18))] == ["rel:0102202510000001"]  # 접수일: valid_to > as_of 가 거짓 -> 종료
        assert ratio(date(2022, 1, 1)) == []                                     # 접수 전: 아무것도 안 보임
        # 신규 출자는 2023-12-27엔 안 보임
        assert svc.get_relations("99990005", ["HOLDS_SHARES"], "OUT", OLD) == []
        assert len(svc.get_relations("99990005", ["HOLDS_SHARES"], "OUT", LATEST)) == 1

    def test_as_of_none_equals_today(self, svc):
        a = svc.get_relations("99990002")
        b = svc.get_relations("99990002", as_of=date.today())
        assert [e.relation_id for e in a] == [e.relation_id for e in b] and a

    def test_as_of_datetime_accepted(self, svc):
        es = svc.get_relations("99990001", ["HOLDS_SHARES"], "OUT", datetime(2023, 12, 27, 12, 0))
        assert [e.relation_id for e in es] == ["rel:0102202210000001"]

    def test_disposed_stake_zero_rows_at_latest(self, svc):
        """처분 지분(나래화학 -> 바다에너지, FY2022만): 최신 as_of 0행, 2023-12-27 1행."""
        assert all(e.dst_id != "99990006" for e in svc.get_relations("99990004", ["HOLDS_SHARES"], "OUT", LATEST))
        assert svc.get_relations("99990006", direction="IN", as_of=LATEST) == []
        old = svc.get_relations("99990006", direction="IN", as_of=OLD)
        assert [(e.src_id, e.props["share_ratio"]) for e in old] == [("99990004", 15.0)]

    def test_subgraph_as_of(self, svc):
        ids = ["99990001", "99990002", "99990007", "99990008", "nope"]
        ents, edges = svc.subgraph(ids, LATEST)
        assert [e.entity_id for e in ents] == ["99990001", "99990002", "99990007", "99990008"]
        assert sorted(e.relation_id for e in edges) == [
            "rel:0102202510000001", "rel:0102202520000002", "rel:0207202510000001",
            "rel:0207202560000001", "rel:0708202510000001"]
        assert all(e.traversed == "FORWARD" for e in edges)
        _, old = svc.subgraph(ids, OLD)
        assert sorted(e.relation_id for e in old) == [
            "rel:0102202210000001", "rel:0207202210000001", "rel:0708202210000001"]


@pytest.mark.neo4j
class TestSnapshotRows:
    def test_common_and_preferred_two_rows(self, svc):
        """보통주·우선주 동시 보유 주주(김가온)는 2행."""
        es = svc.get_relations("PER:a1a1a1a1a1a1", ["HOLDS_SHARES"], "OUT", LATEST)
        assert sorted((e.props["share_class"], e.props["share_ratio"]) for e in es) == [
            ("COMMON", 35.0), ("PREFERRED", 10.0)]

    def test_parallel_sources_two_rows(self, svc):
        """라온 -> 가온: 타법인출자현황(share_class 없음) + 최대주주현황(COMMON) = 2행, 합치지 않음."""
        es = svc.get_relations("99990001", ["HOLDS_SHARES"], "OUT", LATEST)
        assert sorted((e.dst_id, e.props.get("share_class") or "") for e in es) == [("99990002", ""), ("99990002", "COMMON")]

    def test_tie_picks_relation_id_ascending(self, svc, loaded):
        """basis_date·disclosed_at·confidence 동일 -> relation_id 오름차순 첫 건."""
        base = dict(rel_type="HOLDS_SHARES", src_id="99990009", dst_id="99990010", basis_date=date(2025, 12, 31),
                    disclosed_at=date(2026, 4, 1), method="STRUCTURED_API", confidence=1.0,
                    evidence_ids=["ev:f012025100000000"])
        loaded.load_relations([
            Relation(relation_id="rel:zz00000000000002", props={"share_ratio": 22.0}, **base),
            Relation(relation_id="rel:aa00000000000009", props={"share_ratio": 11.0}, **base),
            Relation(relation_id="rel:mm00000000000001", props={"share_ratio": 33.0}, **base),
        ])
        for direction, eid in (("OUT", "99990009"), ("IN", "99990010"), ("BOTH", "99990009")):
            es = svc.get_relations(eid, ["HOLDS_SHARES"], direction, LATEST)
            assert [(e.relation_id, e.props["share_ratio"]) for e in es] == [("rel:aa00000000000009", 11.0)]
        _, edges = svc.subgraph(["99990009", "99990010"], LATEST)
        assert [e.relation_id for e in edges] == ["rel:aa00000000000009"]

    def test_snapshot_prefers_later_basis_then_disclosed_then_confidence(self, svc, loaded):
        base = dict(rel_type="HOLDS_SHARES", src_id="99990009", dst_id="99990010", method="STRUCTURED_API",
                    evidence_ids=["ev:f012025100000000"])
        loaded.load_relations([
            Relation(relation_id="rel:b1", props={"share_ratio": 1.0}, basis_date=date(2024, 12, 31),
                     disclosed_at=date(2025, 3, 1), confidence=1.0, **base),
            Relation(relation_id="rel:b2", props={"share_ratio": 2.0}, basis_date=date(2025, 12, 31),
                     disclosed_at=date(2026, 3, 1), confidence=0.5, **base),
            Relation(relation_id="rel:b3", props={"share_ratio": 3.0}, basis_date=date(2025, 12, 31),
                     disclosed_at=date(2026, 3, 1), confidence=0.9, **base),
        ])
        es = svc.get_relations("99990009", ["HOLDS_SHARES"], "OUT", LATEST)
        assert [e.relation_id for e in es] == ["rel:b3"]          # basis 최신 -> 같은 접수일 -> confidence 큰 쪽

    def test_min_confidence_applies_after_snapshot(self, svc):
        es = svc.get_relations("99990008", ["HOLDS_SHARES"], "IN", LATEST)
        assert sorted(e.src_id for e in es) == ["99990004", "99990005", "99990007"]
        hi = svc.get_relations("99990008", ["HOLDS_SHARES"], "IN", LATEST, min_confidence=0.95)
        assert sorted(e.src_id for e in hi) == ["99990005", "99990007"]   # 나래화학 0.93 제외

    def test_limit_and_rel_type_filter(self, svc):
        assert len(svc.get_relations("99990008", as_of=LATEST, limit=2)) == 2
        types = {e.rel_type for e in svc.get_relations("99990005", as_of=LATEST)}
        assert types == {"HOLDS_SHARES", "GUARANTEES", "CREDIT_ENHANCEMENT"}
        only = svc.get_relations("99990005", ["GUARANTEES"], "OUT", LATEST)
        assert [e.relation_id for e in only] == ["rel:0508202560000001", "rel:0511202560000001"]


@pytest.mark.neo4j
class TestEdgeShape:
    def test_props_names_restored_and_traversed(self, svc):
        es = svc.get_relations("99990002", ["HOLDS_SHARES"], "BOTH", LATEST)
        by = {e.relation_id: e for e in es}
        out = by["rel:0207202510000001"]            # 가온 -> 아라테크 (가온이 src)
        assert out.traversed == "FORWARD" and (out.src_id, out.dst_id) == ("99990002", "99990007")
        assert out.props["shares"] == 1200000 and "share_count" not in out.props
        assert out.props["book_value_krw"] == 30000000000 and isinstance(out.props["shares"], int)
        inn = by["rel:0102202510000001"]            # 라온 -> 가온 (가온이 dst)
        assert inn.traversed == "BACKWARD" and inn.src_id == "99990001"
        common = by["rel:0102202520000002"]
        assert common.props["share_class"] == "COMMON" and common.props["holder_role"] == "LARGEST_SHAREHOLDER"
        assert common.props["holder_relation_raw"] == "본인"
        assert "is_related_party" not in common.props
        assert out.props["basis_date"] == date(2025, 12, 31) and out.props["disclosed_at"] == date(2026, 3, 19)
        assert out.method == "STRUCTURED_API" and out.confidence == 1.0 and out.evidence_ids

    def test_unknown_entity_gives_empty(self, svc):
        assert svc.get_relations("nope") == []
        assert svc.get_evidence(["ev:nope"]) == []


@pytest.mark.neo4j
class TestEvidence:
    def test_order_and_missing(self, svc):
        ids = ["ev:f012025200000000", "ev:nope", "ev:f012025100000000", "ev:f012025200000000"]
        ev = svc.get_evidence(ids)
        assert [e.evidence_id for e in ev] == ["ev:f012025200000000", "ev:f012025100000000"]
        assert ev[1].rcept_dt == date(2026, 3, 18) and ev[1].bsns_year == 2025

    def test_all_fixture_evidence_roundtrip(self, svc, mini):
        got = svc.get_evidence([e.evidence_id for e in mini["evidence"]])
        assert sorted(e.model_dump_json() for e in got) == sorted(e.model_dump_json() for e in mini["evidence"])


@pytest.mark.neo4j
class TestFinancialsEvents:
    def test_financials(self, svc):
        fs = svc.get_financials("99990002")
        accounts = ["NET_INCOME", "OPERATING_INCOME", "REVENUE", "TOTAL_ASSETS", "TOTAL_EQUITY", "TOTAL_LIABILITIES"]
        assert [(f.fiscal_year, f.account) for f in fs] == [
            (year, account) for year in (2023, 2024, 2025) for account in accounts
        ]
        disclosed_dates = {2023: date(2024, 3, 19), 2024: date(2025, 3, 18), 2025: date(2026, 3, 19)}
        assert all(f.fs_div == "CFS" and f.disclosed_at == disclosed_dates[f.fiscal_year] for f in fs)
        for year in disclosed_dates:
            values = {f.account: f.value_krw for f in fs if f.fiscal_year == year}
            assert values["TOTAL_ASSETS"] == values["TOTAL_LIABILITIES"] + values["TOTAL_EQUITY"]
        fy2024 = svc.get_financials("99990002", years=[2024])
        assert [(f.fact_id, f.account, f.value_krw) for f in fy2024] == [
            ("fin:02f2024000000003", "NET_INCOME", 70_000_000_000),
            ("fin:02f2024000000002", "OPERATING_INCOME", 100_000_000_000),
            ("fin:02f2024000000001", "REVENUE", 1_400_000_000_000),
            ("fin:02f2024000000004", "TOTAL_ASSETS", 1_900_000_000_000),
            ("fin:02f2024000000006", "TOTAL_EQUITY", 760_000_000_000),
            ("fin:02f2024000000005", "TOTAL_LIABILITIES", 1_140_000_000_000),
        ]
        assert all(
            f.entity_id == "99990002" and f.fiscal_year == 2024 and f.fs_div == "CFS"
            and f.disclosed_at == date(2025, 3, 18) and f.evidence_ids == ["ev:f022024700000000"]
            for f in fy2024
        )
        assert svc.get_financials("99990002", years=[2025, 2024]) == fs[6:]

    def test_financials_empty_for_entity_without_data(self, svc):
        assert svc.get_financials("99990001") == []   # M1: 재무 없는 기업은 빈 결과

    def test_events(self, svc):
        evs = svc.get_events()
        assert [e.event_id for e in evs] == ["hyp-0001", "e05202611020001"]   # event_date 내림차순
        e = svc.get_events(entity_id="99990005")[0]
        assert (e.event_type, e.event_date, e.disclosed_at, e.evidence_ids) == (
            "CREDITOR_MGMT_START", date(2026, 11, 2), date(2026, 11, 2), ["ev:f052026600000000"])
        hyp = svc.get_events(entity_id="99990002")[0]
        assert hyp.event_type == "USER_HYPOTHETICAL" and hyp.disclosed_at is None and hyp.evidence_ids == []
        assert [x.event_id for x in svc.get_events(since=date(2026, 11, 15))] == ["hyp-0001"]
        assert svc.get_events(types=["DEFAULT"]) == []
        assert svc.get_events(entity_id="99990001") == []


@pytest.mark.neo4j
class TestSearch:
    def test_stock_code(self, svc):
        assert [e.entity_id for e in svc.search_entities("X00030")] == ["99990003"]
        assert [e.entity_id for e in svc.search_entities(" x00030 ")] == ["99990003"]

    def test_alphanumeric_stock_code(self, svc, loaded):
        loaded.load_entities([Entity(entity_id="12345678", kind="ORG", name_ko="영숫자코드", stock_code="0010V0",
                                     market="KOSPI")])
        assert [e.entity_id for e in svc.search_entities("0010V0")] == ["12345678"]
        assert [e.entity_id for e in svc.search_entities("0010v0")] == ["12345678"]

    def test_numeric_stock_code(self, svc, loaded):
        loaded.load_entities([Entity(entity_id="00126380", kind="ORG", name_ko="삼성전자", stock_code="005930",
                                     market="KOSPI")])
        assert [e.entity_id for e in svc.search_entities("005930")] == ["00126380"]

    def test_partial_name(self, svc):
        got = [e.entity_id for e in svc.search_entities("가온")]
        assert "99990002" in got and "PER:a1a1a1a1a1a1" in got
        assert got[0] == "99990002"          # 접두 일치 + 상장사가 인물보다 앞
        assert [e.entity_id for e in svc.search_entities("전자")] == ["99990002"]

    def test_exact_name_ranks_first(self, svc):
        assert svc.search_entities("가온전자")[0].entity_id == "99990002"

    def test_alias_and_english_name(self, svc):
        assert [e.entity_id for e in svc.search_entities("라온지주")] == ["99990001"]
        assert "UNR:9a1b2c3d4e5f" in [e.entity_id for e in svc.search_entities("gaon america")]
        assert svc.search_entities("RAON HOLDINGS")[0].entity_id == "99990001"

    def test_listed_only_and_limit(self, svc):
        allr = svc.search_entities("가온")
        listed = svc.search_entities("가온", listed_only=True)
        assert {e.entity_id for e in listed} == {"99990002"} and len(allr) > len(listed)
        assert len(svc.search_entities("가온", limit=1)) == 1
        assert svc.search_entities("가온", limit=0) == []

    def test_no_match_and_special_chars(self, svc):
        assert svc.search_entities("존재하지않는회사명") == []
        for q in ('(주)가온', '가온"', "가온 AND", "*", "a:b", "\\"):
            svc.search_entities(q)   # 예외 없이 동작

    def test_returns_entity_models(self, svc):
        e = svc.search_entities("마루소재")[0]
        assert isinstance(e, Entity) and e.market == "KOSDAQ" and e.stock_code == "X00030"


# =================================================================== T-15 재작업 (D-73 등)
def test_edge_props_always_have_time_keys():
    rec = {"rel_type": "HOLDS_SHARES", "src_id": "a", "dst_id": "b",
           "props": {"relation_id": "rel:x", "confidence": 1.0, "method": "STRUCTURED_API", "share_count": 5}}
    e = GraphService._edge(rec)
    assert e.props["shares"] == 5 and "share_count" not in e.props
    assert {"basis_date", "disclosed_at", "valid_to"} <= set(e.props)
    assert e.props["valid_to"] is None


def test_search_limit_capped_and_notifications_not_all_off():
    svc = GraphService(driver=_FakeDriver(), settings=Settings(neo4j_uri="bolt://x", neo4j_user="u", neo4j_password="p"))
    svc.search_entities("가나다", limit=5000)   # 예외 없이 동작
    import inspect
    src = inspect.getsource(GraphService.__init__)
    assert "UNRECOGNIZED" in src and 'min_severity="OFF"' not in src


def test_peers_query_orders_by_name_then_id():
    d = _FakeDriver()
    svc = GraphService(driver=d, settings=Settings(neo4j_uri="bolt://x", neo4j_user="u", neo4j_password="p"))
    svc.get_industry_peers("x")
    assert "ORDER BY peer.name_ko, peer.entity_id" in d.log[-1][0]
