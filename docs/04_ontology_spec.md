# 04. 온톨로지 명세 (kgraph ontology)

- 스키마 버전: **v0.2.2** (2026-12-27, ontology-architect, T-118 원문 규칙 추출의 출처 기록 — 17장) / v0.2.1 (2026-12-09, ontology-architect, LLM 관계 ID 판별자 — 16.15, D-254; 보완 1 2026-12-23 T-98 관계 confidence와 미해소 끝점 — 16.16, 스키마 파일 변경 없음) / v0.2.0 (2026-12-06, M2 스키마 CQ-10~17 — 16장, 확정 초안) / v0.1.3 (2026-12-03, T-35 U-04 확정·실데이터 피드백 — 15장) / v0.1.2 (2026-12-02, T-20·T-18 후속 — 14장, 부록 A.2·B.2) / v0.1.1 (2026-12-02, T-17) — v0.1.0(2026-12-01, M1 범위 CQ-01~09 + M2~M4 확장 지점 골격) + 실데이터 표본 기반 결정(13장, 부록 A·B)
- 스키마 소유자: ontology-architect. 프로그래머는 `ontology/` 파일을 직접 고치지 않는다. 변경이 필요하면 `docs/decisions.md`에 요청을 남기고 architect를 호출한다.
- 입력: `docs/01_prd.md` 7장(CQ), 9장 Q11 / `docs/02_features.md` 0.4·0.5절, F-03·F-08~F-12 / `docs/decisions.md` D-17~D-19

## 0. 산출물

| 파일 | 내용 |
|---|---|
| `ontology/kgraph.ttl` | OWL 스키마(TBox) + 코드 체계(SKOS). 스키마 원본 |
| `ontology/shapes.ttl` | SHACL 제약(근거 1개 이상, 지분율 0~100, 날짜 필수 등) |
| `ontology/examples.ttl` | 가상 기업 예시 인스턴스(모든 클래스·관계 1개 이상, as_of 검증용 시점 다른 스냅샷 포함) |
| `ontology/examples_m2.ttl` | (v0.2.0) M2 추가 예시 — 보증·신용보강·거래·소속·재무·추출 활동. `examples.ttl`과 합쳐 쓴다(같은 IRI에 트리플 추가) |
| `ontology/examples_rule.ttl` | (v0.2.2) 원문 규칙 추출 예시 — 경로 A·B, 겹친 관계. 위 두 파일과 합쳐 쓴다(17.9) |
| `ontology/neo4j_mapping.md` | 논리 코드 ↔ OWL IRI ↔ Neo4j 레이블/관계 타입/속성 매핑, 제약·인덱스, as_of 질의 패턴, valid_to 규칙, RDF 내보내기 규칙 |
| `ontology/cq_queries/CQ-NN.{cypher,rq,expected.json}` | CQ-01~09(Cypher 픽스처 실행 검증 완료, 9장), CQ-10~17(v0.2.0, Cypher 미실행 초안). SPARQL(RDF 검증용, 실행 검증), 기대 결과 |
| `ontology/cq_queries/rule_extraction/CQ-15.*` | (v0.2.2) CQ-15에 규칙 버전 열을 더한 질의와 기대 결과(17.9). Cypher 미실행 |
| `ontology/tools/validate.py` | 검증 스크립트(파싱, 어휘 폐쇄성, SHACL 양성·음성, CQ SPARQL 기대 결과 비교) |

실행: 프로젝트 루트에서 `.venv/Scripts/python ontology/tools/validate.py` (Python 3.11, rdflib 7.6.0, pyshacl 0.40.2)

## 1. 저장 구조와 온톨로지의 역할 (D-17 전제)

- **Neo4j**: 인스턴스 저장과 경로 탐색. 레이블·관계 타입·속성 이름은 `neo4j_mapping.md`가 정한다. Neo4j에는 IRI를 저장하지 않는다.
- **OWL/TTL**: 개념·관계의 의미와 FIBO 정렬의 원본. 기능 간 논리 코드(`HOLDS_SHARES` 등)는 `kg:logicalCode` 주석으로 클래스에 연결된다.
- **RDF 내보내기 + SHACL**(F-10, M2): Neo4j/JSONL → `kgraph.ttl` 어휘로 변환 → `shapes.ttl` 검증 → CQ SPARQL로 Neo4j 결과와 대조.
- 따라서 CQ의 주 질의 언어는 **Cypher**이고, SPARQL은 RDF 내보내기본 검증용이다(PRD Q1 합의 사항). M1에서는 Neo4j가 아직 없으므로 SPARQL을 예시 데이터에서 실제 실행해 스키마·질의 논리를 검증했다.

## 2. 네임스페이스 결정 (PRD Q11)

| 용도 | IRI | 접두어 |
|---|---|---|
| 온톨로지(TBox) | `https://w3id.org/kgraph/ontology/` | `kg:` |
| 버전 IRI | `https://w3id.org/kgraph/ontology/0.2.0/` (이전 `0.1.3/`, `owl:priorVersion`) | |
| 코드 체계 | `https://w3id.org/kgraph/code/{market,method,source-type,ksic,account}/` (account는 v0.2.0) | `kgc-mkt:`, `kgc-acct:` 등 |
| 인스턴스(ABox) | `https://w3id.org/kgraph/id/{entity,relation,evidence,event,financial-fact,extraction}/` (extraction은 v0.2.0) | `kgd-e:`, `kgd-x:` 등 |
| SHACL 도형 | `https://w3id.org/kgraph/shapes/` | `kgs:` |

결정 이유
- 프로젝트 소유 도메인이 없으므로 영구 식별자 리다이렉트 서비스 w3id.org를 쓴다. 나중에 실제 문서 위치가 생겨도 IRI를 바꾸지 않고 리다이렉트만 등록하면 된다.
- 2026-12-01 확인 시 `https://w3id.org/kgraph/`는 미등록(HTTP 404). **등록은 아직 하지 않았다**(perma-id/w3id.org 저장소에 PR 필요, 사용자 결정 사항). IRI는 등록 없이도 식별자로 동작한다.
- 바꿀 경우 비용: Neo4j에는 IRI가 없으므로 `ontology/` 파일과 F-10 내보내기 설정만 바뀐다. F-10이 시작되는 M2 전까지 확정하면 된다.
- 경로형(슬래시) IRI를 쓴다: FIBO·OMG Commons와 같은 관례이고, 내보낸 인스턴스 IRI도 같은 규칙으로 만든다.

## 3. 표준 어휘 재사용 결정

### 3.1 FIBO

- **버전 고정: EDM Council FIBO `master_2026Q3`** (GitHub 릴리스 2026-10-20 게시, 2026-12-01 기준 최신). 원본 RDF를 내려받아 rdflib로 파싱해 아래 IRI가 실제로 정의되어 있음을 확인했다.
- **imports 하지 않는다**: FIBO 전체 import 폐쇄(OMG Commons 포함)는 수백 개 모듈이라 적재·SHACL·SPARQL 비용이 크고 M1 CQ에 쓰이지 않는다. `kgraph.ttl`은 FIBO IRI를 참조만 하고(`rdfs:subClassOf`/`rdfs:subPropertyOf`/`skos:*Match`), 정렬을 추론으로 확인하고 싶을 때만 FIBO 2026Q3 모듈을 함께 로드한다.
- **정렬 강도 규칙**: 의미가 일치하면 `rdfs:subClassOf`/`rdfs:subPropertyOf`(추론에 영향), 비슷하지만 정의가 다르면 `skos:closeMatch`, 관련만 있으면 `skos:relatedMatch`(둘 다 주석 수준, 추론 영향 없음).

| 모듈 (접두어) | 사용한 용어 (확인한 IRI) | 우리 용어 | 방식 | 이유 |
|---|---|---|---|---|
| BE/OwnershipAndControl/OwnershipParties (`fibo-be-oac-opty`) | `EntityOwnership`, `hasOwningEntity`, `hasOwnedEntity` | `kg:ShareholdingRelation`, `kg:shareholder`, `kg:investee` | **확장**(하위 클래스/하위 속성) | FIBO의 "소유 상황(Situation)" n-ary 패턴이 우리 reified 지분 관계와 같은 구조. 지분율·기준일·근거는 FIBO에 없어 우리 속성으로 추가 |
| BE/OwnershipAndControl/CorporateOwnership (`fibo-be-oac-cown`) | `Shareholding`, `consistsOfNumberOfUnits` | `kg:ShareholdingRelation`, `kg:shareCount` | closeMatch | FIBO `Shareholding`은 금융자산(FinancialAsset)이지 관계가 아님 → 하위 클래스로 두면 의미가 틀어짐 |
| BE/OwnershipAndControl/CorporateControl (`fibo-be-oac-cctl`) | `Subsidiary`, `hasSubsidiary`, `isParentCompanyOf` (확인만) | 사용 안 함 | 미사용 | 50% 이상·통제 판정이 필요한데 M1 CQ는 지분율만 묻는다. M2+ 계열·지배 판단 시 재검토 |
| BE/LegalEntities/CorporateBodies (`fibo-be-le-cb`) | `PubliclyHeldCompany`, `RegistrationIdentifier` | `kg:ListedCompany`, `kg:corpRegNo` | 확장 / closeMatch | 상장사 = "주식이 공개 거래·보유되는 회사" 정의와 일치. 법인등록번호는 FIBO가 식별자를 객체로 모델링하지만 M1은 리터럴로 단순화 |
| FND/AgentsAndPeople/People (`fibo-fnd-aap-ppl`) | `Person` | `kg:Person` | 확장 | 자연인 주주 |
| FND/Organizations/FormalOrganizations (`fibo-fnd-org-fm`) | `Group` | `kg:BusinessGroup` (M2) | 확장 | 기업집단은 법인이 아닌 "함께 다뤄지는 행위자 집합" |
| FND/Arrangements/ClassificationSchemes (`fibo-fnd-arr-cls`) | `IndustrySectorClassifier`, `IndustrySectorClassificationScheme` | KSIC 개념·`kg:KsicScheme` | 재사용(타입) | KSIC를 FIBO 업종 분류자로 타입 |
| FND/Arrangements/Reporting (`fibo-fnd-arr-rep`) | `Report` | `kg:Evidence` | relatedMatch | 근거는 보고서 자체가 아니라 보고서 안의 위치 포인터. 보고서 노드(`kg:Filing` ⊑ `Report`)는 M4 |
| FND/DatesAndTimes/Occurrences (`fibo-fnd-dt-oc`) | `Occurrence` | `kg:Event` (M3) | 확장 | |
| FBC/DebtAndEquities/Guaranty (`fibo-fbc-dae-gty`) | `Guaranty`, `hasGuarantor` | `kg:GuaranteeRelation`, `kg:guarantor` (M2) | closeMatch | FIBO `Guaranty`는 약정(Commitment) 자체. 우리 클래스는 공시 스냅샷 기록. **v0.2.0 재검토 결과 closeMatch 유지**(16.10) |
| FND/ProductsAndServices/ProductsAndServices (`fibo-fnd-pas-pas`) (v0.2.0) | `Sale`, `Supplier`, `Customer`, `sellsTo` | `kg:SupplyRelation`, `kg:supplier`, `kg:customer` | relatedMatch | 역할·거래 1건은 있으나 "연간 공급 관계 + 비중" 클래스 없음(16.10) |
| FND/Accounting/CurrencyAmount (`fibo-fnd-acc-cur`) (v0.2.0) | `MonetaryAmount`, `hasAmount`, `hasCurrency` | `kg:amountOriginal`, `kg:currency` | relatedMatch | FIBO는 금액을 객체로, 우리는 리터럴(16.10) |
| BE/OwnershipAndControl/CorporateControl (`fibo-be-oac-cctl`) (v0.2.0) | `DomesticUltimateParent` | `kg:controllingPersonName` | relatedMatch | 공정위 동일인은 개인일 수 있는 규제 개념(16.5) |
| FBC/DebtAndEquities/CreditEvents (`fibo-fbc-dae-cre`) | `CreditEvent` | `kg:Event` (M3) | relatedMatch | M3에서 이벤트 유형별 closeMatch(예: 부도 ↔ `DefaultEvent`, 회생 신청 ↔ `FilingForBankruptcy`) 정의 |
| OMG Commons Organizations (`cmns-org`) | `Organization`, `Membership` | `kg:Organization`, `kg:GroupMembership` | 확장 | FIBO 2026Q3에서 `LegalEntity`, `LegalPerson`, `Organization`은 OMG Commons로 이동해 있음 |
| OMG Commons PartiesAndSituations (`cmns-pts`) | `Party` | `kg:AnonymousCounterparty` (M2) | 확장 | |

`kg:Organization`을 `cmns-org:LegalEntity`가 아닌 `cmns-org:Organization` 아래에 둔 이유: 타법인출자현황의 상대방 이름 중 미해소(UNR) 항목에는 펀드·조합처럼 법인격이 없는 것이 섞일 수 있다. 상장사(`kg:ListedCompany`)는 `PubliclyHeldCompany` → `Corporation` → `LegalEntity`로 법인임이 보장된다.

주의(정렬의 부작용): `fibo-be-oac-opty:hasOwningEntity`의 range가 `cmns-org:LegalPerson`이므로 FIBO와 함께 추론하면 모든 주주(개인 포함)가 `LegalPerson`으로 분류된다. FIBO 정의상 LegalPerson은 자연인을 포함하므로 허용한다.

### 3.2 그 밖의 어휘

| 어휘 | 결정 | 이유 |
|---|---|---|
| PROV-O | **재사용**: `kg:Evidence`, `kg:Relation`, `kg:Event`, `kg:FinancialFact` ⊑ `prov:Entity`, `kg:hasEvidence` ⊑ `prov:wasDerivedFrom` | 근거 추적(CQ-06)이 곧 출처(provenance). v0.2.0: `kg:ExtractionActivity` ⊑ `prov:Activity`, `kg:extractedBy` ⊑ `prov:wasGeneratedBy`(16.2) |
| SKOS | **재사용**: 시장구분·획득 방식·출처 유형·KSIC를 `skos:Concept`로, 정렬 주석에 `skos:closeMatch/relatedMatch`, 정의에 `skos:definition` | 코드 목록 표준. KSIC 계층은 `skos:broader` |
| Dublin Core Terms | 재사용(온톨로지 메타데이터만) | 제목·작성일 |
| schema.org, FOAF | **미사용** | FIBO/Commons가 같은 개념(조직·개인)을 이미 제공. 금융기관 데이터 결합(PRD P4)이 목적이라 FIBO 정렬을 우선. 중복 정렬은 유지 비용만 늘림 |
| LEI(GLEIF) | 미사용 | 국내 공시 데이터에 LEI가 없음. 필요 시 식별자 속성 추가로 확장 |

### 3.3 신규 정의(FIBO에 대응 없음 또는 의도적으로 따로 둔 것)

- `kg:Relation`과 공통 속성 `basisDate`, `disclosedAt`, `validTo`, `method`, `confidence`: FIBO에는 "어느 공시가 어느 기준일에 주장했는가"를 표현하는 스냅샷·신뢰도 개념이 없다. point-in-time 질의(D-05, CQ-20)와 LLM 추출 신뢰도(CQ-15)에 필수.
- `kg:AnonymousCounterparty`: "익명으로 공시된 상대방"은 FIBO에 없음(D-14).
- `kg:CreditEnhancementRelation`(PF 신용보강: 채무인수·자금보충·책임준공): 한국 PF 관행 특화. FIBO 2026Q3 Guaranty 모듈에 대응 개념 없음(확인한 범위 내).
- `kg:SupplyRelation`: FIBO FND/ProductsAndServices에 역할(`Supplier`·`Customer`)과 거래(`Sale`)는 있으나 연간 공급 관계 n-ary 클래스는 없음(v0.2.0 확인, relatedMatch만, 16.10).
- `kg:ExtractionActivity`(v0.2.0): PROV-O `prov:Activity` 하위. FIBO에 대응 없음.
- 재무 계정 체계 `kg:AccountScheme`(v0.2.0): FIBO 계정 클래스가 deprecated라 자체 SKOS 6개.
- 식별자(종목코드·법인등록번호·사업자등록번호): FIBO/Commons는 식별자를 객체(`cmns-id:Identifier` + 발급 체계)로 모델링하지만, M1은 리터럴 속성으로 단순화. 이유: 질의 단순성과 Neo4j 속성과의 1:1 대응. M2 F-10에서 필요하면 내보내기 시 FIBO 식별자 패턴을 추가로 생성할 수 있음(스키마 변경 없이).

## 4. 개념 정의

### 4.1 클래스

| 클래스 | 정의 | 논리 코드 | Neo4j | 상위(정렬) | 도입 |
|---|---|---|---|---|---|
| `kg:Entity` | 관계의 끝점이 되는 주체 | - | `:Entity` | - | M1 |
| `kg:Organization` | 법인 또는 법인명으로 등장하는 조직(미해소·해외 포함) | `ORG` | `:Organization` | `cmns-org:Organization` | M1 |
| `kg:ListedCompany` | KOSPI·KOSDAQ·KONEX 상장 법인 | (`ORG`+market) | `:Listed` | `fibo-be-le-cb:PubliclyHeldCompany` | M1 |
| `kg:Person` | 자연인 주주 | `PERSON` | `:Person` | `fibo-fnd-aap-ppl:Person` | M1 |
| `kg:BusinessGroup` | 기업집단(공정위 지정 + 사업보고서에만 나오는 비지정 집단, v0.2.0 확장) | `GROUP` | `:BusinessGroup` | `fibo-fnd-org-fm:Group` | M2 |
| `kg:AnonymousCounterparty` | "A사" 등 익명 거래처(보고 회사별 고유) | `ANONYMOUS` | `:AnonymousCounterparty` | `cmns-pts:Party` | M2 |
| `kg:Evidence` | 공시 1건 안의 근거 위치(API 응답 또는 문서 위치 + 발췌) | `Evidence` | `:Evidence` | `prov:Entity` | M1 |
| `kg:Relation` | 특정 근거가 특정 기준일에 대해 주장한 관계 1건(추상) | `Relation` | relationship | `prov:Entity` | M1 |
| `kg:ShareholdingRelation` | 지분 보유 | `HOLDS_SHARES` | `HOLDS_SHARES` | `fibo-be-oac-opty:EntityOwnership` | M1 |
| `kg:GroupMembership` | 기업집단 소속 | `MEMBER_OF_GROUP` | `MEMBER_OF_GROUP` | `cmns-org:Membership` | M2 |
| `kg:GuaranteeRelation` | 채무보증 | `GUARANTEES` | `GUARANTEES` | (closeMatch `Guaranty`) | M2 |
| `kg:CreditEnhancementRelation` | PF 신용보강 | `CREDIT_ENHANCEMENT` | `CREDIT_ENHANCEMENT` | - | M2 |
| `kg:SupplyRelation` | 재화·용역 공급(dst = 매출처) | `SUPPLIES_TO` | `SUPPLIES_TO` | - | M2 |
| `kg:Event` | 공시된 기업 이벤트 | `Event` | `:Event` | `fibo-fnd-dt-oc:Occurrence` | M3 |
| `kg:FinancialFact` | 회사·연도·계정·재무제표 구분별 당기 재무 수치 | `FinancialFact` | `:FinancialFact` | `prov:Entity` | M2 |
| `kg:ExtractionActivity` | 원문 추출 설정(모델·프롬프트·규칙·후처리 버전 중 쓴 것) 1개 | `ExtractionActivity` | `:ExtractionActivity` | `prov:Activity` | M2 (v0.2.0) |

`kg:Organization`, `kg:Person`, `kg:BusinessGroup`, `kg:AnonymousCounterparty`는 서로 배타(`owl:AllDisjointClasses`).

### 4.2 주요 속성

속성 전체 목록·타입·Neo4j 이름은 `neo4j_mapping.md` 1.2, 2.2, 2.3, 3장. 의미가 까다로운 것만 적는다.

| 속성 | 의미 |
|---|---|
| `kg:basisDate` | 근거 공시가 관계를 보고한 기준일(사업보고서 `stlm_dt`, 예 2025-12-31) |
| `kg:disclosedAt` | 관계를 처음 알 수 있게 된 날 = 근거 공시 접수일(접수번호 앞 8자리). as_of 필터 기준 |
| `kg:validTo` | 이 스냅샷이 보이지 않게 되는 날(배타). 적재기가 6.4 규칙으로 계산. 없으면 열린 구간 |
| `kg:method` | STRUCTURED_API / LLM / RULE. 끝점 이름과 값을 무엇이 읽거나 계산했는지. RULE은 원문 규칙 추출과 파생·가설 두 가지이며 근거 출처로 나눈다(17.2, 17.7) |
| `kg:confidence` | 0~1. 정형 API도 엔터티 해소가 FUZZY면 1 미만 가능. 미해소(`UNR:`)·`PER:`·`ANO:` 끝점은 확신도를 낮추지 않는다 — 미해소는 엔터티 `isResolved`로 표시(16.16, T-98). 원문 규칙의 확신도는 경로마다 정해 둔 값(17.8) |
| `kg:shareRatio` | 기말 지분율, % (0~100) |
| `kg:shareClass` | COMMON / PREFERRED / OTHER. 최대주주현황에서 채움(규칙 부록 A). 타법인출자현황 행은 피출자명에 종류 표기가 있을 때만 채우고(v0.1.2, D-75) 없으면 비어 있어 질의에서 'UNSPECIFIED'로 묶음 |
| `kg:holderRole` | 최대주주현황 행에서만: LARGEST_SHAREHOLDER(최대주주 본인) / RELATED_PARTY(특수관계인). 규칙 부록 B. 보고서당 LARGEST가 여러 명일 수 있음 |
| `kg:bookValueKrw` | 기말 장부가액, 원 단위(공시값 그대로, U-07 확정). 음수 공시값 보존 |
| `kg:sourceRowCount` | (v0.1.1) 같은 relation_id 입력을 가진 원천 행을 합친 관계의 행 수(≥2). 1행 관계에는 없음(13.4) |
| `kg:filer` | 근거 공시 제출 회사. 관계 시점 종료 계산의 범위 키 |
| `kg:hasSource` / `kg:hasTarget` | 0.4절 src/dst에 대응하는 추상 속성. 데이터에는 유형별 하위 속성만 쓰고(SHACL이 강제), 범용 질의는 `rdfs:subPropertyOf`로 찾는다 |

## 5. 명명 규칙

