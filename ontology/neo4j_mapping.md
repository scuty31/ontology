# kgraph 저장 매핑: 논리 코드 ↔ OWL IRI ↔ Neo4j (v0.2.2)

- v0.1.1 (2026-12-02, T-17): 2.3 `source_row_count` 추가·장부가액 단위 확정, 2.5 같은 relation_id 입력 행 합산 규칙(F-08), 4장 관계 유니크 제약 전환(D-56 채택)·APOC 없는 적재 패턴·Community 제약 범위·전문검색 사용 규칙·경고 처리, 6.1 정정보고서 메모. 변경 이력은 `docs/04_ontology_spec.md` 12장.
- v0.1.2 (2026-12-02, T-20 후속): 2.3 타법인출자현황 행의 이름 유래 `share_class`, 2.6 F-08 ID 입력 이름 규칙(UNR·PER, 동명이인 분리), 5.2 스냅샷 키에 출처 구분 추가(D-75~D-78), 2.5 T-18 전체 수치·otr 합>100은 최댓값·완전 중복 행 1회(D-79), 2.7 F-03 최대주주현황 전처리(ditto·열 어긋남·LARGEST 0명 fallback, D-80).
- v0.1.2 보완 (2026-12-02, T-30 후속, D-87): 2.6-3 동명이인 분리 비교 조합에 출생연도 괄호 표기 추가. TTL 변경 없음.
- v0.1.2 보완 2 (2026-12-02, T-31a·T-23, D-95~D-97): 2.6-3 출생 표기가 없으면 구분자 `|`도 붙이지 않음(D-87 문구 정리), 2.6-6 엄격 키 우선·상장사 변형 키 예외 폐지와 보정 파일 대체(G1), 2.7-1·2.7-3 문구 정리(T-19 판정), 4.4 알림 실측 반영, 5.1 QPP 지원 확인, 5.2 범용 스냅샷 키·`min_confidence` 적용 순서, 5.3 자기 루프. TTL·SHACL·CQ 질의 본문 변경 없음.
- v0.1.3 (2026-12-03, T-35, D-109): **6장 valid_to 규칙 변경** — 다음 보고서 = 같은 범위 키에서 (basis_date, rcept_no) 순서로 바로 다음 보고서(같은 basis_date의 더 늦은 접수본 포함, U-04 확정), valid_to < disclosed_at이면 disclosed_at으로 올림(SHACL `disclosedAt <= validTo`로 완화). 6.1 확정(T-34 실측). 2.3 범위 밖 지분율은 F-03이 None으로 두고 행 목록 보존(R-1). 2.7-2 열 어긋남 복구 규칙 불필요(D-85 (a)), 2.5 원천 행 다이제스트 불필요(D-85 (b)). 4.4 실데이터 알림 기록(R-5). 5.1·5.4 실데이터 PROFILE·허브 효과. CQ-09 `peer:Entity:Listed`. 변경 이력 `docs/04_ontology_spec.md` 12·15장.
- v0.2.0 (2026-12-06, M2 스키마, 초안 — F-04/05/07/15/16 착수 전 확정 필요 항목은 `docs/04_ontology_spec.md` 16장): 1.2 기업집단 속성, **2.4 M2 관계 속성 표 확정**(금액·통화·기준·채권자·기간·신용보강 유형·매출/매입 비중·품목·`extraction_id`), 3장 근거 `section_id`·`source_text_sha1`, `:ExtractionActivity`·`:FinancialFact` 노드 확정, 4장 DDL 추가(제약 9·인덱스 16), 4.2 M2 적재 패턴, **5.5 M2 보고서 단위 스냅샷**, 5.4 `MEMBER_OF_GROUP` 경로 제외 권고, **6.2 M2 valid_to(DART_DOC·FTC)**, 6.3 수집 매니페스트와 스키마의 관계(C-6, 스키마 미포함), 7장 추출 활동·재무 사실 IRI. M1 속성·질의(CQ-01~09)는 바뀌지 않는다.
- v0.2.2 (2026-12-27, T-118): 원문 규칙 추출의 출처 기록. 2.4 `extraction_id` 대상 확대(LLM + 원문 규칙), 주 근거·여러 경로 병합 규칙, 3장 `:ExtractionActivity` 속성 표(`rule_version` 추가, `model_id`·`prompt_version` 선택), 4.2 적재 패턴. **제약·인덱스 변경 없음(9·16 그대로), 7687 마이그레이션 없음**. 설명은 `docs/04_ontology_spec.md` 17장.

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
| (M2) `controlling_person_name` | `kg:controllingPersonName` | `controlling_person_name` (STRING) | `:BusinessGroup`만. 공정위 동일인 이름(개인이면 엔터티로 만들지 않고 이름만, 16.5). 최신값 |
| (M2) `group_category` | `kg:groupCategory` | `group_category` (STRING) | `:BusinessGroup`만. CROSS_SHAREHOLDING_RESTRICTED / DISCLOSURE_SUBJECT / NOT_DESIGNATED / UNKNOWN. 최신값 |

기업집단 `entity_id`(v0.2.0, CR-16): 공정위 집단코드가 있으면 `GRP:` + 코드(예: `GRP:G9001`), 공정위 자료가 없는 비지정 집단(사업보고서 계열회사 현황에서만 나옴)은 `GRP:NAME-` + sha1(정규화한 집단명)[:12]. 정규화는 F-00 `normalize_name`과 같다. 비지정 집단이 나중에 지정되면 두 노드가 생길 수 있다 → F-08 별칭 보정 파일로 합친다(한계, 16.5).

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
| `book_value_krw` | `kg:bookValueKrw` (integer, 원) | `book_value_krw` (INTEGER) | `trmend_blce_acntbk_amount` — **원 단위 그대로, 환산 없음**(T-17 U-07, D-69). 음수 공시값도 보존 |
| `acquisition_purpose` | `kg:acquisitionPurpose` | `acquisition_purpose` (STRING) | `invstmnt_purps` |
| [요청] `share_class` | `kg:shareClass` (COMMON/PREFERRED/OTHER) | `share_class` (STRING) | 최대주주현황: `stock_knd`(부록 A, D-66). 타법인출자현황: 피출자명(`inv_prm`)에 주식 종류 표기가 있을 때만 F-08이 이름에서 떼어 채움, 없으면 없음(v0.1.2, D-75) |
| [요청] `holder_role` | `kg:holderRole` (LARGEST_SHAREHOLDER/RELATED_PARTY) | `holder_role` (STRING) | 최대주주현황 행에만. 판정 규칙 부록 B (D-67). **보고서당 LARGEST가 여러 명일 수 있음** |
| `source_row_count` (v0.1.1) | `kg:sourceRowCount` (integer ≥ 2) | `source_row_count` (INTEGER) | F-08이 2.5 규칙으로 여러 원천 행을 합쳤을 때만 기록(1행이면 키 없음) |
| [요청] `holder_relation_raw` | `kg:holderRelationRaw` | `holder_relation_raw` (STRING) | `relate` |
| `is_related_party` | 대체됨 | (저장 안 함) | `holder_role = 'RELATED_PARTY'`로 대체 요청 |

주의: 0.4절 `props` 키 `shares`는 Neo4j·RDF에서 `share_count`/`kg:shareCount`로 이름이 바뀐다(다른 수량과 헷갈리지 않게). F-09가 변환한다.

