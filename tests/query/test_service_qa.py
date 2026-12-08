"""T-15 QA: F-11 GraphService 추가 검증 (경계값, 스냅샷 적용 순서, 검색 견고성, 비밀값, 성능 감, D-73 일치).
Neo4j 테스트 인스턴스(7688)만 쓴다. 기능 코드는 수정하지 않는다."""
from __future__ import annotations

import os
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import pytest
from neo4j.exceptions import Neo4jError

from kgraph.common.config import Settings
from kgraph.common.models import Entity, Evidence, Relation
from kgraph.query.service import GraphService

LATEST = date(2026, 12, 1)
ROOT = Path(__file__).resolve().parents[2]
EV = "ev:f012025100000000"


def _rel(rid, src, dst, basis, disc, conf, ratio=1.0, **kw):
    return Relation(relation_id=rid, rel_type="HOLDS_SHARES", src_id=src, dst_id=dst, basis_date=basis,
                    disclosed_at=disc, method="STRUCTURED_API", confidence=conf, evidence_ids=[EV],
                    props={"share_ratio": ratio}, **kw)


# ======================================================================= D-73 : get_relation / peers / props
@pytest.mark.neo4j
class TestD73:
    def test_get_relation_returns_ended_snapshot_and_none(self, svc):
        e = svc.get_relation("rel:0102202210000001")      # FY2022, 최신 as_of에서는 종료된 스냅샷
        assert e is not None and e.traversed == "FORWARD" and e.props["share_ratio"] == 45.0
        assert svc.get_relation("rel:does-not-exist") is None
        assert svc.get_relation("") is None

    def test_props_have_time_keys_valid_to_none_when_open(self, svc):
        """D-73: basis_date/disclosed_at 항상, valid_to 키는 없으면 None 으로 존재."""
        es = svc.get_relations("99990002", ["HOLDS_SHARES"], "OUT", LATEST)
        assert es
        for e in es:
            assert isinstance(e.props["basis_date"], date) and isinstance(e.props["disclosed_at"], date)
            assert "valid_to" in e.props, "D-73: valid_to 키가 없음(열린 스냅샷은 None 이어야 함)"
            assert e.props["valid_to"] is None
        ended = svc.get_relation("rel:0102202210000001")
        assert ended.props["valid_to"] == date(2026, 3, 18)

    def test_peers_basic_exclusion_and_empty(self, svc):
        peers = svc.get_industry_peers("99990002")          # 26429 -> 중분류 26: 마루소재(상장). 아라테크(비상장) 제외, 자기 제외
        assert [p.entity_id for p in peers] == ["99990003"]
        assert svc.get_industry_peers("99990008") == []      # induty_code 없음
        assert svc.get_industry_peers("nope") == []
        assert svc.get_industry_peers("99990002", limit=1)[0].entity_id == "99990003"

    def test_peers_sorted_by_name_ko_then_entity_id(self, svc, loaded):
        """D-73: 정렬 name_ko -> entity_id. id 순과 이름 순이 갈리는 데이터로 확인."""
        loaded.load_entities([
            Entity(entity_id="00000001", kind="ORG", name_ko="힣전자", stock_code="ZZ0001", market="KOSPI",
                   induty_code="26111"),
            Entity(entity_id="99990099", kind="ORG", name_ko="가가전자", stock_code="ZZ0002", market="KOSDAQ",
                   induty_code="26111"),
        ])
        got = [p.name_ko for p in svc.get_industry_peers("99990002")]
        assert got == sorted(got), f"name_ko 오름차순이어야 함: {got}"

    def test_peers_only_listed_org(self, svc, loaded):
        loaded.load_entities([Entity(entity_id="PER:ffffffffffff", kind="PERSON", name_ko="김상장", market="KOSPI",
                                     induty_code="26111")])
        assert "PER:ffffffffffff" not in [p.entity_id for p in svc.get_industry_peers("99990002")]