| 대상 | 규칙 | 예 |
|---|---|---|
| OWL 클래스 | UpperCamelCase 영문 단수 | `kg:ShareholdingRelation` |
| OWL 속성 | lowerCamelCase. 객체 속성은 역할 명사(`shareholder`) 또는 `has`+명사, 불리언은 `is`+형용사 | `kg:basisDate`, `kg:isResolved` |
| SKOS 코드 IRI | `.../code/{체계}/{0.4절 코드 그대로}`, `skos:notation`에 같은 코드 | `kgc-mkt:KOSPI` |
| Neo4j 레이블 | UpperCamelCase, OWL 클래스 로컬명과 같게(상장사만 `:Listed`로 줄임) | `:Organization`, `:Listed` |
| Neo4j 관계 타입 | 0.4절 RelType 그대로(UPPER_SNAKE) | `HOLDS_SHARES` |
| Neo4j 속성 | 0.4절 필드명 그대로 snake_case (`shares`→`share_count`만 예외) | `basis_date` |
| 라벨 | 모든 클래스·속성에 `rdfs:label`(@en, @ko), 정의는 `skos:definition`(@ko) | |
| 마일스톤 | 모든 kg: 용어에 `kg:milestone` 주석 | `"M1"` |

## 6. 설계 결정과 이유

### 6.1 관계는 reified(n-ary) 클래스로 표현

관계마다 지분율·기준일·공시일·method·confidence·근거가 붙고, 같은 두 회사 사이에 연도·출처별 스냅샷이 여러 개 존재한다. RDF 직접 트리플(`A kg:holdsSharesOf B`)로는 이 속성을 달 수 없고, RDF-star는 도구 지원이 고르지 않다. FIBO 자체도 소유를 `EntityOwnership`(Situation) n-ary 패턴으로 표현하므로 정렬도 자연스럽다. Neo4j에서는 relationship + 속성이 같은 구조를 그대로 담는다.

### 6.2 근거는 별도 노드, 관계는 `evidence_ids` 목록으로 참조

Neo4j relationship은 노드를 가리킬 수 없으므로 (a) 관계를 중간 노드로 승격하거나 (b) ID 목록으로 참조해야 한다. (a)는 모든 경로 탐색 홉 수를 두 배로 만들어 SC-05(3홉 p95 2초)를 위협한다. (b)를 택하고 `Evidence.evidence_id` 유니크 제약으로 조회를 빠르게 한다. RDF에서는 `kg:hasEvidence` 객체 속성으로 정상 연결된다.
API 근거는 (보고서, API) 단위로 1개(0.4절 ID 해시에 doc_locator·snippet이 비어 있으므로 자연히 그렇게 된다) → 같은 보고서의 출자 행 수십 개가 근거 1개를 공유한다.

### 6.3 시점 의미: 스냅샷 + 가시성 + 스냅샷 선택

- 가시성(0.5절 그대로): `disclosedAt <= as_of < validTo(없으면 무한)`.
- 스냅샷 선택 키를 0.5절 `(rel_type, src, dst)`에서 **`(rel_type, src, dst, share_class)`**로 확장: 최대주주현황은 같은 주주의 보통주·우선주를 별도 행으로 준다. 합치면 지분율 의미가 섞이고, 하나를 고르면 정보를 잃는다.
- 동률 처리에 마지막 기준 `relation_id` 오름차순을 추가(결정론, 0.3-5).
- v0.1.2: 키에 **출처 구분**(`holder_role` 유무 = 최대주주현황 행인지)을 추가 → `(rel_type, src, dst, share_class, 출처 구분)`. 타법인출자현황 행에도 이름 유래 share_class가 생겨 아래 평행 출처가 한 그룹으로 섞이는 것을 막는다(14.2, CR-11).
- 타법인출자현황(주식 종류 없음)과 상대 회사 최대주주현황(보통주)이 같은 사실을 각각 보고하면 2행이 된다(CQ-01 예시 케이스 3). 출처가 다른 두 주장을 숨기지 않고 보여주는 것이 근거 원칙에 맞다. 하나로 합쳐 보여줄지는 F-11/UI 표현 문제로 남긴다.

### 6.4 `validTo`는 적재기가 "다음 정기보고서"로 계산 (변경 요청 CR-03)

0.5절은 `valid_to`를 쓰지만 누가 채우는지 정의가 없다. 채우지 않으면 FY2022에만 있고 이후 처분된 출자가 최신 as_of에도 계속 보여 결과가 틀린다(예시: 나래화학→바다에너지). 규칙: 같은 (제출인, API, 관계 유형)의 다음 기준일 보고서(데이터 1행 이상)가 적재되어 있으면 그 접수일을 `validTo`로 한다. 공시 시점 기준이라 백테스트 누수가 없다(그 보고서 접수 전 as_of에는 여전히 보임). 상세는 `neo4j_mapping.md` 6장.

v0.1.3 (T-35, 15장): "다음 보고서"는 (기준일, 접수번호) 순서로 바로 다음 보고서다 — **같은 기준일의 더 늦은 접수본(정정본 등)도 다음 보고서**(U-04 확정). 그 접수일이 이 관계의 `disclosedAt`보다 이르면 `disclosedAt`으로 올린다(공시 순간 이미 대체된 스냅샷 = 빈 구간). SHACL은 `disclosedAt <= validTo`로 완화.

### 6.5 상장 여부는 클래스(`kg:ListedCompany`, Neo4j `:Listed`) + 시장 코드 둘 다

CQ-03/05/08/09가 모두 "상장사"로 거른다. 레이블 필터는 Neo4j에서 가장 싸고, OWL에서는 FIBO `PubliclyHeldCompany` 정렬을 보여준다. 둘의 일관성은 SHACL SPARQL 제약이 강제한다.

### 6.6 코드값: 여러 기능의 필터 축은 SKOS, 관계 1종 전용 작은 열거는 문자열 + `sh:in`

시장구분·획득 방식·출처 유형·KSIC는 SKOS 개념(외부 표준 정렬, 다국어 라벨). `shareClass`, `holderRole`은 지분 관계 전용이라 문자열로 두고 SHACL `sh:in`으로 제한(과설계 방지).

### 6.7 KSIC는 2단계(코드 → 중분류)만

CQ-09는 중분류(2자리)만 묻는다. 데이터에 나온 코드만 개념으로 만들고 2자리 개념에 `skos:broader`로 직접 잇는다. 전체 KSIC 계층 적재는 하지 않는다(과설계 방지). Neo4j에서는 `ksic_div2` 속성 + 인덱스.

### 6.8 FIBO는 참조만, imports 안 함 (3.1)

### 6.9 클래스 이름 `kg:Entity`

`prov:Entity`와 로컬명이 같지만 0.4절 `Entity` 모델·Neo4j `:Entity` 레이블과 맞추는 쪽이 프로그래머 혼동이 적다. IRI가 달라 충돌은 없다.

## 7. CQ 대응과 질의 규칙

| CQ | 질의 요지 | as_of | 결과 단위 | Cypher | SPARQL |
|---|---|---|---|---|---|
| CQ-01 | X → 피출자(정방향 1홉), 스냅샷 선택 | 예 | (피출자, 주식종류) | 미실행 | 실행 |
| CQ-02 | 최대주주현황 행(holderRole 있음) → X, 보통주 합계 | 예 | (주주, 주식종류) + 합계 | 미실행 | 실행 |
| CQ-03 | 상장사 →(1~3홉)→ X 정방향 경로 | 예 | 노드열 | 미실행 | 실행 |
| CQ-04 | X ~(1~4홉, 방향 무시)~ Y, 엣지별 근거 | 예 | 엣지 수준 경로 | 미실행 | 실행 |
| CQ-05 | X ~(1~3홉)~ 상장사, side 분류 | 예 | (상장사, 노드열, side) | 미실행 | 실행 |
| CQ-06 | relation_id → 근거 상세(유형 무관) | 아니오(ID가 스냅샷 지정) | 근거 | 미실행 | 실행 |
| CQ-07 | X 식별자·분류 | 아니오(0.5절: 엔터티 속성 시점 무관) | 1행 | 미실행 | 실행 |
| CQ-08 | 상장사 → 비상장 Z(역방향 1홉) | 예 | (출자자, 주식종류) | 미실행 | 실행 |
| CQ-09 | 같은 KSIC 중분류 상장사 | 아니오 | 상장사 | 미실행 | 실행 |

공통 경로 규칙: 관계 가시성, 중간 노드에서 개인 제외, 허브 제외(`$hub_ids`), 노드 중복 금지. ExposureItem(기업 단위 최소 홉·대표 경로 3개·side) 집계는 질의가 아니라 F-12 Python에서 한다 — Cypher와 SPARQL이 같은 행 모양을 내야 F-10 대조(Neo4j 결과 = SPARQL 결과)가 가능하기 때문.

CQ-07의 PRD 문구는 "T 시점"을 받을 수 있어야 한다고 하지만, 0.5절에 따라 엔터티 속성은 M1에서 시점 무관이다. 상장폐지·시장 이전 이력은 범위 밖(백테스트 한계로 명시).

## 8. `docs/02_features.md`에 대한 변경 요청 (planner/F-00 반영 필요)

| ID | 대상 | 요청 | 이유 | 영향 기능 |
|---|---|---|---|---|
| CR-01 | 0.4 `Relation.props` (HOLDS_SHARES) | `share_class`("COMMON"/"PREFERRED"/"OTHER", 최대주주현황 `stock_knd` 정규화), `holder_role`("LARGEST_SHAREHOLDER"/"RELATED_PARTY"), `holder_relation_raw`(`relate` 원문) 추가. `is_related_party`는 `holder_role`로 대체 | CQ-02(최대주주 식별·보통주 합계), 보통주/우선주 혼합 방지 | F-00, F-03, F-09, F-11 |
| CR-02 | 0.4 `relation_id` 해시 | 해시 입력에 `share_class`(없으면 빈 문자열) 추가: `sha1(rel_type|src|dst|basis_date|share_class|primary evidence_id)` | 같은 주주의 보통주·우선주 행이 같은 보고서 근거를 공유하므로 현재 공식으로는 relation_id가 충돌해 한 행이 덮어써짐 | F-00, F-03, F-08 |
| CR-03 | 0.5 `valid_to` | 적재기가 6.4 규칙으로 `valid_to`를 계산함을 명시 | 처분된 지분이 최신 as_of에 계속 보이는 오류 방지 | F-09, F-11, F-12, F-30 |
| CR-04 | 0.5 스냅샷 규칙 | 키를 `(rel_type, src, dst, share_class)`로, 동률 마지막 기준 `relation_id` 오름차순 추가 | 6.3 | F-11, F-12 |
| CR-05 | 0.4 `Evidence` | `filer_id: str \| None`(공시 제출 회사 entity_id) 추가 | CR-03 범위 키, CQ-06 "누가 낸 공시인가" | F-00, F-02~F-06, F-09 |
| CR-06 | 0.4 `Entity.entity_id` | 익명 거래처 ID 형식 `"ANO:"+sha1(보고회사 corp_code+원문명)[:12]` 명시 | 0.4절에 ANONYMOUS ID 규칙 없음 | F-00, F-16 |
| CR-07 | 0.4 HOLDS_SHARES `shares` | Neo4j·RDF 이름 `share_count`로 저장(JSONL 키는 그대로 둬도 됨, 적재기가 변환) | 다른 수량과 구분 | F-09 |
| CR-08 | 0.4 정형 API `confidence` | "STRUCTURED_API=1.0" 주석을 "STRUCTURED_API 기본 1.0, FUZZY 해소면 해소 점수"로 수정 | F-08 완료 조건과 0.4 주석이 서로 다름 | F-00, F-08 |
| CR-09 | 0.4 `Event.event_id`, FinancialFact ID | ID 형식 미정 → M2/M3 착수 시 정의 필요(지금 막지는 않음) | RDF IRI 생성 규칙 | F-04, F-06, F-10 |
| CR-11 (v0.1.2) | 0.4 `props.share_class` 주석, 0.5 스냅샷 키, 0.4 PER:/UNR: 주석 | share_class: 타법인출자현황 행은 피출자명에 종류 표기가 있을 때만. 스냅샷 키에 출처 구분(`holder_role` 유무) 추가. ID 이름 인자 = F-08 정리명 + 동명이인 구분자(`neo4j_mapping.md` 2.6). **ID 공식 변경 없음** | 14장 | F-08, F-11, F-12 |
| CR-12 ~ CR-19 (v0.2.0) | 0.4 M2 props·Evidence·FinancialFact·GROUP ID, 0.5 M2 스냅샷·valid_to, F-07·F-15·F-16 | 16.12 표 참고 | M2 스키마 | F-00, F-04, F-07, F-09~F-11, F-14~F-16, F-29 |
| CR-10 (v0.1.1) | 0.4 HOLDS_SHARES `props`, F-08 | `source_row_count: int \| None`(≥2, 합산 관계만) 추가, `book_value_krw` 주석에 "원 단위 확정(U-07)", F-08 설명·완료 조건에 `neo4j_mapping.md` 2.5 합산 규칙 참조. **relation_id 공식은 변경 없음** | U-06 처리(13.4) | F-00(주석만), F-08, F-09, F-10 |

참고(요청 아님): F-08은 해외 법인을 "해외로 표시"한다고 하지만 0.4 `Entity`에 표시 필드가 없다. M1 CQ에 필요하지 않아 스키마에 넣지 않았다. 필요하면 `is_foreign: bool`을 요청하면 architect가 v0.1.x로 추가한다.

## 9. 검증 결과 (v0.1.0, v0.1.1, v0.1.2)

실행: 2026-12-01, `.venv/Scripts/python ontology/tools/validate.py` (Python 3.11, rdflib 7.6.0, pyshacl 0.40.2). 종료 코드 0, **44개 검사 전부 통과**.

| 검사 | 결과 |
|---|---|
| 구문 파싱 | kgraph.ttl 609 트리플, shapes.ttl 444, examples.ttl 621 — 통과 |
| 어휘 폐쇄성 (examples·shapes·CQ 질의의 kg: 용어가 모두 kgraph.ttl에 선언) | 3/3 통과 |
| SHACL 양성 (examples.ttl + kgraph.ttl) | 위반 0, 경고 0 |
| SHACL 음성 (근거 없음, 지분율 150, basisDate 누락, validTo ≤ disclosedAt, disclosedAt < basisDate, 신뢰도 1.5, 보유자=피출자, 상장시장인데 ListedCompany 아님, LLM 근거 snippet 없음, DART 근거 filer 없음, 접수일≠접수번호, 최대주주현황 shareClass 없음, 범용 hasSource 직접 사용) | 13/13 기대한 노드에서 위반 검출 |
| CQ SPARQL (CQ-01~09, 케이스 26개: 최신/2023-12-27 as_of, 평행 출처, 처분 지분, 빈 결과 포함) | **26/26 통과** |
| Cypher CQ-01~09 | v0.1.0 시점 미실행. **2026-12-02 실행 완료 — 아래 "Cypher CQ 실행 결과"** |

**v0.1.2 재검증** (2026-12-02): 종료 코드 0, **47개 검사 전부 통과**(v0.1.1의 46개 + CQ-01 출처 구분 키 회귀 1개). CQ SPARQL 26/26, 기대 결과 파일 변경 없음. 이어서 D-79·D-80 문서·yaml 갱신과 CQ-09 정렬(`name_ko → entity_id`, D-73 F-11과 일치) 변경 후 재실행: 47/47, 26/26, 종료 코드 0. `pytest -q tests/ingest` 138 passed(yaml 갱신 후).

**v0.1.1 재검증** (2026-12-02, 같은 명령): 종료 코드 0, **46개 검사 전부 통과** — 파싱(kgraph.ttl 618, shapes.ttl 454, examples.ttl 622 트리플), 어휘 폐쇄성 3/3, SHACL 양성 위반 0·경고 0, SHACL 음성 **14/14**(추가: sourceRowCount 1), 음수 장부가액 = 경고만(추가 1), CQ SPARQL **26/26**(질의·기대 결과 변경 없음). 영향 확인: `pytest -q tests/common` 255 passed(examples.ttl ↔ 픽스처 대응 테스트 포함).

**Cypher CQ 실행 결과** (T-23 반영, 근거 `docs/reports/cq_cypher_feedback.md`): Neo4j 5.26.34 community(테스트 인스턴스 7688), `tests/fixtures/mini_graph`를 F-09 `GraphLoader`로 적재, `$as_of`는 Python `datetime.date`(= Cypher DATE). `ontology/cq_queries/CQ-0N.cypher` **원본 그대로** 실행해 `expected.json` 전 case·행 순서까지 대조.

| 범위 | 실행 | 결과 |
|---|---|---|
| CQ-01/02/06/07/08/09 | T-14 (`tests/query/test_service_cq.py`) | 18 case 통과, 질의 수정 0건 |
| CQ-03/04/05 | T-21 (`tests/query/test_paths.py::test_cq0{3,4,5}_cypher`) | 8 case 통과, 질의 수정 0건 |
| 합계 | SPARQL 26 case와 같은 case 집합 | **26/26**. SPARQL·Cypher가 같은 기대 결과 파일로 같은 답 |

피드백 중 문서에 반영한 것(질의 본문 변경 없음, T-23): 매핑 5.2 범용 스냅샷 키(유형·끝점 포함)와 `min_confidence`는 스냅샷 선택 뒤 적용, 5.3 자기 루프(F-08이 만들지 않음), 5.1 QPP 지원 확인(성능은 미측정), 4.4 01N51/01N52 소멸(T-09a, D-90), CQ-02 share_class null 그룹 주석, CQ-03 경로 방향 주석, CQ 파일 상태 줄. CQ-09 정렬은 v0.1.2에서 이미 F-11과 맞춤(D-73). T-05 환경 확인 결과(cjk·APOC·관계 유니크 제약·Enterprise 제약·다중 DB·QPP)는 13.7과 매핑 4장에 v0.1.1에서 반영됨.

**v0.1.2 보완 2 재검증** (2026-12-02, T-23·T-31a): 아래 12장 해당 행 참고.

**v0.1.3 재검증** (2026-12-03, T-35): `.venv/Scripts/python ontology/tools/validate.py` → **48개 검사 전부 통과**(v0.1.2의 47개 + `validTo = disclosedAt` 위반 없음 1개; 음성 테스트 이름 "validTo <= disclosedAt" → "validTo < disclosedAt", 여전히 위반 검출), CQ SPARQL **26/26**(질의·기대 결과 변경 없음), "전체 실패 0건". 실데이터 Cypher(7687 읽기 전용) PROFILE은 `docs/reports/cq_cypher_feedback.md` T-35 절.

검증 중 발견해 반영한 것
- pyshacl `ont_graph`는 `inference="none"`이면 데이터에 섞이지 않아, 온톨로지를 참조하는 SHACL 제약(상장시장 ↔ ListedCompany)이 조용히 통과했다(음성 테스트가 잡음). → 데이터와 온톨로지를 직접 합쳐 검증하도록 스크립트·매핑 문서 수정.
- rdflib에서 UNION 분기 중간에 BIND/UNION을 두면 조인이 바인딩 없이 평가되어 4홉 경로 질의가 수 분 이상 걸렸다. → 분기를 단일 BGP로 만들고 BIND를 끝에 모아 0.3초 이내로 단축(CQ-03/04/05).
- Turtle 정수 리터럴은 `xsd:integer`라 `xsd:decimal` 제약에 걸린다 → 주식수·장부가액 범위를 `xsd:integer`로 확정.

## 10. 확장 지점 (M2~M4) — 지금 정의하지 않은 것

| 마일스톤 | CQ | 추가 예정 | 현재 준비된 것 |
|---|---|---|---|
| ~~M2~~ | ~~CQ-10~17~~ | **v0.2.0에서 정의 완료(16장)**. `enhancementType`은 SKOS가 아닌 문자열 + `sh:in`, 익명 거래처 보고회사 링크는 ID(`ANO:` 해시)로 충분해 속성 추가 안 함, 동일인은 이름 속성 | - |
| M3 | CQ-18~21 | `kg:EventTypeScheme`(FIBO CreditEvent closeMatch), 파생·가설 관계(`kg:DerivedRelation`, method=RULE/DERIVED, POSITIVE_HYPOTHESIS 구분). 원문 규칙 추출의 RULE과는 DERIVED·USER 근거 유무로 나눈다(17.7) | `kg:Event`, `kg:eventSubject`, `disclosedAt`/`validTo` 기반 point-in-time |
| M4 | CQ-22, 23 | `kg:Filing` ⊑ `fibo-fnd-arr-rep:Report`(접수번호·접수일·제출인), 이벤트 ↔ 공시 연결 | `kg:Evidence.rceptNo`·`filer`, 스냅샷+validTo로 신규·소멸 관계 판별 가능 |

## 11. 미확인 사항

- `https://w3id.org/kgraph/` 등록(미등록 상태, 사용자 결정 필요).
- ~~장부가액 단위~~, ~~relate 값 목록·holder_role 규칙~~, ~~stock_knd 매핑~~: v0.1.1에서 해소(13장).
- "의결권 없는 주식"이 회사별로 실제 우선주인지(현재 OTHER, 13.2). `전환주`·`상환전환주`·DR도 같은 이유로 OTHER(A.2).
- LARGEST 0명 fallback(부록 B.2-3)의 정확도 — 첫 행 = 최대 지분 주주 일치 조건만 확인, 개별 보고서 원문 검수는 안 함(T-36 골든 질의에서 CQ-02 표본 확인 권장).
- corpCode 이름표 해소(D-76)의 실데이터 정확도 — T-30 시트·T-32 검수에서 DIRECTORY 출처 분리 집계.
- ~~정기 기간 밖 접수 보고서가 정정본인지 지연 제출인지~~: T-35(15장)에서 판별 없이 결정 가능 — 같은 기준일 접수본 순서 규칙 + `disclosedAt` 유지. 보고서명 "[기재정정]" 확보는 M2 이후 필요 시(약 617~3,062회 호출, 사용자 확인).
- 비12월 결산 법인의 basis_date(표본은 전부 12-31).
- DART 기업개황 `induty_code`의 KSIC 개정 차수(10차/11차).
- ~~FIBO에 공급자·매출처 관계 개념이 있는지~~: v0.2.0에서 확인 — 역할·거래만 있고 n-ary 공급 관계 없음(16.10).
- (v0.2.0) 공정위 소속회사 응답의 법인등록번호 포함 여부와 지정 구분 코드 값(`groupCategory` 매핑) — F-07 캔버스 첫 단계.
- (v0.2.0) 실제 사업보고서 채무보증·신용보강 표에서 한도/잔액 구분이 어떻게 나오는지(`amountBasis` 판정) — F-29 정답셋 단계.
- (v0.2.0) 외화 환산 정책(현재 환산 없음, 사용자 확인 항목 — `docs/reports/06_m2_schema_report.md` 6장).
- (v0.2.0) Cypher CQ-10~17 미실행 — M2 픽스처 확장 후 실행.
- KRX 시장의 ISO 10383 MIC 코드(XKRX/XKOS/XKON 추정)와 FIBO `MarketSegmentLevelMarket` 정렬 — 확인 전이라 정렬하지 않음.
- Neo4j: ~~관계 유니크 제약·cjk·합집합 인덱스·QPP 지원~~(T-05에서 확인, 13.7), ~~M2 유형 제약 생성 후 01N51/01N52 소멸~~(T-09a 측정, D-90 — T-34 적재 때 integrator 한 번 재확인). 남은 것: QPP·가변 길이 경로의 실데이터 성능(SC-05 판정은 T-38 — T-35 실측: CQ-04 4홉은 연결 많은 쌍에서 수 초, QPP는 일관된 이득 없음, 매핑 5.1), 동적 레이블 문법(미사용).
- ~~Cypher CQ 질의 9개 미실행~~: 픽스처 기준 26/26 통과(T-14·T-21, 9장). 실데이터 골든 질의는 F-28/T-36.
- `(주)아이에스씨`(일신바이오베이스 타법인출자현황 피출자 1행)의 실제 법인: 상장 (주)아이에스시인지 이름표 비상장 `아이에스씨`인지 오프라인으로 판단 불가. D-95로 규칙 기본값(이름표 엄격 일치)을 따르며, 근거가 확인되면 보정 행 추가(매핑 2.6-6).