**범위 밖 지분율 (v0.1.3, T-35 R-1, D-109)**: 원천 지분율이 0~100 밖이면(실데이터 5행: 562500.35, 12792631.44, 997, 200, 204 — 모두 입력 오기) **F-03이 그 행의 `share_ratio`를 None으로 두고** 관계는 그대로 낸다. 보유 사실·주식수·장부가액은 유효하기 때문이다. 원문 값은 버리지 않고 수집 리포트 `anomalies.ratio_out_of_range`(건수)와 행 목록(corp_code, rcept_no, API, 원문 이름, 원문 값)으로 남긴다. 2.5 합산은 None을 건너뛰므로 다른 행 값만 쓴다. F-09의 `invalid_share_ratio` 거부(0~100 밖이면 관계 거부)는 **마지막 방어선으로 유지**한다(정상 입력이면 0건). SHACL은 바뀌지 않는다(`kg:shareRatio` 0~100, 결측은 경고 `지분율 결측`). 적용 전(F-03 재작업·재정규화·재적재 전)까지는 D-105대로 5건 거부 상태가 M1 알려진 한계다.

### 2.4 M2 관계 속성 (v0.2.0 확정)

| 0.4 `props` 키 | OWL 속성 | Neo4j 속성 (타입) | 쓰는 유형 | 규칙 |
|---|---|---|---|---|
| `amount_orig` | `kg:amountOriginal` (decimal) | `amount_orig` (FLOAT) | GUARANTEES, CREDIT_ENHANCEMENT, (SUPPLIES_TO) | 원래 통화 금액. 공시 단위(천원·백만원·천달러 등)를 곱해 **원래 통화의 1단위**로 바꾼 값 |
| `currency` | `kg:currency` | `currency` (STRING) | 위와 같음 | ISO 4217 3자리(KRW, USD, …). `amount_orig`와 함께만 |
| `amount_krw` | `kg:amountKrw` (integer, 원) | `amount_krw` (INTEGER) | 위와 같음 | **`currency = 'KRW'`일 때만 = amount_orig**. 환율 환산 안 함(외화면 속성 없음, 16.3) |
| [요청] `amount_basis` | `kg:amountBasis` | `amount_basis` (STRING) | GUARANTEES, CREDIT_ENHANCEMENT | LIMIT(한도) / BALANCE(잔액·실행액) / UNSPECIFIED. 원문에 둘 다 있으면 BALANCE 한 건 |
| `creditor_name` | `kg:creditorName` | `creditor_name` (STRING) | GUARANTEES, CREDIT_ENHANCEMENT | 채권자(대주) 이름 원문. 엔터티로 해소하지 않는다 |
| `start_date` / `end_date` | `kg:startDate` / `kg:endDate` | `start_date` / `end_date` (DATE) | GUARANTEES, CREDIT_ENHANCEMENT | 계약상 기간. `basis_date`·`valid_to`(공시 시점 모델)와 다르다. start ≤ end |
| `enhancement_type` | `kg:enhancementType` | `enhancement_type` (STRING) | CREDIT_ENHANCEMENT (필수) | DEBT_ASSUMPTION / FUNDING_SUPPLEMENT / COMPLETION_GUARANTEE / OTHER (영문 코드, F-16이 한글 원문에서 매핑). **채무보증은 이 유형이 아니라 GUARANTEES** |
| `sales_ratio` | `kg:salesRatio` (decimal, %) | `sales_ratio` (FLOAT) | SUPPLIES_TO | 공급사(src) 공시 기준 "공급사 매출 중 이 매출처 비중" |
| [요청] `purchase_ratio` | `kg:purchaseRatio` (decimal, %) | `purchase_ratio` (FLOAT) | SUPPLIES_TO | 매출처(dst) 공시 기준 "매출처 매입 중 이 공급사 비중". sales_ratio와 섞지 않는다 |
| `product` | `kg:product` | `product` (STRING) | SUPPLIES_TO | 품목 원문 |
| [요청] `extraction_id` | `kg:extractedBy` → `kg:ExtractionActivity` | `extraction_id` (STRING) | 원문 추출 관계(필수), 그 밖 금지 | 원문 추출 = method LLM, 또는 근거에 DERIVED·USER가 없는 RULE(v0.2.2). 정형 API와 파생·가설 관계에는 두지 않는다. 관계마다 1개. ID 공식과 `:ExtractionActivity` 속성은 3장 |

- `MEMBER_OF_GROUP` 전용 속성은 없다. 출처는 근거의 `source_type`(FTC_API / DART_DOC)로 구분하고 method는 STRUCTURED_API 또는 LLM만(SHACL).
- 공정위 관계의 `basis_date` = `disclosed_at` = 지정년월 1일(예: `presentnYear=202605` → 2026-05-01). 공정위 API는 공시일을 주지 않으므로 지정 기준일을 공시일로 본다(16.5).
- SHACL은 0~100 비율, 통화·금액 짝, KRW 일치, 기간 순서, `enhancement_type` 목록, 보증인 ≠ 피보증인을 막는다. F-09는 적재 전 Python 검사에 `amount_krw`가 KRW 외에 있으면 거부, CREDIT_ENHANCEMENT에 `enhancement_type` 없으면 거부, LLM 관계에 `extraction_id` 없으면 거부를 더한다. [v0.2.2] RULE은 근거의 `source_type`으로 나눠 검사한다: DERIVED·USER가 있으면 `extraction_id` 금지, 없으면 필수. LLM은 `rule_version`이 없는 활동, RULE은 있는 활동만 가리킨다.
- F-16 중복 합치기(CR-14): 한 문서 안에서 (rel_type, src, dst, basis_date, amount_orig, currency, creditor_name, start_date, end_date)가 같은 후보는 관계 1개 + 근거 여러 개. 주 근거(`evidence_ids[0]`) = evidence_id 사전순 첫 건.
- [v0.2.2, T-118] 같은 문서(접수번호) 안에서 여러 추출 경로가 같은 관계를 내면 대표 경로를 하나 정한다(규칙만 > 칸 뜻 LLM > LLM만). `method`·`extraction_id`·`confidence`·값은 대표 경로의 것이고, `evidence_ids` = 대표 경로의 근거(사전순) + 나머지 경로의 근거(사전순)이다. 그래서 주 근거와 `relation_id`는 다른 경로가 더해져도 바뀌지 않는다. 경로가 하나면 위 규칙과 같다. **경로별 결과는 적재 전에 F-16 한 번의 실행으로 합친다**(명세 17.5·17.6).
- [v0.2.1, CR-20, D-254] 원문 추출 관계(LLM, v0.2.2부터 규칙도) ID: `relation_id = make_relation_id(rel_type, src, dst, basis_date, None, 주 근거, merge_key=llm_merge_key(amount_orig, currency, creditor_name, start_date, end_date))` — 병합 그룹 키와 ID에 같은 `llm_merge_key`를 쓰므로 병합 키가 다르면 ID도 다르다. F-16이 만드는 관계는 예외 없이 7개 값, 그 밖(M1 DART_API·공정위·픽스처 고정 ID)은 6개 값 그대로(`docs/04_ontology_spec.md` 16.15).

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
| `snippet` | `kg:snippet` | `snippet` (STRING, ≤500자) | 원문 추출(LLM·규칙) 근거는 청크 원문의 부분 문자열(공백 정규화 후). 500자 넘으면 말줄임표 없이 자른다(SC-09 검증, 16.2) |
| [요청] `section_id` (M2) | `kg:sectionId` | `section_id` (STRING) | 사업보고서 목차 번호(예: `XI.3`). 원문 추출(LLM·규칙) 근거 필수 |
| [요청] `source_text_sha1` (M2) | `kg:sourceTextSha1` | `source_text_sha1` (STRING, 소문자 hex 40) | 추출 대상 청크 원문(`Chunk.text`, UTF-8)의 SHA-1. LLM 입력에서 표를 뺐어도 원래 청크로 계산한다. 원문 재현·SC-09 검증 키. 원문 추출(LLM·규칙) 근거 필수 |
| `url` | `kg:viewerUrl` | `url` (STRING) | |
| [요청] `filer_id` | `kg:filer` | `filer_id` (STRING) | 공시 제출 회사 entity_id. valid_to 계산 범위 키 |
| `Event` (M3) | `kg:Event` (⊑ fibo `Occurrence`) | `:Event` 노드 + `(:Event)-[:EVENT_OF]->(:Entity)` | M3 스키마에서 확정(잠정) |
| `FinancialFact` (M2, 확정) | `kg:FinancialFact` | `:FinancialFact` 노드 + `(:FinancialFact)-[:FACT_OF]->(:Entity)` | 노드 속성은 아래 |
| [요청] `fact_id` | `kg:factId` | `fact_id` (STRING, 유니크) | `fin:` + sha1(entity_id\|fiscal_year\|account\|fs_div)[:16]. **적재 MERGE 키** |
| `entity_id` | `kg:reportingEntity` → 엔터티 | `entity_id` (STRING) + `FACT_OF` 관계 | 노드 속성으로도 둔다(기존 F-09 그대로) |
| `fiscal_year` | `kg:fiscalYear` (integer) | `fiscal_year` (INTEGER) | |
| `account` | `kg:account` → `kgc-acct:{CODE}` | `account` (STRING) | REVENUE, OPERATING_INCOME, NET_INCOME, TOTAL_ASSETS, TOTAL_LIABILITIES, TOTAL_EQUITY |
| `value_krw` | `kg:valueKrw` (integer, 원) | `value_krw` (FLOAT — 기존 F-09 그대로) | **당기 값만**. RDF 내보내기 때 정수로 바꾼다 |
| `fs_div` | `kg:fsDiv` | `fs_div` (STRING) | CFS / OFS. 질의는 CFS 우선 |
| `disclosed_at` | `kg:disclosedAt` | `disclosed_at` (DATE) | 가시성 = `disclosed_at <= as_of`. **basis_date·valid_to 없음**(같은 연도 값은 정정 전후가 같은 fact_id → 덮어씀) |
| `evidence_ids` | `kg:hasEvidence` | `evidence_ids` (LIST<STRING>) | 재무 API 근거 |
| `ExtractionActivity` (M2) | `kg:ExtractionActivity` (⊑ `prov:Activity`) | `:ExtractionActivity` 노드 | 관계와는 relationship으로 잇지 않고 관계 속성 `extraction_id`로 참조(근거와 같은 방식) |
| `extraction_id` | `kg:extractionId` | `extraction_id` (STRING, 유니크) | `ext:` + sha1(model_id\|prompt_version\|pipeline_version)[:16]. `rule_version`이 있으면 해시 입력 끝에 `\|rule_version`을 더한다. 없는 모델·프롬프트는 빈 문자열(v0.2.2) |
| `model_id` | `kg:modelId` | `model_id` (STRING) | 모델 공급자의 모델 ID 원문. 모델을 쓰지 않았으면 속성 없음 |
| `prompt_version` | `kg:promptVersion` | `prompt_version` (STRING) | `model_id`와 함께만. 관계 추출 또는 칸 뜻 판단 프롬프트 |
| `rule_version` (v0.2.2) | `kg:ruleVersion` | `rule_version` (STRING) | F-33 `RULES_VERSION`. 코드가 행을 읽은 활동에만 |
| `pipeline_version` | `kg:pipelineVersion` | `pipeline_version` (STRING) | 필수. F-16 후처리 버전 |

