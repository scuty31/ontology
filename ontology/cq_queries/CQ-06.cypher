// CQ-06: 이 관계(엣지)의 근거 공시 (접수번호, 보고서명, 사업연도, 보고기준일, 제출일, API명, 위치·발췌)
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-14, 2026-12-02, 수정 0건). 기대 결과: CQ-06.expected.json
// 파라미터: $relation_id
// as_of 없음: 관계 ID가 특정 스냅샷을 직접 지정한다(종료된 스냅샷도 조회됨, valid_to로 표시).
// 성능: 관계 유형별 relation_id 유니크 제약(neo4j_mapping.md 4장, v0.1.1)의 인덱스를 탄다(T-05: 합집합도 유형별 인덱스 사용 확인).
//       M2 유형이 아직 없는 DB의 01N51/01N52 알림은 neo4j_mapping.md 4.4대로 처리.
MATCH (s:Entity)-[r:HOLDS_SHARES|MEMBER_OF_GROUP|GUARANTEES|CREDIT_ENHANCEMENT|SUPPLIES_TO]->(t:Entity)
WHERE r.relation_id = $relation_id
UNWIND r.evidence_ids AS evid
MATCH (ev:Evidence {evidence_id: evid})
RETURN type(r)          AS rel_type,
       s.entity_id      AS src_id,
       t.entity_id      AS dst_id,
       r.basis_date     AS basis_date,
       r.disclosed_at   AS disclosed_at,
       r.valid_to       AS valid_to,
       r.method         AS method,
       r.confidence     AS confidence,
       ev.evidence_id   AS evidence_id,
       ev.source_type   AS source_type,
       ev.rcept_no      AS rcept_no,
       ev.report_name   AS report_name,
       ev.bsns_year     AS bsns_year,
       ev.rcept_dt      AS rcept_dt,
       ev.api_endpoint  AS api_endpoint,
       ev.doc_locator   AS doc_locator,
       ev.snippet       AS snippet,
       ev.url           AS url,
       ev.filer_id      AS filer_id
ORDER BY evidence_id
