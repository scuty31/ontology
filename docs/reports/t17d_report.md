# T-17d 보고서 — 02_features v0.2.5 (planner, 2026-12-03)

기준: 캔버스 `docs/specs/T-17d.md`(11장 착수 전 검수 기입 완료, 질문 없음). 문서만 변경, 수치 재계산 없음, 커밋 없음.

## 바꾼 위치 (`docs/02_features.md`, 행은 수정 후 기준)
| 행 | 위치 | 전 → 후 |
|---|---|---|
| 3 | 문서 버전 | v0.2.4 (2026-12-02) → **v0.2.5** (2026-12-03), 요약에 "v0.2.5: 스키마 v0.1.3(D-109)·F-03 지표(D-108) 반영(T-17d)" 추가 |
| 40 | 변경 이력 | v0.2.5 행 1개 추가(D-108·D-109, 반영 위치 0.5, F-03, F-09, 3장) |
| 280~281 | 0.5절 valid_to | "basis_date가 늦은 보고서 중 가장 이른 N의 접수일" → "같은 범위 키에서 (basis_date, rcept_no) 순서로 바로 다음 보고서(같은 기준일 더 늦은 접수본 포함), `valid_to = max(N.rcept_dt, disclosed_at)`, 세부는 매핑 6장·6.1이 원본" + 옛 문구 대체 표시 1줄 |
| 634 | F-09 `compute_valid_to` 주석 | "0.5절 규칙" → "0.5절·매핑 6장(v0.1.3) 규칙" |
| 647 | F-09 valid_to 계산 항목 | 끝에 "보고서 순서·하한은 매핑 6장 v0.1.3을 따른다(구현 T-42)" 추가 |
| 498 | F-03 완료 조건 (가) R-1 | 신규: 범위 밖 지분율 → `share_ratio` None, 리포트 `anomalies.ratio_out_of_range`(건수) + `ratio_out_of_range_rows`(corp_code, rcept_no, API, 원문 이름, 원문 값) (T-43) |
| 499 | F-03 완료 조건 (나) D-108 | 신규: `corps_with_actual_investment_rows`(실제 투자 행 1개 이상 회사 수, SC-02 분모, 판정은 `scripts/t34_sc02_gap.py`와 같게), 기존 `corps_with_investment_rows` 이름 유지·의미("-"·합계 포함) 명시 (T-43) |
| 1158 | 3장 제목 | "v0.2 / v0.2.2 갱신" → "v0.2 / v0.2.2 / v0.2.5 갱신" |
| 1162 | 3장 해소 현황 | "U-04 미해소 … 미해소: U-03, U-04, U-05" → "U-04 해소(T-35, D-109, 매핑 6.1 v0.1.3) … 미해소: U-03, U-05" |
| 1169 | 3장 U-04 행 | ID 칸에 해소 표시 + 요지(같은 기준일 늦은 접수본도 다음 보고서, 정정 판별 불필요 DART 0, 기간 밖 disclosed_at 유지, 구현 T-42), 마지막 칸 "미해소 유지" → "확정됨 — D-109, '최종본 1개' 전제 정정(6응답/3사)" |

## 범위 확인
- F-09 `invalid_share_ratio`: 02_features에 문구 없음 → 캔버스 2장 5항대로 추가하지 않음.
- 0.4 모델·다른 기능 AC·범위·마일스톤 변경 없음. 매핑 규칙은 참조만.
- 변경 파일: `docs/02_features.md`, `docs/reports/t17d_report.md`(새로), `docs/decisions.md`(D-117 append 예정), `docs/specs/T-17d.md` 11장.
- 셸 도구가 없어 `git status`/`git diff --stat`은 실행하지 못함(11장에 대체 확인 기록) → pm이 diff·grep으로 판정 필요.