## 4. 제약·인덱스 (F-09 `ensure_schema`)

Neo4j `5.26.34-community` 고정(D-54), Cypher 5 문법. 아래 첫 cypher 블록이 `ensure_schema`가 실행할 DDL 전체이며, 빈 DB와 v0.1.0 DDL로 만든 기존 DB 모두에서 **2회 연속 실행해도 오류가 없어야** 한다(첫 문장이 v0.1.0 인덱스를 지우는 마이그레이션).

```cypher
// v0.1.0 -> v0.1.1 마이그레이션: 관계 relation_id 일반 인덱스가 있으면 같은 스키마의 유니크 제약 생성이
// IndexAlreadyExists로 실패하므로(IF NOT EXISTS여도) 먼저 지운다. 없으면 아무 일도 하지 않는다.
DROP INDEX holds_shares_relation_id IF EXISTS;

// 유니크 제약 (노드)
CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (n:Entity) REQUIRE n.entity_id IS UNIQUE;
CREATE CONSTRAINT evidence_id_unique IF NOT EXISTS FOR (n:Evidence) REQUIRE n.evidence_id IS UNIQUE;
// v0.2.0 (M2)
CREATE CONSTRAINT extraction_id_unique IF NOT EXISTS FOR (n:ExtractionActivity) REQUIRE n.extraction_id IS UNIQUE;
CREATE CONSTRAINT financial_fact_id_unique IF NOT EXISTS FOR (n:FinancialFact) REQUIRE n.fact_id IS UNIQUE;

// 유니크 제약 (관계 relation_id, D-56 채택) — 빈 DB에서도 MERGE가 항상 RelationshipUniqueIndexSeek.
// M2 유형도 지금 만든다: CQ-06 유형 합집합의 TypeScan 제거, 빈 유형 제약은 비용 없음.
CREATE CONSTRAINT holds_shares_relation_id_unique IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() REQUIRE r.relation_id IS UNIQUE;
CREATE CONSTRAINT member_of_group_relation_id_unique IF NOT EXISTS FOR ()-[r:MEMBER_OF_GROUP]-() REQUIRE r.relation_id IS UNIQUE;
CREATE CONSTRAINT guarantees_relation_id_unique IF NOT EXISTS FOR ()-[r:GUARANTEES]-() REQUIRE r.relation_id IS UNIQUE;
CREATE CONSTRAINT credit_enhancement_relation_id_unique IF NOT EXISTS FOR ()-[r:CREDIT_ENHANCEMENT]-() REQUIRE r.relation_id IS UNIQUE;
CREATE CONSTRAINT supplies_to_relation_id_unique IF NOT EXISTS FOR ()-[r:SUPPLIES_TO]-() REQUIRE r.relation_id IS UNIQUE;

// 노드 인덱스
CREATE INDEX entity_stock_code IF NOT EXISTS FOR (n:Entity) ON (n.stock_code);
CREATE INDEX entity_ksic_div2 IF NOT EXISTS FOR (n:Entity) ON (n.ksic_div2);
CREATE INDEX entity_market IF NOT EXISTS FOR (n:Entity) ON (n.market);
CREATE INDEX evidence_rcept_no IF NOT EXISTS FOR (n:Evidence) ON (n.rcept_no);
CREATE INDEX evidence_filer IF NOT EXISTS FOR (n:Evidence) ON (n.filer_id, n.api_endpoint);
CREATE FULLTEXT INDEX entity_name_ft IF NOT EXISTS FOR (n:Entity) ON EACH [n.search_text]
  OPTIONS { indexConfig: { `fulltext.analyzer`: 'cjk' } };

// 관계 인덱스 — 시점 필터
CREATE INDEX holds_shares_disclosed_at IF NOT EXISTS FOR ()-[r:HOLDS_SHARES]-() ON (r.disclosed_at);
```

기대 결과(`SHOW CONSTRAINTS` / `SHOW INDEXES`, LOOKUP 제외) — **v0.2.0**: 제약 9개(`entity_id_unique`, `evidence_id_unique`, `extraction_id_unique`, `financial_fact_id_unique`, 관계 5개 `*_relation_id_unique`), 인덱스 16개(제약 소유 RANGE 9개 + `entity_stock_code`, `entity_ksic_div2`, `entity_market`, `evidence_rcept_no`, `evidence_filer`, `entity_name_ft`(FULLTEXT, cjk), `holds_shares_disclosed_at`). `holds_shares_relation_id`(v0.1.0 일반 인덱스)는 없어야 한다. (v0.1.3까지는 제약 7·인덱스 14. 기대 개수를 박은 테스트는 integrator/F-09 담당이 갱신한다.)

