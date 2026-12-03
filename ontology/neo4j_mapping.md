# kgraph 저장 매핑: 논리 코드 ↔ OWL IRI ↔ Neo4j (v0.1.3)

- v0.1.1 (2026-12-02, T-17): 2.3 `source_row_count` 추가·장부가액 단위 확정, 2.5 같은 relation_id 입력 행 합산 규칙(F-08), 4장 관계 유니크 제약 전환(D-56 채택)·APOC 없는 적재 패턴·Community 제약 범위·전문검색 사용 규칙·경고 처리, 6.1 정정보고서 메모. 변경 이력은 `docs/04_ontology_spec.md` 12장.
- v0.1.2 (2026-12-02, T-20 후속): 2.3 타법인출자현황 행의 이름 유래 `share_class`, 2.6 F-08 ID 입력 이름 규칙(UNR·PER, 동명이인 분리), 5.2 스냅샷 키에 출처 구분 추가(D-75~D-78), 2.5 T-18 전체 수치·otr 합>100은 최댓값·완전 중복 행 1회(D-79), 2.7 F-03 최대주주현황 전처리(ditto·열 어긋남·LARGEST 0명 fallback, D-80).
- v0.1.2 보완 (2026-12-02, T-30 후속, D-87): 2.6-3 동명이인 분리 비교 조합에 출생연도 괄호 표기 추가. TTL 변경 없음.
- v0.1.2 보완 2 (2026-12-02, T-31a·T-23, D-95~D-97): 2.6-3 출생 표기가 없으면 구분자 `|`도 붙이지 않음(D-87 문구 정리), 2.6-6 엄격 키 우선·상장사 변형 키 예외 폐지와 보정 파일 대체(G1), 2.7-1·2.7-3 문구 정리(T-19 판정), 4.4 알림 실측 반영, 5.1 QPP 지원 확인, 5.2 범용 스냅샷 키·`min_confidence` 적용 순서, 5.3 자기 루프. TTL·SHACL·CQ 질의 본문 변경 없음.
- v0.1.3 (2026-12-03, T-35, D-109): **6장 valid_to 규칙 변경** — 다음 보고서 = 같은 범위 키에서 (basis_date, rcept_no) 순서로 바로 다음 보고서(같은 basis_date의 더 늦은 접수본 포함, U-04 확정), valid_to < disclosed_at이면 disclosed_at으로 올림(SHACL `disclosedAt <= validTo`로 완화). 6.1 확정(T-34 실측). 2.3 범위 밖 지분율은 F-03이 None으로 두고 행 목록 보존(R-1). 2.7-2 열 어긋남 복구 규칙 불필요(D-85 (a)), 2.5 원천 행 다이제스트 불필요(D-85 (b)). 4.4 실데이터 알림 기록(R-5). 5.1·5.4 실데이터 PROFILE·허브 효과. CQ-09 `peer:Entity:Listed`. 변경 이력 `docs/04_ontology_spec.md` 12·15장.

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
| `book_value_krw` | `kg:bookValueKrw` (integer, 원) | `book_value_krw` (INTEGER) | `trmend_blce_acntbk_amount` — **원 단위 그대로, 환산 없음**(T-17 U-07, D-69). 음수 공시값도 보존 |
| `acquisition_purpose` | `kg:acquisitionPurpose` | `acquisition_purpose` (STRING) | `invstmnt_purps` |
| [요청] `share_class` | `kg:shareClass` (COMMON/PREFERRED/OTHER) | `share_class` (STRING) | 최대주주현황: `stock_knd`(부록 A, D-66). 타법인출자현황: 피출자명(`inv_prm`)에 주식 종류 표기가 있을 때만 F-08이 이름에서 떼어 채움, 없으면 없음(v0.1.2, D-75) |
| [요청] `holder_role` | `kg:holderRole` (LARGEST_SHAREHOLDER/RELATED_PARTY) | `holder_role` (STRING) | 최대주주현황 행에만. 판정 규칙 부록 B (D-67). **보고서당 LARGEST가 여러 명일 수 있음** |
| `source_row_count` (v0.1.1) | `kg:sourceRowCount` (integer ≥ 2) | `source_row_count` (INTEGER) | F-08이 2.5 규칙으로 여러 원천 행을 합쳤을 때만 기록(1행이면 키 없음) |
| [요청] `holder_relation_raw` | `kg:holderRelationRaw` | `holder_relation_raw` (STRING) | `relate` |
| `is_related_party` | 대체됨 | (저장 안 함) | `holder_role = 'RELATED_PARTY'`로 대체 요청 |

