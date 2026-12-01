# 04. 온톨로지 명세 (kgraph ontology)

- 스키마 버전: **v0.1.0** (2026-12-01, ontology-architect) — M1 범위(CQ-01~09) + M2~M4 확장 지점 골격
- 스키마 소유자: ontology-architect. 프로그래머는 `ontology/` 파일을 직접 고치지 않는다. 변경이 필요하면 `docs/decisions.md`에 요청을 남기고 architect를 호출한다.
- 입력: `docs/01_prd.md` 7장(CQ), 9장 Q11 / `docs/02_features.md` 0.4·0.5절, F-03·F-08~F-12 / `docs/decisions.md` D-17~D-19

## 0. 산출물

| 파일 | 내용 |
|---|---|
| `ontology/kgraph.ttl` | OWL 스키마(TBox) + 코드 체계(SKOS). 스키마 원본 |
| `ontology/shapes.ttl` | SHACL 제약(근거 1개 이상, 지분율 0~100, 날짜 필수 등) |
| `ontology/examples.ttl` | 가상 기업 예시 인스턴스(모든 클래스·관계 1개 이상, as_of 검증용 시점 다른 스냅샷 포함) |
| `ontology/neo4j_mapping.md` | 논리 코드 ↔ OWL IRI ↔ Neo4j 레이블/관계 타입/속성 매핑, 제약·인덱스, as_of 질의 패턴, valid_to 규칙, RDF 내보내기 규칙 |
| `ontology/cq_queries/CQ-0N.{cypher,rq,expected.json}` | CQ-01~09: Cypher(주, 미실행), SPARQL(RDF 검증용, 실행 검증), 기대 결과 |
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
| 버전 IRI | `https://w3id.org/kgraph/ontology/0.1.0/` | |
| 코드 체계 | `https://w3id.org/kgraph/code/{market,method,source-type,ksic}/` | `kgc-mkt:` 등 |
| 인스턴스(ABox) | `https://w3id.org/kgraph/id/{entity,relation,evidence,event,financial-fact}/` | `kgd-e:` 등 |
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
| FBC/DebtAndEquities/Guaranty (`fibo-fbc-dae-gty`) | `Guaranty`, `hasGuarantor` | `kg:GuaranteeRelation`, `kg:guarantor` (M2) | closeMatch | FIBO `Guaranty`는 약정(Commitment) 자체. 우리 클래스는 공시 스냅샷 기록 → M2에서 하위 클래스 여부 재검토 |
| FBC/DebtAndEquities/CreditEvents (`fibo-fbc-dae-cre`) | `CreditEvent` | `kg:Event` (M3) | relatedMatch | M3에서 이벤트 유형별 closeMatch(예: 부도 ↔ `DefaultEvent`, 회생 신청 ↔ `FilingForBankruptcy`) 정의 |
| OMG Commons Organizations (`cmns-org`) | `Organization`, `Membership` | `kg:Organization`, `kg:GroupMembership` | 확장 | FIBO 2026Q3에서 `LegalEntity`, `LegalPerson`, `Organization`은 OMG Commons로 이동해 있음 |
| OMG Commons PartiesAndSituations (`cmns-pts`) | `Party` | `kg:AnonymousCounterparty` (M2) | 확장 | |

`kg:Organization`을 `cmns-org:LegalEntity`가 아닌 `cmns-org:Organization` 아래에 둔 이유: 타법인출자현황의 상대방 이름 중 미해소(UNR) 항목에는 펀드·조합처럼 법인격이 없는 것이 섞일 수 있다. 상장사(`kg:ListedCompany`)는 `PubliclyHeldCompany` → `Corporation` → `LegalEntity`로 법인임이 보장된다.

주의(정렬의 부작용): `fibo-be-oac-opty:hasOwningEntity`의 range가 `cmns-org:LegalPerson`이므로 FIBO와 함께 추론하면 모든 주주(개인 포함)가 `LegalPerson`으로 분류된다. FIBO 정의상 LegalPerson은 자연인을 포함하므로 허용한다.

### 3.2 그 밖의 어휘

| 어휘 | 결정 | 이유 |
|---|---|---|
| PROV-O | **재사용**: `kg:Evidence`, `kg:Relation`, `kg:Event`, `kg:FinancialFact` ⊑ `prov:Entity`, `kg:hasEvidence` ⊑ `prov:wasDerivedFrom` | 근거 추적(CQ-06)이 곧 출처(provenance). M2(CQ-15)에서 `prov:wasGeneratedBy kg:ExtractionActivity`(모델·프롬프트 버전)로 확장 |
| SKOS | **재사용**: 시장구분·획득 방식·출처 유형·KSIC를 `skos:Concept`로, 정렬 주석에 `skos:closeMatch/relatedMatch`, 정의에 `skos:definition` | 코드 목록 표준. KSIC 계층은 `skos:broader` |
| Dublin Core Terms | 재사용(온톨로지 메타데이터만) | 제목·작성일 |
| schema.org, FOAF | **미사용** | FIBO/Commons가 같은 개념(조직·개인)을 이미 제공. 금융기관 데이터 결합(PRD P4)이 목적이라 FIBO 정렬을 우선. 중복 정렬은 유지 비용만 늘림 |
| LEI(GLEIF) | 미사용 | 국내 공시 데이터에 LEI가 없음. 필요 시 식별자 속성 추가로 확장 |

