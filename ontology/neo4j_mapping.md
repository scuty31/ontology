# kgraph 저장 매핑: 논리 코드 ↔ OWL IRI ↔ Neo4j (v0.1.0)

- 소유자: ontology-architect. F-09(적재), F-10(RDF 내보내기), F-11/F-12(질의) 구현은 이 문서를 따른다.
- 스키마 원본: `ontology/kgraph.ttl`. 이 문서와 TTL이 다르면 TTL이 우선이며 architect에게 알린다.
- 접두어: `kg:` = `https://w3id.org/kgraph/ontology/`
- [요청] 표시는 `docs/02_features.md` 0.4절에 아직 없는 필드로, planner/F-00에 추가를 요청한 항목이다(`docs/04_ontology_spec.md` 8장).

## 1. 엔터티

### 1.1 레이블

| 0.4 `EntityKind` | OWL 클래스 | Neo4j 레이블 | 비고 |
|---|---|---|---|
| (공통) | `kg:Entity` | `:Entity` | 모든 엔터티 노드에 붙인다. 유니크 키 `entity_id` |
| `ORG` | `kg:Organization` | `:Entity:Organization` | 미해소(UNR)·해외 법인 포함 |
| `ORG` + market ∈ {KOSPI, KOSDAQ, KONEX} | `kg:ListedCompany` (+ `kg:Organization`) | `:Entity:Organization:Listed` | 적재기가 market으로 결정. 상장 필터는 이 레이블로 한다 |
| `PERSON` | `kg:Person` | `:Entity:Person` | 경로 중간 노드에서 기본 제외 |
| `GROUP` (M2) | `kg:BusinessGroup` | `:Entity:BusinessGroup` | |
| `ANONYMOUS` (M2) | `kg:AnonymousCounterparty` | `:Entity:AnonymousCounterparty` | |
| (설정) | 없음 | `:Hub` (추가 레이블) | `config/hub_nodes.yaml` 노드. 적재 후 별도 단계에서 부여. 질의는 `$hub_ids` 파라미터로도 제외 가능 |

### 1.2 속성

| 0.4 필드 | OWL 속성 | Neo4j 속성 (타입) | 비고 |
|---|---|---|---|
| `entity_id` | `kg:entityId` | `entity_id` (STRING) | 유니크 |
| `kind` | 클래스(rdf:type) | `kind` (STRING) | 레이블과 중복 저장(필터 편의) |
| `name_ko` | `kg:nameKo` | `name_ko` (STRING) | |
| `name_en` | `kg:nameEn` | `name_en` (STRING) | |
| `aliases` | `kg:alias` (다중) | `aliases` (LIST<STRING>) + `search_text` (STRING) | `search_text` = name_ko, name_en, aliases를 공백으로 이은 값(전문검색용, 적재기가 계산) |
| `stock_code` | `kg:stockCode` | `stock_code` (STRING) | 6자리 |
| `market` | `kg:market` → `kgc-mkt:{CODE}` | `market` (STRING) | 코드 그대로 |
| `induty_code` | `kg:industry` → `kgc-ksic:{코드}` | `induty_code` (STRING) | |
| (파생) | `kgc-ksic:{코드} skos:broader kgc-ksic:{앞2자리}` | `ksic_div2` (STRING) | 적재기가 `induty_code[:2]`로 계산. CQ-09 |
| `corp_reg_no` | `kg:corpRegNo` | `corp_reg_no` (STRING) | 하이픈 제거 13자리 |
| `biz_reg_no` | `kg:bizRegNo` | `biz_reg_no` (STRING) | 하이픈 제거 10자리 |
| `is_resolved` | `kg:isResolved` | `is_resolved` (BOOLEAN) | |
| `evidence_ids` | `kg:hasEvidence` | `evidence_ids` (LIST<STRING>) | 엔터티는 0개 허용 |

## 2. 관계 (reified relation ↔ Neo4j relationship)

RDF에서는 관계 1건이 노드(`kg:Relation` 하위 클래스 인스턴스)이고, Neo4j에서는 **relationship 1개**다. 방향은 항상 `(src)-[:TYPE]->(dst)`.
같은 두 노드 사이에 기준일·출처가 다른 relationship이 여러 개 있을 수 있다(스냅샷). 시점 선택은 질의가 한다(5장).