주의: 0.4절 `props` 키 `shares`는 Neo4j·RDF에서 `share_count`/`kg:shareCount`로 이름이 바뀐다(다른 수량과 헷갈리지 않게). F-09가 변환한다.

**범위 밖 지분율 (v0.1.3, T-35 R-1, D-109)**: 원천 지분율이 0~100 밖이면(실데이터 5행: 562500.35, 12792631.44, 997, 200, 204 — 모두 입력 오기) **F-03이 그 행의 `share_ratio`를 None으로 두고** 관계는 그대로 낸다. 보유 사실·주식수·장부가액은 유효하기 때문이다. 원문 값은 버리지 않고 수집 리포트 `anomalies.ratio_out_of_range`(건수)와 행 목록(corp_code, rcept_no, API, 원문 이름, 원문 값)으로 남긴다. 2.5 합산은 None을 건너뛰므로 다른 행 값만 쓴다. F-09의 `invalid_share_ratio` 거부(0~100 밖이면 관계 거부)는 **마지막 방어선으로 유지**한다(정상 입력이면 0건). SHACL은 바뀌지 않는다(`kg:shareRatio` 0~100, 결측은 경고 `지분율 결측`). 적용 전(F-03 재작업·재정규화·재적재 전)까지는 D-105대로 5건 거부 상태가 M1 알려진 한계다.

### 2.4 M2+ 관계 속성

`amount_krw`, `currency`, `amount_orig`, `creditor_name`, `start_date`, `end_date`, `enhancement_type`, `sales_ratio`, `product`는 M2 스키마(v0.2)에서 OWL 속성으로 정의한다. 그 전까지 Neo4j 속성 이름은 0.4절 키를 snake_case 그대로 쓴다(날짜는 DATE 타입).

### 2.5 같은 relation_id 입력을 갖는 원천 행 합산 (v0.1.1, T-17 U-06, D-68)

같은 보고서·같은 API 안에서 **relation_id 입력 6개**(rel_type, 해소된 src_id, 해소된 dst_id, basis_date, share_class 또는 "", primary evidence_id)가 같은 행이 2개 이상이면 F-08이 **끝점 해소 후** 1건으로 합친다. relation_id 공식(`ids.make_relation_id`)은 바꾸지 않는다. 즉 "relation_id가 같은 행들 = 관계 1건".

실데이터 표본(T-16): 타법인출자현황 12그룹(취득 건별·투자목적별 분할, 행의 약 0.2%), 최대주주현황 3그룹(같은 이름 2행). 각주 꼬리표 제거나 해소로 이름이 같아지는 경우도 포함된다.

T-18 전체(v0.1.2, D-79): 타법인출자현황 원문명 기준 FY2025 50그룹(추가 52행)·FY2022 61그룹(63행). F-08 정리명 + 이름 유래 share_class(D-75) 기준으로는 FY2025 70그룹(72행, 48보고서)·FY2022 79그룹(83행, 44보고서) — 그중 지분율 반복(같은 값) 30·27, 서로 다름(합) 37·43, 합>100 6·4. 최대주주현황 개인은 동명이인 분리(2.6-3) 뒤 같은 사람·같은 종류 합산 그룹 FY2025 1·FY2022 5. 규모가 행의 0.3% 안팎이라 이 절의 규칙으로 충분하다.

