# 추출 평가

## 1. 판정 요약

정답 문서 30건 · 정답 결함 0건.
정답 ID 순서의 탐욕 배정은 전체 TP를 최대화한다고 보장하지 않는다.

## 2. 프롬프트 버전 비교

| 모델 | 프롬프트 | 파이프라인 | GUARANTEES P/R/F1 | CREDIT_ENHANCEMENT P/R/F1 | SUPPLIES_TO P/R/F1 | SC-07 | SC-08 | SC-09 | SC-09 통과율 | 예측 | 대상 문서 |
|---|---|---|---|---|---|---|---|---|---|---:|---:|
| claude-haiku-5-5 | v2 | f16-0.2.0 | 0.6000 / 0.0212 / 0.0410 | N/A / 0.0000 / 0.0000 | 0.2593 / 0.0165 / 0.0311 | 판정 불가: 정답셋 30건 | 판정 불가: 정답셋 30건 | PASS | 1.0000 | 37 | 30 |

## 3. 층별 지표와 섹션 진단

| 실행 | 층 | 유형 | P/R/F1 | 청크 안 R |
|---|---|---|---|---|
| claude-haiku-5-5 / v2 / f16-0.2.0 | construction | GUARANTEES | 0.0000 / 0.0000 / 0.0000 | 0.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | construction | CREDIT_ENHANCEMENT | N/A / 0.0000 / 0.0000 | 0.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | construction | SUPPLIES_TO | 0.3529 / 0.0259 / 0.0482 | 0.0273 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | battery | GUARANTEES | 0.6667 / 0.1290 / 0.2162 | 0.1667 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | battery | CREDIT_ENHANCEMENT | N/A / 0.0000 / 0.0000 | 0.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | battery | SUPPLIES_TO | 1.0000 / 0.0217 / 0.0426 | 0.0278 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | group | GUARANTEES | 1.0000 / 0.0105 / 0.0207 | 0.0110 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | group | CREDIT_ENHANCEMENT | N/A / 0.0000 / 0.0000 | 0.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | group | SUPPLIES_TO | 0.0000 / 0.0000 / 0.0000 | 0.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | 전체 | 보증+신용보강(참고) | 0.6000 / 0.0151 / 0.0295 | 0.0174 |

F-14 섹션 재현율 0.8469 (83/98).
공식 재현율 분모에는 청크 밖 정답도 포함한다. 전체 문서·섹션 목록은 JSON에 있다.

## 4. TP 쌍 필드 일치율

| 실행 | 필드 | 일치 | 양쪽 값 있음 | 한쪽만 있음 | 일치율 |
|---|---|---:|---:|---:|---:|
| claude-haiku-5-5 / v2 / f16-0.2.0 | amount_basis | 11 | 12 | 0 | 0.9167 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | creditor_name | 6 | 6 | 0 | 1.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | start_date | 8 | 8 | 0 | 1.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | end_date | 12 | 12 | 0 | 1.0000 |
| claude-haiku-5-5 / v2 / f16-0.2.0 | enhancement_type | 0 | 0 | 0 | N/A |
| claude-haiku-5-5 / v2 / f16-0.2.0 | ratio | 0 | 0 | 0 | N/A |
| claude-haiku-5-5 / v2 / f16-0.2.0 | product | 6 | 7 | 0 | 0.8571 |

## 5. SC-09 근거 대조

- claude-haiku-5-5 / v2 / f16-0.2.0 · PASS 37, FAIL 0, UNVERIFIABLE 0, 정답셋 밖 예측 0.
- data/work/t79/out_v2_f020_dev/relations/llm_t79_v2_f020_dev.jsonl · NO_EVIDENCE_MATCH 4건.

## 6. 오류 사례 상위 20

