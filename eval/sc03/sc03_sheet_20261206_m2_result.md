# SC-03 엔터티 해소 검수 결과

- 시트: `eval\sc03\sc03_sheet_20261206_m2.csv`
- 해소기 버전: 0.2.3+ov.1368ddae+fz.master0.9/0.05
- 행 200 / 판정 200 (O 192, X 8) / 판단불가 0 / 미검수 0
- **정확도 96.0%** (Wilson 95% 하한 0.9231), 기준 95% -> PASS
- 해소된 행 정밀도 1.0, UNRESOLVED 행 정답률 0.9398, 시트 해소율 0.335

| 방법 | O | X | ? | 미검수 |
|---|---:|---:|---:|---:|
| ALIAS | 6 | 0 | 0 | 0 |
| EXACT | 61 | 0 | 0 | 0 |
| UNRESOLVED | 125 | 8 | 0 | 0 |

## 오류 행

| # | 제출회사 | 원문명 | 방법 | 해소 결과 | 정답 | 메모 |
|---:|---|---|---|---|---|---|
| 11 | 엔에이치투자증권(주) | 소바젠 RCPS | UNRESOLVED no_match |   | 01602452 |  |
| 46 | 엔에이치투자증권(주) | NH Investment & Securities (H.K)Ltd. | UNRESOLVED foreign |   | 00601809 |  |
| 49 | (주)비보존제약 | ㈜편안세상텔레콤 *1) (비상장) | UNRESOLVED no_match |   | 01653951 |  |
| 92 | (주)우주일렉트로닉스 | (주)우주에너테크(*) | UNRESOLVED no_match |   |  |  |
| 95 | 티피(주) | TMVW MANUFACTURING CO., LTD. | UNRESOLVED foreign |   | 01654190 |  |
| 115 | 주식회사 제이티씨 | ㈜케이박스 | UNRESOLVED ambiguous |   | 01391699 |  |
| 119 | 한솔제지(주) | 에이치에너지(주) | UNRESOLVED ambiguous |   | 01718373 |  |
| 189 | 엔에이치투자증권(주) | 링크플로우RCPS | UNRESOLVED no_match |   | 01519611 |  |