### 2.1 유형

| 0.4 `RelType` | OWL 클래스 | src 속성 / dst 속성 | Neo4j 관계 타입 | 마일스톤 |
|---|---|---|---|---|
| `HOLDS_SHARES` | `kg:ShareholdingRelation` | `kg:shareholder` / `kg:investee` | `HOLDS_SHARES` | M1 |
| `MEMBER_OF_GROUP` | `kg:GroupMembership` | `kg:groupMember` / `kg:group` | `MEMBER_OF_GROUP` | M2 |
| `GUARANTEES` | `kg:GuaranteeRelation` | `kg:guarantor` / `kg:guaranteedParty` | `GUARANTEES` | M2 |
| `CREDIT_ENHANCEMENT` | `kg:CreditEnhancementRelation` | `kg:enhancementProvider` / `kg:enhancementBeneficiary` | `CREDIT_ENHANCEMENT` | M2 |
| `SUPPLIES_TO` | `kg:SupplyRelation` | `kg:supplier` / `kg:customer` | `SUPPLIES_TO` | M2 |

### 2.2 공통 속성

| 0.4 필드 | OWL 속성 | Neo4j 속성 (타입) | 비고 |
|---|---|---|---|
| `relation_id` | `kg:relationId` | `relation_id` (STRING) | 유형별 인덱스(4장). MERGE 키 |
| `src_id` / `dst_id` | 유형별 src/dst 속성 | relationship 끝점 | 속성으로 중복 저장하지 않는다 |
| `basis_date` | `kg:basisDate` | `basis_date` (**DATE**) | 문자열 금지. `date('2025-12-31')` |
| `disclosed_at` | `kg:disclosedAt` | `disclosed_at` (**DATE**) | |
| `valid_to` | `kg:validTo` | `valid_to` (DATE 또는 속성 없음) | 적재기가 계산(6장). null이면 속성을 만들지 않는다 |
| `method` | `kg:method` → `kgc-mth:{CODE}` | `method` (STRING) | |
| `confidence` | `kg:confidence` | `confidence` (FLOAT) | |
| `evidence_ids` | `kg:hasEvidence` (1개 이상) | `evidence_ids` (LIST<STRING>, 비어 있으면 적재 거부) | Evidence 노드는 `evidence_id`로 찾는다 |

### 2.3 `HOLDS_SHARES` 전용 속성

| 0.4 `props` 키 | OWL 속성 | Neo4j 속성 (타입) | DART 원천 필드 |
|---|---|---|---|
| `share_ratio` | `kg:shareRatio` (decimal, %) | `share_ratio` (FLOAT) | `trmend_blce_qota_rt` / `trmend_posesn_stock_qota_rt` |
| `shares` | `kg:shareCount` (integer) | `share_count` (INTEGER) | `trmend_blce_qy` / `trmend_posesn_stock_co` |
| `book_value_krw` | `kg:bookValueKrw` (integer, 원) | `book_value_krw` (INTEGER) | `trmend_blce_acntbk_amount` (단위 정규화 필요, 9장 미확인) |
| `acquisition_purpose` | `kg:acquisitionPurpose` | `acquisition_purpose` (STRING) | `invstmnt_purps` |
| [요청] `share_class` | `kg:shareClass` (COMMON/PREFERRED/OTHER) | `share_class` (STRING) | `stock_knd` (최대주주현황만) |
| [요청] `holder_role` | `kg:holderRole` (LARGEST_SHAREHOLDER/RELATED_PARTY) | `holder_role` (STRING) | 최대주주현황 행에만 |
| [요청] `holder_relation_raw` | `kg:holderRelationRaw` | `holder_relation_raw` (STRING) | `relate` |
| `is_related_party` | 대체됨 | (저장 안 함) | `holder_role = 'RELATED_PARTY'`로 대체 요청 |

주의: 0.4절 `props` 키 `shares`는 Neo4j·RDF에서 `share_count`/`kg:shareCount`로 이름이 바뀐다(다른 수량과 헷갈리지 않게). F-09가 변환한다.

### 2.4 M2+ 관계 속성

`amount_krw`, `currency`, `amount_orig`, `creditor_name`, `start_date`, `end_date`, `enhancement_type`, `sales_ratio`, `product`는 M2 스키마(v0.2)에서 OWL 속성으로 정의한다. 그 전까지 Neo4j 속성 이름은 0.4절 키를 snake_case 그대로 쓴다(날짜는 DATE 타입).

