"""Neo4j 테스트 인스턴스 스모크 (F-32 / T-05): 접속, 쓰기/읽기, 정리.

실행: .venv/Scripts/python scripts/neo4j.py up test  후  .venv/Scripts/python -m pytest -m neo4j
"""
from __future__ import annotations

import datetime as dt

import pytest

pytestmark = pytest.mark.neo4j

EXPECTED_VERSION = "5.26.34"  # docker-compose.yml 이미지 태그와 같아야 한다
EXPECTED_EDITION = "community"


def test_connect_and_server_version(neo4j_driver, neo4j_settings):
    assert neo4j_settings.uri.endswith(":7688"), "테스트는 neo4j-test(7688)만 써야 한다"
    neo4j_driver.verify_connectivity()
    rec = neo4j_driver.execute_query(
        "CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0] AS version, edition"
    ).records[0]
    assert rec["name"] == "Neo4j Kernel"
    assert rec["version"] == EXPECTED_VERSION
    assert rec["edition"] == EXPECTED_EDITION


def test_write_then_read_roundtrip(neo4j_db):
    basis = dt.date(2025, 12, 31)
    neo4j_db.execute_query(
        """
        CREATE (a:Entity:Organization {entity_id: $a, name_ko: '삼성전자', aliases: ['삼성전자주식회사', 'Samsung Electronics']})
        CREATE (b:Entity:Organization {entity_id: $b, name_ko: '삼성디스플레이'})
        CREATE (a)-[:HOLDS_SHARES {relation_id: 'rel:smoke', share_ratio: 84.8, share_count: 221969004,
                                   basis_date: $basis, disclosed_at: date('2026-03-10')}]->(b)
        """,
        a="DART:smoke-a", b="DART:smoke-b", basis=basis,
    )
    records = neo4j_db.execute_query(
        """
        MATCH (a:Entity {entity_id: $a})-[r:HOLDS_SHARES]->(b:Entity)
        WHERE r.disclosed_at <= $as_of
        RETURN a.name_ko AS a_name, a.aliases AS aliases, b.name_ko AS b_name,
               r.share_ratio AS ratio, r.share_count AS cnt, r.basis_date AS basis
        """,
        a="DART:smoke-a", as_of=dt.date(2026, 12, 1),
    ).records
    assert len(records) == 1
    r = records[0]
    assert (r["a_name"], r["b_name"]) == ("삼성전자", "삼성디스플레이")  # 한글 왕복
    assert r["aliases"] == ["삼성전자주식회사", "Samsung Electronics"]   # LIST<STRING>
    assert r["ratio"] == pytest.approx(84.8)
    assert r["cnt"] == 221969004                                          # INTEGER
    assert r["basis"].to_native() == basis                                # DATE 왕복(neo4j.time.Date)
    # as_of 이전이면 보이지 않음 (DATE 비교)
    early = neo4j_db.execute_query(
        "MATCH (:Entity {entity_id: $a})-[r:HOLDS_SHARES]->() WHERE r.disclosed_at <= $as_of RETURN r",
        a="DART:smoke-a", as_of=dt.date(2026, 3, 9)).records
    assert early == []


def test_cleanup_empties_db(neo4j_db, neo4j_clear):
    neo4j_db.execute_query("UNWIND range(1, 50) AS i CREATE (:SmokeTmp {i: i})-[:SMOKE_REL]->(:SmokeTmp)")
    assert neo4j_db.execute_query("MATCH (n) RETURN count(n) AS c").records[0]["c"] == 100
    neo4j_clear(neo4j_db)
    assert neo4j_db.execute_query("MATCH (n) RETURN count(n) AS c").records[0]["c"] == 0
    assert neo4j_db.execute_query("MATCH ()-[r]->() RETURN count(r) AS c").records[0]["c"] == 0


def test_settings_injection_points_to_test_instance(neo4j_settings):
    """neo4j 마커 테스트에서는 get_settings()가 테스트 인스턴스를 가리킨다(실데이터 인스턴스 오접속 방지)."""
    cfg = pytest.importorskip("kgraph.common.config")
    s = cfg.get_settings()
    assert s.neo4j_uri == neo4j_settings.uri
    assert s.neo4j_user == neo4j_settings.user
    assert s.neo4j_password is not None
    assert s.neo4j_password.get_secret_value() == neo4j_settings.password
