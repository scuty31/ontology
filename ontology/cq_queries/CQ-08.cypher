// CQ-08: 비상장 법인 Z에 공동 출자한 상장사 전체와 각 지분율
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-14, 2026-12-02, 수정 0건). 기대 결과: CQ-08.expected.json
// 파라미터: $z, $as_of
// Z가 상장사(:Listed)면 결과 없음. 스냅샷 키 = (출자자, 주식종류, 출처 구분[v0.1.2: holder_role 유무]).
MATCH (y:Listed)-[r:HOLDS_SHARES]->(z:Entity {entity_id: $z})
WHERE NOT z:Listed
  AND r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
WITH y, coalesce(r.share_class, 'UNSPECIFIED') AS share_class, r.holder_role IS NOT NULL AS from_holder_report, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC
WITH y, share_class, from_holder_report, collect(r)[0] AS r
RETURN y.entity_id       AS holder_id,
       y.name_ko         AS holder_name,
       y.market          AS market,
       share_class,
       r.share_ratio     AS share_ratio,
       r.book_value_krw  AS book_value_krw,
       r.basis_date      AS basis_date,
       r.confidence      AS confidence,
       r.relation_id     AS relation_id,
       r.evidence_ids    AS evidence_ids
ORDER BY share_ratio DESC, holder_id