## 3. 근거·이벤트·재무

| 0.4 모델·필드 | OWL | Neo4j | 비고 |
|---|---|---|---|
| `Evidence` | `kg:Evidence` (⊑ `prov:Entity`) | `:Evidence` 노드 | 관계와는 relationship으로 잇지 않고 `evidence_ids` 목록으로 참조 |
| `evidence_id` | `kg:evidenceId` | `evidence_id` (STRING, 유니크) | |
| `source_type` | `kg:sourceType` → `kgc-src:{CODE}` | `source_type` (STRING) | |
| `rcept_no` | `kg:rceptNo` | `rcept_no` (STRING) | 인덱스 |
| `report_name` | `kg:reportName` | `report_name` (STRING) | |
| `rcept_dt` | `kg:rceptDate` | `rcept_dt` (DATE) | |
| `bsns_year` | `kg:bsnsYear` | `bsns_year` (INTEGER) | |
| `api_endpoint` | `kg:apiEndpoint` | `api_endpoint` (STRING) | |
| `doc_locator` | `kg:docLocator` | `doc_locator` (STRING) | |
| `snippet` | `kg:snippet` | `snippet` (STRING, ≤500자) | |
| `url` | `kg:viewerUrl` | `url` (STRING) | |
| [요청] `filer_id` | `kg:filer` | `filer_id` (STRING) | 공시 제출 회사 entity_id. valid_to 계산 범위 키 |
| `Event` (M3) | `kg:Event` (⊑ fibo `Occurrence`) | `:Event` 노드 + `(:Event)-[:EVENT_OF]->(:Entity)` | M3 스키마에서 확정(잠정) |
| `FinancialFact` (M2) | `kg:FinancialFact` | `:FinancialFact` 노드 + `(:FinancialFact)-[:FACT_OF]->(:Entity)` | M2 스키마에서 확정(잠정) |

## 4. 제약·인덱스 (F-09 `ensure_schema`)

Neo4j 5.x 문법. 버전은 integrator가 정한다(권장: 5.26 LTS 이상 또는 2025.x).

```cypher
// 유니크 제약 (노드)
CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (n:Entity) REQUIRE n.entity_id IS UNIQUE;
CREATE CONSTRAINT evidence_id_unique IF NOT EXISTS FOR (n:Evidence) REQUIRE n.evidence_id IS UNIQUE;

// 노드 인덱스
CREATE INDEX entity_stock_code IF NOT EXISTS FOR (n:Entity) ON (n.stock_code);
CREATE INDEX entity_ksic_div2 IF NOT EXISTS FOR (n:Entity) ON (n.ksic_div2);
CREATE INDEX entity_market IF NOT EXISTS FOR (n:Entity) ON (n.market);
CREATE INDEX evidence_rcept_no IF NOT EXISTS FOR (n:Evidence) ON (n.rcept_no);
CREATE INDEX evidence_filer IF NOT EXISTS FOR (n:Evidence) ON (n.filer_id, n.api_endpoint);
CREATE FULLTEXT INDEX entity_name_ft IF NOT EXISTS FOR (n:Entity) ON EACH [n.search_text]
  OPTIONS { indexConfig: { `fulltext.analyzer`: 'cjk' } };

// 관계 인덱스 (유형별) — relation_id 조회(MERGE, CQ-06)와 시점 필터
CREATE INDEX holds_shares_relation_id IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() ON (r.relation_id);
CREATE INDEX holds_shares_disclosed_at IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() ON (r.disclosed_at);
// M2: MEMBER_OF_GROUP, GUARANTEES, CREDIT_ENHANCEMENT, SUPPLIES_TO 에도 relation_id 인덱스 동일하게 추가
```

- 관계 `relation_id` 유일성: 관계 속성 유니크 제약(`REQUIRE r.relation_id IS UNIQUE`)은 Neo4j 5.7+에서 지원되나 에디션별 지원 여부는 **미확인**. 기본은 인덱스 + `MERGE (s)-[r:HOLDS_SHARES {relation_id: $id}]->(t)` 로 멱등을 보장하고, 적재 후 중복 검사 질의로 확인한다.
- `cjk` 분석기 사용 가능 여부는 **미확인**(`CALL db.index.fulltext.listAvailableAnalyzers()`로 확인). 없으면 `standard-no-stop-words` + 부분일치(`CONTAINS`)로 대체.

