# T-66 구현 보고 — F-09 M2 적재기

## 1. 구현

- `GraphLoader.load_extraction_activities`는 ID를 검증하고 동일 레코드 반복을 한 건으로 처리한다. 같은 ID로 서로 다른 입력이 들어오면 전부 거부한다. 추출 활동은 관계 적재 전에 MERGE한다.
- GROUP 전용 속성과 기존 GROUP·ANONYMOUS 레이블을 저장한다. Evidence의 섹션·원문 해시 필드는 공통 모델의 기존 직렬화와 Neo4j null 제거를 사용한다.
- 관계 속성을 ISO 날짜에서 Neo4j DATE로, 원화 금액은 INTEGER로, 원통화 금액과 비율은 FLOAT로 변환한다. M1 지분 변환을 유지한다.
- `compute_valid_to`는 주 근거 유형별로 계산한다. 공정위 매니페스트는 엔드포인트·지정년월별 행이 모두 OK 또는 EMPTY이면 완전 수집으로 본다.
- CLI는 `extraction_activities` 입력 종류와 `--ftc-manifest`를 받는다. 추출 활동은 관계 앞, 재무는 기간 재계산 앞에 적재한다.

## 2. 적재 전 검사

기존 관계 ID·유형·근거·끝점 검사 후 다음 순서로 검사한다.

| 순서 | 사유 | 조건 |
|---|---|---|
| 1 | `extraction_id_rule` | LLM의 추출 ID가 없거나 다른 method에 있음 |
| 2 | `extraction_not_found` | 참조하는 추출 활동이 없음 |
| 3 | `amount_krw_non_krw` | 원화 금액은 있으나 통화가 KRW가 아님 |
| 4 | `missing_enhancement_type` | 신용보강 코드 누락 또는 허용 목록 밖 |

## 3. 기간 기대값

TTL 두 파일을 같은 RDF 그래프에 읽었다. 아래 10건의 기대값은 7688에서 읽은 실제 값과 전부 일치했다. FTC 매니페스트를 생략하면 FTC 2건은 기존 값이 유지되고 신규 픽스처에서 닫힌 관계는 8건이다.

| 관계 ID | 출처 | 기대 종료일 |
|---|---|---|
| `rel:0102202210000001` | DART_API | 2026-03-18 |
| `rel:a101202220000001` | DART_API | 2026-03-18 |
| `rel:0302202210000001` | DART_API | 2026-03-24 |
| `rel:0207202210000001` | DART_API | 2026-03-19 |
| `rel:0708202210000001` | DART_API | 2026-03-30 |
| `rel:0408202210000001` | DART_API | 2026-03-20 |
| `rel:0406202210000001` | DART_API | 2026-03-20 |
| `rel:0508202260000001` | DART_DOC | 2026-03-25 |
| `rel:01c1202540000001` | FTC_API | 2026-05-01 |
| `rel:02c1202540000001` | FTC_API | 2026-05-01 |

## 4. 기존 테스트 변경

| 파일과 대상 | 전 → 후 | 이유 |
|---|---|---|
| `tests/store/conftest.py` 10·24·57, `tests/query/conftest.py` 10·24·55 | 추출 활동 모델 import, 파일 읽기와 관계 전 적재 추가 | R9 |
| `tests/eval/test_cq_golden.py` 9·53, `test_cq_golden_qa.py` 12·153 | 추출 활동 모델 import 및 관계 전 적재 추가 | R9, D-253 |
| `tests/store/test_loader.py` 57·207·227·242·253 | 추출 활동 호출 5곳 추가 | D-253 |
| `tests/store/test_loader.py` 193·210·212·257·295·304·310 | DART_DOC 종료일 한 건 추가, closed 7→8, open 26→25. M1 TTL 기대값 7건 정확 비교 유지 | R6, D-257 |
| `tests/store/test_loader_qa.py` 123~149 | 첫 행 단언을 DART_DOC 4건 재계산 및 FTC 5건 미변경의 ID별 정확 대조로 분리 | D-257 |

## 5. 검증

- 착수 이전 7688 기준선 270 passed·2 skipped·실패 0.
- 최종 비DB 전체 1,210 passed·11 skipped·280 deselected·실패 0(T-73 포함). T-66 단위 14건을 포함한 집중 실행 87건 통과.
- 최종 7688 전체 `pytest -q -m neo4j -p no:cacheprovider --maxfail=3` 276 passed·2 skipped·1,206 deselected·실패 0(12분 34초). 기준선 대비 추가된 M2 통합 사례 5건과 D-257의 QA 사례 분리 1건.
- 성능 전용 skip은 `KGRAPH_QA_PERF=1`로 지정 사례를 따로 실행해 2 passed·실패 0(57.80초). 이후 7688 반납.

## 6. 후속 작업

T-67에서 M2 CQ Cypher 결과를 대조한다. 실데이터 매니페스트 연결과 실제 적재는 T-81에서 진행한다.
