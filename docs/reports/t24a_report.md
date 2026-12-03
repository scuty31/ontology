# T-24a API 보완 (2026-12-03)

경로 및 노출 조회 성공 응답에 X-KGraph-Truncated와 X-KGraph-Rows를 추가했다. 행 수는 상한 적용 후 PathFinder가 처리한 Cypher 행 수다. 같은 출발·도착점처럼 조회 자체를 생략하면 0과 false를 반환한다. 본문 리스트와 rel_types 기본값(None)을 유지했다.

OpenAPI는 /openapi.json에서 두 GET 작업의 responses.200.headers 및 parameters 중 rel_types의 description으로 확인한다. 평행 관계 대표 선택과 대체 관계·근거 ID의 위치를 설명한다.

테스트 DB 7688에서 KGRAPH_REQUIRE_NEO4J=1로 `pytest -q tests/api -m "not live" -p no:cacheprovider` 실행. 7 passed, 1 warning (TestClient의 httpx 사용에 대한 폐기 예정 경고). 정상 응답, 빈 결과, 상한 초과, OpenAPI 및 본문 스키마 회귀 통과.
전체 회귀는 `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`로 실행했다. 713 passed, 248 deselected, 1 warning (182.19초).