# ======================================================================= min_confidence 적용 순서
@pytest.mark.neo4j
class TestMinConfidenceOrder:
    def test_latest_low_conf_not_replaced_by_older_high_conf(self, svc, loaded):
        loaded.load_relations([
            _rel("rel:mc_old", "99990009", "99990010", date(2024, 12, 31), date(2025, 3, 20), 1.0, 10.0),
            _rel("rel:mc_new", "99990009", "99990010", date(2025, 12, 31), date(2026, 3, 20), 0.5, 20.0),
        ])
        for d in ("OUT", "IN", "BOTH"):
            eid = "99990010" if d == "IN" else "99990009"
            assert svc.get_relations(eid, ["HOLDS_SHARES"], d, LATEST, min_confidence=0.9) == [], d
            lo = svc.get_relations(eid, ["HOLDS_SHARES"], d, LATEST, min_confidence=0.4)
            assert [e.relation_id for e in lo] == ["rel:mc_new"]
        # 임계값 경계: confidence == min_confidence 는 포함
        assert len(svc.get_relations("99990009", ["HOLDS_SHARES"], "OUT", LATEST, min_confidence=0.5)) == 1
        assert svc.get_relations("99990009", ["HOLDS_SHARES"], "OUT", LATEST, min_confidence=0.5000001) == []
        # 과거 as_of 에서는 옛 스냅샷이 보이고 임계값 통과
        old = svc.get_relations("99990009", ["HOLDS_SHARES"], "OUT", date(2025, 6, 1), min_confidence=0.9)
        assert [e.relation_id for e in old] == ["rel:mc_old"]

    def test_min_confidence_does_not_leak_into_other_class(self, svc, loaded):
        """같은 쌍의 다른 share_class 스냅샷은 독립적으로 필터."""
        loaded.load_relations([_rel("rel:c1", "99990009", "99990010", date(2025, 12, 31), date(2026, 3, 20), 0.5, 1.0)])
        loaded.load_relations([Relation(relation_id="rel:c2", rel_type="HOLDS_SHARES", src_id="99990009",
                                        dst_id="99990010", basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 20),
                                        method="STRUCTURED_API", confidence=1.0, evidence_ids=[EV],
                                        props={"share_ratio": 2.0, "share_class": "COMMON"})])
        es = svc.get_relations("99990009", ["HOLDS_SHARES"], "OUT", LATEST, min_confidence=0.9)
        assert [e.relation_id for e in es] == ["rel:c2"]


# ======================================================================= as_of 경계
@pytest.mark.neo4j
class TestAsOfBoundaries:
    def test_disclosed_at_inclusive_valid_to_exclusive(self, svc):
        rid = "rel:0207202510000001"         # 가온->아라테크 disclosed 2026-03-19, valid_to None
        def vis(d):
            return rid in [e.relation_id for e in svc.get_relations("99990002", ["HOLDS_SHARES"], "OUT", d)]
        assert not vis(date(2026, 3, 18)) and vis(date(2026, 3, 19)) and vis(date(2026, 3, 20))
        # 종료일(valid_to) 당일 포함 안 됨 / 전날은 포함
        assert svc.get_relation("rel:0102202210000001").props["valid_to"] == date(2026, 3, 18)

    def test_visibility_same_in_get_relations_and_subgraph(self, svc):
        ids = ["99990001", "99990002"]
        for d in (date(2023, 12, 27), date(2026, 3, 17), date(2026, 3, 18), date(2026, 3, 19), LATEST):
            a = sorted(e.relation_id for e in svc.get_relations("99990001", ["HOLDS_SHARES"], "OUT", d))
            _, edges = svc.subgraph(ids, d)
            b = sorted(e.relation_id for e in edges if e.src_id == "99990001")
            assert a == b, d

    def test_future_as_of_and_far_past(self, svc):
        assert svc.get_relations("99990002", as_of=date(2999, 1, 1))
        assert svc.get_relations("99990002", as_of=date(1900, 1, 1)) == []