## 12. 변경 이력

| 버전 | 날짜 | 변경 | 영향 기능 |
|---|---|---|---|
| v0.1.0 | 2026-12-01 | 최초 작성. M1 스키마(엔터티·지분 관계·근거·코드 체계), M2~M4 골격(기업집단·익명 거래처·보증·신용보강·공급·이벤트·재무), SHACL, 예시, CQ-01~09 질의, Neo4j 매핑. 0.4/0.5절 변경 요청 CR-01~09 | F-00, F-02, F-03, F-08, F-09, F-10, F-11, F-12, F-22, F-28 |
| v0.2.2 | 2026-12-27 | **T-118 원문 규칙 추출의 출처 기록(17장)**. TTL: `kg:ruleVersion` 추가, `ExtractionActivity`·`extractedBy`·`extractionId`·`modelId`·`promptVersion`·`method`·`confidence`·`snippet`·`sourceTextSha1`·`relationId` 정의 문구. SHACL: 규칙 추출 관계의 활동·근거 조건, `method`와 활동의 짝, 활동의 버전 조합(`modelId`·`promptVersion` 선택), 버전 문자열의 `\|` 금지, `extractedBy` 금지 대상을 정형 API와 파생·가설로 좁힘. 새 파일 `examples_rule.ttl`, `cq_queries/rule_extraction/CQ-15.*`. `CQ-15.rq`의 OPTIONAL 분리(열·결과 불변). 매핑 2.4·3장·4.2·6.2. **기존 LLM 활동 ID, 관계 ID, CQ 기대 결과, 제약 9·인덱스 16 불변. 7687 마이그레이션 없음**. 변경 요청 CR-22 | **F-33·F-16**(경로별 `method`·활동·병합), **F-00**(`ExtractionActivity`, `make_extraction_id`), **F-15**(`ExtractionResult` 칸), **F-09**(적재 전 검사, 활동 저장), **F-10**(`ruleVersion` 내보내기), **F-29**(예측 읽기, 합친 점수), **F-28**(CQ-15 활동 조회). 구현은 T-119, 목록 17.12. F-24·F-22는 pm이 정함. F-11·F-12 코드 변경 없음 |
| v0.2.1 보완 1 | 2026-12-23 | **T-98 관계 confidence와 미해소 끝점(16.16, D-359)**. **TTL·SHACL·예시·CQ 질의·매핑 변경 없음(스키마 버전 v0.2.1 유지)**. `kg:confidence` = 근거의 관계 주장 확신도 × 해소된 끝점의 매칭 품질, 미해소(`UNR:`)·`PER:`·`ANO:` 끝점은 확신도를 낮추지 않음(정형 API CR-08 구현·`examples_m2.ttl` 관례와 같게 LLM 경로를 맞춤). 미해소 표시는 엔터티 `kg:isResolved`만(관계 쪽 표시 추가 없음). 자기 지칭어(당사·연결실체 등)는 `UNR:` 엔터티로 만들지 않는다(전역 UNR ID 오결합 방지, 처리 방식은 planner). 16.2 인용 문장·4.2 `kg:confidence` 행 정정. `docs/02_features.md` 변경 요청 **CR-21**(F-16 (4)·자기 지칭어 처리). 결정 문서 `docs/reports/t98_confidence_rule.md` 1~3장 | **F-16**(CR-21: 처리 순서 (4) 문구, 후속 구현에서 `postprocess.py` 확신도 계산·자기 지칭어 처리·`PIPELINE_VERSION` 올림 → `ExtractionActivity` ID 변동), F-29(T-79 v3 점수는 후속 구현 뒤 캐시 재후처리, 매칭 코드 불변), T-80(적재용 JSONL에 `UNR:` 끝점 증가 예상), T-81(미해소 노드 증가, SHACL 불변), T-82(CQ-10~17 결과에 미해소 상대방 포함). F-08 정형 API·M1 데이터·7687 변경 없음 |
| v0.2.1 | 2026-12-09 | **LLM 관계 ID 판별자(16.15, D-254, 제안서 `docs/reports/arch_relation_id_merge_key.md` 안 A)**. F-16 LLM 관계의 `relation_id`에 병합 키(`llm_merge_key` — 금액·통화·채권자·기간 정규 문자열)를 7번째 해시 입력으로 더한다. 같은 청크·같은 발췌문을 공유하는 서로 다른 병합 그룹의 ID 충돌(`RELATION_ID_CONFLICT`)을 구조적으로 없앤다(방어선은 유지, 기대 0). TTL: `owl:versionIRI`·`versionInfo` 0.2.1, `owl:priorVersion` 0.2.0, `kg:relationId` 정의 1줄. 매핑 2.4 1줄. **클래스·속성·SHACL·예시·CQ 질의 본문 불변, ID 형식 `^rel:[0-9a-f]{16}$` 불변, M1 DART_API·공정위 MEMBER_OF_GROUP·픽스처 relation_id 불변(7687 재적재 0)**. CR-20. validate.py 101/101 | **F-00**(T-83: `make_relation_id` 선택 인자 `merge_key`, `llm_merge_key` 새 함수 + 테스트), **F-16**(T-77 R7 개정 2: 그룹 키·ID에 같은 `llm_merge_key`, 충돌 테스트 기대값 변경), F-29(T-78 캔버스 개정 1: relation_id 값만 변동, 매칭 불변), T-79·T-80(반영 후 실행, `RELATION_ID_CONFLICT` 건수 기록). F-09·F-10·F-11·F-12 변경 없음 |
| v0.2.0 | 2026-12-06 | **M2 스키마(16장, 확정 초안)**. TTL: LLM 출처(`ExtractionActivity`·`extractedBy`·모델/프롬프트/후처리 버전), 근거 `sectionId`·`sourceTextSha1`, 금액(`amountOriginal`·`currency`·`amountKrw`·`amountBasis`)·`creditorName`·`startDate`·`endDate`·`enhancementType`(영문 코드 4개)·`salesRatio`·`purchaseRatio`·`product`, 집단 `controllingPersonName`·`groupCategory`, 재무 `factId`·`fiscalYear`·`account`(`kg:AccountScheme` 6계정)·`valueKrw`·`fsDiv`, BusinessGroup 정의 확장, FIBO relatedMatch 3종. SHACL: LLM 출처 규칙, 금액·통화·기간·경계, 재무·추출 활동·소속 도형, FTC 근거 엔드포인트, 경고 전용 도형 4개(SPARQL 경고 심각도 결함 수정, M1 경고 1건 포함). 예시 `examples_m2.ttl`(새 파일). CQ-10~17 SPARQL·expected(25 케이스). validate.py 101/101, CQ 51/51·Cypher 초안(미실행). 매핑 v0.2.0: M2 속성 표, DDL 제약 9·인덱스 16, 재무 MERGE 키 `fact_id`, M2 보고서 단위 스냅샷(5.5), M2 valid_to(6.2), 매니페스트는 스키마 미포함(6.3). CR-12~CR-19. **M1 클래스·속성·ID 공식·CQ-01~09 불변** | **F-00**(CR-12~16 필드·ID 함수·픽스처 M2 행), **F-04**(fact_id·당기 값, CR-15), **F-05·F-14**(section_id·원문 해시), **F-07**(FTC 근거·지정년월 기준일·해소 가정, CR-16·18), **F-09**(DDL 2개·재무 MERGE 키·M2 적재·M2 valid_to — DDL 기대 개수 테스트 갱신), **F-10**(SHACL v0.2.0·새 IRI), **F-15·F-16**(extraction_id·유형 코드 매핑·비율 배치·중복 합치기·LLM HOLDS_SHARES 금지, CR-12~14·19), F-11·F-12(M2 스냅샷, `MEMBER_OF_GROUP` 경로 제외 권고, CR-17), F-22·F-24(M2 속성 표시), F-28·F-29(M2 골든·정답셋 필드), F-03(매니페스트 T-51과 충돌 없음, 변경 없음) |
| v0.1.3 | 2026-12-03 | T-35(15장, D-109): **valid_to 규칙 변경** — 다음 보고서 = 범위 키 안 (basis_date, rcept_no) 순서의 바로 다음 보고서(같은 기준일 더 늦은 접수본 포함, U-04 확정), `valid_to = max(N.rcept_dt, disclosed_at)`. **SHACL** `disclosedAt sh:lessThan validTo` → `sh:lessThanOrEquals`(실데이터 FY2022 172관계가 validTo ≤ disclosedAt). TTL: 버전 IRI 0.1.3·priorVersion 0.1.2·`kg:validTo` 정의 문구. 매핑 6장·6.1 확정(T-16 전제 정정, 실측 수치), 2.3 범위 밖 지분율 → F-03이 None + 행 목록(R-1 (나)), 2.7-2 열 어긋남 복구 규칙 불필요(D-85 (a)), 원천 행 다이제스트 불필요(D-85 (b)), 4.4 실데이터 알림(R-5), 5.1·5.4 실데이터 PROFILE·허브 효과. CQ-09 `peer:Entity:Listed`(인덱스 사용, 결과 동일). validate.py 48/48, CQ 26/26. ID 공식·0.4 모델 변경 없음 | **F-09**(compute_valid_to 재작업 + 단위 테스트 → integrator 7687 재계산), **F-03**(R-1 범위 밖 지분율 None + 행 목록 → 재정규화·F-08 재실행·재적재, 관계 98,907 → 98,912), F-11(CQ-09 같은 수정 선택, 결과 동일), F-12·F-28/T-36(기본 as_of 결과 불변, 과거 as_of 3사 경로 중복 엣지 감소), F-10(M2, SHACL 완화 반영). F-08 코드 변경 없음 |
| v0.1.2 보완 2 | 2026-12-02 | **TTL·SHACL·예시·CQ 질의 본문 변경 없음(스키마 버전 v0.1.2 유지)**. T-31a: (1) G1 — F-08 이름 해소에서 엄격 키 단일 후보가 상장사 변형 키에 밀리는 예외(`_listed_variant`) 폐지, 실데이터 5행은 제출회사 범위 보정 행으로 대체, `(주)아이에스씨` 1행은 규칙 기본값(매핑 2.6-6, D-95). (2) D-87 문구 정리 — 출생 표기가 없으면 구분자 `\|`도 붙이지 않음(매핑 2.6-3, 현 구현과 일치, D-96). T-23: Cypher CQ 26/26 실행 결과 기록(9장), 매핑 4.4·5.1·5.2·5.3 보완, 2.7-1·2.7-3 문구 정리(T-19 판정 1·2), `holder_role_map.yaml` fallback 주석 문구, 11장 정리(D-97). validate.py 47/47 | F-08(T-31b: 예외 제거·보정 행·테스트·T-30 재실행·해소기 버전), F-11·F-12(문서 확인만, 코드 변경 없음), F-03(주석만), F-28/T-36(대상 관계 1건 ID 변경 가능) |
| v0.1.2 보완 | 2026-12-02 | T-30 후속(D-87): 매핑 2.6-3 동명이인 분리 비교 조합에 원문 괄호 출생 표기 추가. TTL 변경 없음 | F-08(T-30a) |
| v0.1.2 | 2026-12-02 | T-20 후속(14장): 타법인출자현황 피출자명 주식 종류 → share_class(D-75), 스냅샷 키에 출처 구분 추가(CQ-01·CQ-08 질의 수정, 기대 결과 불변, 회귀 검사 추가), corpCode 이름표 해소 후보 조건부 승인(D-76), UNR 정리명(D-77)·PER 동명이인 분리 규칙(D-78, D-68 한계 대체). CR-11. U-06 T-18 전체 재확인과 합산 보완 2건(otr 합>100 최댓값, 완전 중복 1회, D-79). 매핑 표 갱신(D-80): share_class 8값, LARGEST 표기 38개·명시 RELATED 6개, ditto·열 어긋남 전처리, LARGEST 0명 fallback(`neo4j_mapping.md` 2.7, 부록 A.2·B.2, `config/*.yaml`이 확정본). OWL·SHACL 값 집합 변경 없음. validate.py 47/47 | F-03(T-18a), F-08(T-20 보완), F-11(T-14), F-12, F-09/T-34(입력 파일), 0.4/0.5(planner). F-00 변경 없음 |
| v0.1.1 | 2026-12-02 | T-17 실데이터 표본 결정(13장): U-02 share_class 규칙·부록 A(D-66), U-01 holder_role 규칙·부록 B, LARGEST 복수 허용(D-67), U-06 해소 후 합산·relation_id 공식 불변·`kg:sourceRowCount` 추가(D-68), U-07 원 단위 확정·SHACL 음수 장부가액 경고화(D-69), U-04 메모(D-70), `neo4j_mapping.md` 4장 관계 유니크 제약 5종·DROP 마이그레이션·APOC 없는 적재·Community 제약 범위·전문검색 규칙·알림 처리(D-71, D-56 채택). CR-10. CQ 질의 변경 없음 | F-03, F-08, F-09, F-10, F-11, (F-00 주석만), integrator `tests/infra` |

## 13. 실데이터 표본 기반 결정 (v0.1.1, T-17, 2026-12-02)

입력: `docs/reports/f03_sample_findings.md`(T-16), 표본 `data/normalized/raw_relations_sample/`, DART 원응답 캐시(`data/raw/dart/{hyslrSttus,otrCprInvstmntSttus}/`, 읽기만 — 추가 호출 0). architect가 캐시에서 다시 집계한 수치는 E 추가 표본을 포함해 최대주주현황 2,051행·138개 보고서(T-16 문서의 2,019행·128개는 Y/K/N 중심 표본 기준)이며 값 종류는 같다(stock_knd 17종, relate 78종).

### 13.1 결정 요약

| 항목 | 결정 | decisions.md | 스키마 영향 |
|---|---|---|---|
| U-02 stock_knd → share_class | 공백·개행 제거 후 순서 규칙: (1) "우선" 포함 → PREFERRED (2) "의결권없" 포함 → OTHER (3) "보통" 포함 → COMMON (4) "의결권있" 포함 → COMMON (5) 그 밖 → OTHER. 표본 17종 전부 부록 A | D-66 | 없음(값 집합 그대로) |
| U-01 relate → holder_role | 비교 키(공백·개행 제거)가 {`본인`, `최대주주`, `최대주주본인`, `최대주주의본인`}이면 LARGEST_SHAREHOLDER, 그 밖 전부 RELATED_PARTY. **보고서당 LARGEST 복수 허용**. 78종 전부 부록 B | D-67 | `kg:holderRole` 정의 문구만 |
| U-06 같은 보고서 내 같은 피출자 다중 행 | 권고 안 A 채택: F-03은 행을 그대로 내보내고, F-08이 해소 후 relation_id 입력이 같은 행을 1건으로 합산(`neo4j_mapping.md` 2.5). **relation_id 공식 변경 없음**. F-09는 중복 relation_id를 덮어쓰지 않고 거부 | D-68 | `kg:sourceRowCount` 추가(선택 속성) |
| U-07 장부가액 단위 | 원(KRW), 환산 없음(`book_value_multiplier=1`). 음수 공시값 보존 | D-69 | `kg:bookValueKrw` 정의, SHACL 하한 0을 경고로 |
| U-04 정정보고서 | 메모(결정은 T-35). API는 최종본만 반환 → M1에서 같은 기준일 보고서 2개는 생기지 않음. 표본 13%가 정기 기간 밖 접수(정정 추정) → disclosed_at = 정정본 접수일 유지(누수 없음, 커버리지 한계) | D-70 | 없음 |
| Neo4j(integrator 요청) | D-56 채택(관계 유니크 제약 5종, 기존 인덱스 DROP 마이그레이션), APOC 없는 적재 패턴, Enterprise 제약 금지, cjk 짧은 질의 처리 순서, 01N51/01N52 처리 | D-71 | `neo4j_mapping.md` 4장 |

### 13.2 U-02 share_class 규칙의 이유

- 의결권 있는 주식은 한국 공시 관행상 보통주를 뜻한다. "보통주 (의결권있는주식)"처럼 두 표현이 섞인 값도 COMMON.
- "의결권 없는 주식"(표본 36행)은 사실상 우선주일 가능성이 있으나 회사별로 확인할 수 없다 → **OTHER**(보수적). CQ-02 합계 지분율은 COMMON만 더하므로(D-35/D-53) OTHER로 둬도 합계가 오염되지 않는다. 우선주로 보면 우선주 표시가 늘 뿐 얻는 것이 적고, 틀리면 의미가 섞인다.
- 규칙 (2)를 (3)·(4)보다 앞에 둔다: "보통주(의결권없는주식)" 같은 값(현재는 합계 행에만 나옴)이 COMMON으로 잘못 들어가지 않게.
- "종류주식"(44행)은 상환·전환 등 여러 종류를 포괄 → OTHER. "종류주식(우선주)"는 규칙 (1)로 PREFERRED.
- 같은 보고서·같은 주주의 두 원문 값이 같은 share_class로 모이면(예: 종류주식 + 의결권없는주식 → 둘 다 OTHER) relation_id가 같아지므로 13.4(합산)를 따른다.

### 13.3 U-01 holder_role 규칙의 이유

- 법인 최대주주는 주로 `최대주주`(롯데지주, 금호건설 등), 개인은 `본인`으로 적는다. `최대주주의 본인`(예림당 FY2025)도 최대주주 자신이다. 이 넷을 넣으면 표본 138개 보고서 중 **135개가 LARGEST 정확히 1명, 3개가 2명, 0명은 없음**.
- 2명 사례: 셀트리온(법인 셀트리온홀딩스 `최대주주` + 개인 서정진 `본인`), 삼성전자 FY2022·FY2025(삼성생명보험㈜ + 삼성생명보험㈜(특별계정) 둘 다 `본인`). 공시 원문이 둘 다 최대주주로 적었으므로 고르지 않는다. CQ-02 질의(`cq_queries/CQ-02.cypher`)는 holder_role별로 행을 내므로 이미 복수를 처리한다(변경 없음). F-11/F-13/LLM 도구 설명에서 "최대주주 1명"을 가정하지 말 것.
- 제외: `최대주주의 최대주주`(코오롱글로벌의 이웅열 등)는 상위 지배자이므로 RELATED_PARTY. `최대주주의 특수관계인`, `최대주주의 친인척` 등 "최대주주의 ~" 형태는 모두 RELATED_PARTY. 접두어 일치(“최대주주”로 시작)가 아니라 **완전 일치**를 쓰는 이유가 이것이다.
- 목록 밖 값은 RELATED_PARTY(default)로 두고 막지 않는다. 단 T-18 실행 리포트는 (a) 매핑 미적용 원문 값 목록과 (b) **LARGEST 0명인 보고서 목록**을 반드시 낸다. (b)가 있으면 architect가 부록 B에 값을 추가한다(설정 변경만, 스키마 버전 유지).
- `relate`가 "-"·공백·키 없음이면 RELATED_PARTY.

### 13.4 U-06 처리: 해소 후 합산 (안 A), relation_id 공식 불변

- 실태(T-16 + architect 재집계): 타법인출자현황 12그룹(5개 회사, 행의 약 0.2%) — 취득 건별 분할(행별 지분율, 예: 모프인터렉티브 2.7/10.7), 투자목적별 분할(합산 지분율 반복, 예: 강릉엘앤디 50.0/50.0). 최대주주현황도 3그룹(카카오 최용석, 두산에너빌리티 박상현, 코오롱글로벌 김종하 — 같은 이름·같은 주식 종류 2행).
- 안 B(relation_id 입력에 행 번호 추가)를 버린 이유: (1) 0.5절 스냅샷 선택이 (rel_type, src, dst, share_class)당 1건만 고르므로 다중 행 중 1행만 보이고 나머지 주식수·장부가가 사라져 결과가 틀린다. (2) F-00 `make_relation_id`·픽스처·F-08 재작업이 필요하다. (3) 행 순서는 공시 원문의 표시 순서라 정정본에서 바뀔 수 있어 ID가 불안정하다.
- 안 A는 "relation_id가 같은 행 = 관계 1건"이라는 기존 정의를 그대로 쓰므로 **`kgraph.common.ids.make_relation_id` 변경 없음 → planner의 0.4절 공식 개정과 F-00(T-03) 재작업 불필요**.
- 합산 위치가 F-03이 아니라 F-08인 이유: 각주 꼬리표(`(주3)`, `(*2)`)·개행 차이로 F-03 단계 원문명은 달라도 해소 후 같은 엔터티가 되는 경우가 있다. 해소된 ID로 묶어야 빠짐이 없다.
- 합산 규칙(필드별)은 `ontology/neo4j_mapping.md` 2.5. 지분율의 "값이 모두 같으면 그 값, 다르면 합"은 타법인출자현황 실데이터의 두 패턴을 근사하는 규칙이며 완전하지 않다(같은 지분율이 실제로 행별 값인 경우 과소). 합친 관계에는 `source_row_count`를 남겨 근거 원문(같은 evidence)으로 확인할 수 있게 한다.
- 스키마 추가: `kg:sourceRowCount`(xsd:integer, 2 이상, 선택). 1행 관계에는 두지 않는다. Neo4j `source_row_count`(INTEGER), 0.4 `props["source_row_count"]`.

### 13.5 U-07 장부가액

