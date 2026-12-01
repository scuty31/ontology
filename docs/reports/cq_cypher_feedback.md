# Cypher CQ 실행 피드백

- 목적: `ontology/cq_queries/*.cypher`·`ontology/neo4j_mapping.md`를 실제 Neo4j에서 실행한 결과를 architect(T-23)에게 전달한다(`docs/tasks.md` 1장 9항).
- 작성 규칙: CQ별 절에 append(통과/수정한 부분/오류 메시지). 작성자: F-11·F-12·F-28 담당, integrator.

## 환경 (T-05, integrator, 2026-12-01)

### 실행 환경

| 항목 | 값 |
|---|---|
| 서버 | `neo4j:5.26.34-community` (Neo4j Kernel 5.26.34, edition community) — `docker-compose.yml` |
| 드라이버 | Python `neo4j==6.4.1` |
| 테스트 인스턴스 | `bolt://localhost:7688` (서비스 `neo4j-test`) — 아래 결과는 모두 이 인스턴스에서 실측 |
| Cypher 버전 | 5 (`CYPHER 25`는 이 버전에서 "Valid options are: 5"로 거부) |
| 재현 | `.venv/Scripts/python scripts/neo4j.py up test` → `.venv/Scripts/python -m pytest -m neo4j tests/infra` (확인 항목이 `tests/infra/test_neo4j_capabilities.py`에 테스트로 고정됨) |

### 기능 확인 결과

| 항목 | 결과 | 근거(실측) | 매핑 문서 영향 |
|---|---|---|---|
| fulltext `cjk` 분석기 | **사용 가능** | `db.index.fulltext.listAvailableAnalyzers()`에 `cjk`(·`standard-no-stop-words`) 있음. `entity_name_ft`(cjk) 생성 후 `'삼성전자'`→E1, `'하이닉스'`→`에스케이하이닉스` 노드, `'전자'`→`삼성전자` 노드, `'samsung'`→영문 매칭 | 4장 대체안 불필요. 주의: cjk는 2-gram이라 `'삼성'` 같은 짧은 질의는 `삼성물산` 등도 낮은 점수로 함께 나옴(점수 순 정렬 필요) |
| APOC | **미설치(결정: 미사용, D-55)** | `RETURN apoc.version()` → `Unknown function 'apoc.version'`. 이미지에 `labs/apoc-5.26.34-core.jar` 포함, `NEO4J_PLUGINS='["apoc"]'`로 오프라인 활성화 시 `"5.26.34"` 반환(별도 임시 컨테이너로 확인) | 4장 "적재 패턴"의 `apoc.create.addLabels`는 kind별 `SET n:Label` 질의로 대체해야 함 |
| 관계 속성 유니크 제약 | **Community에서 지원** | `CREATE CONSTRAINT ... FOR ()-[r:T]-() REQUIRE r.relation_id IS UNIQUE` 성공, 같은 `relation_id` 두 번째 CREATE는 `ConstraintValidationFailed`. MERGE 계획 = `DirectedRelationshipUniqueIndexSeek(Locking)` | 4장 "미확인" 해소. 인덱스→제약 전환 권장(D-56, 아래) |
| 키·존재·타입 제약 | **미지원(Enterprise 전용)** | `NODE KEY`, `RELATIONSHIP KEY`, `IS NOT NULL`(노드·관계), `IS :: STRING` 모두 `ConstraintCreationFailed` | `ensure_schema`에 넣지 말 것. 필수 속성은 Python에서 검사 |
| 다중 DB | **미지원** | `CREATE DATABASE` → `UnsupportedAdministrationCommand`. `SHOW DATABASES` = neo4j, system | D-39(인스턴스 분리) 근거 확정 |
| QPP(수량 경로 패턴) | **지원** | `MATCH p = (a) (()-[r:H WHERE r.d <= $as_of]-()){1,3} (b)`가 가변 길이 + `all(r IN relationships(p) ...)`와 같은 결과. `SHORTEST 1 ... -+` 도 동작 | 5.1 QPP 대체안 사용 가능(성능은 실데이터에서 별도 측정) |
| `CALL (n) { ... } IN TRANSACTIONS` | 동작 | 범위 지정 서브쿼리 문법(5.23+) 사용 가능. 대량 삭제·적재 배치에 사용(`tests/conftest.py` `clear_database`) | - |

### 4장 DDL 실행 결과

