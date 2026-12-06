// CQ-13: X가 소속된 기업집단과 계열사 목록, 동일인
// 상태: **초안, 미실행**(v0.2.0). SPARQL(CQ-13.rq) 실행 검증.
// 파라미터: $x (entity_id), $as_of (DATE)
// 출처 2종(공정위 FTC_API / 사업보고서 DART_DOC)은 평행 스냅샷으로 둘 다 낸다. 동일인·지정 구분은 기업집단 노드의 최신값.
// 주의: :BusinessGroup은 소속 관계가 수십 개인 노드다. 경로·노출 질의(CQ-03~05)에는 MEMBER_OF_GROUP을 넣지 않는다(매핑 5.4).
MATCH (x:Entity {entity_id: $x})-[m:MEMBER_OF_GROUP]->(g:BusinessGroup)
WHERE m.disclosed_at <= $as_of AND (m.valid_to IS NULL OR m.valid_to > $as_of)
WITH DISTINCT g
MATCH (y:Entity)-[r:MEMBER_OF_GROUP]->(g)
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]})
WITH g, y, coalesce(ev.filer_id, ev.source_type) AS source_key, ev.source_type AS source_type, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC
WITH g, y, source_key, source_type, collect(r) AS rs
UNWIND [q IN rs WHERE q.basis_date = rs[0].basis_date AND q.disclosed_at = rs[0].disclosed_at] AS r
RETURN g.entity_id                AS group_id,
       g.name_ko                  AS group_name,
       g.controlling_person_name  AS controlling_person_name,
       g.group_category           AS group_category,
       y.entity_id                AS member_id,
       y.name_ko                  AS member_name,
       y.market                   AS member_market,
       y.is_resolved              AS member_resolved,
       r.method                   AS method,
       source_type,
       r.basis_date               AS basis_date,
       r.relation_id              AS relation_id,
       r.evidence_ids             AS evidence_ids
ORDER BY group_id, member_id, relation_id
