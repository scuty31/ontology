# T-21 보고서: F-12 PathFinder (programmer, 2026-12-02)

상태: review. 소유 파일 `src/kgraph/query/paths.py`, `tests/query/test_paths.py` 외 수정 없음(service.py 읽기만, `_as_date`, `_VISIBLE`, `_run`, `_edge`, `_check_rel_types`, `_entity` 재사용).

## 구현
- `PathFinder(svc, hub_ids=None, hub_file=None)`: hub_ids 미지정 시 `KGRAPH_HUB_FILE` 환경변수 또는 `config/hub_nodes.yaml`(기본 빈 목록)을 `store.loader.load_hub_ids`로 읽음.
- `find_paths(src, dst, max_hops=4, rel_types, as_of, min_confidence, limit=10, exclude_persons=True) -> list[Path]`, `exposure(entity_id, max_hops=3, rel_types, as_of, listed_only=True, min_confidence, limit=100, exclude_persons=True) -> list[ExposureItem]`.
- Cypher: 경로 단위 행만. 가시성은 경로 전체 관계(`_VISIBLE`), 중간 노드의 `:Person`·`$hub_ids` 제외(끝점은 허용), 노드 중복 금지. 행 = `path_ids` + `edges[{rel_type, src_id, dst_id, props}]`. `max_hops`는 정수(bool 제외)·1..6 검사 후 문자열 삽입(아니면 ValueError). APOC 없음. 행 상한 20,000(초과 시 경고 + `last_query_info["truncated"]`).
- Python 집계:
  - 노드열별로 위치마다 후보 엣지를 모아 (1) F-11과 같은 스냅샷 키 (rel_type, src, dst, share_class|UNSPECIFIED, `holder_role` 유무) 그룹별 basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC 첫 건 (2) min_confidence (3) 남은 것 중 confidence 최대(동률은 스냅샷 순서)를 대표 엣지로 선택. 대표가 아닌 후보는 대표 엣지 `props["alt_relation_ids"]`, `props["alt_evidence_ids"]`로 붙임. 어느 위치든 후보가 0이면 그 노드열은 제외.
  - Path.score = 대표 엣지 confidence 곱, path_id = `make_path_id(relation_ids)`. 정렬: 홉 오름차순, score 내림차순, 노드열.
  - exposure: 대상 기업별 노드열 대표 경로를 모아 hops = 최소 홉, side = 최소 홉 경로들의 traversed로 판정(전부 BACKWARD=UPSTREAM, 전부 FORWARD=DOWNSTREAM, 그 외 MIXED), 대표 경로 = (홉, score) 상위 3개, 정렬 = 홉 오름차순 → 노드열 수 내림차순 → entity_id.
- 허브·개인 제외 표시: 반환 모델에 필드가 없어 `PathFinder.last_query_info`(hub_ids_excluded, persons_excluded_as_intermediate, as_of, rows, truncated)에 기록.

## CQ 대조 결과 (테스트 인스턴스 7688, 픽스처 mini_graph)
- CQ-03(2 case), CQ-04(3 case), CQ-05(3 case) 원본 Cypher: expected.json과 모두 일치, Cypher 수정 0건(`cq_cypher_feedback.md`에 append).
- API 대조: CQ-05 = `exposure`의 (id, 이름, hops, side, 대표 노드열) 일치(2023-12-27 포함). CQ-03 = `exposure` 대표 경로 중 전 홉 BACKWARD 경로를 뒤집은 값 일치. CQ-04 = `find_paths` 대표 노드열·traversed 일치, 대표+alt 관계 합집합이 expected의 두 엣지 수준 경로와 같고 rcept_no 집합 일치, 2023-12-27 빈 리스트.
- 기타 AC: 3홉 경로 발견/없는 경로 [], max_hops 7·0·-1·"3"·2.5·True·None → ValueError, 6 허용, 모든 edge evidence_ids 존재(SC-06), 개인 중간 제외·끝점 허용·옵션 해제, 허브 제외·끝점 허용·`last_query_info`, hub 파일 로드, 평행 출처 2개 모두 후보(CR-11 키, D-81), 과거 시점 누수 없음, min_confidence 스냅샷 후 적용, limit·listed_only·대표 경로 ≤3.

## 실행
- `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/query/test_paths.py -p no:cacheprovider` → `34 passed in 158.34s` (T-14b 대기 포함 이전 실행은 1 failed 후 테스트 방향 오류 수정: CQ-03 경로는 y→x 순).
- `-m "not neo4j and not live"` → 34 deselected(전부 neo4j 마커).

## 성능 관찰
- 픽스처 규모(엔터티 10여 개)에서는 질의 지연이 무의미 — SC-05(p95 2초)는 실데이터 규모로 T-38 이월. 테스트 소요 시간은 대부분 테스트별 DB 초기화·적재.
- 우려: `all(r IN relationships(p) ...)` 형태는 확장 중 가지치기가 안 될 수 있어 허브가 많은 실데이터 3~4홉에서 폭발 가능. 대응 준비: 행 상한 20,000, 허브 제외, QPP 전환(`neo4j_mapping.md` 5.1) 후보. 실측은 하지 않음(7687 금지).

## 인터페이스 변경 요청·한계
- 추가(호환): `exclude_persons` 인자, 생성자 `hub_ids/hub_file`, `last_query_info`, 대표 엣지 props 의 `alt_relation_ids/alt_evidence_ids`. 02_features F-12 반영 요청(planner).
- `rel_types=None`은 전 관계 유형. 서로 다른 rel_type 이 같은 위치에 평행하면 confidence 최대인 쪽이 대표(예: 다솜건설→PFV의 HOLDS_SHARES 1.0 대 GUARANTEES 0.88). 유형 혼합이 부적절하면 호출 측에서 rel_types 지정.
- side 판정 기준(최소 홉 경로만)은 명세에 없어 내가 정함 — planner 확인 필요.
- service.py 비공개 헬퍼(`_as_date`, `_VISIBLE`, `_run`, `_edge` 등)에 의존: T-14b가 이름을 바꾸면 깨짐.
