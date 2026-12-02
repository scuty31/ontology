// CQ-03: X에 직접 또는 간접(최대 3단계) 출자한 상장사와 단계별 경로
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-21, 2026-12-02, 수정 0건). 기대 결과: CQ-03.expected.json (path = path_ids를 '|'로 이은 값)
// 파라미터: $x, $as_of, $hub_ids (list<string>, 기본 [] — config/hub_nodes.yaml)
// 결과: 노드열(경로)당 1행. 평행 관계(출처만 다른 같은 노드열)는 DISTINCT로 1행. 기업별 집계는 F-12.
// 경로 방향: path_ids는 상장사 y에서 시작해 x로 끝난다(y -> x). F-12 PathFinder 노드열(x -> y)과 비교할 때는 뒤집는다(T-21).
MATCH (x:Entity {entity_id: $x})
MATCH p = (y:Listed)-[:HOLDS_SHARES*1..3]->(x)
WHERE y <> x
  AND all(r IN relationships(p) WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of))
  AND all(n IN nodes(p)[1..-1] WHERE NOT n:Person AND NOT n.entity_id IN $hub_ids)
  AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..])
WITH DISTINCT y, length(p) AS hops, [n IN nodes(p) | n.entity_id] AS path_ids
RETURN y.entity_id AS listed_id, y.name_ko AS listed_name, hops, path_ids
ORDER BY hops, listed_id, path_ids