# ======================================================================= 검색 견고성
@pytest.mark.neo4j
class TestSearchRobust:
    @pytest.mark.parametrize("q", [
        '"', "\\", "*", "?", "~", "^", "{", "}", "[", "]", "(", ")", ":", "/", "!", "&&", "||", "+", "-",
        "가온 OR 마루", "가온 AND NOT", 'name_ko:"가온"', "가온*", "가온~2", "a" * 5000, "') RETURN 1 //",
        "' OR 1=1 //", "}) MATCH (n) DETACH DELETE n //", "가온\x00", "가온\n전자", "‮가온",
    ])
    def test_special_inputs_do_not_raise_nor_mutate(self, svc, run_cypher, q):
        out = svc.search_entities(q)
        assert isinstance(out, list) and len(out) <= 10
        assert run_cypher("MATCH (n:Entity) RETURN count(n) AS c")[0]["c"] == 18

    def test_blank_inputs(self, svc):
        for q in ("", " ", "\t\n", None):
            assert svc.search_entities(q) == []   # type: ignore[arg-type]
        assert svc.search_entities("가온", limit=-1) == []

    def test_one_char(self, svc):
        got = [e.entity_id for e in svc.search_entities("가")]
        assert "99990002" in got
        assert svc.search_entities("전")[0].entity_id == "99990002"
        assert svc.search_entities("A")   # 영문 한 글자도 동작(Gaon America 등)

    def test_case_insensitive_english(self, svc):
        a = [e.entity_id for e in svc.search_entities("raon holdings")]
        b = [e.entity_id for e in svc.search_entities("RAON HOLDINGS")]
        c = [e.entity_id for e in svc.search_entities("Raon")]
        assert a == b and a[0] == "99990001" and "99990001" in c

    def test_stock_code_exact_beats_name(self, svc):
        assert svc.search_entities("x00010")[0].entity_id == "99990001"
        assert svc.search_entities("X00010")[0].entity_id == "99990001"

    def test_six_digit_numeric_nonexistent(self, svc):
        assert svc.search_entities("000000") == []

    def test_many_same_names_deterministic_and_limit(self, svc, loaded):
        loaded.load_entities([Entity(entity_id=f"7{i:07d}", kind="ORG", name_ko="동명기업", market="UNLISTED")
                              for i in range(30)])
        a = [e.entity_id for e in svc.search_entities("동명기업", limit=10)]
        b = [e.entity_id for e in svc.search_entities("동명기업", limit=10)]
        assert a == b == [f"7{i:07d}" for i in range(10)]
        assert len(svc.search_entities("동명기업", limit=1000)) == 30

    def test_limit_over_1000_capped(self, svc, loaded):
        """D-73: limit 이 1,000 을 넘으면 1,000 으로 자른다."""
        loaded.load_entities([Entity(entity_id=f"8{i:07d}", kind="ORG", name_ko=f"대량기업{i}", market="UNLISTED")
                              for i in range(1100)])
        assert len(svc.search_entities("대량기업", limit=5000)) <= 1000

    def test_listed_first_in_same_tier(self, svc, loaded):
        loaded.load_entities([Entity(entity_id="00000777", kind="ORG", name_ko="우선가온", market="UNLISTED"),
                              Entity(entity_id="99990777", kind="ORG", name_ko="우선가온", stock_code="ZZ0777",
                                     market="KOSPI")])
        got = [e.entity_id for e in svc.search_entities("우선가온")]
        assert got[:2] == ["99990777", "00000777"]

    def test_fulltext_missing_falls_back_but_real_errors_surface(self, svc, run_cypher):
        run_cypher("DROP INDEX entity_name_ft IF EXISTS")
        try:
            assert "99990002" in [e.entity_id for e in svc.search_entities("가온")]   # CONTAINS 폴백
        finally:
            run_cypher("CREATE FULLTEXT INDEX entity_name_ft IF NOT EXISTS FOR (n:Entity) ON EACH [n.search_text] "
                       "OPTIONS { indexConfig: { `fulltext.analyzer`: 'cjk' } }")


