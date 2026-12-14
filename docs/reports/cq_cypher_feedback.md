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

## T-14 (F-11, programmer, 2026-12-02): CQ-01/02/06/07/08/09 실행 결과

- 환경: 테스트 인스턴스 `bolt://localhost:7688` (Neo4j 5.26.34 community), 픽스처 `tests/fixtures/mini_graph`를 `GraphLoader`(ensure_schema(include_m2=True) → load_entities/evidence/relations → compute_valid_to → load_events/financials)로 적재한 상태에서 실행. 파라미터 `$as_of`는 Python `datetime.date`(= Cypher DATE)로 전달.
- 실행 방법: `tests/query/test_service_cq.py::test_cq_cypher_matches_expected` — `ontology/cq_queries/CQ-0N.cypher` **원본 파일 그대로**(수정 없이) 실행하고 `CQ-0N.expected.json`의 모든 case와 행 순서까지 대조. 컬럼은 expected의 camelCase를 snake_case로 대응(`rceptDate`→`rcept_dt`, `viewerUrl`→`url`). 날짜는 ISO 문자열로 정규화. 숫자는 `==` 비교(expected의 `40`과 실제 `40.0`은 같음).
- 결과: **6개 CQ, 18개 case 전부 통과, Cypher 수정 0건, 오류 0건** (`KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/query/test_service_cq.py` → 24 passed: Cypher 대조 18 + API 대조 6).

| CQ | case 수 | 결과 | 수정한 부분 | 비고 |
|---|---|---|---|---|
| CQ-01 | 4 | 통과 | 없음 | 라온홀딩스 최신에서 평행 출처 2행(COMMON/UNSPECIFIED) 순서 = `share_class ASC`로 expected와 일치. FY2022/FY2025 시점 분리, UNR 해외 법인 행 정상. |
| CQ-02 | 3 | 통과 | 없음 | `total_common_ratio`=38(보통주 합), 우선주 10은 합계 제외 확인. `ORDER BY share_class, share_ratio DESC, holder_id`로 COMMON 35→3, PREFERRED 10 순서 일치. `holder_role IS NOT NULL` 필터로 마루소재 5%(타법인출자현황) 제외. 한계: 스냅샷 키가 `r.share_class AS share_class`(coalesce 없음)라 `holder_role`이 있는데 `share_class`가 null인 행은 한 그룹으로 묶임 — 최대주주현황은 share_class 필수라 실제 영향 없음. |
| CQ-06 | 3 | 통과 | 없음 | 유형 합집합(`HOLDS_SHARES|MEMBER_OF_GROUP|...`) 질의가 M2 유형 포함 3개 case 모두 정상. `valid_to`는 종료 스냅샷에서만 값(2026-03-20), 나머지 null. 드라이버 경고 `01N51`/`01N52`는 `GraphDatabase.driver(..., notifications_min_severity="OFF")`로 억제(서비스 구현). 테스트의 raw 드라이버 실행에서는 경고가 출력될 수 있으나 결과에는 영향 없음. |
| CQ-07 | 3 | 통과 | 없음 | `x:Listed AS is_listed` 불리언 반환 정상(상장사 true, PFV·UNR false). |
| CQ-08 | 3 | 통과 | 없음 | `WHERE NOT z:Listed`로 Z가 상장사(가온전자)일 때 0행. 신뢰도 0.93 FUZZY 행 정상. |
| CQ-09 | 2 | 통과 | 없음 | `peer <> x`, `ksic_div2` 인덱스 사용. ksic_div2 없는 X는 0행. |

### 추가 확인 (neo4j_mapping.md 5장 패턴, F-11 구현에서 사용)

1. **5.2 스냅샷 패턴을 범용화해 사용**: `WITH startNode(r) AS s, endNode(r) AS e, type(r) AS t, coalesce(r.share_class,'UNSPECIFIED') AS sc, r ORDER BY ... WITH t, s, e, sc, collect(r)[0] AS r`. 유형·방향·끝점을 키에 넣어 단일 질의로 모든 관계 유형(방향 OUT/IN/BOTH)에 적용. 동률(basis_date·disclosed_at·confidence 동일) 케이스는 `relation_id ASC` 첫 건이 선택됨(`tests/query/test_service.py::TestSnapshotRows`).
2. **`min_confidence`는 스냅샷 선택 후에 적용**해야 한다(선택 전에 걸면 최신 스냅샷이 신뢰도로 걸러진 뒤 오래된 스냅샷이 대신 나타남). 문서 5.2에는 이 순서가 없으므로 명시를 권장.
3. **BOTH 방향 패턴 `(a)-[r]-(b)`**: 자기 자신으로 가는 관계(self-loop)는 2행이 될 수 있으나 M1 데이터에는 없음(F-08에서 src=dst 관계는 거부 권장).
4. **전문검색 `cjk`**: `db.index.fulltext.queryNodes('entity_name_ft', '"가온"')` 구문(따옴표 구절)에서 2-gram 이상은 동작. 1글자 질의는 토큰이 없어 0건이므로 F-11 `search_entities`는 `toLower(search_text) CONTAINS` 부분일치를 함께 실행해 합친다. Lucene 특수문자(`+-&|!(){}[]^"~*?:\/`)는 백슬래시로 이스케이프하고 구절 질의로 감싼다.
5. **`properties(r)` 반환 시 DATE 타입**은 `neo4j.time.Date`(`.to_native()`로 `datetime.date`). `share_count`(INTEGER)는 Python int로 정상 복원.