| 필드 | 합산 규칙 |
|---|---|
| `shares` | None이 아닌 값의 합. 모두 None이면 None |
| `book_value_krw` | None이 아닌 값의 합. 모두 None이면 None |
| `share_ratio` (otrCprInvstmntSttus) | None이 아닌 값만 본다. 0개 → None. 소수 둘째 자리 반올림 값이 모두 같으면 그 값(공시가 합산 지분율을 행마다 반복한 경우, 예: 강릉엘앤디 50.0/50.0). 다르면 합 |
| `share_ratio` (hyslrSttus) | None이 아닌 값의 합(행마다 각자 보유분) |
| `share_ratio` 상한 | (otr) 서로 다른 값의 합이 100을 넘으면 행들이 나눠 가진 지분이 아니라는 증거이므로 **합 대신 최댓값**(v0.1.2, D-79; T-18 전체 FY2025 6그룹·FY2022 4그룹, 예: 파라다이스호텔 부산 69.52/100 → 100, 북팔 93.92/71.43 → 93.92). (hyslr) 합이 100을 넘으면 100으로 자른다. 둘 다 해소 리포트에 이상치로 기록 |
| 완전히 같은 원천 행 | (v0.1.2, D-79) API 응답의 모든 필드(rcept_no 포함)가 같은 행은 중복 행으로 보고 **1번만 센다**(합산하지 않음, `source_row_count`에도 넣지 않음), 리포트에 기록. T-18 전체 1행(FY2022 강윤근) |
| `acquisition_purpose` | None이 아닌 서로 다른 값을 원천 행 순서대로 `" / "`로 연결(예: "일반투자 / 경영참여") |
| `holder_role` | 한 행이라도 LARGEST_SHAREHOLDER면 LARGEST_SHAREHOLDER, 아니면 RELATED_PARTY |
| `holder_relation_raw` | 서로 다른 원문 값을 순서대로 `" / "`로 연결 |
| `share_class` | 그룹 키라 모두 같음 |
| `confidence` | 행별 confidence의 최솟값 |
| `evidence_ids` | 그룹 키(primary)라 같음. 그대로 |
| `source_row_count` | 합친 행 수 n (n ≥ 2일 때만 키를 둔다) |

- 합산 후에도 출력에 같은 relation_id가 있으면 그것은 버그다 → F-08은 오류로 중단하고 행을 리포트한다(F-08 완료 조건 유지).
- F-09는 한 번의 적재 입력 전체에서 같은 relation_id가 2개 이상이면 **덮어쓰지 않고 거부**(rejected 카운트 + 리포트)한다. DB 수준에서는 4장 관계 유니크 제약이 같은 ID의 다른 끝점 관계 생성을 막는다.
- ~~한계: 같은 보고서의 동명이인 개인은 합쳐진다~~ → v0.1.2: 동명이인으로 보이는 행은 2.6 규칙으로 PER: ID를 나눈 뒤 합산하므로 서로 다른 사람은 합쳐지지 않는다(D-78).

### 2.6 F-08 ID 입력 이름 규칙 (v0.1.2, D-75~D-78)

F-00 ID 함수(`make_unresolved_id`, `make_person_id`, `make_relation_id`)의 공식은 그대로다. 이 절은 **함수에 넘기는 이름 인자**를 정한다. 이름 정리 함수는 `kgraph.resolve.names.clean_name` 하나만 쓰고(F-16 등 다른 생산자도 import), 그 규칙을 바꾸면 UNR:/PER: ID가 바뀌므로 바꾸기 전에 architect에 알리고 실데이터는 초기화 후 재적재한다(T-33 비고와 같음).

