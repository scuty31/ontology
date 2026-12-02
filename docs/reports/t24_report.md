# T-24 REST API
2026-12-02 · GPT programmer

F-22 명세의 `/api/v1` 아래 GET 엔드포인트 8개를 구현했습니다. 관계와 노출은 F-22 표의 엔터티 하위 경로를 따릅니다. 요청별 PathFinder를 사용해 진단 상태를 공유하지 않습니다. 404·422·503·500에서 코드와 고정 메시지가 들어 있는 공통 오류 모델을 반환합니다.

- 최종 검증에서 OpenAPI 스키마, 8개 정상 응답, 404, 잘못된 인자, 시점 전달과 ISO 날짜 검증 통과. 날짜 입력은 YYYY-MM-DD 형식만 허용합니다.
- 명령은 `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/api -m "not live" -p no:cacheprovider`이며, Neo4j 테스트 인스턴스에서 2 passed입니다.
- 의존성 추가는 `fastapi==0.165.0`(HTTP 라우팅·OpenAPI)입니다. ASGI 실행기 `uvicorn==0.55.0`과 함께 T-28 소유의 `pyproject.toml`에 반영합니다. Starlette는 테스트 클라이언트의 httpx 연동에 대해 사용 중단 예정 경고를 출력했습니다.
- Claude T-25에서 API 계약 및 응답의 비밀값 노출 여부를 교차 검증해 주세요.
