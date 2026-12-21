# T-96 보고서 (programmer, 2026-12-21) — 완료 조건 1 미달, 중단

## 구현
- lifespan 처리: `tests/api/conftest.py`의 `open_client` fixture. `app.router.lifespan_context`를 no-op으로 바꾼 뒤 `TestClient`를 ExitStack으로 한 번만 열어 테스트 종료 때 닫는다. Neo4j 설정 요구·`app.state` 덮어쓰기 없음, `Mock` 유지(이유: `with TestClient`가 실제 lifespan을 돌리면 비밀 환경변수 제거 때문에 실패).
- 재시도: autouse `_retry_socketpair_10014`(monkeypatch로 `socket.socketpair` 감쌈), win32 + winerror 10014일 때만 정확히 1회. 카운터와 `pytest_terminal_summary` 한 줄 `tests/api socketpair 재시도 N회`.
- 세 파일: 클라이언트 생성만 `open_client(app)`로, fixture 인자 추가. 단언·매개변수·이름 불변, 수집 31 유지.

## A1 socketpair 호출 수(세 파일 25개 테스트)
| 변경 전(HEAD 사본) | 변경 후 |
|---|---|
| 29 | 19 |

(변경 전 사본 첫 실행에서 이미 WinError 10014로 실패 발생 -> 재실행 시 29 호출로 25 passed)

## A3 스크래치
10014 1회 -> 성공(2호출, 인자 전달, 카운터 1) / 10014 2회 -> 예외(2호출) / 10013 -> 즉시 예외(1호출). 통과.

## 검증 수치
- 단독 20회: **17 통과, 3 실패**(1회차 `test_api_p1.py::test_invalid_exposure_parameters[params3]`, 3회차 `test_api_p1_qa.py::test_invalid_args_422_no_new_headers[...params5]`, 14회차 `test_api_c1.py::test_same_entity_and_missing_entity`). 모두 재시도(2번째 호출)도 `_fallback_socketpair` `listen()`/`connect` 단계에서 WinError 10014. 로그: 스크래치 `r1.log`·`r3.log`·`r14.log`.
- 재시도 횟수(20회 합계 요약줄): 0회 x6, 1회 x7, 2회 x3, 3회 x2, 4회 x1, 6회 x1 -> 재시도가 매우 자주 발생(총 약 30회).
- 6병렬 x 3회: 18/18 종료 코드 0, 31 passed, 재시도 0회.
- 비DB 전체: 실행하지 않음(캔버스 10장 "실패 나면 멈춘다").

## 판단
이번 세션에서는 오케스트레이터 조사(0회/10회)와 달리 **단독 실행에서도 10014가 자주** 난다(원인 미확정, 순차 실행인데도 발생). 1회 재시도로는 부족하다(연속 실패가 있음). 캔버스가 재시도 1회를 못박았으므로 임의 변경하지 않음. pm 결정 요청: (a) 재시도 3회 + 짧은 대기(예: 50ms)로 완화 조건 변경, (b) 소켓 상태 점검(Winsock 리셋·보안 소프트웨어 영향) 후 재측정.

## 변경 파일
`tests/api/conftest.py`(신규), `tests/api/test_api_c1.py`, `test_api_p1.py`, `test_api_p1_qa.py`, `docs/specs/T-96.md` 11장, 이 보고서. `src/` 변경 0, 자원 사용 0. tasks.md 미변경.

---

# 2차 결과 (D-349 재착수, 2026-12-21) — 4번째 호출도 10014, 즉시 중단

## 구현
`tests/api/conftest.py`의 재시도만 R2대로 변경: win32 + winerror 10014일 때만 최대 3회 재시도, 재시도 전 `time.sleep` 50·100·200ms, 4번째도 10014면 예외. 요약 줄 `tests/api socketpair 재시도 N회, 최대 연속 재시도 M회`. R1 `open_client`는 그대로.

## A3 스크래치(가짜 socketpair·가짜 sleep) 5가지 통과
1. 10014 1회 -> 성공(호출 2, 대기 [0.05])
2. 10014 3회 -> 성공(호출 4, 대기 [0.05, 0.1, 0.2])
3. 10014 4회 -> 예외(호출 4, 대기 [0.05, 0.1, 0.2])
4. 10013 -> 즉시 예외(호출 1, 대기 없음)
5. 재시도 중 10013 -> 즉시 예외(호출 2, 대기 [0.05])

## 단독 반복(`tests/api`, `.venv`) — 8회차에서 중단
| 회차 | 결과 | N | M |
|---|---|---|---|
| 1 | 31 passed | 1 | 1 |
| 2 | 31 passed | 0 | 0 |
| 3 | 31 passed | 0 | 0 |
| 4 | 31 passed | 1 | 1 |
| 5 | 31 passed | 1 | 1 |
| 6 | 31 passed | 0 | 0 |
| 7 | 31 passed | 2 | 1 |
| 8 | **4 failed, 27 passed** | 28 | 3 |

8회차 실패: `test_api_p1.py::test_invalid_exposure_parameters[params1·2·4]`, `test_api_p1_qa.py::test_limit_header_equals_finder_limit`. 모두 `socket.py:614` `OSError: [WinError 10014]`로, 재시도 3회(대기 50·100·200ms)를 거친 뒤 4번째 호출도 10014. 로그: 스크래치 `fail8.log`. 보조로 `ProactorEventLoop has no attribute '_ssock'`, `AttributeError: __pydantic_core_schema__`(앞선 실패의 이어진 오류)가 보임. 8회차는 한 번에 재시도 28회로 앞 7회(합계 5회)와 크게 다름 -> 일시적으로 소켓 오류가 몰리는 구간이 있는 것으로 보임.

## 중단 규칙 적용
캔버스 10장·지시에 따라 재시도를 늘리지 않고 중단. 6병렬 3회·비DB 전체 1회·완료 조건 충족 판정은 실행하지 않음. `docs/tasks.md` 미변경(review 아님).

## 변경 파일
`tests/api/conftest.py`(R2 재시도 수정), `docs/specs/T-96.md` 11-2장, 이 보고서. `src/` 변경 0, 자원 사용 0, 커밋 0.

## 판단 요청
10014가 몰려 나는 구간이 있어 재시도 3회로도 못 막음. 원인 후보(nProtect) 확인(9장 사용자 작업)이 먼저 필요. 완화 확대는 캔버스 7장 상한(3회·350ms) 때문에 pm 결정 사항.