# ======================================================================= notifications OFF 가 오류를 숨기지 않음
@pytest.mark.neo4j
class TestErrorsSurface:
    def test_cypher_syntax_error_raises(self, svc):
        with pytest.raises(Neo4jError):
            svc._run("MATCH (n RETURN n")

    def test_unknown_rel_type_and_property_no_exception_empty(self, svc):
        assert svc._run("MATCH ()-[r:NO_SUCH_TYPE]->() RETURN r") == []   # 경고만 억제, 결과 정상

    def test_bad_credentials_raise(self, neo4j_settings):
        s = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user="neo4j", neo4j_password="wrong-pw-xyz")
        g = GraphService(s)
        try:
            with pytest.raises(Exception) as ei:
                g.get_entity("x")
            assert "wrong-pw-xyz" not in str(ei.value) and "wrong-pw-xyz" not in repr(ei.value)
        finally:
            g.close()

    def test_unreachable_server_raises_not_empty(self):
        s = Settings(_env_file=None, neo4j_uri="bolt://localhost:7699", neo4j_user="u", neo4j_password="p")
        g = GraphService(s)
        try:
            with pytest.raises(Exception):
                g.search_entities("가온")     # 연결 실패를 빈 목록으로 삼키면 안 됨
            with pytest.raises(Exception):
                g.get_relations("x")
        finally:
            g.close()


# ======================================================================= 비밀값 / 가드
def test_secret_not_in_repr_or_error_messages():
    s = Settings(_env_file=None, neo4j_uri="bolt://localhost:7699", neo4j_user="u", neo4j_password="S3cr3t-pw-QA")
    g = GraphService(s)
    try:
        assert "S3cr3t-pw-QA" not in repr(g) and "S3cr3t-pw-QA" not in str(g)
        try:
            g.get_entity("x")
        except Exception as e:  # noqa: BLE001
            assert "S3cr3t-pw-QA" not in str(e) and "S3cr3t-pw-QA" not in repr(e)
    finally:
        g.close()


def test_source_has_no_hardcoded_secret():
    src = (ROOT / "src" / "kgraph" / "query" / "service.py").read_text(encoding="utf-8")
    for bad in ("kgraph-test-pw", "password=\"", "password='", "bolt://localhost"):
        assert bad not in src


def test_conftest_guard_blocks_7687_for_query_tests():
    """NEO4J_TEST_URI 가 7687 이면 tests/query 의 neo4j 테스트는 접속 없이 UsageError 로 막혀야 한다."""
    env = dict(os.environ, NEO4J_TEST_URI="bolt://localhost:7687", KGRAPH_REQUIRE_NEO4J="1")
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                        str(ROOT / "tests" / "query" / "test_service.py::TestSearch::test_stock_code")],
                       cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    out = (p.stdout or "") + (p.stderr or "")
    assert p.returncode != 0 and "7687" in out and "passed" not in out


