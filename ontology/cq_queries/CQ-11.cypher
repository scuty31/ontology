// CQ-11: X를 위해 채무보증을 제공한 회사 (CQ-10 역방향)
// 상태: **초안, 미실행**(v0.2.0). SPARQL(CQ-11.rq) 실행 검증.
// 파라미터: $x (피보증인 entity_id), $as_of (DATE)
// 같은 보증을 보증인·피보증인이 각각 공시하면 출처 키(filer)가 달라 2행(평행 출처, 숨기지 않음).
MATCH (g:Entity)-[r:GUARANTEES]->(x:Entity {entity_id: $x})
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]})
WITH g, coalesce(ev.filer_id, ev.source_type) AS source_key, ev.filer_id AS filer_id, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC
WITH g, source_key, filer_id, collect(r) AS rs
UNWIND [q IN rs WHERE q.basis_date = rs[0].basis_date AND q.disclosed_at = rs[0].disclosed_at] AS r
RETURN g.entity_id     AS guarantor_id,
       g.name_ko       AS guarantor_name,
       g.market        AS market,
       r.amount_orig   AS amount_original,
       r.currency      AS currency,
       r.amount_krw    AS amount_krw,
       r.amount_basis  AS amount_basis,
       r.creditor_name AS creditor_name,
       r.basis_date    AS basis_date,
       r.method        AS method,
       r.confidence    AS confidence,
       filer_id,
       r.relation_id   AS relation_id,
       r.evidence_ids  AS evidence_ids
ORDER BY guarantor_id, relation_id
