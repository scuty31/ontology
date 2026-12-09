# T-77 구현 보고 — F-16 추출 후처리

## 1. 구현 요약

- `postprocess`는 T-76 결과, T-72 청크, 공시 메타데이터와 Resolver를 받아 적재 레코드를 만든다. 기준일은 결산월 말일이며 공시일은 접수일이다(P1~P2).
- 정규화된 청크에 후보 원문이 있는지 검사하고 근거에 섹션·청크 해시·공시 회사와 최대 500자 발췌를 남긴다(P9, R1).
- 공시 회사 기준으로 해소하고 익명 거래처와 미해소 엔터티를 출력한다. 해소 점수의 최솟값과 추출 confidence의 곱을 임계값과 비교한다(P8, R3).
- 보증·신용보강 유형, 계약 기간, 거래 비율을 검증한다. 보고자 불일치와 범위 밖 비율은 비율 없이 유지하고 집계한다(P3~P4, R4~R5, D-253).
- 설정마다 추출 활동을 만들고 D-254의 공통 병합 키로 같은 문서의 후보를 병합한다. 주 근거는 ID 사전순 첫 항목, confidence는 최댓값이다(P5, R6~R7).
- 정책 버전을 검사하며 HOLDS_SHARES·MEMBER_OF_GROUP 추출 후보를 제한한다. 실패·누락 입력과 후보별 오류는 집계하고 나머지 결과를 계속 처리한다(P6~P7, R8~R11).

## 2. 금액 단위

| 통화 | 단위와 배수 |
|---|---|
| KRW | 원 ×1, 천원 ×1,000, 백만원 ×1,000,000, 억원 ×100,000,000, 조원 ×1,000,000,000,000 |
| USD | 달러·USD ×1, 천달러 ×1,000, 백만달러 ×1,000,000 |
| JPY | 엔·JPY ×1, 천엔 ×1,000 |
| CNY | 위안·CNY ×1 |
| EUR | 유로·EUR ×1 |

곱셈은 Decimal로 수행한 뒤 원통화 금액을 저장한다. KRW에만 정수 원화 금액을 만들며 금액 기준 누락은 UNSPECIFIED로 채운다.

## 3. 폐기·검토 집계

| 사유 | 기본 검토 대기 |
|---|---|
| LOW_CONFIDENCE, UNKNOWN_UNIT, CURRENCY_CONFLICT | 포함 |
| RELATION_ID_CONFLICT | 포함. 정상 병합 시험 0건, 강제 충돌 시험 2건 |
| NO_EVIDENCE_MATCH, SCHEMA_ERROR, SELF_RELATION, REL_TYPE_NOT_ALLOWED | 제외 |
| EXTRACTION_FAILED, CHUNK_NOT_FOUND, MISSING_FILING | 제외 |

보조 집계에는 LLM 기준일 차이, 무시한 유형·비율, 범위 밖 비율, 공시 회사 불일치와 해당 최종 관계 ID가 들어간다.

## 4. F-16 완료 조건과 테스트

| 조건 | 테스트 |
|---|---|
| 신용보강 유형과 외화·KRW | `test_enhancement_mapping`, `test_amount_units`, `test_review_and_drop_reasons` |
| 공급·매입 비율 | `test_ratios` |
| 추출 출처, 원문 길이, 병합 | `test_evidence_provenance_and_no_match`, `test_merge_deterministic_and_id_discriminator`, `test_conflict_defense` |
| LLM 유형 제한 | `test_review_and_drop_reasons` |
| 원문 불일치 폐기 | `test_evidence_provenance_and_no_match` |
| 10개 이상 단위 | `test_amount_units` 12개 |
| 근거 원문·섹션 위치 | `test_evidence_provenance_and_no_match` |
| 폐기·검토 집계 | `test_review_and_drop_reasons`, `test_input_errors_and_policy` |

해소 연동은 `test_anonymous_and_unresolved`와 가상 엔터티 픽스처를 실제 Resolver에 넣는 `test_resolver_contract`가 확인한다.

## 5. 테스트 결과

- 전체 비DB 회귀 `pytest -q -m "not neo4j and not live" -p no:cacheprovider` 1,146 passed·11 skipped·274 deselected·실패 0. 8010 실 API가 필요한 테스트 11건은 건너뛰었다.
- 그 실행 이후 추가한 Resolver 연동 테스트를 포함해 `pytest -q tests/extract tests/common/test_config_qa.py -m "not neo4j and not live" -p no:cacheprovider` 136 passed·실패 0.
- 테스트는 생성된 후보와 모의 Resolver를 사용했다. 실행 전후 실호출 캐시 디렉터리와 비용 원장 경로가 모두 없었다.

## 6. 후속 연결

T-80은 T-71 매니페스트에서 `FilingMeta`를 만들어 전달하고 `write_outputs`로 T-66 입력 종류와 같은 디렉터리에 레코드를 기록한다. Q7 (b)는 D-248 P7대로 보류했다. 후처리는 입력에 있는 선택적 `product`를 보존한다. 현 T-76 도구 스키마는 이 필드를 출력하지 않으므로 실호출 후보의 품목은 공급되지 않는다.
