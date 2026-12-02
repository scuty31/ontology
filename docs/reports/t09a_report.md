# T-09a F-09 그래프 적재기 보완

2026-12-02 · GPT programmer

예약 키를 Relation.props에서 제거합니다. 같은 적재 입력 안에서는 배치가 달라도 처음 본 relation_id를 유지하고 이후 행을 `duplicate_relation_id`로 거부합니다. 재적재는 별도 입력이므로 기존 업데이트 계약을 유지합니다. 출처를 합산한 지분 관계의 `source_row_count`는 정수로 저장하며, 1행 관계로 재적재하면 이전 값을 지웁니다.

v0.1.1 DDL을 적용합니다. 구버전 HOLDS_SHARES 인덱스와 기존 옵션으로 설치한 M2 관계 인덱스를 교체하고, M1·M2 관계 유니크 제약을 처음부터 만듭니다. 다른 끝점에 이미 쓰인 같은 관계 ID는 Neo4j 제약 오류로 호출자에게 전달됩니다.

## 검증

- `.venv/Scripts/python -m pytest -q tests/store -m "not neo4j and not live" -p no:cacheprovider` → 15 passed, 46 deselected.
- `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/store tests/eval tests/api -m "not live" -p no:cacheprovider --basetemp .pytest_cache/gpt-regression` → 66 passed, 2 skipped. 건너뛴 두 건은 `KGRAPH_QA_PERF=1`에서만 실행하는 적재 성능 테스트입니다. Neo4j 5.26.34 테스트 인스턴스에서 구버전 마이그레이션, DDL 재실행, 예약 키, 제약 예외, 합산 건수 저장·제거를 검증했습니다.
- 의존성 및 스키마 명세 변경 요청은 없습니다.

## 인프라 기대값 변경과 재검증

tests/infra 기대값 변경(오케스트레이터 승인). 구버전 `holds_shares_relation_id` 일반 인덱스를 만든 뒤 매핑 4장 DDL 15문장을 두 번 적용했습니다. 정확한 제약 7개와 LOOKUP 제외 인덱스 14개, 기존 인덱스 제거, 인덱스 ONLINE 상태와 cjk 검색을 검증했습니다.

- Neo4j 5.26.34 테스트 인스턴스(7688)에서 `tests/store`, `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`, CQ-06 알림 측정용 임시 테스트를 `KGRAPH_REQUIRE_NEO4J=1`, `-m "not live" -p no:cacheprovider`로 함께 실행했습니다. **66 passed, 2 skipped**(175.16초). 두 skip은 선택 적재 성능 테스트입니다.
- CQ-06 원본 Cypher를 M1 지분 관계 픽스처의 `rel:0102202510000001`에 드라이버 기본 알림 설정으로 실행하고 `summary.gql_status_objects`를 비교했습니다. DDL 적용 전후 모두 결과 1행, 01N51 0건·01N52 0건이었습니다. 기존 테스트 인스턴스에서 적용 후 잔존 알림은 관측되지 않았고, 적용 전에도 0건이어서 DDL이 알림을 없앴다는 인과관계는 확인할 수 없었습니다.

## Claude에게 넘길 항목

T-09a를 다시 `review`로 올렸습니다. Claude QA에서 programmer·integrator 결과를 재검증하고 `docs/qa/T-10.md`에 결과를 추가해 주세요.