- T-16 6장 근거(삼성전자 합계 63.7조원, 회사별 장부가/(총자산×지분율) 중앙값이 1·10·100배 수준에 고루 있지 않고 0 자리에 집중, 다른 점은 반올림 자릿수뿐)로 **원 단위 확정**. `book_value_multiplier=1` 유지, 환산 코드 불필요.
- 음수 장부가액(삼성전자→SEO, -10,043,000,000)이 실제 공시값으로 존재 → SHACL `kg:bookValueKrw` 하한 0을 위반에서 **경고**로 바꿨다(공시값 보존 원칙). 외화 표기 법인과 `frst_acqs_amount`는 미확인(props에 쓰지 않음).

### 13.6 U-04 정정보고서 메모 (v0.1.1 시점 메모 — T-35에서 확정, 15장)

- T-16은 "표본 근거 없음"이라 했으나, 캐시의 접수번호를 다시 보면 138개 보고서 중 **18개(13%)가 정기 제출 기간(다음 해 2~4월) 밖에 접수**됐다(예: 현대자동차 FY2022 → 20240314, 카카오 FY2022 → 20240320, 한화솔루션 FY2025 → 20261112). 정기보고서 API가 (회사, 연도, 보고서 종류)마다 최종본 1개만 돌려주므로 이들은 기재정정본일 가능성이 크다(지연 제출과 구분은 미확인).
- 결과 1: M1 파이프라인에서는 같은 (filer, API, basis_date)에 보고서가 1개뿐이라 U-04가 걱정한 "원보고서 행 닫기" 문제는 생기지 않는다. `valid_to` 규칙(매핑 6장) 변경 없음.
- 결과 2: 정정된 회사의 해당 연도 관계는 정정 접수일부터 보인다(그 전 as_of에는 없음). 미래 정보 누수는 없고, 백테스트(M3) 커버리지 한계로 기록한다. `disclosed_at`을 원보고서 날짜로 당기지 않는다.
- 후속: T-18 실행 리포트에 "정기 기간 밖 접수 보고서 수·목록"을 추가(접수번호와 basis_date만으로 계산, 추가 호출 없음). T-34에서 integrator가 공시검색으로 정정 여부를 표본 확인 → T-35에서 확정(같은 basis_date의 더 늦은 정정본을 "다음 보고서"로 보는 규칙 후보, 매핑 6.1). report_name은 F-03 합성값("사업보고서 (YYYY.MM)")을 유지하고 "[기재정정]"을 추측으로 붙이지 않는다.

### 13.7 Neo4j 관련 결정 (T-17 비고의 integrator 요청, 원래 T-23 항목 중 T-34 선행분)

1. **D-56 채택**: `HOLDS_SHARES`와 M2 관계 4유형의 `relation_id`에 관계 유니크 제약. v0.1.0의 `holds_shares_relation_id` 일반 인덱스는 DDL 첫 문장 `DROP INDEX ... IF EXISTS`로 제거(기존 DB 마이그레이션 겸용). 이유: 빈 DB 첫 적재 O(n²) 위험 제거(D-56 실측), 2.5의 "중복 relation_id를 덮어쓰지 않음"을 DB 수준에서도 보장, Community 지원 실측(T-05). `resampleOutdatedIndexes` 대안은 쓰지 않는다.
2. **APOC 대체**: kind·market별 고정 레이블 질의(매핑 4.2). 동적 레이블 문법은 미확인이라 쓰지 않음.
3. **Enterprise 제약 금지 명시**: 키·존재·타입 제약 없음, 필수 속성은 F-09 Python 검사(매핑 4.1).
4. **cjk 짧은 질의**: 종목코드 정확 조회 → 이름·별칭 정확 일치 → 전문검색 점수 순(동점 시 이름 길이·ID) → 1자 질의는 CONTAINS(매핑 4.3).
5. **01N51/01N52**: 결과 무영향. 드라이버에서 UNRECOGNIZED 분류만 끔. M2 유형 제약 생성으로 알림이 사라질 것으로 예상(미확인, integrator 확인)(매핑 4.4).
- T-23의 나머지(픽스처 기준 Cypher CQ 실행 피드백 반영)는 그대로 T-23에 남는다.

### 13.8 영향 기능과 후속 작업

| 대상 | 내용 | 담당 |
|---|---|---|
| F-03 (T-18) | `config/share_class_map.yaml`·`holder_role_map.yaml`를 부록 A·B의 yaml 블록으로 교체하고 `provisional: false`. 실행 리포트에 매핑 미적용 값, LARGEST 0명 보고서 목록, 정기 기간 밖 접수 보고서 수 추가. 기존 T-16 표본 재집계로 부록 A·B 표와 결과가 같은지 단위 테스트 | programmer |
| F-08 (T-20, doing) | 해소 후 합산(매핑 2.5) 구현 + 테스트(타법인출자 반복 지분율·행별 지분율·None 혼합, 최대주주현황 같은 이름 2행, 꼬리표만 다른 이름). 완료 조건 "relation_id 중복 0건(중복 시 오류 중단)"은 **합산 후** 검사로 해석. 보유자가 해소 후 피출자와 같은 엔터티가 되면(자기주식 등) 그 행은 관계로 만들지 않고 리포트 | programmer(opus) |
| F-09 (T-09 done → T-09a에 묶거나 신규 작업, T-34 전 필수) | `schema.py` DDL을 매핑 4장 v0.1.1로 교체(DROP 마이그레이션 포함, `RELATION_UNIQUE_DDL` 사용, `EXPECTED_*` 갱신), 입력 내 relation_id 중복 거부, `source_row_count` 속성 통과(INTEGER), 4.2 레이블 질의 확인 | programmer |
| F-00 (선택) | `Relation.props`에 `source_row_count`(int, ≥2, 선택) 주석. 공식·함수 변경 없음 | planner 문서 / programmer |
| F-10 (M2) | `source_row_count` → `kg:sourceRowCount` 내보내기 | - |
| F-11 | 4.3 검색 순서, 4.4 알림 설정, LARGEST 복수 전제 | programmer |
| integrator | `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches` 기대값 갱신(문장 15개, 제약 7, 인덱스 14, v0.1.0 인덱스가 있는 DB에서 2회 실행 성공), M2 유형 제약 후 01N51/01N52 소멸 여부 확인, T-34 전 적용 | integrator |
| planner | 02_features 3장 U-01·U-02·U-06·U-07 해소 표시(U-04는 메모 추가, T-35 유지), 0.4 `props`에 `source_row_count`·book_value_krw "원 단위 확정" 주석, F-08 설명·완료 조건에 합산 규칙(매핑 2.5) 참조 추가, F-03 완료 조건에 LARGEST 0명 보고서 목록·정기 기간 밖 접수 수 | planner |

## 14. T-20·T-18 후속 결정 (v0.1.2, 2026-12-02)

입력: T-20 programmer 보고(share_class_from_name 옵션, corpCode 이름표 후보, UNR 정리명), `docs/reports/t20_trial_findings_session2.md`(중복 relation_id 154행/76그룹 원인 분해, FUZZY 오답 3건), `docs/reports/t18_f03_full_collection.md`(T-18 전체 수집, programmer 매핑 요청), T-18 원응답 캐시(`data/raw/dart/{hyslrSttus,otrCprInvstmntSttus}` 중 T-18 대상 FY2025 2,710사·FY2022 2,732사) 재집계. DART·Neo4j 호출 0. 이전 세션 작업(중단, 결정 번호 D-74~D-76으로 적혀 있었음)은 D-74가 사용자 결정(모델 변경)에 쓰여 **D-75~D-78로 번호만 바꿔** 이어받았다.

### 14.1 결정 요약

| 결정 | 내용 | decisions.md | 스키마·문서 영향 |
|---|---|---|---|
| 피출자명의 주식 종류 → share_class | **켠다**(T-30부터 F-08 기본값 true, 옵션은 남김). 타법인출자현황 행은 이름에 종류 표기가 있을 때만 share_class, 없으면 None(CR-01의 "투자 행 None"을 "표기 없으면 None"으로 좁힘). 스냅샷 키에 출처 구분(`holder_role` 유무) 추가 | D-75 | `kg:shareClass` 정의, `neo4j_mapping.md` 2.3·2.6·5.2, CQ-01·CQ-08(cypher·rq), 0.5절(CR-11). SHACL 변경 없음 |
| corpCode 이름표(약 12만)를 해소 후보로 + `entities/dart_directory.jsonl` | **조건부 승인**(14.3) | D-76 | 스키마 없음. F-08·F-09·T-34 입력 파일 추가 |
| UNR ID 이름 인자 | **정리명**(각주·상태·주식 종류 꼬리표 제거) | D-77 | `neo4j_mapping.md` 2.6-2. ID 공식 불변 |
| PER 동명이인 | 정리명 기본, 한 보고서 안 같은 정리명이 (relate, 각주) 조합 2가지 이상이면 이름키에 구분자 | D-78 | `neo4j_mapping.md` 2.6-3. ID 공식 불변. D-68 "동명이인 합산" 한계 대체 |
| U-06 T-18 전체 재확인 | D-66~D-71로 충분. 보완 2건: otr 서로 다른 지분율 합>100이면 최댓값, 완전 중복 행 1회 | D-79 | `neo4j_mapping.md` 2.5 |
| 매핑 표 갱신(T-18 요청) | share_class 8값 추가, LARGEST 표기 38개 추가 + 명시 RELATED 6개, ditto·열 어긋남 전처리, LARGEST 0명 보고서 fallback | D-80 | `config/*.yaml`(확정본), 부록 A.2·B.2, `neo4j_mapping.md` 2.7 |

### 14.2 D-75 판단 근거 (피출자명 주식 종류)

- 끄면 "롯데칠성음료 보통주"(45)와 "…우선주"(21.14)가 D-68 합산으로 66.14가 된다. 보통·우선 지분율의 합은 의미가 없고(D-35가 보통주만 합산하는 이유와 같다), 상한 100이 걸린 사례도 생긴다.
- **T-18 전체 수치**(타법인출자현황 FY2025 29,946행·FY2022 32,156행, `clean_name` 기준): 이름에 종류 표기가 있는 행 FY2025 578(COMMON 245 / PREFERRED 278 / OTHER 55), FY2022 555(189 / 339 / 27) — 약 1.8%. 끄면 같은 relation_id 입력 그룹 FY2025 173·FY2022 172(합>100 15·22), 켜면 70·79(합>100 6·4). 끄는 쪽은 서로 다른 종류의 지분율을 더하는 그룹이 100개 이상 생긴다.
- 명세 충돌 해소: "타법인출자현황 행은 share_class 없음"(CR-01)은 API에 종류 필드가 없다는 사실에서 나온 규칙이었다. 원문 이름에 종류가 적혀 있으면 그것을 쓰는 편이 원문에 더 충실하다. SHACL은 shareClass를 최대주주현황 행에만 *요구*할 뿐 타법인출자 행에 *금지*하지 않으므로 변경 불필요.
- 부작용과 대응: 이름 유래 COMMON 행이 같은 쌍의 상대 회사 최대주주현황 COMMON 행과 스냅샷 그룹이 합쳐져 한쪽이 숨는다(6.3 평행 출처 원칙 위반). → 키에 출처 구분 추가. 새 속성 없이 `holder_role` 유무로 판정. 예시 데이터 기대 결과 26/26 그대로, 회귀 검사 1개 추가(validate.py: 타법인출자 행에 COMMON을 붙여도 CQ-01 라온홀딩스 2행 유지).
- CQ-02는 최대주주현황 행만 보므로 무영향. 경로 질의(CQ-03~05)는 평행 엣지를 모두 펼치므로 무영향(보통·우선 엣지가 둘이면 경로가 늘 수 있음 → DISTINCT 노드열 규칙 그대로).
- relation_id: share_class가 relation_id 입력(CR-02)이라 켜면 해당 행의 relation_id가 끈 경우와 다르다. 실데이터는 아직 적재 전(T-34)이므로 재적재 비용 없음. T-30 이후에 켜고 끄기를 바꾸면 실데이터 초기화 후 재적재.
- `(우1,2)` 확인 완료: 각주가 아니라 상장 우선주 표기(T-18 원문 `솔루스첨단소재(우1,2)(주6)(주7)`, `솔루스첨단소재㈜(우1)(주5)`). `_SC_PREF_RE` 동작이 맞고 `names.py` 모듈 주석만 고친다.

### 14.3 D-76 조건 (corpCode 이름표)

해소율 근거(T-20 표본 7,799 RawRelation): 끝점 해소율 master만 9.2% → 이름표 포함 44.7%(피출자 43.2%, 해외명 제외 58.9%). 이름표 없이는 비상장 피출자 대부분이 UNR: 노드가 되어, 서로 다른 상장사가 같은 비상장사를 다른 표기로 적으면 UNR: ID가 달라 CQ-08(비상장 Z의 공동 출자 상장사)·경로 질의가 끊긴다. 이름표 엔터티는 corp_code ID라 표기가 달라도 한 노드로 모인다.

1. 엔터티는 F-02 `build_entities`로 만든다(entity_id = corp_code, F-02와 같은 모양) → 나중에 F-02가 비상장까지 적재해도 같은 ID로 MERGE된다. master(4,023)와 겹치면 master가 우선, 파일에는 master에 없는 것만(T-20 구현이 이미 그렇게 함).
2. 이름표 후보는 **EXACT·ALIAS(엄격 키·별칭·변형 키 완전 일치)만**. **FUZZY는 master 후보에만**(`--fuzzy-pool master`를 T-30 기본값으로; 현 `FuzzyParams.pool` 기본 `all`은 바꿀 것). 12만 후보에 유사도를 쓰면 접두·포함 차이 오답(SESK→에스케이에스이, 이엔에스시스템→엔에스시스템)이 늘고, 이득은 표본 FUZZY 48건(해소분의 약 2%)뿐이다. `all`로 바꾸려면 T-32 검수에서 DIRECTORY·FUZZY 정확도 근거가 필요.
3. 같은 키에 후보가 2개 이상이면: 법인 형태가 같은 후보가 1개면 그것, 상장사가 정확히 1개면 그것, 아니면 **UNR**(모호, 리포트에 후보 기록) — T-20 `_tiebreak` 순서와 같다.
4. 오답 방지: 영문 전용 이름은 이름표·변형 키를 쓰지 않음(T-20 `latin_master` 경로, 이미 구현), FUZZY 가드(키 길이 ≥ 6, 앞 2글자 일치, 숫자열 일치, 1·2위 격차 ≥ 0.05 — T-20 `FuzzyParams`)를 이 결정의 조건으로 확정. 이전 초안의 "변형 키 FUZZY 금지·최소 3/5자"는 T-20의 편집거리+가드 구현이 같은 오답 3건을 막으므로 이것으로 대체한다.
5. 해소 리포트·`Resolution`에 후보 출처(MASTER/DIRECTORY) 열. SC-03 200건 검수 표본에 DIRECTORY 해소분이 비율대로 들어가야 한다(층화 또는 비율 확인, T-30 시트).
6. 한계(문서화): corpCode는 현재 이름표라 FY2022 원문 이름이 그 뒤 다른 회사가 쓰게 된 이름이면 오매칭될 수 있다. 같은 이름의 비상장사가 여럿이면 3에 따라 UNR. 시점별 이름 이력은 M1 범위 밖.
7. F-09/T-34는 `entities/dart_directory.jsonl`을 다른 엔터티 파일과 함께 적재한다(market = F-02 규칙대로 UNLISTED, `:Listed` 없음). 없으면 끝점 없는 관계로 거부된다. 이름표 엔터티에 master에 없는 종목코드가 있으면(이론상 없음) UNLISTED로 두고 리포트.
8. 집계 영향: **SC-01**(분모·분자 = corp_cls Y/K/N 상장사 노드)은 이름표 엔터티가 전부 UNLISTED라 변하지 않는다. F-09 `coverage()`는 시장별 집계라 UNLISTED 수만 늘어난다(이름표 해소 엔터티 수를 별도 줄로 보고 권장). SC-02(관계 보유 상장사 비율)도 출자자 쪽이 상장사라 무영향. SC-03 해소율은 이름표 포함 수치를 주 수치로, master만 수치를 참고로 함께 보고.

### 14.4 D-77·D-78 UNR 정리명, PER 동명이인 (t20_trial_findings 2(d)(e) 재검토)

D-77 UNR: `make_unresolved_id(clean_name(raw).main)`. 같은 법인의 각주 변형(`경포올림픽카운티(주) (주1)`/`(주2)`)이 한 엔터티가 되어 CQ-08·경로에서 끊기지 않는다. 원문은 `resolve_report.csv`에 남는다. 법인은 이름이 같으면 같은 법인으로 보는 것이 일반적이고(다른 법인이면 이름 자체가 다르다), 각주는 법인을 구분하는 표기가 아니라 비고 참조다. 정리 함수 `clean_name` 규칙을 바꾸면 UNR:/PER: ID가 바뀌므로 바꾸기 전 architect 통지 + 실데이터 재적재(`neo4j_mapping.md` 2.6 머리말).

D-78 PER: 캐시 원응답으로 표본 3그룹과 T-18 전체를 봤다(`neo4j_mapping.md` 2.6 표본 판정·전체 수치).
- **합산하면 안 되는 사례가 있다**: 두산에너빌리티 박상현(특수관계인 131주 / 등기 임원 0→17,270주, 자사주 상여금)은 다른 사람으로 보는 것이 타당하다. 카카오 최용석 (주1)/(주2)도 비고(특수관계 해소 / 주식매수선택권 행사)와 기초 주식수가 달라 다른 사람이다. 따라서 D-68의 "같은 보고서 동명이인은 합쳐진다" 한계를 받아들이지 않고 분리 규칙을 둔다.
- 각주 차이만으로 같은 사람이라고 볼 수 없다(t20 보고 2(e)의 "같은 사람"은 정정): 카카오 사례처럼 각주 번호가 사람을 구분하는 데 쓰인다. 개인과 달리 법인(D-77)은 각주를 지운다.
- 구분 근거가 전혀 없는 경우(코오롱글로벌 김종하, 같은 relate·각주 없음)는 같은 사람으로 합산하고 리포트한다.
- T-18 전체: 한 보고서 안 같은 정리명 개인이 2행 이상인 그룹 FY2025 185·FY2022 196(대부분 보통·우선 등 종류가 달라 원래 별개 관계). 분리 규칙에 걸리는 그룹 FY2025 4(그중 1은 열 어긋남 보고서 — F-03에서 건너뜀, 매핑 2.7)·FY2022 2. 같은 종류 합산 그룹 1·5. 영향 범위가 작고 규칙이 결정론적이라 채택.
- 잘못 나누는 경우(같은 사람을 relate만 달리 적음, 예: 김병철 사내이사/임원)는 CQ-02에 같은 이름 2행으로 보일 뿐 보통주 합계는 같다. 잘못 합치는 것(다른 사람 지분을 한 사람에게 귀속)보다 덜 해롭다.
- PER: ID 공식(`make_person_id(filer + 이름)`)은 바꾸지 않는다 — 이름 인자에 구분자를 붙이는 방식이라 F-00 재작업이 없다. 구분자가 붙은 ID의 엔터티 `name_ko`는 구분자 없는 정리명(표시용).

### 14.5 D-79 U-06 T-18 전체 재확인

| 항목 | FY2025 | FY2022 | 비고 |
|---|---:|---:|---|
| 타법인출자현황 같은 보고서·같은 원문명 다중 행(그룹/추가 행/보고서) | 50 / 52 / 34 | 61 / 63 / 31 | T-18 report.json `u06_dup_investee`와 같음(T-18 문서의 "보고서" 수는 실제로는 그룹 수) |
| 같은 기준, F-08 정리명 + D-75 | 70 / 72 / 48 | 79 / 83 / 44 | 합산 대상(행의 약 0.25%) |
| ├ 지분율 반복(같은 값 → 그 값) | 30 | 27 | 예: 강릉엘앤디 50/50 |
| ├ 서로 다름(→ 합) | 37 | 43 | 분할 취득·투자목적별 |
| └ 그중 합>100 | 6 | 4 | 파라다이스호텔 부산 69.52/100, 북팔 93.92/71.43, 바른인천가좌PFV (3종)14.2/(4종)95, 코람코 리츠 32/90 등 |
| 최대주주현황 개인 같은 이름·같은 종류(분리 후 합산) | 1 | 5 | 황해령 의결권 없는 주식 2행 등 |
| API 응답 완전 중복 행 | 0 | 1 | 강윤근 본인 1,432,668주 2행 |

결론: 안 A(해소 후 합산, relation_id 공식 불변)로 충분하고 F-00 재작업 없음. 보완 2건(`neo4j_mapping.md` 2.5): (1) otr에서 서로 다른 지분율의 합이 100을 넘으면 행들이 지분을 나눠 가진 것이 아니므로(종류별·누계 비율 혼재) 100으로 자르지 않고 **최댓값**, (2) 모든 필드가 같은 행은 1번만 센다(그대로 합하면 지분 2배). 나머지 필드 규칙·`source_row_count`·F-09 중복 거부는 D-68 그대로.

### 14.6 D-80 매핑 표 갱신 (T-18 programmer 요청)

부록 A.2·B.2와 `neo4j_mapping.md` 2.7. 요약: stock_knd 매핑 미적용 92→16행(FY2025)·116→1행(FY2022), LARGEST 0명 보고서 138→2·152→4. 스키마 값 집합 변경 없음(D-66/D-67 확정본 갱신). yaml의 새 키 `ditto_marks`, `fallback_first_row_if_none`은 현 로더가 무시하므로 **F-03 코드 반영(T-18a) 전까지는 목록 추가분만 효과**가 있다. 반영 후 T-18 산출물은 원응답 캐시로 재생성(DART 호출 0 — 재개 기능이 완료 회사를 건너뛰지 않도록 `.parts` 재생성 경로 필요).

### 14.7 영향과 후속

