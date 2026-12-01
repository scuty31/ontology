// CQ-07: X의 시장구분, 종목코드, 업종(KSIC), 법인등록번호
// 상태: 미실행 (Neo4j 미기동). 기대 결과: CQ-07.expected.json
// 파라미터: $x
// as_of 없음: 엔터티 속성은 M1에서 시점 무관 최신값(0.5절).
MATCH (x:Entity {entity_id: $x})
RETURN x.entity_id    AS entity_id,
       x.name_ko      AS name_ko,
       x.market       AS market,
       x:Listed       AS is_listed,
       x.stock_code   AS stock_code,
       x.induty_code  AS ksic_code,
       x.ksic_div2    AS ksic_division,
       x.corp_reg_no  AS corp_reg_no,
       x.is_resolved  AS is_resolved