- M2 관계의 시점 인덱스(`guarantees_disclosed_at` 등)는 만들지 않는다: M2 질의는 모두 끝점 엔터티에서 출발해 관계를 펼치므로(CQ-10~14) 관계 속성 인덱스를 쓰지 않는다. 실데이터에서 필요하면 그때 추가.
- **이미 적재된 `:FinancialFact`(fact_id 없음)** 가 있는 DB에서는 제약 생성 전에 F-09가 `fact_id`를 채우거나 재무 노드를 지우고 다시 적재한다(빈 fact_id 노드는 유니크 제약에 걸리지 않지만 MERGE 키가 달라 중복이 생긴다).

### 4.1 Community 에디션 범위 (T-05 실측, D-54)

- 쓸 수 있는 제약은 **유니크 제약(노드·관계)뿐**이다. `NODE KEY`, `RELATIONSHIP KEY`, `IS NOT NULL`(존재), `IS :: 타입`(타입) 제약은 Enterprise 전용이라 `ConstraintCreationFailed` → **사용 금지**.
- 그 대신 필수 속성·타입은 F-09가 적재 전에 Python에서 검사해 거부한다: 관계 `relation_id`·`basis_date`·`disclosed_at`·`method`·`confidence`·비어 있지 않은 `evidence_ids`, 끝점 존재, 날짜는 DATE로 변환. RDF 쪽 완전한 검사는 F-10 SHACL(`shapes.ttl`)이 한다.
- 다중 DB(`CREATE DATABASE`) 없음 → 실데이터·테스트는 인스턴스 분리(D-39).
- 관계 유니크 제약이 있는 동안 같은 스키마의 `CREATE INDEX ... IF NOT EXISTS`는 오류 없이 무시된다(T-05 실측). 반대 방향(인덱스가 있는데 제약 생성)은 실패하므로 위 블록 첫 줄의 DROP이 필요하다.

### 4.2 적재 패턴 (멱등, APOC 없음 — D-55)

APOC은 쓰지 않는다. 레이블은 Cypher 5에서 파라미터로 줄 수 없으므로, **Python이 kind·market별로 행을 나눠 레이블이 박힌 고정 질의를 고른다**(레이블 문자열은 아래 표의 상수에서만 온다. 입력 데이터로 질의 문자열을 만들지 않는다).

| 행 조건 | 질의의 레이블 절 |
|---|---|
| kind = ORG, market ∈ {KOSPI, KOSDAQ, KONEX} | `SET n:Organization:Listed` |
| kind = ORG, 그 밖 | `SET n:Organization REMOVE n:Listed` |
| kind = PERSON | `SET n:Person` |
| kind = GROUP (M2) | `SET n:BusinessGroup` |
| kind = ANONYMOUS (M2) | `SET n:AnonymousCounterparty` |

```cypher
// 엔터티 (위 표의 레이블 절 하나를 골라 끼운 질의를 kind 그룹마다 실행)
UNWIND $rows AS row
MERGE (n:Entity {entity_id: row.entity_id})
SET n += row.props            // name_ko, market, search_text, ksic_div2, ... (날짜 없음)
SET n:Organization:Listed     // <- 표에서 고른 레이블 절
RETURN count(*);

// 관계 (HOLDS_SHARES) — 끝점 노드가 없거나 evidence_ids가 비었거나, 입력 안에서 relation_id가 중복이면
// 적재 전에 Python에서 거부(2.5). DB 유니크 제약이 마지막 방어선.
UNWIND $rows AS row
MATCH (s:Entity {entity_id: row.src_id}), (t:Entity {entity_id: row.dst_id})
MERGE (s)-[r:HOLDS_SHARES {relation_id: row.relation_id}]->(t)
SET r += row.props,
    r.basis_date = date(row.basis_date), r.disclosed_at = date(row.disclosed_at),
    r.method = row.method, r.confidence = row.confidence, r.evidence_ids = row.evidence_ids;
```

- 같은 relation_id가 이미 **다른 끝점**으로 DB에 있으면 MERGE가 새 관계를 만들려다 `ConstraintValidationFailed`가 난다. F-09는 이를 삼키지 말고 해당 배치를 실패로 보고한다(해소 결과가 바뀐 재적재라면 T-33 비고대로 DB 초기화 후 전체 적재).
- Neo4j 5.26의 동적 레이블 문법(`SET n:$(expr)`)은 이 환경에서 **확인하지 않았다** → 쓰지 않는다.

**M2 적재 패턴 (v0.2.0)**

```cypher
// 관계 (M2 유형) — 관계 타입은 HOLDS_SHARES와 같이 상수 표(GUARANTEES|CREDIT_ENHANCEMENT|SUPPLIES_TO|MEMBER_OF_GROUP)에서 골라 박는다.
// row.props 안의 start_date/end_date는 문자열이면 date()로 바꾼다(아래처럼 따로 SET).
UNWIND $rows AS row
MATCH (s:Entity {entity_id: row.src_id}), (t:Entity {entity_id: row.dst_id})
MERGE (s)-[r:GUARANTEES {relation_id: row.relation_id}]->(t)
SET r += row.props,
    r.basis_date = date(row.basis_date), r.disclosed_at = date(row.disclosed_at),
    r.start_date = CASE WHEN row.start_date IS NULL THEN null ELSE date(row.start_date) END,
    r.end_date   = CASE WHEN row.end_date   IS NULL THEN null ELSE date(row.end_date)   END,
    r.method = row.method, r.confidence = row.confidence, r.evidence_ids = row.evidence_ids,
    r.extraction_id = row.extraction_id;     // 원문 추출(LLM·규칙)이 아니면 null → 속성 없음

// 추출 활동 — 관계보다 먼저(또는 같은 트랜잭션에서) 적재
UNWIND $rows AS row
MERGE (a:ExtractionActivity {extraction_id: row.extraction_id})
SET a.model_id = row.model_id, a.prompt_version = row.prompt_version, a.pipeline_version = row.pipeline_version,
    a.rule_version = row.rule_version;       // v0.2.2. 없는 값은 null → 속성 없음

// 재무 사실 — fact_id 단일 키로 MERGE (유니크 제약 seek). 기존 4속성 복합 MERGE는 인덱스가 없어 건수 제곱으로 느려진다.
UNWIND $rows AS row
MATCH (e:Entity {entity_id: row.entity_id})
MERGE (f:FinancialFact {fact_id: row.fact_id})
SET f.entity_id = row.entity_id, f.fiscal_year = row.fiscal_year, f.account = row.account, f.fs_div = row.fs_div,
    f.value_krw = row.value_krw, f.disclosed_at = date(row.disclosed_at), f.evidence_ids = row.evidence_ids
MERGE (f)-[:FACT_OF]->(e);
```

### 4.3 전문검색(`entity_name_ft`, cjk) 사용 규칙 (F-11 `search_entities`)

cjk 분석기는 2-gram이라 짧은 질의('삼성')는 관련 없는 이름도 낮은 점수로 함께 돌려준다(T-05). F-11은 다음 순서로 결과를 만든다.

1. 질의가 6자리 종목코드 형식이면 `entity_stock_code` 인덱스로 정확 조회.
2. `name_ko` 또는 `aliases`가 질의와 정확히 같은(공백 제거 후) 엔터티를 맨 앞에 둔다.
3. 나머지는 `db.index.fulltext.queryNodes('entity_name_ft', $q)` 결과를 `score DESC, size(name_ko) ASC, entity_id ASC`로 정렬(결정론).
4. 질의 길이(공백 제거)가 1자면 2-gram이 만들어지지 않으므로 전문검색 대신 `n.search_text CONTAINS $q` + 3의 보조 정렬. 사용자 입력은 항상 파라미터로 넘기고, 전문검색 질의 문자열에서 Lucene 특수문자(`+ - && || ! ( ) { } [ ] ^ " ~ * ? : \ /`)는 이스케이프한다.
5. `listed_only=True`면 `n:Listed` 필터. 상한 `limit`(≤10)은 정렬 뒤에 자른다.