### 3.3 신규 정의(FIBO에 대응 없음 또는 의도적으로 따로 둔 것)

- `kg:Relation`과 공통 속성 `basisDate`, `disclosedAt`, `validTo`, `method`, `confidence`: FIBO에는 "어느 공시가 어느 기준일에 주장했는가"를 표현하는 스냅샷·신뢰도 개념이 없다. point-in-time 질의(D-05, CQ-20)와 LLM 추출 신뢰도(CQ-15)에 필수.
- `kg:AnonymousCounterparty`: "익명으로 공시된 상대방"은 FIBO에 없음(D-14).
- `kg:CreditEnhancementRelation`(PF 신용보강: 채무인수·자금보충·책임준공): 한국 PF 관행 특화. FIBO 2026Q3 Guaranty 모듈에 대응 개념 없음(확인한 범위 내).
- `kg:SupplyRelation`: FIBO에서 공급자·매출처 관계 클래스를 찾지 못함(**미확인** — FND/ProductsAndServices 등은 검토하지 않았음, M2에서 재확인).
- 식별자(종목코드·법인등록번호·사업자등록번호): FIBO/Commons는 식별자를 객체(`cmns-id:Identifier` + 발급 체계)로 모델링하지만, M1은 리터럴 속성으로 단순화. 이유: 질의 단순성과 Neo4j 속성과의 1:1 대응. M2 F-10에서 필요하면 내보내기 시 FIBO 식별자 패턴을 추가로 생성할 수 있음(스키마 변경 없이).

## 4. 개념 정의

### 4.1 클래스

| 클래스 | 정의 | 논리 코드 | Neo4j | 상위(정렬) | 도입 |
|---|---|---|---|---|---|
| `kg:Entity` | 관계의 끝점이 되는 주체 | - | `:Entity` | - | M1 |
| `kg:Organization` | 법인 또는 법인명으로 등장하는 조직(미해소·해외 포함) | `ORG` | `:Organization` | `cmns-org:Organization` | M1 |
| `kg:ListedCompany` | KOSPI·KOSDAQ·KONEX 상장 법인 | (`ORG`+market) | `:Listed` | `fibo-be-le-cb:PubliclyHeldCompany` | M1 |
| `kg:Person` | 자연인 주주 | `PERSON` | `:Person` | `fibo-fnd-aap-ppl:Person` | M1 |
| `kg:BusinessGroup` | 공정위 지정 기업집단 | `GROUP` | `:BusinessGroup` | `fibo-fnd-org-fm:Group` | M2 |
| `kg:AnonymousCounterparty` | "A사" 등 익명 거래처(보고 회사별 고유) | `ANONYMOUS` | `:AnonymousCounterparty` | `cmns-pts:Party` | M2 |
| `kg:Evidence` | 공시 1건 안의 근거 위치(API 응답 또는 문서 위치 + 발췌) | `Evidence` | `:Evidence` | `prov:Entity` | M1 |
| `kg:Relation` | 특정 근거가 특정 기준일에 대해 주장한 관계 1건(추상) | `Relation` | relationship | `prov:Entity` | M1 |
| `kg:ShareholdingRelation` | 지분 보유 | `HOLDS_SHARES` | `HOLDS_SHARES` | `fibo-be-oac-opty:EntityOwnership` | M1 |
| `kg:GroupMembership` | 기업집단 소속 | `MEMBER_OF_GROUP` | `MEMBER_OF_GROUP` | `cmns-org:Membership` | M2 |
| `kg:GuaranteeRelation` | 채무보증 | `GUARANTEES` | `GUARANTEES` | (closeMatch `Guaranty`) | M2 |
| `kg:CreditEnhancementRelation` | PF 신용보강 | `CREDIT_ENHANCEMENT` | `CREDIT_ENHANCEMENT` | - | M2 |
| `kg:SupplyRelation` | 재화·용역 공급(dst = 매출처) | `SUPPLIES_TO` | `SUPPLIES_TO` | - | M2 |
| `kg:Event` | 공시된 기업 이벤트 | `Event` | `:Event` | `fibo-fnd-dt-oc:Occurrence` | M3 |
| `kg:FinancialFact` | 회사·연도·계정별 재무 수치 | `FinancialFact` | `:FinancialFact` | `prov:Entity` | M2 |