## T-14 재작업 (2026-12-02): CQ-09 정렬 (D-73)
- CQ-09 동급 질의(`get_industry_peers`)의 ORDER BY를 `peer.entity_id` 에서 `peer.name_ko, peer.entity_id` 로 변경(D-73). `ontology/cq_queries/CQ-09.cypher` 원본 정렬이 다르면 architect가 맞출 것(ontology/ 는 수정하지 않음).

## T-21 (F-12, programmer, 2026-12-02): CQ-03/04/05 실행 결과

- 환경: 테스트 인스턴스 7688, 픽스처 mini_graph(T-14와 같은 적재 순서), `$as_of`는 `datetime.date`, `$hub_ids=[]`, CQ-04 `$limit=50`.
- 실행: `tests/query/test_paths.py::test_cq0{3,4,5}_cypher` — `ontology/cq_queries/CQ-0N.cypher` **원본 그대로** 실행, expected.json 전 case(최신 + 2023-12-27, 행 순서 포함) 대조.

| CQ | case | 결과 | Cypher 수정 | 비고 |
|---|---|---|---|---|
| CQ-03 | 2 | 통과 | 없음 | 경로 방향이 y -> x (path_ids 첫 원소가 상장사). PathFinder.exposure 의 노드열은 x -> y 이므로 비교 시 뒤집는다. |
| CQ-04 | 3 | 통과 | 없음 | 평행 출처 2행(4홉 case 2행, 2홉 case 2행), 과거 시점은 0행. `rcept_nos[0]` 와 expected rceptNos 일치. 엣지 `traversed` 첫 글자열(FBBB/FB) 일치. |
| CQ-05 | 3 | 통과 | 없음 | side 와 노드열 expected 일치. 바다에너지(KONEX)는 4홉이라 제외 확인. |

- 참고(수정 요청 아님): CQ-04 Cypher 는 경로마다 Evidence OPTIONAL MATCH 를 하므로 PathFinder 는 이를 쓰지 않고 엣지의 evidence_ids 만 받아 근거는 `GraphService.get_evidence` 로 푼다(rcept_no 대조는 테스트에서 수행).
- PathFinder 는 CQ-03/05 의 DISTINCT 노드열 + side 대신 엣지 수준 경로 행(`path_ids`, `edges[{rel_type,src_id,dst_id,props}]`)을 받아 Python 에서 집계한다(동일 결과 확인).

## 실데이터 7687 (T-35, ontology-architect, 2026-12-03)

- 환경: 실데이터 인스턴스 7687(Neo4j 5.26.34 community, T-34 적재: Entity 57,450 / Evidence 14,150 / HOLDS_SHARES 98,907 / `:Hub` 49 / `:Listed` 2,770, 착수 시 읽기 질의로 확인). **READ 세션만**(쓰기 키워드가 있으면 실행 전 거부, 7687 외 URI 거부). `$as_of = date('2026-12-03')`, `$hub_ids` = `config/hub_nodes.yaml` 49개 또는 `[]`, CQ-04 `$limit = 50`.
- 실행: `PYTHONPATH=src .venv/Scripts/python ontology/tools/t35_cq_profile.py` — `ontology/cq_queries/CQ-0N.cypher` **원본 그대로** `PROFILE`(CQ-09는 수정 전 원본). 단건 도구 `ontology/tools/t35_probe.py {query|profile}`.
- **시간은 참고값**: T-36(GPT)이 같은 시각 7687을 읽을 수 있었고 PROFILE 자체가 느리게 만든다. 주 근거는 db hits·행 수. SC-05 판정은 T-38(F-12 PathFinder 실제 질의 기준 — PathFinder는 CQ 파일과 다른 엣지 수준 질의를 쓴다, T-21 절).

