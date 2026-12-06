# 06. M2 스키마 설계 보고서 (ontology-architect, 2026-12-06)

- 스키마 버전: **v0.2.0** (이전 v0.1.3). 상태: **확정 초안** — TTL·SHACL·예시·SPARQL 검증 완료, Cypher CQ-10~17은 미실행 초안, 0.4절 반영(CR-12~19)은 planner 몫.
- 근거 문서: 계획 `docs/reports/daily/2026-12-06_plan.md` 2장 G, D-150~D-171, `docs/reports/05_m2_prep_report.md`, PRD CQ-10~17, `docs/03_milestones.md` M2, `docs/02_features.md` v0.2.7.
- 지킨 제약: 코드·테스트·README·planner 문서·tasks/status·캔버스·.env·SC-03 시트 수정 0, Neo4j 사용 0(7687·7688), DART 호출 0, 커밋 0. FIBO 모듈만 GitHub(태그 master_2026Q3)에서 내려받아 확인(스크래치 폴더).
- 상세 설계: `docs/04_ontology_spec.md` 16장, 저장 매핑: `ontology/neo4j_mapping.md` v0.2.0.

## 1. 바뀐 파일

| 파일 | 변경 |
|---|---|
| `ontology/kgraph.ttl` | v0.2.0. 추가: `kg:ExtractionActivity`·`extractedBy`·`extractionId`·`modelId`·`promptVersion`·`pipelineVersion`, 근거 `sectionId`·`sourceTextSha1`, 금액·기간·채권자·신용보강 유형·매출/매입 비중·품목 속성, 집단 `controllingPersonName`·`groupCategory`, 재무 `factId`·`fiscalYear`·`account`·`valueKrw`·`fsDiv`, `kg:AccountScheme`(6계정). 정의 보완: BusinessGroup·AnonymousCounterparty·GroupMembership·Guarantee·Supply·FinancialFact. FIBO 정렬 주석 추가 |
| `ontology/shapes.ttl` | v0.2.0. **경고 전용 도형 4개**(SPARQL 경고 제약이 pyshacl에서 위반으로 보고되던 결함 수정 — M1 경고 1건 포함, 판정 내용 동일), LLM 출처 규칙(추출 활동 필수/금지, LLM 근거 = DART_DOC + 섹션 + 해시), 금액·통화·KRW 일치·기간·금액 기준, 보증·신용보강(유형 필수·경계)·거래(비율)·소속(method)·추출 활동·재무 사실 도형, FTC 근거 엔드포인트 필수 |
| `ontology/examples_m2.ttl` | 새 파일. M2 가상 시나리오(보증 4·신용보강 2·거래 3·소속 6·재무 18·추출 활동 2) — `examples.ttl`과 합쳐 사용 |
| `ontology/cq_queries/CQ-10~17.{rq,cypher,expected.json}` | 새 파일 24개. SPARQL 실행 검증, Cypher 미실행 초안 |
| `ontology/cq_queries/README.md` | M2 CQ 표·파라미터(`?year`)·하위 질의 바인딩 주의 |
| `ontology/neo4j_mapping.md` | v0.2.0 (16.13) |
| `ontology/tools/validate.py` | 예시 합본 검증, M2 음성 테스트 21건, 경고만 내는지 확인 4건, CQ-10 스냅샷 회귀 2건 |
| `docs/04_ontology_spec.md` | v0.2.0 헤더·0·2·3·4·10·11·12장 갱신, 16장 신설 |
| `docs/decisions.md` | 결정 1건 append |

바꾸지 않은 것: `ontology/examples.ttl`(테스트가 픽스처와 1:1 대조), CQ-01~09 전부.

## 2. 설계 요약

1. **LLM 출처(CQ-15, SC-09)**: 관계 → `extractedBy` → 추출 활동(모델·프롬프트·후처리 버전, ID = 설정 해시). 근거에 섹션 ID·청크 원문 SHA-1·발췌. SC-09는 (접수번호, 섹션) → 청크 재생성 → 해시 확인 → 정규화 발췌 부분 문자열 검사로 재현한다. M1 Evidence는 선택 속성만 늘었다.
2. **금액**: 원래 통화 금액 + ISO 통화 + KRW일 때만 원화(환산 없음) + 한도/잔액 구분.
3. **채무보증 ↔ 신용보강 경계**: 채무보증은 GUARANTEES만, 신용보강은 영문 유형 코드 4개. CQ-17은 채무보증만 더한다.
4. **거래**: 매출 비중(공급사 공시)과 매입 비중(매출처 공시) 분리. 익명 ID는 보고회사별, 해마다 같은 "A사"가 같은 회사라는 보장 없음.
5. **기업집단(Q7 이중 경로)**: 공정위(정형, 지정년월 1일 기준)와 사업보고서(LLM)를 평행 출처로 동시에 허용. 법인등록번호가 없으면 이름 해소(EXACT·ALIAS는 마스터 + 이름표, FUZZY는 상장만), 모호·실패는 UNR. 동일인은 이름 속성(개인 엔터티 만들지 않음).
6. **재무**: fact_id 해시, 6계정 SKOS, 당기 값만, 공시일로만 시점 판단.
7. **스냅샷**: M2 유형은 "출처별 최신 보고서의 행 전부"(같은 보고서의 여러 보증 행을 잃지 않음). HOLDS_SHARES는 M1 그대로.
8. **valid_to**: LLM은 M1 규칙 + "추출 1건 이상 보고서만 다음 보고서"(보수적), 공정위는 다음 지정년월이 완전 수집일 때만.
9. **C-6 매니페스트**: 스키마에 넣지 않는다(운영 계약, 형식은 T-51). 스키마가 쓰는 최소 조건만 매핑 6.3에 적었고, 확정된 T-51(02_features v0.2.8, 상태 5종, D-169)이 DART 쪽 조건을 모두 충족한다.
10. **FIBO**: 하위 클래스 추가 없음. 보증 closeMatch 유지, 공급·통화금액·동일인 relatedMatch, 재무 계정은 FIBO 쪽이 deprecated라 정렬 안 함.