1. **피출자명의 주식 종류 → `share_class`** (타법인출자현황 dst): `clean_name`이 떼어 낸 종류 표기(괄호 `(보통주)`·`(우선주)`·`(1종종류주)`·`(RCPS)`, 꼬리 `X 보통주`·`X - 우선주`, 상장 우선주 종목명 `삼성전자우`는 어간이 상장사일 때만)를 `props.share_class`로 옮긴다. 분류는 부록 A 순서와 같은 뜻: 우선·RCPS·CPS·상환/전환우선 → PREFERRED, 의결권없 → OTHER, 보통·의결권있 → COMMON, 종류주·N종·후배주·기타주식 → OTHER. 표기가 없으면 None. 이 값은 relation_id 입력에 들어가므로 같은 회사의 보통·우선 행이 서로 다른 관계가 되고, 2.5 합산은 같은 종류끼리만 일어난다.
2. **UNR: ID** = `make_unresolved_id(clean_name(raw).main)` — 각주·상태·주식 종류 꼬리표를 뗀 이름. 같은 법인의 각주 변형이 한 엔터티가 된다. 엔터티 `name_ko`도 같은 정리명, 원문은 `resolve_report.csv`에 남긴다.
3. **PER: ID** = `make_person_id(filer_corp_code, 이름키)`. 이름키는 기본적으로 정리명(각주 제거). 단 **한 보고서(같은 evidence) 안에서 같은 정리명의 개인 행이 2개 이상이고, 그 행들의 (relate 비교 키, 원문 각주 꼬리표) 조합이 2가지 이상이면 서로 다른 사람으로 본다**: 각 행의 이름키 = `정리명 + "#" + relate 비교 키 + "|" + 각주 꼬리표(없으면 빈 문자열)`. 각주 꼬리표 = `clean_name`이 버린 **각주 표기만**(괄호 `(주N)`·`(*N)`·`(N)`·`(*)`, 꼬리 `*`·`*N`·`주N)`)을 원문 순서대로 공백 없이 이어 붙인 문자열. 주식 종류·상태·구상호 표기는 넣지 않는다(같은 사람의 보통·우선 행이 갈라지지 않게). **(v0.1.2 보완, D-87) 비교 조합의 세 번째 요소로 원문 괄호의 출생연도 표기를 넣는다**: 이름키 = `정리명 + "#" + relate 비교 키 + "|" + 각주 꼬리표`, 그리고 출생 표기가 **있을 때만** 끝에 `"|" + 출생 표기`를 붙인다. **출생 표기가 없으면 구분자 `|`도 붙이지 않는다**(v0.1.2 보완 2, D-96 — 그래야 D-87 이전에 분리된 PER ID가 그대로다. 각주 꼬리표에는 `|`가 들어가지 않아 두 꼴이 충돌하지 않는다). 출생 표기 = 원문 괄호 내용(공백 제거)이 출생연도·생년월일 꼴일 때만 그 문자열(`(72년생)`→`72년생`, `(1972년생)`·`(1972.03)`·`(1972)` 등 19xx/20xx 네 자리 연도 또는 두 자리+`년생`/`년`/`생`). 출생 표기가 다르면 다른 사람이다. **넣지 않는 괄호**: 다른 표기의 같은 이름(한자 병기 `(朴相俊)`, 로마자 `(JIN TAO)`, 한글 본명·통칭 `(조현민)`), 역할·상태 `(등기)`, 구명 `(前 X)` — 같은 사람의 다른 라벨이거나 행 설명이라 정체성 구분 근거가 아니다. 1~3자리 숫자만 있는 괄호 `(36)`은 지금처럼 각주로 본다(실데이터에서 연번 1~46). 기본 이름키(분리 조건이 아닐 때)와 `make_person_id` 공식은 바뀌지 않는다. relate 비교 키 = 공백·개행 제거 원문(D-67과 같은 정규화, ditto는 F-03이 처리한 값). 조합이 1가지면 같은 사람(기본 이름키)으로 보고 같은 주식 종류 행은 2.5로 합산한다.
   - 표본 판정: 두산에너빌리티 FY2025 박상현(특수관계인 131주 / 등기 임원 0→17,270주 "자사주 상여금") → 2명. 카카오 FY2025 최용석 (주1)(50→0주 "특수관계 해소") / (주2)(4,550→9,296주 "주식매수선택권 행사") → 2명. 두산 박상현(친인척, 보통주식 + 종류주식) → 1명, 종류별 2관계. 코오롱글로벌 FY2022 김종하(계열사임원 2행, 같은 표기) → 구분 근거 없음 → 1명으로 합산(리포트에 "동명 구분 불가"로 기록).
   - 분리된 ID는 연도마다 달라질 수 있다(다음 해 1행만 나오면 기본 이름키). `valid_to` 범위 키는 (filer, API, rel_type)이라 이전 스냅샷은 그대로 닫히므로 질의 결과에는 문제가 없다. 사람 단위 연도 간 추적은 M1 범위 밖.
   - 잘못 나누는 경우(같은 사람이 주식 종류별로 다른 각주를 단 경우)는 CQ-02에 같은 이름이 2행으로 보일 뿐 합계 지분율은 같다. 잘못 합치는 것보다 덜 해롭다고 판단했다.
   - 실데이터 영향(D-87): 출생 표기 행 FY2025 0·FY2022 2(01199727 박상준 `(72년생)`/`(60년생)`, 같은 보고서·같은 relate·각주 없음) → 1그룹이 2명으로 나뉜다(T-30 수치 FY2022 same_person_indistinct 5→4, split 2→3). 그 밖의 PER ID는 바뀌지 않는다. 넣지 않는 사람 괄호 행(별칭·한자·로마자 FY2025 16·FY2022 12, `(등기)` 5·5)은 그대로.
   - T-18 전체(D-78): 분리 대상 그룹 FY2025 4(그중 1은 열 어긋남 보고서 — F-03 `column_shift` 건너뛰기 대상, 2.7)·FY2022 2(김병철 사내이사/임원, 박종규 본인/임원). 분리하지 않고 합산되는 같은 이름·같은 종류 그룹 FY2025 1·FY2022 5.