### 4.4 드라이버 알림(경고) 처리

M1 DB에는 M2 관계 유형 데이터가 없어 CQ-06 유형 합집합 질의가 `01N51`(relationship type does not exist)·`01N52`(property key does not exist) 알림을 낼 수 있다(T-05). 결과에는 영향이 없다.
- F-11은 세션/드라이버의 `notifications_disabled_classifications`에 `UNRECOGNIZED`를 넣어이 두 알림을 끈다(전체를 끄는 `notifications_min_severity="OFF"`는 쓰지 않는다. 파라미터 이름은 드라이버 6.4.1 문서로 F-11이 확인). 성능·폐기 예정(DEPRECATION) 알림은 끄지 않는다.
- 4장 DDL이 M2 유형의 관계 유니크 제약을 만들면 유형·속성 토큰이 등록되어 이 알림 자체가 사라진다 — T-09a에서 DDL 적용 전후 측정으로 소멸 확인(D-90, GPT 측정. QA 독립 재측정은 없어 T-34 첫 실데이터 적재 때 integrator가 한 번 확인). 위 설정은 보조 수단으로 남긴다. F-11 구현(`service.py`)은 이 방식(UNRECOGNIZED만 끔)을 쓴다. `cq_cypher_feedback.md` T-14 절의 `notifications_min_severity="OFF"` 기록은 테스트 raw 드라이버 쪽 설명이며 서비스 규칙이 아니다.
- **실데이터 적재 실측(v0.1.3, T-34 R-5)**: 7687 첫 적재(빈 DB)에서 01N51 0, **01N52 1건** — `compute_valid_to`의 읽기 질의가 아직 어떤 관계에도 `valid_to`가 없을 때 `r.valid_to`를 읽어서 난다. 2회차부터 0. **01N50**(label does not exist)은 `coverage()`의 `:Hub`·`:Event`·`:FinancialFact`에서(M1에 해당 레이블이 없을 때) 난다. **03N90**(cartesian product, PERFORMANCE/INFORMATION)은 관계 적재 배치마다 1건 — `MATCH (s:Entity {entity_id: …}), (t:Entity {entity_id: …})`의 두 유니크 조회라 행 폭증이 없다(관계 98,907건 42.8s). 셋 다 결과에 영향이 없고 F-09는 오류로 다루지 않는다. 적재기 로그에서 이 셋을 숨길 필요도 없다(성능 알림은 끄지 않는 4.4 원칙 유지). 경로 질의에서도 CQ-04의 `MATCH (a {…}), (b {…})` 두 유니크 조회가 CartesianProduct로 계획되지만 1×1이라 무해하다(`cq_cypher_feedback.md` T-35 절).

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

성능(SC-05)이 부족하면 Neo4j 5.9+ 수량 경로 패턴(QPP)으로 바꿔 확장 중 가지치기를 강제한다. 문법·결과 동일성은 T-05에서 확인(가변 길이 + `all(...)`과 같은 결과, `SHORTEST 1` 동작). 실데이터 성능은 미측정이라 CQ 파일은 가변 길이 형태를 유지하고, 바꿀지는 T-34 이후 SC-05 실측으로 정한다:

```cypher
MATCH p = (a) (()-[r:HOLDS_SHARES WHERE r.disclosed_at <= $as_of AND (r.valid_to IS NULL OR r.valid_to > $as_of)]-()){1,3} (b)
```

**실데이터 측정(v0.1.3, T-35, 7687, T-36과 동시 읽기 중이라 시간은 참고값)**: 관계 조건 `all(r IN relationships(p) …)`은 가변 길이 확장 안으로 들어가지만, **중간 노드 조건(개인·허브 제외)은 경로를 다 만든 뒤 거른다** — 허브 49개를 빼도 db hits가 거의 같다(CQ-04 삼성전자–삼성물산 13.86M → 13.80M, CQ-05 삼성전자 857K → 838K). 중간 노드 조건까지 QPP 안에 넣은 형태(`(a) (()-[r1 WHERE 가시성]-(m WHERE NOT m:Person AND NOT m.entity_id IN $hub_ids)){0,3} ()-[r2 WHERE 가시성]-(b)`)는 같은 결과(CQ-04 상위 50행 동일, 홉별 경로 수 동일)에 db hits 13.8M → 3.4M이지만 시간은 경우에 따라 빨라지거나(삼성전자–삼성물산 4.3~6.1s → 2.8~4.0s) 느려진다(카카오–삼성전자 0.5~0.7s → 3.1~3.7s). 일관된 이득이 없어 **CQ 파일은 가변 길이 형태를 유지**한다. CQ-04(4홉, 방향 무시)는 연결이 많은 상장사 쌍에서 수 초가 걸리므로 SC-05 판정(T-38)에서 실패하면 이 QPP 형태, 홉별 분할, 또는 시작·끝 양쪽 2홉 결합(F-12 Python)을 후보로 측정한다.

### 5.2 스냅샷 선택 (단건 조회 CQ-01/02/08)

같은 `(rel_type, src, dst, share_class 또는 'UNSPECIFIED', 출처 구분)` 그룹에서 보이는 것 중
`basis_date DESC → disclosed_at DESC → confidence DESC → relation_id ASC` 첫 건 1개.
출처 구분(v0.1.2, D-75) = `r.holder_role IS NOT NULL`(최대주주현황 행이면 true, 타법인출자현황 행이면 false). 새 속성 없이 기존 속성으로 판정한다.
이유: 타법인출자현황 행도 이름 유래 `share_class`(예: COMMON)를 가질 수 있게 되어, 키에 출처를 넣지 않으면 같은 쌍의 상대 회사 최대주주현황 행(COMMON)과 한 그룹이 되어 한쪽 주장이 숨겨진다. v0.1.0/0.1.1에서는 두 출처가 UNSPECIFIED/COMMON으로 자연히 갈렸으므로, 이 키는 기존 결과를 바꾸지 않는다.

```cypher
WITH z, coalesce(r.share_class, 'UNSPECIFIED') AS share_class, r.holder_role IS NOT NULL AS from_holder_report, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC, r.confidence DESC, r.relation_id ASC
WITH z, share_class, from_holder_report, collect(r)[0] AS r
```

- **범용 키(v0.1.2 보완 2, T-14 피드백)**: 관계 유형·방향을 정하지 않는 조회(F-11 `get_relations`, 방향 OUT/IN/BOTH)는 그룹 키에 `type(r)`, `startNode(r)`, `endNode(r)`을 넣는다(`WITH type(r) AS t, startNode(r) AS s, endNode(r) AS e, coalesce(r.share_class,'UNSPECIFIED') AS sc, r.holder_role IS NOT NULL AS from_holder_report, r ORDER BY … WITH t, s, e, sc, from_holder_report, collect(r)[0] AS r`). 단일 유형·고정 방향 CQ 파일은 위 형태와 같은 뜻이다.
- **`min_confidence`는 스냅샷 선택 뒤에 건다**: 선택 전에 걸면 최신 스냅샷이 신뢰도로 빠지고 더 오래된 스냅샷이 대신 "현재 값"으로 나온다. 순서 = 가시성(5.1) → 스냅샷 선택 → `confidence >= $min_confidence`. 경로(5.3)도 엣지마다 같은 순서(F-12 `paths.py`가 이미 이렇게 한다).
- 동률(기준일·공시일·신뢰도 모두 같음)은 `relation_id ASC` 첫 건(T-14 테스트로 고정).