- FP D02 GUARANTEES · 우원개발(주) → 전문건설공제조합 · \|전문건설공제조합\|지급보증\|32,073,791\|25,323,692\|
- FP D25 GUARANTEES · 대주전자재료(주) → 동관대주전자재료유한공사 · \|대주전자재료(주)\|동관대주전자재료유한공사\|기업은행(중국)유한공사심천분행\|2025.09.22\|4,000\|4,000\|
- FP D25 GUARANTEES · 대주전자재료(주) → 상해대주전자재료유한공사 · \|대주전자재료(주)\|상해대주전자재료유한공사\|신한은행(중국)상해포서지행\|2025.07.28\|4,000\|10,000\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → 한국수력원자력 · \|2024.06.27.\|계 약 명 : 2024년도 원전(다수호기) 기전설비 정비공사계약상대 : 한국수력원자력(주)계약기간 : 2024.07.01. ~ 2025.06.30.\|362,127\|151,279\|151,279\|151,279\|151,279\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → UTE (Usinas y Trasmisiones Electricas/ 우루과이 전력청) · \|2023.07.26.\|계 약 명 : 우루과이 산호세 복합 532MW O&M 공사 계약상대 : UTE(Usinas y Trasmisiones Electricas/ 우루과이 전력청)계약기간 : 2012.11.28. ~ 2025.11.02.\|161,233\|137,409\|253,824\|137,409\|253,824\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → 광양그린에너지 · \|2021.08.11.\|계 약 명 : 광양바이오매스 발전사업 경상정비공사 및 운전용역 계약상대 : 광양그린에너지(주)계약기간 : 2023.06.01. ~ 2029.09.30.\|118,203\|403\|403\|403\|403\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → 한국전력공사(주) · \|2024.08.07.\|계 약 명 : 2024년 가공송전 순시점검 위탁공사계약상대 : 한국전력공사계약기간 : 2024.01.01. ~ 2024.12.31.\|94,533\|92,832\|92,832\|92,832\|92,832\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → Amman Asia Electric Power Company · \|2012.10.31.\|계 약 명 : 요 르단 IPP3 600MW 디젤 O&M 공사계약상대 : Amman Asia Electric Power Company계약기간 : 2013.08.05. ~ 2039.02.04.\|1,099,924\|196,136\|376,129\|196,136\|376,129\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → GSECL (Gujarat State Electricity Corporation Limited) · \|2021.03.15.\|계 약 명 : 인도 BECL 500MW 화력 O&M 공사계약상대 : GSECL(Gujarat State Electricity Corporation Limited)계약기간 : 2021.02.01. ~ 2035.01.31.\|126,918\|69,180\|126,914\|69,180\|126,914\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → TSPL (Talwandi Sabo Power Limited) · \|2024.07.10.\|계 약 명 : 인도 Talwandi Sabo 화력 O&M 계약계약상대 : TSPL(Talwandi Sabo Power Limited)계약기간 : 2021.05.01. ~ 2024.10.31.\|67,139\|72,048\|127,555\|72,048\|127,555\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → 한국수력원자력 · \|2024.12.10.\|계 약 명 : UAE 원전 경상정비공사(LTMSC)계약상대 : 한국수력원자력(주)계약기간 : 2024.01.01. ~ 2025 .12.31.\|113,045\|107,357\|188,204\|107,357\|188,204\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → 한국수력원자력 · \|2024.12.11.\|계 약 명 : BNPP 1,2,3,4호기 시운전정비공사계약상대 : 한국수력원자력(주)계약기간 : 2013.09.01. ~ 2025.12.31.\|463,139\|474,984\|910,286\|474,984\|910,286\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → Dynatec Madagascar S.A · \|2021.09.09.\|계 약 명 : 마다가스카르 암바토비(Ambatovy) 화력 O&M계약상대 : Dynatec Madagascar S.A.계약기간 : 2017.09.01. ~ 2027.08.31.\|65,428\|114,026\|218,692\|114,026\|218,692\|
- FP D10 SUPPLIES_TO · 두산에너빌리티(주) → 한국중부발전 · \|2024.10.30.\|계 약 명 : 2024년 발전설비 경상정비공사계약상대 : 한국중부발전(주)계약기간 : 2024.01.01. ~ 2024.12.31.\|79,900\|79,214\|79,214\|79,214\|79,214\|
- FP D47 SUPPLIES_TO · LS ELECTRIC → 신재생에너지 발전사업 PJT · \|2025.07.08\|(1) 계약명 : 신재생에너지 발전사업 PJT(2) 계약상대방 : LS ELECTRIC AMERICA Inc.(3) 계약기간 : 2025-07-07~2028-02-09\|138,191\|224\|224\|7,456\|7,456\|
- FP D47 SUPPLIES_TO · LS ELECTRIC → 신안 비금주민태양광 발전사업 관리운영위탁계약 · \|2022.03.31\|(1) 계약명 : 신안 비금주민태양광 발전사업 관리운영위탁계약(2) 계약상대방 : 비금주민태양광발전 주식회사(3) 계약기간 : 2024-06-01~2044-05-31\|80,179\|3,642\|4,829\|3,230\|3,230\|
- FP D47 SUPPLIES_TO · LS ELECTRIC → Big Tech Data Center PJT (2차) · \|2025.12.01\|(1) 계약명 : Big Tech Data Center PJT(2차)(2) 계약상대방 : LS ELECTRIC AMERICA Inc.(3) 계약기간 : 2025-11-07 ~ 2026-04-01\|190,478\|45,614\|45,614\|53,959\|53,959\|
- FP D47 SUPPLIES_TO · LS ELECTRIC → delivery of LS Electric Power Supply & Distribution Monorail New Administrative Capital City & Monorail 6th of October City · \|2025.10.17\|(1) 계약명 : delivery of LS Electric Power Supply & Distribution Monorail New Administrative Capital City & Monorail 6th of October City(2) 계약상대방 : Bombardier Transportation (BT)(3) 계약기간 : 20
- FP D47 SUPPLIES_TO · LS ELECTRIC → 동해안~신가평 HVDC 변환설비 건설사업 · \|2023.10.27\|(1) 계약명 : 동해안~신가평 HVDC 변환설비 건설사업(2) 계약상대방 : 카페스(주) (KAPES)(3) 계약기간 : 2018-01-16~2027-06-30\|212,580\|17,665\|17,701\|-\|-\|
- FP D47 SUPPLIES_TO · LS ELECTRIC → Widow Hill BESS PJT · \|2025.12.11\|(1) 계약명 : Widow Hill BESS PJT(2) 계약상대방 : BURNLEY BESS LIMITED(3) 계약기간 : 2024-01-03~2027-02-28\|121,729\|20,287\|37,299\|-\|63,083\|