4. 위 1~3을 적용한 뒤 2.5 합산을 한다(합산 키 = relation_id 입력).
5. (확인 완료, D-75) `(우1)`·`(우1,2)`는 각주가 아니라 상장 우선주 표기다(T-18 원문: 두산 계열 `솔루스첨단소재(우1,2)(주6)(주7)` — 솔루스첨단소재 1우·2우B). `names.py`의 `_SC_PREF_RE` 동작(PREFERRED)이 맞고, 모듈 주석의 각주 예시 `(우1,2)`만 고친다.
6. **(v0.1.2 보완 2, D-95) 엄격 키 우선, 상장사 변형 키 예외 없음.** 이름 해소 단계는 F-08 순서 그대로 (0) 보정 파일 → (1) corp_code → (2) 엄격 키 완전 일치(EXACT) → (3) 별칭·변형 키(ALIAS) → … 이다. 한 단계에서 후보가 **1개로 정해지면 그 단계에서 끝난다**. 상장사 마스터 밖(corpCode 이름표) 후보 1개로 정해졌는데 같은 변형 키에 상장사가 1개 있다는 이유로 상장사로 바꾸는 예외(구현 `_listed_variant`, detail `variant_listed_over_directory`)는 두지 않는다. D-76 조건 3의 동명 처리(형태 → 상장사 1개 → UNR)는 **같은 단계 후보가 2개 이상일 때만** 쓴다.
   - 이유: (a) 예외는 엄격 일치보다 변형 일치(음역 `씨제이` ↔ `CJ`)를 앞세워 F-08 우선순위를 뒤집고, 앞으로 들어올 모든 이름에 적용된다. (b) 실데이터 대상 4개 이름 중 1개(`(주)아이에스씨`)는 상장사 쪽이 맞는지 판단할 수 없어 일반 규칙으로 쓸 근거가 부족하다. (c) 나머지 3개 이름(5행)은 보고 회사가 그 상장사의 계열사라 **제출회사 범위** 보정 행으로 정확히 같은 결과를 낸다. 보정 파일(`config/alias_overrides.csv`, `filer_id` 범위)은 이미 있고 이유를 행마다 남길 수 있다.
   - 대체 보정 행(`filer_id` 범위, 이름은 원문 그대로 — 로더가 `clean_name` + `match_key`로 키를 만든다): `씨제이(주)`→00148540 CJ(주) (filer 00303873 씨제이씨지브이, 00635134 CJ제일제당), `에스케이씨(주)`→00139889 SKC(주) (filer 00307189 에스케이엔펄스, 00572905 아이에스시 — SKC 자회사), `(주)엘지`→00120021 (주)LG (filer 00139834 엘지씨엔에스). 보정 행이 결과를 정하므로 이 5행은 엔터티가 바뀌지 않는다(detail만 `override_filer`).
   - `(주)아이에스씨`(filer 00385415 일신바이오베이스, 타법인출자현황 피출자 1행)는 보정 행을 넣지 않고 규칙대로 이름표 엄격 일치 00604897 `아이에스씨`가 된다(현재 00572905 (주)아이에스시에서 바뀜 → 그 관계의 relation_id가 바뀐다). 상장사 쪽이 맞다는 근거가 확인되면 그때 보정 행을 추가한다(T-32 검수·사용자 확인 대상).
   - 테스트 기준: 합성 입력 "이름표에 비상장 `씨제이`만 엄격 일치, 마스터에 상장 `CJ(주)`"에서 보정 행이 없으면 `씨제이` 이름표 법인(EXACT, DIRECTORY 출처)이 답이다. 보정 행(filer 범위)이 있으면 그 filer의 행만 CJ(주)다.

### 2.7 F-03 최대주주현황 원천 행 전처리 (v0.1.2, D-80)

`config/share_class_map.yaml`·`holder_role_map.yaml`의 `ditto_marks`, `fallback_first_row_if_none` 키의 뜻. 같은 rcept_no 안, API 응답 순서 기준. 스키마 값 집합은 바뀌지 않는다.

