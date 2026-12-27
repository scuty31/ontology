// CQ-15: 이 관계의 획득 방식(정형 API/LLM/규칙), 신뢰도, 원문 발췌
// 상태: **초안, 미실행**(v0.2.2, T-118에서 Neo4j 접속 금지). ../CQ-15.cypher에 rule_version 열만 더했다. SPARQL은 실행 검증.
// 파라미터: $relation_id. as_of 없음(ID가 스냅샷 지정). 행 = 근거 1개.
// 추출 활동은 관계 속성 extraction_id로 :ExtractionActivity 노드를 찾는다(근거와 같은 ID 참조 방식, 매핑 3장).
MATCH (s:Entity)-[r:HOLDS_SHARES|MEMBER_OF_GROUP|GUARANTEES|CREDIT_ENHANCEMENT|SUPPLIES_TO]->(t:Entity)
WHERE r.relation_id = $relation_id
OPTIONAL MATCH (a:ExtractionActivity {extraction_id: r.extraction_id})
UNWIND r.evidence_ids AS evid
MATCH (ev:Evidence {evidence_id: evid})
RETURN type(r)              AS rel_type,
       r.method             AS method,
       r.confidence         AS confidence,
       a.extraction_id      AS extraction_id,
       a.model_id           AS model_id,
       a.prompt_version     AS prompt_version,
       a.rule_version       AS rule_version,
       a.pipeline_version   AS pipeline_version,
       ev.evidence_id       AS evidence_id,
       ev.source_type       AS source_type,
       ev.rcept_no          AS rcept_no,
       ev.report_name       AS report_name,
       ev.api_endpoint      AS api_endpoint,
       ev.section_id        AS section_id,
       ev.doc_locator       AS doc_locator,
       ev.snippet           AS snippet,
       ev.source_text_sha1  AS source_text_sha1,
       ev.filer_id          AS filer_id
ORDER BY evidence_id
