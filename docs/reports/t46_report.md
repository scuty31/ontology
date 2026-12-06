# T-46 결과 상한 및 기준 시점 검증

2026-12-06 KST. 경로는 신뢰도 필터와 노드열별 대표 경로 선택 후, 노출은 대표 경로가 남은 기업을 정렬한 후에 후보 수를 기록한다. 슬라이스 직전 후보 수가 반환 상한을 초과할 때만 `result_limited`가 참이다. 후보 수는 PathFinder 내부 진단에만 남긴다.

두 엔드포인트의 성공 응답에 `X-KGraph-Result-Limit`과 `X-KGraph-Result-Limited`를 추가했다. OpenAPI에서 반환 순서와 두 상한의 의미를 설명하고, 관계·경로·노출 조회의 공통 기준 시점 설명에 공시일·유효 종료일·적재 사업연도를 명시했다.

## 실데이터

포트·데이터 확인은 Claude 회신 2(14:30 KST) 기록을 근거로 했다. 7687 읽기와 8010 사용 시각은 [시작·종료 기록](../claude_gpt/2026-12-06_T-46_gpt.md)에 있다. 7688 미사용, 데이터 쓰기 0, DART 호출 0.

| 데모 | 본문 길이 | X-KGraph-Result-Limit | X-KGraph-Result-Limited | X-KGraph-Truncated | 내부 result_candidates |
|---|---:|---:|---|---|---:|
| 3 태영건설, 2023-12-27 | 100 | 100 | true | false | 330 |
| 5 태영건설, 최신 | 100 | 100 | true | false | 412 |
| 6 상장사 간 경로 | 1 | 10 | false | false | 1 |

HTTP GET으로 본문과 헤더를 읽고, 동일한 인자로 PathFinder를 별도 호출해 후보 수를 확인했다. 데모 3의 본문 길이는 [T-39 데모](t39_demo.md), 기존 행 상한 헤더는 [M1 평가서의 데모 3](../eval/eval_M1.md)과 일치한다.

## 검증

- `KGRAPH_E2E=1 .venv/Scripts/python.exe -m pytest -q tests/e2e -p no:cacheprovider` — 9 passed (기존 데모 6, 새 상한 검증 3). 실제 관찰값을 기대값으로 고정하지 않았다.
- 캔버스 10장 6항의 diff 추가 행에서 금지 표현 검색 결과 0건. 기존 API 테스트 변경은 30행 한 줄이다.
- `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` — 779 passed, 9 skipped, 249 deselected, 실패 0. T-46 신규 비DB 테스트 18건. 공유 작업트리 합계는 캔버스 기준 752 + 18보다 9건 많다. 경고 1건은 Starlette TestClient의 httpx 지원 중단 예고다.