1. **ditto 표기**(`"`, `〃`, `//`, `''`, `“`, `”`, `″`, 공백 제거 후 완전 일치):
   - `nm`이 ditto → 앞 행의 `nm`·`relate`를 물려받는다(같은 주주의 다른 주식 종류 행). T-18 FY2022 6행.
   - `stock_knd`가 ditto → 앞 행의 원문 `stock_knd`로 분류. T-18 FY2025 27행·FY2022 36행(앞 행은 모두 보통주/의결권 있는 주식).
   - `relate`만 ditto(nm은 다름) → **물려받지 않고 RELATED_PARTY**. 앞 행이 "본인"이어도 다른 사람이다(T-18: 본인 다음 행 0.01% 주주 등).
   - `holder_relation_raw`(v0.1.2 보완 2 문구 정리, T-19 판정 1): **relate만 ditto인 행**은 원문(ditto 기호) 그대로 둔다. **nm이 ditto인 행**은 물려받은 앞 행의 relate 원문을 넣는다(같은 주주의 role이 행마다 갈라지지 않게). 첫 행이 ditto면 물려받을 값이 없으므로 원문 그대로 분류(리포트).
2. **열 어긋남**(column_shift): `nm`(공백 제거)이 주식 종류 단어(`보통주`, `보통주식`, `우선주`, `우선주식`, `종류주식`)와 완전 일치하면 그 행은 관계로 만들지 않고 건너뛴다(skip 사유 `column_shift`, 리포트). T-18 FY2025 1보고서(8행). `stock_knd`에 숫자·직위가 들어간 행(16행)은 지금처럼 OTHER로 두고 매핑 미적용 목록에 남긴다.
   - **복구 규칙은 두지 않는다**(v0.1.3, T-35 D-85 (a), D-109). 유일한 사례 01540453 (주)에이직랜드 FY2025(rcept 20260319001064)는 세 열이 한 칸씩 돌아간 꼴(`nm`=주식 종류, `relate`=주주 이름, `stock_knd`=관계: 이종민/최대주주, 이종권/특수관계인, 등기·미등기이사 6명)이지만, (1) 전체 2,770사 중 1사·8행(0.04%)이고 SC-01·SC-02(타법인출자현황 기준)에 영향이 없으며, (2) 그 회사의 CQ-02 결과는 "행 없음"(틀린 값이 아니라 빠진 값)이고 FY2022 최대주주 관계도 없어 낡은 값이 대신 보이지 않으며(7687 확인), (3) 사례 1건에서 만든 회전 규칙은 다른 꼴의 어긋남을 잘못 고칠 위험이 이득보다 크다. 같은 꼴이 2개 이상 회사에서 다시 나오면(M2 재수집 등) 그때 "보고서의 모든 주주 행이 같은 회전"을 조건으로 규칙을 만든다. T-36 골든은 이 회사의 CQ-02를 고르지 않는다(또는 빈 결과 + 이 절 참조).
3. **LARGEST 판정 후 0명 보고서 fallback**: 부록 B 목록으로 판정한 뒤 보고서에 LARGEST가 0명이면, 첫 행 주주(정규화 이름이 같은 행 전부)를 LARGEST_SHAREHOLDER로 한다. "첫 행" = API 응답 순서에서 합계 행·빈 이름 행·column_shift(2)로 건너뛰지 않고 **관계로 만든 첫 행**이다(v0.1.2 보완 2 문구 정리, T-19 판정 2 — 실데이터 FY2025 2,736·FY2022 2,759 보고서에서 원응답 첫 행과 달라진 경우 0건). 단 그 주주의 행별 지분율 최댓값이 보고서 안 최댓값과 같을 때만(첫 행 = 최대 지분 주주가 일치할 때). 아니면 0명 그대로. 리포트에 `largest_inferred_reports`(fallback 적용 목록)와 `reports_without_largest`(남은 0명)를 둘 다 남긴다. T-18 전체 재계산: 0명 FY2025 138 → 2, FY2022 152 → 4(fallback 적용 68·89건, 나머지는 목록 추가로 해소).
4. `holder_role`은 원문 표기 기반 판정이 원칙이고 3은 보조 규칙이다. fallback으로 정한 행도 같은 값(LARGEST_SHAREHOLDER)을 쓰고 속성으로 구분하지 않는다(M1 CQ에 필요 없음, 과설계 방지). 구분이 필요하면 리포트 목록으로 추적한다.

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

Neo4j `5.26.34-community` 고정(D-54), Cypher 5 문법. 아래 첫 cypher 블록이 `ensure_schema`가 실행할 DDL 전체이며, 빈 DB와 v0.1.0 DDL로 만든 기존 DB 모두에서 **2회 연속 실행해도 오류가 없어야** 한다(첫 문장이 v0.1.0 인덱스를 지우는 마이그레이션).

