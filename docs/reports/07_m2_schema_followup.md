# 07. M2 스키마(v0.2.0) 후속 기획 반영 보고서 (planner, 2026-12-06)

- 입력: `docs/reports/06_m2_schema_report.md`, `docs/04_ontology_spec.md` 16장(특히 16.12 CR-12~CR-19), `ontology/neo4j_mapping.md` v0.2.0(2.4·3장·5.4·5.5·6.2·6.3, 읽기만), `ontology/cq_queries/CQ-17.expected.json`(읽기만), D-168·D-172·D-173·D-174, `docs/status.md` 5장.
- 지킨 제약: `ontology/`·04 스펙·코드·테스트·README·tasks·status·캔버스·`.env`·SC-03 시트 수정 0, Neo4j 0, DART 0, 커밋 0. v0.2.6 C-1 문구, F-12·F-22 P-1 소절, F-03 M2 확장 소절은 바꾸지 않았다.
- 우선순위(D-174 ③): CR-15 → CR-12~14·16·18·19 → CR-17. 모두 한 번에 반영했다.

## 1. 바뀐 파일

| 파일 | 버전 | 변경 |
|---|---|---|
| `docs/02_features.md` | v0.2.8 → **v0.2.9** | CR-12~CR-19 반영(0.4·0.5·F-00·F-04·F-07·F-09·F-10·F-11·F-12 메모·F-14·F-15·F-16·F-24·F-28·F-29·3장), D-173 F-24 표시 규칙, 변경 이력 1행 |
| `docs/03_milestones.md` | v0.1.4 → **v0.1.5** | M2 "F-03 확장" 행에 대상 4,023사(D-168 (3)) |
| `docs/01_prd.md` | v0.1.6 → **v0.1.7** | 9장 Q12(w3id.org 등록) "결정됨 (b)"(D-173 (3)) |
| `docs/decisions.md` | — | D-177 append(D-175·D-176은 작업 중 pm이 T-46·T-47 done으로 먼저 씀) |
| `docs/reports/07_m2_schema_followup.md` | 새 파일 | 이 보고서 |

## 2. CR 대응표

