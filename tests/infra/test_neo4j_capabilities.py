"""Neo4j 환경 기능 확인 (F-32 / T-05). 결과 기록: docs/decisions.md D-54~D-57, docs/reports/cq_cypher_feedback.md "환경" 절.

이미지 버전을 바꾸면 이 테스트로 가정(cjk·QPP·관계 유니크 제약·Community 제약·APOC 미사용)이 여전히 맞는지 확인한다.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.neo4j

ROOT = Path(__file__).resolve().parents[2]
MAPPING = ROOT / "ontology" / "neo4j_mapping.md"


def _mapping_ddl() -> list[str]:
    """neo4j_mapping.md 4장 첫 cypher 블록의 DDL 문장(주석 제외)."""
    text = MAPPING.read_text(encoding="utf-8")
    sec4 = re.split(r"^## 4\.", text, flags=re.M)[1]
    block = re.search(r"```cypher\n(.*?)```", sec4, re.S).group(1)
    body = "\n".join(line for line in block.splitlines() if not line.strip().startswith("//"))
    return [s.strip() for s in body.split(";") if s.strip()]


def _plan_ops(plan: dict) -> list[str]:
    ops, stack = [], [plan]
    while stack:
        p = stack.pop()
        ops.append(p["operatorType"])
        stack.extend(p.get("children", []))
    return ops


def test_fulltext_cjk_analyzer_available(neo4j_driver):
    rec = neo4j_driver.execute_query(
        "CALL db.index.fulltext.listAvailableAnalyzers() YIELD analyzer RETURN collect(analyzer) AS a"
    ).records[0]
    assert "cjk" in rec["a"]
    assert "standard-no-stop-words" in rec["a"]  # 문서상 대체안


def test_mapping_ddl_runs_twice_and_matches(neo4j_empty_db):
    db = neo4j_empty_db
    stmts = _mapping_ddl()
    assert len(stmts) == 17, stmts
    assert stmts[0] == "DROP INDEX holds_shares_relation_id IF EXISTS"
    db.execute_query(
        "CREATE INDEX holds_shares_relation_id FOR ()-[r:HOLDS_SHARES]-() ON (r.relation_id)")
    for _ in range(2):  # IF NOT EXISTS → 재실행 안전
        for stmt in stmts:
            db.execute_query(stmt)
    db.execute_query("CALL db.awaitIndexes(60)")
    idx = {r["name"]: r for r in db.execute_query(
        "SHOW INDEXES YIELD name, type, state, options WHERE type <> 'LOOKUP' "
        "RETURN name, type, state, options.indexConfig['fulltext.analyzer'] AS analyzer").records}
    cons = {r["name"] for r in db.execute_query("SHOW CONSTRAINTS YIELD name RETURN name").records}
    expected_constraints = {
        "entity_id_unique", "evidence_id_unique", "extraction_id_unique", "financial_fact_id_unique",
        "holds_shares_relation_id_unique", "member_of_group_relation_id_unique",
        "guarantees_relation_id_unique", "credit_enhancement_relation_id_unique", "supplies_to_relation_id_unique",
    }
    assert cons == expected_constraints
    assert set(idx) == expected_constraints | {
        "entity_stock_code", "entity_ksic_div2", "entity_market", "evidence_rcept_no", "evidence_filer",
        "entity_name_ft", "holds_shares_disclosed_at",
    }
    assert all(idx[name]["type"] == "RANGE" for name in expected_constraints)
    assert all(r["state"] == "ONLINE" for r in idx.values())
    assert idx["entity_name_ft"]["type"] == "FULLTEXT" and idx["entity_name_ft"]["analyzer"] == "cjk"

    # cjk 전문검색이 한글(2-gram)·영문 모두 동작
    db.execute_query(
        "CREATE (:Entity {entity_id: 'E1', search_text: '삼성전자 Samsung Electronics'}),"
        "       (:Entity {entity_id: 'E2', search_text: '에스케이하이닉스 SK hynix'})")
    db.execute_query("CALL db.awaitIndexes(60)")

    def hits(term: str) -> list[str]:
        return [r["id"] for r in db.execute_query(
            "CALL db.index.fulltext.queryNodes('entity_name_ft', $t) YIELD node RETURN node.entity_id AS id",
            t=term).records]

    assert hits("삼성전자") == ["E1"]
    assert hits("하이닉스") == ["E2"]
    assert hits("samsung") == ["E1"]


def test_relationship_uniqueness_constraint_supported_in_community(neo4j_empty_db):
    from neo4j.exceptions import ConstraintError

    db = neo4j_empty_db
    db.execute_query("CREATE CONSTRAINT t05_rel_uniq IF NOT EXISTS FOR ()-[r:T05_REL]-() REQUIRE r.relation_id IS UNIQUE")
    try:
        db.execute_query("CREATE (:T05 {k: 1})-[:T05_REL {relation_id: 'r1'}]->(:T05 {k: 2})")
        with pytest.raises(ConstraintError):
            db.execute_query("MATCH (a:T05 {k: 1}), (b:T05 {k: 2}) CREATE (a)-[:T05_REL {relation_id: 'r1'}]->(b)")
        plan = db.execute_query(
            "EXPLAIN MATCH (a:T05 {k: 1}), (b:T05 {k: 2}) MERGE (a)-[r:T05_REL {relation_id: $id}]->(b)", id="r1"
        ).summary.plan
        ops = _plan_ops(plan)
        assert any("RelationshipUniqueIndexSeek" in o for o in ops), ops  # MERGE가 제약 인덱스로 seek
    finally:
        db.execute_query("DROP CONSTRAINT t05_rel_uniq IF EXISTS")
        db.execute_query("MATCH (n:T05) DETACH DELETE n")


def test_uniqueness_constraint_blocked_by_existing_plain_index(neo4j_empty_db):
    """같은 스키마에 일반 인덱스가 있으면 유니크 제약 생성이 실패한다(IF NOT EXISTS여도).
    4장 DDL의 holds_shares_relation_id 인덱스를 제약으로 바꿀 때는 인덱스를 먼저 DROP해야 함."""
    from neo4j.exceptions import ClientError

    db = neo4j_empty_db
    db.execute_query("CREATE INDEX t05_idx IF NOT EXISTS FOR ()-[r:T05_REL3]-() ON (r.relation_id)")
    try:
        with pytest.raises(ClientError) as ei:
            db.execute_query(
                "CREATE CONSTRAINT t05_u3 IF NOT EXISTS FOR ()-[r:T05_REL3]-() REQUIRE r.relation_id IS UNIQUE")
        assert "IndexAlreadyExists" in (ei.value.code or "")
    finally:
        db.execute_query("DROP CONSTRAINT t05_u3 IF EXISTS")
        db.execute_query("DROP INDEX t05_idx IF EXISTS")


def test_enterprise_only_constraints_rejected(neo4j_empty_db):
    """Community: 키·존재 제약은 미지원 → ensure_schema에 넣지 말 것."""
    from neo4j.exceptions import Neo4jError

    for ddl in (
        "CREATE CONSTRAINT t05_key FOR (n:T05) REQUIRE n.k IS NODE KEY",
        "CREATE CONSTRAINT t05_exists FOR ()-[r:T05_REL]-() REQUIRE r.relation_id IS NOT NULL",
    ):
        with pytest.raises(Neo4jError):
            neo4j_empty_db.execute_query(ddl)


def test_single_database_only(neo4j_driver):
    """Community: CREATE DATABASE 미지원 → 실데이터/테스트는 인스턴스(컨테이너)로 분리(D-39)."""
    from neo4j.exceptions import Neo4jError

    with pytest.raises(Neo4jError):
        neo4j_driver.execute_query("CREATE DATABASE t05probe IF NOT EXISTS", database_="system")


def test_quantified_path_pattern_supported(neo4j_db):
    neo4j_db.execute_query(
        "CREATE (:E {id:'a'})-[:H {d: date('2024-01-01')}]->(:E {id:'b'})-[:H {d: date('2024-01-01')}]->"
        "(:E {id:'c'})-[:H {d: date('2026-01-01')}]->(:E {id:'e'})")
    as_of = dt.date(2025, 1, 1)
    qpp = neo4j_db.execute_query(
        "MATCH p = (a:E {id:'a'}) (()-[r:H WHERE r.d <= $as_of]-()){1,3} (b:E) RETURN b.id AS b ORDER BY length(p)",
        as_of=as_of).records
    varlen = neo4j_db.execute_query(
        "MATCH p = (a:E {id:'a'})-[:H*1..3]-(b:E) WHERE all(r IN relationships(p) WHERE r.d <= $as_of) "
        "RETURN b.id AS b ORDER BY length(p)", as_of=as_of).records
    assert [r["b"] for r in qpp] == [r["b"] for r in varlen] == ["b", "c"]


def test_apoc_not_installed(neo4j_driver):
    """결정: APOC 미사용(D-55). 적재 코드는 APOC 없이 동작해야 한다(레이블은 kind별 SET)."""
    from neo4j.exceptions import Neo4jError

    with pytest.raises(Neo4jError):
        neo4j_driver.execute_query("RETURN apoc.version() AS v")