### 5.3 경로 질의의 평행 관계

같은 노드 쌍에 보이는 관계가 여러 개(출처가 다른 같은 사실, 예: A의 타법인출자현황과 B의 최대주주현황)면 Cypher는 엣지 조합마다 경로를 따로 낸다.
- 노드열만 필요한 질의(CQ-03, CQ-05)는 `DISTINCT` 노드열로 줄인다.
- 방향 없는 패턴 `(a)-[r]-(b)`에서 자기 루프는 2행이 될 수 있으나, F-08이 src = dst 관계를 만들지 않으므로(`resolve_self_loops.csv`로 따로 남김, `docs/04_ontology_spec.md` 13.8) 그래프에 생기지 않는다.
- 근거가 필요한 질의(CQ-04)는 엣지 수준 경로를 모두 받고, F-12가 노드열별로 5.2 규칙(+ confidence 곱 최대)으로 대표 경로 1개를 고른 뒤 나머지 관계의 evidence_ids는 대표 엣지의 보조 근거로 붙일 수 있다.

### 5.4 공통 경로 조건

- 중간 노드에서 개인 제외: `all(n IN nodes(p)[1..-1] WHERE NOT n:Person)`
- 허브 제외: `AND NOT n.entity_id IN $hub_ids` (또는 `NOT n:Hub`)
- 노드 중복 금지(순환 제외): `all(i IN range(0, length(p)-1) WHERE NOT nodes(p)[i] IN nodes(p)[i+1..])`
- **`MEMBER_OF_GROUP`은 경로 탐색에 넣지 않는다(v0.2.0 권고)**: `:BusinessGroup` 노드는 소속 회사 수십 개와 이어진 허브라 넣으면 같은 집단 계열사가 모두 2홉 이웃이 된다. 집단 정보는 CQ-13·경로 결과의 노드 속성으로 따로 붙인다. M3 경로 질의 확장 때 확정.
- `max_hops` 상한 6은 질의 문자열 생성 전에 Python에서 검사(가변 길이 상한은 파라미터로 받을 수 없어 문자열에 박는다 — 정수 검증 후 삽입).
- **허브 효과 실측(v0.1.3, T-35, D-105 허브 49개, as_of 2026-12-03)**: 결과 행 수 CQ-03 삼성전자 201 → 103, 카카오 31 → 26 / CQ-05 삼성전자 10,092 → 4,572, 카카오 1,918 → 867 / CQ-04 삼성전자–삼성물산 엣지 경로 3,407 → 1,965(노드열 1,269 → 544). 허브 제외는 결과 크기를 절반 가까이 줄이지만 탐색 비용(db hits)은 줄이지 않는다(5.1).
- **들어옴 위주 비상장 노드(공제조합)**: D-105 기준(열린 관계 ≥ 100 + 나감 ≥ 80%)은 나감 위주 노드만 잡는다. 상장사 수십 곳이 업무상 소액 출자하는 공제조합(건설공제조합 01643635 들어옴 89, 전문건설·소프트웨어·정보통신·전기공사·엔지니어링공제조합 UNR 49~68)은 허브가 아니어서 CQ-05에서 "X → 공제조합 ← 다른 상장사" MIXED 경로를 대량으로 만든다(현대건설 CQ-05 1,050행 → 공제조합 6개 추가 제외 시 322행, 삼성전자 4,572 → 3,995). 허브 목록은 pm 소관(D-105)이라 이 문서는 바꾸지 않고 기준 보완(예: 비상장·들어옴 ≥ 40·나감 ≈ 0)을 pm에 요청한다(T-35 보고서 9장 요청). 질의 규칙(5.4)은 그대로다 — `$hub_ids`에 넣기만 하면 된다.

### 5.5 M2 스냅샷 선택 — 보고서 단위 (v0.2.0, CQ-10~14)

M1 5.2(그룹마다 첫 건 1개)를 M2 유형에 그대로 쓰면 **같은 보고서에 같은 쌍의 행이 여러 개**(예: 같은 피보증인에 채권자·한도가 다른 보증 2건)일 때 1건만 남는다. M2는 다음 규칙을 쓴다.

- 그룹 키 = `(rel_type, src, dst, 출처 키)`, 출처 키 = 주 근거(`evidence_ids[0]`)의 `filer_id`, 없으면 `source_type`(공정위 등).
- 그룹에서 보이는 관계(5.1) 중 **(basis_date, disclosed_at)이 가장 늦은 것 전부**를 낸다(= 그 출처의 최신 보고서에 실린 행 모두).
- 같은 사실을 보증인·피보증인이 각각 공시하면 출처 키가 달라 2행이 나온다(평행 출처, 숨기지 않음 — M1 출처 구분과 같은 원칙).
- 이 규칙은 valid_to가 아직 닫히지 않은 오래된 보고서 행(다음 보고서에 같은 범위 행이 0건이라 닫지 못한 경우, 6.2)도 같은 출처의 새 보고서가 있으면 숨긴다. CQ-10 회귀 테스트(`ontology/tools/validate.py` 5장 끝).
- `min_confidence`는 M1과 같이 스냅샷 선택 뒤에 건다.

```cypher
MATCH (ev:Evidence {evidence_id: r.evidence_ids[0]})
WITH z, coalesce(ev.filer_id, ev.source_type) AS source_key, r
ORDER BY r.basis_date DESC, r.disclosed_at DESC
WITH z, source_key, collect(r) AS rs
UNWIND [q IN rs WHERE q.basis_date = rs[0].basis_date AND q.disclosed_at = rs[0].disclosed_at] AS r
```

- 범용 조회(F-11 `get_relations`)가 M2 유형을 낼 때도 이 규칙이다(그룹 키에 `type(r)`, `startNode(r)`, `endNode(r)`). HOLDS_SHARES는 5.2 그대로.
- 경로 질의(F-12)에 M2 유형을 넣을 때의 엣지 선택은 M3에서 정한다(5.4 참고).

## 6. valid_to 계산 규칙 (적재기 F-09)

0.5절의 가시성은 `valid_to`에 의존하지만 0.4/0.5절은 누가 `valid_to`를 채우는지 정하지 않는다. 정형 API 관계에 대해 다음 규칙을 적용한다(`docs/04_ontology_spec.md` 6.4, 변경 요청 CR-03, v0.1.3 개정 D-109).

- 범위 키: `(filer_id, api_endpoint, rel_type)` — 같은 회사가 같은 API로 낸 정기보고서의 연속 스냅샷. 관계의 보고서 = primary evidence(`evidence_ids[0]`)의 `rcept_no`.
- **보고서 순서**(v0.1.3): 범위 키 안의 보고서(관계가 1개 이상 적재된 것 = status 000이고 관계 행이 있는 것)를 **(`basis_date`, `rcept_no`) 오름차순**으로 늘어놓는다. `rcept_no`는 접수일 8자리 + 일련번호라 같은 기준일 안에서는 접수 순서와 같다.
- 관계 r의 보고서 R **바로 다음 보고서 N**이 있으면 `r.valid_to = max(N.rcept_dt, r.disclosed_at)`. 없으면 valid_to 없음(열림).
  - N은 basis_date가 더 늦은 보고서(정기 다음 연도)이거나, **basis_date가 같고 rcept_no가 더 늦은 접수본**(정정본 등, 6.1)이다. basis_date가 더 늦은 보고서가 여럿이면 그중 가장 이른 것(= v0.1.2의 "다음 기준일 보고서 중 가장 이른 접수일"과 같음).
  - N에 같은 (src, dst, share_class) 행이 다시 있으면 새 스냅샷이 대체하고, 없으면 처분·해소된 것으로 본다. 두 경우 모두 같은 규칙.
  - N이 013(데이터 없음)이거나 `-`·합계 행만 있어 관계가 0건이면 N으로 치지 않는다(닫지 않는다. 미제출과 0건을 구분할 수 없음).
  - **`max(…, disclosed_at)` 하한(v0.1.3)**: N이 R보다 먼저 접수되었거나 같은 날 접수되면(예: FY2022 정정본이 FY2025 보고서와 같은 날 또는 뒤에 접수) r은 공시되는 순간 이미 대체된 스냅샷이다. 이때 `valid_to = disclosed_at`(빈 구간)으로 두어 어떤 as_of에도 보이지 않게 하고, SHACL은 `disclosedAt <= validTo`를 허용한다. 실데이터(7687, v0.1.2 규칙): valid_to = disclosed_at 124건, valid_to < disclosed_at **48건**(FY2022, 6보고서) — 하한 적용 시 48건의 값만 바뀌고 가시성은 같다(둘 다 안 보임).