| CR | 스키마 요청(16.12) | 반영 위치(`02_features.md` v0.2.9) | 반영 방식 |
|---|---|---|---|
| **CR-15** | `fact_id = fin:+sha1(entity_id\|fiscal_year\|account\|fs_div)[:16]`, 당기 값만, `disclosed_at` 필수 | 0.4 `FinancialFact.fact_id`·`disclosed_at` 주석, 0.5 FinancialFact 가시성 줄, F-00 `ids.make_fact_id`·완료 조건, **F-04 "[v0.2.9, CR-15] ID 확정" 항목 + 완료 조건 1줄**, F-09 MERGE 키 `fact_id`·완료 조건, F-11 `get_financials(as_of=)`·CFS 우선, 3장 U-03(FinancialFact 부분 해소, Event만 남음) | 그대로. **T-56(F-04) 차단 해제 조건(D-174) 충족** |
| **CR-12** | 보증·신용보강 props 7개 + `enhancement_type` 영문 코드 4개, F-15 한글 "채무보증" → GUARANTEES | 0.4 `AmountBasis`·`EnhancementType` Literal, `Relation.props` GUARANTEES/CREDIT_ENHANCEMENT 주석(v0.2 줄 대체 표기), F-00 모델·픽스처, F-15 출력 `amount_basis` 필드·한글 유형 유지 규칙·완료 조건, F-16 유형 매핑·금액 정규화·자기 관계 폐기·완료 조건, F-09 적재 전 검사(`amount_krw_non_krw`·`missing_enhancement_type`)·타입 변환, F-11 반환 키, F-24 한글 라벨·금액 표시 | 그대로. F-15 출력에 `amount_basis`를 둔 것은 F-15가 "CR-12 대상"이고 F-16이 원문을 다시 보지 않기 때문(판단 3-1) |
| **CR-13** | `sales_ratio`(공급사 공시)/`purchase_ratio`(매출처 공시) 분리, `product`, F-15 `ratio_pct` → filer 위치 | 0.4 SUPPLIES_TO props 주석, F-16 "[CR-13] 거래 비율"·완료 조건, F-11 반환 키·CQ-12 role, F-09 FLOAT 변환 | 그대로. filer가 양쪽 다 아닌 경우는 스키마에 없어 **[제안] + U-08** |
| **CR-14** | `extraction_id`(LLM 필수), 추출 활동 레코드, Evidence `section_id`·`source_text_sha1`, snippet 말줄임표 없이 500자, F-16 중복 합치기 | 0.4 props `extraction_id`, `Evidence.section_id`·`source_text_sha1`(선택 필드)·snippet 규칙, 새 모델 `ExtractionActivity`, F-00 `ids.make_extraction_id`·픽스처 `extraction_activities.jsonl`·완료 조건, **F-14 `Chunk.text_sha1`·`rebuild_section_chunks`·결정론 완료 조건**, F-15 `ExtractionResult` 역할 메모, F-16 `PostprocessOutput.extraction_activities`·`PIPELINE_VERSION`·근거 필드·중복 합치기·완료 조건, F-09 `load_extraction_activities`·`extraction_id_rule` 검사, F-10 `kg:extractedBy`, F-11 `get_extraction_activity`[제안], F-24 근거 패널, F-29 SC-09 재생성 | 그대로. 합친 관계의 confidence는 스펙에 규칙이 없어 **[제안 최댓값] + U-09** |
| **CR-16** | 집단 ID `GRP:`+코드 / `GRP:NAME-`+sha1[:12], `controlling_person_name`·`group_category` | 0.4 `Entity.entity_id` 주석, `GroupCategory` Literal, `Entity` 선택 필드 2개, F-00 `ids.make_group_id`·완료 조건, F-07 집단 엔터티 규칙·완료 조건, F-16 Q7 (b) 집단(`GRP:NAME-`, `UNKNOWN`), 0.5 집단 속성 시점 | 그대로. 정규화 함수는 F-00 `normalize_corp_name`으로 적었다(매핑 1.2는 `normalize_name`이라 표기 — 판단 3-4) |
| **CR-18** | FTC 근거 `api_endpoint` 필수, `doc_locator` = 요청 파라미터, `basis_date = disclosed_at` = 지정년월 1일, 매니페스트 지정년월 × 엔드포인트 실패 여부 | 0.4 `Evidence` FTC 주석, **F-07 "[v0.2.9, CR-16·CR-18]" 항목**(근거·날짜·해소 가정·매니페스트)·완료 조건, F-09 FTC valid_to 입력, 0.5 FTC valid_to | F-07에만 넣었다. CR-18 대상 "F-03"은 **F-03 M2 소절을 바꾸지 않고**(지시) F-07이 그 형식을 따른다고 적었다(판단 3-5) |
| **CR-19** | LLM은 HOLDS_SHARES를 만들지 않음, MEMBER_OF_GROUP은 Q7 (b)일 때만 | F-15 `rel_type` 허용 값 항목·완료 조건, F-16 "[CR-19] 유형 제한"(폐기 사유 `REL_TYPE_NOT_ALLOWED`)·완료 조건, F-29 정답셋 필드 | 그대로. F-15 예시 JSON의 enum 문자열은 원문을 남기고 "v0.2.9부터 허용 값 아님"을 바로 아래 적었다 |
| **CR-17** | M2 유형 보고서 단위 스냅샷(매핑 5.5), M2 valid_to(매핑 6.2) | **0.5 M2 스냅샷 항목·M2 valid_to 항목**(기존 "M2에서 정한다" 기본안을 대체 표기), F-09 `compute_valid_to()` M2 규칙·완료 조건, F-11 `get_relations` M2 스냅샷·완료 조건, F-12 메모(대표 엣지는 HOLDS_SHARES 기준 유지, M2 유형 경로는 M3, MEMBER_OF_GROUP 기본 제외 = T-55 캔버스), F-28 M2 골든·Cypher 실행 | 그대로 |
| D-173 (1) | 외화 미환산, CQ-17 합계 제외·건수만 | 0.4 `amount_krw` 주석, F-16 금액, F-11 `ExposureRatio.foreign_guarantee_count`, F-24 금액 표시, F-29 금액 비교 | — |
| D-173 (2) | CQ-17 한도 금액 합산 + 응답·화면에 기준 표시 | **F-24 "[v0.2.9, 스키마 v0.2.0·D-173] M2 표시 규칙"**(금액 기준 라벨 항상, CQ-17 비율 표시 시 "한도 기준 금액 포함" 경고·외화 건수·비율 계산 불가)·완료 조건 2줄, F-11 `ExposureRatio.guarantee_krw_by_basis`[제안] | 응답 쪽은 F-11 함수 [제안]으로, 화면 위치·REST는 **U-10** |
| D-173 (3) | w3id.org 미등록 | PRD Q12 결정 칸, F-10 메모 | 판단 3-6 |
| D-168 (3) | 확장 대상 4,023사 | `03_milestones.md` M2 "F-03 확장" 행 | — |

