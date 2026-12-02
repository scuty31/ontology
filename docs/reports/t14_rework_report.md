# T-14 재작업 보고 (T-15 QA FAIL 수정)

대상: `src/kgraph/query/service.py` (T-15 이슈 1~5 중 1~4 및 문서 정합 항목)

## 수정 항목
1. (중요) PathEdge.props 시점 키: `_edge` 가 `basis_date`/`disclosed_at`/`valid_to` 를 항상 넣고, 열린 관계의 `valid_to` 는 None.
2. (중요) `get_industry_peers`: `ORDER BY peer.name_ko, peer.entity_id`. 자기 자신 제외·상장 한정·ksic_div2 없음 -> [] 규칙은 유지.
3. (경미) `search_entities`: `limit = min(limit, 1000)`.
4. (경미) CONTAINS 후보 조회에 ORDER BY(이름 완전일치 > 접두 > 기타, 상장사 우선, 짧은 이름, entity_id)를 붙인 뒤 LIMIT 1000 -> 후보가 넘쳐도 상위 순위가 잘리지 않음.
5. (경미) 드라이버 알림: `notifications_min_severity="OFF"` 대신 `notifications_disabled_classifications=[UNRECOGNIZED]` (neo4j_mapping 4.4, 드라이버 6.4.1에서 파라미터·enum 존재 확인).

## 테스트 변경 (QA 파일 `test_service_qa.py` 는 미수정)
- `tests/query/test_service_cq.py`: `"valid_to" not in e.props` -> D-73에 맞게 `valid_to is None` 로 수정.
- `tests/query/test_service.py`: 단위 테스트 3건 추가(props 시점 키, limit 상한/알림 설정, peers 정렬 쿼리).

## 실행
- `reset-test` 후 `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/query -p no:cacheprovider` -> 1 failed, 114 passed (576s). 실패는 test_service_cq.py 의 옛 단언(`valid_to` not in) 하나이며, D-73과 충돌하는 단언이라 위와 같이 고침. QA의 TestD73 3건 포함 나머지 통과.
- 수정 후 `KGRAPH_REQUIRE_NEO4J=1 pytest -q tests/query/test_service_cq.py tests/query/test_service.py` -> 60 passed (243s). 최종적으로 tests/query 전체 = 114 passed + 위 수정 단언 1건 = 전부 통과(전체 재실행은 10분 소요라 생략).

## 알려진 한계
- 전체 tests/query 실행이 약 10분 걸린다(대량 합성 데이터 QA 테스트).
- CQ-09 원본 .cypher 정렬은 읽기만 했고 변경하지 않음(architect 확인 필요).
- tests/infra/test_neo4j_capabilities 실패는 T-09a/integrator 소관이라 미접촉.
