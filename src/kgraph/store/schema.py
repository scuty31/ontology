"""Neo4j 제약·인덱스 DDL v0.2.0 (F-09). `ontology/neo4j_mapping.md` 4장 그대로.

관계 relation_id는 M2 유형까지 유니크 제약으로 관리한다(D-71).
Community 에디션에서 쓸 수 없는 NODE KEY / RELATIONSHIP KEY / IS NOT NULL / IS :: 타입 제약은 금지(D-55, T-05).
"""
from __future__ import annotations

# 노드 유니크 제약
NODE_CONSTRAINT_DDL: list[str] = [
    "CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (n:Entity) REQUIRE n.entity_id IS UNIQUE",
    "CREATE CONSTRAINT evidence_id_unique IF NOT EXISTS FOR (n:Evidence) REQUIRE n.evidence_id IS UNIQUE",
    "CREATE CONSTRAINT extraction_id_unique IF NOT EXISTS FOR (n:ExtractionActivity) REQUIRE n.extraction_id IS UNIQUE",
    "CREATE CONSTRAINT financial_fact_id_unique IF NOT EXISTS FOR (n:FinancialFact) REQUIRE n.fact_id IS UNIQUE",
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

RELATION_TYPES = ("HOLDS_SHARES", "MEMBER_OF_GROUP", "GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO")
MIGRATION_DDL = "DROP INDEX holds_shares_relation_id IF EXISTS"
LEGACY_OPTIONAL_INDEXES = {f"{kind.lower()}_relation_id" for kind in RELATION_TYPES[1:]}
RELATION_UNIQUE_DDL = [
    f"CREATE CONSTRAINT {kind.lower()}_relation_id_unique IF NOT EXISTS "
    f"FOR ()-[r:{kind}]-() REQUIRE r.relation_id IS UNIQUE"
    for kind in RELATION_TYPES
]
RELATION_DDL = [
    "CREATE INDEX holds_shares_disclosed_at IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() ON (r.disclosed_at)",
]

EXPECTED_CONSTRAINTS = {
    "entity_id_unique", "evidence_id_unique", "extraction_id_unique", "financial_fact_id_unique",
    *(f"{kind.lower()}_relation_id_unique" for kind in RELATION_TYPES),
}
EXPECTED_INDEXES = {
    "entity_stock_code", "entity_ksic_div2", "entity_market", "evidence_rcept_no", "evidence_filer",
    "entity_name_ft", "holds_shares_disclosed_at",
}


def fulltext_ddl(analyzer: str) -> str:
    return FULLTEXT_DDL_TEMPLATE.format(analyzer=analyzer)
