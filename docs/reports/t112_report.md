# T-112 구현 보고 (programmer, 2027-01-02)

## 완료 조건별 근거

| F-22 "외화 공시 이유" 4번 | 근거 |
|---|---|
| 1 우선순위 네 줄, 접수일 전날·당일, 적재 시작일 앞 | `tests/api/test_api_t112.py` `test_financials_foreign_reason`, `test_range_wins_over_foreign_filed_before_start` |
| 2 자료가 있는 연도에는 이유 없음 | 같은 파일의 `present`가 있는 줄 |
| 3 로더 | `tests/query/test_foreign_currency.py`(캔버스 2.2의 표), `test_lifespan_reads_manifests_once`(파일 없음·깨짐에도 API가 켜지고 경고 5줄) |
| 4 회사 이름·ID 없음 | 바꾼 `src/`·`web/src/`에서 검색해 0건 |
| 5 DB 질의 불변 | `get_financials` 호출 인자와 호출 목록 단언. `query/service.py` 안 고침 |
| 6 실데이터 | QA |
| 7 본문·상태·헤더 전후 비교 | QA |
| 8 OpenAPI·README | `git diff`: 생성 파일은 두 문구, README는 6번 첫 문단 1줄 |

| F-23 "외화 공시와 화면 보완" | 근거 |
|---|---|
| 세 이유와 섞인 표, 모르는 이유 | `web/src/T112.test.tsx` "외화 공시" 2개 |
| 펼치기 문구 여섯 경우 | 같은 파일 "펼친 목록의 문구" 6개 |
| 기업집단에 재무 없음, 요청 0건 | 같은 파일 "재무 부분" 2개 |
| 실제 화면 3개 | QA |

## 시험

| 묶음 | 전 | 후 |
|---|---|---|
| 비DB `tests/api tests/query` | 355 통과 | 401 통과(새 46) |
| 7688 `tests/api` | 6(캔버스 값, 다시 재지 않음) | 6 통과, 끝난 뒤 7688 0·0 |
| 웹 | 33 통과 | 43 통과 |

`gen:api`와 웹 빌드 성공(500 kB 초과 청크 경고 있음).

## 스스로 정한 것

- 깨진 줄에 더한 것: `corp_code`가 문자열이 아님, `missing_accounts`가 객체가 아님, 중간의 빈 줄.
- 여섯 계정의 이름은 0.4 `FinAccount`에서 읽는다. 여섯 밖의 계정이 더 있으면 그 이유도 외화여야 한다.
- 수집 기록은 lifespan에서 그래프 객체를 만든 뒤 읽는다.

## 확인하지 못한 것

- 실데이터(118건·25곳, 예시 표 5건, 전후 비교, 기동 시간): QA.
- 실제 화면: QA. programmer는 8010·5173을 띄우지 않았고 7687에 접속하지 않았다.
- 읽기 권한 없음은 같은 자리에 폴더를 두는 방법(OSError)으로 대신 시험했다.

## 절차에서 벗어난 것

- 변경 전 비DB 시험과 웹 시험을 한 번 동시에 돌렸다(2개). 캔버스 8장은 작업마다 1개다. 이후는 차례로 돌렸다.