`kg:Organization`, `kg:Person`, `kg:BusinessGroup`, `kg:AnonymousCounterparty`는 서로 배타(`owl:AllDisjointClasses`).

### 4.2 주요 속성

속성 전체 목록·타입·Neo4j 이름은 `neo4j_mapping.md` 1.2, 2.2, 2.3, 3장. 의미가 까다로운 것만 적는다.

| 속성 | 의미 |
|---|---|
| `kg:basisDate` | 근거 공시가 관계를 보고한 기준일(사업보고서 `stlm_dt`, 예 2025-12-31) |
| `kg:disclosedAt` | 관계를 처음 알 수 있게 된 날 = 근거 공시 접수일(접수번호 앞 8자리). as_of 필터 기준 |
| `kg:validTo` | 이 스냅샷이 보이지 않게 되는 날(배타). 적재기가 6.4 규칙으로 계산. 없으면 열린 구간 |
| `kg:method` | STRUCTURED_API / LLM / RULE |
| `kg:confidence` | 0~1. 정형 API도 엔터티 해소가 FUZZY면 1 미만 가능 |
| `kg:shareRatio` | 기말 지분율, % (0~100) |
| `kg:shareClass` | COMMON / PREFERRED / OTHER. 최대주주현황에서만 채움. 타법인출자현황 행은 비어 있고 질의에서 'UNSPECIFIED'로 묶음 |
| `kg:holderRole` | 최대주주현황 행에서만: LARGEST_SHAREHOLDER(최대주주 본인) / RELATED_PARTY(특수관계인) |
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
- 타법인출자현황(주식 종류 없음)과 상대 회사 최대주주현황(보통주)이 같은 사실을 각각 보고하면 2행이 된다(CQ-01 예시 케이스 3). 출처가 다른 두 주장을 숨기지 않고 보여주는 것이 근거 원칙에 맞다. 하나로 합쳐 보여줄지는 F-11/UI 표현 문제로 남긴다.

### 6.4 `validTo`는 적재기가 "다음 정기보고서"로 계산 (변경 요청 CR-03)

0.5절은 `valid_to`를 쓰지만 누가 채우는지 정의가 없다. 채우지 않으면 FY2022에만 있고 이후 처분된 출자가 최신 as_of에도 계속 보여 결과가 틀린다(예시: 나래화학→바다에너지). 규칙: 같은 (제출인, API, 관계 유형)의 다음 기준일 보고서(데이터 1행 이상)가 적재되어 있으면 그 접수일을 `validTo`로 한다. 공시 시점 기준이라 백테스트 누수가 없다(그 보고서 접수 전 as_of에는 여전히 보임). 상세는 `neo4j_mapping.md` 6장.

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

참고(요청 아님): F-08은 해외 법인을 "해외로 표시"한다고 하지만 0.4 `Entity`에 표시 필드가 없다. M1 CQ에 필요하지 않아 스키마에 넣지 않았다. 필요하면 `is_foreign: bool`을 요청하면 architect가 v0.1.x로 추가한다.

## 9. 검증 결과 (v0.1.0)

실행: 2026-12-01, `.venv/Scripts/python ontology/tools/validate.py` (Python 3.11, rdflib 7.6.0, pyshacl 0.40.2). 종료 코드 0, **44개 검사 전부 통과**.

| 검사 | 결과 |
|---|---|
| 구문 파싱 | kgraph.ttl 609 트리플, shapes.ttl 444, examples.ttl 621 — 통과 |
| 어휘 폐쇄성 (examples·shapes·CQ 질의의 kg: 용어가 모두 kgraph.ttl에 선언) | 3/3 통과 |
| SHACL 양성 (examples.ttl + kgraph.ttl) | 위반 0, 경고 0 |
| SHACL 음성 (근거 없음, 지분율 150, basisDate 누락, validTo ≤ disclosedAt, disclosedAt < basisDate, 신뢰도 1.5, 보유자=피출자, 상장시장인데 ListedCompany 아님, LLM 근거 snippet 없음, DART 근거 filer 없음, 접수일≠접수번호, 최대주주현황 shareClass 없음, 범용 hasSource 직접 사용) | 13/13 기대한 노드에서 위반 검출 |
| CQ SPARQL (CQ-01~09, 케이스 26개: 최신/2023-12-27 as_of, 평행 출처, 처분 지분, 빈 결과 포함) | **26/26 통과** |
| Cypher CQ-01~09 | **미실행**(Neo4j 미기동). 문법·논리 검토만 |

