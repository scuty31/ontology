# T-28 픽스처 API 실행 환경

2026-12-02 · GPT integrator

`scripts/demo.py` 한 명령으로 Compose 데모 프로필을 기동합니다. 전용 Neo4j가 준비되면 기존 GraphLoader CLI로 `mini_graph`를 적재하고 API를 실행합니다. Neo4j는 Compose 내부에 두고 API만 `127.0.0.1:8000`으로 공개합니다. README에 개발 환경 준비, 사용자 환경값 준비, 테스트, 데모 요청과 종료 절차를 기록했습니다.

- 의존성 추가는 `fastapi==0.165.0`(라우팅·OpenAPI), `uvicorn==0.55.0`(ASGI 실행)입니다.
- `COMPOSE_DISABLE_ENV_FILE=1 docker compose --profile demo config --quiet` → 성공. `.venv/Scripts/python scripts/demo.py` → 이미지 빌드와 Neo4j·API 헬스 체크 성공.
- 최종 이미지의 HTTP 확인 결과는 그래프 `ok`, 기업 `99990002`, 4홉 탐색, 잘못된 날짜 HTTP 422입니다.
- 새 복제본에서의 기동 시간 측정과 전체 체크리스트는 Claude의 T-29에 남겨 둡니다.

## 2026-12-03 T-29 반려 수정

README의 가상환경 생성과 bootstrap 실행 사이에 pip 업그레이드를 추가하고 Windows Neo4j 명령 줄바꿈을 고쳤다. 데모 호스트 포트는 KGRAPH_API_PORT로 설정하고 demo.py가 해당 URL을 표시한다.

임시 프로젝트 사본에서 Python 3.11 가상환경을 생성했다. 초기 pip 22.3.1 확인 후 README의 업그레이드 명령 및 bootstrap.py 실행 결과 editable 설치·개발 의존성·UTF-8 훅 설치가 종료 코드 0으로 완료됐다. Docker Compose 설정을 KGRAPH_API_PORT=8001로 렌더링한 결과 published 8001, target 8000이었다. 대체 포트 HTTP 호출은 이번 검증 범위에 포함하지 않았다.
