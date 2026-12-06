// CQ-10: X가 채무보증을 제공한 피보증인, 보증 금액, 통화, 기간, 채권자
// 상태: **초안, 미실행**(v0.2.0, 2026-12-06 — Neo4j 사용 금지 작업). 같은 논리의 SPARQL(CQ-10.rq)은 examples.ttl + examples_m2.ttl에서 실행 검증.
//       M2 첫 적재 작업에서 tests/fixtures(M2 확장본)로 실행해 expected와 행 순서까지 대조한다(F-28).
// 파라미터: $x (entity_id), $as_of (DATE, 필수)
// 규칙: 가시성 = neo4j_mapping.md 5.1. M2 스냅샷(보고서 단위, 매핑 5.5) = (피보증인, 출처 키) 그룹에서
//       (basis_date, disclosed_at)이 가장 늦은 관계 전부. 출처 키 = 주 근거(evidence_ids[0])의 filer_id, 없으면 source_type.
MATCH (x:Entity {entity_id: $x})-[r:GUARANTEES]->(z:Entity)
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]})
WITH z, coalesce(ev.filer_id, ev.source_type) AS source_key, ev.filer_id AS filer_id, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC
WITH z, source_key, filer_id, collect(r) AS rs
UNWIND [q IN rs WHERE q.basis_date = rs[0].basis_date AND q.disclosed_at = rs[0].disclosed_at] AS r
RETURN z.entity_id               AS guaranteed_id,
       z.name_ko                 AS guaranteed_name,
       z:AnonymousCounterparty   AS is_anonymous,
       r.amount_orig             AS amount_original,
       r.currency                AS currency,
       r.amount_krw              AS amount_krw,
       r.amount_basis            AS amount_basis,
       r.creditor_name           AS creditor_name,
       r.start_date              AS start_date,
       r.end_date                AS end_date,
       r.basis_date              AS basis_date,
       r.method                  AS method,
       r.confidence              AS confidence,
       filer_id,
       r.relation_id             AS relation_id,
       r.evidence_ids            AS evidence_ids
ORDER BY guaranteed_id, relation_id
