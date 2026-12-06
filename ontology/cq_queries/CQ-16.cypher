// CQ-16: 사업연도 Y의 X 재무 6계정과 3개년(Y-2 ~ Y) 추이
// 상태: **초안, 미실행**(v0.2.0). SPARQL(CQ-16.rq) 실행 검증.
// 파라미터: $x (entity_id), $year (INTEGER), $as_of (DATE)
// 재무 사실은 disclosed_at <= $as_of만 본다(valid_to 없음). 같은 (연도, 계정)에 CFS가 있으면 CFS, 없으면 OFS.
MATCH (x:Entity {entity_id: $x})<-[:FACT_OF]-(f:FinancialFact)
WHERE f.fiscal_year >= $year - 2 AND f.fiscal_year <= $year AND f.disclosed_at <= $as_of
WITH f.fiscal_year AS fiscal_year, f.account AS account, f
ORDER BY CASE f.fs_div WHEN 'CFS' THEN 0 ELSE 1 END
WITH fiscal_year, account, collect(f)[0] AS f
RETURN fiscal_year,
       account,
       f.value_krw     AS value_krw,
       f.fs_div        AS fs_div,
       f.disclosed_at  AS disclosed_at,
       f.fact_id       AS fact_id,
       f.evidence_ids  AS evidence_ids
ORDER BY fiscal_year, account