### 적재 패턴 (멱등)

```cypher
// 엔터티
UNWIND $rows AS row
MERGE (n:Entity {entity_id: row.entity_id})
SET n += row.props            // name_ko, market, ... (날짜 없음)
WITH n, row
CALL apoc.create.addLabels(n, row.labels) YIELD node   // APOC 없으면 kind별로 분기한 질의 4개 사용
RETURN count(*);

// 관계 (HOLDS_SHARES) — 끝점 노드가 없거나 evidence_ids가 비면 적재 전에 Python에서 거부
UNWIND $rows AS row
MATCH (s:Entity {entity_id: row.src_id}), (t:Entity {entity_id: row.dst_id})
MERGE (s)-[r:HOLDS_SHARES {relation_id: row.relation_id}]->(t)
SET r += row.props,
    r.basis_date = date(row.basis_date), r.disclosed_at = date(row.disclosed_at),
    r.method = row.method, r.confidence = row.confidence, r.evidence_ids = row.evidence_ids;
```

APOC 사용 여부는 integrator 결정. 사용하지 않으면 레이블은 `kind`별 질의로 붙인다(`SET n:Organization` 등).

## 5. as_of 질의 패턴 (0.5절 구현)

### 5.1 가시성

```cypher
// $as_of 는 항상 DATE. 애플리케이션(F-11)이 None을 오늘 날짜(date())로 바꿔 넘긴다.
WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)
```

경로 질의에서는 모든 관계에 같은 조건을 건다:

```cypher
MATCH p = (a)-[:HOLDS_SHARES*1..3]-(b)
WHERE all(r IN relationships(p) WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of))
```

성능(SC-05)이 부족하면 Neo4j 5.9+ 수량 경로 패턴(QPP)으로 바꿔 확장 중 가지치기를 강제한다(미실행, 실측 후 결정):

```cypher
MATCH p = (a) (()-[r:HOLDS_SHARES WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)]-()){1,3} (b)
```

### 5.2 스냅샷 선택 (단건 조회 CQ-01/02/08)

같은 `(rel_type, src, dst, share_class 또는 'UNSPECIFIED')` 그룹에서 보이는 것 중
`basis_date DESC → disclosed_at DESC → confidence DESC → relation_id ASC` 첫 건 1개.

```cypher
WITH z, coalesce(r.share_class, 'UNSPECIFIED') AS share_class, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC
WITH z, share_class, collect(r)[0] AS r
```

### 5.3 경로 질의의 평행 관계

같은 노드 쌍에 보이는 관계가 여러 개(출처가 다른 같은 사실, 예: A의 타법인출자현황과 B의 최대주주현황)면 Cypher는 엣지 조합마다 경로를 따로 낸다.
- 노드열만 필요한 질의(CQ-03, CQ-05)는 `DISTINCT` 노드열로 줄인다.
- 근거가 필요한 질의(CQ-04)는 엣지 수준 경로를 모두 받고, F-12가 노드열별로 5.2 규칙(+ confidence 곱 최대)으로 대표 경로 1개를 고른 뒤 나머지 관계의 evidence_ids는 대표 엣지의 보조 근거로 붙일 수 있다.

### 5.4 공통 경로 조건

- 중간 노드에서 개인 제외: `all(n IN nodes(p)[1..-1] WHERE NOT n:Person)`
- 허브 제외: `AND NOT n.entity_id IN $hub_ids` (또는 `NOT n:Hub`)
- 노드 중복 금지(순환 제외): `all(i IN range(0, length(p)-1) WHERE NOT nodes(p)[i] IN nodes(p)[i+1..])`
- `max_hops` 상한 6은 질의 문자열 생성 전에 Python에서 검사(가변 길이 상한은 파라미터로 받을 수 없어 문자열에 박는다 — 정수 검증 후 삽입).

## 6. valid_to 계산 규칙 (적재기 F-09)

0.5절의 가시성은 `valid_to`에 의존하지만 0.4/0.5절은 누가 `valid_to`를 채우는지 정하지 않는다. 정형 API 관계에 대해 다음 규칙을 제안·적용한다(`docs/04_ontology_spec.md` 6.4, 변경 요청 CR-03).

