# CQ 질의 (M1: CQ-01 ~ CQ-09) — 스키마 v0.1.3 (v0.1.2: CQ-01·CQ-08 스냅샷 키에 출처 구분 추가 / v0.1.3: CQ-09 `peer:Entity:Listed` 인덱스 사용. 기대 결과 변경 없음)

실데이터(7687) PROFILE 결과와 허브 제외 효과: `docs/reports/cq_cypher_feedback.md` "실데이터 7687 (T-35)" 절.

CQ마다 파일 3개:

| 파일 | 용도 | 상태 |
|---|---|---|
| `CQ-0N.cypher` | **주 질의**. F-11/F-12 구현과 F-28 골든 질의의 기준 | Neo4j 5.26.34 community + `tests/fixtures/mini_graph`에서 원본 그대로 실행, 9개 CQ·expected 전 case·행 순서 통과(T-14: CQ-01/02/06/07/08/09 18 case, T-21: CQ-03/04/05 8 case, 2026-12-02). 질의 수정 0건. 재실행: `KGRAPH_REQUIRE_NEO4J=1 pytest -q tests/query/test_service_cq.py tests/query/test_paths.py` |
| `CQ-0N.rq` | SPARQL. F-10 RDF 내보내기본 검증용(같은 답이 나와야 함) | `ontology/examples.ttl` 위에서 실행 검증 완료 |
| `CQ-0N.expected.json` | `examples.ttl` 기준 기대 결과(케이스별 파라미터 + 행) | `ontology/tools/validate.py`가 SPARQL 결과와 비교 |

검증 실행(프로젝트 루트): `.venv/Scripts/python ontology/tools/validate.py` → 2026-12-01 결과: CQ 케이스 26/26 통과.

## 파라미터

| 의미 | SPARQL (사전 바인딩 변수) | Cypher 파라미터 | 비고 |
|---|---|---|---|
| 기준 시점 | `?asOf` (xsd:date) | `$as_of` (DATE) | 항상 값이 있어야 한다. 미지정(None)은 F-11이 오늘 날짜로 치환 |
| 기업 X, Y, Z | `?x`, `?y`, `?z` (엔터티 IRI) | `$x`, `$y`, `$z` (entity_id 문자열) | IRI = `https://w3id.org/kgraph/id/entity/` + entity_id(':'→'-') |
| 관계 ID | `?relationId` (문자열 리터럴) | `$relation_id` | |
| 허브 제외 목록 | (RDF에는 없음) | `$hub_ids` (LIST<STRING>, 기본 `[]`) | `config/hub_nodes.yaml` |

SPARQL 변수는 rdflib `initBindings`로 넘긴다(`validate.py`의 `bind()`). 다른 엔진에서는 질의 앞에 `VALUES`를 넣어도 된다.

## 결과 컬럼 대응

`expected.json`의 `columns`는 SPARQL 변수 이름(camelCase)이다. Cypher 결과는 같은 의미의 snake_case 컬럼을 낸다
(예: `investeeId` ↔ `investee_id`, `yId` ↔ `listed_id`). 경로는 SPARQL에서 `'|'`로 이은 문자열, Cypher에서 리스트(`path_ids`)다.
CQ-04의 `traversed`(예 `"FBBB"`)는 Cypher `edges[].traversed`('FORWARD'/'BACKWARD')의 첫 글자를 이은 것이다.
Cypher는 추가로 `evidence_ids`를 반환한다(SC-06 검사용).

## CQ별 요약

| CQ | 질문 | 결과 단위 | as_of |
|---|---|---|---|
| CQ-01 | X가 직접 출자한 법인, 지분율·주식수·장부가액 | (피출자, 주식종류) 스냅샷 1건 | 예 |
| CQ-02 | X의 최대주주·특수관계인, 보통주 합계 | (주주, 주식종류) + 합계 | 예 |
| CQ-03 | X에 (간접)출자한 상장사, 3홉 | 노드열 | 예 |
| CQ-04 | X–Y 4홉 경로 + 엣지별 근거 | 엣지 수준 경로 | 예 |
| CQ-05 | X 기준 3홉 노출 상장사 + side | (상장사, 노드열, side) | 예 |
| CQ-06 | 관계 ID → 근거 공시 | 근거 | 아니오(ID가 스냅샷 지정) |
| CQ-07 | X 시장·종목코드·KSIC·법인등록번호 | 1행 | 아니오(엔터티 속성 시점 무관, 0.5절) |
| CQ-08 | 비상장 Z의 상장 출자자 | (출자자, 주식종류) | 예 |
| CQ-09 | 같은 KSIC 중분류 상장사 | 상장사 | 아니오 |

규칙의 근거는 `docs/04_ontology_spec.md` 6~7장, 저장 패턴은 `ontology/neo4j_mapping.md` 5장.

## F-28 골든 질의와의 관계

여기 기대 결과는 **가상 예시 데이터** 기준이다(스키마·질의 논리 검증용). F-28의 실데이터 골든 질의(`eval/cq_golden/`)는 별도로 사람이 DART에서 확인해 만든다.
`tests/fixtures/mini_graph/`(F-00)를 만들 때 `examples.ttl`의 구조(시점이 다른 스냅샷, 평행 출처, 처분된 지분, FUZZY 신뢰도)를 그대로 옮기면 이 기대 결과를 Neo4j 단위 테스트에 재사용할 수 있다.