`neo4j_mapping.md` 4장 첫 cypher 블록(주석 제외 10문장)을 빈 테스트 DB에서 **2회 연속 실행: 20/20 성공**(오류 0, IF NOT EXISTS로 재실행 안전). 결과:

- 제약 2개: `entity_id_unique`, `evidence_id_unique` (UNIQUENESS)
- 인덱스 10개(LOOKUP 제외) 모두 ONLINE: 위 2개 제약의 RANGE 인덱스 + `entity_stock_code`, `entity_ksic_div2`, `entity_market`, `evidence_rcept_no`, `evidence_filer`(복합), `holds_shares_relation_id`, `holds_shares_disclosed_at`(관계 RANGE), `entity_name_ft`(FULLTEXT, analyzer=`cjk`)
- 고정 테스트: `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches` (4장 블록을 파일에서 직접 읽어 실행하므로, 4장이 바뀌면 이 테스트의 기대 목록도 integrator가 갱신)

### 발견 사항 (architect·F-09 참고)

1. **관계 일반 인덱스의 계획 문제 → 유니크 제약 권장 (D-56)**. 빈 DB에서 `holds_shares_relation_id` 인덱스를 만든 뒤 관계 2만 건을 넣으면 `MATCH ()-[r:HOLDS_SHARES]->() WHERE r.relation_id = $x`와 `MERGE (s)-[r:HOLDS_SHARES {relation_id: $x}]->(t)` 계획이 `DirectedRelationshipIndexScan`(+Filter)으로, dbHits 20,002(전체 스캔). `db.resampleIndex` 후 또는 데이터가 있는 상태에서 인덱스를 새로 만들면 `DirectedRelationshipIndexSeek`(dbHits 3). F-09는 `ensure_schema()`를 빈 DB에 먼저 실행하므로 첫 적재의 MERGE가 O(n²)이 될 수 있다. 관계 유니크 제약은 처음부터 `RelationshipUniqueIndexSeek`(dbHits 3).
   - 제안 DDL: `CREATE CONSTRAINT holds_shares_relation_id_unique IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() REQUIRE r.relation_id IS UNIQUE;` (M2 유형도 동일)
   - 주의: 같은 (유형, 속성)에 일반 인덱스가 이미 있으면 `IndexAlreadyExists`("A constraint cannot be created until the index has been dropped")로 실패, `IF NOT EXISTS`여도 실패. 기존 DB는 `DROP INDEX holds_shares_relation_id` 먼저. 반대로 제약이 있는 상태에서 같은 스키마의 `CREATE INDEX ... IF NOT EXISTS`는 오류 없이 무시됨.
   - 제약을 쓰지 않는다면: 적재 배치 사이에 `CALL db.resampleOutdatedIndexes()` + `CALL db.clearQueryCaches()`.
2. **CQ-06 관계 유형 합집합**(EXPLAIN만, 데이터: HOLDS_SHARES 2,000건 + GUARANTEES 1건): 계획은 유형별 `Union` 5갈래 — HOLDS_SHARES는 relation_id 관계 인덱스(`DirectedRelationshipIndexScan`), 인덱스가 없는 M2 유형 4개는 `DirectedRelationshipTypeScan`, 끝의 `Evidence`는 `NodeUniqueIndexSeek`. 즉 합집합 자체는 유형별 인덱스를 쓴다. M2 유형에 인덱스(또는 1번의 유니크 제약)를 추가하면 TypeScan이 사라진다. 위 1번 통계 문제는 합집합에도 동일하게 적용.
3. **존재하지 않는 관계 유형·속성 경고**: 빈 DB(또는 M1처럼 M2 유형이 없는 DB)에서 CQ-06을 실행하면 드라이버가 `01N51 relationship type does not exist`(MEMBER_OF_GROUP 등), `01N52 property key does not exist` 경고를 로그로 남긴다. 결과에는 영향 없음. F-11은 필요하면 드라이버 `notifications_min_severity` 또는 로깅 레벨로 조용히 할 수 있다.
4. 파라미터 타입: Python `datetime.date`가 Cypher DATE로 넘어가고, 반환 DATE는 `neo4j.time.Date`(`.to_native()`로 `datetime.date`) — 5.1 "`$as_of`는 항상 DATE" 규칙을 드라이버 수준에서 그대로 쓸 수 있음(`tests/infra/test_neo4j_smoke.py::test_write_then_read_roundtrip`).