## 3. 판단 근거

1. **F-15 출력에 `amount_basis`를 추가했다.** CR-12는 F-15·F-16을 대상으로 한다. 한도/잔액은 원문 표 열 이름으로만 알 수 있는데 F-16은 원문 대신 F-15 결과와 청크만 받는다. F-15가 판정하지 않으면 F-16이 원문을 다시 파싱해야 한다. 그래서 F-15가 판정하고 F-16은 빠졌을 때 UNSPECIFIED로 채우게 했다. 스키마와 모순되지 않는다(값 목록 같음).
2. **`ExtractionActivity`를 0.4 모델로 두고 `extraction_id`는 props 키로 뒀다.** 매핑 2.4가 `extraction_id`를 "0.4 props 키" 표에 두었고, 추출 활동은 3장에서 별도 노드다. F-09 예약 키 목록은 바꾸지 않았다.
3. **Evidence 새 필드는 기본 None인 선택 필드로 했다.** `filer_id`(v0.2)와 같은 방식이다. M1 JSONL·픽스처를 그대로 읽을 수 있고(spec 16.11 하위 호환), `evidence_id` 해시 공식도 바뀌지 않는다.
4. **집단 ID 정규화는 `normalize_corp_name`으로 적었다.** 매핑 1.2는 "F-00 `normalize_name`"이라고 쓰지만 F-00에는 그 이름의 함수가 없다. 뜻이 같은 기존 함수로 읽었다. architect가 다른 정규화를 뜻했다면 다음 수정 때 알려 줘야 한다(아래 5장 2).
5. **CR-18의 매니페스트는 F-07 쪽에만 넣었다.** 지시대로 F-03 M2 소절을 바꾸지 않았다. 매핑 6.3도 "F-07 캔버스에서 같은 형식으로 확장 요청"이라고 적었으므로 모순은 없다.
6. **PRD Q11/Q12**: 06 보고서·status는 "PRD Q11"이라고 부르지만, PRD에서 w3id.org 등록 질문은 **Q12**다(Q11은 IRI base·FIBO 버전으로 D-21·D-22에서 이미 결정됨). D-173 (3) "미등록, 외부 공개 시 등록"은 Q12 planner 추천 (b)와 같아서 모순이 없다. Q12 결정 칸만 갱신했고 Q11은 그대로 뒀다. FIBO master_2026Q3 재확인(spec 16.10)도 Q11과 맞는다.
7. **CQ-17 응답 함수(F-11 `get_exposure_ratio`)는 [제안]으로 두었다.** CQ-17은 PRD M2 CQ이고 M2 DoD(CQ-10~17 골든)에 들어가지만, 02_features에는 이를 계산하는 함수가 없었다. D-173 (2)의 "응답에 기준 표시"를 담을 곳이 필요해서 CQ-17 expected 열 7개에 `guarantee_krw_by_basis`만 더했다. 새 범위가 아니라 범위 안 CQ의 인터페이스를 채운 것이다. 시그니처 확정은 pm의 F-11 M2 캔버스에서 한다. REST 엔드포인트와 UI 위치는 범위에 영향이 있을 수 있어 넣지 않고 U-10으로 남겼다.
8. **CQ-17 열에 금액 기준 분해 열이 없다.** architect의 CQ-17 질의는 `guaranteeKrw` 합계 하나만 낸다. `guarantee_krw_by_basis`는 Python에서 같은 행을 `amount_basis`별로 나눠 더하면 되므로 스키마·CQ 변경은 필요 없다. 다만 F-28이 CQ-17을 대조할 때 이 열은 expected에 없는 추가 열이다(아래 5장 3).
9. **0.4 기존 v0.2 props 줄은 지우지 않고 "대체" 표기로 남겼다.** 변경 이력을 문서 안에서 추적하는 기존 관행(v0.2.3 "좁힘" 등)을 따랐다.

