// CQ-02: X의 최대주주와 특수관계인, 각 지분율과 합계 지분율(보통주)
// 상태: 미실행 (Neo4j 미기동). 기대 결과: CQ-02.expected.json
// 파라미터: $x, $as_of
// 대상: holder_role이 있는 HOLDS_SHARES(= X가 제출한 최대주주현황 행)만
// 스냅샷 키: (보유자, 주식종류). 합계는 share_class = 'COMMON' 행의 share_ratio 합.
MATCH (h:Entity)-[r:HOLDS_SHARES]->(x:Entity {entity_id: $x})
WHERE r.holder_role IS NOT NULL
  AND r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
WITH h, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC
WITH h, r.share_class AS share_class, collect(r)[0] AS r
WITH collect({
        holder_id:   h.entity_id,
        holder_name: h.name_ko,
        holder_kind: CASE WHEN h:Person THEN 'PERSON' ELSE 'ORG' END,
        holder_role: r.holder_role,
        relate_raw:  r.holder_relation_raw,
        share_class: share_class,
        share_ratio: r.share_ratio,
        share_count: r.share_count,
        basis_date:  r.basis_date,
        relation_id: r.relation_id,
        evidence_ids: r.evidence_ids
     }) AS rows,
     sum(CASE WHEN share_class = 'COMMON' THEN coalesce(r.share_ratio, 0.0) ELSE 0.0 END) AS total_common_ratio
UNWIND rows AS row
RETURN row.holder_id AS holder_id, row.holder_name AS holder_name, row.holder_kind AS holder_kind,
       row.holder_role AS holder_role, row.relate_raw AS relate_raw, row.share_class AS share_class,
       row.share_ratio AS share_ratio, row.share_count AS share_count, row.basis_date AS basis_date,
       row.relation_id AS relation_id, row.evidence_ids AS evidence_ids, total_common_ratio
ORDER BY share_class, share_ratio DESC, holder_id
