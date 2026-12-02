// CQ-04: X와 Y 사이 최대 4홉 지분 경로(방향 무시)와 각 엣지의 근거 공시
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-21, 2026-12-02, 수정 0건). 기대 결과: CQ-04.expected.json
//   (expected의 traversed 'F'/'B' 문자열 = 아래 edges[].traversed 'FORWARD'/'BACKWARD'의 첫 글자를 이은 값,
//    relationIds/rceptNos = edges 순서대로 '|'로 이은 값)
// 파라미터: $x, $y, $as_of, $hub_ids, $limit (기본 50)
// 결과: 엣지 수준 경로당 1행. 같은 노드열에 평행 관계가 있으면 행이 여러 개다(PathFinder가 0.5절 규칙으로 대표 1개 선택).
MATCH (a:Entity {entity_id: $x}), (b:Entity {entity_id: $y})
MATCH p = (a)-[:HOLDS_SHARES*1..4]-(b)
WHERE all(r IN relationships(p) WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of))
  AND all(n IN nodes(p)[1..-1] WHERE NOT n:Person AND NOT n.entity_id IN $hub_ids)
  AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..])
WITH p, nodes(p) AS ns, relationships(p) AS rs
UNWIND range(0, size(rs) - 1) AS i
WITH p, ns, i, rs[i] AS r
OPTIONAL MATCH (ev:Evidence) WHERE ev.evidence_id IN r.evidence_ids
WITH p, ns, i, r, collect(ev.rcept_no) AS rcept_nos
ORDER BY i
WITH p, ns, collect({
        relation_id:  r.relation_id,
        src_id:       startNode(r).entity_id,
        dst_id:       endNode(r).entity_id,
        traversed:    CASE WHEN startNode(r) = ns[i] THEN 'FORWARD' ELSE 'BACKWARD' END,
        confidence:   r.confidence,
        method:       r.method,
        evidence_ids: r.evidence_ids,
        rcept_nos:    rcept_nos
     }) AS edges
RETURN length(p) AS hops, [n IN ns | n.entity_id] AS path_ids, edges
ORDER BY hops, path_ids, [e IN edges | e.relation_id]
LIMIT coalesce($limit, 50)