- 계산은 전체 재계산·멱등(v0.1.2와 같음). 결과 통계 `closed/opened/unchanged`는 값이 바뀐 건수다.
- 적재 연도 사이의 빈 연도(M1: FY2022와 최신만 적재)는 "알려진 다음 보고서"까지 열려 있는 것으로 본다. 한계로 문서화.
- LLM·규칙 관계와 공정위 관계의 `valid_to`는 6.2(v0.2.0).
- 단위 테스트 기준(F-09 재작업): 같은 범위 키에 basis 2022-12-31 보고서 A(2023-03-23)·B(2023-08-25), basis 2025-12-31 보고서 C(2026-03-26) → A 관계 2023-08-25, B 관계 2026-03-26, C 관계 없음. 같은 basis·같은 날 접수 2건 → 앞 rcept_no 관계 = 그 날짜(= disclosed_at). basis 2022 보고서 D(2026-12-01)·basis 2025 보고서 E(2026-03-20) → D 관계 = 2026-12-01(하한). 2회 실행 시 값 불변.

### 6.1 정정보고서 (U-04) — v0.1.3 확정 (T-35, D-109)

1. **"한 응답의 `rcept_no`는 하나"(T-16)는 전체 데이터에서 성립하지 않는다**(T-34 실측, `docs/reports/t34_report.md` 10절). 행 있는 응답 10,894개 중 rcept_no 2개 이상 **90**(2개 80, 3개 이상 10). 그중 **84**는 한 응답 안 `stlm_dt`(결산기준일)가 서로 다른 경우(결산월 변경·분기 결산 법인 등, 예: 01535150 FY2025 2025-03-31·06-30·09-30·12-31 4개)라 basis_date가 달라 6장 기본 규칙으로 처리된다. **6응답(3사)**은 같은 `stlm_dt`에 접수본이 2개다 — 원보고서와 나중 접수본(정정 추정)이 한 응답에 함께 온 경우.
2. **같은 basis_date의 더 늦은 접수본을 "다음 보고서"로 본다(규칙 후보 채택)**. 6장 보고서 순서 (basis_date, rcept_no)가 이 규칙이다. 근거(7687 읽기 계산, 적재·쓰기 없음): 해당 범위 키는 그래프 전체에서 **5개뿐**(01011526 hyslr·otr, 01098792 hyslr·otr, 01494118 hyslr, 모두 basis 2022-12-31), 관계 64건 = 5.2 스냅샷 키 그룹 **32쌍**(모든 관계가 짝이 있고, 32쌍 모두 지분율·주식수·장부가액이 원본과 같음). 규칙 적용 시 원본 쪽 **32건의 valid_to가 나중 접수본 접수일로 앞당겨지고**(01011526 15건 → 2023-08-25, 01098792 12건 → 2025-03-05, 01494118 5건 → 2023-12-15; 지금은 모두 FY2025 접수일 2026-03-23/26), 가시 구간이 겹치는 **평행 쌍 32 → 0**. 나중 접수본 쪽 32건과 그 밖의 관계 98,843건의 valid_to는 바뀌지 않는다(열림/닫힘 수 56,090/42,817 그대로). 기본 as_of(2026-12-03)에서는 64건이 이미 모두 닫혀 있어 CQ 결과가 바뀌지 않고, 2023-08~2026-03 사이 과거 as_of의 경로·집계 질의에서만 중복 엣지가 사라진다. 단건 조회(5.2)는 전에도 나중 접수본을 골랐으므로 같다.
   - 정정 여부(보고서명 "[기재정정]")를 몰라도 이 규칙은 성립한다: 같은 기준일의 더 늦은 접수본은 정정이든 재제출이든 그 시점의 최신 공시이고, 앞 접수본에만 있던 행은 "처분·해소"와 같은 방식으로 닫힌다. 따라서 **정정 판별용 DART 호출(공시검색 `list.json`)은 이 결정에 필요 없다**(U-04 (c)).
   - 앞 접수본과 뒤 접수본의 `report_name`은 둘 다 F-03 합성값("사업보고서 (2022.12)")이라 CQ-06에서 구분되지 않는다. 구분은 `rcept_no`·`rcept_dt`로 한다(추측으로 "[기재정정]"을 붙이지 않는다 — 13.6 유지).
3. **정기 기간 밖 접수(최종본만 응답)는 v0.1.1 판단을 유지한다**: `disclosed_at` = 받은 보고서(최종본)의 접수일, 원보고서 접수일로 당기지 않는다(정정 내용이 그 날짜에는 알려지지 않았으므로 당기면 누수). 실측(T-34, 기준일 다음 날~+120일 밖): FY2025 **532보고서/277사**(5,334관계), FY2022 **684보고서/376사**(6,050관계). 기간 밖 회사의 거의 전부가 그 연도 모든 보고서가 기간 밖(FY2025 276/277, FY2022 372/376) → 원보고서는 응답에 없고 최종본 1개만 온 경우다. 효과: 원보고서 접수일~최종본 접수일 사이 as_of에는 그 회사의 그 연도 관계가 보이지 않고, 직전 연도 관계가 그 사이 열린 채 보인다(누수 없음, 커버리지 감소 — FY2025 기준 277사가 2026년 3~4월 as_of에서 해당). 백테스트(M3) 한계로 기록한다.
   - 극단 사례: 직전 연도 최종본이 다음 연도 보고서와 같은 날 또는 뒤에 접수되면(예: 00101044 FY2022 20261201000337, FY2025 20261201000350) 직전 연도 관계는 어떤 as_of에도 보이지 않는다(6장 하한, FY2022 172관계/6보고서). 그 시점에 더 새 기준일 공시가 이미 있으므로 맞는 동작이다.
4. **정정 여부 판별(DART `list.json`)은 하지 않는다**(M1). 위 1~3이 판별 없이 정해지기 때문이다. 나중에 Evidence에 보고서명("[기재정정]")을 실어야 하면(CQ-06 표시 개선, M2 이후) 호출 수 추정: 기간 밖 회사만 FY2022 376 ∪ FY2025 277 = 약 617회, 전수 FY2022 2,732 ∪ FY2025 2,710 = 약 3,062회(회사당 1회, 두 연도 함께) — 그때 사용자 확인.

### 6.2 M2 valid_to (v0.2.0)

**사업보고서 본문 추출, LLM·규칙 (근거 source_type = DART_DOC)**
- 범위 키: `(filer_id, 'DART_DOC', rel_type)`. 섹션은 키에 넣지 않는다(같은 유형이 해마다 다른 목차 번호로 나올 수 있음).
- 보고서 순서·다음 보고서 N·하한은 6장과 같다: (basis_date, rcept_no) 오름차순, `valid_to = max(N.rcept_dt, disclosed_at)`.
- **N은 같은 범위 키의 관계가 1건 이상 추출된 보고서만 친다**(보수적, M1의 "0건이면 닫지 않음"과 같은 원칙). 추출 0건은 "실제로 보증이 없어짐"과 "추출 실패·섹션 미탐지"를 구분할 수 없기 때문이다. 대신 5.5 보고서 단위 스냅샷이 같은 출처의 더 새 보고서가 있으면 옛 행을 숨긴다.
- F-14/F-15가 "섹션은 찾았고 해당 없음"을 명시적으로 기록하게 되면(6.3) 그 보고서도 N으로 칠 수 있다 — 그때 변경 요청.