- 범위 키: `(filer_id, api_endpoint, rel_type)` — 같은 회사가 같은 API로 낸 정기보고서의 연속 스냅샷.
- 관계 r의 근거 보고서 다음으로, 같은 범위 키에서 `basis_date`가 더 늦고 **데이터가 1행 이상 있는**(status 000) 보고서 N이 적재되어 있으면 `r.valid_to = N.rcept_dt`.
  - N에 같은 (src, dst, share_class) 행이 다시 있으면 새 스냅샷이 대체하고, 없으면 처분·해소된 것으로 본다. 두 경우 모두 같은 규칙.
  - N이 013(데이터 없음)이면 닫지 않는다(미제출과 0건을 구분할 수 없음).
- 적재 연도 사이의 빈 연도(M1: FY2022와 최신만 적재)는 "알려진 다음 보고서"까지 열려 있는 것으로 본다. 한계로 문서화.
- LLM·규칙 관계의 `valid_to`는 M2에서 정한다(기본: 같은 규칙, 범위 키 = (filer_id, doc 섹션 유형, rel_type)).

## 7. RDF 내보내기 규칙 (F-10)

| 대상 | IRI |
|---|---|
| 엔터티 | `https://w3id.org/kgraph/id/entity/` + `entity_id`에서 `:`를 `-`로 바꾼 값 (예: `UNR:9a1b...` → `.../entity/UNR-9a1b...`) |
| 관계 | `https://w3id.org/kgraph/id/relation/` + `relation_id`에서 `rel:` 제거 |
| 근거 | `https://w3id.org/kgraph/id/evidence/` + `evidence_id`에서 `ev:` 제거 |
| 이벤트 / 재무 | `.../id/event/`, `.../id/financial-fact/` + ID (M2/M3에서 ID 형식 확정) |
| 코드 | `https://w3id.org/kgraph/code/{market|method|source-type|ksic}/{CODE}` |

- 원래 ID 문자열은 항상 리터럴(`kg:entityId`, `kg:relationId`, `kg:evidenceId`)로 함께 내보낸다(IRI 역변환에 의존하지 않음).
- 타입은 모두 명시한다: 상장사는 `kg:Organization`과 `kg:ListedCompany` 둘 다. (추론 없이 SPARQL이 동작하도록)
- 유형별 src/dst 속성만 쓰고 범용 `kg:hasSource`/`kg:hasTarget`은 쓰지 않는다(SHACL이 막음). 범용 질의는 `?p rdfs:subPropertyOf kg:hasSource`로 한다(CQ-06).
- 날짜는 `xsd:date`, 지분율·신뢰도는 `xsd:decimal`, 주식수·장부가액·사업연도는 `xsd:integer`.
- KSIC: 데이터에 나온 코드마다 `kgc-ksic:{코드}`(skos:Concept + fibo IndustrySectorClassifier, skos:notation) 와 2자리 중분류 개념을 만들고 `skos:broader`로 직접 잇는다.
- `as_of` 인자를 주면 그 시점에 보이는 관계만 내보낸다(0.5절 가시성). 생략하면 전체 스냅샷을 `validTo` 포함해 내보낸다.
- 검증: **내보낸 데이터와 `ontology/kgraph.ttl`을 한 그래프로 합친 뒤** `pyshacl`로 `shapes.ttl` 검증(inference 없음), 위반 0건.
  pyshacl의 `ont_graph`(CLI `-e`)는 `inference="none"`이면 데이터에 섞이지 않아(0.40.2 확인) 코드 개념·클래스 계층을 쓰는 제약이 조용히 통과한다. 반드시 직접 합친다(`ontology/tools/validate.py`의 `run_shacl` 참고).
- CQ SPARQL도 데이터 + `kgraph.ttl`을 합친 그래프에서 실행한다(CQ-06이 `kg:logicalCode`, `rdfs:subPropertyOf`를 씀).
- rdflib로 경로 질의를 직접 만들 때: UNION 분기 안에 BIND/UNION/OPTIONAL을 중간에 넣지 말 것(조인이 바인딩 없이 평가되어 4홉에서 수 분 이상 걸림). `cq_queries/CQ-04.rq` 구조를 따른다.