## 3. CQ별 충족 방법

| CQ | 질문 | 스키마 요소 | 결과 규칙 | 예시 검증 |
|---|---|---|---|---|
| CQ-10 | X가 보증한 피보증인·금액·통화·기간·채권자 | GuaranteeRelation + 금액·기간·채권자 | M2 스냅샷, 외화는 amountKrw 없음 | 4 케이스(최신 2행·과거 as_of FY2022 행·외화·없음) |
| CQ-11 | X를 위해 보증한 회사 | 같은 클래스 역방향 | 보증인·피보증인 각 공시는 평행 2행 | 3 케이스 |
| CQ-12 | 매출처·공급처·비중·익명 | SupplyRelation + salesRatio/purchaseRatio + AnonymousCounterparty | role(CUSTOMER/SUPPLIER), 익명 표시 | 3 케이스 |
| CQ-13 | 기업집단·계열사·동일인 | BusinessGroup(동일인·지정 구분) + GroupMembership(FTC·DOC) | 출처별 평행, 미해소 표시 | 4 케이스(공정위 지정 전후·LLM 출처·없음) |
| CQ-14 | PF 신용보강 상대방·금액·유형 | CreditEnhancementRelation + enhancementType + 금액 | M2 스냅샷 | 2 케이스 |
| CQ-15 | 획득 방식·신뢰도·발췌 | method·confidence + ExtractionActivity + Evidence 섹션·해시·발췌 | 근거 1개 = 1행 | 4 케이스(LLM 보증·정형 지분·공정위 소속·LLM 소속) |
| CQ-16 | 재무 6계정 3개년 | FinancialFact + AccountScheme | CFS 우선, 공시일 가시성 | 2 케이스(18행·과거 as_of 6행) |
| CQ-17 | 자기자본 대비 노출 | 장부가액(M1) + 보증 amountKrw + TOTAL_EQUITY | X 자신 공시 보증만, 외화 건수 별도, 자본 0 이하 null | 3 케이스(비율 0.1 / 0.0329 / 자기자본 없음) |

## 4. 검증 결과

검사 **101/101 통과, 실패 0** (2026-12-06, `.venv/Scripts/python ontology/tools/validate.py`, 종료 코드 0, 약 20분). 파싱 4파일(kgraph 884·shapes 713·examples 622·examples_m2 454 트리플), 어휘 폐쇄성 4, SHACL 양성 위반 0·경고 1(examples.ttl 공정위 근거 docLocator 없음 — 의도된 경고), 음성 테스트 35건(M1 14 + M2 21) 전부 검출, 경고만 내는지 6건(M1 2 + M2 4), **CQ SPARQL 51/51**(M1 26 + M2 25), 회귀 3건(CQ-01 출처 구분 키, CQ-10 보고서 단위 스냅샷 2건).

- Cypher CQ-10~17: **미실행**(Neo4j 사용 금지). 같은 논리의 SPARQL만 실행 검증했다.
- SHACL 결함 발견·수정: SPARQL 경고 제약의 `sh:severity`를 pyshacl이 무시하고 Violation으로 보고 → 경고 전용 도형으로 이동(M1 경고 1건 포함, 판정 내용 동일).

## 5. 프로그래머·다른 기능에 가는 영향

