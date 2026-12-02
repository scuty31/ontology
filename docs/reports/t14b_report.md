# T-14b 보고 (F-11, _SNAPSHOT 출처 구분, CR-11/D-75)

## 변경 파일
- `src/kgraph/query/service.py`: `_SNAPSHOT`에 `r.holder_role IS NOT NULL AS from_holder_report`를 그룹 키로 추가
  (`WITH t, s, e, sc, from_holder_report, collect(r)[0] AS r`). CQ-01 v0.1.2와 같은 키.
- `tests/query/test_service_cq.py`: 테스트 2개 추가
  - `test_snapshot_key_has_source_split_unit`: 질의 문자열에 출처 구분 포함 (Neo4j 불필요이나 파일 마커가 neo4j라 Neo4j 실행 시 돈다)
  - `test_same_pair_common_from_two_sources_gives_two_rows`: 99990003 -> 99990002 쌍에 타법인출자 COMMON + 최대주주현황 COMMON을 테스트 안에서 임시 적재, 2행 확인. 공용 픽스처 미수정.
- `docs/tasks.md`: T-14b `review` + 비고.

## 실행
- `scripts/neo4j.py reset-test` 후 `KGRAPH_REQUIRE_NEO4J=1 pytest -q tests/query/test_service.py tests/query/test_service_cq.py`: **62 passed in 289.47s**
- `pytest -q tests/query -m "not neo4j and not live"`: 12 passed, 108 deselected

## 한계 / 요청
- 인터페이스·스키마 변경 요청 없음.
- 단위 테스트는 모듈 전체 pytestmark(neo4j) 때문에 `not neo4j` 실행에서는 선택되지 않는다. 필요하면 QA가 test_service.py 쪽으로 옮길 수 있음.
- 임시 적재 관계는 테스트 DB 안에만 남으며 다음 reset/픽스처 재적재 시 사라진다.
