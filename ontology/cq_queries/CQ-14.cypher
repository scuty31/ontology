// CQ-14: X가 제공한 PF 신용보강(채무인수·자금보충·책임준공 등)의 상대방·금액·유형
// 상태: **초안, 미실행**(v0.2.0). SPARQL(CQ-14.rq) 실행 검증.
// 파라미터: $x (entity_id), $as_of (DATE). 채무보증은 CQ-10.
MATCH (x:Entity {entity_id: $x})-[r:CREDIT_ENHANCEMENT]->(z:Entity)
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]})
WITH z, coalesce(ev.filer_id, ev.source_type) AS source_key, ev.filer_id AS filer_id, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC
WITH z, source_key, filer_id, collect(r) AS rs
UNWIND [q IN rs WHERE q.basis_date = rs[0].basis_date AND q.disclosed_at = rs[0].disclosed_at] AS r
RETURN z.entity_id        AS beneficiary_id,
       z.name_ko          AS beneficiary_name,
       r.enhancement_type AS enhancement_type,
       r.amount_orig      AS amount_original,
       r.currency         AS currency,
       r.amount_krw       AS amount_krw,
       r.amount_basis     AS amount_basis,
       r.creditor_name    AS creditor_name,
       r.start_date       AS start_date,
       r.end_date         AS end_date,
       r.basis_date       AS basis_date,
       r.confidence       AS confidence,
       filer_id,
       r.relation_id      AS relation_id,
       r.evidence_ids     AS evidence_ids
ORDER BY beneficiary_id, relation_id