| 기능 | 영향 | 해야 할 일 |
|---|---|---|
| F-00 | CR-12~16 필드·ID 함수(fact_id, 집단 ID, extraction_id), 픽스처 M2 행(영문 enhancement_type, extraction_id, DOC 근거 section_id·source_text_sha1, FTC 엔드포인트명) | planner 0.4 반영 뒤 구현 |
| F-04 | fact_id, 당기 값만, disclosed_at | 착수 전 CR-15 반영(T-56 차단 해제 조건) |
| F-07 | 지정년월 1일 기준일, FTC 근거 api_endpoint·doc_locator, 해소 가정, 매니페스트 지정년월 실패 여부 | 캔버스 첫 단계(법인등록번호 확인)와 함께 |
| F-09 | DDL 제약 2개 추가(9·16), FinancialFact MERGE 키 fact_id, M2 관계 적재 패턴, M2 valid_to(6.2), 적재 전 검사 3개 추가 | DDL 기대 개수 테스트 갱신(integrator), T-54 재적재 전에 반영하면 재적재 1회로 끝남 |
| F-10 | SHACL v0.2.0, 금액·재무 타입 변환, 새 IRI 3종 | M2 착수 시 |
| F-11·F-12 | M2 보고서 단위 스냅샷, `get_relations` 범용 키, `MEMBER_OF_GROUP` 경로 제외 권고 | M2 질의 확장 때 |
| F-14·F-15·F-16 | section_id·sha1·snippet 자르기, extraction_id, 한글 유형 → 코드, ratio 배치, 중복 합치기, LLM HOLDS_SHARES 금지 | 키 확인 뒤 2차 분해 |
| F-24 | method·enhancement_type·sourceType 시각 구분 기준(16.1 표의 코드 값) | T-58 캔버스 |
| F-28·F-29 | CQ-10~17 골든 질의, 추출 정답셋 필드 = CR-12~14 | M2 골든 작성 때 |
| F-03 | 매니페스트(T-51)와 충돌 없음 | 없음 |

M1 동작(HOLDS_SHARES, Evidence, Entity, CQ-01~09)은 바뀌지 않는다. 지금 7687 데이터는 재적재 없이 v0.2.0과 호환된다(DDL 추가 제약 2개는 빈 레이블이라 즉시 생성 가능, 단 기존 `:FinancialFact` 노드가 있으면 fact_id를 채운 뒤).

## 6. 사용자 확인이 필요한 항목

1. **외화 금액 환산 정책** — 현재 결정: 환산하지 않음(원래 통화 보존, CQ-17 합계에서 빼고 건수만 표시). 환산하려면 기준 환율(공시 기준일 매매기준율 등)과 출처를 정해야 한다. 지금 결정이 바뀌어도 속성 하나(`amount_krw` 계산식) 문제라 M2 진행을 막지 않는다. **권장: M2는 환산 없음 유지.**
2. **CQ-17 보증 금액에 한도(LIMIT)를 그대로 더하는 것** — 공시가 한도만 주면 실제 실행액보다 큰 노출이 나온다. 대안: 잔액(BALANCE)만 더하고 한도는 별도 컬럼. **권장: 지금처럼 더하되 응답에 기준 구분을 표시**(UI F-24에서 "한도 기준 포함" 표시).
3. **w3id.org 등록(PRD Q11, 11장)** — F-10(RDF 내보내기)이 M2에서 시작되므로 그 전에 등록할지 정해야 한다. 등록 안 해도 식별자로 동작한다. **권장: 등록하지 않고 진행, 외부 공개 시 등록.**

참고(사용자 결정 아님, pm·architect 판단): LLM 관계 valid_to를 보수적으로 둔 것(추출 0건 보고서로 닫지 않음)은 M2 스냅샷 규칙으로 화면 중복은 생기지 않는다. 경로 탐색에 M2 유형을 넣는 시점은 M3.

## 7. D-165 P-1 잠정 항목에 대한 architect 의견

- (7) 필터 단위 = 경로 전체 `HOLDS_SHARES` 엣지(병목) — **동의**. 노출은 경로의 가장 약한 지분 연결로 제한되므로 의미가 맞다. 대표 엣지 1개 기준은 평행 엣지 선택(매핑 5.3)에 따라 결과가 바뀌어 불안정하다. M2 유형 엣지가 필터와 무관하게 통과하는 것도 동의(지분율이 없는 관계).
- (8) `min_share_ratio > 0`이면 지분율 None 엣지는 통과 못 함 — **동의**. 값을 모르는 엣지를 통과시키면 필터가 "기준 이상"을 보장하지 못한다. None 엣지 수는 M1 실데이터에서 R-1 5건 + 원천 결측(SHACL 경고 "지분율 결측")이므로, 응답이나 리포트에 "지분율 미상으로 제외된 경로 수"를 남기기를 권장(필수 아님).
- 스키마 변경 없음(필터는 Python 집계 단계).

## 8. 남은 일 (이 작업 밖)

- Cypher CQ-10~17 실행 검증 — M2 픽스처 확장(F-00) 후 F-11/F-28 담당.
- 공정위 응답 실제 필드(법인등록번호, 지정 구분 코드 값) 확인 후 `groupCategory` 매핑 표 — F-07 캔버스, 필요 시 v0.2.1.
- 실제 사업보고서 채무보증·신용보강 표 형태로 `amountBasis` 판정 규칙 보완 — F-29 정답셋 단계, 필요 시 v0.2.1.