## 4. 반영하지 않은 것과 이유

| 항목 | 이유 |
|---|---|
| CR 중 스키마와 모순·범위 변경 | **없음**. 8개 CR 모두 스펙 16장·매핑 v0.2.0과 대조했고 모순이 없었다. 범위 변경도 없다(새 기능·새 데이터 출처 없음) |
| F-03 M2 확장 소절에 F-07 매니페스트 형식 추가(CR-18 "F-03") | 지시로 수정 금지. F-07 항목에서 "F-03 형식을 따른다"로 대신했다. 보충이 필요하면 T-52 결과를 본 뒤 pm이 정한다 |
| F-12·F-22 P-1 소절에 `MEMBER_OF_GROUP` 기본 제외(D-174 ④) | 지시로 수정 금지. F-12 본문에 메모만 두었다(구현은 T-55 캔버스, D-174 ④) |
| F-22 M2 엔드포인트 추가(CQ-15 추출 활동·CQ-17 노출 비율) | 범위 영향 가능 → 3장 U-10 |
| `docs/03_milestones.md` M2 선행 조건 표의 "M2 스키마 = 남음"과 "키 없는 작업 착수는 pm이 정한다(미결정)" 문구 | 지시 범위(4번)가 F-03 행뿐이라 건드리지 않았다. 각각 D-174(조건부 충족)·D-163으로 이미 정해졌으므로 다음 planner 호출 때 갱신하면 된다(아래 5장 4) |
| `examples_m2.ttl` 시나리오 수치(보증 4 등)의 픽스처 1:1 대조 방식 | F-00 M2 작업 캔버스(pm) 몫. 02_features에는 "같은 방식, D-49 예외 그대로"까지만 적었다 |

## 5. 남은 질문

1. **U-08·U-09·U-10**(02_features 3장 신규) — 각 캔버스 전 결정. U-10은 pm 판단, 엔드포인트 추가가 범위 변경으로 보이면 사용자에게 올린다.
2. (architect) 매핑 1.2 `normalize_name` = F-00 `normalize_corp_name`이 맞는가? 다르면 `make_group_id` 정의를 고쳐야 한다.
3. (architect·F-28) CQ-17에 `guarantee_krw_by_basis` 같은 기준별 열을 expected에 넣을지, F-11 Python 쪽 추가 열로만 둘지.
4. (pm) 03_milestones M2 선행 조건 표 갱신(스키마 조건 = D-174 조건부 충족, 키 없는 작업 선행 = D-163 결정됨)을 다음 planner 호출에 넣을지.
5. (pm) F-16 신용보강 유형 누락 시 폐기 vs 검토 대기열([제안] 폐기) — F-16 캔버스.

## 6. 사용자 확인 항목

없음. 이번 반영은 모두 사용자가 이미 정한 결정(D-161·D-168·D-173)과 architect 스키마(D-172)를 문서로 옮긴 것이다. U-10(CQ-15·CQ-17 REST 노출)은 pm이 먼저 판단하고, 범위 변경으로 보면 그때 올린다.