| CQ | 입력 | 행 | db hits | 서버 ms(참고) | 주의 연산자 |
|---|---|---|---|---|---|
| CQ-01 | 삼성전자 00126380(비허브, 나감 142) | 142 | 3,010 | 165 | EagerAggregation(스냅샷 선택, 정상) |
| CQ-01 | NH투자증권 00120182(허브, 나감 509) | 509 | 10,366 | 24 | EagerAggregation |
| CQ-02 | 삼성전자 | 23 | 871 | 198 | EagerAggregation |
| CQ-02 | 카카오 00258801 | 90 | 2,218 | 7 | EagerAggregation |
| CQ-03 | 카카오, 허브 제외 없음 / 49 제외 | 31 / 26 | 6,697 / 6,713 | 368 / 280 | - |
| CQ-03 | 삼성전자, 허브 제외 없음 / 49 제외 | 201 / 103 | 46,607 / 38,969 | 172 / 103 | - |
| CQ-03 | 건설공제조합 01643635, 없음 / 49 제외 | 673 / 465 | 98,958 / 94,528 | 137 / 264 | - |
| CQ-04 | 삼성전자–삼성물산, 없음 / 49 제외 | 50 / 50 | 13,856,214 / 13,799,736 | 5,276 / 6,976 | CartesianProduct(1×1 유니크 조회, 무해) |
| CQ-04 | 카카오–삼성전자, 49 제외 | 50 | 1,449,191 | 527 | CartesianProduct(1×1) |
| CQ-05 | 카카오, 없음 / 49 제외 | 1,918 / 867 | 156,105 / 152,957 | 334 / 231 | - |
| CQ-05 | 삼성전자, 없음 / 49 제외 / 49 + 공제조합 6 | 10,092 / 4,572 / 3,995 | 857,451 / 838,187 / 833,705 | 558 / 571 / 624 | - |
| CQ-05 | 현대건설 00164478, 49 제외 / 49 + 공제조합 6 | 1,050 / 322 | 261,394 / 255,436 | 159 / 170 | - |
| CQ-06 | U-04 원본 관계 1건(rel:124d9bd1866da9db) | 1 | 29 | 151 | -(유형별 relation_id 유니크 인덱스 5개 Seek) |
| CQ-07 | 삼성전자 | 1 | 10 | 15 | - |
| CQ-08 | 건설공제조합(상장 출자자 81) | 81 | 1,799 | 188 | EagerAggregation |
| CQ-09 | 삼성전자(원본 `peer:Listed`) | 307 | 6,771 | 90 | **NodeByLabelScan + CartesianProduct** |
| CQ-09 | 삼성전자(수정 `peer:Entity:Listed`) | 307 | 2,228 | 20 | -(NodeIndexSeek `entity_ksic_div2`) |

CQ-04 전체 경로 수(LIMIT 없이 셈, 허브 없음 → 49 제외): 엣지 경로 1홉 2→2, 2홉 41→39, 3홉 291→233, 4홉 3,073→1,691(합 3,407 → 1,965), 노드열 1,269 → 544. 계산 질의만 13.7M db hits·약 3.9s — 비용의 대부분은 경로 생성이고 Evidence 조회(엣지마다 OPTIONAL MATCH)는 약 15만 hits.

### 문제와 조치

| # | 문제 | 조치 |
|---|---|---|
| 1 | CQ-09: `(peer:Listed {ksic_div2: …})`는 인덱스가 `:Entity(ksic_div2)`에 있어 쓰지 못하고 `:Listed` 2,770 노드를 스캔 + CartesianProduct | **CQ-09.cypher 수정**(v0.1.3): `peer:Entity:Listed` → NodeIndexSeek, db hits 6,771 → 2,228, 결과 307행 동일. SPARQL·기대 결과 불변(validate 26/26). F-11 `get_industry_peers`(service.py 205행)도 같은 패턴 — 같은 수정 **선택(권장, 비차단)**, 지금 성능 문제 아님 |
| 2 | 경로 질의(CQ-03/04/05)의 중간 노드 조건(개인·허브 제외)이 확장 중 가지치기에 쓰이지 않음(관계 가시성은 들어감) → 허브 제외가 결과는 줄이지만 db hits는 거의 같음 | 질의 유지. QPP에 노드 조건을 넣은 변형(매핑 5.1)은 결과 동일·db hits 13.8M → 3.4M이나 시간은 경우에 따라 빨라지고(삼성전자–삼성물산 4.3~6.1s → 2.8~4.0s, 3회) 느려짐(카카오–삼성전자 0.5~0.7s → 3.1~3.7s) — 채택하지 않고 T-38 후보로 기록 |
| 3 | CQ-04 4홉(방향 무시)이 연결 많은 쌍에서 수 초(PROFILE 없이 3회 4.3~6.1s, 동시 읽기 가능성 있음) | 판정 안 함(T-38). SC-05 실패 시 후보: QPP 변형, 시작·끝 양쪽 2홉 결합(F-12 Python), 홉별 분할 |
| 4 | D-105 허브 기준(나감 위주)이 들어옴 위주 비상장 공제조합을 잡지 못함 → CQ-05 MIXED 경로 부풀림(현대건설 1,050 → 322행, 69% 감소) | 스키마·질의 변경 없음(`$hub_ids`로 처리 가능). pm에 허브 기준 보완 검토 요청(T-35 보고서 9장) |
| 5 | CartesianProduct(CQ-04 `MATCH (a {…}), (b {…})`, 적재기 관계 MERGE의 03N90) | 두 유니크 조회 1×1이라 무해 — 매핑 4.4에 기록, 조치 없음 |
| 6 | EagerAggregation(CQ-01/02/08 스냅샷 선택) | 의도된 동작(5.2 그룹별 첫 건). 최대 509행 입력에서 10,366 hits — 문제 없음 |