| 대상 | 내용 | 담당·작업 |
|---|---|---|
| F-03 | (a) `ditto_marks` 처리(nm ditto → 앞 행 nm·relate, stock_knd ditto → 앞 행 값, relate만 ditto → RELATED_PARTY), (b) `column_shift` 건너뛰기, (c) LARGEST 0명 fallback + 리포트 `largest_inferred_reports`, (d) 캐시로 FY2025·FY2022 산출물 재생성(호출 0 확인), (e) 단위 테스트: 부록 A.2·B.2 값, ditto 3종, fallback 적용/미적용, 재계산 수치(0명 2·4, 미적용 16·1행) 재현 | programmer, **T-18a 신설**(T-19 QA 전) |
| F-08 | share_class_from_name 기본 true, `FuzzyParams.pool` 기본 master, 2.6 규칙(UNR 정리명, PER 동명이인 분리 → 그 뒤 2.5 합산), 2.5 보완(otr 합>100 최댓값, 완전 중복 1회), 14.3 조건(후보 출처 열, SC-03 표본 비율), `names.py` 주석 `(우1,2)` 정정. 테스트: 두산에너빌리티 박상현 2명·카카오 최용석 2명·김종하 1명 합산·두산 박상현 1명 2관계, "롯데칠성음료 보통주/우선주" 2관계, 파라다이스호텔 부산 69.52/100 → 100, 북팔 → 93.92, 강윤근 중복 1회 | programmer, **T-20 보완**(T-30 전) |
| F-11 (`query/service.py` `_SNAPSHOT`) | 그룹 키에 `r.holder_role IS NOT NULL` 추가(5.2). 현재 코드는 `(t, s, e, sc)`만 — T-15 FAIL 재작업(T-14)에 포함. F-12가 같은 키를 쓰면 동일 | programmer, T-14 |
| F-09 / integrator (T-34) | `entities/dart_directory.jsonl` 적재 대상에 추가, coverage에 이름표 엔터티 수 별도 줄 | integrator T-34 |
| F-00 (`src/kgraph/common`) | **변경 없음**. ID 공식·모델 필드 그대로(share_class는 기존 props 키, PER/UNR은 이름 인자만). planner 확인 필요한 공통 계약 변경 없음 | - |
| planner | 0.4 `props.share_class` 주석("타법인출자현황 행은 피출자명에 종류 표기가 있을 때만", CR-01 좁힘), 0.5 스냅샷 키에 출처 구분(CR-11), 0.4 PER:/UNR: 주석에 "이름 인자는 F-08 정리명, 동명이인 구분자(매핑 2.6)", F-08 설명에 corpCode 이름표 후보·`dart_directory.jsonl` 출력·FUZZY는 master만, F-09 입력 파일 목록, F-03 완료 조건에 ditto·fallback 리포트 | planner |

## 15. T-35 실데이터 결정 (v0.1.3, 2026-12-03)

입력: `docs/reports/t34_report.md` 4·8~11절(T-34 실데이터 적재, 7687), `docs/reports/t30_report.md`, DART 원응답 캐시(읽기만), Neo4j 7687 **읽기 전용** 질의(도구 `ontology/tools/t35_probe.py`, `t35_cq_profile.py` — READ 세션, 쓰기 키워드 거부, 7687 외 URI 거부). DART 호출 0, 7687 쓰기 0. 상세 근거와 질의 `docs/reports/t35_report.md`, 결정 D-109.

### 15.1 결정 요약

| 항목 | 결정 | 근거(실측) | 스키마 영향 |
|---|---|---|---|
| U-04 (a) 같은 기준일 접수본 2개 | **규칙 후보 채택**: 범위 키 안 보고서를 (basis_date, rcept_no) 순서로 보고 바로 다음 보고서의 접수일로 닫음 | 해당 범위 키 5개(3사), 32쌍·64관계 전부 값 동일. 적용 시 원본 32건 valid_to 앞당김, 평행 쌍 32 → 0, 그 밖 관계 불변 | 매핑 6장 규칙 변경, `kg:validTo` 정의 |
| validTo 하한 (U-04 조사 중 발견) | `valid_to = max(N.rcept_dt, disclosed_at)`, SHACL `disclosedAt <= validTo` | FY2022 172관계(6보고서)가 validTo ≤ disclosedAt(= 124, < 48) — v0.1.2 SHACL(`sh:lessThan`)로는 F-10 내보내기가 위반 | SHACL 완화, 매핑 6장 |
| 6.1 첫 항목 전제 | "응답당 rcept_no 1개"(T-16) 정정 → 실측 문구 | 10,894응답 중 90(84는 stlm_dt 다름, 6은 같음) | 문서 |
| U-04 (b) 정기 기간 밖 접수 | v0.1.1 유지(`disclosed_at` 당기지 않음, 커버리지 감소 한계) | FY2025 532/277사, FY2022 684/376사, 거의 전부 최종본만 | 문서(수치 갱신) |
| U-04 (c) 정정 판별 | 불필요 — (a)(b)가 판별 없이 정해짐. DART 호출 0 | 캐시에 보고서명 없음. 필요 시 617~3,062회(M2 이후, 사용자 확인) | 없음 |
| R-1 범위 밖 지분율 5행 | **(나)**: F-03이 share_ratio를 None으로, 행 목록 보존. F-09 거부는 마지막 방어선 유지 | 5행 모두 UNR 피출자, 합산 그룹 아님, 보유 사실·주식수·장부가는 유효 | 매핑 2.3 문구. SHACL 불변 |
| D-85 (a) 열 어긋남 복구 | 불필요(M1·M2 기본) | 1사·8행(에이직랜드), CQ-02 빈 결과(낡은 값 노출 없음), 사례 1건 규칙의 오적용 위험 | 매핑 2.7-2 문구 |
| D-85 (b) 원천 행 다이제스트 | 불필요(D-85 미도입 유지) | T-30 완전 중복 10행 중 값 있는 행 1(강윤근, 실제 중복) | 없음 |
| 실데이터 Cypher | CQ-09만 수정(인덱스 사용). 경로 질의는 유지, 성능 판정은 T-38 | 15.3 | CQ-09 질의 |
| R-5 알림 | 매핑 4.4에 기록(01N52 빈 DB 1건, 01N50, 03N90 배치당 1건), 조치 없음 | T-34 9절 | 문서 |

### 15.2 U-04 규칙의 이유

- "같은 기준일의 더 늦은 접수본"은 정정이든 재제출이든 **그 접수일 시점의 최신 공시**다. 앞 접수본에만 있던 행은 정기 다음 보고서에서 사라진 행과 같은 뜻(처분·해소 또는 정정으로 삭제)이므로 기존 규칙과 한 줄로 합쳐진다. 따라서 정정 판별(보고서명)이 필요 없다.
- 누수 없음: 앞 접수본 관계는 뒤 접수본이 접수된 날 닫히고, 뒤 접수본 관계는 그날부터 보인다(공시 시점 기준). 기본 규칙과 같은 성질이다.
- 순서 키로 `rcept_dt`가 아니라 `rcept_no`를 쓰는 이유: 같은 날 접수본 2개도 순서가 정해진다(접수번호 = 접수일 + 일련번호). 같은 날이면 앞 접수본은 하한 규칙으로 빈 구간이 된다(그날 이미 대체됨).
- 대안 기각: (i) 현행 유지 — 과거 as_of의 경로·집계에서 같은 사실이 엣지 2개로 세어짐(32쌍). (ii) 적재 전에 앞 접수본 행을 버림 — 2023-03~2023-08 사이 as_of에서 그 회사 관계가 사라져 누수 없는 정보가 줄고, 근거(앞 접수본 rcept_no)도 사라짐.

### 15.3 실데이터 Cypher 피드백 요약 (`docs/reports/cq_cypher_feedback.md` T-35 절)

- 단건 질의(CQ-01/02/06/07/08)는 모두 유니크 인덱스에서 시작, db hits 10~10,366, 계획상 문제 없음. CQ-09는 `peer:Listed`가 `:Entity` 인덱스를 못 타 레이블 스캔 + CartesianProduct → `peer:Entity:Listed`로 수정(db hits 6,771 → 2,228, 결과 동일).
- 경로 질의: 관계 가시성 조건은 확장 안으로 들어가지만 중간 노드 조건(개인·허브)은 경로 생성 뒤 적용 → 허브 제외는 결과 행을 절반 가까이 줄이지만 db hits는 거의 그대로. CQ-04(4홉, 방향 무시)는 연결 많은 쌍에서 db hits 1,380만·수 초(참고값). QPP 변형은 결과 동일·db hits 1/4이지만 시간 이득이 일관되지 않아 채택하지 않음(매핑 5.1). SC-05 판정은 T-38.
- 허브 기준(D-105)이 잡지 못하는 들어옴 위주 비상장 노드(공제조합)가 CQ-05 MIXED 경로를 부풀림(현대건설 1,050 → 322행) → pm에 허브 기준 보완 검토 요청(스키마 변경 아님).

### 15.4 영향 기능과 후속 작업

| 기능 | 영향 | 바뀌는 동작 | 재작업 |
|---|---|---|---|
| F-09 | 있음 | `compute_valid_to`: 보고서 단위 (basis_date, rcept_no) 순서, 같은 기준일 뒤 접수본으로 닫기, `max(…, disclosed_at)` 하한. 매핑 6장 단위 테스트 기준 | **필요**(programmer + 단위 테스트) → integrator 7687 재계산(`--all` 멱등 재실행으로 충분: relation_id 불변, valid_to 전체 재계산. 예상 값 변경 80건 = U-04 32 + 하한 48, 열림/닫힘 수 불변) |
| F-03 | 있음 | `_ratio`가 0~100 밖이면 None 반환(anomaly 건수 유지 + 행 목록) | **필요**(R-1 (나)) → 캐시로 재정규화(DART 0) → F-08 재실행 → 재적재(관계 98,907 → 98,912, rejected 0). F-09 재계산과 한 번의 재적재로 묶는 것을 권장 |
| F-08 | 없음(코드) | 입력 5행의 share_ratio가 None이 됨 — 산출물 5행만 바뀌어야 함(나머지 md5 동일 확인) | 재실행만 |
| F-11 | 경미 | `get_industry_peers`의 `peer:Listed`를 `peer:Entity:Listed`로(결과 동일, 인덱스 사용) | 선택(권장, 비차단) |
| F-12 | 없음 | 질의 규칙 불변. 과거 as_of(2023-08~2026-03)에서 3사 경로 중복 엣지 감소 | 없음 |
| F-28 / T-36 | 경미 | 기본 as_of 골든 결과 불변(64관계 이미 닫힘). 3사(01011526·01098792·01494118)를 지나는 과거 as_of 골든, R-1 5관계(UNR 피출자: 신한은행·알에프텍·산일전기·대상홀딩스), 에이직랜드 CQ-02는 피하거나 재적재 후 갱신 | T-36 담당 확인 |
| F-10 (M2) | 있음 | SHACL `disclosedAt <= validTo` | 구현 시 반영(아직 코드 없음) |
| F-00 | 없음 | ID 공식·모델 필드 불변 | 없음 |

## 16. M2 스키마 (v0.2.0, 2026-12-06)

입력: `docs/01_prd.md` 7장 CQ-10~17, `docs/03_milestones.md` v0.1.4 M2, `docs/02_features.md` v0.2.7 F-04·F-05·F-07·F-10·F-14~F-16·F-24·F-29, `docs/reports/05_m2_prep_report.md`, D-150~D-166(특히 D-161 Q3 (a)·Q4 (b)·Q7 (a)→(b) 대체·Q9 (b)·P-1). DART 호출 0, Neo4j 사용 0(7687·7688 모두). 작업 보고서 `docs/reports/06_m2_schema_report.md`.

**상태: 스키마 확정 초안.** TTL·SHACL·예시·SPARQL은 검증 완료(16.14). Cypher(CQ-10~17)는 **미실행 초안**이고, 0.4절 반영(CR-12~CR-19, 16.12)은 planner 몫이다. 키 의존 기능(F-07·F-15·F-16)의 실데이터 확인 결과(공정위 응답의 법인등록번호 유무, 실제 섹션 표 형태)에 따라 v0.2.x 보완이 있을 수 있다.

### 16.1 결정 요약

| 항목 | 결정 | 근거 절 |
|---|---|---|
| 하위 호환 | M1 클래스·속성·ID 공식·CQ-01~09 질의와 기대 결과 **불변**. M2는 선택 속성·새 클래스 추가만 | 16.11 |
| LLM 출처 | `kg:ExtractionActivity` ⊑ `prov:Activity`(모델·프롬프트·후처리 버전) + 관계 `kg:extractedBy` ⊑ `prov:wasGeneratedBy`. 근거에 `kg:sectionId`·`kg:sourceTextSha1` | 16.2 |
| 금액 | `amountOriginal`(원래 통화) + `currency`(ISO 4217) + `amountKrw`(KRW일 때만, 환산 없음) + `amountBasis`(LIMIT/BALANCE/UNSPECIFIED) | 16.3 |
| 채무보증 ↔ 신용보강 경계 | 채무보증은 `GuaranteeRelation`만. 신용보강 `enhancementType` = DEBT_ASSUMPTION / FUNDING_SUPPLEMENT / COMPLETION_GUARANTEE / OTHER | 16.3 |
| 거래 비중 | `salesRatio`(공급사 공시)와 `purchaseRatio`(매출처 공시)를 분리 | 16.4 |
| 기업집단 | 비지정 집단 포함으로 정의 확장, 동일인 이름·지정 구분은 집단 속성(최신값), 출처 2종(공정위·사업보고서) 평행 | 16.5 |
| 재무 | `FinancialFact` ID `fin:`+sha1[:16], 6계정 SKOS, 당기 값만, 시점은 `disclosedAt`만 | 16.6 |
| CQ-17 | 노출 = 출자 장부가액 + X 자신이 공시한 KRW 보증 합계, 분모 = 보이는 최근 사업연도 자기자본 | 16.7 |
| 스냅샷·valid_to | M2는 **보고서 단위 스냅샷**(출처별 최신 보고서 행 전부). valid_to: DART_DOC은 M1 규칙 + "추출 1건 이상 보고서만 다음 보고서", 공정위는 다음 지정년월(완전 수집일 때만) | 16.8 |
| C-6 매니페스트 | 스키마에 넣지 않음(운영 데이터 계약, 형식은 T-51) | 16.9 |
| FIBO | 하위 클래스 추가 없음. 공급·통화금액·동일인에 relatedMatch, 보증은 closeMatch 유지 | 16.10 |

### 16.2 LLM 추출 출처와 SC-09 검증 (CQ-15)

> [v0.2.2] 규칙으로 추출한 관계도 추출 활동과 같은 근거 조건을 갖는다. 활동의 버전, ID 공식, SHACL 조건은 17장이 우선한다.

모델

```
관계(kg:Relation, method=LLM) ──kg:extractedBy──▶ kg:ExtractionActivity (modelId, promptVersion, pipelineVersion)
        │
        └─kg:hasEvidence──▶ kg:Evidence (sourceType=DART_DOC, rceptNo, filer, sectionId, docLocator, snippet, sourceTextSha1)
```

- **추출 활동 = (모델, 프롬프트 버전, 후처리 버전) 설정 1개**. ID `ext:` + sha1(`model_id|prompt_version|pipeline_version`)[:16]. 실행(run) 단위가 아니라 설정 단위로 둔 이유: CQ-15가 묻는 것은 "어떤 모델·프롬프트로 나온 값인가"이고, 같은 설정의 재실행은 F-15 캐시로 같은 결과를 낸다. 실행별 토큰·비용은 F-15 리포트에 남기고 그래프에는 넣지 않는다(과설계 금지).
- `pipelineVersion` = F-16 후처리(단위 정규화·해소·confidence 계산) 버전. 같은 LLM 응답도 후처리가 바뀌면 값이 달라지므로 함께 기록한다.
- confidence는 관계에 하나(~~= LLM confidence × 해소 점수, F-16 (4)~~ [v0.2.1 보완 1, T-98] = LLM confidence × 해소된 끝점 점수의 최솟값(해소된 끝점이 없으면 1), 미해소·PER·ANO 끝점은 곱하지 않음 — 16.16). LLM 원래 confidence를 따로 둘지는 F-29 평가 뒤 필요하면 추가.
- SHACL: method=LLM 관계는 `extractedBy` 정확히 1개, 그 밖 method는 0개(정형 API 관계에 LLM 출처가 섞이지 않게). LLM 관계의 근거는 모두 DART_DOC이고 `sectionId`·`sourceTextSha1`·`snippet`이 있어야 한다.
- F-16 (6) "정형 API와 겹치면 정형 API 우선, LLM은 evidence만 추가": 이때 관계는 STRUCTURED_API이므로 `extractedBy`를 붙이지 않는다. 추가된 DART_DOC 근거에는 `sectionId`·`sourceTextSha1`을 그대로 채운다(SHACL은 선택으로 검사). 어느 추출 설정에서 왔는지는 이 경우 잃는다 — M2 CQ에 필요 없어 받아들인다.

**SC-09(근거 원문 일치) 검증 방법** — 스키마가 보장하는 재현 경로
1. 근거의 `rceptNo` + `sectionId`로 F-05 원문 캐시에서 섹션을 찾고, F-14와 같은 청크 규칙으로 청크를 다시 만든다.
2. 청크 원문(UTF-8)의 SHA-1이 `sourceTextSha1`과 같은지 본다(다르면 원문·청크 규칙이 바뀐 것 → 불일치로 집계, 검증 불가).
3. 공백·줄바꿈을 정규화한 `snippet`이 정규화한 청크 원문의 부분 문자열인지 본다. 500자를 넘는 발췌는 **말줄임표 없이 앞 500자로 자른다**(말줄임표를 붙이면 부분 문자열 검사가 깨진다).
- `docLocator`는 사람이 보는 위치 설명(예: `XI.3 채무보증 내역 표 2행`), 기계 검증은 `sectionId` + `sourceTextSha1`로 한다. F-16 완료 조건 "doc_locator에 섹션 ID 포함"은 그대로 둔다(중복이지만 표시용).

M1 Evidence와의 호환: 새 속성 2개는 선택(정형 API 근거에는 없음). `kg:Evidence` 클래스·`evidenceId` 공식·SHACL M1 규칙은 그대로다.

### 16.3 금액, 채무보증 ↔ 신용보강 경계 (CQ-10·11·14·17)

| 속성 | 타입 | 규칙 |
|---|---|---|
| `kg:amountOriginal` | xsd:decimal | 원래 통화 금액. 공시 단위(천원·백만원·억원·천달러 등)를 곱해 통화 1단위로 바꾼 값 |
| `kg:currency` | 문자열, ISO 4217 | `amountOriginal`과 항상 짝(SHACL) |
| `kg:amountKrw` | xsd:integer, 원 | `currency = KRW`일 때만, `amountOriginal`과 같은 값(SHACL). KRW인데 없으면 경고 |
| `kg:amountBasis` | LIMIT / BALANCE / UNSPECIFIED | 한도와 잔액(실행액)이 다르면 BALANCE 1건만(위험 노출에 가까운 값). 금액이 있는데 기준이 없으면 경고 |
| `kg:creditorName` | 문자열 | 채권자 원문. 엔터티로 해소하지 않는다(금융기관 해소는 M2 CQ에 필요 없음) |
| `kg:startDate` / `kg:endDate` | xsd:date | 계약 기간. `basisDate`(공시 기준일)·`validTo`(공시 시점 모델)와 별개. start ≤ end |

- **환율 환산을 하지 않는 이유**: 기준 환율(기준일? 공시일? 매매기준율?)이 정해지지 않았고, 환산값을 저장하면 출처가 공시가 아닌 값이 근거처럼 보인다. 외화 보증은 CQ-10에 원래 통화로 나오고, CQ-17 합계에서는 빠지며 건수(`foreignGuaranteeCount`)로 따로 알린다. 환산 정책은 사용자 확인 항목(보고서 6장).
- **경계 규칙**: F-15 출력 `enhancement_type`의 "채무보증"은 `GUARANTEES`로, "채무인수·자금보충·책임준공·기타"는 `CREDIT_ENHANCEMENT` + 영문 코드로 F-16이 매핑한다(CR-12). 신용보강에 `enhancementType` "채무보증"이 오면 SHACL 위반. 이렇게 나눈 이유: 상법·공시상 채무보증은 별도 표(사업보고서 "채무보증 내역")로 공시되고 FIBO `Guaranty`와 정렬되는 반면, 자금보충·책임준공은 조건부 의무라 금액 의미가 다르다(합산하면 과대). CQ-17은 채무보증만 더한다.
- `enhancementType`을 SKOS가 아닌 문자열 + `sh:in`으로 둔 이유: 관계 1종 전용 작은 열거(6.6 규칙과 같음).
- 보증인 = 피보증인, 신용보강 제공자 = 수혜자는 SHACL 위반(자기 보증은 공시 오독).

### 16.4 거래 관계와 익명 거래처 (CQ-12)

- 방향은 항상 공급사 → 매출처(`SUPPLIES_TO`). X가 공급사면 상대 역할 CUSTOMER, 매출처면 SUPPLIER(CQ-12 `role`).
- **`salesRatio` vs `purchaseRatio`**: 공급사가 "주요 매출처 A사 32%"로 공시하면 `salesRatio` = 공급사 매출 중 비중, 매출처가 "주요 매입처 B사 45%"로 공시하면 `purchaseRatio` = 매출처 매입 중 비중. 분모가 다른 두 값을 한 속성에 넣으면 비교가 틀어지므로 분리했다(CR-13). F-15 출력은 `ratio_pct` 하나이므로 F-16이 공시 회사(filer)가 src면 salesRatio, dst면 purchaseRatio로 넣는다.
- 익명 거래처: `ANO:` + sha1(보고회사 corp_code + 원문명)[:12](CR-06, 불변). **주의**: 같은 회사가 해마다 "A사"라고 써도 실제 상대가 바뀔 수 있다. 같은 ID라고 같은 회사로 해석하지 말라는 문구를 클래스 정의에 넣었다. 실명 추정 금지(F-15 규칙)는 그대로.
- 금액(`amountKrw` 등)은 거래 관계에서도 선택으로 쓸 수 있다(매출액이 공시된 경우).

### 16.5 기업집단 — Q7 이중 경로와 해소 가정 (CQ-13)

**클래스·속성**
- `kg:BusinessGroup` 정의 확장: 공정위 지정 집단 + 사업보고서 "계열회사 현황"에만 나오는 비지정 집단. 지정 여부는 `kg:groupCategory`(CROSS_SHAREHOLDING_RESTRICTED 상호출자제한 / DISCLOSURE_SUBJECT 공시대상 / NOT_DESIGNATED / UNKNOWN).
- `kg:controllingPersonName`: 동일인 이름. 동일인이 개인이면 `kg:Person` 엔터티를 만들지 않는다 — 공정위 자료에는 개인 식별자가 없고, 지분 관계(M1)의 PER: ID(보고회사 범위 이름)와 같은 사람인지 확정할 수 없다. 동일인이 법인이면 이름만 두고 해소는 하지 않는다(필요 시 M3). FIBO `DomesticUltimateParent`와는 relatedMatch(FIBO는 지배 법인, 우리는 공정위 규제 개념).
- 동일인·지정 구분은 **집단 노드의 최신값**(엔터티 속성은 시점 무관, 0.5절과 같음). 연도별 지정 이력은 `GroupMembership` 스냅샷의 `basisDate`로 본다.
- 집단 ID(CR-16): 공정위 집단코드가 있으면 `GRP:` + 코드, 없으면 `GRP:NAME-` + sha1(정규화 집단명)[:12]. 비지정 집단이 나중에 지정되면 두 ID가 생길 수 있어 F-08 별칭 보정으로 합친다.

