// CQ-01: T 시점에 X가 직접 출자한 법인과 지분율·보유 주식수·장부가액
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-14, 2026-12-02, 수정 0건). 기대 결과: CQ-01.expected.json (컬럼은 snake_case로 대응)
// 파라미터: $x (entity_id), $as_of (date, 필수 — 애플리케이션이 None을 오늘 날짜로 치환해 전달)
// 규칙: 가시성 = disclosed_at <= $as_of AND (valid_to IS NULL OR valid_to > $as_of)
//       스냅샷 = (피출자, 주식종류, 출처 구분[v0.1.2: holder_role 유무]) 그룹마다 basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC 첫 건
MATCH (x:Entity {entity_id: $x})-[r:HOLDS_SHARES]->(z:Entity)
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
WITH z, coalesce(r.share_class, 'UNSPECIFIED') AS share_class, r.holder_role IS NOT NULL AS from_holder_report, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC
WITH z, share_class, from_holder_report, collect(r)[0] AS r
RETURN z.entity_id        AS investee_id,
       z.name_ko          AS investee_name,
       z.market           AS market,
       share_class,
       r.share_ratio      AS share_ratio,
       r.share_count      AS share_count,
       r.book_value_krw   AS book_value_krw,
       r.basis_date       AS basis_date,
       r.relation_id      AS relation_id,
       r.evidence_ids     AS evidence_ids
ORDER BY share_ratio DESC, investee_id, share_class
