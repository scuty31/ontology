// CQ-12: X의 주요 매출처·공급처와 매출(매입) 비중, 익명 거래처 구분
// 상태: **초안, 미실행**(v0.2.0). SPARQL(CQ-12.rq) 실행 검증.
// 파라미터: $x (entity_id), $as_of (DATE)
// role = 상대방 역할(CUSTOMER: X가 공급사 / SUPPLIER: X가 매출처). sales_ratio(공급사 공시)·purchase_ratio(매출처 공시)를 섞지 않는다.
MATCH (x:Entity {entity_id: $x})
CALL {
  WITH x MATCH (x)-[r:SUPPLIES_TO]->(c:Entity) RETURN r, c, 'CUSTOMER' AS role
  UNION
  WITH x MATCH (c:Entity)-[r:SUPPLIES_TO]->(x) RETURN r, c, 'SUPPLIER' AS role
}
WITH role, c, r
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]})
WITH role, c, coalesce(ev.filer_id, ev.source_type) AS source_key, ev.filer_id AS filer_id, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC
WITH role, c, source_key, filer_id, collect(r) AS rs
UNWIND [q IN rs WHERE q.basis_date = rs[0].basis_date AND q.disclosed_at = rs[0].disclosed_at] AS r
RETURN role,
       c.entity_id              AS counterparty_id,
       c.name_ko                AS counterparty_name,
       c:AnonymousCounterparty  AS is_anonymous,
       r.sales_ratio            AS sales_ratio,
       r.purchase_ratio         AS purchase_ratio,
       r.product                AS product,
       r.amount_krw             AS amount_krw,
       filer_id,
       r.basis_date             AS basis_date,
       r.confidence             AS confidence,
       r.relation_id            AS relation_id,
       r.evidence_ids           AS evidence_ids
ORDER BY role, counterparty_id, relation_id