**출처 2종 (D-161 (3))**

| 경로 | 근거 | method | 날짜 | 소속 회사 |
|---|---|---|---|---|
| (a) 공정위 OpenAPI | FTC_API, `apiEndpoint`(필수, SHACL) = `appnGroupSttusList`/`affiliationCompSttusList`, `docLocator` = 요청 파라미터(경고 수준 필수) | STRUCTURED_API | basisDate = disclosedAt = 지정년월 1일 | 상장·비상장 전부(공정위 목록) |
| (b) 사업보고서 계열회사 현황 | DART_DOC + `sectionId`·`sourceTextSha1` | LLM | 사업보고서 기준일·접수일 | 보고회사가 적은 계열사 |

- 두 경로는 **동시에 존재할 수 있다**(평행 출처). (a) 키가 있어도 (b)를 막지 않는다. CQ-13은 출처별 최신 스냅샷을 모두 내고 `sourceType`으로 구분한다. 어느 쪽을 실제로 수집할지는 D-161 (3) 전환 조건대로 pm이 정한다.
- method는 STRUCTURED_API 또는 LLM만(SHACL). RULE(예: 지분율로 계열 추정)은 M2에서 만들지 않는다.

**법인등록번호가 없을 때의 해소 가정** (05_m2_prep_report: 소속회사 응답의 법인등록번호 포함 여부 미확인, F-07 캔버스 첫 단계에서 확인)
1. **있으면**: 법인등록번호 → 마스터(`kg:corpRegNo`) 정확 일치. 단, DART `corpCode.xml`에는 법인등록번호가 없어 비상장사 마스터의 corp_reg_no는 기업개황(company.json) 수집분에만 있다 → 비상장 계열사는 법인등록번호가 있어도 이름 해소로 떨어질 수 있다.
2. **없으면**: 상장 계열사는 공정위 API의 법인등록번호 요청 필터(있는 경우)로 상장사별 확인 가능(상장사당 약 1회, 2,770회 수준 — 사용 여부는 F-07 캔버스에서 호출량과 함께 결정). 그 외는 F-08 이름 해소: EXACT·ALIAS는 마스터 + corpCode 이름표 범위, FUZZY는 상장 마스터만(D-76 조건과 같음).
3. 모호(동명 2개 이상)하거나 실패하면 `UNR:` 엔터티(`isResolved false`)로 남긴다. CQ-13은 `memberResolved`로 표시한다. 미해소 계열사가 많으면 D-161 (3)의 (b) 전환 조건(해소율 낮음)에 해당 — 해소율 기준은 F-07 캔버스에서 pm이 정한다.
4. 해소 결과(EXACT/ALIAS/FUZZY)는 소속 관계의 `confidence`에 반영한다(정형 API라도 FUZZY면 1 미만, CR-08과 같음).

**경로 탐색과의 관계**: `MEMBER_OF_GROUP`은 경로·노출 질의(CQ-03~05, F-12)에 넣지 않기를 권고한다(매핑 5.4). 집단 노드는 계열사 수십 개와 이어진 허브라 넣으면 같은 집단 계열사가 모두 2홉 이웃이 된다. M3 경로 확장 때 확정.

### 16.6 재무 사실 (CQ-16)

- 속성: `kg:factId`(`fin:` + sha1(`entity_id|fiscal_year|account|fs_div`)[:16], CR-15 — CR-09 해소), `kg:reportingEntity`, `kg:fiscalYear`, `kg:account` → `kgc-acct:{CODE}`(`kg:AccountScheme`), `kg:valueKrw`(xsd:integer, 원), `kg:fsDiv`(CFS/OFS), `kg:disclosedAt`, `kg:hasEvidence`.
- 계정 6개: REVENUE, OPERATING_INCOME, NET_INCOME, TOTAL_ASSETS, TOTAL_LIABILITIES, TOTAL_EQUITY. TOTAL_EQUITY는 **연결이면 비지배지분 포함 자본총계**(DART 주요계정 "자본총계")임을 scopeNote에 적었다. CQ-17 분모도 이 값이다.
- **당기 값만 저장**: DART 주요계정 응답에는 전기·전전기 값도 있지만, 같은 (회사, 연도, 계정, 구분)에 공시가 여러 개 생기면 ID가 충돌한다. 3개년 추이(CQ-16)는 각 연도 보고서의 당기 값으로 만든다. 그 결과 FY2024 값은 FY2024 보고서 공시일부터 보인다(FY2025 보고서의 전기 값으로 당겨 보이지 않음 — 누수 없음).
- **시점**: `disclosedAt`만 쓰고 `basisDate`·`validTo`는 두지 않는다(SHACL maxCount 0). 정정 공시로 값이 바뀌면 같은 factId를 덮어쓴다 — 정정 전 값의 point-in-time 재현은 하지 않는다(M2 CQ에 필요 없음, M3 백테스트 한계로 기록).
- CFS 우선: CQ-16은 같은 (연도, 계정)에 CFS가 있으면 CFS, 없으면 OFS를 낸다(F-04 설명과 같음). 둘 다 저장해도 된다(factId가 다름).
- Neo4j `value_krw`는 기존 F-09 그대로 FLOAT, RDF는 integer(내보내기 때 변환). 적재 MERGE 키는 `fact_id` 하나로 바꾼다(매핑 4.2 — 기존 4속성 MERGE는 인덱스가 없어 건수 제곱으로 느려진다).

### 16.7 CQ-17 노출 비율

`ratio = (출자 장부가액 + 보증 금액) / 자기자본`, 모두 as_of에 보이는 값.

| 항 | 정의 | 이유 |
|---|---|---|
| 출자 장부가액 | X → Z `HOLDS_SHARES` 중 타법인출자현황 행(`holderRole` 없음)의 주식종류별 최신 스냅샷 `bookValueKrw` 합계 | 최대주주현황 행에는 장부가액이 없다. 주식종류별로 따로 있는 행은 합친다 |
| 보증 금액 | X → Z `GUARANTEES` 중 **X 자신이 공시한(filer = X) 최신 보고서** 행의 `amountKrw` 합계 | Z가 공시한 같은 보증을 더하면 이중 계산. 같은 보고서에 여러 건(채권자별)이면 모두 더한다 |
| 외화 보증 | 합계에서 빼고 `foreignGuaranteeCount`로 건수만 | 환산 안 함(16.3) |
| 신용보강 | 넣지 않는다 | 조건부 의무, 금액 의미가 다름(16.3). 필요하면 별도 컬럼으로 M3에서 |
| 자기자본 | as_of에 보이는 가장 최근 사업연도 TOTAL_EQUITY(CFS 우선) + 그 연도 | 분모 연도를 함께 내야 해석 가능 |
| ratio | 자기자본이 없거나 0 이하면 null | 자본잠식 회사의 비율은 의미가 없다 |

**비율 정밀도 계약**(2026-12-14, D-302, 영향 F-11·F-10·F-28, 스키마 버전 변경 없음)

- 질의와 서비스는 `ratio`를 **반올림하지 않고** 낸다. 자릿수를 줄이는 일은 화면 표시에서만 한다.
- `CQ-17.expected.json`의 `ratio`는 배정밀도(float64) 나눗셈 결과를 그대로 적는다(예: `0.03289473684210526`). 손으로 반올림한 값은 적지 않는다.
- Cypher와 서비스는 float64이므로 기대값과 **정확히 일치**해야 한다.
- SPARQL은 정수 나눗셈 결과가 `xsd:decimal`이고 자릿수가 엔진마다 다르다(rdflib는 유효숫자 28자리). 그래서 SPARQL 대조만 양쪽을 float로 바꿔 소수 9자리로 반올림해 비교한다(`validate.py`의 `norm`·`norm_exp`, RDF 내보내기 테스트의 `_normalize`). 이 반올림은 자료형 차이를 흡수하는 비교 방법이며 값의 계약이 아니다.

- `amountBasis`가 LIMIT과 BALANCE로 섞여 있어도 그대로 더한다(한 보고서 안에서 F-16이 행마다 하나만 고르므로 이중 계산은 아님). 한도 기준 합계는 실제 노출보다 클 수 있다 — 사용자 확인 항목(보고서 6장).

### 16.8 스냅샷 선택과 valid_to (M2)

**M2 보고서 단위 스냅샷**(CQ-10~14, 매핑 5.5)
- 그룹 키 = (rel_type, src, dst, 출처 키), 출처 키 = 주 근거의 `filer`, 없으면 `sourceType`.
- 그룹에서 보이는 관계 중 (basisDate, disclosedAt)이 가장 늦은 것 **전부**.
- 이유: M1 규칙(그룹당 1건)을 쓰면 같은 보고서에 같은 쌍의 행이 여러 개(채권자·한도가 다른 보증)일 때 하나만 남는다. M1은 (주식종류, 출처 구분)으로 행을 갈랐지만 보증·거래는 행을 가를 자연 키가 없다(채권자명은 원문 표기라 해마다 흔들림).
- 같은 출처의 더 새 보고서가 있으면 옛 보고서 행은 valid_to가 열려 있어도 숨는다 — 아래 보수적 valid_to 규칙의 보완.
- HOLDS_SHARES(CQ-01·02·08)는 M1 규칙 그대로(바뀌지 않음).

**valid_to**(매핑 6.2)
- DART_DOC(LLM): 범위 키 (filer, DART_DOC, rel_type), 순서·하한은 M1 6장과 같다. **다음 보고서 = 같은 범위 키로 추출된 관계가 1건 이상인 보고서**. 추출 0건 보고서로는 닫지 않는다(실제 소멸과 추출 실패를 구분할 수 없음). 대안 "섹션을 읽은 보고서면 0건이어도 닫음"은 F-14가 섹션 탐지 결과를 기록하게 되면 다시 검토(정확도는 오르지만 추출 누락이 곧 관계 소멸로 보임).
- FTC: 범위 키 (FTC_API, endpoint, rel_type), 다음 지정년월이 **완전 수집**(매니페스트 실패 0건)일 때만 그 1일로 닫는다.
- 예시: FY2022 보증(2023-03-27 공시)은 FY2025 보고서 접수일 2026-03-25에 닫힘, 2025-05 지정 소속은 2026-05-01에 닫힘(`examples_m2.ttl`).

### 16.9 C-6 매니페스트 — 스키마 매핑 불필요

판단: **매핑하지 않는다.** 이유 (1) 매니페스트가 답하는 질문("이 회사·연도·API를 수집했나, 결과가 무엇이었나")은 CQ에 없다. (2) 6장 valid_to 결과를 바꾸지 않는다 — 원인 분류에만 쓴다(D-153 (b), T-51 R5). (3) 그래프에 넣으면 회사 × 연도 × API 수만 개 노드가 생기지만 질의하는 기능이 없다. 스키마 쪽에서 필요한 최소 조건(상태, 관계 생성 행 수, 접수번호, F-07 지정년월 실패 여부)은 매핑 6.3에 적었고, 확정된 T-51 결과(02_features v0.2.8 F-03 "M2 확장", 상태 5종 OK·EMPTY·NOT_TARGET·SKIPPED·FAILED, D-167·D-169)가 DART 쪽 조건을 모두 충족한다. F-07(공정위) 매니페스트는 F-07 캔버스에서 같은 형식으로 요청한다. 매니페스트로 원인을 분류한 뒤 valid_to 규칙을 바꾸기로 하면 그때 architect가 6장을 개정한다.

### 16.10 FIBO 재검토 (master_2026Q3)

모듈을 GitHub 태그 `master_2026Q3`에서 내려받아 rdflib로 파싱해 IRI를 확인했다(M1과 같은 버전).

| 대상 | FIBO 용어 (확인) | 결정 | 이유 |
|---|---|---|---|
| 채무보증 | `fibo-fbc-dae-gty:Guaranty` ⊑ `Commitment`, `hasGuarantor`, `isGuarantorOf`, `hasGuaranteedAmount` | `closeMatch` 유지(하위 클래스 안 함), `guaranteedParty` relatedMatch `isGuarantorOf` | FIBO Guaranty는 약정 자체, 우리 클래스는 "어느 공시가 어느 기준일에 주장한 보증" 스냅샷. 하위 클래스로 두면 같은 약정의 연도별 스냅샷이 서로 다른 약정이 된다 |
| 신용보강(채무인수·자금보충·책임준공) | 대응 개념 없음 | 신규 유지 | 한국 PF 관행 |
| 공급 관계 | `fibo-fnd-pas-pas:Supplier`, `Customer`, `Seller`, `Buyer`, `sellsTo`, `buysFrom`, `Sale` | `kg:SupplyRelation` relatedMatch `Sale`, `supplier`/`customer` relatedMatch `sellsTo`·`Supplier`/`Customer` | FIBO는 역할·거래 1건은 있지만 "연간 공급 관계 + 매출 비중" n-ary 클래스가 없다. 11장 미확인 항목 해소 |
| 금액·통화 | `fibo-fnd-acc-cur:MonetaryAmount`, `hasAmount`, `hasCurrency` | relatedMatch | FIBO는 금액을 객체로, 우리는 관계 속성 리터럴(Neo4j 1:1). F-10이 필요하면 내보내기 때 객체를 만들 수 있다(스키마 변경 없이) |
| 동일인 | `fibo-be-oac-cctl:DomesticUltimateParent` | `controllingPersonName` relatedMatch | 공정위 동일인은 개인일 수 있고 규제 개념 |
| 계약 | `fibo-fnd-agr-ctr` (`Contract` 등) | 접두어만 선언, 정렬 없음 | 보증 계약 문서를 모델링하지 않음 |
| 재무 계정 | AccountingEquity 계정 클래스는 2026Q3에서 deprecated | 정렬 없음 | 안정된 FIBO 계정 어휘가 없다. 우리 6계정 SKOS로 충분 |
| 추출 활동 | 해당 없음 | PROV-O `prov:Activity` 재사용 | 출처 모델은 PROV-O가 표준(3.2) |

### 16.11 하위 호환과 이행

| M1 요소 | 변경 | 영향 |
|---|---|---|
| `kg:ShareholdingRelation`(HOLDS_SHARES)·속성·SHACL | 없음 | 없음 |
| `kg:Evidence` | 선택 속성 `sectionId`·`sourceTextSha1` 추가, FTC_API 근거에 `apiEndpoint` 필수(M1 데이터에 FTC 근거 없음) | M1 데이터 위반 0 |
| `kg:Entity`·ID 공식 | 없음(집단 ID 규칙만 추가) | 없음 |
| SHACL 경고 배치 | SPARQL 경고 제약을 경고 전용 도형으로 이동(M1 "정형 API 관계에 API 근거 없음" 포함). pyshacl은 SPARQL 제약 노드의 `sh:severity`를 무시하고 도형 심각도를 쓴다 — M1 경고는 예시·실데이터 검증에서 발생한 적이 없어 드러나지 않았던 결함 | 판정 내용 동일, 심각도만 의도대로(F-10) |
| CQ-01~09 `.rq`·`.cypher`·expected | 없음. 예시 합본에서도 26 케이스 그대로 통과 | 없음 |
| Neo4j DDL | 제약 2개 추가(`extraction_id_unique`, `financial_fact_id_unique`) → 제약 9·인덱스 16 | **DDL 기대 개수 테스트 갱신 필요**(integrator) |
| `:FinancialFact` 적재 키 | 4속성 → `fact_id` | F-09 수정(F-04 착수 전) |
| `tests/fixtures/mini_graph` M2 행 | `enhancement_type` 한글("책임준공") → 영문 코드, LLM 관계 `extraction_id`, DOC 근거 `section_id`·`source_text_sha1` 필요 | F-00 픽스처 M2 확장 때(F-10 SHACL 통과 조건) |
| 예시 FTC 근거 `apiEndpoint` "affiliateList" | 실제 엔드포인트 이름과 다름 → 경고만(sh:in 아님) | 픽스처 갱신 때 `affiliationCompSttusList`로 |

`examples.ttl`은 고치지 않았다(`tests/common/test_fixtures.py`가 픽스처와 ID 집합·validTo 개수를 1:1 대조). M2 추가분은 `examples_m2.ttl`에 두고 같은 IRI에 트리플을 덧붙였다.

### 16.12 `docs/02_features.md` 변경 요청 (CR-12 ~ CR-19, planner/F-00)

| ID | 대상 | 요청 | 영향 기능 |
|---|---|---|---|
| CR-12 | 0.4 `Relation.props` (GUARANTEES·CREDIT_ENHANCEMENT), F-15·F-16 | `amount_orig`(원래 통화, 단위 적용 후), `currency`, `amount_krw`(KRW일 때만, 환산 없음), `amount_basis`(LIMIT/BALANCE/UNSPECIFIED), `creditor_name`, `start_date`, `end_date`. `enhancement_type`은 CREDIT_ENHANCEMENT 필수, 영문 코드 DEBT_ASSUMPTION/FUNDING_SUPPLEMENT/COMPLETION_GUARANTEE/OTHER — F-15 출력의 한글 "채무보증"은 GUARANTEES로, 나머지는 코드로 F-16이 매핑 | F-00, F-15, F-16, F-09, F-10, F-11, F-24 |
| CR-13 | 0.4 SUPPLIES_TO props, F-16 | `sales_ratio`(공급사 공시) / `purchase_ratio`(매출처 공시) 분리, `product`. F-15 `ratio_pct` → filer 위치로 결정 | F-00, F-16, F-11 |
| CR-14 | 0.4 `Relation`·`Evidence`, F-15·F-16 | 관계 `extraction_id`(LLM 필수, `ext:`+sha1(model\|prompt_version\|pipeline_version)[:16]), 추출 활동 레코드(model_id, prompt_version, pipeline_version) 출력, Evidence `section_id`·`source_text_sha1`(LLM 근거 필수), snippet 500자 초과 시 말줄임표 없이 자름. F-16 중복 합치기: 한 문서 안 (rel_type, src, dst, basis_date, amount_orig, currency, creditor_name, start_date, end_date) 같으면 관계 1개 + 근거 여러 개, 주 근거 = evidence_id 사전순 첫 건 | F-00, F-14, F-15, F-16, F-09, F-10, F-29 |
| CR-15 | 0.4 `FinancialFact`, F-04 | `fact_id = "fin:" + sha1(entity_id\|fiscal_year\|account\|fs_div)[:16]`(CR-09 해소), 당기 값만, `disclosed_at` 필수 | F-00, F-04, F-09 |
| CR-16 | 0.4 GROUP 엔터티, F-07 | 집단 ID `GRP:`+공정위 코드 / `GRP:NAME-`+sha1(정규화 집단명)[:12](F-00 `ids`에 함수 추가), 집단 속성 `controlling_person_name`, `group_category` | F-00, F-07, F-16 |
| CR-17 | 0.5 스냅샷·valid_to, F-09·F-11 | M2 유형은 보고서 단위 스냅샷(매핑 5.5), M2 valid_to(매핑 6.2) | F-09, F-11, F-12, F-28 |
| CR-18 | F-07, F-03 | FTC 근거 `api_endpoint` 필수, `doc_locator` = 요청 파라미터, `basis_date = disclosed_at` = 지정년월 1일. 매니페스트에 지정년월 × 엔드포인트 실패 여부(매핑 6.3) | F-07, F-09 |
| CR-19 | F-15 출력 `rel_type` | LLM은 HOLDS_SHARES를 만들지 않는다(정형 API가 있음, F-16 (6)로 근거만 추가 가능). MEMBER_OF_GROUP은 Q7 (b) 경로를 쓸 때만 | F-15, F-16, F-29 |

### 16.13 Neo4j 매핑 요약

`ontology/neo4j_mapping.md` v0.2.0: 1.2 집단 속성, 2.4 M2 관계 속성 표, 3장 근거 새 속성·`:ExtractionActivity`·`:FinancialFact` 속성, 4장 DDL(제약 9·인덱스 16)·M2 적재 패턴, 5.4 `MEMBER_OF_GROUP` 경로 제외 권고, 5.5 보고서 단위 스냅샷, 6.2 M2 valid_to, 6.3 매니페스트와 스키마의 관계, 7장 IRI(`/id/extraction/`, `/id/financial-fact/`, `/code/account/`).

### 16.14 검증 결과 (v0.2.0)

`ontology/tools/validate.py`(예시 = `examples.ttl` + `examples_m2.ttl`): 검사 **101/101 통과, 실패 0** (2026-12-06, `.venv/Scripts/python ontology/tools/validate.py`, 종료 코드 0, 약 20분). 파싱 4파일(kgraph 884·shapes 713·examples 622·examples_m2 454 트리플), 어휘 폐쇄성 4, SHACL 양성 위반 0·경고 1(examples.ttl 공정위 근거 docLocator 없음 — 의도된 경고), 음성 테스트 35건(M1 14 + M2 21) 전부 검출, 경고만 내는지 6건(M1 2 + M2 4), **CQ SPARQL 51/51**(M1 26 + M2 25), 회귀 3건(CQ-01 출처 구분 키, CQ-10 보고서 단위 스냅샷 2건).

- CQ SPARQL: M1 26 케이스 + M2 25 케이스(CQ-10 4, CQ-11 3, CQ-12 3, CQ-13 4, CQ-14 2, CQ-15 4, CQ-16 2, CQ-17 3).
- SHACL 음성 테스트: M1 14건 + M2 21건(LLM 출처 누락·오용, 근거 섹션·해시, 통화·금액 짝·KRW 일치, 기간 순서, 금액 기준 목록, 자기 보증, 신용보강 유형 누락·경계 위반, 비율 범위, 소속 method, FTC 엔드포인트, 추출 ID 형식·모델 누락, 재무 구분·basisDate·계정·ID 형식).
- 회귀: CQ-01 출처 구분 키(M1), CQ-10 보고서 단위 스냅샷(열린 옛 보고서 행이 같은 출처 새 보고서에 가려짐, 과거 as_of에서는 옛 행이 최신).
- Cypher CQ-10~17: **미실행**(Neo4j 사용 금지). M2 픽스처 확장 후 F-11/F-28 담당이 실행해 대조한다.

### 16.15 LLM 관계 ID 판별자 (v0.2.1, 2026-12-09, D-254)

근거: 제안서 `docs/reports/arch_relation_id_merge_key.md`(안 A 채택). CR-02 관계 ID와 CR-14 F-16 병합 키의 정합.

