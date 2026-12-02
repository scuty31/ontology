// CQ-09: X와 동일 업종(KSIC 중분류 = induty_code 앞 2자리) 상장사 목록 (X 제외)
// 상태: Neo4j 5.26.34 community + tests/fixtures/mini_graph에서 원본 그대로 실행, expected 전 case·행 순서 통과(T-14, 2026-12-02, 수정 0건). 기대 결과: CQ-09.expected.json
// 파라미터: $x
// ksic_div2는 적재기(F-09)가 induty_code 앞 2자리로 계산해 저장하고 인덱스를 건다.
MATCH (x:Entity {entity_id: $x})
WHERE x.ksic_div2 IS NOT NULL
MATCH (peer:Listed {ksic_div2: x.ksic_div2})
WHERE peer <> x
RETURN peer.entity_id   AS peer_id,
       peer.name_ko     AS peer_name,
       peer.market      AS market,
       peer.induty_code AS ksic_code,
       peer.ksic_div2   AS ksic_division
ORDER BY peer_name, peer_id   // v0.1.2 (D-73): F-11 get_industry_peers와 같은 정렬(name_ko → entity_id)
