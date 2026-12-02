// CQ-05: X 부실 시 지분 관계로 3홉 이내 노출되는 상장사 (방향 무시 탐색, 노출 방향 구분)
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-21, 2026-12-02, 수정 0건). 기대 결과: CQ-05.expected.json
// 파라미터: $x, $as_of, $hub_ids
// side: UPSTREAM = 모든 홉이 BACKWARD(상장사 → ... → X 출자), DOWNSTREAM = 모든 홉이 FORWARD(X → ... → 상장사), 그 외 MIXED
// 결과: (상장사, 노드열, side)당 1행. ExposureItem 집계(최소 홉, 대표 경로 최대 3개, 기업 단위 side)는 F-12.
MATCH (x:Entity {entity_id: $x})
MATCH p = (x)-[:HOLDS_SHARES*1..3]-(y:Listed)
WHERE y <> x
  AND all(r IN relationships(p) WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of))
  AND all(n IN nodes(p)[1..-1] WHERE NOT n:Person AND NOT n.entity_id IN $hub_ids)
  AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..])
WITH y, nodes(p) AS ns, relationships(p) AS rs
WITH y, ns, [i IN range(0, size(rs) - 1) | CASE WHEN startNode(rs[i]) = ns[i] THEN 'F' ELSE 'B' END] AS dirs
WITH DISTINCT y, [n IN ns | n.entity_id] AS path_ids,
     CASE WHEN none(d IN dirs WHERE d = 'F') THEN 'UPSTREAM'
          WHEN none(d IN dirs WHERE d = 'B') THEN 'DOWNSTREAM'
          ELSE 'MIXED' END AS side
RETURN y.entity_id AS listed_id, y.name_ko AS listed_name, size(path_ids) - 1 AS hops, side, path_ids
ORDER BY hops, listed_id, path_ids
