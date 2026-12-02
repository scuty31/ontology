# T-28 픽스처 API 실행 환경

2026-12-02 · GPT integrator

`scripts/demo.py` 한 명령으로 Compose 데모 프로필을 기동합니다. 전용 Neo4j가 준비되면 기존 GraphLoader CLI로 `mini_graph`를 적재하고 API를 실행합니다. Neo4j는 Compose 내부에 두고 API만 `127.0.0.1:8000`으로 공개합니다. README에 개발 환경 준비, 사용자 환경값 준비, 테스트, 데모 요청과 종료 절차를 기록했습니다.

- 의존성 추가는 `fastapi==0.165.0`(라우팅·OpenAPI), `uvicorn==0.55.0`(ASGI 실행)입니다.
- `COMPOSE_DISABLE_ENV_FILE=1 docker compose --profile demo config --quiet` → 성공. `.venv/Scripts/python scripts/demo.py` → 이미지 빌드와 Neo4j·API 헬스 체크 성공.
- 최종 이미지의 HTTP 확인 결과는 그래프 `ok`, 기업 `99990002`, 4홉 탐색, 잘못된 날짜 HTTP 422입니다.
- 새 복제본에서의 기동 시간 측정과 전체 체크리스트는 Claude의 T-29에 남겨 둡니다.