- U-04 평행 관계(32쌍)는 기본 as_of(2026-12-03)에서 이미 모두 닫혀 있어 위 결과에 영향이 없다. F-09 재작업 후에도 위 수치는 바뀌지 않아야 한다(과거 as_of 2023-08~2026-03의 3사 경로만 감소).

## M2 픽스처 CQ-10~17 (T-67, 2026-12-10)

원본 Cypher 25개 사례를 7688의 M2 픽스처에서 실행했다. 24개는 열과 행 순서까지 일치했다. 기대값의 camelCase를 snake_case로 변환할 때 별칭 사전은 비어 있었다.

### #1 CQ-17-1 — 비율 값의 정밀도 차이

- 재현 매개변수는 `x=99990002`, `z=99990007`, `as_of=date('2025-12-31')`다.
- 기대 행은 `[25000000000, 0, 25000000000, 760000000000, 2024, 0.032894737, 0]`이다.
- 실제 행은 `[25000000000, 0, 25000000000, 760000000000.0, 2024, 0.03289473684210526, 0]`이다.
- 행 수와 열은 같았다. 정확 비교에서 비율만 달랐다. 자기자본의 정수·실수 표기는 같은 수치로 비교됐다. Cypher 실행 오류는 없었다.
- 추정 원인은 정밀도 규칙 차이다. 실제값은 `25,000,000,000 / 760,000,000,000`을 실수로 나눈 결과이며 기대값은 그 값을 소수 9자리로 반올림한 수치와 일치한다. Cypher와 SPARQL의 비율 식은 명시적 반올림 없이 나눈다.
- architect 검토 사항은 비율 정밀도 계약을 정하고 Cypher·SPARQL·기대값에 일관되게 적용하는 것이다. T-67에서는 원본과 기대값을 보존하고 이 사례에만 strict xfail을 지정했다.

#### #1 추가 관찰 — T-68·T-69 Claude 교차 QA (2026-12-13, D-294)

- 같은 코드에서 T-68 테스트는 `ratio == exposure / equity` **정확 일치**로, T-69 SPARQL 대조는 기대값 **9자리 반올림** 비교로 모두 통과했다(`docs/qa/T-68.md`·`docs/qa/T-69.md` 2026-12-13 절).
- 따라서 서비스·Cypher·SPARQL이 내는 값은 반올림 없는 정밀값이고, 차이는 fixture 기대값 표기(`0.032894737`)에만 있다.
- T-67의 strict xfail은 그대로 둔다. 비율 정밀도 계약(기대값을 정밀값으로 바꿀지, 비교 규칙을 9자리 반올림으로 통일할지)은 **architect 판정 대기**. pm은 원본 Cypher·기대값을 수정하지 않는다.

#### #1 판정 — architect (2026-12-14, D-302)

- **기대값을 정밀값으로 바꾼다.** `CQ-17.expected.json`의 `0.032894737`을 `0.03289473684210526`으로 고쳤다. Cypher·SPARQL 질의는 그대로다.
- 이유: 질의와 서비스는 이미 같은 정밀값을 내고, 틀린 것은 손으로 반올림한 기대값 한 칸뿐이다. 모든 비교를 9자리로 낮추면 Cypher·서비스의 작은 계산 차이를 놓친다.
- 비교 규칙: Cypher·서비스는 정확 일치, SPARQL은 `xsd:decimal`과 float의 자릿수 차이 때문에 기존 9자리 비교를 유지한다. 계약 전문은 `docs/04_ontology_spec.md` 16.7.
- 남은 일: T-67의 CQ-17-1 strict xfail은 이제 XPASS로 실패하므로 `tests/query/test_cq_m2_fixture.py` 20행을 `XFAIL = {}`로 바꿔야 한다(테스트 담당). 그 뒤 7688에서 재실행해 확인한다.
