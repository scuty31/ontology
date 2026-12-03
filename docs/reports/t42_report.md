# T-42 보고서 (F-09 compute_valid_to v0.1.3)

## 바꾼 것
- `src/kgraph/store/loader.py`: 순수 함수 `next_valid_to(items)` 신설(범위 키 안 (basis_date, rcept_no) 정렬, 바로 다음 쌍 N의 `max(N.rcept_dt, disclosed_at)`, 없으면 None). `GraphLoader.compute_valid_to`는 Neo4j 조회(disclosed_at, rcept_no 추가)와 갱신만 맡고 계산은 이 함수에 위임. `ValidToStats`·CLI 불변.
- `tests/store/test_loader_unit.py`: 비Neo4j 테스트 6건 추가(가: chain_a, 나: same_basis_same_day_b, 다: lower_bound_disclosed_at_c, 라: idempotent_d, 마: multi_basis_in_one_rcept_e, 범위 키 분리).

## 실행 결과
- `pytest -q tests/store/test_loader_unit.py -m "not neo4j and not live"` -> 21 passed
- `pytest -q -m "not neo4j and not live"` -> 720 passed, 249 deselected (714 + 6)
- `KGRAPH_REQUIRE_NEO4J=1 pytest -q tests/store` (7688, T-35 QA 종료 줄 확인 후) -> **68 passed, 2 failed, 2 skipped**
  - test_loader.py의 `test_valid_to_matches_examples_ttl`·`test_compute_valid_to_stats_and_idempotent` 통과(픽스처 값 불변).
  - skip 2건은 `test_loader_qa.py` 260행 `KGRAPH_QA_PERF` 성능 테스트(기존부터 skip).

## 이슈 (AC 4 미충족)
실패 2건은 모두 `tests/store/test_loader_qa.py::test_same_basis_date_two_reports_uses_earliest_rcept[False/True]` (QA 파일, 소유 밖이라 수정 안 함). v0.1.2 규칙(같은 기준일 접수본끼리는 서로 닫지 않음)을 기대값으로 고정한 테스트다. v0.1.3 U-04(a)에서는 같은 기준일 뒤 접수본이 다음 보고서이므로 rel:25a(2026-03-18 접수)의 valid_to는 None이 아니라 2026-04-10이 맞고, 구현 결과도 그렇다. 기대값을 `{"rel:22": 2026-03-18, "rel:25a": 2026-04-10, "rel:25b": None}`로 바꾸고 이름·docstring을 갱신해야 한다. QA 파일 수정 권한자(qa-tester/GPT)에 요청.

## 기타
- 캔버스 3장의 "365행"은 실제 약 355~370행대 근사였고 로직 위치는 동일(경미).
- DART 0, 7687 접속 0, 커밋 없음.
