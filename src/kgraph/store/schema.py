"""Neo4j 제약·인덱스 DDL (F-09). `ontology/neo4j_mapping.md` 4장 그대로.

DDL은 이 파일 한 곳에만 둔다. 관계 relation_id 유니크 제약 전환(D-56, architect T-23 결정 대기)은
`RELATION_DDL`(관계 인덱스)을 교체하거나 `RELATION_UNIQUE_DDL`을 채워 `ensure_schema`가 쓰게 하면 된다.
Community 에디션에서 쓸 수 없는 NODE KEY / RELATIONSHIP KEY / IS NOT NULL / IS :: 타입 제약은 금지(D-55, T-05).
"""
from __future__ import annotations

# 노드 유니크 제약
NODE_CONSTRAINT_DDL: list[str] = [
    "CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (n:Entity) REQUIRE n.entity_id IS UNIQUE",
    "CREATE CONSTRAINT evidence_id_unique IF NOT EXISTS FOR (n:Evidence) REQUIRE n.evidence_id IS UNIQUE",
]

# 노드 인덱스 (전문검색 제외)
NODE_INDEX_DDL: list[str] = [
    "CREATE INDEX entity_stock_code IF NOT EXISTS FOR (n:Entity) ON (n.stock_code)",
    "CREATE INDEX entity_ksic_div2 IF NOT EXISTS FOR (n:Entity) ON (n.ksic_div2)",
    "CREATE INDEX entity_market IF NOT EXISTS FOR (n:Entity) ON (n.market)",
    "CREATE INDEX evidence_rcept_no IF NOT EXISTS FOR (n:Evidence) ON (n.rcept_no)",
    "CREATE INDEX evidence_filer IF NOT EXISTS FOR (n:Evidence) ON (n.filer_id, n.api_endpoint)",
]

# 전문검색 인덱스. {analyzer} 자리에 분석기 이름. cjk 미지원 시 FULLTEXT_FALLBACK_ANALYZER 로 대체(4장 대체안:
# standard-no-stop-words + 부분일치 CONTAINS).
FULLTEXT_NAME = "entity_name_ft"
FULLTEXT_ANALYZER = "cjk"
FULLTEXT_FALLBACK_ANALYZER = "standard-no-stop-words"
FULLTEXT_DDL_TEMPLATE = (
    "CREATE FULLTEXT INDEX entity_name_ft IF NOT EXISTS FOR (n:Entity) ON EACH [n.search_text] "
    "OPTIONS {{ indexConfig: {{ `fulltext.analyzer`: '{analyzer}' }} }}"
)

# 관계 인덱스 (M1: HOLDS_SHARES)
RELATION_DDL: list[str] = [
    "CREATE INDEX holds_shares_relation_id IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() ON (r.relation_id)",
    "CREATE INDEX holds_shares_disclosed_at IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() ON (r.disclosed_at)",
]

# M2 유형(MEMBER_OF_GROUP, GUARANTEES, CREDIT_ENHANCEMENT, SUPPLIES_TO) relation_id 인덱스. include_m2=True 일 때만.
RELATION_M2_DDL: list[str] = [
    f"CREATE INDEX {t.lower()}_relation_id IF NOT EXISTS FOR ()-[r:{t}]-() ON (r.relation_id)"
    for t in ("MEMBER_OF_GROUP", "GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO")
]

# D-56 대비 자리: 관계 속성 유니크 제약으로 전환할 때 채운다(예: HOLDS_SHARES relation_id IS UNIQUE). 지금은 비어 있음.
RELATION_UNIQUE_DDL: list[str] = []

# ensure_schema 결과 검증용(문서 4장과 대조): 이름 -> 종류
EXPECTED_CONSTRAINTS = {"entity_id_unique", "evidence_id_unique"}
EXPECTED_INDEXES = {
    "entity_stock_code", "entity_ksic_div2", "entity_market", "evidence_rcept_no", "evidence_filer",
    "entity_name_ft", "holds_shares_relation_id", "holds_shares_disclosed_at",
}


def fulltext_ddl(analyzer: str) -> str:
    return FULLTEXT_DDL_TEMPLATE.format(analyzer=analyzer)