- **문제**: CR-02 관계 ID는 (rel_type, src_id, dst_id, basis_date, share_class, primary_evidence_id) 6개 값이고, CR-14 병합 키에는 이에 더해 금액·통화·채권자·기간 5개 필드가 있다. LLM 관계는 `share_class`가 비어 있고 근거 ID의 `doc_locator`에 `chunk_id`가 들어가므로, 같은 청크·같은 발췌문을 근거로 한 서로 다른 병합 그룹(예: 한 문장에 채권자 두 곳의 채무보증)이 같은 주 근거를 가지면 ID가 같아진다.
- **규칙**: `make_relation_id(..., merge_key=None)`. `merge_key`가 None 또는 ""이면 6개 값 공식 그대로, 값이 있으면 7번째 해시 입력. `merge_key`는 `llm_merge_key(amount_orig, currency, creditor_name, start_date, end_date)`로만 만든다 — `json.dumps([...], ensure_ascii=False, separators=(",", ":"))`, 금액은 `Decimal(repr(float(x))).normalize()`의 지수 없는 표기(0·−0 → "0", 100 = 100.0 → "100"), 통화·채권자는 저장값 그대로, 날짜는 ISO, None → "". 모든 필드가 비어도 `["","","","",""]`이므로 **F-16 LLM 관계는 예외 없이 7개 값 공식**이다.
- **F-16**: 병합 그룹 키 = (rel_type, src_id, dst_id, basis_date, `llm_merge_key`(저장값)). 그룹핑과 ID에 같은 함수를 쓰므로 병합 키가 다르면 ID도 다르다(한 문서 안 구조적 충돌 0, 다른 문서와는 주 근거의 `rcept_no`가 달라 충돌 0). `RELATION_ID_CONFLICT` 검사는 방어선으로 남긴다(기대 0, 1건 이상이면 버그).
- **불변**: ID 형식(`^rel:[0-9a-f]{16}$`, SHACL 패턴 그대로), M1 HOLDS_SHARES(DART_API)·공정위 MEMBER_OF_GROUP·픽스처 고정 ID·예시 TTL ID(인자 없이 부르면 해시 입력 문자열이 같음). 7687 재적재 없음. 클래스·속성·SHACL·예시·CQ 질의 본문 변경 없음.
- **13.4(U-06) 안 B 기각과의 관계**: 그때 기각한 것은 원천 행 번호(공시 표시 순서, 정정본에서 바뀜)였다. 이번 판별자는 관계의 내용 필드이므로 내용 해시 원칙(0.3-5)과 맞는다.
- **기각안**(제안서 4장): B 병합 키 축소(금액 정보 손실), C 충돌 폐기 영구화(CQ-10·17 관계 누락), D 충돌 시에만 판별자(형제 관계 유무로 ID 변동), E 근거 집합 해시(근거 1개 공유 시 여전히 충돌), F `share_class` 칸 재사용(칸 의미 변경).
- **시한**: T-79 실측 전 필수, T-80 실행 전 절대선(T-81 이후 변경 = LLM 관계 전체 재적재).
- **범위 밖**: SUPPLIES_TO 병합 키에 `product`·비율 없음(정밀도 문제, ID 충돌 아님) — T-79 오류 사례에서 다시 본다.
- **검증(v0.2.1)**: `ontology/tools/validate.py` 101/101(TTL 변경은 헤더·정의 문구뿐). 코드 쪽 하위 호환은 T-83 테스트(기존 `test_ids*.py`·`test_fixtures.py` 무수정 통과)로 확인한다.

### 16.16 관계 confidence와 미해소 끝점 (v0.2.1 보완 1, 2026-12-23, T-98·D-359)

근거: 결정 문서 `docs/reports/t98_confidence_rule.md` 1~3장, D-358 (2) ④. 스키마 파일 변경 없음.

- **문제**: F-16 (4) "LLM confidence × 해소 점수"와 해소기 미해소 점수 0.0이 겹쳐, 미해소 끝점이 하나라도 있는 LLM 관계는 확신도 0으로 폐기됐다(기준 실행 LOW_CONFIDENCE 98건 중 93건). 정형 API(CR-08, `relations.py` `_confidence`)는 미해소에 벌점을 주지 않아 같은 `kg:confidence`가 method에 따라 다른 뜻이었다.
- **정의**: `kg:confidence` = 근거가 관계를 주장한다는 확신도 × 해소된 끝점의 매칭 품질.
  - 정형 API: 1.0 × (FUZZY 끝점 점수 최솟값, 없으면 1) — CR-08 그대로.
  - LLM: LLM confidence × (해소된 끝점 점수 최솟값, 해소된 끝점이 없으면 1). 해소된 끝점 점수는 해소기 점수(CORP_CODE·EXACT·ALIAS 1.0, FUZZY 0.9~0.9999).
  - `UNR:`·`PER:`·`ANO:` 끝점은 곱하지 않는다(매칭을 하지 않았으므로 매칭 불확실성이 없다).
- **미해소 표시**: 엔터티 `kg:isResolved`(UNR·PER = false)와 ID 접두만. 관계 쪽 표시는 두지 않는다 — 끝점의 성질이고, 별칭 보정으로 해소되면 엔터티만 바뀌어야 하기 때문. 질의는 끝점 조인(CQ-07·13 방식).
- **자기 지칭어**: 당사·회사·연결회사·연결실체·지배기업 등은 `UNR:` 엔터티로 만들지 않는다. `UNR:` ID는 정리명만의 해시(보고 회사 범위 없음)라 서로 다른 회사가 한 노드로 합쳐진다. 보고 회사로 바꿀지 폐기할지는 F-16(planner, CR-21)이 정한다.
- **CR-21**(planner, `docs/02_features.md` F-16): 처리 순서 (4)를 위 정의로, 자기 지칭어 처리를 처리 순서에 추가.
- **불변**: TTL·SHACL·예시·CQ 질의·매핑, ID 공식(UNR·PER·ANO·relation_id), F-08 정형 API 규칙, M1 데이터·7687.
- **기각안**: 미해소 고정 점수(근거 값 없음, method별 의미 분기), 현행 유지(CR-08·예시 관례와 불일치, SC-07 재현율 상한 0.19), 모델 확신도만 + 별도 해소 점수 속성(정형 API confidence와 의미 분기, 스키마 변경 필요).

## 17. 원문 규칙 추출의 출처 기록 (v0.2.2, 2026-12-27, T-118)

근거: 캔버스 `docs/specs/T-118.md`, `docs/02_features.md` F-33, D-408·D-412·D-413. 표를 규칙으로 읽어 만든 관계가 어떤 규칙 버전과 모델에서 나왔는지 기록하고 검사한다.

### 17.1 결정 요약

| 항목 | 결정 |
|---|---|
| 세 경로의 `method` | A 규칙만 = RULE, B 칸 뜻을 LLM이 판단 = RULE, C LLM만 = LLM. 새 값은 만들지 않는다 |
| A와 B의 구분 | 추출 활동에 `kg:modelId`가 있으면 B, 없으면 A |
| 규칙 버전 | 새 속성 `kg:ruleVersion`(Neo4j `rule_version`). `modelId`·`promptVersion`은 선택으로 바꾼다 |
| 활동 ID | 기존 공식 끝에 규칙 버전을 더한다. 경로 C의 ID는 그대로다 |
| 두 경로가 같은 관계를 낼 때 | 관계 1건, 활동 1개(A > B > C), 근거는 모두 남긴다 |
| 따로 실행한 결과 | 적재 전에 F-16 한 번의 실행으로 합친다. 따로 적재하면 안 된다 |
| 파생 관계와의 구분 | 근거에 DERIVED나 USER가 있으면 파생·가설, 없으면 원문 추출 |
| 7687 마이그레이션 | 필요 없다 |

### 17.2 세 경로의 `method` (S1)

`kg:method`는 관계의 끝점 이름과 값을 **무엇이 읽었는가**를 뜻한다.

| 경로 | `method` | `modelId`·`promptVersion` | `ruleVersion` | `pipelineVersion` |
|---|---|---|---|---|
| A. 규칙만 | RULE | 없음 | 있음 | 있음 |
| B. LLM이 칸 뜻을 판단하고 코드가 행을 읽음 | RULE | 있음(칸 뜻 프롬프트) | 있음 | 있음 |
| C. LLM만 | LLM | 있음(추출 프롬프트) | 없음 | 있음 |

- **B를 RULE로 둔 이유**: B에서도 회사 이름과 금액은 코드가 표에서 그대로 옮긴다. 모델이 이름이나 금액을 지어낼 수 있는 것은 C뿐이다. 칸을 잘못 읽을 위험은 B에도 있으므로 활동의 `modelId`로 드러낸다.
- **새 값을 만들지 않은 이유**: 위 표만으로 세 경로가 구분된다. 값을 늘리면 `Method` 형식, API 스키마, 웹, CQ-15를 모두 고쳐야 한다.
- 주의: `method = RULE`만 보고 "LLM을 쓰지 않았다"고 말하면 안 된다. 화면과 보고서에서 A와 B를 나눌 때는 활동을 함께 본다.

### 17.3 추출 활동의 버전 (S2)

- `kg:ruleVersion`은 F-33의 `RULES_VERSION`이다. 규칙과 칸 이름 사전을 함께 가리키며, 둘 중 하나만 바뀌어도 올린다.
- `kg:modelId`의 뜻("API에 보낸 모델 ID 그대로")은 바꾸지 않았다. 모델을 쓰지 않으면 비워 둔다. 규칙 이름을 넣지 않는다.
- `kg:promptVersion`의 정의는 넓혔다. 관계 추출(F-15) 또는 칸 뜻 판단(F-33) 프롬프트의 파일 버전이다. 파일 위치 규칙은 같다. 두 프롬프트의 버전 이름은 서로 달라야 한다.
- SHACL이 허용하는 조합은 17.2의 세 가지뿐이다.

### 17.4 활동 ID (S3)

```
C: "ext:" + sha1("model_id|prompt_version|pipeline_version")[:16]                  # 지금과 같음
B: "ext:" + sha1("model_id|prompt_version|pipeline_version|rule_version")[:16]
A: "ext:" + sha1("||pipeline_version|rule_version")[:16]                           # 모델·프롬프트는 빈 문자열
```

- 관계 ID에 병합 키를 더한 방식(16.15)과 같다. 규칙 버전이 없으면 해시 입력이 전과 같으므로 C의 ID가 바뀌지 않는다.
- 버전 문자열에 `|`를 쓸 수 없다(SHACL). 섞이면 다른 설정이 같은 ID가 될 수 있다.
- `PIPELINE_VERSION`이 바뀌면 C의 ID도 바뀐다. T-119는 LLM 결과만 넣었을 때 출력이 전과 같은지 시험으로 확인하고, 같으면 `f16-0.2.0`을 유지한다.

### 17.5 두 경로가 같은 관계를 낼 때 (S4)

**같은 문서(접수번호) 안에서만** 비교하고 합친다. 다른 문서에서 나온 관계는 값이 같아도 따로 둔다(F-33, 지금 F-16의 그룹 키와 같음).

활동은 하나만 남긴다. `method`, 활동, `confidence`, 값은 **대표 경로**의 것을 쓴다. 대표 경로의 순서는 **A > B > C**다. 표에서 코드가 옮긴 값을 우선하고, 그중 모델 판단이 없는 쪽을 먼저 쓴다. 정형 API와 겹치면 지금처럼 정형 API가 우선한다(16.2).

F-33의 세 경우:

| 경우 | 처리 |
|---|---|
| 1. 병합 키까지 같음 | 관계 1건. 대표 경로의 값·`method`·활동을 쓰고 모든 경로의 근거를 남긴다 |
| 2. 유형과 양 끝점이 같고, 문장에 적힌 값이 표 쪽 관계 정확히 1건과 맞음 | 표 쪽 관계에 문장 근거만 더한다. 표 쪽 관계의 값, 활동, ID는 바뀌지 않는다 |
| 3. 값이 다르거나 맞는 표 쪽 관계가 2건 이상 | 합치지 않는다. 각 관계가 자기 `method`와 활동을 갖는다. 건수와 목록을 보고한다 |

- **경우 2의 "맞음"**: 문장에 적힌 금액·통화·채권자·시작일·종료일이 표 쪽에도 모두 있고 값이 같아야 한다. 문장에 적힌 값이 표 쪽에 비어 있으면 경우 3으로 본다. 합치면 문장에만 있는 금액이 사라지기 때문이다. F-33의 "어긋나지 않으면"보다 좁은 기준이다.
- **근거 순서**: `evidence_ids` = 대표 경로의 근거(사전순) + 나머지 근거(사전순). 첫 근거가 주 근거이고 관계 ID에 들어간다. 그래서 LLM 결과를 나중에 더해도 규칙 관계의 ID가 바뀌지 않는다. 경로가 하나면 지금 규칙(CR-14)과 같다.
- **입력 순서와 무관**: 후보를 (경로 순위, 근거 ID, 값의 JSON) 순으로 정렬한다. 경우 1을 먼저 끝낸 뒤, 경우 2는 그 결과의 표 쪽 관계(A·B)하고만 비교한다. 문장끼리는 비교하지 않으므로 처리 순서가 결과를 바꾸지 않는다.
- **`confidence`**: 대표 경로 후보들의 최댓값이다. 여러 경로가 일치했다고 올리지 않는다.

**남지 않는 정보**

- 대표가 아닌 경로의 활동. 추가된 근거가 어느 경로에서 왔는지 그래프만으로 알 수 없다.
- 대표가 아닌 경로에만 있던 병합 키 밖의 값(매출·매입 비중, 품목, 금액 기준, 신용보강 종류)과 그 경로의 `confidence`.

두 가지 모두 F-16 보고서에 건수와 관계 ID 목록으로 남긴다. 값을 섞어 채우지 않는 이유는, 관계의 모든 값이 `extractedBy`가 가리키는 설정에서 나왔다는 뜻을 지키기 위해서다.

**활동을 여러 개 남기지 않은 이유**: CQ-15가 묻는 것은 값을 얻은 방식 하나다. 여러 개로 하면 `extractedBy`의 개수 제한, Neo4j의 `extraction_id`(문자열 1개), 로더, 조회, 웹을 모두 바꿔야 한다. 근거마다 활동을 다는 방법도 있으나, 같은 근거를 여러 관계와 경로가 함께 쓰므로 역시 목록이 필요하다.

### 17.6 따로 실행한 결과 (S5)

경로별 출력을 따로 적재하면 17.5가 지켜지지 않는다. **A·B·C의 추출 결과를 F-16 한 번의 실행에 모두 넣고, 합친 출력 한 벌만 적재한다.** 지금 코드에서 따로 적재할 때 생기는 문제는 다음과 같다.

| 상황 | 결과 |
|---|---|
| 두 파일을 한 번에 적재, 관계 ID가 같음 | 파일 이름순으로 먼저 온 것만 남고 뒤의 것은 `duplicate_relation_id`로 거절된다. 우선순위가 파일 이름으로 정해진다 |
| 두 번에 나눠 적재, 관계 ID가 같음 | 뒤의 값이 앞의 `method`·활동·근거 목록을 덮는다. 뒤에 없는 속성은 앞의 값이 남아 두 경로의 값이 섞인다(`SET r += …`) |
| 근거가 달라 관계 ID가 다름(표 행과 문장이면 대부분 이 경우) | 같은 관계가 2건이 되어 CQ-10에 두 번 나오고, CQ-17의 보증 합계에 같은 금액이 두 번 더해진다 |

- 세 번째는 로더가 알아챌 수 없다. 적재 전 병합이 반드시 필요하다.
- 규칙·프롬프트·후처리 버전을 바꿔 다시 적재할 때는 앞서 적재한 원문 추출 관계를 먼저 지운다. 새 결과에 없는 관계가 남기 때문이다. T-80·T-81b 캔버스에 넣는다.

### 17.7 SHACL과 파생 관계의 구분 (S6)

RULE은 두 뜻으로 쓰인다. 근거의 출처로 나눈다.

| 구분 | 조건 | 추출 활동 | 근거 |
|---|---|---|---|
| 원문 규칙 추출 | RULE이고 근거에 DERIVED·USER가 하나도 없음 | 정확히 1개, `ruleVersion` 필수 | 모두 DART_DOC, `snippet`·`sectionId`·`sourceTextSha1` 필수 |
| 파생·가설(10장, M3) | RULE이고 DERIVED나 USER 근거가 있음 | 금지 | 이번에 정하지 않음 |

- 활동이 있는지로 나누지 않은 이유: 활동을 빠뜨린 규칙 추출 관계가 파생 관계로 보여 검사를 통과하기 때문이다.
- 새 제약 4개: 규칙 추출 관계의 활동 필수, 근거 조건, `method`와 활동의 짝(RULE은 `ruleVersion`이 있는 활동, LLM은 없는 활동), 활동의 버전 조합.
- `extractedBy` 금지 대상은 "LLM이 아닌 모든 관계"에서 "정형 API와 파생·가설 관계"로 바뀌었다.
- LLM 관계의 제약, 정형 API 관계의 제약, `MEMBER_OF_GROUP`의 RULE 금지는 그대로다.
- 한계: 규칙 추출 관계의 근거를 DERIVED로 잘못 적으면 파생 관계로 보인다. F-16은 근거를 항상 DART_DOC으로 만들므로 이 경로에서는 생기지 않는다.

### 17.8 `confidence` 정의 (S7)

`kg:confidence` = 근거가 이 관계를 주장한다는 확신도 × 해소된 끝점의 매칭 점수 최솟값(16.16과 같음). 확신도는 method별로 다음과 같다.

- 정형 API: 1.0
- LLM: 모델이 답한 값
- 원문 규칙(A·B): 추출 경로마다 정해 둔 값. A는 T-119, B는 T-121 캔버스에서 정한다

규칙의 1.0은 모델 확신도가 없다는 뜻이다. 정확도가 100%라는 뜻이 아니다(D-412).

### 17.9 예시와 CQ-15 (S8)

- `ontology/examples_rule.ttl`(새 파일): A, B, A와 C가 겹친 관계, 값이 달라 따로 남은 C. `examples_m2.ttl`에 더하지 않은 이유는 `tests/common`이 그 파일을 픽스처와 1:1로 대조하기 때문이다.
- `ontology/cq_queries/rule_extraction/CQ-15.*`(새 파일): 기존 CQ-15에 `ruleVersion` 열을 더한 질의와 기대 결과 5건. 기존 `CQ-15.expected.json`의 열과 행은 바꾸지 않았다.
- `ontology/cq_queries/CQ-15.rq`: 모델이 없는 활동도 읽도록 OPTIONAL을 나눴다. 전에는 경로 A의 활동 열이 모두 비었다. 기존 4건의 결과는 같다.
- 픽스처에 규칙 관계를 더하게 되면 `rule_extraction/`을 기본 CQ-15로 합친다. 기대 결과의 열이 바뀌므로 pm 확인을 받는다.

### 17.10 7687 마이그레이션 (V1)

**필요 없다.** DB에 접속하지 않고 `docs/reports/t81a_report.md`와 코드로 확인했다.

- 7687의 `:ExtractionActivity`는 0개다(4.3). 새 속성이나 ID 공식의 영향을 받을 노드가 없다.
- 관계는 HOLDS_SHARES, MEMBER_OF_GROUP, FACT_OF뿐이고 GUARANTEES·SUPPLIES_TO·CREDIT_ENHANCEMENT와 `method='LLM'`은 0이다(4.3). MEMBER_OF_GROUP은 모두 STRUCTURED_API다.
- 보고서에 HOLDS_SHARES의 `method` 분포는 따로 없다. 적재 코드(`resolve/relations.py`)는 DART_API 근거의 관계에 STRUCTURED_API를 넣는다.
- 제약 9개와 인덱스 16개는 그대로다. `rule_version`은 노드의 선택 속성이고 인덱스를 두지 않는다. 추출 활동은 `extraction_id`로만 찾는다.
- 이 보고서 뒤에 원문 추출 관계를 적재한 작업은 없다(T-80·T-81b는 시작 전).

### 17.11 바꿔야 할 시험 (V2)

이번 스키마 변경만으로 실패하는 시험은 없다(17.13). 아래는 T-119가 코드를 고칠 때 함께 바꿀 시험이다.

| 파일:행 | 이유 |
|---|---|
| `tests/store/test_loader_m2_qa.py:61~63` | RULE 관계의 `extraction_id`를 거절하는지 본다. 이제 원문 규칙 추출은 허용한다. "RULE + 활동 허용", "RULE + 활동 없음 거절", "파생 RULE + 활동 거절", "정형 API + 활동 거절"로 나눈다 |

바꾸지 않아도 되는 시험:

- `tests/store/test_loader_m2_unit.py:51`: 캔버스에는 후보로 적혀 있으나 이 관계의 `method`는 STRUCTURED_API다. 거절이 맞다.
- `tests/store/test_loader_m2.py:91~98`(DB): LLM 관계에 DERIVED 근거를 붙여 적재한다. 로더가 LLM 관계의 근거 출처까지 검사하면 깨지므로 검사하지 않는다(SHACL이 본다).

픽스처(`tests/fixtures/mini_graph`)에 규칙 관계를 더할 때만 바뀌는 시험:

| 파일:행 | 고정된 값 |
|---|---|
| `tests/common/test_fixtures.py:48~49` | 엔터티 18, 관계 33, 근거 32 |
| `tests/common/test_fixtures_m2.py:30, 61, 73~75` | 읽는 TTL 2개, 활동 2, LLM이 아니면 `extraction_id` 없음 |
| `tests/query/test_cq_m2_fixture.py:64, 76` | CQ-10~17 사례 25, 활동 2 |
| `tests/query/test_service_m2.py:83~84` | CQ-15의 활동 열 4개 |
| `tests/store/test_loader_m2.py:29, 117, 121` | 활동 2 |
| `tests/store/test_rdf_export.py` `test_full_graph_shacl_and_all_cq` | 사례 수 M1 26, M2 25 |

T-119에서는 픽스처를 늘리지 않고 새 시험 안에서 규칙 관계를 만드는 것을 권한다.

### 17.12 T-119에 넘기는 코드 변경 (V3)