검증 중 발견해 반영한 것
- pyshacl `ont_graph`는 `inference="none"`이면 데이터에 섞이지 않아, 온톨로지를 참조하는 SHACL 제약(상장시장 ↔ ListedCompany)이 조용히 통과했다(음성 테스트가 잡음). → 데이터와 온톨로지를 직접 합쳐 검증하도록 스크립트·매핑 문서 수정.
- rdflib에서 UNION 분기 중간에 BIND/UNION을 두면 조인이 바인딩 없이 평가되어 4홉 경로 질의가 수 분 이상 걸렸다. → 분기를 단일 BGP로 만들고 BIND를 끝에 모아 0.3초 이내로 단축(CQ-03/04/05).
- Turtle 정수 리터럴은 `xsd:integer`라 `xsd:decimal` 제약에 걸린다 → 주식수·장부가액 범위를 `xsd:integer`로 확정.

## 10. 확장 지점 (M2~M4) — 지금 정의하지 않은 것

| 마일스톤 | CQ | 추가 예정 | 현재 준비된 것 |
|---|---|---|---|
| M2 | CQ-10, 11, 14 | 보증·신용보강 금액(`amountKrw`, `currency`, `amountOriginal`), `creditorName`, 기간, `enhancementType`(SKOS) | 클래스·역할 속성·SHACL 끝점 제약 |
| M2 | CQ-12 | `salesRatio`, `product`; 익명 거래처 보고회사 링크 | `kg:SupplyRelation`, `kg:AnonymousCounterparty` |
| M2 | CQ-13 | 기업집단 동일인(`kg:controllingPerson` 등), 지정 연도 | `kg:BusinessGroup`, `kg:GroupMembership` |
| M2 | CQ-15 | `kg:ExtractionActivity` ⊑ `prov:Activity`(모델·프롬프트 버전), `prov:wasGeneratedBy` | `kg:method`, `kg:confidence`, `kg:snippet`, LLM 근거 snippet 필수 SHACL |
| M2 | CQ-16, 17 | 재무 계정 SKOS, `fiscalYear`, `valueKrw`, `fsDiv` | `kg:FinancialFact`, `kg:reportingEntity` |
| M3 | CQ-18~21 | `kg:EventTypeScheme`(FIBO CreditEvent closeMatch), 파생·가설 관계(`kg:DerivedRelation`, method=RULE/DERIVED, POSITIVE_HYPOTHESIS 구분) | `kg:Event`, `kg:eventSubject`, `disclosedAt`/`validTo` 기반 point-in-time |
| M4 | CQ-22, 23 | `kg:Filing` ⊑ `fibo-fnd-arr-rep:Report`(접수번호·접수일·제출인), 이벤트 ↔ 공시 연결 | `kg:Evidence.rceptNo`·`filer`, 스냅샷+validTo로 신규·소멸 관계 판별 가능 |

## 11. 미확인 사항

- `https://w3id.org/kgraph/` 등록(미등록 상태, 사용자 결정 필요).
- DART `trmend_blce_acntbk_amount`(장부가액) 단위: 회사별로 원/천원/백만원이 다를 수 있음. API 응답에 단위 필드가 없어 F-03이 실데이터로 확인해야 함.
- 최대주주현황 `relate` 값 목록: "본인"이 최대주주 본인 행인지(법인 최대주주인 경우 포함), 그 밖의 값("최대주주", "계열회사", "임원" 등) 분포. `holder_role` 판정 규칙은 F-03이 실데이터 표본으로 확정.
- `stock_knd` 값 변형("보통주", "의결권 있는 주식", "우선주", "종류주식" 등) → `share_class` 매핑 표.
- DART 기업개황 `induty_code`의 KSIC 개정 차수(10차/11차).
- FIBO에 공급자·매출처 관계 개념이 있는지(FND/ProductsAndServices 등 미검토).
- KRX 시장의 ISO 10383 MIC 코드(XKRX/XKOS/XKON 추정)와 FIBO `MarketSegmentLevelMarket` 정렬 — 확인 전이라 정렬하지 않음.
- Neo4j: 관계 속성 유니크 제약의 에디션 지원, fulltext `cjk` 분석기 사용 가능 여부, 관계 타입 합집합 + 관계 인덱스 사용 여부(CQ-06), QPP 성능. 모두 Neo4j 기동 후 확인.
- Cypher CQ 질의 9개는 **미실행**(문법·논리 검토만).

## 12. 변경 이력

| 버전 | 날짜 | 변경 | 영향 기능 |
|---|---|---|---|
| v0.1.0 | 2026-12-01 | 최초 작성. M1 스키마(엔터티·지분 관계·근거·코드 체계), M2~M4 골격(기업집단·익명 거래처·보증·신용보강·공급·이벤트·재무), SHACL, 예시, CQ-01~09 질의, Neo4j 매핑. 0.4/0.5절 변경 요청 CR-01~09 | F-00, F-02, F-03, F-08, F-09, F-10, F-11, F-12, F-22, F-28 |