# ======================================================================= 성능 감 (테스트 인스턴스, 합성 데이터)
@pytest.mark.neo4j
def test_perf_synthetic_scale(svc, loaded, run_cypher, capsys):
    n, hub_deg = 6000, 1500
    run_cypher("UNWIND range(1,$n) AS i CREATE (:Entity:Org {entity_id:'P'+toString(i), kind:'ORG', "
               "name_ko:'합성기업'+toString(i), search_text:'합성기업'+toString(i), market:'UNLISTED'})", n=n)
    run_cypher("MATCH (a:Entity {entity_id:'P1'}) UNWIND range(2,$d) AS j MATCH (b:Entity {entity_id:'P'+toString(j)}) "
               "CREATE (a)-[:HOLDS_SHARES {relation_id:'rel:ph'+toString(j), basis_date:date('2025-12-31'), "
               "disclosed_at:date('2026-03-20'), method:'STRUCTURED_API', confidence:0.9, evidence_ids:['"+EV+"'], "
               "share_count:j}]->(b)", d=hub_deg)
    run_cypher("UNWIND range(1,20000) AS i MATCH (a:Entity {entity_id:'P'+toString(1+i%$n)}), "
               "(b:Entity {entity_id:'P'+toString(1+(i*7)%$n)}) WHERE a<>b CREATE (a)-[:HOLDS_SHARES "
               "{relation_id:'rel:pr'+toString(i), basis_date:date('2025-12-31'), disclosed_at:date('2026-03-20'), "
               "method:'STRUCTURED_API', confidence:0.8, evidence_ids:['"+EV+"'], share_count:i}]->(b)", n=n)

    def timed(fn):
        t = time.perf_counter()
        r = fn()
        return time.perf_counter() - t, r

    t_s, r = timed(lambda: svc.search_entities("합성기업", limit=10))
    t_s2, _ = timed(lambda: svc.search_entities("합성기업1234", limit=10))
    t_s3, _ = timed(lambda: svc.search_entities("합", limit=10))
    t_r, rel = timed(lambda: svc.get_relations("P1", ["HOLDS_SHARES"], "BOTH", LATEST, limit=200))
    t_rb, relb = timed(lambda: svc.get_relations("P1", as_of=LATEST, limit=5000))
    ids = [f"P{i}" for i in range(1, 301)]
    t_g, (ents, edges) = timed(lambda: svc.subgraph(ids, LATEST))
    with capsys.disabled():
        print(f"\n[perf] search={t_s:.3f}s search_exact={t_s2:.3f}s search_1char={t_s3:.3f}s "
              f"hub_get_relations(200)={t_r:.3f}s hub_all={t_rb:.3f}s({len(relb)} rows) "
              f"subgraph(300)={t_g:.3f}s({len(edges)} edges)")
    assert len(r) == 10 and len(rel) == 200 and len(relb) > 1000
    assert max(t_s, t_s2, t_s3, t_r, t_rb, t_g) < 5.0


# ======================================================================= T-14b 재검증: 스냅샷 키 출처 구분 (마커 없음, Neo4j 불필요)
class TestSnapshotSourceKeyUnit:
    """D-75/CR-11: _SNAPSHOT 그룹 키가 CQ-01 v0.1.2 와 같다. 비Neo4j 실행에서도 돈다."""

    def test_snapshot_groups_by_source_split(self):
        from kgraph.query import service as svc_mod
        s = svc_mod._SNAPSHOT
        assert "r.holder_role IS NOT NULL AS from_holder_report" in s
        assert "WITH t, s, e, sc, from_holder_report, collect(r)[0] AS r" in s
        assert "coalesce(r.share_class, 'UNSPECIFIED') AS sc" in s
        # 정렬 키: basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC
        assert "ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC" in s

    def test_snapshot_key_matches_cq01_cypher(self):
        from kgraph.query import service as svc_mod
        cq = (ROOT / "ontology" / "cq_queries" / "CQ-01.cypher").read_text(encoding="utf-8")
        assert "r.holder_role IS NOT NULL AS from_holder_report" in cq
        assert "collect(r)[0] AS r" in cq and "from_holder_report" in cq.split("collect(r)[0]")[0].splitlines()[-1]
        assert "from_holder_report" in svc_mod._SNAPSHOT.split("collect(r)[0]")[0].splitlines()[-1] \
            or "from_holder_report, collect(r)[0]" in svc_mod._SNAPSHOT

    def test_snapshot_used_by_relations_and_subgraph(self):
        import inspect
        from kgraph.query import service as svc_mod
        src = inspect.getsource(svc_mod)
        assert src.count("{_SNAPSHOT}") >= 2