| 파일 | 구분 | 내용 |
|---|---|---|
| `common/models.py` | 바꿈 | `ExtractionActivity`: `model_id`·`prompt_version`을 `str \| None = None`으로, `rule_version: str \| None = None` 추가. 17.2의 세 조합만 받는 검사. `Method`는 그대로 |
| `common/ids.py` | 바꿈 | `make_extraction_id(model_id, prompt_version, pipeline_version, rule_version=None)`: 17.4 공식. 값에 `\|`가 있으면 `ValueError`. `llm_merge_key`와 `make_relation_id`는 그대로 쓴다 |
| `extract/llm.py` | 바꿈(캔버스 목록에 없음) | `ExtractionResult`의 `model`·`prompt_version`이 필수라 경로 A를 담을 수 없다. 선택으로 바꾸고 `rule_version`을 더한다. 캐시 형식은 바꾸지 않는다 |
| `extract/postprocess.py` | 바꿈 | ① 결과의 버전 칸으로 경로를 정해 `method`와 활동을 넣는다 ② `_merge`의 정렬, 대표 경로, 근거 순서, `confidence`(17.5) ③ 한 청크에 경로별 결과가 여러 개 와도 되게 한다 ④ 보고서에 경우 1~3의 건수와 목록, 버려진 값의 건수 ⑤ LLM 결과만 넣으면 출력이 전과 같은지 시험. 경우 2·3은 T-121 전에는 생기지 않으므로 T-121로 미룰 수 있다 |
| `extract/pipeline.py` | 바꿈(캔버스 목록에 없음) | 규칙 결과와 LLM 캐시 결과를 `postprocess` 한 번에 넣는다(17.6). 출력은 한 벌이다 |
| `store/loader.py` | 바꿈 | ① `_m2_reject_reason`: LLM은 활동 필수, 정형 API는 금지, RULE은 근거에 DERIVED·USER가 있으면 금지, 없으면 필수. 이를 위해 근거 조회가 `source_type`도 돌려줘야 한다 ② 443행의 활동 조회가 LLM만 모으므로 RULE도 모은다. 빠뜨리면 모두 `extraction_not_found`로 거절된다 ③ RULE은 `rule_version`이 있는 활동, LLM은 없는 활동인지 검사 ④ `load_extraction_activities`: 빈 값(None) 허용 조합 검사, `rule_version` 저장. `compute_valid_to`는 `method`가 아니라 근거 출처로 판단하므로 그대로 |
| `store/schema.py` | 바꿀 것 없음 | 제약·인덱스 그대로 |
| `resolve/relations.py` | 바꿀 것 없음(캔버스 목록에 없음) | 30~31행의 표와 397행은 근거 출처로 `method`를 정한다(DART_DOC → LLM, DERIVED·USER → RULE). 이 함수의 입력 `RawRelation`은 정형 API 수집(F-03)만 만들고, 규칙 관계는 F-16이 직접 만들므로 이 표를 거치지 않는다. 규칙 관계를 이 함수에 넣으면 안 된다. 넣으면 활동 없는 LLM 관계가 되어 로더가 거절한다 |
| `store/rdf_export.py` | 바꿈 | 170행의 활동 속성 목록에 `rule_version` 추가 |
| `query/service.py` | 바꿀 것 없음 | `get_extraction_activity`는 모델 정의를 따른다. 없는 속성은 모델의 기본값 None이 된다 |
| `api/` | 바꿀 것 없음 | 추출 활동을 내는 경로가 없다. `method` 값도 그대로다 |
| `eval/extraction/run.py` | 바꿈 | ① LLM이 아닌 예측을 거절하는 121행 ② 실행 키에 `rule_version`을 더하고 None을 빈 문자열로(정렬과 `" / ".join`이 None에서 실패) ③ 지금은 활동마다 점수를 따로 낸다. A·B·C를 합친 점수도 내야 SC-07·08을 판정할 수 있다(T-121 전까지) ④ 오류 CSV의 열 |
| `eval/cq_golden/queries.py` | 바꿈 | 40행의 `edge.method == "LLM"` 조건을 빼고 `extraction_id`가 있으면 활동을 읽는다. 열은 기본 CQ-15가 바뀔 때 함께 늘린다 |
| `tests/fixtures/mini_graph` | 바꿀 것 없음 | 17.11의 권고 |

T-119 밖에서 할 일:

- **`web/src`**(pm이 작업을 정함): `GraphView.tsx:37`은 LLM만 점선으로 그려 B가 A와 똑같이 실선으로 보인다. `EvidencePanel.tsx:39`는 LLM일 때만 추출 정보를 보여 준다. 조건을 `extraction_id` 유무로 바꾸고, B는 "규칙(칸 뜻은 LLM이 판단)"으로 표시하는 것을 권한다. 그러려면 추출 활동을 내는 API가 필요하다.
- **`docs/02_features.md`**(planner, 변경 요청 **CR-22**): 0.4 `Relation.props`의 `extraction_id` 규칙과 `ExtractionActivity`, F-00 `make_extraction_id`, F-09 적재 전 검사, F-16 병합·출처, F-33 "두 경로가 같은 관계를 낸 경우" 2번의 기준(17.5).

### 17.13 검증 결과 (v0.2.2)

| 명령 | 고치기 전 | 고친 뒤 |
|---|---|---|
| `.venv/Scripts/python -X utf8 -B ontology/tools/validate.py` | CQ 51/51, 검사 101, 실패 0 | CQ 51/51(기대 결과 파일 불변), 규칙 추출 CQ-15 5/5, 검사 127, 실패 0 |
| `.venv/Scripts/python -X utf8 -B -m pytest -q tests/common tests/extract tests/store tests/eval -m "not neo4j and not live" -p no:cacheprovider` | 1009 passed, 68 deselected | 1009 passed, 68 deselected |

- 늘어난 검사 26건: 잘못된 예 15, 파생·가설 RULE이 통과하는지 2, 활동 ID 3, CQ-15 5, 어휘 1. 잘못된 예 15건은 기대한 제약의 문구까지 확인한다.
- 기존 51건은 새 예시를 합친 데이터에서 실행했다. 새 예시가 기존 CQ 결과를 바꾸지 않는다는 확인이기도 하다.
- 실행하지 않은 것: Neo4j가 필요한 시험, `rule_extraction/CQ-15.cypher`(DB 접속 금지).

## 부록 A. stock_knd → share_class 확정 표 (D-66)

비교는 공백·개행 제거 후. 건수는 표본 최대주주현황(합계 행 제외, FY2025+FY2022, E 추가 표본 포함 2,051행). "적용 규칙" 번호는 13.1의 순서.

| # | stock_knd 원문(⏎=개행) | 건수 | share_class | 적용 규칙 |
|---:|---|---:|---|---|
| 1 | `보통주` | 1556 | COMMON | 3 |
| 2 | `의결권 있는 주식` | 85 | COMMON | 4 |
| 3 | `보통주식` | 78 | COMMON | 3 |
| 4 | `의결권있는주식` | 58 | COMMON | 4 |
| 5 | `우선주` | 57 | PREFERRED | 1 |
| 6 | `보통주 (의결권있는주식)` | 47 | COMMON | 3 |
| 7 | `의결권있는 주식` | 45 | COMMON | 4 |
| 8 | `종류주식` | 44 | OTHER | 5 (exact 명시) |
| 9 | `의결권있는⏎주식` | 18 | COMMON | 4 |
| 10 | `4우선주(신형우선주)` | 13 | PREFERRED | 1 |
| 11 | `의결권없는주식` | 13 | OTHER | 2 |
| 12 | `기타주식` | 11 | OTHER | 5 (exact 명시) |
| 13 | `의결권없는 주식` | 8 | OTHER | 2 |
| 14 | `의결권없는⏎주식` | 8 | OTHER | 2 |
| 15 | `의결권 없는 주식` | 7 | OTHER | 2 |
| 16 | `종류주식(우선주)` | 2 | PREFERRED | 1 |
| 17 | `의결권있는⏎ 주식` | 1 | COMMON | 4 |

`config/share_class_map.yaml` v0.1.1 교체본(D-66)은 T-18에서 적용됐다. **v0.1.2부터 확정본은 yaml 파일 자체**이고(문서에 사본을 두지 않음 — 이중 관리 방지), 추가분은 A.2.

### A.2 v0.1.2 추가 (D-80, T-18 전체 데이터 매핑 미적용 값)

T-18 전체(최대주주현황 FY2025 24,424행·FY2022 23,849행, 원응답 캐시 재집계, DART 호출 0)의 매핑 미적용 값 FY2025 20종/92행·FY2022 9종/116행 검토 결과.

| stock_knd 원문 | FY2025 | FY2022 | share_class | yaml 위치 | 이유 |
|---|---:|---:|---|---|---|
| `의결권이 있는 주식`, `의결권이있는 주식` | 21 | 49 | COMMON | contains `의결권이있` | 규칙 (4)의 띄어쓰기 변형 |
| `의결권有` | 0 | 1 | COMMON | contains `의결권有` | 한자 표기 |
| (예방) `의결권이 없는 …`, `의결권無` | 0 | 0 | OTHER | contains `의결권이없`, `의결권無` | (4')(4'')가 (2)의 변형을 COMMON으로 잘못 잡지 않게 앞에 둠 |
| `보퉁주` | 1 | 0 | COMMON | exact | 오타 |
| `종류주` | 22 | 21 | OTHER | exact | 규칙 (5)와 같은 값, 미적용 목록에서 제외 |
| `전환주`, `상환전환주` | 2 | 1 | OTHER | exact | 우선 표기 없음 → 확인 불가 |
| `증권예탁증권(DR)` | 3 | 7 | OTHER | exact | 원주 종류 표기 없음 |
| `"`, `〃`, `//` (ditto) | 27 | 36 | 앞 행 값(전부 COMMON) | `ditto_marks` | F-03 전처리(`neo4j_mapping.md` 2.7) — 코드 변경 필요 |
| 숫자(`2,593,000` 등)·`등기이사`·`미등기이사`·`최대주주`·`특수관계인`·`-`·`0` | 16 | 1 | OTHER(default) | 그대로 | 열 어긋남·결측. 매핑 미적용 목록에 남김(데이터 품질) |

적용 후 재계산(같은 캐시, ditto 처리 포함): 매핑 미적용 FY2025 92 → 16행, FY2022 116 → 1행. share_class 분포 FY2025 COMMON 18,520 / PREFERRED 254 / OTHER 145, FY2022 17,887 / 272 / 132.

## 부록 B. relate → holder_role 확정 표 (D-67)

비교 키 = 공백·개행 제거 후 **완전 일치**. 78개 원문 값(비교 키 66개). 건수 기준은 부록 A와 같다.

| # | relate 원문(⏎=개행) | 건수 | 비교 키(공백·개행 제거) | holder_role |
|---:|---|---:|---|---|
| 1 | `특수관계인` | 638 | `특수관계인` | RELATED_PARTY |
| 2 | `계열회사 임원` | 287 | `계열회사임원` | RELATED_PARTY |
| 3 | `친인척` | 264 | `친인척` | RELATED_PARTY |
| 4 | `계열사임원` | 95 | `계열사임원` | RELATED_PARTY |
| 5 | `최대주주` | 63 | `최대주주` | **LARGEST_SHAREHOLDER** |
| 6 | `본인` | 60 | `본인` | **LARGEST_SHAREHOLDER** |
| 7 | `최대주주의 친인척` | 56 | `최대주주의친인척` | RELATED_PARTY |
| 8 | `발행회사 임원` | 44 | `발행회사임원` | RELATED_PARTY |
| 9 | `계열회사의 임원` | 43 | `계열회사의임원` | RELATED_PARTY |
| 10 | `계열회사` | 41 | `계열회사` | RELATED_PARTY |
| 11 | `임원` | 40 | `임원` | RELATED_PARTY |
| 12 | `기타` | 36 | `기타` | RELATED_PARTY |
| 13 | `등기임원` | 36 | `등기임원` | RELATED_PARTY |
| 14 | `최대주주 본인` | 35 | `최대주주본인` | **LARGEST_SHAREHOLDER** |
| 15 | `6촌이내의 혈족` | 30 | `6촌이내의혈족` | RELATED_PARTY |
| 16 | `특수⏎관계인` | 24 | `특수관계인` | RELATED_PARTY |
| 17 | `재단` | 22 | `재단` | RELATED_PARTY |
| 18 | `발행회사임원` | 22 | `발행회사임원` | RELATED_PARTY |
| 19 | `친족` | 19 | `친족` | RELATED_PARTY |
| 20 | `최대주주의 특수관계인` | 15 | `최대주주의특수관계인` | RELATED_PARTY |
| 21 | `계열회사임원` | 10 | `계열회사임원` | RELATED_PARTY |
| 22 | `최대주주의 자녀` | 8 | `최대주주의자녀` | RELATED_PARTY |
| 23 | `특수관계법인` | 8 | `특수관계법인` | RELATED_PARTY |
| 24 | `최대주주의 특수관계법인` | 8 | `최대주주의특수관계법인` | RELATED_PARTY |
| 25 | `계열비영리법인` | 7 | `계열비영리법인` | RELATED_PARTY |
| 26 | `발행회사의 임원` | 7 | `발행회사의임원` | RELATED_PARTY |
| 27 | `계열회사 (SDI) 임원` | 7 | `계열회사(SDI)임원` | RELATED_PARTY |
| 28 | `계열사` | 6 | `계열사` | RELATED_PARTY |
| 29 | `임원(등기)` | 6 | `임원(등기)` | RELATED_PARTY |
| 30 | `특별관계자(친인척)` | 6 | `특별관계자(친인척)` | RELATED_PARTY |
| 31 | `특별관계자` | 6 | `특별관계자` | RELATED_PARTY |
| 32 | `대표이사` | 5 | `대표이사` | RELATED_PARTY |
| 33 | `비영리법인` | 5 | `비영리법인` | RELATED_PARTY |
| 34 | `공동보유자⏎(종속회사 임원)` | 5 | `공동보유자(종속회사임원)` | RELATED_PARTY |
| 35 | `출연 재단` | 5 | `출연재단` | RELATED_PARTY |
| 36 | `최대주주의 자` | 4 | `최대주주의자` | RELATED_PARTY |
| 37 | `미등기임원` | 4 | `미등기임원` | RELATED_PARTY |
| 38 | `최대주주 외숙부의 처` | 4 | `최대주주외숙부의처` | RELATED_PARTY |
| 39 | `특수관계법인 등` | 3 | `특수관계법인등` | RELATED_PARTY |
| 40 | `최대주주의⏎특수관계인` | 3 | `최대주주의특수관계인` | RELATED_PARTY |
| 41 | `계열단체` | 3 | `계열단체` | RELATED_PARTY |
| 42 | `최대주주의 최대주주` | 3 | `최대주주의최대주주` | RELATED_PARTY |
| 43 | `최대주주의⏎특수관계인⏎(계열회사)` | 3 | `최대주주의특수관계인(계열회사)` | RELATED_PARTY |
| 44 | `특수관계인⏎(계열회사)` | 3 | `특수관계인(계열회사)` | RELATED_PARTY |
| 45 | `특수관계인⏎(임원)` | 3 | `특수관계인(임원)` | RELATED_PARTY |
| 46 | `공동보유자⏎(미등기 임원)` | 3 | `공동보유자(미등기임원)` | RELATED_PARTY |
| 47 | `법인` | 2 | `법인` | RELATED_PARTY |
| 48 | `최대주주의 배우자` | 2 | `최대주주의배우자` | RELATED_PARTY |
| 49 | `재단 임원` | 2 | `재단임원` | RELATED_PARTY |
| 50 | `비영리재단` | 2 | `비영리재단` | RELATED_PARTY |
| 51 | `최대주주⏎본인` | 2 | `최대주주본인` | **LARGEST_SHAREHOLDER** |
| 52 | `특수관계자` | 2 | `특수관계자` | RELATED_PARTY |
| 53 | `특수관계인⏎(관계회사 등기임원)` | 2 | `특수관계인(관계회사등기임원)` | RELATED_PARTY |
| 54 | `계열회사⏎임원` | 2 | `계열회사임원` | RELATED_PARTY |
| 55 | `특수관계` | 2 | `특수관계` | RELATED_PARTY |
| 56 | `㈜LG 등기임원` | 2 | `㈜LG등기임원` | RELATED_PARTY |
| 57 | `최대주주본인` | 2 | `최대주주본인` | **LARGEST_SHAREHOLDER** |
| 58 | `(주)LG의 최대주주의 특수관계법인` | 2 | `(주)LG의최대주주의특수관계법인` | RELATED_PARTY |
| 59 | `자녀` | 2 | `자녀` | RELATED_PARTY |
| 60 | `등기 임원` | 2 | `등기임원` | RELATED_PARTY |
| 61 | `특수관계자⏎지분100% 소유 법인` | 1 | `특수관계자지분100%소유법인` | RELATED_PARTY |
| 62 | `최대주주의 임원` | 1 | `최대주주의임원` | RELATED_PARTY |
| 63 | `특수관계인⏎(발행회사 미등기임원)` | 1 | `특수관계인(발행회사미등기임원)` | RELATED_PARTY |
| 64 | `최대주주의계열회사` | 1 | `최대주주의계열회사` | RELATED_PARTY |
| 65 | `최대주주의⏎최대주주` | 1 | `최대주주의최대주주` | RELATED_PARTY |
| 66 | `모` | 1 | `모` | RELATED_PARTY |
| 67 | `관계회사` | 1 | `관계회사` | RELATED_PARTY |
| 68 | `-` | 1 | `-` | RELATED_PARTY |
| 69 | `최대주주의 본인` | 1 | `최대주주의본인` | **LARGEST_SHAREHOLDER** |
| 70 | `최대주주의 모` | 1 | `최대주주의모` | RELATED_PARTY |
| 71 | `특수관계자⏎지분100% 소유법인` | 1 | `특수관계자지분100%소유법인` | RELATED_PARTY |
| 72 | `최대주주의특수관계인(계열회사)` | 1 | `최대주주의특수관계인(계열회사)` | RELATED_PARTY |
| 73 | `특수⏎ 관계인` | 1 | `특수관계인` | RELATED_PARTY |
| 74 | `등기임원⏎(대표이사)` | 1 | `등기임원(대표이사)` | RELATED_PARTY |
| 75 | `발행회사 임원 및 최대주주 임원` | 1 | `발행회사임원및최대주주임원` | RELATED_PARTY |
| 76 | `장학재단` | 1 | `장학재단` | RELATED_PARTY |
| 77 | `공동보유자⏎(등기 임원)` | 1 | `공동보유자(등기임원)` | RELATED_PARTY |
| 78 | `배우자` | 1 | `배우자` | RELATED_PARTY |

`config/holder_role_map.yaml` v0.1.1 교체본(D-67)은 T-18에서 적용됐다. **v0.1.2부터 확정본은 yaml 파일 자체**이고, 추가분은 B.2.

### B.2 v0.1.2 추가 (D-80, T-18 전체 데이터 LARGEST 0명 보고서)

T-18 전체: LARGEST 0명 보고서 FY2025 138건(2,737 중)·FY2022 152건(2,759 중). 원인은 (a) 부록 B 목록에 없는 최대주주 표기(`최대주주(본인)`, `본인(최대주주)`, `本人`, `최대주주(법인)`, `변경후최대주주` 등), (b) 직위·관계로만 적은 보고서(`대표이사` 53, `모회사` 15, `지배회사` 8, `대주주` 8, `회장` 6 등 첫 행).

1. **목록 추가(LARGEST, 완전 일치)** 38개: `최대주주(본인)`, `본인(최대주주)`, `本人`, `최대주주,본인`, `최대주주(주1)`, `단일최대주주`, `공동최대주주`, `현최대주주`, `현최대주주본인`, `현)최대주주`, `변경후최대주주`, `변동후최대주주`, `신규최대주주`, `최대주주(법인)`, `최대주주법인`, `법인최대주주`, `최대주주(모회사)`, `최대주주(지배기업)`, `최대주주(계열회사)`, `최대주주(대표이사)`, `최대주주및대표이사`, `최대주주및임원`, `대표이사및최대주주`, `대표이사(최대주주)`, `대표이사최대주주`, `대표이사/최대주주`, `각자대표이사및최대주주`, `최대주주본인(대표이사)`, `최대주주본인대표이사(등기)`, `최대주주본인/대표이사`, `대표이사본인`, `본인(대표이사)`, `본인(대표이사회장)`, `본인(이사)`, `본인/공동대표이사`, `본인/발기인`, `본인및특수관계인`, `본인및특별관계자` (공백 제거 형태).
2. **명시 RELATED_PARTY**(이름만 보면 최대주주 같지만 아님): `변경전최대주주`, `변동전최대주주`, `전최대주주`, `前최대주주`(현재 최대주주 아님), `최대주주등`(묶음 표기 — LARGEST가 있는 보고서 12건에도 나옴), `발행회사본인`(자기주식 행: 주주 = 발행회사, F-08 자기 루프 제거 대상). `최대주주의최대주주`는 v0.1.1부터 RELATED.
3. **직위·관계 단어는 목록에 넣지 않는다**: `대표이사`는 LARGEST가 있는 보고서에서도 147건(FY2025) 특수관계인 표기로 쓰이고, `계열회사` 367건, `모회사`·`지배회사`·`대주주`도 LARGEST 있는 보고서에 1~2건씩 나온다. 전역 매핑하면 LARGEST가 잘못 늘어난다 → 대신 **0명 보고서 fallback**(`neo4j_mapping.md` 2.7-3): 첫 행 주주 = 최대 지분 주주일 때만 그 주주를 LARGEST.
4. 회사명이 붙은 표기(`(주)이랜시스최대주주`, `진우엔지니어링의최대주주`, `메가스터디교육(주)최대주주`)는 다른 회사 기준일 수 있어 목록에 넣지 않는다(제출 회사명과 비교하는 규칙은 M1 과설계). 0명 보고서면 fallback이 처리한다.
5. **ditto**: relate만 ditto이면 RELATED_PARTY(물려받지 않음). 원응답에서 `본인`/`최대주주본인` 다음 ditto 행이 0.01% 보유 다른 사람인 사례(00118345, 00100939, 00141307 등)가 있어 물려받으면 LARGEST가 잘못 늘어난다. 이름까지 ditto인 행만 앞 행 relate를 물려받는다.

재계산(같은 캐시, 1~5 적용, 보고서당 서로 다른 LARGEST 주주 수):

| 연도 | 0명 | 1명 | 2명 | 3명 | 5명 | fallback 적용 |
|---|---:|---:|---:|---:|---:|---:|
| FY2025 (v0.1.1 → v0.1.2) | 138 → **2** | 2,566 → 2,701 | 32 → 33 | 0 → 0 | 1 → 1 | 68 |
| FY2022 (v0.1.1 → v0.1.2) | 152 → **4** | 2,556 → 2,701 | 49 → 52 | 1 → 1 | 1 → 1 | 89 |

남은 0명 6건(첫 행 ≠ 최대 지분: 00352499 지배주주 5.72% vs 다른 행, 00133812 세방 FY2025·FY2022, 00130046 `안응수외 6인`/`(주)다함레저`, 00366517 대주주가족, 00764807 `-` 표기)은 리포트에 남기고 T-30/T-36에서 필요하면 `alias_overrides`와 별개로 수작업 확인. 새로 2명이 된 보고서는 `신규최대주주`+`본인`, `최대주주`+`최대주주및대표이사`, `최대주주`(0.00%)+`대표이사(최대주주)`, `공동최대주주`×2 — 모두 원문이 둘 다 최대주주로 적은 경우(D-67 복수 허용).

