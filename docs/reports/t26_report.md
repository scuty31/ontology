# T-26 CQ 골든 질의 하네스

2026-12-02 · GPT programmer

CQ-01~09를 GraphService와 PathFinder로 실행합니다. 온톨로지 expected.json에서 옮긴 픽스처 골든 26개와 T-36 실데이터 골든의 입력 경로를 분리했습니다. 사례별 50회 질의의 p50·p95를 쓰고 실패 시 CLI가 종료 코드 1을 반환합니다. 반환 엣지의 근거 ID, DART 접수번호 14자리 형식, 오프라인 참조 집합 포함 여부를 검사합니다.

## 검증

- `.venv/Scripts/python -m pytest -q tests/eval -m "not neo4j and not live" -p no:cacheprovider` → 3 passed, 1 deselected.
- `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/eval -m "neo4j and not live" -p no:cacheprovider --basetemp .pytest_cache/gpt-t26` → 1 passed, 3 deselected. Neo4j 5.26.34 테스트 인스턴스에서 CLI 26/26 통과(사례당 50회).
- 결과는 [픽스처 실행 보고서](../../eval/reports/cq_2026-12-02_fixture.md)에 있습니다.

## 실행과 인계

- 픽스처를 적재한 그래프에 연결하는 환경에서 `python -m eval.cq_golden.run --milestone M1 --fixtures`를 실행합니다. 기본 보고서는 `eval/reports/cq_<date>.md`입니다.
- 실데이터 실행에는 T-36 골든과 DART에서 검증한 접수번호 파일(한 줄에 하나)을 `--verified-receipts`로 넘깁니다. 픽스처 수치는 실데이터 SC-04/05/06 판정에 사용하지 않습니다.
- Claude T-27에서 의도적으로 틀린 골든, 근거 누락, 지연 통계, 픽스처 통과를 교차 검증해 주세요. 의존성 및 인터페이스 변경 요청은 없습니다.
