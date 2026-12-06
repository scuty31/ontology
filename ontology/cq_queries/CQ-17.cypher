// CQ-17: X의 자기자본 대비 Z 노출(출자 장부가액 + 보증 금액) 비율
// 상태: **초안, 미실행**(v0.2.0). SPARQL(CQ-17.rq) 실행 검증.
// 파라미터: $x, $z (entity_id), $as_of (DATE)
// 규칙(spec 16.7): 장부가액 = 타법인출자현황 행(holder_role 없음) 스냅샷(주식종류별 최신) 합계.
//   보증 = X 자신의 공시(filer_id = $x) 최신 보고서의 GUARANTEES amount_krw 합계, 외화(amount_krw 없음)는 건수만.
//   자기자본 = 보이는 가장 최근 사업연도 TOTAL_EQUITY(CFS 우선). ratio = 노출 / 자기자본(없거나 0 이하면 null).
MATCH (x:Entity {entity_id: $x}), (z:Entity {entity_id: $z})
CALL {
  WITH x, z
  OPTIONAL MATCH (x)-[r:HOLDS_SHARES]->(z)
  WHERE r.holder_role IS NULL AND r.book_value_krw IS NOT NULL
    AND r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
  WITH coalesce(r.share_class, 'UNSPECIFIED') AS sc, r
  ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC
  WITH sc, collect(r)[0] AS r
  RETURN coalesce(sum(r.book_value_krw), 0) AS book_value_krw
}
CALL {
  WITH x, z
  OPTIONAL MATCH (x)-[g:GUARANTEES]->(z)
  WHERE g.disclosed_at <= $as_of AND (g.valid_to IS NULL OR g.valid_to > $as_of) AND g.amount_orig IS NOT NULL
  OPTIONAL MATCH (ev:Evidence {evidence_id: g.evidence_ids[0]})
  WITH g, ev WHERE g IS NULL OR ev.filer_id = $x
  WITH g ORDER BY g.basis_date DESC, g.disclosed_at DESC
  WITH collect(g) AS gs
  WITH [q IN gs WHERE q.basis_date = gs[0].basis_date AND q.disclosed_at = gs[0].disclosed_at] AS latest
  RETURN reduce(s = 0, q IN latest | s + coalesce(q.amount_krw, 0)) AS guarantee_krw,
         size([q IN latest WHERE q.amount_krw IS NULL]) AS foreign_guarantee_count
}
CALL {
  WITH x
  OPTIONAL MATCH (x)<-[:FACT_OF]-(f:FinancialFact {account: 'TOTAL_EQUITY'})
  WHERE f.disclosed_at <= $as_of
  WITH f ORDER BY f.fiscal_year DESC, CASE f.fs_div WHEN 'CFS' THEN 0 ELSE 1 END
  WITH collect(f)[0] AS f
  RETURN f.value_krw AS equity_krw, f.fiscal_year AS equity_fiscal_year
}
WITH book_value_krw, guarantee_krw, book_value_krw + guarantee_krw AS exposure_krw,
     equity_krw, equity_fiscal_year, foreign_guarantee_count
RETURN book_value_krw, guarantee_krw, exposure_krw, equity_krw, equity_fiscal_year,
       CASE WHEN equity_krw IS NOT NULL AND equity_krw > 0 THEN toFloat(exposure_krw) / equity_krw END AS ratio,
       foreign_guarantee_count