**공정위 OpenAPI (근거 source_type = FTC_API)**
- 범위 키: `('FTC_API', api_endpoint, rel_type)`. 회사가 아니라 **지정년월 전체**가 한 "보고서"다.
- 순서: 지정년월 오름차순. 관계 r의 지정년월 바로 다음 지정년월 N이 있고, **수집 매니페스트에서 N이 완전 수집(그 엔드포인트의 실패 0건, 6.3)** 이면 `valid_to = N의 1일`. 불완전하면 닫지 않는다(전수 목록이 아니면 "빠짐"을 "탈퇴"로 오판).
- N에 같은 (회사, 집단) 소속이 다시 있으면 새 관계가 대체하고, 없으면 탈퇴로 본다.

**사업보고서 계열회사 현황 (Q7 (b) 경로, LLM)**: DART_DOC 규칙 그대로.

### 6.3 수집 매니페스트와 스키마의 관계 (C-6, v0.2.0)

**결정: 매니페스트는 OWL·Neo4j 스키마에 넣지 않는다**(그래프 노드·속성 없음, `kgraph.ttl` 변경 없음). 매니페스트는 수집(F-03, M2 F-07·F-05)이 남기는 운영 기록이고, 형식·경로·상태 이름은 **T-51(planner, `docs/02_features.md` F-03 M2 소절)** 이 정한다(D-163 (4), T-51 R5). 이 절은 스키마·적재 규칙이 매니페스트를 쓸 때 **필요한 최소 조건**만 적는다. `docs/02_features.md` v0.2.8 F-03 "M2 확장"(T-51, D-169 done)과 대조해 DART 쪽은 모두 충족함을 확인했다(새 요구 없음).

| 스키마 쪽 쓰임 | 매니페스트에 필요한 것 | T-51 R1 대응 |
|---|---|---|
| 6장 "N이 0건이면 닫지 않음"의 원인 구분(열린 FY2022 관계 분류, D-150 C-6) | (corp_code, endpoint, bsns_year, reprt_code)별 상태. 정상이면서 관계 0건(`-`·합계 행만)은 `관계 생성 행 수 = 0`으로 구분 | v0.2.8 확정 상태 5종 OK·EMPTY·NOT_TARGET·SKIPPED·FAILED(D-167·D-169) + 관계 생성 행 수 — 충분 |
| 6장 보고서 식별 | 행마다 접수번호 목록 | 접수번호 목록 |
| 6.2 FTC 닫기 조건 (F-07, M2) | 지정년월 × 엔드포인트별 실패 0건 여부 | F-07 캔버스에서 같은 형식으로 확장 요청 |
| 6.2 DART_DOC 다음 보고서 판정 (F-05/F-14, M2) | 문서·섹션별 "섹션 찾음 / 못 찾음 / 실패" — 지금 규칙(추출 1건 이상만 N)은 이것 없이 동작 | 선택. 나중에 규칙 완화 시 요청 |

- **6장 규칙 자체는 매니페스트가 없어도 그대로 동작**한다(지금 결과 불변). 매니페스트로 원인을 분류한 뒤 표시·규칙을 바꿀지는 별도 결정이다(D-153 (b)). 규칙을 바꾸게 되면 architect가 6장을 개정하고 버전을 올린다.
- RDF 내보내기(F-10)에도 매니페스트는 나가지 않는다. 필요하면 나중에 `prov:Activity`(수집 실행) + `dcat` 배포로 표현할 수 있으나 M2 CQ에 필요 없어 정의하지 않는다(과설계 금지).

## 7. RDF 내보내기 규칙 (F-10)

| 대상 | IRI |
|---|---|
| 엔터티 | `https://w3id.org/kgraph/id/entity/` + `entity_id`에서 `:`를 `-`로 바꾼 값 (예: `UNR:9a1b...` → `.../entity/UNR-9a1b...`) |
| 관계 | `https://w3id.org/kgraph/id/relation/` + `relation_id`에서 `rel:` 제거 |
| 근거 | `https://w3id.org/kgraph/id/evidence/` + `evidence_id`에서 `ev:` 제거 |
| 재무 사실 (v0.2.0) | `https://w3id.org/kgraph/id/financial-fact/` + `fact_id`에서 `fin:` 제거 |
| 추출 활동 (v0.2.0) | `https://w3id.org/kgraph/id/extraction/` + `extraction_id`에서 `ext:` 제거, 관계에 `kg:extractedBy` |
| 이벤트 | `.../id/event/` + ID (M3에서 확정) |
| 코드 | `https://w3id.org/kgraph/code/{market|method|source-type|ksic|account}/{CODE}` (account는 v0.2.0) |

- 원래 ID 문자열은 항상 리터럴(`kg:entityId`, `kg:relationId`, `kg:evidenceId`)로 함께 내보낸다(IRI 역변환에 의존하지 않음).
- 타입은 모두 명시한다: 상장사는 `kg:Organization`과 `kg:ListedCompany` 둘 다. (추론 없이 SPARQL이 동작하도록)
- 유형별 src/dst 속성만 쓰고 범용 `kg:hasSource`/`kg:hasTarget`은 쓰지 않는다(SHACL이 막음). 범용 질의는 `?p rdfs:subPropertyOf kg:hasSource`로 한다(CQ-06).
- 날짜는 `xsd:date`, 지분율·신뢰도는 `xsd:decimal`, 주식수·장부가액·사업연도는 `xsd:integer`.
- (v0.2.0) `amountOriginal`·매출/매입 비중은 `xsd:decimal`, `amountKrw`·`valueKrw`는 `xsd:integer`(Neo4j FLOAT `value_krw`는 반올림 없이 정수로 — 공시값은 원 단위 정수), `currency`·`amountBasis`·`enhancementType`·`fsDiv`는 문자열, 계정은 `kgc-acct:{CODE}` IRI. 재무 사실은 `kg:reportingEntity`로 엔터티에 잇는다.
- KSIC: 데이터에 나온 코드마다 `kgc-ksic:{코드}`(skos:Concept + fibo IndustrySectorClassifier, skos:notation) 와 2자리 중분류 개념을 만들고 `skos:broader`로 직접 잇는다.
- `as_of` 인자를 주면 그 시점에 보이는 관계만 내보낸다(0.5절 가시성). 생략하면 전체 스냅샷을 `validTo` 포함해 내보낸다.
- 검증: **내보낸 데이터와 `ontology/kgraph.ttl`을 한 그래프로 합친 뒤** `pyshacl`로 `shapes.ttl` 검증(inference 없음), 위반 0건.
  pyshacl의 `ont_graph`(CLI `-e`)는 `inference="none"`이면 데이터에 섞이지 않아(0.40.2 확인) 코드 개념·클래스 계층을 쓰는 제약이 조용히 통과한다. 반드시 직접 합친다(`ontology/tools/validate.py`의 `run_shacl` 참고).
- CQ SPARQL도 데이터 + `kgraph.ttl`을 합친 그래프에서 실행한다(CQ-06이 `kg:logicalCode`, `rdfs:subPropertyOf`를 씀).
- rdflib로 경로 질의를 직접 만들 때: UNION 분기 안에 BIND/UNION/OPTIONAL을 중간에 넣지 말 것(조인이 바인딩 없이 평가되어 4홉에서 수 분 이상 걸림). `cq_queries/CQ-04.rq` 구조를 따른다.