```cypher
// v0.1.0 -> v0.1.1 마이그레이션: 관계 relation_id 일반 인덱스가 있으면 같은 스키마의 유니크 제약 생성이
// IndexAlreadyExists로 실패하므로(IF NOT EXISTS여도) 먼저 지운다. 없으면 아무 일도 하지 않는다.
DROP INDEX holds_shares_relation_id IF EXISTS;

// 유니크 제약 (노드)
CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (n:Entity) REQUIRE n.entity_id IS UNIQUE;
CREATE CONSTRAINT evidence_id_unique IF NOT EXISTS FOR (n:Evidence) REQUIRE n.evidence_id IS UNIQUE;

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

기대 결과(`SHOW CONSTRAINTS` / `SHOW INDEXES`, LOOKUP 제외): 제약 7개(`entity_id_unique`, `evidence_id_unique`, 관계 5개 `*_relation_id_unique`), 인덱스 14개(제약 소유 RANGE 7개 + `entity_stock_code`, `entity_ksic_div2`, `entity_market`, `evidence_rcept_no`, `evidence_filer`, `entity_name_ft`(FULLTEXT, cjk), `holds_shares_disclosed_at`). `holds_shares_relation_id`(v0.1.0 일반 인덱스)는 없어야 한다.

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
- `max_hops` 상한 6은 질의 문자열 생성 전에 Python에서 검사(가변 길이 상한은 파라미터로 받을 수 없어 문자열에 박는다 — 정수 검증 후 삽입).
- **허브 효과 실측(v0.1.3, T-35, D-105 허브 49개, as_of 2026-12-03)**: 결과 행 수 CQ-03 삼성전자 201 → 103, 카카오 31 → 26 / CQ-05 삼성전자 10,092 → 4,572, 카카오 1,918 → 867 / CQ-04 삼성전자–삼성물산 엣지 경로 3,407 → 1,965(노드열 1,269 → 544). 허브 제외는 결과 크기를 절반 가까이 줄이지만 탐색 비용(db hits)은 줄이지 않는다(5.1).
- **들어옴 위주 비상장 노드(공제조합)**: D-105 기준(열린 관계 ≥ 100 + 나감 ≥ 80%)은 나감 위주 노드만 잡는다. 상장사 수십 곳이 업무상 소액 출자하는 공제조합(건설공제조합 01643635 들어옴 89, 전문건설·소프트웨어·정보통신·전기공사·엔지니어링공제조합 UNR 49~68)은 허브가 아니어서 CQ-05에서 "X → 공제조합 ← 다른 상장사" MIXED 경로를 대량으로 만든다(현대건설 CQ-05 1,050행 → 공제조합 6개 추가 제외 시 322행, 삼성전자 4,572 → 3,995). 허브 목록은 pm 소관(D-105)이라 이 문서는 바꾸지 않고 기준 보완(예: 비상장·들어옴 ≥ 40·나감 ≈ 0)을 pm에 요청한다(T-35 보고서 9장 요청). 질의 규칙(5.4)은 그대로다 — `$hub_ids`에 넣기만 하면 된다.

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
- LLM·규칙 관계의 `valid_to`는 M2에서 정한다(기본: 같은 규칙, 범위 키 = (filer_id, doc 섹션 유형, rel_type)).
- 단위 테스트 기준(F-09 재작업): 같은 범위 키에 basis 2022-12-31 보고서 A(2023-03-23)·B(2023-08-25), basis 2025-12-31 보고서 C(2026-03-26) → A 관계 2023-08-25, B 관계 2026-03-26, C 관계 없음. 같은 basis·같은 날 접수 2건 → 앞 rcept_no 관계 = 그 날짜(= disclosed_at). basis 2022 보고서 D(2026-12-01)·basis 2025 보고서 E(2026-03-20) → D 관계 = 2026-12-01(하한). 2회 실행 시 값 불변.

### 6.1 정정보고서 (U-04) — v0.1.3 확정 (T-35, D-109)

1. **"한 응답의 `rcept_no`는 하나"(T-16)는 전체 데이터에서 성립하지 않는다**(T-34 실측, `docs/reports/t34_report.md` 10절). 행 있는 응답 10,894개 중 rcept_no 2개 이상 **90**(2개 80, 3개 이상 10). 그중 **84**는 한 응답 안 `stlm_dt`(결산기준일)가 서로 다른 경우(결산월 변경·분기 결산 법인 등, 예: 01535150 FY2025 2025-03-31·06-30·09-30·12-31 4개)라 basis_date가 달라 6장 기본 규칙으로 처리된다. **6응답(3사)**은 같은 `stlm_dt`에 접수본이 2개다 — 원보고서와 나중 접수본(정정 추정)이 한 응답에 함께 온 경우.
2. **같은 basis_date의 더 늦은 접수본을 "다음 보고서"로 본다(규칙 후보 채택)**. 6장 보고서 순서 (basis_date, rcept_no)가 이 규칙이다. 근거(7687 읽기 계산, 적재·쓰기 없음): 해당 범위 키는 그래프 전체에서 **5개뿐**(01011526 hyslr·otr, 01098792 hyslr·otr, 01494118 hyslr, 모두 basis 2022-12-31), 관계 64건 = 5.2 스냅샷 키 그룹 **32쌍**(모든 관계가 짝이 있고, 32쌍 모두 지분율·주식수·장부가액이 원본과 같음). 규칙 적용 시 원본 쪽 **32건의 valid_to가 나중 접수본 접수일로 앞당겨지고**(01011526 15건 → 2023-08-25, 01098792 12건 → 2025-03-05, 01494118 5건 → 2023-12-15; 지금은 모두 FY2025 접수일 2026-03-23/26), 가시 구간이 겹치는 **평행 쌍 32 → 0**. 나중 접수본 쪽 32건과 그 밖의 관계 98,843건의 valid_to는 바뀌지 않는다(열림/닫힘 수 56,090/42,817 그대로). 기본 as_of(2026-12-03)에서는 64건이 이미 모두 닫혀 있어 CQ 결과가 바뀌지 않고, 2023-08~2026-03 사이 과거 as_of의 경로·집계 질의에서만 중복 엣지가 사라진다. 단건 조회(5.2)는 전에도 나중 접수본을 골랐으므로 같다.
   - 정정 여부(보고서명 "[기재정정]")를 몰라도 이 규칙은 성립한다: 같은 기준일의 더 늦은 접수본은 정정이든 재제출이든 그 시점의 최신 공시이고, 앞 접수본에만 있던 행은 "처분·해소"와 같은 방식으로 닫힌다. 따라서 **정정 판별용 DART 호출(공시검색 `list.json`)은 이 결정에 필요 없다**(U-04 (c)).
   - 앞 접수본과 뒤 접수본의 `report_name`은 둘 다 F-03 합성값("사업보고서 (2022.12)")이라 CQ-06에서 구분되지 않는다. 구분은 `rcept_no`·`rcept_dt`로 한다(추측으로 "[기재정정]"을 붙이지 않는다 — 13.6 유지).
3. **정기 기간 밖 접수(최종본만 응답)는 v0.1.1 판단을 유지한다**: `disclosed_at` = 받은 보고서(최종본)의 접수일, 원보고서 접수일로 당기지 않는다(정정 내용이 그 날짜에는 알려지지 않았으므로 당기면 누수). 실측(T-34, 기준일 다음 날~+120일 밖): FY2025 **532보고서/277사**(5,334관계), FY2022 **684보고서/376사**(6,050관계). 기간 밖 회사의 거의 전부가 그 연도 모든 보고서가 기간 밖(FY2025 276/277, FY2022 372/376) → 원보고서는 응답에 없고 최종본 1개만 온 경우다. 효과: 원보고서 접수일~최종본 접수일 사이 as_of에는 그 회사의 그 연도 관계가 보이지 않고, 직전 연도 관계가 그 사이 열린 채 보인다(누수 없음, 커버리지 감소 — FY2025 기준 277사가 2026년 3~4월 as_of에서 해당). 백테스트(M3) 한계로 기록한다.
   - 극단 사례: 직전 연도 최종본이 다음 연도 보고서와 같은 날 또는 뒤에 접수되면(예: 00101044 FY2022 20261201000337, FY2025 20261201000350) 직전 연도 관계는 어떤 as_of에도 보이지 않는다(6장 하한, FY2022 172관계/6보고서). 그 시점에 더 새 기준일 공시가 이미 있으므로 맞는 동작이다.
4. **정정 여부 판별(DART `list.json`)은 하지 않는다**(M1). 위 1~3이 판별 없이 정해지기 때문이다. 나중에 Evidence에 보고서명("[기재정정]")을 실어야 하면(CQ-06 표시 개선, M2 이후) 호출 수 추정: 기간 밖 회사만 FY2022 376 ∪ FY2025 277 = 약 617회, 전수 FY2022 2,732 ∪ FY2025 2,710 = 약 3,062회(회사당 1회, 두 연도 함께) — 그때 사용자 확인.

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
