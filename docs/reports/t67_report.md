# T-67 M2 Cypher 대조 보고 — 2026-12-10 KST

## 1. 실행 환경과 과정

- 입력은 Cypher·기대값 `b4998ad`, mini_graph `8c4cd10`, 적재기·질의 conftest `2b098c1`이다. FTC 매니페스트 MD5 앞 8자리는 `6814f60a`다.
- 프로젝트 Python 3.11과 Neo4j 5.26.34 테스트 DB(7688)를 사용했다. 기존 질의 테스트 적재 픽스처를 재사용하고 FTC 매니페스트를 지정해 종료일을 다시 계산했다.
- 최초 실행은 19:27:04~19:27:58 KST로 기록됐다. 예외 표시 없이 25개 사례를 대조해 비율 값 차이 1건을 분리했다. 최초 pytest 결과는 27 passed·1 failed였다. [7688 사용 알림](../claude_gpt/2026-12-10_T-67_gpt.md)
- 같은 사례만 strict xfail로 등록했다. 비교는 원본 Cypher의 결과를 날짜 ISO 변환 뒤 행 순서까지 그대로 비교한다.
- 재검증 및 M1 회귀는 19:28:40~19:30:50 KST에 수행했다. 두 실행 모두 종료 코드 0으로 7688을 반납했다. 7687·8010·외부 API를 사용하지 않았다.

## 2. 케이스별 대조

| 케이스 | 결과 | 피드백 |
|---|---|---|
| CQ-10-0 | PASS | |
| CQ-10-1 | PASS | |
| CQ-10-2 | PASS | |
| CQ-10-3 | PASS | |
| CQ-11-0 | PASS | |
| CQ-11-1 | PASS | |
| CQ-11-2 | PASS | |
| CQ-12-0 | PASS | |
| CQ-12-1 | PASS | |
| CQ-12-2 | PASS | |
| CQ-13-0 | PASS | |
| CQ-13-1 | PASS | |
| CQ-13-2 | PASS | |
| CQ-13-3 | PASS | |
| CQ-14-0 | PASS | |
| CQ-14-1 | PASS | |
| CQ-15-0 | PASS | |
| CQ-15-1 | PASS | |
| CQ-15-2 | PASS | |
| CQ-15-3 | PASS | |
| CQ-16-0 | PASS | |
| CQ-16-1 | PASS | |
| CQ-17-0 | PASS | |
| CQ-17-1 | XFAIL | #1 |
| CQ-17-2 | PASS | |

## 3. 열 이름 대응

모든 열은 camelCase를 snake_case로 변환한 이름으로 조회했다. 별칭 사전의 항목은 0개다. 예상 열 외에는 `evidence_ids`만 허용했고, 이 값은 근거 존재 검증에 사용했다.

## 4. 픽스처 전제 확인

| 항목 | 실행 결과 |
|---|---|
| `rel:01c1202540000001` | 종료일 2026-05-01 |
| `rel:02c1202540000001` | 종료일 2026-05-01 |
| `rel:0508202260000001` | 종료일 2026-03-25 |
| `:ExtractionActivity` | 2개 |

## 5. 근거 존재 대조

25개 사례를 다시 실행해 결과가 반환한 고유 근거 ID 15개를 검사했다. 15개 모두 DB의 `:Evidence`에 존재했고, Cypher 오류로 제외된 사례는 0건이었다.

## 6. 테스트

| 실행 | 결과 |
|---|---|
| `test_cq_m2_fixture.py` 최초 대조 | 27 passed·1 failed. CQ-17-1 값 차이를 확인했다. |
| `test_cq_m2_fixture.py` 최종 7688 검증 | 27 passed·1 xfailed·0 failed. XPASS·skip 0. |
| `test_service_cq.py` M1 회귀 | 26 passed·0 failed. |
| `test_config_qa.py` | 56 passed·0 failed. |
| 비DB 전체 최초 실행 | 1,367 passed·1 failed·11 skipped·307 deselected. 기존 API 테스트의 Windows 로컬 소켓 초기화에서 `WinError 10014`가 발생했다. |
| `tests/api` 분리 재실행 | 31 passed·3 deselected·0 failed. 기존 API 실패를 재현하지 못했다. |
| 비DB 전체 단독 재실행 | 1,368 passed·11 skipped·307 deselected·실패 0. 종료 코드 0. |

최초 비DB 실패는 `tests/api/test_api_p1_qa.py::test_invalid_args_422_no_new_headers[/api/v1/paths-params0]`에서 발생했다. ASGI 요청의 422 응답을 비교하기 전에 Starlette 테스트 클라이언트가 AnyIO의 Windows 이벤트 루프를 시작하다가 소켓 수신 대기에서 예외가 났다. 7688 테스트를 반납한 뒤 같은 비DB 명령을 단독으로 다시 실행했다.

## 7. architect 전달

CQ-10~16의 값과 행 순서는 모두 일치했다. CQ-17의 과거 시점 1건에서만 비율의 정밀도 차이가 있었다. 별도로 Neo4j가 CQ-17의 기존 CALL 서브쿼리 형식에 대한 사용 중단 예정 경고를 냈다. 해당 경고는 비교 결과에 영향을 주지 않았다. [불일치 피드백 #1](cq_cypher_feedback.md#1-cq-17-1--비율-값의-정밀도-차이)
