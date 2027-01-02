# 02. 기능 목록 (Features)

- 문서 버전: **v0.2.30** (2027-01-02, planner — v0.2.30: T-112 구현 전 명세(F-22·F-23 외화 공시 이유, 펼친 목록이 잘렸을 때의 문구, 기업집단 화면의 재무 제외), D-466의 문서 보충. SC 기준값·0.4 모델 불변 / v0.2.29 (2027-01-02): F-19 제목 끝의 한계와 F-18 제목 규칙 보충(D-458). 검증기 동작·통과 기준·SC 기준값·0.4 모델 불변 / v0.2.28 (2027-01-02): F-19 제목 끝 `()` 안의 글도 봄, 한계 추가, F-18 제목 규칙(사용자 승인). SC 기준값·0.4 모델 불변 / v0.2.27 (2027-01-02): F-19 제목 끝 괄호와 표 구분선(D-451, 사용자 승인), F-22 503 재현 결과의 처리(D-452, 사용자 승인). SC 기준값·0.4 모델 불변 / v0.2.26 (2026-12-29): F-19 제외 문형과 잘못된 인용, F-18 문구 규칙 보완(D-448). SC 기준값·0.4 모델 불변 / v0.2.25 (2026-12-29): F-19 검증 규칙과 F-17·F-18 인용 규칙(T-123 G1~G10, 사용자 확정 2건). SC 기준값·0.4 모델 불변 / v0.2.24 (2026-12-29): T-110·T-111 구현 전 명세(F-22 요청 시간 상한·DB 오류 구분, 관계 건수·빠진 자료 표시, F-23 화면 문구). SC 기준값·0.4 모델 불변 / v0.2.23 (2026-12-28): F-33 반대쪽 회사와 보증 종류 규칙(D-427, T-119 캔버스 2.8), 경우 2·3은 T-121(D-424). SC 기준값 불변 / v0.2.22 (2026-12-28): CR-22 반영(원문 규칙 추출의 출처 기록, 0.4·F-00·F-09·F-15·F-16·F-33), F-33 경우 2의 기준과 보고 항목(D-419), F-33 미결정 2·4번(D-412), F-13 `top_k`와 K, F-30 한국금융지주 설명(D-420). SC 기준값 불변 / v0.2.21 (2026-12-27): F-30 SC-13의 보는 순위를 판정용 라벨 수로 변경(D-418), 발주처와 채권 규칙(D-416·D-417), F-33 우선순위 Must(D-412). SC 기준값 불변 / v0.2.20 (2026-12-27, T-117): **SC 기준값 불변**. F-33을 추출 방식 ②로 다시 씀(D-408~D-410), F-15 역할 문구, F-30 태영건설 라벨 규칙과 네 가지 결과(D-403·D-407) / v0.2.19 (2026-12-27): **D-398(M3 착수, 사용자 확정), SC 기준값 불변** — F-25 점수순 정렬·경로의 회사 이름, F-30 사건 3건·라벨 정의·금융회사 판정 규칙. **D-399(백테스트 규칙 5건, 사용자 확정)** — F-05 FY2022 판 선택·위니아, F-30 확인 기간·순위·기준값 조정 시점. F-13 수혜 가설 문구 정리 / v0.2.18 (2026-12-26): E-1 (가) 사용자 결정 반영, F-12·F-22 노출 거르기 규칙 수정(조건을 먼저 적용하고 대표를 고름), 거르지 않은 응답·`/paths`·SC 불변 / v0.2.17 (2026-12-23, planner T-100): **D-367, SC 기준값 불변** — F-15·F-16 "M2 구현 완료·측정 미달, 운영 실행·SC 판정 M3", F-29 M3 재사용, 새 F-33 표 규칙 기반 관계 추출(M3, [제안] Must 후보, 확정은 T-104 뒤), M2 RULE·SHACL 변경 없음 / v0.2.16 (2026-12-23): D-359·T-98 CR-21 반영 — F-16 처리 순서 (3) 자기 지칭어 가드, (4) 미해소·PER·ANO 끝점은 확신도에 곱하지 않음, (5) 임계값 적용 대상 명시. SC 수치·범위·DoD 불변 / v0.2.15 (2026-12-14): D-304·D-305·D-307 반영 — F-14 XI.1 추가·별도 주석 대체·`rules_version`, F-15 프롬프트 v2 공급계약 기준, F-29 공급 정답 범위·검수 방식, 3장 U-14. SC 수치·범위·DoD 불변 / v0.2.14 (2026-12-10): D-258 (a) 사용자 결정 2026-12-10 — F-15 출력 스키마 선택 필드 `product`(SUPPLIES_TO 품목 원문)·AC 1줄, F-16 CR-13 문구 정리, F-29 정답 형식 선택 키·검수 칸·AC 1줄, 3장 U-12·U-13 / v0.2.13 (2026-12-09): D-256 판정 4건 반영 — F-09 `compute_valid_to(*, ftc_completeness)`·`load_ftc_completeness`·`--ftc-manifest`·적재 전 검사 4개(+`extraction_not_found`), F-05 `[첨부정정]` 제외 적용 범위, F-29 매칭 규칙(D-252 (8)), F-15 Q7 (b) AC 보류 표시 — 새 결정 없음 / v0.2.12: CR-20(D-254) LLM 관계 ID 병합 키 판별자(0.4·F-00·F-16·F-29), F-05 `[첨부정정]` 제외(D-250), F-16 T-77 확정 사항(D-248·D-253·D-254), F-29 정답 범위·SC 판정 정의(D-252), F-09 추출 활동 입력 kind(D-248) — 새 결정 없음, 결정 문구 반영만 / v0.2.11: D-237 반영 F-00·F-15 추출 기본 모델 Haiku 5.5·품질 게이트·예산 배정 / v0.2.10 (2026-12-07): M2 착수 뒤 동기화(정의·명칭, 범위 변경 없음) — F-00 공정위 키 `DATA_API_KEY`·0.3 비밀값 목록, F-07 T-62 실측·T-63 시그니처, F-05 원문 저장·T-70 파싱 규칙, F-14 20% 분모·제목 기준 선택, F-15 비용 통제 문구(D-189~D-203) / v0.2.9: 스키마 v0.2.0 변경 요청 CR-12~CR-19 반영(0.4·0.5·F-00·F-04·F-07·F-09·F-10·F-11·F-12·F-14·F-15·F-16·F-24·F-28·F-29), D-173 금액 기준·외화 표시(F-24) / v0.2.8: F-03 M2 확장(C-6 수집 매니페스트·FY2021/2023/2024, T-51) / v0.2.7: D-161 반영 — F-12·F-22 M2(P-1) 확장 소절, F-00 M2 환경 설정(공정위·Anthropic 키, 예산 $300), F-07 출처, F-15 모델·상한 / v0.2.6: M1 조건 C-1 결과 상한 구별(F-12 내부 키·F-22 헤더, D-157) / v0.2: 온톨로지 v0.1.0 변경 요청 CR-01~CR-09 반영 / v0.2.1: F-00 구현(T-03) 중 인터페이스 확인 요청 반영 / v0.2.2: 온톨로지 v0.1.1(T-17, D-66~D-71, CR-10) 반영 / v0.2.3: 온톨로지 v0.1.2(T-17 추가, D-75~D-80, CR-11) 반영(T-17b) / v0.2.4: F-12·F-22 명세 보완(T-21a, D-92~D-94) / v0.2.5: 스키마 v0.1.3(D-109)·F-03 지표(D-108) 반영(T-17d). 변경 내역은 아래 "변경 이력")
- 참조: `docs/01_prd.md` (시나리오, 성공 기준 SC-xx, Competency Questions CQ-xx), `docs/04_ontology_spec.md`(온톨로지 명세), `ontology/neo4j_mapping.md`(저장 매핑 — F-09/F-10/F-11/F-12 구현 기준)
- 기술 스택은 **[제안]** 상태다(PRD Q1~Q3). 아래 시그니처는 제안 스택(Python 3.11 + FastAPI + Neo4j + React/TS)을 전제로 작성했으며, 스택이 바뀌면 planner가 이 문서를 개정한다.
- 관계 유형 코드(`HOLDS_SHARES` 등)는 **기능 간 교환용 논리 코드**다. 온톨로지 클래스/프로퍼티 IRI와의 매핑은 ontology-architect가 `docs/04_ontology_spec.md`에서 정의하며, 프로그래머는 그 매핑을 따른다.

### 변경 이력

| 버전 | 날짜 | 변경 | 반영 위치 |
|---|---|---|---|
| v0.1 | 2026-12-01 | 최초 작성 | - |
| v0.2 | 2026-12-01 | CR-01: HOLDS_SHARES props에 `share_class`, `holder_role`, `holder_relation_raw` 추가, `is_related_party` 삭제(대체) | 0.4 `ShareClass`/`HolderRole`/`Relation.props` 주석, F-03, F-09, F-11 |
| | | CR-02 (버그 수정): `relation_id` 해시 입력에 `share_class` 추가 | 0.4 `Relation.relation_id`, F-00 `make_relation_id`·완료 조건, F-03, F-08 |
| | | CR-03: `valid_to`는 F-09 적재기가 계산 (같은 (제출인, API, rel_type)의 다음 기준일 보고서 접수일) | 0.5, F-09 인터페이스·완료 조건, F-11, F-12, F-30 |
| | | CR-04: 스냅샷 선택 키에 `share_class` 추가, 최종 동률 기준 `relation_id` 오름차순 | 0.5, F-11, F-12 |
| | | CR-05: `Evidence.filer_id` 추가 | 0.4 `Evidence`, F-02, F-03, F-04, F-05, F-06, F-09 |
| | | CR-06: 익명 거래처 ID 형식 `ANO:` | 0.4 `Entity.entity_id`, F-00 `make_anonymous_id`, F-16 |
| | | CR-07: 저장 시 `shares` → `share_count` | 0.4 `Relation.props` 주석, F-09 |
| | | CR-08: 정형 API confidence 주석 정정(FUZZY 해소면 1.0 미만) | 0.4 `Relation.confidence`, F-08 |
| | | CR-09: Event/FinancialFact ID 형식은 M2/M3 착수 시 결정 | 0.4 `Event`/`FinancialFact` 주석, F-04, F-06, F-10, 3장 미결정 |
| | | `neo4j_mapping.md` 참조(레이블 규칙, DDL, `$as_of`는 항상 date, 경로 단위 행 반환 후 Python 집계) | 0.5, F-09, F-11, F-12 |
| | | F-00 픽스처를 `ontology/examples.ttl` 구조 기반으로 명시 | F-00 |
| | | 해외 법인 표시 필드 부재 → M2 검토 | F-08, 3장 미결정 |
| | | 미결정 사항 절 신설 | 3장 |
| v0.2.1 | 2026-12-01 | `Settings`의 `dart_api_key`·`neo4j_*`를 Optional(기본 None)로 변경, 값 검사는 사용하는 기능의 생성 시점(`Settings.require()`)으로 이동 (D-45) | F-00 인터페이스·완료 조건, 0.3-1 |
| | | `ids.py`에 `make_evidence_id`/`make_unresolved_id`/`make_person_id`/`make_path_id` 추가 — 0.4 해시 규칙의 유일한 구현 (D-46) | 0.4 주석, F-00 인터페이스 |
| | | `normalize_corp_name` 규칙 확정(영문 casefold, (유)/유한회사/(재) 미제거), F-08 확장은 별도 함수 (D-47) | F-00 인터페이스, F-08 |
| | | `Evidence` 필드 필수/기본값·`snippet` 500자 제한 확인 (D-48) | 0.4 `Evidence` 주석 |
| | | 픽스처의 relation_id/evidence_id는 examples.ttl 값 그대로 사용 — 해시 규칙 예외 (D-49) | F-00 픽스처 |
| v0.2.2 | 2026-12-02 | U-01·U-02·U-06·U-07 해소 표시(D-66~D-69), U-04 메모(D-70) | 3장 |
| | | CR-10: HOLDS_SHARES props `source_row_count` 추가(합산 관계만, ≥2), `book_value_krw` 원 단위 확정(D-69). `make_relation_id` 공식 불변(D-68) | 0.4 `Relation.props` 주석 |
| | | F-08 같은 relation_id 입력 행 합산(`neo4j_mapping.md` 2.5), 중복 0건 검사는 합산 후, 자기 루프 제거·리포트 | F-08 |
| | | F-03 실행 리포트 3항목(매핑 미적용 값, LARGEST 0명 보고서, 정기 기간 밖 접수 보고서) (D-67, D-70) | F-03 완료 조건 |
| | | F-09 v0.1.1 DDL(관계 유니크 제약, D-71), 입력 내 relation_id 중복 거부, `source_row_count` 저장, 제약 위반 노출, props 예약 키 덮어쓰기 금지(T-09a, D-65) | F-09 |
| | | F-02 `--listed-only` 의미, 종목코드 형식 `[0-9A-Z]{6}`(영숫자), SC-01 분모(D-61) | 0.4 `Entity.stock_code`, F-02 |
| | | T-14 요청 수용(D-73): `GraphService.get_relation`·`get_industry_peers` 추가, PathEdge 시점 값은 props 유지 확정, 검색 후보 상한 1,000, min_confidence는 스냅샷 선택 후 적용 | F-11 |
| v0.2.3 | 2026-12-02 | 온톨로지 v0.1.2 반영(T-17b, D-84): share_class는 타법인출자 행도 피출자명에 종류 표기가 있으면 채움(CR-01 좁힘, D-75) / 스냅샷 키에 출처 구분 `holder_role IS NOT NULL`(CR-11) / UNR·PER ID의 이름 인자 = F-08 정리명, 한 보고서 안 동명이인 개인 분리키(D-77·D-78, ID 공식 불변) / F-08 corpCode 이름표 후보(EXACT·ALIAS만, FUZZY는 master만)·`entities/dart_directory.jsonl`·`Resolution.candidate_source`·SC-03 주 수치(D-76), 합산 보완 2건(D-79) / F-09 입력 파일·coverage 이름표 줄 / F-03 전처리(ditto·column_shift·LARGEST fallback)·`largest_inferred_reports`(D-80). F-00 코드 변경 없음 | 0.4 `Entity.entity_id`·`Relation.props` 주석, 0.5, F-03, F-08, F-09, F-11, F-12, PRD SC-03 |
| v0.2.4 | 2026-12-02 | T-21a(D-92~D-94): F-12 인터페이스 추가 4건 명시(`exclude_persons`, 생성자 `hub_ids`/`hub_file`, `last_query_info`, 대표 엣지 props `alt_relation_ids`/`alt_evidence_ids`) — 현 구현 그대로, 호환 / side = 최소 홉 경로 기준 명문화 / `rel_types=None` = 전 유형, 평행 시 confidence 최대가 대표(현 구현 유지, M2 재검토 — 사용자 확인 필요) / F-22 `/paths`·`/exposure` 응답 헤더 `X-KGraph-Truncated`·`X-KGraph-Rows`(본문 모델 불변), rel_types 기본 정책 OpenAPI 문서화. 0.4 모델·F-12 코드 변경 없음 | F-12, F-22 |
| v0.2.5 | 2026-12-03 | T-17d(D-108·D-109, 스키마 v0.1.3): U-04 해소 표시(같은 기준일 더 늦은 접수본도 다음 보고서, 정정 판별 불필요, 기간 밖 disclosed_at 유지 — 매핑 6.1) / valid_to 설명을 매핑 6장 v0.1.3 참조로 갱신(다음 보고서 = (basis_date, rcept_no) 순서 바로 다음, `valid_to = max(N.rcept_dt, disclosed_at)`) / F-03 완료 조건 2개: R-1 범위 밖 지분율 None + `ratio_out_of_range_rows`, D-108 `corps_with_actual_investment_rows`(SC-02 분모)·기존 `corps_with_investment_rows` 의미 명시(구현 T-43). 0.4 모델 변경 없음 | 0.5, F-03, F-09, 3장 |
| v0.2.6 | 2026-12-06 | M1 조건 C-1(D-151·D-153 (a)·D-157, 구현 T-46): F-12 `last_query_info` 키 2개 추가 — `result_limited`(자르기 전 후보 수 > limit), `result_candidates`(내부 진단, API 비노출). F-22 `/paths`·`/exposure` 정상 응답 헤더 2개 추가 — `X-KGraph-Result-Limited`·`X-KGraph-Result-Limit`, 반환 상한(노출 100·경로 10)·정렬 순서 OpenAPI 설명, `X-KGraph-Truncated` 설명 명확화(값 불변). 본문 모델·기존 헤더 값·API 쿼리 인자 불변(호환). 정확 전체 건수(L1 `X-KGraph-Result-Total`·L2)와 M2 P-1(정렬·필터·limit/offset)은 넣지 않음(P-1 M2 편입은 사용자 결정 대기, D-155) | F-12, F-22 |
| v0.2.7 | 2026-12-06 | 사용자 결정 D-161 반영. (1) P-1 M2 편입(범위 변경 승인): F-12·F-22에 **"M2(P-1) 확장 — T-46(C-1) 범위 아님"** 소절 신설 — `/exposure` `sides`·`min_share_ratio`·`limit`·`offset`, `/paths` `limit`·`offset`, L1 후보 수 헤더 `X-KGraph-Result-Total`(Truncated=true면 하한), 인자 생략 시 M1과 같음(회귀 완료 조건), Python 집계 단계 필터(Cypher 불변), 봉투 전환 없음, L2 범위 밖. 미결 2건(`min_share_ratio>0`에서 지분율 None·"-" 처리, 경로 전체/대표 엣지 필터 단위)은 M2 작업 분해 때 결정. v0.2.6 C-1 문구와 위 v0.2.6 행의 "사용자 결정 대기"는 T-46 구현 기준이라 고치지 않음(P-1 소절이 대체). (2) F-00 M2 환경 설정 확장: 공정위 키 필드(이름은 F-07 캔버스에서 확정)·Anthropic 키(기존 필드, 현재 미설정)·LLM 예산 상한 M2 전체 $300. (3) F-07 출처 결정(Q7 (a), data.go.kr 3개 API, 캔버스 첫 단계 법인등록번호 확인, 전환 조건). (4) F-15 모델 비교 방식(Q3 (a))·유니버스(Q4 (b))·상한 $300 | F-00, F-07, F-12, F-15, F-22 |
| v0.2.8 | 2026-12-06 | T-51(M1 조건 C-6 + M2 F-03 확장, D-151·D-153 (b)·D-164·D-166): F-03에 **"M2 확장 — C-6 수집 매니페스트·FY2021/2023/2024 확장 수집"** 소절 신설 — 매니페스트 단위 (corp_code, endpoint, bsns_year, reprt_code) 1행·상태 5종(OK·EMPTY·NOT_TARGET·SKIPPED·FAILED)·행 필드·경로 제안, FY2022·FY2025 캐시 재생성(DART 0)과 열린 FY2022 관계 원인 분류 리포트(GPT 집계 D-150 (2)와 대조), FY2021·2023·2024 대상 집합 = 종목코드 보유 전체(4,023사, 상한 연 8,046회), `--daily-cap`(기본 18,000)·재개·`dart_usage.json` 전후 기록·실행 전 사용자 확인, T-54 완료 조건에 C-5. 스키마·`valid_to` 규칙 불변(architect 판단 불필요). 1장 요약표 F-03 행 표기 | 1장 F-03 행, F-03 |
| v0.2.9 | 2026-12-06 | 스키마 v0.2.0(D-172, `docs/04_ontology_spec.md` 16.12) 변경 요청 반영 — 우선순위 D-174 ③. **CR-15**: `FinancialFact.fact_id`(`fin:`+sha1[:16]), 당기 값만, `disclosed_at` 필수, `ids.make_fact_id`, F-09 MERGE 키, F-11 `get_financials` as_of·CFS 우선, U-03 중 FinancialFact 해소. **CR-12**: GUARANTEES·CREDIT_ENHANCEMENT props(`amount_orig`·`currency`·`amount_krw`(KRW만, 환산 없음)·`amount_basis`·`creditor_name`·`start_date`·`end_date`·`enhancement_type` 영문 코드), F-15 출력 `amount_basis`, F-16 한글 유형 → GUARANTEES/코드 매핑. **CR-13**: SUPPLIES_TO `sales_ratio`/`purchase_ratio` 분리·`product`, F-16 filer 위치로 배치. **CR-14**: props `extraction_id`, 새 모델 `ExtractionActivity`, `Evidence.section_id`·`source_text_sha1`(선택 필드, LLM 근거 필수), `ids.make_extraction_id`, F-14 `Chunk.text_sha1`·결정론 재생성, snippet 500자 말줄임표 없이 자름, F-16 중복 합치기. **CR-16**: 집단 ID `ids.make_group_id`, `Entity.controlling_person_name`·`group_category`. **CR-18**: F-07 FTC 근거·기준일·매니페스트. **CR-19**: F-15 `rel_type`에서 HOLDS_SHARES 제외, MEMBER_OF_GROUP은 Q7 (b)일 때만. **CR-17**: 0.5 M2 보고서 단위 스냅샷·M2 valid_to, F-09·F-11, F-12 메모. **D-173**: F-24 금액 기준(한도/잔액) 표시·외화 원통화 표시, F-11 CQ-17 함수 [제안]. F-09 DDL v0.2.0(제약 9·인덱스 16). v0.2.6 C-1 문구·F-12/F-22 P-1 소절·F-03 M2 확장 소절 불변. 대응표·판단 근거 `docs/reports/07_m2_schema_followup.md` | 0.4, 0.5, F-00, F-04, F-07, F-09, F-10, F-11, F-12, F-14, F-15, F-16, F-24, F-28, F-29, 3장 |
| v0.2.10 | 2026-12-07 | (1) 공정위 키 이름 확정(D-189): 환경변수 `DATA_API_KEY`, `Settings.data_api_key`(구현 ec46610과 일치). 제안 이름 `DATA_GO_KR_API_KEY` 삭제, 0.3 공통 규칙 1 비밀값 목록에 추가(요청 URL `ServiceKey` 비노출, D-190 (3)). 0.4 모델 블록 불변 | 0.3, F-00 |
| | | (2) F-07 T-62 실측·T-63 확정 반영(D-191·D-193): Q7 (a) 최종 유지, 소속회사 `jurirno` 채움 100% → 해소 순서(법인등록번호 정확 1건 → F-08 해소기 → UNR), 집단 구분 필드 `invstmntLmtt`, 지정년월 6자리만(수집 범위 202105~202605), 시그니처 `year: int` → 지정년월 문자열 `presentn_ym`, `api_endpoint` = 서비스 이름, 수집 방법 A(집단코드별), `출자총액제한집단` → UNKNOWN(CR 없음) | F-07 |
| | | (3) F-05 원문 저장 = DartClient 캐시 한 벌, `{rcept_no}.zip` 복사본 없음(D-194). T-70 실측 파싱 규칙 요약(level 0 `COVER`·`CORRECTION`·폴백 `ALL`, 정정본 선택, `report_nm` 구분 등, D-201·D-203). 필드 추가 없음 | F-05 |
| | | (4) F-14 AC "전체 문서의 20%" 분모 = 평문 + 표 직렬화 글자 합(D-203 (3) pm 제안 채택, 정의 보충), 섹션 선택은 `section_id`가 아니라 제목 기준(D-203 (4) ①②) | F-14 |
| | | (5) F-15·F-00 비용 통제 문구: Console 월 지출 한도 미설정(D-192), 자동 충전 꺼짐·충전액이 실제 상한(D-199), 크레딧 소진 시 즉시 중단·사실만 보고·충전 요청 안 함(D-200). 사전 승인·`--budget-usd`·누적 $150 알림·$300 상한 유지. F-15 AC 1줄(예산 초과 전 중단·소진 오류 중단 테스트 — D-192 (3)·D-200 (5)의 T-76 완료 조건을 기능 AC로 옮김, 새 범위 아님). (6) 3장 U-11 추가(F-14 "평균" 계산 방식) | F-00, F-15, 3장 |
| v0.2.11 | 2026-12-09 | D-237(사용자 결정) 반영: 추출 기본 모델 Haiku 5.5("Haiku 먼저, SC-07·08 미달일 때만 상위 모델, 사용자 승인 뒤", Opus는 Sonnet도 미달일 때만), 품질 게이트(T-79 50문서·반복 최대 5회·SC-07/08/09, 미달 시 멈춤·사용자 보고 / T-80 파일럿 30문서), 예산 배정(Haiku 정답셋 약 $3 + Haiku Batch 약 $8, 상한 $300·$150 알림 불변), 정답셋 초안 다른 모델(GPT) 규칙 유지. 인터페이스·AC·기능 목록 불변 | F-00, F-15 |
| v0.2.12 | 2026-12-09 | 기획 보충 묶음 2(새 결정 없음, pm 결정 문구 반영 — 범위·기존 AC 의미 불변). (1) **CR-20(D-254)**: 0.4 `Relation.relation_id` 주석 — method=LLM 관계는 7번째 해시 입력 `merge_key`(`ids.llm_merge_key`), 그 밖 6개 값 공식·기존 ID 불변. F-00 `make_relation_id(..., merge_key=None)`·`llm_merge_key` 인터페이스와 AC 1줄(T-83 S5·S6). F-16 [CR-14] 중복 합치기 그룹 키·"relation_id는 주 근거와 병합 키로"·AC 1줄 | 0.4, F-00, F-16 |
| | | (2) **F-05 정정본 선택(D-250·D-251)**: `[첨부정정]` 접수는 후보에서 제외(T-71은 `universe_docs.py`에서 거름, `filings.py`·`pick_annual_report` 불변) | F-05 |
| | | (3) **F-16(D-248·D-253·D-254)**: `postprocess(..., *, filings)` 키워드 인자·기준일 출처, `PIPELINE_VERSION` 위치, 비율 범위 밖 처리 순서·`ratio_ignored`, `RELATION_ID_CONFLICT`(D-254 뒤 방어선, 기대 0), [제안] 3건 확정(신용보강 유형 없음 폐기·U-08·U-09), Q7 (b) 경로 미구현. 3장 U-08·U-09 해소 표시 | F-16, 3장 |
| | | (4) **F-29(D-252·D-254)**: 청크 밖 정답(`chunk_id = null`), 정답도 `postprocess`로 정규화(`GOLD_DROPPED` → 보류), SC-07 = GUARANTEES·SC-08 = SUPPLIES_TO, 재현율 분모(공식 = 청크 밖 포함, 청크 안만 = 진단), 판정 불가 조건, SC-09 `UNVERIFIABLE` = 실패, 매칭은 relation_id를 쓰지 않음(CR-20 영향 없음) | F-29 |
| | | (5) **F-09 추출 활동 입력(D-248 (2))**: kind = `extraction_activities`, [제안] 경로 `extraction/activities.jsonl` 취소 | F-09 |
| v0.2.13 | 2026-12-09 | D-256 판정 4건 반영(새 결정 없음, 범위·사용자 작업량 불변). (1) **F-09(D-248 (1)(2)(3))**: 인터페이스 `compute_valid_to(*, ftc_completeness=None)`(옛 시그니처 취소선)·모듈 함수 `load_ftc_completeness(path)`·CLI `--ftc-manifest`, M2 적재 전 검사 3개 → 4개(+`extraction_not_found`, 검사 순서 T-66 R5), AC "검사 3개 각각 거부 테스트" 취소선 → 4개 | F-09 |
| | | (2) **F-05(D-251 ①)**: `[첨부정정]` 제외의 적용 범위 1줄 — T-71 `universe_docs.py`에서 적용, `pick_annual_report`·T-70 표본 CLI는 거르지 않음, 소비자는 매니페스트·rcept_list만, 새 직접 호출 작업은 캔버스에 제외 명시 | F-05 |
| | | (3) **F-29(D-252 (8))**: 매칭 규칙 줄 취소선 → 같은 문서·rel_type·방향·끝점 키·(정답 금액 있으면 같은 통화 ±1%), 결정론 탐욕 1:1. SC 임계값·분모 불변 | F-29 |
| | | (4) **F-15(D-248 (8))**: AC "Q7 (b) 켜면 MEMBER_OF_GROUP 포함"에 보류 표시만(AC 유지) | F-15 |
| v0.2.14 | 2026-12-10 | **D-258 (a) 사용자 결정 2026-12-10**("추가해줘") — D-258 ① SUPPLIES_TO `product` 공급 갭 해소. (1) **F-15**: 출력 스키마 예시에 `"product": null`, 규칙 1줄(SUPPLIES_TO 품목 원문 문자열, 없으면 null/생략, 원문 그대로, 빈 문자열 = null, 다른 유형 null, 필수 아님), AC 1줄(도구 스키마·검증 모델에 선택 필드, 있음/없음 둘 다 통과, 프롬프트 규칙 — 값 존재율은 측정 대상 아님) | F-15 |
| | | (2) **F-16 [CR-13]**: "`product` 원문" 문구 정리 — 입력 = F-15 `product`, SUPPLIES_TO만 그대로 저장, 다른 유형 무시(T-77 구현과 같음, 코드·AC 변경 없음) | F-16 |
| | | (3) **F-29**: 정답 형식 선택 키 `product`(T-73 JSONL·T-74 초안·T-75 검수 CSV 칸), TP 판정 불사용(SC-07·08 정의 불변), 필드별 일치율 포함 여부는 [제안] T-78 캔버스. AC 1줄(형식 검증·CSV 왕복이 `product`를 다룸, 채움 정도는 완료 조건 아님) | F-29 |
| | | (4) 3장 U-12(프롬프트 버전 처리)·U-13(비 SUPPLIES_TO `product` 오류/경고, T-78 일치율 포함). 0.4 모델(`props.product` 이미 있음)·온톨로지·M2 DoD·SC 임계값 불변 | 3장 |
| v0.2.15 | 2026-12-14 | D-304(사용자 A안 승인)·D-305 반영(문구 `docs/specs/T-92.md` 9장, SC 임계값 불변). (1) **F-14**: 대상 섹션에 XI.1 추가, 연결 주석이 표 없이 200자 미만이면 재무제표 주석으로 대체, `rules_version` 인자. 기본값은 T-92 단계 C에서 `v2`로 전환 | F-14 |
| | | (2) **F-15**: 프롬프트 v2부터 II.4 건별 수주현황 표에서 SUPPLIES_TO 미출력, XI.1 실적표는 당기 금액이 0보다 큰 계약만 | F-15 |
| | | (3) **F-29**: SUPPLIES_TO 정답 범위(XI.1 포함, II.4 건별 수주현황 표 제외 = M2 한계). XI.1 실적표는 당기 금액이 있는 계약만 포함(3장 U-14 해소, 사용자 결정 2026-12-14) | F-29, 3장 |
| | | (4) **F-29 검수 방식(D-307, 사용자 결정)**: 전수 사람 검수 → GPT 초안, Claude 원문 전수 대조, 사용자가 판단 항목을 확인해 확정. 한계를 평가 보고서에 적는다 | 1장 F-29 행, F-29 |
| v0.2.16 | 2026-12-23 | **CR-21**(ontology-architect, 스키마 v0.2.1 보완 1 — 16.16, 스키마 파일 변경 없음) · D-359(사용자 "A로 진행해줘.") · T-98(결정 문서 `docs/reports/t98_confidence_rule.md`). (1) **F-16 (4)**: confidence = LLM confidence × 해소된 끝점 점수의 최솟값(없으면 1), 미해소·PER·ANO 끝점은 곱하지 않음, 미해소 관계는 `UNR:`로 적재하고 리포트에 유형별 집계 — 미해소 끝점이면 확신도 0으로 폐기되던 문제(D-358 (2) ④) 해소, F-08 CR-08과 같은 규칙 (2) **F-16 (3)**: 자기 지칭어(목록 `config/extract_policy.yaml`)는 `UNR:`로 만들지 않고 폐기 `SELF_REFERENCE` (3) **F-16 (5)**: 임계값은 (4) 값에 적용, 미해소는 폐기 사유 아님. 구현(`PIPELINE_VERSION` f16-0.2.0 등)은 pm이 별도 작업으로 신설. SC 수치·범위·DoD 불변 | F-16 |
| v0.2.17 | 2026-12-23 | **D-367, SC 기준값 불변**(사용자 선택 A′, planner T-100). (1) **F-15·F-16**: "M2 구현 완료·측정 미달(T-79, D-366), 운영 실행·SC 판정은 M3" 표기(1장 표·각 절 머리). (2) **F-29**: 정답셋·평가 도구 M3 재사용, SC 판정 리포트는 M3. (3) **새 F-33 표 규칙 기반 관계 추출**(M3, [제안] Must 후보 — 확정은 T-104 뒤): 입력 v2 `Chunk`+섹션 머리말, 출력 F-15 `ExtractionResult` 형식, F-16 후처리 재사용, LLM은 규칙 미분류 청크만, `kg:method` RULE은 M3 스키마 작업에서 architect. M2 RULE·SHACL 변경 없음. 인터페이스·기존 AC 불변 | 1장, F-15, F-16, F-29, F-33 |
| v0.2.18 | 2026-12-26 | **E-1 (가), 사용자 결정**("응, M2에서 거르기만 수정하는 걸로 QA 검증까지 진행해줘"). (1) **F-12**: "거르기 규칙" 소절 신설. `sides`·`min_share_ratio`를 후보 엣지에 먼저 적용하고 대표를 고른다. 두 조건은 같은 경로가 만족해야 한다. 방향은 `max_hops` 안의 모든 길이에서 판정하고, `hops`·`side`·`alt_*`·정렬·건수는 거른 뒤 값이다. P-1 소절의 적용 순서와 D-165 (7) 중 "`hops`·`side`는 필터 전 값"을 대신한다. `sides=[]`는 조건 없음. 완료 조건 "응답 일관성"의 방향 단언을 규칙 5번에 맞춰 지분율만 준 요청은 최소 홉 경로로 한정(T-108, D-390) (2) **F-22**: "완전"의 조건, OpenAPI·README 문구(`/exposure` 추가 문구는 `RESULT_COMPLETENESS` 뒤에 줄바꿈 하나로 이음, T-108 질문 반영). 인자·본문 모델·헤더, 거르지 않은 응답, `/paths`, Cypher, SC 수치 불변. 대표 관계 기준은 M3 | F-12, F-22 |
| v0.2.19 | 2026-12-27 | **D-398, 사용자 확정**(M3 착수 전 결정 중 ①②④⑦). (1) **F-25**: 영향 기업 표를 점수순으로 정렬하고 경로에 회사 이름을 표시. 노출 화면은 새로 만들지 않고 `/exposure` 정렬은 유지. 완료 조건 2줄 추가 (2) **F-30**: 사건 = 태영건설·위니아·삼부토건, 주 지표 라벨 = 공시·신평사 보고서로 확인된 상장사, 초과수익률은 보조, 대출만 있는 채권 금융회사는 빼고 SC-13 판정하되 두 결과 모두 보고. 라벨 출처 예시에서 "기사" 제외. 완료 조건 1줄 추가. SC 기준값 불변 | F-25, F-30 |
| | | **D-399, 사용자 확정**(백테스트 규칙 5건). (1) **F-05**: FY2022 원문의 판 선택, 위니아 추가 (2) **F-30**: 확인 기간 6개월, 가설 기업 순위 제외, SC-13 기준값 조정은 엔진 실행 전까지만. 완료 조건 1줄 추가 (3) **F-13**: "비활성화 가능" 문구를 D-398 ⑥(가설로만 표시, 상한 0.1)으로 정리 | F-05, F-13, F-30 |
| v0.2.20 | 2026-12-27 | **T-117, SC 기준값 불변**. (1) **F-33**(D-408 사용자 확정, D-409·D-410): 추출 방식 ②로 M3 채택. 규칙과 Haiku가 나눠 맡는 일, 두 단계, 애매한 칸 이름의 확인 방법, 50문서 판정, 스키마에 넘길 세 경로, 미결정 4건. "규칙 미분류 청크만 LLM"과 "판정은 확인용 20문서" 문구를 바꿨다. 유료 호출 승인액은 $0 (2) **F-15·F-16**: 머리 설명을 방식 ②에 맞춤 (3) **F-30**(D-403·D-407 사용자 확정): 태영건설 라벨의 판정 규칙과 네 가지 결과, 완료 조건 1줄, 미결정 1건 | 1장, F-15, F-16, F-30, F-33 |
| v0.2.21 | 2026-12-27 | (1) **F-30**: SC-13에서 보는 순위를 판정용 라벨 수(K)로 바꿈, 기준값 0.5와 기준선 조건은 불변(D-418 사용자 확정). 발주처 규칙(D-416 사용자 확정), 채권이 확인된 공동 주주(D-417 pm 결정), 라벨 값 `CLIENT`, 지표와 완료 조건, 미결정 질문에 평가 방식 추가 (2) **F-33**: 우선순위 Must(D-412) | 1장, F-30, F-33 |
| v0.2.22 | 2026-12-28 | **W6 문구 반영, SC 기준값·매칭 규칙·판정 규칙 불변.** (1) **CR-22**(ontology-architect, 스키마 v0.2.2, spec 17장, D-421): 원문 규칙 추출 관계도 `extraction_id` 필수, `ExtractionActivity`에 `rule_version` 추가와 세 조합, `make_extraction_id`에 규칙 버전, F-09 적재 전 검사와 저장, F-16 대표 경로·근거 순서·한 번에 합치기·보고서. 완료 조건을 F-00·F-09·F-16에 1줄씩 추가 (2) **F-33**: 경우 2의 기준을 "표 쪽에도 모두 있고 값이 같음"으로 좁힘(spec 17.5), 합치기 보고 항목(D-419), 스키마 절을 T-118 결과로 바꿈, 미결정 2번 해소·4번 일부 해소(D-412) | 0.4, F-00, F-09, F-16, F-33 |
| | | (3) **F-13**: `top_k` 기본값 50이 백테스트의 K보다 작을 수 있어 F-30이 직접 넘긴다고 적음(기본값 불변, D-418) (4) **F-30**: 한국금융지주는 채권이 확인돼 일반 규칙으로도 판정용이라고 고침(D-420, D-422). 판정은 그대로 | F-13, F-30 |
| | | (5) **F-15**(CR-22, spec 17.12): `ExtractionResult`의 `model`·`prompt_version`을 선택으로 바꾸고 `rule_version` 추가, `raw_response_path`를 지금 코드와 같이 선택으로 표기. 캐시 형식 불변 | F-15 |
| | | (6) **T-119 캔버스 초안에 맞춤**: F-16 회귀 기준의 예외(`"rule_version": null` 키), F-09 거부 사유 이름 2개와 검사 순서, F-33 `skipped_rows`·표의 네 부류·추출 범위(F-15 프롬프트 v4), F-33 1단계 완료 조건을 T-119(F-16 출력까지)와 T-120(F-29 점수)으로 나눔 | F-09, F-16, F-33 |
| v0.2.23 | 2026-12-28 | **D-427(T-119 QA 1회차 뒤 수정, 캔버스 2.8), SC 기준값 불변.** (1) **F-33**: 여러 회사가 나오는 섹션에서 반대쪽 회사를 정하는 규칙, 못 정한 표는 `AMBIGUOUS`, `section_chunks`·`other_party_name`·`PendingTable.note` 추가, 지급 의무인지 모르는 보증은 건너뛰고 셈 (2) **F-16·F-33**: 경우 2·3의 구현을 T-121로 미뤘다고 고침(D-424) | F-16, F-33 |
| v0.2.24 | 2026-12-29 | **T-110·T-111 구현 전 명세(조건 E-5, E-2, E-3 1단계), SC 기준값·0.4 모델 불변.** (1) **F-22 T-110**: 요청 전체 10초(잠정), 504 `TIMEOUT`, DB 오류 여섯 가지 구분과 로그, 측정 방법 (2) **F-22 T-111**: `/relations` 건수·끊김 헤더, `X-KGraph-Missing`(적재하지 않음과 자료 없음 구분, 외화 공시 값은 T-112 자리), 1초를 넘으면 "200건 이상"으로 바꾸는 조건, OpenAPI·README 문구 정정(D-394, D-395) (3) **F-23**: 건수·소속 집단·빠진 자료 문구 (4) **F-12**: 시간 상한 참조 한 줄 | F-12, F-22, F-23 |
| v0.2.25 | 2026-12-29 | **T-123 구현 전 명세 보충(G1~G10), SC 기준값·0.4 모델·F-19 인터페이스 불변.** (1) **F-19**: 인용 표기, 문장 나누기, 제외 문형, 판정 표, 알려진 한계. 제외 문형에 맞지 않으면 모두 사실 문장. 사용자 확정 2건: 수혜 가설 문장의 조건부 통과, 숫자 일치 검사는 F-17 뒤 별도 작업 (2) **F-18**: 인용과 가설 문장 규칙 2줄 (3) **F-17**: 근거를 registry에 넣는 규칙과 완료 조건 1줄 | F-17, F-18, F-19 |
| v0.2.26 | 2026-12-29 | **D-448(T-123 QA 1회차 뒤 수정, 캔버스 2.7), SC 기준값·0.4 모델 불변.** (1) **F-19**: 잘못된 인용에 공백과 전각 콜론 추가, "확인되지 않음"은 허용하는 모양만 제외, 제목의 끝말과 연도 조건, 한계 1줄, 완료 조건 보충 (2) **F-18**: 정한 문구만 쓰는 규칙 1줄 (3) 문구 정리: F-18 7번을 8번과 맞춤, F-19 "확인되지 않음"에 캔버스 2.7 A 참조 추가 | F-18, F-19 |
| v0.2.27 | 2027-01-02 | **사용자 승인 2건(2027-01-02), SC 기준값·0.4 모델 불변.** (1) **F-19**(D-451, T-123 3회째 수정): 구분선은 대시 1개부터이고 표의 둘째 줄에서만 인정, 제목 끝에서 벗기는 괄호의 종류와 인용 표기와의 순서, 한계 1줄, 완료 조건 1줄. 다른 문형은 그대로다 (2) **F-22 T-110**(D-452): 503 재현 결과로 E-5 ④를 닫는 방법. 기준 완화다 | F-19, F-22 |
| v0.2.28 | 2027-01-02 | **사용자 승인(2027-01-02, T-123 3회째 수정에 포함), SC 기준값·0.4 모델·다른 문형 불변.** (1) **F-19**: 제목 끝의 `()`와 `（）`도 다른 괄호처럼 안의 글까지 본다, 받아들인 오탐(`(개요)`), 한계에서 `()` 항목을 빼고 3줄 추가(제목 중간의 괄호, D-451의 2건), 완료 조건 보충 (2) **F-18**: 제목의 끝말 규칙 1줄 | F-18, F-19 |
| v0.2.29 | 2027-01-02 | **D-458(T-123 done 뒤 문서 보충), 검증기 동작·통과 기준·SC 기준값·0.4 모델 불변.** (1) **F-19** 6번: 제목 끝에 이모지, 따옴표 묶음, 14종이 아닌 괄호, 폭 없는 공백이 올 때의 한계 1줄 (2) **F-18** 9번: 그런 제목 끝을 쓰지 않는 규칙 | F-18, F-19 |
| v0.2.30 | 2027-01-02 | **T-112 구현 전 명세(조건 E-3 2단계)와 D-466 (4)의 보충, SC 기준값·0.4 모델·응답 본문 불변.** (1) **F-22 T-112**: `FOREIGN_CURRENCY`를 재무 수집 기록에서 읽는 방법, 이유의 우선순위, OpenAPI·README 문구, 완료 조건. DB 쓰기·스키마 변경·DART 호출 없음 (2) **F-23 T-112**: 외화 공시 문구, 펼친 목록이 잘렸는데 남은 이웃이 0일 때의 문구, 기업집단 화면에는 재무 부분과 요청을 두지 않음 (3) 문서만: F-22 T-111 7번 표에 `test_t24a_qa.py`, 요청 상한 10초 확정(D-452 (4)), F-19 6번에 이어 만든 이모지 | F-19, F-22, F-23 |

---

## 0. 전체 구조

### 0.1 데이터 흐름

```
[DART OpenAPI] --F-01--> raw JSON/ZIP (data/raw/)
   F-02 기업마스터 / F-03 지분 / F-04 재무 / F-05 원문 / F-06 이벤트 / F-07 계열
        |  (정규화 JSONL: data/normalized/)
        v
   F-08 엔터티 해소 ----> F-09 그래프 적재 (Neo4j) ----> F-10 RDF 내보내기(FIBO 정렬, SHACL)
        ^                         |
   F-14 섹션 → F-15 LLM 추출 → F-16 후처리 (정규화 JSONL로 합류)
                                  v
   F-11 그래프 질의 / F-12 경로·노출 / F-13 파급 분석
                                  v
   F-17 에이전트 도구 → F-18 오케스트레이터 ↔ F-19 근거 검증 / F-20 브리프 / F-21 감시
                                  v
   F-22 REST API  →  F-23~F-27 웹 UI
   평가: F-28 CQ 회귀·성능 / F-29 추출 정답셋 / F-30 백테스트 / F-31 에이전트 평가
   실행 환경: F-32
```

### 0.2 디렉터리 구조 [제안]

```
src/kgraph/
  common/      F-00 (models.py, config.py, ids.py)
  ingest/dart/ F-01~F-06
  ingest/ftc/  F-07
  resolve/     F-08
  store/       F-09, F-10
  query/       F-11, F-12
  analysis/    F-13
  extract/     F-14, F-15, F-16
  agent/       F-17, F-18, F-19, F-20
  monitor/     F-21
  api/         F-22
web/           F-23~F-27
eval/          F-28~F-31
config/        *.yaml (비밀값 제외)
data/raw/, data/normalized/, data/cache/   (git 제외)
tests/fixtures/mini_graph/                 F-00이 제공하는 공용 테스트 데이터
```

### 0.3 공통 규칙

1. **비밀값**: DART 키는 환경변수 `DART_API_KEY`, Claude 키는 `ANTHROPIC_API_KEY`, [v0.2.10, D-189] 공공데이터포털(공정위) 키는 `DATA_API_KEY`에서만 읽는다(`F-00 Settings`). 코드·로그·문서·테스트 픽스처에 키 값 금지. 로그에 요청 URL을 남길 때 `crtfc_key` 파라미터는 마스킹(공정위 요청 URL의 `ServiceKey`도 같음 — F-07 클라이언트는 httpx 로거를 WARNING으로 올려 URL을 남기지 않는다, D-190 (3)). [v0.2.1, D-45] 설정 로딩은 값 누락을 허용하고, 키·접속 정보가 필요한 기능이 객체 생성 시점에 `Settings.require()`로 검사한다(필요 없는 값 때문에 다른 기능이 막히지 않게).
2. **근거 필수**: 그래프에 들어가는 모든 Relation, Event, FinancialFact는 `evidence_ids`가 1개 이상이어야 한다. 근거 없는 레코드는 적재 거부(F-09).
3. **시점(point-in-time)**: 모든 관계는 `basis_date`(보고 기준일)와 `disclosed_at`(근거 공시 접수일)을 가진다. 모든 질의 함수는 `as_of: date | None` 인자를 받는다. 의미는 0.5절.
4. **기능 간 교환 포맷**: 수집·추출 단계의 산출물은 `data/normalized/{kind}/{source}_{key}.jsonl`(한 줄에 F-00 모델 1개, UTF-8)로 남긴다. 이 파일이 수집 기능과 적재 기능 사이의 계약이다.
5. **결정론**: LLM을 쓰지 않는 기능(F-01~F-13)은 같은 입력에 같은 출력. ID는 내용 해시로 생성(F-00 `ids.py`).

### 0.4 공통 데이터 모델 (F-00이 `src/kgraph/common/models.py`에 pydantic v2로 구현)

```python
from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field

EntityKind = Literal["ORG", "PERSON", "GROUP", "ANONYMOUS"]   # GROUP=기업집단, ANONYMOUS=익명 거래처("A사")
Market = Literal["KOSPI", "KOSDAQ", "KONEX", "UNLISTED", "UNKNOWN"]
GroupCategory = Literal["CROSS_SHAREHOLDING_RESTRICTED", "DISCLOSURE_SUBJECT", "NOT_DESIGNATED", "UNKNOWN"]
    # [v0.2.9, CR-16] 기업집단 지정 구분 = 상호출자제한 / 공시대상 / 비지정 / 불명

class Entity(BaseModel):
    entity_id: str              # 법인: DART corp_code(8자리). 미해소 법인: "UNR:"+sha1(정규화명)[:12]
                                # 개인: "PER:"+sha1(소속법인 corp_code+이름)[:12], 기업집단: "GRP:"+공정위 집단코드
                                # [v0.2.9, CR-16] 기업집단: 공정위 집단코드가 있으면 "GRP:"+코드, 없으면(사업보고서에만 나오는 비지정 집단)
                                #   "GRP:NAME-"+sha1(normalize_corp_name(집단명))[:12]. ids.make_group_id()로만 만든다.
                                #   비지정 집단이 나중에 지정되면 두 ID가 생길 수 있다 → F-08 별칭 보정 파일로 합친다(spec 16.5)
                                # 익명 거래처(M2): "ANO:"+sha1(보고회사 corp_code+원문명)[:12]  (보고 회사별 고유, D-14) [v0.2, CR-06]
                                # [v0.2.1, D-46] 이 절의 모든 해시 ID(UNR/PER/ANO/ev/rel/path)는 F-00 ids.py 함수로만 만든다.
                                #   직접 sha1 조립 금지. 정규화명 = ids.normalize_corp_name(). 예외: F-00 픽스처(D-49)
                                # [v0.2.3, D-77·D-78] UNR:/PER: 함수에 넘기는 **이름 인자** 규칙(공식은 불변, F-00 재작업 없음,
                                #   `neo4j_mapping.md` 2.6). 이름 정리는 `kgraph.resolve.names.clean_name` 하나만 쓴다:
                                #   - UNR: make_unresolved_id(clean_name(원문).main) — 각주·상태·주식 종류 꼬리표를 지운 정리명.
                                #     같은 법인의 각주 변형("X(주) (주1)"/"(주2)")이 한 노드가 된다. 원문은 resolve_report.csv에 남김
                                #   - PER: make_person_id(제출회사 corp_code, 이름키). 이름키 기본 = 정리명. 단 한 보고서(같은 evidence)
                                #     안에서 같은 정리명 개인 행들의 (relate 비교 키, 각주 꼬리표) 조합이 2가지 이상이면
                                #     행마다 이름키 = "정리명#relate키|각주"(각주 없으면 "|" 뒤 빈 문자열)로 나눈다. 조합이 1가지면 1명.
                                #     각주 꼬리표에는 각주 표기만 넣는다(주식 종류·상태 표기 제외). name_ko는 구분자 없는 정리명
                                #   - clean_name 규칙을 바꾸면 UNR:/PER: ID가 바뀐다 → 바꾸기 전 architect 통지, 실데이터 초기화·재적재
    kind: EntityKind
    name_ko: str
    name_en: str | None = None
    aliases: list[str] = []     # 구 상호, 약칭
    stock_code: str | None = None   # 6자리 영숫자 [0-9A-Z]{6} (영문 포함 코드 존재 — 숫자 전용 검사 금지) [v0.2.2]
    market: Market = "UNKNOWN"
    induty_code: str | None = None  # KSIC
    corp_reg_no: str | None = None  # 법인등록번호
    biz_reg_no: str | None = None
    is_resolved: bool = True    # 엔터티 해소 성공 여부
    evidence_ids: list[str] = []
    # [v0.2.9, CR-16] kind="GROUP"에서만 쓰는 선택 필드(다른 kind는 None). 집단 노드의 **최신값**(시점 무관, spec 16.5)
    controlling_person_name: str | None = None   # 동일인 이름. 개인이어도 PERSON 엔터티를 만들지 않는다
    group_category: GroupCategory | None = None  # 지정 구분(위 Literal). F-07이 공정위 응답 코드 → 이 값으로 매핑(매핑 표는 F-07 캔버스)

SourceType = Literal["DART_API", "DART_DOC", "FTC_API", "DERIVED", "USER"]

class Evidence(BaseModel):
    evidence_id: str            # "ev:"+sha1(source_type|rcept_no|api_endpoint|doc_locator|snippet)[:16]
    source_type: SourceType
    rcept_no: str | None        # DART 접수번호(14자리)
    report_name: str | None     # 예: "사업보고서 (2023.12)"
    rcept_dt: date | None       # 접수일
    bsns_year: int | None
    api_endpoint: str | None    # 예: "otrCprInvstmntSttus"
    doc_locator: str | None     # 예: "XI.3.우발부채/table=2/row=5" 또는 "II.4.매출/para=12"
    snippet: str | None         # 원문 발췌(최대 500자). LLM 추출 관계는 필수
                                # [v0.2.1, D-48] rcept_no~url은 "필수 키, 값은 None 허용"(기본값 없음 — 생성 측이 빠뜨림 없이
                                # 명시적으로 None을 쓰게 함). filer_id만 기본 None(v0.2 추가 필드 하위호환).
                                # snippet은 Field(max_length=500): 500자 초과는 검증 오류이므로 생성 기능(F-05/F-15/F-16)이 잘라서 넣는다.
    url: str | None             # https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}
    filer_id: str | None = None # [v0.2, CR-05] 공시 제출 회사의 entity_id(corp_code). DART_API/DART_DOC 근거는 필수
                                # (관계가 인용하는 근거에 없으면 SHACL 위반). valid_to 계산 범위 키(0.5절), CQ-06 "누가 낸 공시인가"
                                # 기업개황(company.json) 근거는 해당 회사 corp_code를 넣는다.
                                # evidence_id 해시 입력에는 넣지 않는다(같은 rcept_no면 제출인도 같으므로).
    # [v0.2.9, CR-14] M2 선택 필드(기본 None, filer_id와 같은 하위호환 방식). evidence_id 해시 입력에는 넣지 않는다(공식 불변)
    section_id: str | None = None        # 사업보고서 목차 번호(예: "XI.3") = F-14 Chunk.section_id. method=LLM 관계의 근거는 필수
    source_text_sha1: str | None = None  # LLM에 준 청크 원문(UTF-8)의 SHA-1, 소문자 hex 40자 = F-14 Chunk.text_sha1. method=LLM 근거 필수
                                         # SC-09 검증: (rcept_no, section_id)로 청크 재생성 → sha1 대조 → 정규화 snippet 부분 문자열 검사(spec 16.2)
    # [v0.2.22, CR-22] 원문 규칙 추출 관계(아래 props의 extraction_id 규칙)의 근거도 LLM 관계와 같이 snippet·section_id·source_text_sha1이 필수다.
    #   근거는 모두 DART_DOC이어야 한다(spec 17.7)
    # [v0.2.9, CR-14] snippet 500자 초과는 **말줄임표 없이 앞 500자**로 자른다(말줄임표를 붙이면 부분 문자열 검사가 깨짐).
    #   doc_locator는 사람이 보는 위치 설명(예: "XI.3 채무보증 내역 표 2행"), 기계 검증 키는 section_id + source_text_sha1
    # [v0.2.9, CR-18] FTC_API 근거: api_endpoint 필수("appnGroupSttusList" | "affiliationCompSttusList"),
    #   doc_locator = 요청 파라미터 문자열(예: "presentnYear=202605"; 키 값은 절대 넣지 않음), rcept_no·filer_id = None

RelType = Literal[
    "HOLDS_SHARES",        # src가 dst의 지분 보유 (타법인출자, 최대주주)
    "MEMBER_OF_GROUP",     # src 법인이 기업집단 dst(GROUP) 소속
    "GUARANTEES",          # src(보증인)가 dst(피보증인)의 채무 보증
    "CREDIT_ENHANCEMENT",  # src가 dst(PF 시행사/SPC 등)에 신용보강(채무인수·자금보충·책임준공 등)
    "SUPPLIES_TO",         # src가 dst에 재화/용역 공급 (dst는 src의 매출처)
]
Method = Literal["STRUCTURED_API", "LLM", "RULE"]
ShareClass = Literal["COMMON", "PREFERRED", "OTHER"]          # [v0.2, CR-01] 최대주주현황 stock_knd 정규화
HolderRole = Literal["LARGEST_SHAREHOLDER", "RELATED_PARTY"]   # [v0.2, CR-01] 최대주주현황 행에서만
AmountBasis = Literal["LIMIT", "BALANCE", "UNSPECIFIED"]       # [v0.2.9, CR-12] 보증·신용보강 금액 기준(한도/잔액/불명)
EnhancementType = Literal["DEBT_ASSUMPTION", "FUNDING_SUPPLEMENT", "COMPLETION_GUARANTEE", "OTHER"]
    # [v0.2.9, CR-12] 신용보강 유형 = 채무인수 / 자금보충 / 책임준공 / 기타. "채무보증"은 이 목록에 없다(GUARANTEES로)

class Relation(BaseModel):
    relation_id: str            # [v0.2, CR-02] "rel:"+sha1(rel_type|src|dst|basis_date|share_class|primary evidence_id)[:16]
                                #   share_class는 props["share_class"], 없으면 빈 문자열 "". primary evidence_id = evidence_ids[0]
                                #   반드시 F-00 ids.make_relation_id()로 만든다(직접 조립 금지).
                                #   (v0.1 공식은 같은 주주의 보통주·우선주 행이 같은 보고서 근거를 공유해 ID가 충돌, 한 행이 덮어써졌음)
                                # [v0.2.12, CR-20] (D-254 반영, 2026-12-09) method=LLM 관계(F-16 산출)는 예외 없이 7번째 해시 입력
                                #   merge_key를 덧붙인다: "rel:"+sha1(rel_type|src|dst|basis_date|""|primary evidence_id|merge_key)[:16],
                                #   merge_key = ids.llm_merge_key(amount_orig, currency, creditor_name, start_date, end_date)
                                #   (CR-14 병합 키 중 ID에 없던 5개 필드의 JSON 배열 정규 문자열. 모든 칸이 비어도 '["","","","",""]').
                                #   그 밖(M1 DART_API·공정위 MEMBER_OF_GROUP·픽스처 고정 ID)은 위 6개 값 공식 그대로 → 기존 ID 불변(재적재 0).
                                #   ID 형식 ^rel:[0-9a-f]{16}$ 불변. 이유: 같은 청크·같은 발췌문에서 금액·채권자·기간만 다른 병합 그룹이
                                #   같은 ID를 내던 빈틈(D-253) 제거. 스키마 v0.2.1(architect)
                                # [v0.2.22, CR-22] F-16이 만드는 규칙 추출 관계(method=RULE)도 LLM 관계와 같은 7개 값 공식을 쓴다
                                #   (`neo4j_mapping.md` 2.4)
    rel_type: RelType
    src_id: str
    dst_id: str
    props: dict[str, float | int | str | None] = {}
        # HOLDS_SHARES [v0.2, CR-01]:
        #   share_ratio(%, 0~100), shares(int, 보유 주식수), acquisition_purpose(str)
        #   book_value_krw(int, 원) — [v0.2.2, D-69] 원 단위 확정, 환산 없음. 음수 공시값 실재(SHACL 경고, 위반 아님)
        #   source_row_count: int | None — [v0.2.2, CR-10, D-68] F-08이 같은 relation_id 입력 행 n개(≥2)를 합산했을 때만 n.
        #     1행 관계는 키 없음(None). Neo4j `source_row_count`, RDF `kg:sourceRowCount`. relation_id 공식은 불변
        #   share_class: ShareClass | None   — 최대주주현황 행은 필수(stock_knd, F-03).
        #     [v0.2.3, D-75] 타법인출자현황 행은 **피출자명에 주식 종류 표기가 있을 때만** F-08이 이름에서 떼어 채운다
        #     ("X(보통주)", "X - 우선주", "X 보통주", "(1종종류주)", "(RCPS)", "(우1,2)", 상장 우선주 종목명 "삼성전자우" 등,
        #     분류 `neo4j_mapping.md` 2.6-1). 표기가 없으면 None. (v0.2 CR-01의 "투자 행은 항상 None"을 좁힌 것)
        #     relation_id 입력이므로 같은 피출자의 보통·우선 행은 서로 다른 관계가 된다(합산되지 않음)
        #   holder_role: HolderRole | None   — 최대주주현황 행만 채움. 최대주주 본인=LARGEST_SHAREHOLDER, 그 외=RELATED_PARTY
        #   holder_relation_raw: str | None  — 최대주주현황 `relate` 원문(예: "본인", "특수관계인")
        #   (v0.1의 is_related_party는 삭제. holder_role == "RELATED_PARTY"로 대체)
        #   저장 이름: JSONL 키는 `shares` 그대로, Neo4j·RDF에는 `share_count`/`kg:shareCount`로 저장(F-09가 변환) [CR-07]
        # GUARANTEES/CREDIT_ENHANCEMENT: amount_krw, currency, amount_orig, creditor_name, start_date, end_date, enhancement_type
        # SUPPLIES_TO: sales_ratio(%), product, amount_krw
        # [v0.2.9, CR-12] GUARANTEES / CREDIT_ENHANCEMENT props 확정(`neo4j_mapping.md` 2.4, spec 16.3) — 위 v0.2 줄을 대체:
        #   amount_orig: float | None   — 원래 통화 금액. 공시 단위(천원·백만원·억원·천달러 등)를 곱해 통화 1단위로 바꾼 값
        #   currency: str | None        — ISO 4217 3자리(KRW, USD …). amount_orig와 항상 짝(둘 다 있거나 둘 다 없음)
        #   amount_krw: int | None      — **currency == "KRW"일 때만**, amount_orig와 같은 값(원). 외화면 키 없음 — **환율 환산 안 함**(D-173 (1))
        #   amount_basis: AmountBasis | None — LIMIT(한도) / BALANCE(잔액·실행액) / UNSPECIFIED. 금액이 있으면 필수.
        #     원문에 한도와 잔액이 둘 다 있으면 BALANCE 1건만(위험 노출에 가까운 값)
        #   creditor_name: str | None   — 채권자(대주) 원문. 엔터티로 해소하지 않는다
        #   start_date / end_date: date | None — 계약 기간(basis_date·valid_to와 별개). start <= end
        #   enhancement_type: EnhancementType — **CREDIT_ENHANCEMENT 필수**, 영문 코드만(아래 Literal). GUARANTEES에는 넣지 않는다.
        #     채무보증은 CREDIT_ENHANCEMENT가 아니라 GUARANTEES로 만든다(F-16이 F-15 한글 원문을 매핑, CR-12)
        #   src ≠ dst(자기 보증·자기 신용보강은 공시 오독 → 폐기, SHACL 위반)
        # [v0.2.9, CR-13] SUPPLIES_TO props 확정(방향은 항상 공급사 src → 매출처 dst):
        #   sales_ratio: float | None    — %, 0~100. **공급사(src)가 공시**한 "공급사 매출 중 이 매출처 비중"
        #   purchase_ratio: float | None — %, 0~100. **매출처(dst)가 공시**한 "매출처 매입 중 이 공급사 비중". sales_ratio와 섞지 않는다
        #   product: str | None          — 품목 원문
        #   amount_orig / currency / amount_krw — 매출액이 공시된 경우만(선택, 위 GUARANTEES 규칙과 같음)
        # [v0.2.22, CR-22] 모든 유형 공통: extraction_id: str — v0.2.9의 "LLM이면 필수, 그 밖 method는 금지"를 대체(spec 17.2·17.7)
        #   - method == "LLM": 필수. rule_version이 없는 활동을 가리킨다
        #   - method == "RULE"이고 근거에 DERIVED·USER가 하나도 없음(원문 규칙 추출): 필수. rule_version이 있는 활동을 가리킨다
        #   - method == "RULE"이고 근거에 DERIVED나 USER가 하나라도 있음(파생·가설): 키 금지
        #   - method == "STRUCTURED_API": 키 금지
        #   값은 관계마다 1개이며 ids.make_extraction_id()로 만든다(공식은 아래 ExtractionActivity)
        # MEMBER_OF_GROUP: 전용 props 없음. 출처는 근거 source_type(FTC_API / DART_DOC)로 구분, method는 STRUCTURED_API 또는 LLM만
    basis_date: date            # 보고 기준일 (예: 2023-12-31)
    disclosed_at: date          # 근거 공시 접수일
    valid_to: date | None = None    # [v0.2, CR-03] 수집·추출·해소 단계(F-03/F-08/F-16)는 항상 None으로 쓴다.
                                    # F-09 적재기가 0.5절 규칙으로 계산해 그래프에만 저장한다.
    method: Method
    confidence: float = Field(ge=0, le=1)
        # [v0.2, CR-08] STRUCTURED_API 기본 1.0. 단 끝점 엔터티 해소가 FUZZY면 해소 점수(1.0 미만, F-08).
        # LLM: LLM confidence x 해소 점수(F-16)
        # [v0.2.22, CR-22] 원문 규칙 추출(RULE): 추출 경로마다 정해 둔 값 x 해소 점수(F-16과 같은 계산, spec 17.8).
        #   경로 A는 임시 1.0, 경로 B는 T-121 캔버스에서 정한다(D-412). 1.0은 정확도 100%가 아니라 모델 확신도가 없다는 뜻이다
    evidence_ids: list[str] = Field(min_length=1)

EventType = Literal[
    "DEFAULT", "BUSINESS_SUSPENSION", "REHABILITATION_FILING", "DISSOLUTION",
    "CREDITOR_MGMT_START", "CREDITOR_MGMT_END", "LITIGATION",
    "GUARANTEE_DECISION", "USER_HYPOTHETICAL",
]

class Event(BaseModel):
    event_id: str               # [v0.2, CR-09] ID 형식 미정 — M3 착수 시(F-06 전) planner+architect가 정한다(RDF IRI 생성 규칙에 필요)
    event_type: EventType
    entity_id: str
    event_date: date
    disclosed_at: date | None
    summary: str | None = None
    evidence_ids: list[str] = []    # USER_HYPOTHETICAL만 빈 리스트 허용

FinAccount = Literal["REVENUE", "OPERATING_INCOME", "NET_INCOME", "TOTAL_ASSETS", "TOTAL_LIABILITIES", "TOTAL_EQUITY"]

class FinancialFact(BaseModel):
    # [v0.2, CR-09] ID 필드·형식 미정 — M2 착수 시(F-04 전) 정한다. M1에서는 생성·적재하지 않는다.
    # [v0.2.9, CR-15] CR-09 해소(spec 16.6): 아래 fact_id 필드 추가.
    fact_id: str                # "fin:"+sha1(entity_id|fiscal_year|account|fs_div)[:16] = ids.make_fact_id(). F-09 MERGE 키
                                # 같은 (회사, 연도, 계정, 구분)은 정정 공시로 값이 바뀌어도 같은 fact_id → 덮어씀
                                # (정정 전 값의 point-in-time 재현 안 함 — M3 백테스트 한계)
    entity_id: str
    fiscal_year: int
    account: FinAccount
    value_krw: float
    fs_div: Literal["CFS", "OFS"]   # 연결/별도
    disclosed_at: date          # [v0.2.9, CR-15] 필수. 그 사업연도 보고서 접수일. 시점 판단은 이것만(basis_date·valid_to 없음)
                                # 가시성 = disclosed_at <= as_of. **당기 값만** 저장(전기·전전기 값으로 과거 연도를 만들지 않음 — 누수 방지)
                                # TOTAL_EQUITY는 연결이면 비지배지분 포함 자본총계(DART "자본총계"), CQ-17 분모
    evidence_ids: list[str] = Field(min_length=1)

class ExtractionActivity(BaseModel):
    # [v0.2.9, CR-14] 추출 설정 1개(실행 단위 아님, spec 16.2). F-16이 출력, F-09가 :ExtractionActivity 노드로 적재
    # [v0.2.22, CR-22] 규칙 추출도 담는다: model_id·prompt_version은 선택으로 바뀌고 rule_version이 추가됨(spec 17.2~17.4)
    extraction_id: str          # ids.make_extraction_id(). 해시 입력은 경로마다 다르다
                                #   C: "ext:"+sha1(model_id|prompt_version|pipeline_version)[:16]  (v0.2.9와 같음, 기존 ID 불변)
                                #   B: "ext:"+sha1(model_id|prompt_version|pipeline_version|rule_version)[:16]
                                #   A: "ext:"+sha1(||pipeline_version|rule_version)[:16]  (모델·프롬프트는 빈 문자열)
    model_id: str | None = None         # 모델 공급자의 모델 ID 원문(F-15 --model 설정값). 모델을 쓰지 않으면 None, 규칙 이름을 넣지 않는다
    prompt_version: str | None = None   # 관계 추출(F-15) 또는 칸 뜻 판단(F-33) 프롬프트 버전. 두 프롬프트의 버전 이름은 서로 달라야 한다
    pipeline_version: str       # F-16 후처리(단위 정규화·해소·confidence 계산) 버전
    rule_version: str | None = None     # F-33 RULES_VERSION. 코드가 표의 행을 읽은 활동에만
    # 아래 세 조합만 받는다. 그 밖은 검증 오류. 버전 문자열에 "|"를 쓸 수 없다
    #   경로                           method  model_id·prompt_version  rule_version
    #   A 규칙만                       RULE    둘 다 없음               있음
    #   B LLM이 칸 뜻, 코드가 행       RULE    둘 다 있음               있음
    #   C LLM만                        LLM     둘 다 있음               없음
    # method가 RULE이어도 B는 LLM을 쓴 관계다. A와 B는 활동의 model_id 유무로 구분한다
    # 실행별 토큰·비용은 F-15 리포트에만 남기고 그래프에 넣지 않는다

# ---- 질의 결과 모델 (F-11~F-13, F-17, F-22 공용) ----
class PathEdge(BaseModel):
    relation_id: str
    rel_type: RelType
    src_id: str
    dst_id: str
    traversed: Literal["FORWARD", "BACKWARD"]   # 탐색 방향이 관계 방향과 같은지
    props: dict
    confidence: float
    method: Method
    evidence_ids: list[str]

class Path(BaseModel):
    path_id: str                # "path:"+sha1(relation_id들)[:16]  (= ids.make_path_id(경로 순서대로의 relation_id 목록), D-46)
    node_ids: list[str]
    edges: list[PathEdge]
    hops: int
    score: float | None = None

class ExposureItem(BaseModel):
    entity: Entity
    hops: int
    paths: list[Path]           # 최대 3개, 짧고 신뢰도 높은 순
    side: Literal["UPSTREAM", "DOWNSTREAM", "MIXED"]   # UPSTREAM: 기준 기업에 (간접)출자/보증한 쪽

class ImpactItem(BaseModel):
    entity: Entity
    direction: Literal["NEGATIVE", "POSITIVE_HYPOTHESIS", "UNCERTAIN"]
    score: float                # 0~1
    hops: int
    best_path: Path | None
    contributions: list[dict]   # [{rel_type, amount_krw|None, ratio_to_equity|None, path_id}]
    rationale: list[str]        # 템플릿 생성 문장 (LLM 아님)

class ImpactResult(BaseModel):
    event: Event
    as_of: date
    params: dict
    items: list[ImpactItem]
    limitations: list[str]
    computed_at: datetime
```

### 0.5 `as_of` 의미 (모든 질의 기능 공통)

- **가시성**: 관계 r은 `r.disclosed_at <= as_of` 이고 `(r.valid_to is None or r.valid_to > as_of)` 일 때 "보인다".
- **스냅샷 선택** [v0.2, CR-04 / v0.2.3, CR-11]: 같은 `(rel_type, src_id, dst_id, share_class, 출처 구분)`(share_class 없으면 `"UNSPECIFIED"`로 묶음)에 보이는 관계가 여러 개면 1개만 쓴다. 정렬: `basis_date` 내림차순 → `disclosed_at` 내림차순 → `confidence` 내림차순 → `relation_id` 오름차순(결정론, 0.3-5)의 첫 건. Cypher 패턴은 `neo4j_mapping.md` 5.2.
  - **출처 구분**(v0.2.3, CR-11, D-75) = `r.holder_role IS NOT NULL` — 최대주주현황 행이면 true, 타법인출자현황 행이면 false. 새 속성 없이 기존 속성으로 판정한다. 이유: 타법인출자 행도 이름 유래 share_class(예: COMMON)를 가질 수 있게 되어, 출처를 키에 넣지 않으면 같은 쌍의 상대 회사 최대주주현황 COMMON 행과 한 그룹이 되어 한쪽 주장이 숨는다. v0.2.2까지의 결과는 바뀌지 않는다(두 출처는 원래 UNSPECIFIED/COMMON으로 갈렸음).
  - 보통주·우선주는 별도 스냅샷으로 각각 남는다(합치지 않는다).
  - 출처가 다른 같은 사실(예: A의 타법인출자현황 행 = share_class 없음 또는 이름 유래 COMMON, B의 최대주주현황 행 = COMMON)은 출처 구분이 달라 2행이 된다. 숨기지 않고 둘 다 반환하며, 합쳐 보여줄지는 표현 단계(F-11 호출자/UI)의 문제다(`04_ontology_spec.md` 6.3).
  - 스냅샷 키를 쓰는 모든 구현(F-11 `_SNAPSHOT`, F-12 대표 경로 선택, CQ-01·CQ-08 cypher·rq)은 같은 5개 키를 쓴다.
  - **[v0.2.9, CR-17] M2 유형(GUARANTEES·CREDIT_ENHANCEMENT·SUPPLIES_TO·MEMBER_OF_GROUP)은 보고서 단위 스냅샷**(`neo4j_mapping.md` 5.5, spec 16.8). 위 5개 키 규칙(그룹당 1건)은 HOLDS_SHARES에만 쓴다(M1 그대로).
    - 그룹 키 = `(rel_type, src_id, dst_id, 출처 키)`, 출처 키 = 주 근거(`evidence_ids[0]`)의 `filer_id`, 없으면 `source_type`(공정위 = `FTC_API`).
    - 그룹에서 보이는 관계 중 `(basis_date, disclosed_at)`이 가장 늦은 것 **전부**를 낸다(그 출처의 최신 보고서에 실린 행 모두 — 같은 보고서의 채권자·한도가 다른 보증 여러 건을 잃지 않음).
    - 같은 사실을 보증인·피보증인이 각각 공시하면 출처 키가 달라 2행(평행 출처, 숨기지 않음).
    - 같은 출처의 더 새 보고서가 보이면 옛 보고서 행은 `valid_to`가 열려 있어도 숨는다(아래 보수적 M2 valid_to의 보완).
    - `min_confidence`는 M1과 같이 스냅샷 선택 뒤에 건다.
- **`valid_to` 계산** [v0.2, CR-03]: 수집·추출 단계는 `valid_to`를 채우지 않고, **F-09 적재기**가 계산한다. 규칙(`neo4j_mapping.md` 6장):
  - 범위 키 `(filer_id, api_endpoint, rel_type)` — 같은 회사가 같은 API로 낸 정기보고서의 연속 스냅샷.
  - [v0.2.5, D-109, 매핑 v0.1.3] **다음 보고서 N** = 같은 범위 키에서 **(basis_date, rcept_no) 순서로 바로 다음 보고서**(데이터 1행 이상, **같은 기준일의 더 늦은 접수본 포함** — U-04), `r.valid_to = max(N.rcept_dt, r.disclosed_at)`. 세부(하한·보고서 판정·단위 테스트 기준)는 `neo4j_mapping.md` 6장·6.1이 원본이다. N에 같은 (src, dst, share_class) 행이 다시 있든(대체) 없든(처분·해소) 같은 규칙.
  - (v0.2.4까지의 문구 "basis_date가 더 늦은 보고서 중 가장 이른 접수일"은 위 규칙으로 대체됨 — 기준일이 다른 경우의 결과는 같다)
  - N이 013(데이터 없음)이면 닫지 않는다(미제출과 0건을 구분할 수 없음).
  - 공시 접수일 기준이므로 백테스트 누수가 없다(N 접수 전 as_of에는 r이 여전히 보인다).
  - 한계: 적재되지 않은 중간 연도(M1은 FY2022와 최신만, D-19)는 알 수 없으므로 r은 "알려진 다음 보고서"까지 열려 있다. M2에서 FY2021~최신 전체 적재로 해소.
  - LLM·규칙 관계의 `valid_to`는 M2에서 정한다(기본안: 같은 규칙, 범위 키 = (filer_id, 문서 섹션 유형, rel_type)).
  - **[v0.2.9, CR-17] M2 valid_to 확정**(`neo4j_mapping.md` 6.2 — 위 기본안 대체, 섹션은 범위 키에 넣지 않음):
    - **DART_DOC(LLM 추출)**: 범위 키 `(filer_id, "DART_DOC", rel_type)`. 보고서 순서·하한은 M1과 같다((basis_date, rcept_no) 순, `valid_to = max(N.rcept_dt, disclosed_at)`). **다음 보고서 N = 같은 범위 키로 추출된 관계가 1건 이상인 보고서만**(추출 0건 보고서로는 닫지 않음 — 실제 소멸과 추출 실패·섹션 미탐지를 구분할 수 없음).
    - **FTC_API(공정위)**: 범위 키 `("FTC_API", api_endpoint, rel_type)`, 지정년월 전체가 한 "보고서". 바로 다음 지정년월 N이 수집 매니페스트상 **완전 수집**(그 엔드포인트 실패 0건, F-07)일 때만 `valid_to = N의 1일`. 불완전하면 닫지 않는다.
    - 사업보고서 계열회사 현황(Q7 (b), LLM)은 DART_DOC 규칙 그대로. RULE method 관계는 M2에서 만들지 않는다.
- `as_of=None`이면 오늘 날짜. **F-11이 None을 오늘 날짜로 바꿔 질의에 넘기며, Cypher 파라미터 `$as_of`는 항상 DATE 타입**이다(문자열·null 금지, `neo4j_mapping.md` 5.1).
- 경로 질의에서는 경로의 모든 관계에 가시성 조건을 건다. 기업 단위 집계(최소 홉, 대표 경로, side)는 Cypher가 아니라 Python(F-12)에서 한다(5.3절 및 F-12 참조).
- 엔터티 속성(상장 여부 등)은 M1에서는 시점 무관(최신값). 상장폐지 이력 반영은 범위 밖(백테스트 리포트에 한계로 명시).
- [v0.2.9, CR-15] **FinancialFact 가시성** = `disclosed_at <= as_of`(valid_to 없음). 같은 (연도, 계정)에 CFS와 OFS가 모두 보이면 CFS를 쓴다(CQ-16·CQ-17). 집단 속성(`controlling_person_name`·`group_category`)은 엔터티 속성이라 시점 무관(최신값), 연도별 소속은 MEMBER_OF_GROUP 스냅샷의 `basis_date`로 본다(CR-16).

---

## 1. 기능 요약표

| ID | 이름 | 영역 | 마일스톤 | 우선순위 | 의존 | 난이도(담당 제안) |
|---|---|---|---|---|---|---|
| F-00 | 공통 데이터 계약·설정·테스트 픽스처 | 공통 | M1 | Must | - | 중 (programmer) |
| F-01 | DART API 클라이언트 | 수집 | M1 | Must | F-00 | 중 |
| F-02 | 기업 마스터 수집 | 수집 | M1 | Must | F-01 | 하 |
| F-03 | 지분 데이터 수집(타법인출자·최대주주) [v0.2.8: M2 확장 = 수집 매니페스트(C-6)·FY2021/2023/2024] | 수집 | M1 (M2 확장) | Must | F-01, F-02 | 중 |
| F-04 | 재무 주요계정 수집 | 수집 | M2 | Must | F-01 | 하 |
| F-05 | 공시 원문 수집·섹션 파서 | 수집 | M2 | Must | F-01 | 상 (opus) |
| F-06 | 주요사항보고서 이벤트 수집 | 수집 | M3 | Must | F-01 | 하 |
| F-07 | 기업집단 계열 수집 | 수집 | M2 | Should | F-00 | 하 |
| F-08 | 엔터티 해소 | 정규화 | M1 | Must | F-02 | 상 (opus) |
| F-09 | 그래프 적재기 | 저장 | M1 | Must | F-00 | 중 |
| F-10 | RDF 내보내기(FIBO 정렬) + SHACL 검증 | 저장 | M2 | Should | F-09, 온톨로지 | 중 |
| F-11 | 그래프 질의 서비스 | 질의 | M1 | Must | F-09 | 중 |
| F-12 | 경로·노출 탐색 | 질의 | M1 | Must | F-11 | 중 |
| F-13 | 파급 분석 엔진 | 분석 | M3 | Must | F-12, F-04 | 상 (opus) |
| F-14 | 추출 대상 섹션 선별·청크 | 추출 | M2 | Must | F-05 | 중 |
| F-15 | LLM 관계 추출기 | 추출 | M2 [v0.2.17, D-367: M2 구현 완료·측정 미달, 운영 실행·SC 판정 M3] | Must | F-14 | 상 (opus) |
| F-16 | 추출 후처리·적재 정책 | 추출 | M2 [v0.2.17, D-367: M2 구현 완료·측정 미달, 운영 실행·SC 판정 M3] | Must | F-15, F-08 | 중 |
| F-17 | 에이전트 도구 레이어 | 에이전트 | M3 | Must | F-11~F-13 | 중 |
| F-18 | 에이전트 오케스트레이터 | 에이전트 | M3 | Must | F-17, F-19 | 상 (opus) |
| F-19 | 근거 검증기 | 에이전트 | M3 | Must | F-00 | 중 |
| F-20 | 리서치 브리프 생성 | 에이전트 | M4 | Should | F-18, F-04 | 중 |
| F-21 | 공시 감시·알림 | 감시 | M4 | Must | F-01, F-06, F-12 | 중 |
| F-22 | 백엔드 REST API | API | M1~M4 | Must | 각 기능 | 중 |
| F-23 | 웹 UI 골격·기업 검색·상세 | UI | M2 | Must | F-22 | 중 |
| F-24 | 웹 UI 그래프 뷰·근거 패널 | UI | M2 | Must | F-23 | 중 |
| F-25 | 웹 UI 파급 분석 화면 | UI | M3 | Must | F-24, F-13 | 중 |
| F-26 | 웹 UI 에이전트 채팅 | UI | M3 | Must | F-24, F-18 | 중 |
| F-27 | 웹 UI 감시 대시보드 | UI | M4 | Should | F-24, F-21 | 하 |
| F-28 | CQ 골든 질의·회귀·성능 테스트 | 평가 | M1~ | Must | F-11, F-12 | 중 |
| F-29 | 추출 정답셋·평가 | 평가 | M2 | Must | F-14 | 중 (AI 대조 + 사용자 판단 항목 확인 필요, D-307) |
| F-30 | 백테스트 프레임워크 | 평가 | M3 | Must | F-13 | 상 (opus) |
| F-31 | 에이전트 평가셋 | 평가 | M3 | Must | F-18 | 중 (사람 채점 필요) |
| F-32 | 실행 환경(docker-compose, 설정) | 인프라 | M1 | Must | - | 중 (integrator) |
| F-33 | 표 규칙 기반 관계 추출 [v0.2.20, D-408: M3 채택, 추출 방식 ②] | 추출 | M3 | Must(D-412) | F-14, F-15, F-16 | 중 |

---

## 2. 기능 상세

### F-00 공통 데이터 계약·설정·테스트 픽스처 (M1, Must)

- **설명**: 0.4절 모델, ID 생성, 설정 로딩, 공용 테스트 그래프를 제공한다. 모든 기능이 이것에 의존하므로 가장 먼저 완료한다.
- **출력/인터페이스**:
  ```python
  # common/config.py
  class Settings(BaseSettings):        # pydantic-settings, .env 자동 로드
      # [v0.2.1, D-45] 외부 접속 값은 전부 Optional. 로딩 단계에서는 누락을 허용하고, 사용하는 기능이 생성 시점에 검사한다.
      dart_api_key: SecretStr | None = None        # env DART_API_KEY
      anthropic_api_key: SecretStr | None = None   # env ANTHROPIC_API_KEY
      data_api_key: SecretStr | None = None        # [v0.2.10, D-189] env DATA_API_KEY (data.go.kr 공정위 OpenAPI, F-07 전용)
      neo4j_uri: str | None = None                 # env NEO4J_URI
      neo4j_user: str | None = None                # env NEO4J_USER
      neo4j_password: SecretStr | None = None      # env NEO4J_PASSWORD
      data_dir: Path = Path("data")
      def require(self, *fields: str) -> None
          # 지정 필드 중 None(또는 빈 문자열)이 하나라도 있으면 MissingSettingError.
          # 메시지에 누락된 환경변수 이름(예: "NEO4J_URI, NEO4J_PASSWORD")만 넣고 값은 절대 넣지 않는다.
  class MissingSettingError(RuntimeError)
  def get_settings(env_file=<기본 .env / env KGRAPH_ENV_FILE>) -> Settings   # 캐시. env_file=None이면 .env 미사용(테스트용)
  # 호출 규칙 [v0.2.1, D-45]: DART 사용 기능(F-01 DartClient)은 생성자에서 settings.require("dart_api_key"),
  #   Neo4j 사용 기능(F-09 GraphLoader, F-11 GraphService, F-12, F-28 neo4j 테스트 등)은 생성자에서
  #   settings.require("neo4j_uri", "neo4j_user", "neo4j_password"), LLM 기능(F-15, F-18)은 require("anthropic_api_key"),
  #   [v0.2.10] 공정위 기능(F-07 FtcClient)은 require("data_api_key").
  #   모듈 import 시점이 아니라 객체 생성 시점에 검사한다.
  # common/ids.py  [v0.2.1, D-46] 0.4절 해시 ID 규칙의 유일한 구현. 다른 모듈은 sha1을 직접 조립하지 않는다.
  def make_id(prefix: str, *parts: str) -> str      # prefix + ":" + sha1("|".join(parts))[:16]
  def make_relation_id(rel_type: str, src_id: str, dst_id: str, basis_date: date,
                       share_class: str | None, primary_evidence_id: str,
                       merge_key: str | None = None) -> str
      # [v0.2, CR-02] make_id("rel", rel_type, src_id, dst_id, basis_date.isoformat(), share_class or "", primary_evidence_id)
      # [v0.2.12, CR-20] (D-254 반영, 2026-12-09) 옛 시그니처 ~~`..., primary_evidence_id: str) -> str`~~ 에 선택 인자 merge_key 추가.
      #   merge_key None 또는 "" → 위 6개 값 공식 그대로(해시 입력 문자열 동일 — M1·DART_API·FTC·기존 호출처 3곳 ID 불변).
      #   값이 있으면 7번째 부분: make_id("rel", ..., primary_evidence_id, merge_key). merge_key는 llm_merge_key()로만 만든다.
  def llm_merge_key(amount_orig, currency: str | None, creditor_name: str | None,
                    start_date: date | None, end_date: date | None) -> str
      # [v0.2.12, CR-20] (D-254 반영, 2026-12-09) F-16 CR-14 병합 키 중 ID에 없는 5개 필드의 정규 문자열
      #   = json.dumps([a, c, n, s, e], ensure_ascii=False, separators=(",", ":")). 칸 정규화(상세 docs/specs/T-83.md S3):
      #   amount_orig None → "", int·float·Decimal → Decimal(repr(float(x))).normalize()를 지수 없는 문자열로(0·-0 → "0";
      #   100·100.0·Decimal("100") → "100", 1.5e8 → "150000000"), bool → TypeError, NaN·inf → ValueError /
      #   currency·creditor_name None → "", str은 그대로(가공 없음 — 정규화는 F-16 몫) / 날짜 None → "", date → isoformat()
      #   (datetime·문자열은 TypeError). 모든 칸이 비어도 '["","","","",""]'(빈 문자열 아님) → F-16 LLM 관계는 늘 7개 값 공식
  def make_anonymous_id(reporter_corp_code: str, name_raw: str) -> str
      # [v0.2, CR-06] "ANO:" + sha1(reporter_corp_code + name_raw)[:12]  (UNR:/PER:와 같은 12자리 규칙)
  def make_evidence_id(source_type: str, rcept_no: str | None, api_endpoint: str | None,
                       doc_locator: str | None, snippet: str | None) -> str
      # [v0.2.1] make_id("ev", source_type, rcept_no or "", api_endpoint or "", doc_locator or "", snippet or "")  (filer_id 미포함)
  def make_unresolved_id(name_raw: str) -> str      # [v0.2.1] "UNR:" + sha1(normalize_corp_name(name_raw))[:12]
  def make_person_id(reporter_corp_code: str, name: str) -> str   # [v0.2.1] "PER:" + sha1(reporter_corp_code + name)[:12]
  def make_path_id(relation_ids: list[str]) -> str  # [v0.2.1] make_id("path", *relation_ids) — 경로 순서 그대로(정렬하지 않음)
  def normalize_corp_name(name: str) -> str
      # [v0.2.1, D-47] 매칭 키 겸 UNR: 해시 입력. 규칙(이것만): NFKC(전각→반각, ㈜→(주)) → 모든 공백 제거
      #   → (주)/[주]/주식회사 제거 → casefold(영문 소문자). (유)/유한회사/(재)/재단법인 등 다른 법인 형태는 제거하지 않는다.
      #   이 함수를 바꾸면 UNR: ID가 바뀌어 전체 재적재가 필요하다(D-40). F-08의 추가 정규화는 F-08 자체 함수로(F-08 절).
  # common/io.py
  def write_jsonl(path: Path, records: Iterable[BaseModel]) -> int
  def read_jsonl(path: Path, model: type[T]) -> Iterator[T]
  ```
  - `tests/fixtures/mini_graph/{entities,relations,evidence,events,financials}.jsonl`: 가상 기업 15~20개, 모든 RelType, 3홉 경로, 시점이 다른 동일 관계(as_of 검증용) 포함. **실제 기업명 사용 금지**(가상명).
  - [v0.2] 픽스처의 HOLDS_SHARES 부분은 **`ontology/examples.ttl`의 지분 구조를 그대로 JSONL로 옮긴다**(이미 가상명·가상 corp_code `9999xxxx`·가상 접수번호이며, `ontology/cq_queries/*.expected.json`이 이 구조 기준이라 F-28/F-10 대조에 재사용 가능). 반드시 포함할 케이스:
    1. **시점이 다른 스냅샷**: 같은 (src, dst)의 FY2022(2023-03 접수)와 FY2025(2026-03 접수) 관계 — as_of 2023-12-27과 최신에서 결과가 달라야 함
    2. **평행 출처**: 같은 사실을 출자 회사의 타법인출자현황(share_class 없음)과 피출자 회사의 최대주주현황(COMMON)이 각각 보고(예: 라온홀딩스→가온전자)
    3. **처분 지분**: FY2022에만 있고 FY2025 보고서에 없는 출자(예: 나래화학→바다에너지) — F-09가 계산한 valid_to로 최신 as_of에서 사라져야 함
    4. **FUZZY 신뢰도**: 정형 API 관계지만 엔터티 해소가 FUZZY라 confidence 1.0 미만(예: 0.93)
    5. **보통주·우선주 동시 보유**: 같은 주주·같은 보고서의 COMMON/PREFERRED 2행(relation_id가 달라야 함, CR-02 회귀 케이스)
    6. 최대주주 본인(LARGEST_SHAREHOLDER)·특수관계인(RELATED_PARTY) 개인 주주, 미해소(UNR) 해외 법인, 신규 출자(FY2025에만)
  - 픽스처 관계 JSONL에는 `valid_to`를 넣지 않는다(F-09가 계산). examples.ttl의 `kg:validTo` 값은 F-09 테스트의 기대값으로 쓴다.
  - [v0.2.1, D-49] **픽스처 ID는 해시 규칙 예외**: 픽스처의 `relation_id`·`evidence_id`는 `ids.make_*` 해시가 아니라 examples.ttl의 값을 그대로 쓴다(CQ 기대 결과 재사용 목적). 단 픽스처 내 중복 0건·참조 무결성(관계의 evidence_ids가 evidence.jsonl에 존재)은 지킨다. 어떤 기능 코드도 "ID가 해시 형식"이라고 가정해 파싱·재계산하면 안 되며, `ids.py` 단위 테스트의 기대값으로 픽스처 ID를 쓰지 않는다.
  - examples.ttl에 없는 M2 RelType(GUARANTEES 등)·Event·FinancialFact는 가상명으로 추가 작성(examples.ttl M2 골격 예시 참고).
  - `.env.example`: 변수 이름만, 값 없음.
  - [v0.2.7, M2, D-161 (1)(2)(3)] **M2 환경 설정 확장**(M1 코드는 바꾸지 않는다. 각 M2 기능 캔버스에서 F-00 변경으로 함께 처리):
    - **공정위 기업집단포털 키**: `Settings`에 `SecretStr | None = None` 필드 1개 추가(F-07 전용). [v0.2.10, D-189 확정] 환경변수 **`DATA_API_KEY`**, 필드 **`data_api_key`**(pydantic-settings 기본 이름 대응, alias 없음 — 구현 T-62, ec46610). F-07은 생성 시점에 `require("data_api_key")`로 검사한다. `.env.example`에 이름만 추가, `repr`/로그 비노출 테스트 대상에 포함. 키 검사 패턴(`commit-keycheck`) 추가는 오케스트레이터 몫.
    - **Anthropic 키**: 기존 `anthropic_api_key`(env `ANTHROPIC_API_KEY`)를 그대로 쓴다. 현재 미설정 — 사용자가 발급해 `.env`에 직접 넣는다(에이전트는 값을 보지 않음). F-15·F-18은 생성 시점 `require("anthropic_api_key")`(기존 규칙).
    - **LLM 예산 상한**: M2 전체 **$300**(D-161 (2)). 실행별 상한은 F-15 `--budget-usd`, 누적 상한·50% 알림 기준을 어디에 둘지(설정 필드 또는 비용 리포트 누적값)는 F-15 캔버스에서 정한다. ~~사용자는 Anthropic Console 월 지출 한도를 같은 금액으로 설정한다(이중 방어).~~ [v0.2.10] Console 월 지출 한도는 설정하지 않는다(D-192) — 실행 규칙은 F-15 "비용 통제" 항목.
    - 추출 모델 ID는 설정값(F-15 `--model`)으로 고정 기록한다. ~~후보 Haiku 5.5·Sonnet 5.5(정답셋 비교), Opus 5.5는 둘 다 미달일 때만(D-161 (1)).~~ [v0.2.11] **(D-237 반영, 2026-12-09)** 기본 모델 = **Haiku 5.5**. SC-07·08 미달일 때만 Sonnet 5.5(사용자 승인 뒤), Opus 5.5는 Sonnet도 미달일 때만. `--model` 필수·기본값 없음은 그대로(설정에 기본 모델 필드를 두지 않음), 실제 모델 ID는 T-79 사전 비용 보고 때 pm이 확정. 예산 상한 $300·누적 $150 알림 불변, 배정은 F-15 "비용 통제" 참조.
  - [v0.2.9, M2, CR-12~CR-16] **M2 데이터 계약 확장**(M1 필드·ID 공식·기존 함수 불변, 새 필드는 모두 기본값이 있는 선택 필드 — M1 JSONL을 그대로 읽을 수 있어야 함):
    - `models.py`: 0.4의 `AmountBasis`·`EnhancementType`·`GroupCategory` Literal, `Entity.controlling_person_name`·`group_category`, `Evidence.section_id`·`source_text_sha1`, `FinancialFact.fact_id`, 새 모델 `ExtractionActivity`. `Relation.props`는 dict 그대로(M2 키 검사는 F-16 생성 측과 F-09 적재 전 검사가 한다).
    - `ids.py` 함수 3개 추가(0.4 해시 규칙의 유일한 구현, 직접 sha1 조립 금지):
      ```python
      def make_fact_id(entity_id: str, fiscal_year: int, account: str, fs_div: str) -> str
          # [CR-15] make_id("fin", entity_id, str(fiscal_year), account, fs_div)  → "fin:" + 16 hex
      def make_extraction_id(model_id: str | None, prompt_version: str | None, pipeline_version: str,
                             rule_version: str | None = None) -> str
          # [CR-14] make_id("ext", model_id, prompt_version, pipeline_version)  → "ext:" + 16 hex
          # [v0.2.22, CR-22] rule_version이 없으면 위 공식 그대로(기존 ID 불변). 있으면 해시 입력 끝에 더한다:
          #   make_id("ext", model_id or "", prompt_version or "", pipeline_version, rule_version)
          #   값에 "|"가 있으면 ValueError(spec 17.4)
      def make_group_id(ftc_group_code: str | None, group_name: str | None = None) -> str
          # [CR-16] 코드가 있으면 "GRP:" + 코드(해시 아님), 없으면 "GRP:NAME-" + sha1(normalize_corp_name(group_name))[:12]
          #   둘 다 없거나 빈 문자열이면 ValueError
      ```
    - **픽스처 M2 행**(`tests/fixtures/mini_graph/`): `ontology/examples_m2.ttl`의 M2 가상 시나리오(보증 4·신용보강 2·거래 3·소속 6·재무 18·추출 활동 2)를 JSONL로 옮겨 CQ-10~17 `expected.json`을 F-28/F-10 대조에 재사용한다(M1 부분과 같은 방식, D-49 ID 예외 그대로). 새 파일 `extraction_activities.jsonl`. 기존 M2 행은 다음으로 고친다: `enhancement_type` 한글("책임준공" 등) → 영문 코드, LLM 관계에 `extraction_id`, DART_DOC 근거에 `section_id`·`source_text_sha1`, FTC 근거 `api_endpoint` = `affiliationCompSttusList`(옛 "affiliateList" 대체), FinancialFact에 `fact_id`. M1 부분(`examples.ttl` 대응 행)은 바꾸지 않는다.
- **완료 조건**:
  - [ ] 모든 모델에 직렬화 왕복(JSON→모델→JSON) 테스트 통과
  - [ ] `Relation(evidence_ids=[])` 생성 시 검증 오류
  - [ ] [v0.2] `make_relation_id`: share_class만 다른 두 입력(COMMON/PREFERRED)이 서로 다른 ID, share_class None과 "" 이 같은 ID
  - [ ] [v0.2] 픽스처가 위 6개 케이스를 모두 포함하고, 픽스처 내 relation_id 중복 0건
  - [ ] [v0.2] 픽스처의 DART 근거 Evidence 전부 `filer_id` 보유
  - [ ] `normalize_corp_name("(주)한국 전자 ")== normalize_corp_name("주식회사 한국전자")` 등 정규화 케이스 20개 이상 테스트
  - [ ] `Settings`의 `repr`/로그에 키 값이 노출되지 않음 테스트
  - [ ] 픽스처가 모든 모델 검증 통과
  - [ ] [v0.2.1, D-45] 환경변수·.env가 전혀 없어도 `get_settings(env_file=None)`이 성공(모든 외부 접속 값 None)
  - [ ] [v0.2.1, D-45] `require("neo4j_uri", "neo4j_password")`가 누락 시 `MissingSettingError`, 메시지에 `NEO4J_URI`·`NEO4J_PASSWORD` 이름 포함, 다른 필드에 넣어 둔 비밀값 문자열은 메시지에 없음. 값이 다 있으면 예외 없음
  - [ ] [v0.2.1, D-46] `make_evidence_id`/`make_unresolved_id`/`make_person_id`/`make_path_id`가 0.4 주석 공식과 같은 값(직접 계산한 sha1과 비교), None 인자는 빈 문자열과 같은 ID, `make_path_id`는 순서가 다르면 다른 ID
  - [ ] [v0.2.1, D-47] `normalize_corp_name`: 영문 대소문자만 다른 이름이 같은 키, "(유)가나"와 "가나"는 다른 키
  - [ ] [v0.2.9, M2] `make_fact_id`·`make_extraction_id`·`make_group_id`가 0.4 공식과 같은 값(직접 계산한 sha1과 비교), `make_group_id`: 코드 있으면 `GRP:`+코드, 코드 없으면 `GRP:NAME-`+12 hex이고 "(주)가나그룹"·"가나그룹"이 같은 ID, 둘 다 없으면 ValueError
  - [ ] [v0.2.9, M2] M1 픽스처·M1 JSONL(새 필드 없음)이 새 모델로 그대로 읽히고 직렬화 왕복이 같다(하위호환), 기존 `ids` 함수 결과 불변
  - [ ] [v0.2.12, CR-20] (D-254 반영, 2026-12-09) `tests/common/test_ids_merge_key.py`(T-83 캔버스 S5): ① `merge_key` 생략 = `None` = `""` 세 ID가 같고 6개 값 공식 직접 계산값과 같음 ② 같은 6개 값에 채권자만·금액만·통화만·시작일만·종료일만 다른 `llm_merge_key` 5쌍 → ID 모두 다름 ③ 같은 키 → 같은 ID ④ `llm_merge_key(100, …) == llm_merge_key(100.0, …) == llm_merge_key(Decimal("100"), …)` ⑤ 금액 정규화 예시 6개 ⑥ 채권자 이름에 `|`·`,`·`"`·한글 — 다른 이름이면 다른 키, `json.loads`로 원래 칸 복원 ⑦ 모든 칸 None → `'["","","","",""]'`, 이 키를 넣은 ID ≠ 인자 생략 ID ⑧ 오류 입력(bool·NaN·inf 금액, 문자열·`datetime` 날짜, 숫자 통화) → 지정 예외 ⑨ ID 형식 `^rel:[0-9a-f]{16}$`. 그리고 (S6) 기존 `tests/common/test_ids.py`·`test_ids_qa.py`·`test_fixtures.py`·`test_fixtures_m2.py`가 수정 없이 통과(M1·FTC·픽스처 ID 불변)
  - [ ] [v0.2.9, M2] 픽스처 M2 행: 신용보강 `enhancement_type` 전부 영문 코드, LLM 관계 전부 `extraction_id`(가리키는 `extraction_activities.jsonl` 행 존재), 그 밖 method 관계에는 없음, LLM 관계 근거 전부 DART_DOC + `section_id` + `source_text_sha1`(40 hex) + snippet, FTC 근거 `api_endpoint` ∈ {`appnGroupSttusList`, `affiliationCompSttusList`}, KRW 아닌 금액에 `amount_krw` 없음, FinancialFact 전부 `fact_id`
  - [ ] [v0.2.22, CR-22] `make_extraction_id`: 경로 A·B·C의 값이 0.4 공식과 같고(직접 계산한 sha1과 비교), `rule_version`을 생략하면 예전 ID와 같으며, 값에 `|`가 있으면 `ValueError`. `ExtractionActivity`는 0.4의 세 조합만 통과하고 그 밖은 검증 오류. 픽스처에는 규칙 관계를 더하지 않는다(spec 17.11 권고, 위 픽스처 AC는 그대로)

### F-01 DART API 클라이언트 (M1, Must)

- **설명**: DART OpenAPI 호출 공통 계층. 키 주입, 재시도, 요청 한도 관리, 원본 응답 캐시.
- **입력**: 엔드포인트명, 파라미터 dict
- **출력/인터페이스**:
  ```python
  class DartClient:
      def __init__(self, settings: Settings, cache_dir: Path, daily_limit: int = 19000, min_interval_s: float = 0.1): ...
      def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict
          # 예: endpoint="otrCprInvstmntSttus" → https://opendart.fss.or.kr/api/otrCprInvstmntSttus.json
          # status "000" → dict 반환, "013"(데이터 없음) → {"status":"013","list":[]} 반환(예외 아님)
          # "020"(한도 초과) → DartRateLimitError, "010/011/012" → DartAuthError, 기타 → DartApiError
      def get_binary(self, endpoint: str, params: dict, use_cache: bool = True) -> bytes   # corpCode.xml, document.xml (ZIP)
      def usage_today(self) -> int
  ```
  - 캐시 경로: `data/raw/dart/{endpoint}/{sha1(정렬된 params, 키 제외)}.json|.zip`, 메타(요청 시각, 상태코드) 함께 저장
  - 일일 호출 수를 `data/cache/dart_usage.json`에 기록, `daily_limit` 도달 시 `DartRateLimitError` (DART 공식 한도는 일 약 20,000건, 여유분 확보)
- **완료 조건**:
  - [ ] HTTP 모킹 테스트: 000/013/020/010/5xx 각 분기 동작
  - [ ] 5xx·타임아웃 시 지수 백오프 최대 3회 재시도
  - [ ] 캐시 적중 시 네트워크 호출 0회
  - [ ] 로그·캐시 메타·예외 메시지에 `crtfc_key` 값 미포함 테스트
  - [ ] (수동, 키 필요) 실제 `company.json` 1건 호출 성공 기록

### F-02 기업 마스터 수집 (M1, Must)

- **설명**: `corpCode.xml`(전체 고유번호) + 상장사 `company.json`(기업개황) → `Entity`.
- **인터페이스**:
  ```python
  def fetch_corp_codes(client: DartClient) -> list[dict]        # corp_code, corp_name, stock_code, modify_date
  def fetch_company_profiles(client: DartClient, corp_codes: list[str]) -> Iterator[dict]
  def build_entities(corp_codes: list[dict], profiles: Iterable[dict]) -> Iterator[Entity]
  # CLI: python -m kgraph.ingest.dart.corp_master --listed-only
  #   [v0.2.2] --listed-only = corpCode.xml에서 종목코드(stock_code, [0-9A-Z]{6})를 가진 법인만 Entity화하고 기업개황을 호출.
  #   "현재 상장"이 아니라 "종목코드 보유" 기준이므로 corp_cls E(상장폐지·SPAC·리츠·외국법인 등)도 포함된다(실데이터 4,023 = Y/K/N 2,770 + E 1,253).
  #   종목코드 판정은 영숫자 6자리 정규식으로 한다(숫자 전용 검사 금지).
  ```
  - 출력: `data/normalized/entities/dart_master.jsonl`, `data/normalized/evidence/dart_master.jsonl`
  - market: 기업개황 `corp_cls`(Y=KOSPI, K=KOSDAQ, N=KONEX, E=기타) 매핑
  - 비상장 법인은 corpCode 정보만으로 Entity 생성(개황 호출은 상장사만; 호출 수 절약)
- **완료 조건**:
  - [ ] 종목코드 보유 corp_code 전원이 Entity로 생성 (SC-01 근거 수치 출력 — [v0.2.2, D-61] 분모는 corp_cls ∈ {Y,K,N}, E는 별도 집계)
  - [ ] 각 Entity에 기업개황 evidence 1개(source_type=DART_API, api_endpoint="company", filer_id=해당 corp_code [v0.2, CR-05])
  - [ ] 재실행 시 동일 결과(결정론), 증분 실행 시 이미 받은 개황은 캐시 사용

### F-03 지분 데이터 수집 (M1, Must)

- **설명**: 정기보고서 주요정보 중 **타법인 출자현황**(`otrCprInvstmntSttus`)과 **최대주주 현황**(`hyslrSttus`)을 사업연도별로 수집해 `HOLDS_SHARES` 관계 후보를 만든다. 상대방 식별은 F-08에 맡기고, 여기서는 원문 이름을 보존한다.
- **입력**: 상장사 corp_code 목록, `bsns_year`, `reprt_code`(기본 11011=사업보고서)
- **인터페이스**:
  ```python
  def fetch_investments(client, corp_code: str, bsns_year: int, reprt_code: str = "11011") -> list[dict]
  def fetch_major_shareholders(client, corp_code: str, bsns_year: int, reprt_code: str = "11011") -> list[dict]
  def to_raw_relations(rows: list[dict], kind: Literal["investment", "major_shareholder"],
                       corp_code: str, bsns_year: int) -> Iterator[RawRelation]
  class RawRelation(BaseModel):          # F-08 입력 포맷
      rel_type: RelType
      src_ref: EntityRef
      dst_ref: EntityRef
      props: dict
      basis_date: date
      disclosed_at: date
      evidence: Evidence
  class EntityRef(BaseModel):
      corp_code: str | None              # 이미 알면
      name_raw: str
      kind_hint: EntityKind | None       # 최대주주의 개인/법인 구분 등
  # CLI: python -m kgraph.ingest.dart.ownership --year 2025 [--corp 00000000]
  ```
  - 출력: `data/normalized/raw_relations/ownership_{year}.jsonl`
  - 숫자 문자열("1,234", "-") 정규화, 지분율은 % 실수
  - `disclosed_at`은 응답의 `rcept_no` 앞 8자리(접수일)에서 도출
  - 최대주주현황의 "계" 행, 합계 행은 관계로 만들지 않음
  - [v0.2, CR-05] Evidence는 (보고서, API) 단위 1개(evidence_id 해시에 doc_locator·snippet이 비어 있으므로 같은 보고서 행들이 공유). `filer_id` = 조회한 `corp_code`(제출 회사). 타법인출자현황은 filer = src(출자자), 최대주주현황은 filer = dst(피출자 회사)
  - [v0.2, CR-01] 최대주주현황 행의 props:
    - `share_class`: `stock_knd` 정규화(보통주·의결권 있는 주식 → COMMON, 우선주 → PREFERRED, 그 밖 → OTHER). 매핑 표는 `config/share_class_map.yaml`로 두고 실데이터 표본으로 확정(`04_ontology_spec.md` 11장 미확인 사항)
    - `holder_role`: `relate`가 최대주주 본인을 뜻하면 LARGEST_SHAREHOLDER, 그 외 RELATED_PARTY. 판정 규칙은 실데이터 `relate` 값 분포를 보고 확정해 `config/holder_role_map.yaml`로 둔다
    - `holder_relation_raw`: `relate` 원문 그대로
    - 타법인출자현황 행은 세 키 모두 넣지 않는다(None). [v0.2.3] 피출자명의 종류 표기 → share_class는 F-03이 아니라 F-08이 채운다(D-75)
  - [v0.2] 같은 주주의 보통주·우선주는 별도 RawRelation 2개(합치지 않음)
  - [v0.2.3, D-80] **최대주주현황 원천 행 전처리**(`ontology/neo4j_mapping.md` 2.7, yaml 키 `ditto_marks`·`fallback_first_row_if_none` — yaml은 architect 확정본을 읽기만 한다). 같은 rcept_no 안, API 응답 순서 기준:
    1. ditto 표기(`"`, `〃`, `//` 등 yaml 목록, 공백 제거 후 완전 일치): `nm`이 ditto → 앞 행의 `nm`·`relate`를 물려받음 / `stock_knd`가 ditto → 앞 행 원문 `stock_knd`로 분류 / `relate`만 ditto(nm은 다름) → 물려받지 않고 RELATED_PARTY(앞 행이 "본인"이어도). `holder_relation_raw`는 ditto 원문 그대로. 첫 행이 ditto면 원문대로 분류하고 리포트
    2. 열 어긋남: `nm`(공백 제거)이 주식 종류 단어(`보통주`, `보통주식`, `우선주`, `우선주식`, `종류주식`)와 완전 일치하면 그 행은 관계로 만들지 않고 건너뜀(skip 사유 `column_shift`, 리포트)
    3. LARGEST 0명 보고서 fallback: 매핑 표로 판정한 뒤 보고서에 LARGEST가 0명이면, 첫 행 주주(정규화 이름이 같은 행 전부)의 행별 지분율 최댓값이 보고서 안 최댓값과 같을 때만 그 주주를 LARGEST_SHAREHOLDER로 한다. 아니면 0명 그대로. fallback 행도 같은 값을 쓰고 별도 속성으로 구분하지 않는다(리포트 목록으로 추적)
- **완료 조건**:
  - [ ] 응답 샘플(픽스처) 기반 파싱 테스트: 숫자·결측·합계 행 처리
  - [ ] 모든 RawRelation에 rcept_no·filer_id 포함 evidence
  - [ ] [v0.2] 최대주주현황 RawRelation 전부 share_class·holder_role 보유, 보통주·우선주 동시 보유 행이 2개로 유지되는 테스트
  - [ ] [v0.2] 실데이터 `stock_knd`·`relate` 값 빈도표 리포트(매핑 미적용 값 목록 포함)
  - [ ] [v0.2.2] 실행 리포트에 다음 3항목 포함(나오면 architect에 전달): (1) `share_class_map`·`holder_role_map` **매핑 미적용 값** 목록(D-66, D-67 — architect가 spec 부록 A/B 값만 추가), (2) **LARGEST_SHAREHOLDER 0명 보고서** 목록(보고서당 복수 LARGEST는 정상, D-67), (3) **정기 제출 기간(다음 해 2~4월) 밖 접수 보고서** 수·목록(rcept_no, corp_code, bsns_year, 접수일 — 정정본 추정, D-70·T-35 입력)
  - [ ] [v0.2.3, D-80] 전처리 단위 테스트: ditto 3종(nm ditto → 앞 행 nm·relate 승계, stock_knd ditto → 앞 행 값, relate만 ditto → RELATED_PARTY), 첫 행 ditto, `column_shift` 건너뛰기, LARGEST fallback 적용/미적용(첫 행 ≠ 최대 지분이면 0명 유지), spec 부록 A.2·B.2 추가 값 분류
  - [ ] [v0.2.3, D-80] 실행 리포트에 `largest_inferred_reports`(fallback 적용 보고서 목록: rcept_no, corp_code, 지정된 주주명)와 `reports_without_largest`(fallback 후에도 0명인 보고서)를 **둘 다** 기록, `column_shift` 건너뛴 행 수·보고서 목록 기록
  - [ ] [v0.2.3, D-80] 원응답 캐시로 FY2025·FY2022 산출물 재생성 시 architect 재계산 수치 재현: LARGEST 0명 보고서 FY2025 2·FY2022 4, stock_knd 매핑 미적용 16·1행(다르면 차이 원인을 리포트에 기록). 재생성은 DART 호출 0(실행 전후 사용량 기록)
  - [ ] 실행 리포트: 대상 회사 수, 데이터 반환 회사 수, 013(데이터 없음) 회사 수, 오류 수 (SC-02 근거)
  - [ ] [v0.2.5, D-109 R-1] **범위 밖 지분율**: 원천 지분율이 0~100 밖이면 그 행의 `share_ratio`를 None으로 두고 관계는 그대로 낸다(`neo4j_mapping.md` 2.3 v0.1.3). 실행 리포트에 건수(`anomalies.ratio_out_of_range`)와 행 목록 `ratio_out_of_range_rows`(corp_code, rcept_no, API, 원문 이름, 원문 값)를 기록. 단위 테스트: 범위 밖 값 → None + 목록 1행, 0·100 경계값은 유지 (구현 T-43)
  - [ ] [v0.2.5, D-108] **SC-02 분모 지표**: 실행 리포트에 `corps_with_actual_investment_rows` = 타법인출자현황에서 **실제 투자 행**(피출자 이름이 "-"·합계·빈 값 등이 아닌 행) 1개 이상 제출한 회사 수(PRD SC-02 분모, 판정 규칙은 `scripts/t34_sc02_gap.py`와 같게). 기존 `corps_with_investment_rows`는 이름을 유지하고 의미를 "API 행 1개 이상 회사 수('-'·합계 행 포함)"로 리포트·코드 주석에 명시 (구현 T-43)
  - [ ] 한도 오류 시 중단 지점부터 재개 가능(진행 상태 파일)

#### F-03 M2 확장 — C-6 수집 매니페스트·FY2021/2023/2024 확장 수집 [v0.2.8, T-51]

- **근거**: D-151 C-6(회사·엔드포인트·사업연도별 정상/빈 결과/미대상/실패 기록, valid_to 열림 해석에 사용), D-153 (b) ①+④(매니페스트로 원인 분류한 뒤 표시·규칙 변경 결정), D-150 (2), `docs/03_milestones.md` v0.1.4 M2 "F-03 확장"·C-5·C-6, D-164 (1)(3)(4), D-166 (1). 구현 T-52, 수집 실행 T-53, 재적재 T-54.
- **경계(R5)**: 매니페스트는 **수집 기록**이다. 그래프 스키마·`neo4j_mapping.md`·적재 규칙(`valid_to` 계산, 0.5절·F-09)을 바꾸지 않고 그래프에 적재하지도 않는다. 열린 FY2022 관계의 표시(API·UI)나 규칙 변경은 아래 원인 분류 리포트가 나온 뒤 **별도 결정**(D-153 (b))이다. 구현 중 매핑·스키마 변경이 필요해 보이면 멈추고 pm에 보고한다.

**(1) 매니페스트 단위·상태 (R1)**

- 단위: `(corp_code, endpoint, bsns_year, reprt_code)`마다 **정확히 1행**. `endpoint ∈ {"otrCprInvstmntSttus", "hyslrSttus"}`, M2의 `reprt_code`는 `"11011"`(사업보고서)만.
- 행 집합: 그 연도 **유니버스 U**(수집에 쓴 `dart_master.jsonl`의 종목코드 보유 법인 전부, M1 기준 4,023사 — `t18a_report.md`) × 2 엔드포인트. 그 연도 대상 집합 T(아래 (3))에 없는 회사도 `NOT_TARGET` 행으로 남긴다. 그래야 다른 연도 관계와 (filer, endpoint)로 항상 조인된다.
- 상태(5종, R1의 최소 4종 + 기존 호출 생략 규칙):

  | status | 뜻 | 판정 |
  |---|---|---|
  | `OK` | 정상 수집 | DART `000`이고 응답 `list` 행 1개 이상(합계·`-` 행 포함). `relation_rows = 0`이어도 OK(= "정상 무행" — `-`·합계 행만 제출) |
  | `EMPTY` | 빈 결과 | DART `013`. `000`인데 `list`가 비면 `EMPTY`로 두고 `dart_status="000"` 그대로 기록 |
  | `NOT_TARGET` | 미대상 | 회사가 U에는 있으나 그 연도 T 밖. 호출하지 않음 |
  | `SKIPPED` | 호출 생략 | `otrCprInvstmntSttus`만 해당. 같은 회사 `hyslrSttus`가 `EMPTY`라 기존 규칙(T-16, "최대주주현황 013이면 타법인출자 호출 생략")으로 부르지 않음. `reason="hyslr_013"`. 원인 분류에서는 `EMPTY`와 같은 원인군으로 본다 |
  | `FAILED` | 실패 | 그 밖 전부. `error_kind ∈ {RATE_LIMIT(020), DAILY_CAP(설정 상한 도달), AUTH(010~012), API(그 밖 status), NETWORK(5xx·타임아웃 재시도 소진), CACHE_MISS(캐시 전용 재생성에서 캐시 없음)}`. 같은 회사 `hyslrSttus`가 `FAILED`라 부르지 못한 투자 행도 `FAILED`(같은 `error_kind`, `reason="hyslr_failed"`). 상한·020으로 중단돼 아직 처리하지 못한 대상 회사의 행은 `FAILED`(중단 원인 `error_kind`, `attempts=0`)로 써서 행 수 불변식을 지킨다 — 재개로 0이 돼야 완료 |

- 행 형식 [제안 — 필드 이름은 T-52 캔버스에서 확정, 의미는 고정]:
  ```python
  ManifestStatus = Literal["OK", "EMPTY", "NOT_TARGET", "SKIPPED", "FAILED"]
  class ManifestRow(BaseModel):          # JSONL 1줄 = 1행
      manifest_version: Literal["1"] = "1"
      target_set_id: str                 # 예: "stock_code_all@<dart_master md5 앞 8자리>", "markets_YKN@<md5 앞 8자리>"
      corp_code: str
      stock_code: str | None
      corp_cls: str | None               # 매니페스트 생성 시 dart_master 값(Y/K/N/E) — "현재" 시장이지 그 연도 시장이 아님
      endpoint: Literal["otrCprInvstmntSttus", "hyslrSttus"]
      bsns_year: int
      reprt_code: str
      status: ManifestStatus
      dart_status: str | None            # 응답 status 원문("000","013","020"…), 호출 없으면 None
      reason: str | None                 # NOT_TARGET "not_in_target_set", SKIPPED "hyslr_013", FAILED는 error_kind와 같은 값
      error_kind: str | None             # FAILED일 때만
      error_message: str | None          # 예외 메시지(crtfc_key 값 미포함 — F-01 규칙)
      attempts: int                      # 실제 네트워크 요청 수(재시도 포함). NOT_TARGET·SKIPPED·캐시 적중 = 0
      rcept_nos: list[str]               # 응답 행 rcept_no 고유값 오름차순(정정본 등 복수 가능), 없으면 []
      source_rows: int                   # 응답 list 길이
      relation_rows: int                 # 이 응답에서 만든 RawRelation 수
      skipped_rows: dict[str, int]       # 건너뛴 사유별 행 수(total_row, empty_name, column_shift 등 기존 리포트 사유)
      called_at: datetime | None         # 원응답을 받은 시각(캐시면 캐시 메타의 요청 시각, KST ISO 8601). 호출 없으면 None
      from_cache: bool                   # 이번 실행에서 캐시로 응답을 얻었으면 true
  ```
- 출력 경로 [제안]: `data/normalized/manifests/ownership_{year}.manifest.jsonl`(정렬: corp_code, endpoint) + `ownership_{year}.manifest_summary.json`(엔드포인트 × status 건수, `error_kind`별 건수, `target_set_id`·U 크기·T 크기, 실행 시작·종료 시각, `dart_usage_before`·`dart_usage_after`(`data/cache/dart_usage.json`의 date·count 그대로), 네트워크 호출 수, 캐시 적중 수, `interrupted`, `partial`(`--corp` 단일 실행 등 U 일부만 처리한 경우 true — 공식 매니페스트 아님)).
- 생성 방식: 회사별 진행 상태(`ownership_{year}.parts/{corp}.meta.json`)에 엔드포인트별 위 값을 함께 남기고, 매니페스트는 그 meta로 만든다(재개·캐시 재생성 모두 같은 경로). 기존 산출물(`ownership_{year}.jsonl`, `report.json`)의 내용·형식은 바꾸지 않는다.
- `attempts`·`called_at`·`from_cache`를 얻으려면 F-01 `DartClient`가 이 값을 알려 줘야 할 수 있다. F-01의 기존 동작(재시도·캐시·한도·예외)은 바꾸지 않고 정보만 노출하는 범위로 하며, `src/kgraph/ingest/dart/client.py`를 소유 파일에 넣을지는 T-52 캔버스에서 pm이 정한다.

**(2) 기존 연도 매니페스트와 열린 FY2022 관계 원인 분류 (R2)**

- FY2022·FY2025 매니페스트는 원응답 캐시(`--from-cache`, `CacheOnlyClient`)로 다시 만든다. **DART 호출 0**(실행 전후 `dart_usage.json` 같음). T는 M1 수집과 같게 — FY2022 = 종목코드 보유 전체, FY2025 = `--markets KOSPI,KOSDAQ,KONEX`(Y/K/N, `t18a_report.md` 재현 조건). 그래서 FY2025의 corp_cls E 회사는 `NOT_TARGET`이다.
- 재생성은 별도 출력 디렉터리에서 하고, 그때 나온 `ownership_{2022,2025}.jsonl`이 현재 파일과 md5가 같아야 한다(현재 파일·`resolve_report.csv`를 덮어쓰지 않는다 — C-4 해소기 고정, D-164 (2)).
- **열린 관계 정의**: F-09 `valid_to` 규칙(0.5절·매핑 6장 v0.1.3)을 **오프라인으로 재현**한다 — 관계의 범위 키 `(filer_id, api_endpoint, rel_type)`(primary evidence 기준)에 (basis_date, rcept_no) 순서로 뒤에 오는 "관계 1개 이상 있는 보고서"가 없으면 열림. 입력은 `data/normalized/relations/ownership_{2022,2025}.jsonl`과 근거 파일(Neo4j 불필요). F-09 코드를 고치지 않는다.
- **원인 분류**: 열린 FY2022 관계마다 FY2025 매니페스트의 같은 `(filer_id, endpoint)` 행으로 분류한다.

  | 분류 | FY2025 매니페스트 | 해석(구분 못 하는 것 포함) |
  |---|---|---|
  | A 미대상 | `NOT_TARGET` | FY2025 수집 대상 밖(현재 corp_cls E: 상장폐지·SPAC·리츠·외국법인 등, 서로 구분 불가) |
  | B 빈 결과 | `EMPTY` 또는 `SKIPPED` | 013 — 미제출과 "해당 표 없음" 구분 불가 |
  | C 실패 | `FAILED` | 수집 실패(재생성에서는 `CACHE_MISS`가 대부분일 것) |
  | D 정상 무행 | `OK`, `relation_rows = 0` | 제출했으나 `-`·합계 행만 |
  | E 근거 있는데 열림 | `OK`, `relation_rows ≥ 1` | 수집 뒤 단계(해소·합산·자기 루프 제거 등)에서 FY2025 관계가 빠졌거나 재현 불일치 — 목록으로 조사 |
  | F 매니페스트 행 없음 | 없음 | filer가 U 밖 |

- **분류 리포트** [경로 제안]: `data/normalized/manifests/open_relations_fy2022.{json,md}` — 분류별 회사 수·관계 수, 엔드포인트별 교차표, 회사 단위 목록(corp_code, corp_cls, endpoint, 분류, 열린 관계 수), 그리고 "FY2025 근거가 전혀 없는 회사"(두 엔드포인트 모두 FY2025 관계 0) 부분집합의 FY2025 상태별 회사 수·관계 수.
- **대조**: 열린 FY2022 관계 수·회사 수와 "FY2025 근거 없는" 회사 수·관계 수를 GPT 1라운드 오프라인 집계(D-150 (2): 열린 FY2022 7,534개·397사, 그중 FY2025 근거 없는 352사·7,370개)와 대조한다. 다르면 차이와 원인(범위 키·정정본 순서·입력 파일 차이 등)을 리포트에 적는다. 리포트 수치를 GPT 수치에 맞추려고 정의를 바꾸지 않는다.
- 분류 함수는 기준 연도와 다음 연도 목록을 인자로 받아, 확장 수집 뒤(FY2021~FY2025)에도 그대로 다시 쓸 수 있게 한다 [제안 시그니처]:
  ```python
  def build_manifest(parts_dir: Path, universe: list[dict], targets: set[str], bsns_year: int,
                     reprt_code: str = "11011") -> Iterator[ManifestRow]
  def classify_open_relations(relations_files: list[Path], evidence_files: list[Path],
                              manifests: dict[int, Path], base_year: int) -> dict   # 위 분류 리포트 내용
  ```

**(3) 확장 연도 대상 집합 (R3)**

- **FY2021·FY2023·FY2024의 T = 종목코드 보유 법인 전체**(F-02 `--listed-only` 결과, `--markets` 필터 없음, M1 기준 4,023사 = Y/K/N 2,770 + E 1,253). FY2022(4,023사)와 같은 정의다.
- 근거: ① 백테스트 기간(FY2021~FY2024)의 연도별 비교 기준이 FY2022와 같아진다. ② 현 상장 Y/K/N(2,770사)만 쓰면 그 사이 상장폐지된 회사의 과거 보고서가 빠져 열린 관계가 다시 생긴다(C-6이 풀려는 문제를 키움) — 생존 편향이기도 하다. ③ 연도별 상장 이력 기준은 DART 밖 자료(KRX 등)가 필요해 새 출처 추가(범위 변경)라 고르지 않는다. ④ 상장 전·폐지 후라 보고서가 없는 연도는 매니페스트 `EMPTY`로 남아 해석할 수 있고, 최대주주현황 013이면 타법인출자 호출을 생략하므로 비용이 상한보다 작다.
- 한계: corpCode에서 종목코드가 아예 사라진 옛 상장 법인은 U에 없다(규모 미측정). `corp_cls`는 현재 값이라 그 연도 시장이 아니다.
- U는 M1 수집에 쓴 `dart_master.jsonl`을 그대로 쓴다(F-02 재수집 없음). 다른 master를 쓰게 되면 대상 수를 다시 적고 pm 확인 뒤 실행한다. `target_set_id`에 master md5를 남긴다.
- FY2025는 다시 수집하지 않는다(M1 T = Y/K/N 2,770사 유지, E 회사는 `NOT_TARGET`). FY2025 E 회사 보충 수집은 사용자 확인 사항으로 남긴다(호출 상한 1,253 × 2 = 2,506회 추가 — `docs/reports/t51_report.md`).
- **예상 호출 수**(연도별, 상한) = 대상 수 × 2 API:

  | 연도 | 대상 수 | 상한 호출 수 |
  |---|---:|---:|
  | FY2021 | 4,023 | 8,046 |
  | FY2023 | 4,023 | 8,046 |
  | FY2024 | 4,023 | 8,046 |
  | 합계 | | 24,138 (D-166의 "약 1.7만~2.4만 회" 상단) |

  실제 호출은 `대상 수 + (hyslrSttus가 EMPTY가 아닌 회사 수)`로 상한보다 작고, 이미 캐시가 있는 요청은 0회다. 정확한 수는 실행 전 `--dry-run`(아래)으로 확인한다.

**(4) 분할 실행 (R4)**

- 하루 호출 상한은 **설정값**이다. CLI `--daily-cap N`(기본 18,000 = DART 한도 19,000에서 여유 1,000, D-164 (3))을 `DartClient(daily_limit=N)`로 넘긴다. 상한은 `data/cache/dart_usage.json`의 그날 누계 기준이라 같은 날 다른 작업의 호출도 포함된다. 코드에 날짜별 연도 배분을 넣지 않는다(배분은 실행 계획의 몫 — pm 제안: 1일차 FY2024+FY2023 상한 16,092회, 2일차 FY2021 상한 8,046회 + F-04 소량, D-166 (1)).
- 상한 도달(`DAILY_CAP`)·DART 020(`RATE_LIMIT`)이면 그 회사에서 멈추고 진행 상태(`.parts/`)를 원자적으로 남긴다. 요약에 `interrupted=true`, 미처리 수를 적고 종료 코드는 0이 아닌 값이다. 다음 날 같은 명령(`--restart` 없이)으로 재개하면 `OK`·`EMPTY`(·`SKIPPED`) 회사는 건너뛰고 `FAILED` 회사는 다시 시도해 매니페스트 행을 갱신한다(`attempts` 누적).
- 실행 전후 `dart_usage.json`(date·count)을 요약과 보고서에 적는다.
- [Should] `--dry-run`: 네트워크 없이 U·T 크기, 캐시 적중 예정 수, 예상 네트워크 호출 상한, 오늘 사용량을 출력한다. 사용자 승인 요청 근거로 쓴다.
- **실행 전 사용자 확인**(D-166 (1)): 확장 수집(T-53)은 사용자가 실행 날짜와 분할안을 승인한 기록(decisions)이 있어야 시작한다. 계획보다 호출이 늘거나(예: FY2025 보충, 대상 집합 변경) 상한을 바꾸려면 다시 사용자 확인을 받는다.

**(5) 재적재 연결 (R6)**

- 확장 연도 적재(T-54, M2 첫 재적재)의 완료 조건에 **C-5**를 넣는다: `KGRAPH_E2E=1` e2e 기대값을 M1 고정값에서 **매니페스트 또는 관계식 단언**으로 바꾸고, 재적재 뒤 e2e가 통과해야 한다(D-151 C-5). 매니페스트로 단언할 수 있는 예: "적재된 연도별 관계 수 = 그 연도 매니페스트 `relation_rows` 합계에서 F-08 합산·제거 리포트 수치를 뺀 값", "`OK`가 아닌 (filer, endpoint)의 그 연도 관계 0개". 구체 단언은 T-54 캔버스에서 pm이 정한다.

- **M2 확장 완료 조건**:
  - [ ] [T-52, R1] 매니페스트 단위 테스트(픽스처·모의 클라이언트, DART 0): 5개 상태 각각, `000` + 빈 list → `EMPTY`, 한 응답에 rcept_no 2개, `relation_rows = 0`인 `OK`, `SKIPPED`(최대주주 013), `FAILED` 6종 `error_kind`, 재개 시 `FAILED` 행 갱신·`attempts` 누적, `error_message`에 키 값 없음
  - [ ] [T-52, R1] 불변식 검사: 연도마다 행 수 = |U| × 2, (corp_code, endpoint) 중복 0, `hyslrSttus`에 `SKIPPED` 0, 투자 `SKIPPED` 수 = 대상 중 최대주주 `EMPTY` 수, `NOT_TARGET` 수 = (|U| − |T|) × 2, `relation_rows` 합 = 그 연도 `ownership_{year}.jsonl` 줄 수, `OK` 행 1개 이상 회사 수 = 기존 리포트 `data_returned`
  - [ ] [T-52, R2] FY2022·FY2025 매니페스트를 캐시로 재생성(DART 0, `dart_usage.json` 전후 같음), raw_relations md5가 현재 파일과 같음, 회사 단위 집계가 `t18_f03_full_collection.md` 1장(FY2025 대상 2,770·데이터 2,710·013 60·오류 0 / FY2022 4,023·2,732·1,291·0)과 같음(다르면 원인 기록)
  - [ ] [T-52, R2] 열린 FY2022 관계 원인 분류 리포트: 분류 A~F별 회사 수·관계 수, FY2025 근거 없는 회사의 FY2025 상태별 회사 수·관계 수, GPT 집계(D-150 (2))와 대조 결과(재현 실패 시 차이 원인)
  - [ ] [T-52, R4] `--daily-cap` 테스트: 상한 도달 시 `DAILY_CAP`으로 멈추고 진행 상태 보존, 재실행으로 이어서 끝까지 감(모의 클라이언트). [Should] `--dry-run` 네트워크 0 테스트
  - [ ] [T-53, R3·R4] 사용자 승인 기록 뒤 FY2021·FY2023·FY2024 수집(T = 종목코드 보유 전체). 연도마다 매니페스트·요약, `FAILED`의 `RATE_LIMIT`·`DAILY_CAP` 0(재개로 해소), 그 밖 `FAILED`는 목록 보고, 실행일마다 `dart_usage.json` 전후 기록, 기존 F-03 리포트 항목(매핑 미적용 값, LARGEST 0명, 기간 밖 접수, R-1, SC-02 지표)도 연도마다 생성
  - [ ] [T-54, R6] 재적재 완료 조건에 C-5(e2e 기대값을 매니페스트 또는 관계식 단언으로 바꾸고 재적재 뒤 `KGRAPH_E2E=1` e2e 통과) 포함

### F-04 재무 주요계정 수집 (M2, Must)

- **설명**: 단일회사 주요계정(`fnlttSinglAcnt`) 또는 다중회사 주요계정(`fnlttMultiAcnt`)으로 연간 6개 계정 수집 → `FinancialFact`. 연결(CFS) 우선, 없으면 별도(OFS).
- **인터페이스**:
  ```python
  def fetch_key_accounts(client, corp_codes: list[str], bsns_year: int) -> Iterator[FinancialFact]
  # CLI: python -m kgraph.ingest.dart.financials --year 2025
  ```
  - 계정 매핑 표(`config/account_map.yaml`): 계정명 변형("매출액", "수익(매출액)", "영업수익" 등) → FinAccount
  - [v0.2] 착수 전 FinancialFact ID 형식 확정 필요(CR-09, 3장 U-03). Evidence에 `filer_id` 채움(CR-05)
  - [v0.2.9, CR-15] **ID 확정(위 v0.2 항목 해소)**: `fact_id = ids.make_fact_id(entity_id, fiscal_year, account, fs_div)`(0.4). 규칙:
    - **당기 값만** 만든다. 주요계정 응답의 전기·전전기 값으로 다른 연도 FinancialFact를 만들지 않는다(같은 키에 공시가 여러 개 생겨 ID가 충돌하고, 과거 연도 값이 더 늦은 공시일로 당겨 보이는 누수가 생김). 3개년 추이(CQ-16)는 각 연도 보고서의 당기 값으로 만든다 → FY2021~최신 각 연도 호출 필요.
    - `disclosed_at`(필수) = 그 사업연도 보고서 접수일. 근거 Evidence는 DART_API(`api_endpoint` = 실제 호출 엔드포인트, `rcept_no`·`filer_id` 채움).
    - CFS·OFS는 fact_id가 달라 둘 다 저장해도 된다. 질의는 CFS 우선(0.5). 둘 다 수집할지 CFS만(없으면 OFS) 수집할지는 F-04 캔버스에서 정한다.
    - 같은 입력 2회 실행 시 같은 fact_id 집합(결정론). 정정 공시로 값이 바뀌면 같은 fact_id를 덮어쓴다(point-in-time 재현 안 함 — 한계 기록).
  - [D-320] **한계**: DART 주요계정 API는 KONEX 회사와 2021·2022년 금융업 회사 대부분의 값을 주지 않는다. 정정 공시가 있으면 원본과 정정본 중 하나만 온다. 값이 없는 연도는 0이 아니라 "자료 없음"으로 답한다.
- **완료 조건**:
  - [ ] [v0.2.9, CR-15] 출력 FinancialFact 전부 `fact_id`가 `make_fact_id` 값과 같고 출력 안 중복 0건, 전기·전전기 값으로 만든 레코드 0건(응답 픽스처 테스트), `disclosed_at`·`evidence_ids` 전부 존재
  - [ ] 매핑되지 않은 계정명 목록을 리포트로 출력
  - [ ] 상장사 표본 20개 수작업 대조 시 6개 계정 값 100% 일치
  - [ ] 자산 = 부채 + 자본 검증(허용오차 0.1%) 실패 건 리포트

### F-05 공시 원문 수집·섹션 파서 (M2, Must, 난이도 상)

- **설명**: 공시 목록(`list.json`)에서 대상 보고서 접수번호를 찾고 원문(`document.xml`, ZIP)을 받아 목차 기준 섹션 트리로 파싱한다. 표는 행/열 구조를 보존한다.
- **인터페이스**:
  ```python
  def list_filings(client, corp_code: str | None, bgn_de: date, end_de: date,
                   pblntf_ty: str | None = None) -> list[FilingMeta]
  class FilingMeta(BaseModel):
      rcept_no: str; corp_code: str; corp_name: str; report_nm: str; rcept_dt: date; pblntf_ty: str | None
  def fetch_document(client, rcept_no: str) -> bytes
  def parse_document(raw_zip: bytes, rcept_no: str) -> ParsedDoc
  class Section(BaseModel):
      section_id: str           # "XI.3" 등 목차 번호 기반, 없으면 순번
      title: str
      level: int
      text: str                 # 표는 아래 tables로 분리, 본문에는 "[TABLE:n]" 자리표시
      tables: list[list[list[str]]]
      char_offset: int          # 문서 전체 평문 기준 시작 위치
  class ParsedDoc(BaseModel):
      rcept_no: str; report_nm: str; sections: list[Section]; plain_text_sha1: str
  ```
  - 저장: ~~`data/raw/dart/document/{rcept_no}.zip`~~, `data/normalized/docs/{rcept_no}.json`(`ParsedDoc.model_dump_json()` UTF-8)
  - [v0.2.10, D-194] **원문 저장 = DartClient 캐시 한 벌**: `data/raw/dart/document/{sha1(params)}.zip` + `.meta.json`(params에 `rcept_no`). `{rcept_no}.zip` 복사본은 만들지 않는다(원문 두 벌 방지). rcept_no → 캐시 경로는 params 해시로 결정론적으로 계산된다. 같은 rcept_no 재요청은 캐시 적중(DART 0회).
  - [v0.2, CR-05] `FilingMeta.corp_code`가 이후 DART_DOC 근거의 `filer_id`가 된다(F-16이 사용)
  - [v0.2.10, T-70 실측 규칙 요약 — D-201·D-203 (4), 상세 `docs/reports/t70_report.md` 3장. 위 모델 필드 추가 없음] 구현 위치: `FilingMeta`·`list_filings`는 `ingest/dart/filings.py`, `Section`·`ParsedDoc`·`parse_document`는 `ingest/dart/document.py`(`common/models.py` 아님).
    - **level 0 섹션**: 첫 대목차 앞 내용 = `section_id="COVER"`(표지, 항상 맨 앞), 정정 보고서의 정정 사항 블록 = `section_id="CORRECTION"`(제목 원문, 대목차 순번에 넣지 않음), 섹션 태그 없음 폴백 = `ALL`(아래 폴백). level 1 = 대목차(I~XII와 `【 대표이사 등의 확인 】`·`【 전문가의 확인 】`), level 2 = 중목차, level 3 = 그 아래.
    - **`section_id` 안정성**: 로마 숫자 대목차(`"XI"`·`"XI.2"` 등) ID만 문서 간 안정. `【…】` 대목차와 번호 없는 제목은 같은 부모 안 순번이라 정정본 여부에 따라 달라진다(예 `14.x` vs `15.x`). 소비자(F-14)는 섹션을 **제목**으로 고른다.
    - **표**: 본문 자리표시 `[TABLE:k]`의 k는 **섹션 안** 0부터. 병합 셀은 값 반복으로 펼침. 중첩 표는 바깥 셀 텍스트로 평탄화(구조 소실 — 알려진 한계). 표 제목은 `[TABLE:k]` 앞 줄.
    - **보고서 이름**: `ParsedDoc.report_nm` = 본문 `DOCUMENT-NAME`(사실상 `사업보고서` 고정). 정정 여부(`[기재정정]` 등)는 `FilingMeta.report_nm`으로 본다.
    - **정정본 선택**: `[꼬리표]*사업보고서 (YYYY.MM)` 목록 항목 중 사업연도(괄호 안 연도)별 `(rcept_dt, rcept_no)` 최대 = 최신 정정본. [v0.2.12] **(D-250 반영, 2026-12-09)** 단 **`[첨부정정]` 접수는 후보에서 제외**한다(꼬리표 조합 `[기재정정][첨부정정]` 등 포함). `[첨부정정]`은 감사보고서 등 첨부만 바꾼 접수라 `document.xml`이 `014`이거나 본문이 감사보고서뿐이다(T-71 실행 1: FAILED 20·MISMATCH 3). `[기재정정]`·`[첨부추가]`·원본은 그대로 후보. 제외 뒤 그 연도 후보가 없으면 수집 결과 `NOT_FOUND`(T-71 `error_kind = ATTACH_CORRECTION_ONLY`). 구현 위치: T-71은 `universe_docs.py`에서 후보를 걸러 `pick_annual_report`에 넘긴다 — `filings.py`·`pick_annual_report`는 바꾸지 않는다(D-250 (1), `docs/specs/T-71.md` 개정 1 R4-b). T-71 결과: 제외 33건, `[첨부정정]` 선택 0(D-251).
      - [v0.2.13] **적용 범위 (D-256 반영, 2026-12-09)**: 이 규칙은 M2 문서 수집(T-71 `universe_docs.py`)에서 적용한다. `pick_annual_report` 자체와 T-70 표본 CLI(`document.py`)는 거르지 않는다 — 문서 소비자는 매니페스트(OK 행)·`documents_m2.rcept_list.txt`만 쓴다(D-251 ①). 새로 `pick_annual_report`를 직접 부르는 작업은 캔버스에서 `[첨부정정]` 제외를 명시한다(D-256 (2)).
      - [v0.2.19] **FY2022 원문(T-115)은 예외다(D-399 사용자 확정, 2026-12-27)**: 최신 정정본이 아니라 기준 시점(사건 전날)까지 접수된 것 중 가장 늦은 판을 고른다. 455사 일괄 수집에 쓸 날짜는 T-115 캔버스에서 정한다. 유니버스 밖인 위니아의 FY2022 원문도 받는다.
    - **본문 파일**: ZIP 안 `{rcept_no}.xml` 우선, 첨부(`{rcept_no}_xxxxx.xml` 감사보고서 등)는 파싱하지 않음.
    - **폴백**: 손상 ZIP·본문 없음 → 빈 1섹션, 해석 실패 → 태그 제거 텍스트 1섹션, 섹션 태그 없음 → 본문·표 1섹션(`ALL`, level 0) + 경고 로그(rcept_no·원인만). 아래 AC 3의 "전체 텍스트 1개"는 이 세 경우를 말한다.
- **완료 조건**:
  - [ ] 서로 다른 형식의 사업보고서 10건(연도·회사 규모 다양)에서 대목차(I~XII) 인식률 100%
  - [ ] 표 셀 내용이 원문과 일치(표본 5개 표 수작업 대조)
  - [ ] 파싱 실패 시 예외가 아닌 `ParsedDoc(sections=[전체 텍스트 1개])` + 경고 로그

### F-06 주요사항보고서 이벤트 수집 (M3, Must)

- **설명**: DS005 주요사항보고서 API 중 신용 이벤트 계열(부도발생 `dfOcr`, 영업정지 `bsnSp`, 회생절차 개시신청 `ctrcvsBgrq`, 해산사유 발생 `dsRsOcr`, 채권은행 등의 관리절차 개시 `bnkMngtPcbg`, 관리절차 중단 `bnkMngtPcsp`, 소송 등의 제기 `lwstLg`)를 기간별로 수집해 `Event` 생성. 엔드포인트명은 구현 시 공식 개발가이드로 재확인한다.
- **인터페이스**:
  ```python
  EVENT_ENDPOINTS: dict[EventType, str]
  def fetch_events(client, corp_codes: list[str], bgn_de: date, end_de: date,
                   types: list[EventType] | None = None) -> Iterator[Event]
  ```
  - [v0.2] 착수 전 `Event.event_id` 형식 확정 필요(CR-09, 3장 U-03). Evidence에 `filer_id` 채움(CR-05)
- **완료 조건**:
  - [ ] 기간 2022-01-01~2024-12-31에서 태영건설 채권은행 관리절차 개시 이벤트가 수집됨(수동 확인 1건)
  - [ ] 각 Event에 rcept_no evidence
  - [ ] 엔드포인트별 응답 픽스처 파싱 테스트

### F-07 기업집단 계열 수집 (M2, Should)

- **설명**: 공정위 기업집단포털(공공데이터포털 OpenAPI)에서 대규모기업집단과 소속회사 목록을 받아 `GROUP` 엔터티와 `MEMBER_OF_GROUP` 관계 생성. 별도 키가 필요하므로 PRD Q7 결정 후 착수. 키를 못 받으면 대안(사업보고서 "계열회사 현황" 섹션을 F-14/F-15로 추출)으로 전환.
- **인터페이스**:
  ```python
  # [v0.2.10, D-193 (2) ② — T-63 캔버스 확정] 인자는 연도 정수가 아니라 공정위 지정년월 6자리 문자열("202605")
  #   (이전 [제안] fetch_groups(year: int)·fetch_group_members(group_id, year: int)를 대체. 지정년월과 연도가 1:1이 아님)
  def designated_yms(client: FtcClient, since_year: int = 2021) -> list[str]      # publicYmList jobSeCode="0001", 6자리만
  def ym_to_date(ym: str) -> date                                                 # "202605" → 2026-05-01, 6자리 아니면 ValueError
  def fetch_groups(client: FtcClient, presentn_ym: str, *, num_of_rows: int = 1000) -> Iterator[Entity]   # kind="GROUP"
  def fetch_group_members(client: FtcClient, group_code: str, presentn_ym: str, *,
                          num_of_rows: int = 1000) -> Iterator[RawRelation]       # dst_ref=GROUP
  # 해소(resolve_members)·매니페스트·CLI(python -m kgraph.ingest.ftc.groups)의 상세 시그니처는 docs/specs/T-63.md R1~R10
  ```
  - [v0.2.10, T-62 실측·D-191·D-193] **확정 사실**(아래 v0.2.9 규칙 중 "캔버스에서 확정"으로 남긴 부분을 채움):
    - **출처 최종**: Q7 (a) 유지(D-191 (1)) — 4개 API 인증 성공, 소속회사 응답에 법인등록번호 `jurirno`(13자리) **채움 100%**(1,163/1,163). 마스터가 상장사만이라 비상장 계열사 UNR은 구조적으로 정상이며 (b)로 바꿔도 나아지지 않는다. (b) 전환 조건 문구는 이력으로만 남는다.
    - **수집 방법 A**(D-191 (4) ①): 지정년월별 집단 목록 → **집단코드별** 소속회사 호출(요청 `presentnYear`·`unityGrupCode`·`pageNo`·`numOfRows`). 집단코드를 주고 부르면 응답에 집단코드·집단명이 없으므로 요청 파라미터로 묶는다. 방법 B(집단명 조인)는 구현하지 않음.
    - **지정년월**: `publicYmList`의 `jobSeCode="0001"` 값 중 **6자리 `YYYYMM`만** 쓴다. 수집 범위 2021~ = `202105`·`202205`·`202305`·`202405`·`202505`·`202605`(6개). 4자리 연도 값(1997·2000~2008)은 범위 밖이라 건너뛰고 건수만 리포트, 범위 안에 4자리가 나오면 월을 추정하지 않고 `ValueError`. 2020 이전 수집은 범위 밖(하려면 범위 변경).
    - **응답 필드**: 집단 = `unityGrupCode`(예 `K1000050`)·`unityGrupNm`·`smerNm`(동일인)·`sumCmpnyCo`(소속회사 수)·**`invstmntLmtt`(집단 구분)**. 소속회사 = `entrprsNm`·`jurirno`·`bizrno` 등. `smerNm`이 비면 `controlling_person_name = None` + 리포트 건수.
    - **`group_category` 매핑**(`config/ftc_group_category_map.yaml`): `상호출자제한집단` → `CROSS_SHAREHOLDING_RESTRICTED`, `공시대상기업집단` → `DISCLOSURE_SUBJECT`, 그 외·빈 값 → `UNKNOWN` + 리포트(과거 제도 값 **`출자총액제한집단` → UNKNOWN**, architect CR 없음 — D-191 (2)). `NOT_DESIGNATED`는 FTC 출처에서 쓰지 않는다. 실수집(T-64)에서 UNKNOWN이 1건이라도 나오면 멈추고 pm 보고.
    - **`api_endpoint` = 서비스 이름**(`appnGroupSttusList`/`affiliationCompSttusList`) — 오퍼레이션 이름(`…Api`)이 아님. 근거는 소속회사 행마다 1개, `doc_locator` = 키를 뺀 정렬 요청 파라미터 문자열, MEMBER_OF_GROUP `props = {}`.
    - **해소 순서**(아래 v0.2.9 "해소 가정"을 대체): (1) `jurirno`(하이픈 제거)가 마스터 `corp_reg_no`와 **정확히 1건** 일치 → 그 엔터티, confidence 1.0 (2) 0건 또는 2건 이상 → F-08 해소기(`Resolver.resolve`, confidence는 F-08과 같은 계산) (3) 미해소·모호 → `UNR:`. 해소율 리포트에 "해소 행 중 상장 수"를 함께 낸다. 상장사별 법인등록번호 필터 조회(약 2,770회)는 T-63 범위에 없다(필요하면 pm이 호출량과 함께 다시 정함).
    - 호출량 추정 약 650회(6개 년월 × (집단 목록 1~2 + 집단 약 100)), 개발계정 일 10,000회. 오류 응답은 캐시하지 않아 재호출마다 사용량이 는다. 모든 실호출은 CLI로만(D-190 (2)).
  - [v0.2.9, CR-16·CR-18] **스키마 v0.2.0 규칙**(spec 16.5, `neo4j_mapping.md` 2.4·6.2·6.3):
    - 집단 엔터티: `entity_id = ids.make_group_id(공정위 집단코드)` = `GRP:`+코드, `kind="GROUP"`, `controlling_person_name`(동일인 이름 원문, 개인이어도 PERSON 엔터티를 만들지 않음), `group_category`(공정위 지정 구분 → `GroupCategory`. 응답의 실제 코드 값 → 매핑 표는 캔버스에서 응답 확인 후 확정, 모르는 값은 `UNKNOWN` + 리포트). 두 속성은 최신 지정년월 값.
    - 근거(FTC_API): `api_endpoint` **필수** = `appnGroupSttusList`(집단) / `affiliationCompSttusList`(소속회사), `doc_locator` = 요청 파라미터 문자열(인증키 제외), `rcept_no`·`filer_id` = None.
    - 날짜: `basis_date = disclosed_at = 지정년월 1일`(예: 202605 → 2026-05-01). 공정위 API는 공시일을 주지 않으므로 지정 기준일을 공시일로 본다.
    - MEMBER_OF_GROUP: `method = "STRUCTURED_API"`, `extraction_id` 없음. 소속회사 → 엔터티 해소 가정: (1) 법인등록번호가 있으면 마스터 `corp_reg_no` 정확 일치(단 비상장 마스터에는 corp_reg_no가 기업개황 수집분에만 있어 이름 해소로 떨어질 수 있음) (2) 없으면 F-08 이름 해소(EXACT·ALIAS = 마스터 + corpCode 이름표, FUZZY = 상장 마스터만, D-76과 같음) (3) 모호·실패는 `UNR:`(`is_resolved=false`). 해소 결과는 `confidence`에 반영(FUZZY면 1 미만, CR-08). 상장사별 법인등록번호 필터 조회(약 2,770회)를 쓸지는 캔버스에서 호출량과 함께 정한다.
    - **수집 매니페스트**: F-03 M2 확장의 매니페스트 형식(상태 5종 OK·EMPTY·NOT_TARGET·SKIPPED·FAILED)을 따르되 단위 키는 (endpoint, 지정년월[, 집단코드]). **지정년월 × 엔드포인트별 실패(FAILED) 0건 여부**를 요약에 낸다 — F-09 FTC valid_to가 "완전 수집"일 때만 닫기 때문(0.5). 필드·경로는 F-07 캔버스에서 확정(F-03 M2 소절은 바꾸지 않는다).
    - Q7 (b) 전환 시(사업보고서 계열회사 현황 LLM 추출)는 F-15·F-16 규칙(method=LLM, DART_DOC 근거, 집단 ID 코드 없으면 `GRP:NAME-`)을 쓴다. (a)·(b) 출처는 평행으로 공존할 수 있다(CQ-13은 출처별 최신 스냅샷을 모두 내고 `source_type`으로 구분).
  - [v0.2.7, D-161 (3)] **출처 결정됨**: PRD Q7 (a) 공정위 기업집단포털 OpenAPI — data.go.kr 15091886(지정된 대규모기업집단, `appnGroupSttusList`)·15091894(소속회사 개요, `affiliationCompSttusList`)·15091910(사용 가능 공개년월, `publicYmList`), 선택 15093659(계열 편입·제외). 키는 F-00 M2 확장의 공정위 키 필드([v0.2.10] `data_api_key` / env `DATA_API_KEY`, D-189). **캔버스 첫 단계**: 소속회사 응답에 법인등록번호가 들어 있는지 확인한다(없으면 F-08 이름 해소에 기대야 함). 키 발급 불가 또는 해소율이 낮으면 (b) 사업보고서 "계열회사 등에 관한 사항" 추출로 전환한다(전환 여부는 pm이 사용자에게 올림). 응답은 XML.
- **완료 조건**:
  - [ ] 지정 연도 대규모기업집단 전부와 소속회사 수가 공정위 발표 수치와 일치
  - [ ] 소속회사 → corp_code 해소율 리포트(F-08 사용)
  - [ ] [v0.2.9, CR-16·CR-18] 출력 FTC 근거 전부 `api_endpoint` ∈ {`appnGroupSttusList`, `affiliationCompSttusList`}·`doc_locator` 존재(키 값 없음), MEMBER_OF_GROUP 전부 `basis_date == disclosed_at ==` 지정년월 1일·`method = STRUCTURED_API`, 집단 엔터티 전부 `GRP:` ID·`group_category` 값 존재(매핑 밖 코드는 UNKNOWN + 리포트), 매니페스트 요약에 지정년월 × 엔드포인트 FAILED 건수

### F-08 엔터티 해소 (M1, Must, 난이도 상)

- **설명**: `RawRelation`의 `EntityRef`(이름 문자열)를 `entity_id`로 바꾼다. 타법인출자현황은 상대 법인명만 주므로 이 기능의 정확도가 그래프 품질을 좌우한다(SC-03).
- **후보 집합** [v0.2.3, D-76]: (a) **master** = F-02 상장사 엔터티(`entities/dart_master.jsonl`), (b) **corpCode 이름표(DIRECTORY)** = DART corpCode 전체 목록(약 12만, 비상장 포함)을 F-02 `build_entities`로 만든 Entity(entity_id = corp_code, market = F-02 규칙대로 UNLISTED). 같은 corp_code면 master가 우선(이름표 이름은 master 엔터티의 추가 이름으로만 쓰임). 이름표 후보는 **EXACT·ALIAS(엄격 키·별칭·변형 키 완전 일치)로만** 매칭하고, **FUZZY는 master 후보에만** 쓴다(`FuzzyParams.pool` 기본 `"master"`; `"all"`로 바꾸려면 T-32 검수에서 DIRECTORY·FUZZY 정확도 근거 필요). 영문 전용 이름은 이름표·변형 키를 쓰지 않는다. 근거: 끝점 해소율 master만 9.2% → 이름표 포함 44.7%(T-20 표본), 이름표가 없으면 같은 비상장사가 표기마다 다른 UNR 노드로 갈라져 CQ-08·경로 질의가 끊긴다. 한계(문서화 필수): 이름표는 **현재 이름** 기준이라 FY2022 원문 이름을 이후 다른 회사가 쓰게 되었으면 오매칭될 수 있다(시점별 이름 이력은 M1 범위 밖).
- **규칙(우선순위 순)**: (1) corp_code 직접 제공 (2) 정규화명 완전 일치가 유일 (3) 별칭/구상호 일치 (4) 유사도(편집거리, master 후보만) 임계값 이상이 유일하고 2위와 격차 충분 (5) 실패 → `UNR:` 미해소 엔터티 생성. [v0.2.3, D-76] (2)·(3)에서 같은 키의 후보가 2개 이상이면 법인 형태가 같은 후보가 1개면 그것 → 상장사가 정확히 1개면 그것 → 아니면 UNR(모호, 리포트에 후보 기록). (4)의 가드(키 길이 ≥ 6, 앞 2글자 일치, 숫자열 일치, 1·2위 격차 ≥ 0.05 — T-20 `FuzzyParams`)는 D-76 조건으로 확정. 개인(kind_hint=PERSON)은 `PER:` 생성, 해소 시도 안 함. 해외 법인명(영문, "Co., Ltd." 등)은 해소를 시도하지 않고 `UNR:` 미해소 엔터티로 만든다. [v0.2] "해외 표시" 필드는 0.4 `Entity`에 없으며 M1 CQ에 필요하지 않아 **M2 검토**로 미룬다(3장 U-05). M1에서는 `resolve_report.csv`에 `foreign_like=Y` 열로만 기록한다. [v0.2.1, D-47] 법인 형태 처리((유)/유한회사/(재)/영문 "Co., Ltd." 등)가 매칭에 필요하면 F-08이 `resolve/` 안의 자체 매칭 키 함수로 확장한다(기본은 `ids.normalize_corp_name` 결과에 추가 규칙 적용). `ids.normalize_corp_name` 자체는 바꾸지 않는다(UNR: ID 안정성). `UNR:` ID는 항상 `ids.make_unresolved_id(...)`로 만든다 — [v0.2.3, D-77] 인자는 원문명이 아니라 `clean_name(원문명).main`(정리명).
- **인터페이스**:
  ```python
  class Resolver:
      def __init__(self, entities: Iterable[Entity], alias_file: Path | None = None, *,
                   directory: Iterable[Entity] | None = None,      # [v0.2.3, D-76] corpCode 이름표 Entity (None이면 master만)
                   fuzzy: FuzzyParams | None = None): ...          # [v0.2.3] pool 기본 "master"
      def resolve(self, ref: EntityRef, context_corp_code: str | None = None) -> Resolution
  class Resolution(BaseModel):
      entity_id: str
      method: Literal["CORP_CODE", "EXACT", "ALIAS", "FUZZY", "UNRESOLVED", "PERSON"]
      score: float
      candidates: list[tuple[str, float]]   # 상위 3개
      # (T-20 구현의 추가 필드 detail·foreign_like·name_clean·kind·share_class_hint는 기본값 있는 확장 필드로 유지)
      candidate_source: Literal["MASTER", "DIRECTORY"] | None = None
          # [v0.2.3, D-76·D-84] 선택된 entity_id의 출처. master에 있으면 MASTER, 이름표에만 있으면 DIRECTORY,
          #   UNRESOLVED·PERSON이면 None. resolve_report.csv·SC-03 검수 시트에 같은 이름의 열로 기록
  def resolve_relations(raw: Iterable[RawRelation], resolver: Resolver, *,
                        log: ResolveLog | None = None, merge: MergeRule | None = DEFAULT_MERGE_RULE,
                        share_class_from_name: bool = True      # [v0.2.3, D-75] 기본 켬(T-30부터). 끄는 옵션은 유지
                        ) -> tuple[list[Relation], list[Entity], list[Evidence]]
  # CLI: python -m kgraph.resolve --in data/normalized/raw_relations --out data/normalized
  #   [v0.2.3] 기본: 이름표 사용, --fuzzy-pool master, 피출자명 종류 → share_class 켬
  #   끄는 옵션: --no-directory(master만 — SC-03 참고 수치용), --no-share-class-from-name
  ```
  - 출력: `relations/*.jsonl`, `evidence/*.jsonl`, 신규 `entities/unresolved.jsonl`(UNR:·PER:), [v0.2.3, D-76] **`entities/dart_directory.jsonl`**(이름표로 해소된 master 밖 법인만, entity_id = corp_code, market = UNLISTED, entity_id 오름차순), `resolve_report.csv`(이름, 결과, 방법, 점수, 후보, [v0.2.3] `candidate_source`), 합산·자기 루프·중복 리포트(`resolve_merged.csv`, `resolve_self_loops.csv`, `resolve_duplicates.csv`), 요약(`resolve_summary.json/.md` — 방법별·출처별 해소율)
  - [v0.2.3, D-75] **피출자명 주식 종류 → share_class**: `share_class`가 없는 행(타법인출자현황)에서 `clean_name`이 떼어 낸 종류 표기를 `props.share_class`로 옮긴다(분류 `neo4j_mapping.md` 2.6-1). 표기 없으면 None. relation_id 입력에 들어가므로 이 옵션을 T-30 이후 바꾸면 실데이터 초기화·재적재
  - [v0.2.3, D-77·D-78] **UNR:/PER: 이름 인자**: 0.4 `Entity.entity_id` 주석 그대로(UNR = 정리명, PER = 정리명 또는 동명이인 분리키). 분리·정리 규칙 적용 **후에** 아래 합산을 한다(`neo4j_mapping.md` 2.6-4)
  - 수작업 보정 파일 `config/alias_overrides.csv`(name_raw → entity_id) 지원
  - [v0.2, CR-02] `Relation.relation_id`는 해소된 src/dst로 `ids.make_relation_id(..., share_class=props.get("share_class"), ...)`를 호출해 만든다. `valid_to`는 채우지 않는다(F-09가 계산)
  - [v0.2.2, D-68] **같은 relation_id 입력 행 합산**: 끝점 해소 후 relation_id 입력 6개(rel_type, src_id, dst_id, basis_date, share_class 또는 "", primary evidence_id)가 같은 행 n개(≥2)를 1건으로 합친다. 필드별 규칙(shares·book_value_krw 합, share_ratio API별 규칙·상한 100, 원문 " / " 연결, holder_role LARGEST 우선, confidence 최솟값, `source_row_count`=n)은 **`ontology/neo4j_mapping.md` 2.5**를 그대로 따른다. `make_relation_id` 공식은 바꾸지 않는다
    - [v0.2.3, D-79] 보완 2건: (a) 타법인출자현황에서 서로 다른 지분율의 합이 100을 넘으면 100으로 자르지 않고 **최댓값**(최대주주현황은 기존대로 100 상한), (b) API 응답의 모든 필드가 같은 원천 행은 **1번만** 센다(합산·`source_row_count`에 넣지 않음, 리포트 기록)
  - [v0.2.2] **자기 루프 제거**: 해소 결과 src_id == dst_id인 관계는 출력에서 빼고 `resolve_report`에 사유와 함께 기록한다
- **완료 조건**:
  - [ ] 정규화·별칭·동명이인 케이스 단위 테스트
  - [ ] FUZZY 결과는 Relation.confidence에 반영(점수 그대로, 1.0 미만). 정형 API 관계라도 끝점 중 하나가 FUZZY면 confidence = FUZZY 점수(둘 다면 작은 값), 그 외 정형 API는 1.0 [v0.2, CR-08 — 0.4 주석과 일치]
  - [ ] [v0.2, v0.2.2] **합산 후** 출력 relations에 relation_id 중복 0건(합산 후에도 중복이면 버그 → 오류로 중단하고 해당 행 리포트)
  - [ ] [v0.2.2, D-68] 합산 단위 테스트: `neo4j_mapping.md` 2.5 표의 필드별 규칙 전부(otr share_ratio 같은 값 반복/다른 값 합, hyslr 합, 100 상한·이상치 리포트, 1행 관계는 `source_row_count` 키 없음)
  - [ ] [v0.2.2] 자기 루프(src_id == dst_id) 0건, 제거 건수·행이 리포트에 기록
  - [ ] 무작위 200건 검수용 시트 생성 스크립트 + 검수 결과 입력 시 정확도 계산 (SC-03)
  - [ ] 해소율(방법별 비율) 리포트
  - [ ] [v0.2.3, D-76] 이름표: 이름표 후보는 EXACT·ALIAS로만 해소되고 FUZZY 결과의 entity_id는 전부 master 소속(`candidate_source` = MASTER)인 테스트, 동명 후보 tie-break(법인 형태 → 상장사 1개 → UNR) 테스트, 영문 전용 이름이 이름표로 해소되지 않는 테스트. `entities/dart_directory.jsonl`에 master ID 0건
  - [ ] [v0.2.3, D-76] 해소율 리포트에 **출처별(MASTER/DIRECTORY) 건수·비율**. SC-03 해소율 주 수치 = 이름표 포함, 참고 수치 = `--no-directory`로 같은 입력을 해소한 결과(두 수치를 함께 보고). SC-03 검수 시트 200건에 `candidate_source` 열이 있고, DIRECTORY 해소분 비율이 전체 해소 결과의 비율과 맞게 들어감(층화 추출 또는 비율 차이 ±5%p 이내 확인 — 시트 머리에 두 비율 기록)
  - [ ] [v0.2.3, D-75] 피출자명 종류: "롯데칠성음료 보통주"/"…우선주" 행이 COMMON·PREFERRED 2관계(합산 안 됨), 종류 표기 없는 타법인출자 행은 share_class 없음
  - [ ] [v0.2.3, D-77·D-78] UNR 각주 변형 2개("X(주) (주1)"/"(주2)")가 같은 UNR: ID. 동명이인: 두산에너빌리티 박상현 2명·카카오 최용석 (주1)/(주2) 2명·코오롱글로벌 김종하 1명(합산, 리포트 "동명 구분 불가")·두산 박상현 1명 종류별 2관계(`neo4j_mapping.md` 2.6-3 표본)
  - [ ] [v0.2.3, D-79] 합산 보완: 파라다이스호텔 부산 69.52/100 → 100, 북팔 93.92/71.43 → 93.92, 완전 중복 행(강윤근) 1회

### F-09 그래프 적재기 (M1, Must)

- **설명**: 정규화 JSONL(Entity, Relation, Evidence, Event, FinancialFact)을 그래프 저장소에 멱등 적재. 저장 스키마(레이블·관계 타입·속성명·타입)는 **`ontology/neo4j_mapping.md`**(1~4장, 6장)를 따른다. 그 문서와 `ontology/kgraph.ttl`이 다르면 TTL이 우선이며 architect에게 알린다.
- **인터페이스**:
  ```python
  class GraphLoader:
      def __init__(self, settings: Settings): ...
      def ensure_schema(self) -> None            # neo4j_mapping.md 4장 DDL 그대로(IF NOT EXISTS, 재실행 안전)
      def load_entities(self, items: Iterable[Entity]) -> LoadStats
      def load_evidence(self, items: Iterable[Evidence]) -> LoadStats
      def load_relations(self, items: Iterable[Relation]) -> LoadStats   # evidence 미존재 시 거부
      # ~~def compute_valid_to(self) -> ValidToStats~~  (v0.2.12까지 — 코드 블록 안이라 취소선 기호로 표시)
      def compute_valid_to(self, *, ftc_completeness: Mapping[str, Mapping[str, bool]] | None = None) -> ValidToStats
          # [v0.2, CR-03 / v0.2.5, D-109] 0.5절·매핑 6장(v0.1.3) 규칙으로 전체 관계의 valid_to 재계산
          # [v0.2.13] (D-256 반영, 2026-12-09 — D-248 (1)) 키워드 인자 ftc_completeness 추가: {api_endpoint: {presentn_ym(YYYYMM): 완전 수집 여부}}.
          #   None이면 FTC 관계는 건드리지 않음(기존 값 유지). 값은 load_ftc_completeness로 만든다. ValidToStats 필드 불변
      # [v0.2.13] (D-256 반영, 2026-12-09 — D-248 (1)) loader.py 모듈 함수. ingest/ftc/*를 import하지 않고 dict로 읽음
      def load_ftc_completeness(path: Path) -> dict[str, dict[str, bool]]
          # F-07 매니페스트 JSONL(endpoint·presentn_ym·status) → (endpoint, presentn_ym)마다 행 1개 이상이고 전부 status ∈ {OK, EMPTY}면 True, 그 밖 False
      def load_events(self, items: Iterable[Event]) -> LoadStats
      def load_financials(self, items: Iterable[FinancialFact]) -> LoadStats
      def coverage(self) -> dict                 # 엔터티 수(시장별), 관계 수(유형·method별), 연도별 관계 수
  class LoadStats(BaseModel): inserted: int; updated: int; rejected: int; reject_reasons: dict[str, int]
  class ValidToStats(BaseModel): closed: int; opened: int; unchanged: int   # opened = 이전 값이 지워진 수
  # CLI: python -m kgraph.store.load --all   (순서: ensure_schema → entities → evidence → relations → compute_valid_to)
  # [v0.2.13] (D-256 반영, 2026-12-09 — D-248 (2)) 선택 인자 --ftc-manifest PATH: 주면 load_ftc_completeness(PATH)를 compute_valid_to에 넘김,
  #   없으면 None(FTC valid_to 미적용). 인자 없이 호출하는 기존 동작 유지. M2 순서는 아래 [v0.2.9] ExtractionActivity 항목
  ```
  - [v0.2.3, D-76] **입력 파일**(`data/normalized/` 아래, M1): 엔터티 `entities/dart_master.jsonl`(F-02) + `entities/dart_directory.jsonl`(F-08, corpCode 이름표로 해소된 master 밖 법인, UNLISTED) + `entities/unresolved.jsonl`(F-08, UNR:·PER:), 근거 `evidence/*.jsonl`, 관계 `relations/*.jsonl`. 엔터티 파일은 관계보다 먼저 전부 적재한다 — `dart_directory.jsonl`이 빠지면 이름표로 해소된 끝점의 관계가 "존재하지 않는 엔터티"로 거부된다. 이름표 엔터티에 master에 없는 종목코드가 있으면(이론상 없음) UNLISTED로 두고 리포트
  - 관계는 relation_id 기준 MERGE (재적재 시 중복 없음). 패턴은 `neo4j_mapping.md` 4장 "적재 패턴"
  - Evidence는 `:Evidence` 노드로 저장하고 관계 속성 `evidence_ids`(LIST<STRING>)로 참조(D-23 확정)
  - [v0.2] **레이블 규칙**(`neo4j_mapping.md` 1.1): 모든 엔터티에 `:Entity`, kind별 `:Organization`/`:Person`(M2 `:BusinessGroup`/`:AnonymousCounterparty`), market ∈ {KOSPI, KOSDAQ, KONEX}인 ORG에 `:Listed` 추가. `config/hub_nodes.yaml` 노드에 `:Hub`(적재 후 별도 단계). 파생 속성 `search_text`(이름·영문명·별칭 결합), `ksic_div2`(`induty_code[:2]`)를 적재기가 계산
  - [v0.2] **속성 변환**: `basis_date`·`disclosed_at`·`valid_to`·`rcept_dt`는 Neo4j DATE(문자열 금지), `valid_to`가 None이면 속성을 만들지 않음. HOLDS_SHARES props의 `shares`는 `share_count`로 이름 변경(CR-07), `share_class`·`holder_role`·`holder_relation_raw`는 그대로(CR-01). Evidence `filer_id` 저장(CR-05)
  - [v0.2, CR-03] **valid_to 계산**: 0.5절 규칙. 범위 키 `(filer_id, api_endpoint, rel_type)`는 관계의 primary evidence에서 얻는다. "데이터 1행 이상 있는 보고서"는 해당 범위 키로 적재된 관계가 1개 이상 있는 보고서(rcept_no)로 판정한다(013 응답은 관계·근거를 만들지 않으므로 자연히 제외). 재적재·연도 추가 시 전체 재계산(멱등). M1은 STRUCTURED_API 관계만 대상. [v0.2.5, D-109] 보고서 순서 (basis_date, rcept_no)·`max(N.rcept_dt, disclosed_at)` 하한은 `neo4j_mapping.md` 6장 v0.1.3을 따른다(구현 T-42)
  - APOC 사용 여부는 integrator(F-32) 결정. 미사용 시 kind별 질의로 레이블 부여 — [v0.2.2] D-55로 미사용 확정, 적재는 `neo4j_mapping.md` 4.2 kind·market별 고정 레이블 질의(D-71)
  - [v0.2.2, D-71] **DDL v0.1.1**: `ensure_schema()`는 `neo4j_mapping.md` 4장 v0.1.1 DDL(첫 문장 `DROP INDEX holds_shares_relation_id IF EXISTS`, `relation_id` 관계 유니크 제약 5종 포함 15문장)을 그대로 실행한다. 기대 제약 7·인덱스 14. Enterprise 전용 제약 금지, 필수 속성은 Python에서 검사(4.1)
  - [v0.2.2, D-68] **입력 내 relation_id 중복 거부**: 한 번의 적재 입력 전체에서 같은 relation_id가 2개 이상이면 덮어쓰지 않고 전부 거부(`rejected`, 사유 `duplicate_relation_id`, 리포트에 ID 목록). 재적재(이전 실행과 같은 ID)는 기존대로 MERGE
  - [v0.2.2, CR-10] `source_row_count`(있을 때만)를 INTEGER 그대로 저장. 없으면 속성을 만들지 않음
  - [v0.2.2, D-71] **제약 위반 노출**: DB 유니크 제약 위반(ConstraintValidationFailed 등)을 삼키지 않는다 — 해당 배치를 실패로 `LoadStats.reject_reasons`에 집계하고 relation_id를 리포트·로그에 남긴다(조용한 누락 금지)
  - [v0.2.2, T-09a, D-65] **예약 키 보호**: `Relation.props`의 키가 관계 식별·메타 속성 이름(`relation_id`, `rel_type`, `src_id`, `dst_id`, `basis_date`, `disclosed_at`, `valid_to`, `method`, `confidence`, `evidence_ids`)과 같으면 그 속성을 덮어쓰지 않는다(해당 관계 거부, 사유 `reserved_prop_key`)
  - [v0.2.9, M2 — CR-12·CR-14·CR-15·CR-17·CR-18] **스키마 v0.2.0 적재**(`neo4j_mapping.md` v0.2.0 2.4·3장·4장·6.2). 작업은 pm 2차 분해의 F-09 DDL 작업(T-54 재적재 전, D-174 ①)과 M2 적재 작업으로 나뉜다:
    - **DDL v0.2.0**: 매핑 4장 DDL(제약 2개 추가 `extraction_id_unique`·`financial_fact_id_unique`, 17문장) → 기대 **제약 9·인덱스 16**(위 v0.2.2 "제약 7·인덱스 14"를 대체). 기대 개수를 단언하는 테스트 3곳(`src/kgraph/store/schema.py` EXPECTED_CONSTRAINTS, `tests/store/test_loader_qa.py`, `tests/infra/test_neo4j_capabilities.py`)을 함께 갱신.
    - **FinancialFact**: MERGE 키 = `fact_id` 하나(기존 4속성 MERGE 대체). 기존 `:FinancialFact` 노드가 있으면 fact_id를 채운 뒤 제약 생성. `(:FinancialFact)-[:FACT_OF]->(:Entity)`, `value_krw`는 FLOAT 그대로.
    - **ExtractionActivity**: 새 메서드 `load_extraction_activities(items: Iterable[ExtractionActivity]) -> LoadStats` — `:ExtractionActivity` 노드, `extraction_id` MERGE. CLI `--all` 순서: ensure_schema → entities → evidence → extraction_activities → relations → financials → compute_valid_to. ~~입력 파일 경로는 M2 적재 캔버스에서 확정(제안 `data/normalized/extraction/activities.jsonl`).~~ [v0.2.12] **(D-248 반영, 2026-12-09)** 추출 활동 입력 kind = **`extraction_activities`**(픽스처 파일 이름과 같음 — `{input_dir}/extraction_activities/*.jsonl` 또는 `{input_dir}/extraction_activities.jsonl`, 기존 입력 파일 찾기 규칙, 상세 `docs/specs/T-66.md` R8). [제안] 경로 `extraction/activities.jsonl`은 쓰지 않는다(pm 확정, D-248 (2)). F-16 출력도 같은 kind 폴더: `data/normalized/{relations,evidence,entities,extraction_activities}/llm_{tag}.jsonl`(D-248 (9)).
    - **M2 관계 속성 변환**: `start_date`·`end_date` → DATE, `amount_krw` → INTEGER, `amount_orig`·`sales_ratio`·`purchase_ratio` → FLOAT, 나머지 STRING. Evidence `section_id`·`source_text_sha1` 저장(없으면 속성 없음). 집단 엔터티 `controlling_person_name`·`group_category`, 레이블 `:BusinessGroup`·`:AnonymousCounterparty`.
    - **적재 전 검사 추가 ~~3개~~ 4개(거부 + 사유 집계)** [v0.2.13] **(D-256 반영, 2026-12-09)**: `amount_krw`가 있는데 `currency != "KRW"` → `amount_krw_non_krw`, CREDIT_ENHANCEMENT에 `enhancement_type` 없음 또는 코드 목록 밖 → `missing_enhancement_type`, method=LLM 관계에 `extraction_id` 없음(또는 다른 method에 있음) → `extraction_id_rule`. ~~가리키는 ExtractionActivity 노드가 없으면 evidence 미존재와 같이 거부.~~ 가리키는 ExtractionActivity 노드가 없으면 → `extraction_not_found`(4번째 검사, D-248 (3)). 4개 검사는 기존 검사(빈 ID·중복 ID·유형·근거·끝점) 다음에 `extraction_id_rule` → `extraction_not_found` → `amount_krw_non_krw` → `missing_enhancement_type` 순서(상세 `docs/specs/T-66.md` R5). 기존 3개 검사의 의미는 그대로. [v0.2.22] `extraction_id_rule`의 기준은 아래 CR-22 항목이 대체한다.
    - **[v0.2.22, CR-22] 추출 활동 검사와 저장**(spec 17.7·17.12, `neo4j_mapping.md` 2.4·3장):
      - `extraction_id_rule`은 `method`와 근거의 `source_type`으로 판단한다. 그래서 적재기의 근거 조회가 `source_type`도 돌려줘야 한다.

        | `method` | 근거 | `extraction_id` |
        |---|---|---|
        | LLM | 적재기는 출처를 보지 않는다(SHACL이 본다) | 필수 |
        | RULE | DERIVED·USER가 하나도 없음(원문 규칙 추출) | 필수 |
        | RULE | DERIVED나 USER가 하나라도 있음(파생·가설). 원문 근거가 섞여 있어도 같다 | 금지 |
        | STRUCTURED_API | - | 금지 |

      - `extraction_not_found`: 활동 조회 대상에 LLM뿐 아니라 RULE 관계도 넣는다. 빠뜨리면 규칙 관계가 모두 거부된다.
      - **활동의 짝**: LLM은 `rule_version`이 없는 활동, RULE은 있는 활동만 가리킬 수 있다. 어긋나면 거부한다.
      - **원문 규칙 추출의 근거**: 모두 DART_DOC이어야 하며, DART_API가 섞이면 거부한다(D-421 (3)).
      - **사유 이름과 검사 순서**(T-119 캔버스 2.2): `extraction_id_rule` → `rule_evidence_source`(새, 원문 규칙 추출에 DART_DOC이 아닌 근거가 있음) → `extraction_not_found` → `extraction_activity_mismatch`(새, 활동의 짝이 어긋남) → `amount_krw_non_krw` → `missing_enhancement_type`. 위 v0.2.13의 순서를 대체한다.
      - `load_extraction_activities`: `rule_version`을 저장하고, 0.4의 세 조합이 아니면 `invalid_props`로 거부한다. 없는 값은 속성을 만들지 않는다.
      - 제약 9·인덱스 16과 `compute_valid_to()`는 그대로다. `valid_to`는 `method`가 아니라 근거 출처로 계산하므로 규칙 추출 관계에는 DART_DOC 규칙이 적용된다.
    - **`compute_valid_to()` M2 규칙**: 0.5 [v0.2.9, CR-17] — DART_DOC 범위 키 `(filer_id, "DART_DOC", rel_type)`·추출 1건 이상 보고서만 N, FTC 범위 키 `("FTC_API", api_endpoint, rel_type)`·다음 지정년월 완전 수집(F-07 매니페스트 요약)일 때만 N의 1일 — [v0.2.13] **(D-256 반영, 2026-12-09)** 완전 수집 판정은 `compute_valid_to(ftc_completeness=load_ftc_completeness(매니페스트))`로 넘기며(CLI `--ftc-manifest`), 범위 키 선택은 주 근거 `source_type`(DART_API·DART_DOC·FTC_API)으로 한다(D-248 (1), T-66 R6). M1 STRUCTURED_API(DART_API) 규칙·결과는 그대로.
- **완료 조건**:
  - [ ] 픽스처 적재 2회 후 노드·관계 수 동일(멱등)
  - [ ] evidence 없는 관계, 존재하지 않는 엔터티를 가리키는 관계는 rejected로 집계
  - [ ] [v0.2] `ensure_schema()` 2회 실행 오류 없음, 생성된 제약·인덱스 목록이 `neo4j_mapping.md` 4장과 일치(cjk 분석기 미지원 시 문서의 대체안 적용 후 결과 기록)
  - [ ] [v0.2, CR-03] 픽스처 적재 후 `compute_valid_to()` 결과가 `ontology/examples.ttl`의 `kg:validTo` 값과 전부 일치(처분 지분 케이스 포함), 최신 스냅샷(FY2025)의 valid_to는 비어 있음
  - [ ] [v0.2, CR-03] 다음 보고서가 013(데이터 없음)인 경우 valid_to를 채우지 않는 테스트
  - [ ] [v0.2, CR-03] 연도를 나눠 적재(FY2022만 → FY2025 추가)해도 한 번에 적재한 결과와 valid_to가 같음
  - [ ] [v0.2] 저장된 관계에 `shares`/`is_related_party` 속성 없음, `share_count`는 INTEGER, 날짜 속성은 DATE 타입(타입 검사 질의)
  - [ ] [v0.2] 상장 ORG 전부 `:Listed` 레이블 보유, 비상장은 미보유(레이블·market 일관성 검사 질의)
  - [ ] [v0.2.2, D-71] 0.1.0 스키마(일반 인덱스 `holds_shares_relation_id` 존재) DB에서 `ensure_schema()` 실행 시 인덱스 제거·유니크 제약 생성 성공, 2회 실행 안전, 제약 7·인덱스 14가 4장과 일치
  - [ ] [v0.2.2] 한 입력에 같은 relation_id 2건 → 둘 다 덮어쓰지 않고 rejected(`duplicate_relation_id`), DB에 해당 ID 0건
  - [ ] [v0.2.2] `source_row_count` 있는 관계는 INTEGER로 저장, 없는 관계는 속성 없음
  - [ ] [v0.2.2] DB 유니크 제약 위반을 유도한 테스트에서 예외가 삼켜지지 않고 reject_reasons·리포트에 relation_id가 나타남
  - [ ] [v0.2.2, T-09a] props에 `relation_id` 등 예약 키가 있는 관계 → 저장된 식별자 값이 바뀌지 않음(거부 집계)
  - [ ] 전체 실데이터(상장사 + 1개 연도 지분) 적재 10분 이내
  - [ ] `coverage()` 결과가 F-22 `/meta/coverage`로 노출 가능한 형태
  - [ ] [v0.2.3, D-76] `coverage()`에 **이름표 엔터티 수를 별도 줄**(예: 키 `directory_entities` — `dart_directory.jsonl`에서 적재된 엔터티 수. 그래프에 출처 속성이 없으므로 센 방법(적재 시 파일 기준 집계 등)은 구현자가 정하고 리포트에 적는다. 새 노드 속성이 필요하면 architect 요청)로 보고. 시장별 집계에서는 UNLISTED에 포함되며, `:Listed` 레이블 0개. SC-01 수치(상장사 노드)는 이름표 적재 전후 같음
  - [ ] [v0.2.3, D-76] `--all` 적재가 `dart_directory.jsonl`을 포함하고, 이 파일을 뺀 적재에서는 이름표 끝점 관계가 rejected(존재하지 않는 엔터티)로 집계되는 테스트(픽스처 규모)
  - [ ] [v0.2.9, M2] `ensure_schema()` 2회 실행 안전, 제약 9·인덱스 16이 매핑 4장 v0.2.0과 일치(기대 개수 테스트 3곳 갱신), M1 DB(제약 7)에서 실행해도 성공
  - [ ] [v0.2.9, CR-15] FinancialFact 2회 적재 후 노드 수 동일(fact_id MERGE), 같은 fact_id 값 변경 시 덮어씀
  - [ ] [v0.2.9, CR-12·CR-14] ~~적재 전 검사 3개 각각 거부 테스트(`amount_krw_non_krw`·`missing_enhancement_type`·`extraction_id_rule`)~~ [v0.2.13] 적재 전 검사 4개 각각 거부 테스트(`amount_krw_non_krw`·`missing_enhancement_type`·`extraction_id_rule`·`extraction_not_found`, D-248 (3)) **(D-256 반영, 2026-12-09)**, M2 날짜 props가 DATE·`amount_krw`가 INTEGER(타입 검사 질의)
  - [ ] [v0.2.9, CR-17] M2 픽스처 적재 후 `compute_valid_to()` 결과가 `ontology/examples_m2.ttl`의 `kg:validTo`와 일치(예: FY2022 보증 → FY2025 보고서 접수일, 2025-05 지정 소속 → 2026-05-01), 추출 0건 보고서는 닫지 않음, 다음 지정년월이 불완전 수집이면 닫지 않음, M1 관계 valid_to 불변
  - [ ] [v0.2.22, CR-22] 원문 규칙 RULE + 활동 → 적재, 원문 규칙 RULE + 활동 없음 → 거부, 파생 RULE + 활동 → 거부, STRUCTURED_API + 활동 → 거부, `method`와 활동의 짝이 어긋남 → 거부. D-421 (3)의 두 경우(DERIVED와 원문 근거가 섞인 관계에 활동이 있음, RULE 근거에 DART_API가 섞임)도 거부

### F-10 RDF 내보내기(FIBO 정렬) + SHACL 검증 (M2, Should)

- **설명**: 그래프(또는 정규화 JSONL)를 ontology-architect의 온톨로지 IRI로 변환해 Turtle로 내보내고 `ontology/shapes.ttl`로 SHACL 검증. 금융기관 데이터와의 결합 가능성 증명용. IRI·타입·데이터타입 규칙과 "데이터 + kgraph.ttl을 한 그래프로 합쳐 검증" 주의점은 `ontology/neo4j_mapping.md` 7장을 따른다. [v0.2, CR-09] Event·FinancialFact IRI는 해당 ID 형식이 M2/M3에서 확정된 뒤 구현한다.
- **인터페이스**:
  ```python
  def export_rdf(out_path: Path, entity_ids: list[str] | None = None, as_of: date | None = None) -> int  # 트리플 수
  def validate_shacl(ttl_path: Path, shapes_path: Path = Path("ontology/shapes.ttl")) -> ShaclReport
  # CLI: python -m kgraph.store.rdf_export --out data/export/kg.ttl
  ```
  - [v0.2.9, CR-12~CR-16] 스키마 v0.2.0 기준: `ontology/shapes.ttl` v0.2.0(경고는 경고 전용 도형에서만 나옴 — 경고를 위반으로 세지 않는다), 새 IRI 3종(`/id/extraction/`, `/id/financial-fact/`, `/code/account/`, 매핑 7장), `amount_krw`·`value_krw`는 xsd:integer로 변환(Neo4j FLOAT → 정수), `kg:extractedBy`로 추출 활동 연결. FinancialFact IRI는 CR-15로 확정(위 CR-09 보류 해소), Event IRI는 여전히 M3. 착수는 F-00 M2 필드 뒤(D-174). IRI base `https://w3id.org/kgraph/`는 등록하지 않은 채 쓴다(PRD Q12, D-173 (3)).
- **완료 조건**:
  - [ ] 픽스처 전량 내보내기 → SHACL 위반 0건
  - [ ] 실데이터 상장사 100개 서브셋 내보내기 → 위반 0건 또는 위반 목록 리포트
  - [ ] architect의 CQ SPARQL 질의(M1 CQ)가 내보낸 RDF에서 Neo4j 결과와 같은 답
  - [ ] [v0.2.9] M2 픽스처 내보내기 → SHACL 위반 0건(M2 도형 포함), CQ-10~17 SPARQL 결과가 `expected.json`과 같음

### F-11 그래프 질의 서비스 (M1, Must)

- **설명**: 기업 검색, 단건 조회, 이웃 관계 조회, 근거 조회. 모든 상위 기능(F-12~F-22)이 이 계층만 통해 저장소에 접근한다.
- **인터페이스**:
  ```python
  class GraphService:
      def search_entities(self, query: str, limit: int = 10, listed_only: bool = False) -> list[Entity]  # 이름·별칭·종목코드
      def get_entity(self, entity_id: str) -> Entity | None
      def get_relations(self, entity_id: str, rel_types: list[RelType] | None = None,
                        direction: Literal["OUT", "IN", "BOTH"] = "BOTH", as_of: date | None = None,
                        min_confidence: float = 0.0, limit: int = 200) -> list[PathEdge]
      def get_evidence(self, evidence_ids: list[str]) -> list[Evidence]
      def get_financials(self, entity_id: str, years: list[int] | None = None) -> list[FinancialFact]
      def get_events(self, entity_id: str | None = None, since: date | None = None,
                     types: list[EventType] | None = None) -> list[Event]
      def subgraph(self, entity_ids: list[str], as_of: date | None = None) -> tuple[list[Entity], list[PathEdge]]
      # [v0.2.2, D-73] T-14 요청 수용 — 추가 공개 메서드 2개
      def get_relation(self, relation_id: str) -> PathEdge | None
          # CQ-06용 단건 조회. as_of 가시성·스냅샷 선택을 적용하지 않는다(ID로 지정한 엣지 그 자체의 근거를 보는 용도).
          # 없으면 None. traversed는 "FORWARD". 근거 상세는 get_evidence(edge.evidence_ids)로.
      def get_industry_peers(self, entity_id: str, limit: int | None = None) -> list[Entity]
          # CQ-09용. 기준 엔터티와 ksic_div2(induty_code[:2])가 같은 :Listed ORG 목록, 기준 엔터티 자신은 제외.
          # 정렬 name_ko → entity_id 오름차순(결정론). limit=None이면 전체. 기준 엔터티가 없거나 induty_code가 없으면 [].
      # [v0.2.9, M2] CQ-15·CQ-16·CQ-17용 — 시그니처는 [제안], pm이 F-11 M2 캔버스에서 확정
      def get_financials(self, entity_id: str, years: list[int] | None = None,
                         as_of: date | None = None) -> list[FinancialFact]
          # [CR-15] 위 M1 시그니처에 as_of 추가(기본 None = 오늘, 호환). disclosed_at <= as_of만, (연도, 계정)마다 CFS 우선
      def get_extraction_activity(self, extraction_id: str) -> ExtractionActivity | None   # [CR-14] CQ-15
      def get_exposure_ratio(self, entity_id: str, counterparty_id: str,
                             as_of: date | None = None) -> ExposureRatio                 # [D-173] CQ-17
  class ExposureRatio(BaseModel):          # [v0.2.9 제안] CQ-17 열(`ontology/cq_queries/CQ-17.expected.json`) + 금액 기준 분해
      book_value_krw: int                  # X→Z HOLDS_SHARES 타법인출자현황 행(holder_role 없음) 주식종류별 최신 스냅샷 장부가액 합
      guarantee_krw: int                   # X→Z GUARANTEES 중 **X 자신이 공시한(filer = X) 최신 보고서** 행의 amount_krw 합(KRW만)
      guarantee_krw_by_basis: dict[AmountBasis, int]   # [D-173 (2)] guarantee_krw를 amount_basis별로 나눈 값(합 = guarantee_krw)
      exposure_krw: int                    # book_value_krw + guarantee_krw
      equity_krw: int | None               # as_of에 보이는 가장 최근 사업연도 TOTAL_EQUITY(CFS 우선)
      equity_fiscal_year: int | None
      ratio: float | None                  # exposure_krw / equity_krw. 자기자본이 없거나 0 이하면 None
      foreign_guarantee_count: int         # [D-173 (1)] 합계에서 뺀 외화 보증 건수(환산 안 함)
      # 신용보강(CREDIT_ENHANCEMENT)은 넣지 않는다(조건부 의무, spec 16.7). LIMIT과 BALANCE가 섞여도 그대로 더한다(D-173 (2))
  ```
  - [v0.2.2, D-73] **PathEdge 시점 값**: 0.4 `PathEdge`에 모델 필드를 추가하지 않고(F-00 재작업 회피, M1 최소화) `props`에 넣는 현 구현을 확정한다. 키 이름 고정: `basis_date`, `disclosed_at`(항상 있음), `valid_to`(없으면 None) — 값은 Python `date`(F-22 JSON에서는 ISO 문자열). 이 세 키는 PathEdge 출력 전용이며, `Relation.props` 입력에 넣으면 F-09가 예약 키로 거부한다. 필드 승격은 M2(F-22/F-24 착수 시) 재검토.
  - [v0.2.2, D-73] **검색 후보 상한**: `search_entities`는 정렬(`neo4j_mapping.md` 4.3 순서) 전 후보를 최대 1,000건까지만 가져온다. `limit`이 1,000을 넘으면 1,000으로 자른다.
  - [v0.2.2, D-73] **min_confidence 적용 순서**: 가시성 필터 → 0.5절 스냅샷 선택 → `min_confidence` 필터. 따라서 최신 스냅샷이 임계값 미만이면 그 쌍은 결과에서 빠지며, 임계값을 넘는 더 오래된 스냅샷으로 대체되지 않는다(F-12도 같은 순서).
  - [v0.2] 질의 구현은 `ontology/neo4j_mapping.md` 5장과 `ontology/cq_queries/CQ-0N.cypher`(architect 작성, Neo4j 미실행 상태)를 출발점으로 한다. 실행해 보고 고친 부분은 architect에게 알린다.
  - [v0.2] `as_of=None`은 이 계층에서 `date.today()`로 바꾼 뒤 Cypher 파라미터 `$as_of`에 **항상 DATE로** 넘긴다(null·문자열 금지).
  - [v0.2, CR-04] `get_relations`는 가시성 필터 후 0.5절 스냅샷 선택(키에 share_class 포함, 최종 동률 relation_id 오름차순)을 적용해 반환한다. 평행 출처(키가 다른 같은 사실)는 둘 다 반환.
  - [v0.2.3, CR-11] 스냅샷 그룹 키에 출처 구분 `r.holder_role IS NOT NULL`을 추가한다(0.5절, `neo4j_mapping.md` 5.2 — `service.py` `_SNAPSHOT`, T-14b).
  - [v0.2, CR-01] 반환 `PathEdge.props`의 HOLDS_SHARES 키는 0.4절 이름(`shares`, `share_class`, `holder_role`, `holder_relation_raw`)으로 되돌려 준다(저장명 `share_count` → `shares`). CQ-02 합계 지분율은 share_class=COMMON 행만 더한다.
  - [v0.2.9, CR-17] `get_relations`(와 `subgraph`)가 M2 유형을 낼 때는 0.5 **보고서 단위 스냅샷**(`neo4j_mapping.md` 5.5 — 그룹 키에 `type(r)`, 끝점, 출처 키)을 쓴다. HOLDS_SHARES는 기존 5개 키 규칙 그대로. 반환 props 키는 0.4 [v0.2.9] 이름(`amount_orig`, `currency`, `amount_krw`, `amount_basis`, `creditor_name`, `start_date`, `end_date`, `enhancement_type`, `sales_ratio`, `purchase_ratio`, `product`, `extraction_id`). CQ-10~14는 이 메서드 + `direction`으로 답한다(CQ-12 role: X가 src면 상대 = CUSTOMER, dst면 SUPPLIER). 구현 출발점은 `ontology/cq_queries/CQ-10~17.cypher`(architect, **Neo4j 미실행 초안**) — 실행해 보고 고친 부분은 architect에게 알린다.
- **완료 조건**:
  - [ ] 0.5절 `as_of` 규칙 테스트(픽스처의 시점 다른 동일 관계로 검증)
  - [ ] [v0.2] 픽스처: 보통주·우선주 동시 보유 주주가 2행으로, 평행 출처가 2행으로, 처분 지분이 최신 as_of에서 0행으로 나오는 테스트
  - [ ] [v0.2] 스냅샷 동률(basis_date·disclosed_at·confidence 동일) 케이스에서 relation_id 오름차순 첫 건이 선택되는 테스트
  - [ ] [v0.2.3, CR-11] 같은 쌍에 타법인출자현황 행(share_class = 이름 유래 COMMON, holder_role 없음)과 최대주주현황 행(COMMON)이 있으면 2행 모두 반환(validate.py 회귀 검사와 같은 케이스: CQ-01 라온홀딩스 2행 유지)
  - [ ] 종목코드("005930" 형식)와 이름 부분일치 검색 테스트
  - [ ] M1 CQ-01, 02, 06, 07, 08, 09가 이 API로 답 가능(F-28 골든 질의)
  - [ ] [v0.2.2, D-73] `get_relation`: 존재 ID → PathEdge(현재 as_of에 안 보이는 처분 지분 관계도 반환), 없는 ID → None
  - [ ] [v0.2.2, D-73] `get_industry_peers`: 픽스처에서 자기 제외·비상장 제외·정렬 결정론, induty_code 없는 엔터티 → []
  - [ ] [v0.2.2, D-73] 반환 PathEdge.props에 `basis_date`·`disclosed_at`(date)·`valid_to`(date 또는 None) 존재
  - [ ] [v0.2.2, D-73] min_confidence 테스트: 최신 스냅샷 confidence < 임계값 · 과거 스냅샷 ≥ 임계값인 쌍이 0행
  - [ ] [v0.2.9, CR-17] M2 픽스처: 같은 보고서의 같은 쌍 보증 2건이 2행으로, 같은 출처의 더 새 보고서가 있으면 valid_to가 열린 옛 보고서 행이 0행으로, 보증인·피보증인 평행 공시가 2행으로 나옴(spec 16.14 CQ-10 회귀와 같은 케이스). CQ-10~16이 이 API로 `expected.json`과 같은 답
  - [ ] [v0.2.9, D-173] `get_exposure_ratio`: CQ-17 `expected.json` 3케이스(0.1 / 0.0329 / 자기자본 없음 → ratio None·외화 1건)와 같은 값, `guarantee_krw_by_basis` 합 = `guarantee_krw`

### F-12 경로·노출 탐색 (M1, Must)

- **설명**: 두 기업 간 경로 탐색과, 한 기업 기준 k홉 노출 기업 목록. 방향 규칙: 지분 관계는 양방향 탐색하되 `traversed`로 방향을 기록하고 `side`를 계산한다.
- **인터페이스**:
  ```python
  MAX_PATH_ROWS = 20000  # [v0.2.4] paths.py 모듈 상수. Cypher 행 안전 상한

  class PathFinder:
      def __init__(self, svc: GraphService, hub_ids: list[str] | None = None,
                   hub_file: str | os.PathLike | None = None): ...
          # [v0.2.4] hub_ids 우선. 없으면 hub_file → 환경변수 KGRAPH_HUB_FILE → config/hub_nodes.yaml(없으면 빈 목록)
      last_query_info: dict  # [v0.2.4] 마지막 호출 진단값(아래). 인스턴스 상태 → 요청마다 새 인스턴스(공유 금지)
      def find_paths(self, src_id: str, dst_id: str, max_hops: int = 4, rel_types: list[RelType] | None = None,
                     as_of: date | None = None, min_confidence: float = 0.0, limit: int = 10,
                     exclude_persons: bool = True) -> list[Path]
          # 홉 오름차순, 같은 홉은 score(대표 엣지 confidence 곱) 내림차순, 그다음 노드열
      def exposure(self, entity_id: str, max_hops: int = 3, rel_types: list[RelType] | None = None,
                   as_of: date | None = None, listed_only: bool = True, min_confidence: float = 0.0,
                   limit: int = 100, exclude_persons: bool = True) -> list[ExposureItem]
          # 홉 수 오름차순 → 노드열(경로) 수 내림차순 → entity_id
  ```
  - [v0.2.4, D-92] **인터페이스 추가 4건(T-21 구현 확정, 기존 호출과 호환)**:
    1. `exclude_persons=True`: 개인(`:Person`) 노드를 경로 **중간** 노드로 쓰지 않음. 끝점(src/dst/entity_id)이 개인인 것은 허용. False면 중간 개인 허용.
    2. 생성자 `hub_ids`/`hub_file`: 허브 목록 주입(테스트·API용). 허브도 끝점은 허용, 중간 노드만 제외.
    3. `last_query_info` 키 고정: `hub_ids_excluded: list[str]`, `persons_excluded_as_intermediate: bool`, `as_of: date`(해석된 값), `rows: int`(Cypher 행 수), `truncated: bool`(행 수가 `MAX_PATH_ROWS`에 도달해 결과가 불완전할 수 있음, 경고 로그 동반). "결과에 허브 제외 사실 표시"는 이 속성으로 충족한다(0.4 모델 필드 추가 없음).
       - [v0.2.6, C-1, D-157] **키 2개 추가**(기존 키 5개의 이름·의미 불변):
         - `result_limited: bool` — 정렬 뒤 반환 상한(`limit`: `find_paths` 기본 10, `exposure` 기본 100)으로 자르기 **전** 후보 수가 `limit`보다 크면 true. 후보 수가 `limit`와 같거나 작으면 false(정확히 같아도 false). `truncated`(Cypher 행 상한)와 독립으로 판정한다.
         - `result_candidates: int` — 자르기 전 후보 수. `find_paths` = 노드열별 대표 경로 목록 길이(`min_confidence` 적용 뒤), `exposure` = 대표 경로가 1개 이상인 대상 기업 수. **내부 진단 전용 — API 헤더·본문으로 내보내지 않는다**(정확 전체 건수는 범위 밖, D-153 (a)). `truncated=true`면 이 값은 하한일 뿐이다.
         - 조기 반환(`src == dst`, `limit <= 0`)에서는 두 키가 없을 수 있다. 호출자(F-22)는 키가 없으면 `result_limited=false`로 읽는다.
    4. 대표 엣지 `PathEdge.props`의 `alt_relation_ids: list[str]`, `alt_evidence_ids: list[str]`: 같은 위치(노드 쌍)에서 대표로 뽑히지 않은 후보 관계와 그 근거. 후보가 대표 하나뿐이면 빈 리스트. F-11 PathEdge 출력 전용 키(`basis_date` 등, D-73)와 같이 **출력 전용** — `Relation.props` 입력에 쓰지 않는다.
  - [v0.2.4, D-92] **대표 엣지 선택 순서**(위치마다): (1) 0.5절 스냅샷 키 그룹별 첫 건 (2) `min_confidence` 필터 (3) 남은 후보 중 confidence 최대(동률은 스냅샷 정렬 순서). 어느 위치든 후보 0이면 그 노드열 제외. `Path.score` = 대표 엣지 confidence 곱.
  - [v0.2.4, D-92] **side 판정 기준**: 대상 기업별로 **최소 홉 경로들만** 본다. 그 경로들의 모든 엣지 `traversed`가 BACKWARD → UPSTREAM, 모두 FORWARD → DOWNSTREAM, 그 외(최소 홉 경로 간 방향이 다르거나 한 경로 안에 섞임) → MIXED. 더 긴 경로의 방향은 side에 반영하지 않는다(CQ-05 expected와 일치). 대표 경로는 (홉, score) 상위 최대 3개.
  - [v0.2.4, D-93 — 사용자 확인 필요] **`rel_types=None` 기본 정책**: 전 관계 유형을 탐색한다(현 구현 유지). 같은 위치에 서로 다른 유형이 평행하면 위 선택 순서대로 confidence 최대 하나가 대표가 되고, 다른 유형 관계는 `alt_relation_ids`로 붙는다(예: HOLDS_SHARES 1.0 대표, GUARANTEES 0.88 alt). M1 실데이터는 HOLDS_SHARES만 적재되므로 혼합은 픽스처에서만 생긴다. 유형별 의미가 필요한 호출자는 `rel_types`를 지정한다. M2(F-15 보증·신용보강 적재) 착수 시 재검토.
  - [v0.2.9, CR-17 메모] 경로·노출의 대표 엣지 선택은 M2에서도 HOLDS_SHARES 기준(0.5 5개 키) 그대로다. M2 유형을 경로에 넣을 때의 엣지 선택(보고서 단위 스냅샷과의 관계)은 **M3에서 정한다**(`neo4j_mapping.md` 5.5 끝). `MEMBER_OF_GROUP`은 기본 경로 유형에서 뺀다(허브화, 매핑 5.4 권고 채택 D-174 ④) — 구현은 T-55 캔버스(pm). 이 메모는 위 C-1 문구·아래 P-1 소절을 바꾸지 않는다.
  - 허브 노드(관계 수 상위, 예: 국민연금공단·대형 금융지주 등) 경유 폭발 방지: `config/hub_nodes.yaml`의 노드는 경로 중간 노드로 쓰지 않음(기본), 결과에 그 사실을 표시
  - [v0.2] **질의와 집계의 분리**(`neo4j_mapping.md` 5.3~5.4, `04_ontology_spec.md` 7장): Cypher는 **경로 단위 행**(노드열 + 엣지 목록)만 반환하고, 기업 단위 집계(최소 홉, 대표 경로 최대 3개, side 판정, 평행 관계 중 대표 엣지 선택)는 Python에서 한다. SPARQL(F-10 대조)과 같은 행 모양을 유지하기 위함
    - 경로의 모든 관계에 가시성 조건(0.5절), 중간 노드 개인 제외, 허브 제외(`$hub_ids` 또는 `:Hub`), 노드 중복 금지
    - 평행 관계: 노드열만 필요한 경우 DISTINCT 노드열, 근거가 필요한 경우 엣지 수준 경로를 모두 받아 노드열별로 0.5절 스냅샷 규칙(+ confidence 곱 최대, [v0.2.3, CR-11] 키에 출처 구분 포함 — F-11과 같은 키)으로 대표 경로 1개를 고르고 나머지 관계의 evidence_ids는 보조 근거로 붙일 수 있다
    - `max_hops`는 Cypher 파라미터로 받을 수 없으므로 Python에서 정수·상한(6) 검사 후 질의 문자열에 삽입
    - 성능 부족 시 QPP 패턴(`neo4j_mapping.md` 5.1)으로 교체 — 실측 후 결정
- **완료 조건**:
  - [ ] 픽스처에서 알려진 3홉 경로를 찾고, 존재하지 않는 경로는 빈 리스트
  - [ ] [v0.2] 픽스처(examples.ttl 구조)에서 `ontology/cq_queries/CQ-03/04/05.expected.json`과 같은 노드열·side 결과(as_of 최신, 2023-12-27 두 시점)
  - [ ] `max_hops` 상한 6 강제(초과 시 ValueError)
  - [ ] 실데이터 성능 SC-05 (p95 2초) — F-28이 측정
  - [ ] 모든 Path의 모든 edge에 evidence_ids 존재(SC-06)
  - [ ] [v0.2.4] 개인 중간 제외·끝점 허용·`exclude_persons=False` 해제, 허브 중간 제외·끝점 허용·`last_query_info` 기록, 평행 관계 대표+alt, 행 상한 도달 시 `truncated=True`(상한 monkeypatch) — T-21/T-22에서 확인됨
  - [ ] [v0.2.6, C-1] `result_limited`: 후보 수 > limit → true(반환 길이 = limit, `result_candidates` = 후보 수), 후보 수 = limit → false(경계값), 후보 수 < limit → false. 노출·경로 모두, `truncated`와 독립 (T-46)

#### F-12 M2(P-1) 확장 — T-46(C-1) 범위 아님 [v0.2.7, D-161 (5)]

> 이 소절은 M2 작업이다. T-46(C-1)은 위 v0.2.6 문구만 구현한다. P-1 작업 행·캔버스는 pm이 M2 작업 분해 때 만들고, **T-46 done 뒤** 같은 파일(`paths.py`)을 확장한다.

- **인터페이스(인자 추가, 모두 기본값이 있어 기존 호출과 호환)**:
  ```python
  Side = Literal["UPSTREAM", "DOWNSTREAM", "MIXED"]   # ExposureItem.side와 같은 값
  def exposure(self, entity_id: str, max_hops: int = 3, rel_types: list[RelType] | None = None,
               as_of: date | None = None, listed_only: bool = True, min_confidence: float = 0.0,
               limit: int = 100, exclude_persons: bool = True,
               sides: list[Side] | None = None,          # None = 전부(M1 동작)
               min_share_ratio: float | None = None,     # None = 지분율 필터 없음(M1 동작). 단위는 Relation.props.share_ratio와 같은 %(0~100)
               offset: int = 0) -> list[ExposureItem]
  def find_paths(self, src_id: str, dst_id: str, max_hops: int = 4, rel_types: list[RelType] | None = None,
                 as_of: date | None = None, min_confidence: float = 0.0, limit: int = 10,
                 exclude_persons: bool = True, offset: int = 0) -> list[Path]
  ```
- **적용 순서**: Cypher는 바꾸지 않는다. ~~대표 엣지·대표 경로 선택과 side 판정(위 v0.2.4 규칙)을 끝낸 뒤 Python에서 (1) `sides` 필터(대상 기업의 `side`가 목록에 있는 것만) (2) `min_share_ratio` 필터 (3) 기존 정렬 (4) `[offset : offset+limit]` 슬라이스 순으로 적용한다.~~ **[v0.2.18] 거르기가 있으면 조건을 먼저 적용하고 대표를 나중에 고른다. 아래 "F-12 거르기 규칙" 소절이 이 줄을 대신한다.**
- **`last_query_info`**: `result_candidates` = **필터 뒤·슬라이스 전** 후보 수(여전히 `truncated=true`면 하한). `result_limited`의 offset 확장은 "`result_candidates` > `offset + limit`(이 페이지 뒤에 더 있음)"을 **제안**한다 — `offset=0`이면 v0.2.6 정의와 같다. 확정은 P-1 캔버스에서 한다.
- **입력 검사**: `offset < 0`, `limit <= 0` 또는 상한 초과(상한은 pm·architect가 성능 실측으로 정함), `min_share_ratio`가 0~100 밖, `sides`에 정의 밖 값 → `ValueError`(F-22가 `INVALID_ARG` 422로 변환).
- **M2 작업 분해 때 결정(architect·pm, ~~미결~~)** — [v0.2.18] 두 건 모두 D-165 (7)(8)·D-174 ⑤로 확정됐다(경로의 모든 `HOLDS_SHARES` 엣지에 적용, None·"-"는 통과 못 함). 이 가운데 "`hops`·`side`는 거르기 전 값"만 아래 "F-12 거르기 규칙"이 바꾼다:
  1. `min_share_ratio > 0`일 때 지분율이 None인 엣지·원문 "-" 엣지를 뺄지. D-127은 0주와 "-"의 구분 보존을 요구한다. 준비 보고서 제안은 "빼고, 포함하는 별도 인자는 두지 않음"(미확정).
  2. 필터 단위: 대상 기업의 대표 경로 **전체 엣지**에 걸지, **대표 엣지(예: 첫 엣지 또는 대상에 닿는 마지막 엣지)**에 걸지. 대표 경로 일부만 조건을 만족할 때 그 기업을 남길지·경로만 뺄지도 함께 정한다.
- 범위 밖: L2 정확 건수(Cypher 행 상한과 무관한 전체 건수, M3 F-13 착수 때 재검토), 정렬 옵션(Could, 점수 정렬은 F-13과 겹침), 페이지 간 캐시(페이지마다 전체 질의 재실행 — 페이지당 시간 = 첫 페이지 시간).
- **완료 조건(P-1)**:
  - [ ] **회귀**: 새 인자를 모두 생략한 호출의 결과·순서·`last_query_info` 기존 키가 M1(v0.2.6 구현)과 같다 — 픽스처 노출·경로 전 케이스 비교
  - [ ] `sides` 단일·복수·전부 지정별 픽스처 테스트(결과의 side가 모두 지정 목록 안, 전부 지정 = 미지정과 같음)
  - [ ] `min_share_ratio` 경계값(같은 값 포함 여부)과 위 미결 1·2의 확정 규칙대로 None·"-" 엣지 처리 테스트
  - [ ] `offset`·`limit` 페이지: 연속 페이지를 이으면 `offset=0, limit=충분히 큼`의 결과와 같고 중복·누락 0. `offset ≥ 후보 수`면 빈 리스트
  - [ ] `result_candidates`가 필터 뒤 후보 수와 같음, 입력 검사 `ValueError` 케이스
  - [ ] 실데이터 SC-05 표본 재측정 p95 ≤ 2초(필터·페이지 인자 포함 호출, F-28)

> **요청 시간 상한 [v0.2.24, T-110]**: `PathFinder`의 질의도 F-22 "요청 시간 상한과 DB 오류 구분"을 따른다. 인자, 결과, `last_query_info`는 바꾸지 않는다. 시간이 다 되면 일부 결과 대신 `RequestTimeout`을 낸다.

#### F-12 거르기 규칙 [v0.2.18, E-1 (가)]

> 사용자 결정(2026-12-26): "응, M2에서 거르기만 수정하는 걸로 QA 검증까지 진행해줘". `sides`·`min_share_ratio`를 준 `exposure` 호출에만 적용한다. T-55 캔버스 R2와 R4의 "`hops`·`side`는 필터 전 값"을 대신한다. 배경은 `docs/eval/eval_M2.md` 4장 문제 1이다.

**원칙**: 조건을 모두 만족하는 경로가 `max_hops` 안에 하나라도 있으면 그 기업은 결과에 나온다. `hops`·`side`·대표 경로·정렬·건수는 모두 조건을 만족한 경로만으로 계산한다.

**0. 거르기가 없는 호출(불변)**
- `min_share_ratio`가 None 또는 0이면 지분율 조건이 없다. `sides`가 None, 빈 목록, 세 값 전부(순서·중복 무관) 중 하나면 방향 조건이 없다.
- 두 조건이 모두 없으면 지금 코드 경로를 그대로 쓰고, 응답은 바이트 단위로 지금과 같다. `find_paths`와 `/paths`도 그대로다.
- `sides=[]`는 지금 0건을 돌려준다. 이를 "조건 없음"으로 바꾼다. `rel_types`의 빈 목록과 같은 뜻으로 맞추고, 실수로 빈 목록을 넘겼을 때 0건을 "없음"으로 읽지 않게 하기 위해서다. HTTP로는 빈 목록을 보낼 수 없어 API 동작은 바뀌지 않는다.

**1. 후보 엣지**
- 노드열의 각 위치에서 스냅샷 선택(그룹별 첫 건)과 `min_confidence`까지 끝난 엣지가 후보다. 순서는 지금과 같다: confidence 내림차순, 그다음 스냅샷 정렬 순서.
- 스냅샷 선택은 거르기보다 먼저다. 같은 스냅샷 그룹의 최신 값이 8%이고 옛 값이 12%면 10% 조건에 걸리지 않는다. 옛 값으로 되돌아가지 않는다.

**2. 지분율 조건**(`min_share_ratio > 0`)
- `HOLDS_SHARES` 엣지는 `share_ratio`가 숫자이고 기준 이상이어야 통과한다. 같은 값은 통과한다.
- None, 원문 "-", 0.0은 통과하지 못한다. 주식 수(`shares`)는 보지 않는다. 0주인데 지분율이 양수로 공시된 엣지는 지분율로만 판단한다.
- 다른 관계 유형의 엣지는 이 조건과 무관하게 통과한다(D-165 (7)). 지분만 보려면 `rel_types=HOLDS_SHARES`를 함께 준다.
- 경로의 **모든** `HOLDS_SHARES` 엣지가 통과해야 한다. 홉끼리 곱하지 않고, 보통주와 우선주나 여러 공시의 지분율을 더하지 않는다.

**3. 방향 조건**(`sides`)
- 방향은 노드열마다 위치별로 엣지를 하나씩 고른 **경로 하나**에 대해 정한다. 모두 BACKWARD면 UPSTREAM, 모두 FORWARD면 DOWNSTREAM, 섞이면 MIXED다. 1홉 경로는 MIXED가 될 수 없다.
- 요청한 방향마다 따로 판정한다. 최소 홉으로 먼저 줄이지 않고 `max_hops` 안의 모든 길이를 본다.

| 요청 방향 | 나오는 조건 | `paths` 후보 | `hops` |
|---|---|---|---|
| UPSTREAM | 모든 위치에 BACKWARD 후보가 있는 노드열이 있다 | 그런 노드열마다 1개 | 그중 최소 |
| DOWNSTREAM | 모든 위치에 FORWARD 후보가 있는 노드열이 있다 | 그런 노드열마다 1개 | 그중 최소 |
| MIXED | 어떤 길이 h에서 경로들의 엣지에 두 방향이 모두 있다. 섞인 경로 하나여도 되고, 위쪽 경로와 아래쪽 경로가 같은 길이로 함께 있어도 된다 | 길이가 `hops` 이상인 노드열마다 1개. 섞인 조합이 있으면 그것, 없으면 기본 조합 | 그런 h 중 최소 |

- 두 회사가 서로 직접 보유하면 UPSTREAM과 DOWNSTREAM 요청에 각각 나오고, 그것만으로는 MIXED가 아니다.
- **두 조건을 함께 주면 같은 경로의 같은 엣지가 둘 다 만족해야 한다.** 지분율로 후보를 줄인 뒤 남은 엣지로 방향을 판정한다.
- `sides`를 여러 개 주면 결과 기업은 방향별로 따로 물은 결과의 합집합이다. 한 기업은 한 번만 나오고 한 방향으로만 보여 준다. 고르는 순서: (1) `hops`가 작은 방향 (2) 지분율 조건만 적용했을 때의 `side`와 같은 방향 (3) 첫 경로의 score가 큰 방향 (4) UPSTREAM, DOWNSTREAM, MIXED 순.
- **이 해석을 고른 이유**: "X가 10% 이상 보유한 회사"를 물은 애널리스트는 그런 지분이 있으면 나오기를 기대한다. 더 짧은 다른 방향의 관계가 있다는 이유로 빼면 같은 누락이 다시 생긴다. 지분율 조건도 이미 모든 길이의 경로를 본다.

**4. 엣지 조합 고르기**
- 조건을 만족하는 조합 중 score(confidence 곱)가 가장 큰 것을 쓴다. 같으면 위치별 후보 순위를 앞 위치부터 비교해 작은 것을 쓴다.
- UPSTREAM, DOWNSTREAM, 지분율만 있는 경우에는 위치마다 남은 후보의 첫 건을 고르면 된다.
- MIXED도 조합을 모두 만들지 않는다. 위치별 첫 건이 이미 섞였으면 그대로 쓴다. 한 방향뿐이면 반대 방향 후보가 있는 위치 하나만 그 위치의 첫 반대 후보로 바꾼다. 바꾼 뒤 score가 가장 큰 위치를 고르고, 같으면 가장 뒤 위치를 고른다. 2홉 이상에서만 하며, 바꿀 위치가 없으면 섞인 조합은 없다.
- 남은 후보 중 지분율이 가장 큰 것을 고르지는 않는다. 대표 기준 변경은 이번 범위가 아니다.

**5. 응답 필드(거르기가 있을 때)**

| 필드 | 뜻 |
|---|---|
| `paths` | 조건을 만족한 경로만. (홉, score 내림차순, 노드열) 순 상위 3개. 보이는 모든 엣지가 조건을 만족한다 |
| `hops` | 조건을 만족한 경로의 최소 홉. `paths[0].hops`와 항상 같다 |
| `side` | `sides`가 있으면 3번에서 정한 방향(항상 요청 목록 안). 지분율만 있으면 통과한 최소 홉 경로에 v0.2.4 규칙을 적용한 값 |
| `score`, `path_id` | 보이는 엣지로 계산한다. 계산식은 그대로다 |
| `alt_relation_ids`, `alt_evidence_ids` | 같은 위치에서 같은 조건을 통과한 나머지 후보. 탈락한 후보는 넣지 않는다. UPSTREAM·DOWNSTREAM은 그 방향과 지분율을 모두 통과한 것, MIXED와 지분율만 있는 경우는 지분율을 통과한 것이다. 나머지가 없으면 지금처럼 두 키를 넣지 않는다 |

- `side`가 MIXED면 보이는 경로만으로 두 방향이 드러나야 한다. 상위 3개의 엣지가 한 방향뿐이면 세 번째를, 길이가 `hops`인 나머지 경로 중 반대 방향 엣지가 있는 첫 경로로 바꾼다. 상위 3개도 길이가 모두 `hops`라 순서는 유지된다.

**6. 정렬·페이지·진단값**
- 정렬은 (1) `hops` (2) 경로 수 내림차순 (3) entity_id다. (1)과 (2)는 거른 뒤 값이며, 경로 수는 3개로 자르기 전 개수다. 그다음 `[offset : offset+limit]`로 자른다.
- `result_candidates` = 거른 뒤, 자르기 전 기업 수. `result_limited` = `result_candidates > offset + limit`. `rows`·`truncated`는 거르기와 무관하게 탐색 단계의 값이다. `truncated=true`면 거른 결과에도 빠진 기업이 있을 수 있다.
- 방향별 건수를 더하면 전체보다 클 수 있다. 한 기업이 여러 방향에 나올 수 있기 때문이다.

**7. 의사코드**
```python
# slots: 위치별 후보(1번까지 끝난 것, 순서 유지). 대상 기업마다 노드열은 한 번만 묶는다
share = min_share_ratio or None
want = None if not sides or set(sides) == {"UPSTREAM", "DOWNSTREAM", "MIXED"} else set(sides)
if share is None and want is None:
    지금 코드 그대로

for target:
    seqs = {ns: [[e for e in slot if passes_share(e, share)] for slot in slots]}
    seqs = 모든 위치에 후보가 남은 노드열만
    base = [first_of_each_slot(ns) for ns in seqs]            # 지분율만 적용한 기본 조합
    if not base: continue
    base_side = side_of(최소 홉인 base 경로)                    # 기존 _side
    if want is None:
        chosen = (base_side, base)
    else:
        found = {}
        for s in want:
            if s == "MIXED":
                pool = [mixed_combo(ns) or first_of_each_slot(ns) for ns in seqs]
                h = min(길이 h, 단 side_of(길이 h인 pool 경로) == "MIXED")   # 없으면 이 방향은 제외
                found[s] = [p for p in pool if p.hops >= h]
            else:
                found[s] = [위치마다 방향 s인 첫 후보, 모든 위치에 있는 노드열만]   # 비면 이 방향은 제외
        if not found: continue
        chosen = 3번의 순서로 고른 방향과 그 경로
    paths = sorted(chosen.paths, key=(hops, -score, node_ids))
    item = (paths[0].hops, -len(paths), target, chosen.side, top3(paths, chosen.side))
정렬 → 건수 기록 → 슬라이스
```

**8. 예시**(지분율 %, X = 조회 기업, 1·2홉 모두 `max_hops` 안)

| # | 그래프 | 요청 | 결과 |
|---|---|---|---|
| G1 | X→Y 9.44, Y→X 39.72 | 10 | Y, UPSTREAM, 39.72 |
| | | `DOWNSTREAM` / `UPSTREAM` / `MIXED` | 9.44 / 39.72 / 없음 |
| | | 10 + `DOWNSTREAM` | 없음(9.44는 기준 미달, 39.72는 반대 방향) |
| G2 | X→Y 보통주 26.13, 우선주 0.86 | 10 | Y, DOWNSTREAM, 26.13. 0.86은 `alt_*`에 없음 |
| G3 | X→Y 보통주 6, 우선주 5 | 10 | 없음(더하지 않음) |
| G4 | X→Y 0.5, X→A 30, A→Y 20 | 10 | Y, `hops` 2, DOWNSTREAM, 경로는 A를 지나는 것 하나 |
| G5 | X→A 5, A→X 40, A→Y 50 | `DOWNSTREAM` / `MIXED` / `UPSTREAM` | Y: X→A→Y / X←A→Y / 없음 |
| | | 10 | Y, MIXED, X←A→Y |
| | | 10 + `DOWNSTREAM` | Y 없음 |
| G6 | X→A→Y, Y→B→X, 모두 30, confidence 같음 | 방향 하나씩 | 세 방향 모두 Y가 나옴. MIXED는 경로 2개 |
| | | `UPSTREAM`+`DOWNSTREAM` | Y 한 번, UPSTREAM |
| G7 | Y→X 30, X→A→Y 모두 30 | `DOWNSTREAM` | Y, `hops` 2. 거르지 않으면 `hops` 1, UPSTREAM |
| G8 | X→Y 2, A→X 30, A→Y 30 | 10 + `DOWNSTREAM` | Y 없음 |

**9. 전에 나오던 기업이 빠지는 경우**
- 조건을 하나만 주면 빠지지 않는다. 전에 통과한 대표 경로가 새 규칙에서도 그대로 후보이기 때문이다.
- 두 조건을 함께 주면 빠질 수 있다. G8이 그 예다. 전에는 `side`를 직접 보유 2%로 정하고 지분율은 X←A→Y로 통과시켜, "DOWNSTREAM, 10% 이상"에 두 조건을 함께 만족하지 않는 Y가 나왔다. 이 경우는 빠지는 것이 맞다.
- 거른 결과의 기업은 항상 같은 요청에서 거르기만 뺀 결과(전체 페이지)의 부분집합이다.

**10. 알려진 한계(M3에서 정함)**
- 거르지 않은 목록의 대표값은 그대로다. 한진칼(2023-12-27)의 대한항공은 거르지 않으면 계속 우선주 0.86%로 보인다.
- 거른 목록도 통과한 지분이 여럿이면 가장 큰 값을 보여 준다고 보장하지 않는다. NI스틸을 5%로 거르면 문배철강은 9.44%(DOWNSTREAM)로 보이고 39.72%는 `alt_*`에 ID로만 있다. 두 방향을 따로 요청하면 둘 다 확인할 수 있다.
- 대표 관계를 고르는 기준은 M3에서 F-13·F-17을 설계할 때 정한다.

- **범위 밖**: 대표 관계 기준 변경, 지분율 합산, 정렬 옵션, 새 인자·새 응답 필드, Cypher·스키마·인덱스 변경, `/paths` 거르기.
- **완료 조건(거르기)**:
  - [ ] **실데이터 세 사례**(7687 읽기만, 1홉): NI스틸 `00116301` 10% → 문배철강 `00121570` UPSTREAM 39.72 / 한진칼 `00983040` `as_of=2023-12-27` 10% → 대한항공 `00113526` DOWNSTREAM 26.13 / 삼성전자 `00126380` 1%와 `DOWNSTREAM` 각각 → 동진쎄미켐 `00118804` DOWNSTREAM 4.8. 전에 같은 요청에 나오던 기업은 모두 남아 있다
  - [ ] **작은 그래프**: 8번의 G1~G8을 DB 없이 시험한다. 같은 스냅샷 그룹의 최신 8%·옛 12%(10%면 없음), MIXED의 세 번째 경로 교체도 넣는다
  - [ ] **경계값**: 같은 값 통과, 바로 아래 탈락, None·"-"·0.0 탈락(기준 > 0), 0주·지분율 2%는 1% 기준 통과, 비-`HOLDS_SHARES` 통과. `min_share_ratio=0`, `sides=[]`, 세 방향 전부는 각각 인자 생략과 같다
  - [ ] **무필터 불변**: 거르기를 뺀 `exposure`·`find_paths`의 결과와 `last_query_info`가 변경 전 코드와 같다(픽스처 전 케이스). 실데이터에서 고정한 요청 묶음의 `/exposure`·`/paths` 본문이 변경 전후 바이트 단위로 같고 `X-KGraph-*` 헤더도 같다
  - [ ] **기준 구현과 비교**: 시험 코드에 위치별 후보를 전부 조합하는 단순 구현을 두고, 고정 시드의 작은 무작위 그래프 200개 이상에서 비교한다(평행 엣지·양방향·confidence 차이·None 포함, 1~3홉). 거르기는 지분율만, 방향의 모든 부분집합, 둘 다를 넣는다. 기업 목록과 순서, `hops`, `side`, 경로와 엣지 ID, `alt_*`, `result_candidates`가 모두 같아야 한다. 기준 구현은 `paths.py`의 선택 함수를 부르지 않는다
  - [ ] **응답 일관성**: 위 무작위 그래프의 모든 거른 결과에서 `hops == paths[0].hops`, `side`가 요청 목록 안, `sides`를 준 요청에서 UPSTREAM·DOWNSTREAM이면 보이는 엣지가 모두 그 방향(지분율만 준 요청은 `hops`와 길이가 같은 경로의 엣지만 해당. 더 긴 경로에는 다른 방향이 보일 수 있음), MIXED면 보이는 엣지에 두 방향이 모두 있음, 보이는 `HOLDS_SHARES` 엣지가 모두 기준 이상
  - [ ] **합집합·페이지**: 여러 방향의 기업 집합 = 방향별 집합의 합집합. 거른 결과의 페이지를 이으면 한 번에 받은 것과 같고 중복·누락 0
  - [ ] **성능**: SC-05는 거르지 않은 기존 표본으로 1회 측정해 판정한다. 같은 노출 표본에 10%, `DOWNSTREAM`, 둘 다를 준 시간은 참고로만 적는다. 시험에서 시간을 단언하지 않는다

### F-13 파급 분석 엔진 (M3, Must, 난이도 상)

- **설명**: 이벤트 대상 기업에서 관계를 따라 충격을 전파해 영향 기업을 점수화·분류한다. **LLM을 쓰지 않는 결정론적·설명 가능한 규칙 모델**이며, 파라미터는 `config/impact.yaml`.
- **전파 규칙(v1, 기본값은 백테스트로 조정)**:

  | 부실 기업 D와의 관계 | 영향받는 쪽 | 기본 가중치 w |
  |---|---|---|
  | 영향 쪽이 D의 지분 보유(HOLDS_SHARES, 영향→D) | 출자자 | 장부가액/출자자 자기자본(상한 1); 재무 없으면 지분율/100 x 0.5 |
  | 영향 쪽이 D의 채무 보증(GUARANTEES/CREDIT_ENHANCEMENT, 영향→D) | 보증인 | 보증액/보증인 자기자본(상한 1); 없으면 0.5 |
  | 영향 쪽이 D에 공급(SUPPLIES_TO, 영향→D) | 공급사(매출채권) | 매출비중/100 |
  | D가 영향 쪽 지분 보유(D→영향) | 피출자 자회사 | 0.3 x 지분율/100 (지원 중단) |
  | D가 영향 쪽을 위해 보증(D→영향) | 피보증인 | 0.4 (보증 소멸 위험) |
  | 같은 기업집단(MEMBER_OF_GROUP 공유) | 계열사 | 0.2 |

  - 경로 점수 = Π(w_i x confidence_i) x decay^(hops-1), decay 기본 0.5. 노드 점수 = 최대 경로 점수. 최대 홉 기본 3.
  - 방향: 위 규칙으로 도달 = NEGATIVE. 동일 KSIC 업종 상장사 중 연결 경로가 없는 상위 N개 = POSITIVE_HYPOTHESIS(점수 상한 0.1, rationale에 "가설: 경쟁사 반사이익 가능성, 공시 근거 없음" 명시). [v0.2.19] 수혜는 가설로만 표시한다(Q8 결정, D-398 ⑥).
  - `rationale`은 템플릿 문장(예: "{A}는 {D}의 지분 {r}%를 보유(장부가 {v}억원, 자기자본의 {p}%) [근거: {rcept_no}]")
- **인터페이스**:
  ```python
  class ImpactEngine:
      def __init__(self, svc: GraphService, finder: PathFinder, params: ImpactParams): ...
      def simulate(self, event: Event, as_of: date | None = None, max_hops: int = 3,
                   top_k: int = 50, listed_only: bool = True) -> ImpactResult
  class ImpactParams(BaseModel): ...   # config/impact.yaml 로드, 위 표 값
  ```
  - [v0.2.22] **`top_k` 기본값 50은 백테스트의 K보다 작을 수 있다.** K는 판정용 라벨 수이고(D-418, F-30), 네 가지 결과는 각각 자기 라벨 수를 K로 쓴다. 기본값으로 부르면 순위 목록이 K에 못 미치게 잘려 재현율이 실제보다 낮게 나올 수 있다. 그래서 F-30은 기본값에 기대지 않고 필요한 순위까지 나오도록 `top_k`를 직접 넘긴다. 넘길 값은 F-30 캔버스에서 정하며, 순위에서 빼는 수혜 가설 기업도 `top_k`에 세는지 함께 확인한다. 기본값은 그대로 둔다
  - `limitations` 기본 문구: 공시 관계만 반영, 비공시 PF/ABCP 미포함, 익명 거래처 미반영 등
- **완료 조건**:
  - [ ] 픽스처에서 손으로 계산한 점수와 일치(5개 케이스)
  - [ ] as_of 이후 공시 관계가 결과에 섞이지 않음(누수 테스트)
  - [ ] 동일 입력 동일 출력(결정론)
  - [ ] 실데이터 3홉 시뮬레이션 5초 이내
  - [ ] 모든 ImpactItem에 best_path와 rationale 1개 이상(POSITIVE_HYPOTHESIS 제외)

### F-14 추출 대상 섹션 선별·청크 (M2, Must)

- **설명**: `ParsedDoc`에서 관계 정보가 있는 섹션만 골라 LLM 입력 청크로 만든다. 비용 통제의 핵심.
- **대상 섹션(초안)**: 사업보고서 "II. 사업의 내용"(주요 매출처·원재료 매입처), "대주주 등과의 거래내용"(채무보증·담보), "그 밖에 투자자 보호를 위하여 필요한 사항" 중 우발부채·채무보증·약정(PF 신용보강), 연결재무제표 주석 중 우발부채·약정사항. 키워드 사전 `config/extract_sections.yaml`.
  - [v0.2.15] **(D-304·D-305 반영, 2026-12-14) 규칙 v2**: 대상 섹션에 "XI. 1. 공시내용 진행 및 변경사항"(단일판매·공급계약, 대상 유형 SUPPLIES_TO)을 추가한다. 연결재무제표 주석이 표 없이 200자 미만이면(앞뒤 공백 제외) 연결 주석이 없는 것으로 보고 재무제표 주석(별도 주석)으로 대체한다. 키워드 사전은 `config/extract_sections_v2.yaml`이고 v1 파일은 고치지 않는다.
  - [v0.2.15] **규칙 버전과 적용 시점**: 규칙 버전은 `rules_version`으로 구분한다. **기본값은 `v1`이며 T-92 단계 C에서 `v2`로 바뀐다**(T-75 3회차 가져오기 커밋 뒤, `docs/specs/T-92.md` 2.2·2.5).
- **인터페이스**:
  ```python
  class Chunk(BaseModel):
      chunk_id: str; rcept_no: str; section_id: str; section_title: str
      text: str                 # 표는 마크다운 표로 직렬화
      char_start: int; char_end: int
      target_rel_types: list[RelType]
  def select_chunks(doc: ParsedDoc, max_chars: int = 12000) -> list[Chunk]
  ```
  - [v0.2.9, CR-14] **SC-09 재현을 위한 추가**(spec 16.2):
    - `Chunk`에 `text_sha1: str` 추가 = sha1(`text`.encode("utf-8")) 소문자 hex 40자. F-16이 이 값을 Evidence `source_text_sha1`에, `section_id`를 Evidence `section_id`에 그대로 넣는다.
    - **결정론**: 같은 `ParsedDoc`·같은 `max_chars`·같은 `config/extract_sections.yaml`이면 같은 청크 목록(같은 `text`·`text_sha1`·순서). 재생성 함수 `rebuild_section_chunks(doc: ParsedDoc, section_id: str, max_chars: int = 12000) -> list[Chunk]`(그 섹션에서 나오는 청크만, `select_chunks` 결과의 해당 섹션 부분과 같음)로 근거의 (rcept_no, section_id)에서 청크를 다시 만든다. 청크 규칙(직렬화·분할·max_chars)을 바꾸면 기존 근거의 sha1 검증이 "검증 불가"가 되므로 바꿀 때는 F-15 `prompt_version` 또는 F-16 `pipeline_version`을 올리고 재추출 여부를 pm에 알린다.
  - [v0.2.15, D-305] **`rules_version` 인자**: `select_chunks`·`rebuild_section_chunks`에 키워드 전용 인자 `rules_version: str | None = None`을 더한다. None이면 모듈 상수 `DEFAULT_RULES_VERSION`을 쓰고, 모르는 이름은 `ValueError`다. 위 결정론 조건에는 같은 `rules_version`도 포함된다. 근거 청크를 다시 만들 때는 추출 때와 같은 버전을 쓴다.
  - [v0.2.10, D-203 (4)] **섹션 선택은 제목 기준**: 키워드 사전은 섹션 **제목**(정규화한 문자열)에 맞춘다. `section_id`로 고르지 않는다 — 로마 숫자 대목차 ID만 문서 간 안정하고 `【…】` 대목차 하위 순번 ID는 정정본에서 달라지기 때문(F-05 v0.2.10 규칙). 선택된 청크의 `Chunk.section_id`는 그 문서 안의 ID를 그대로 기록한다(같은 `ParsedDoc`에서 `rebuild_section_chunks`로 재생성하는 데는 문서 안 ID로 충분). level 0 섹션(`COVER`·`CORRECTION`·폴백 `ALL`)은 선택 대상이 아니며, 폴백 `ALL`만 있는 문서의 처리는 F-14 캔버스(T-72)에서 정한다. 금융지주 중목차 차이 등 제목 변이 목록은 `docs/reports/t70_report.md` 9장.
  - [v0.2.10, D-203 (3)] **"전체 문서의 20%" 정의**(아래 AC): 분모 = 그 `ParsedDoc`의 모든 섹션 `text` 글자 수 합(`[TABLE:k]` 자리표시 포함) + 모든 표를 F-14 직렬화(마크다운 표) 했을 때의 글자 수 합. 분자 = 그 문서에서 선택된 청크 `text` 글자 수 합(청크 안 표는 직렬화된 상태). 글자 수 = Python `len(str)`. 평문만 분모로 쓰지 않는다(표를 빼면 분모가 작아져 비율이 과대해지고, LLM 입력 비용과 맞지 않음). 리포트에는 문서별 분자·분모와 평문·표 직렬화 각각의 값, 청크 수를 함께 적는다.
- **완료 조건**:
  - [ ] [v0.2.9, CR-14] 같은 입력 2회 실행 시 청크·`text_sha1` 동일, `rebuild_section_chunks` 결과가 `select_chunks`의 같은 섹션 청크와 같음, `text_sha1` = 청크 `text` UTF-8 SHA-1
  - [ ] F-29 정답셋 문서에서 정답 관계가 들어 있는 섹션의 **95% 이상**이 선택됨(섹션 재현율)
  - [ ] 문서당 평균 선택 분량이 전체 문서의 20% 이하(비용 통제), 수치 리포트 — [v0.2.10] 분자·분모 정의는 위 "전체 문서의 20% 정의"(평문 + 표 직렬화 글자 합)
  - [ ] 표가 청크 경계에서 잘리지 않음

### F-15 LLM 관계 추출기 (M2, Must, 난이도 상)

> [v0.2.17] **D-367 — M2 구현 완료·측정 미달(T-79, D-366), 운영 실행·SC 판정은 M3.** Haiku 5.5 3회차 개발용 재현율 SC-07 0.113·SC-08 0.151(`docs/reports/t79_report.md`). 유니버스 실행(T-80)과 SC-07·08·09 판정은 M3에서, [v0.2.20] 추출 방식은 ②로 정해졌다(D-408, 사용자). M3에서 F-15는 **표 밖 문장**을 맡고, 애매한 표는 칸 뜻만 판단한다. 표의 행은 F-33이 읽는다. 유료 호출 승인액은 $0이다. SC 기준값·인터페이스·AC 불변. [v0.2.22] 다만 `ExtractionResult`의 버전 칸은 아래 인터페이스의 CR-22대로 바뀐다.

- **설명**: Claude API로 청크에서 관계를 구조화 추출. 출력은 JSON 스키마 강제(tool use 또는 structured output). 모델명은 설정값(PRD Q3).
- **출력 스키마**:
  ```json
  {
    "chunk_id": "...",
    "relations": [{
      "rel_type": "GUARANTEES | CREDIT_ENHANCEMENT | SUPPLIES_TO | HOLDS_SHARES | MEMBER_OF_GROUP",
      "subject_name": "보증인/공급사/출자자 원문 표기",
      "object_name": "피보증인/매출처/피출자 원문 표기 (익명이면 원문 그대로, is_anonymous=true)",
      "is_anonymous": false,
      "creditor_name": null,
      "amount": 150000, "amount_unit_raw": "백만원", "currency": "KRW",
      "amount_basis": "LIMIT | BALANCE | UNSPECIFIED",
      "ratio_pct": null,
      "product": null,
      "enhancement_type": "채무보증 | 채무인수 | 자금보충 | 책임준공 | 기타",
      "start_date": "2023-03-31", "end_date": null,
      "basis_date": "2023-12-31",
      "evidence_text": "원문에서 그대로 복사한 문장 또는 표 행",
      "confidence": 0.0
    }]
  }
  ```
  - [v0.2.9, CR-19] **`rel_type` 허용 값**: GUARANTEES, CREDIT_ENHANCEMENT, SUPPLIES_TO, 그리고 **MEMBER_OF_GROUP은 Q7 (b) 경로(사업보고서 계열회사 현황 추출)를 쓸 때만**(설정으로 켬, 기본 꺼짐). **HOLDS_SHARES는 출력하지 않는다**(정형 API F-03이 있음) — 위 예시의 `HOLDS_SHARES`는 v0.2.9부터 허용 값이 아니다. 도구(JSON) 스키마 enum에서 빼고, 응답에 나오면 F-16이 폐기(사유 `REL_TYPE_NOT_ALLOWED`).
  - [v0.2.9, CR-12] `enhancement_type`은 **원문 한글 그대로**(채무보증 | 채무인수 | 자금보충 | 책임준공 | 기타) 낸다 — 영문 코드·GUARANTEES 전환은 F-16이 한다. `amount_basis`: 원문이 한도인지 잔액(실행액)인지. 둘 다 있으면 BALANCE 값 1건, 알 수 없으면 UNSPECIFIED. `currency`는 ISO 4217 3자리. `amount`는 원문 숫자, 단위는 `amount_unit_raw`(곱하기는 F-16).
  - [v0.2.14] **(D-258 (a) 사용자 결정 2026-12-10) 선택 필드 `product`**: SUPPLIES_TO 관계의 **거래 품목 원문 문자열**(예: "반도체 기판"). 원문에 품목이 없으면 `null`이거나 키를 생략한다(둘 다 허용, 같은 뜻). 원문 표기 그대로 — 요약·번역·분류 코드화·여러 품목 합치기 재작성 금지(원문 한 칸에 여러 품목이 적혀 있으면 그 칸 그대로). 빈 문자열은 `null`과 같게 본다(도구 스키마에서 금지하거나 F-15가 `null`로 바꿈 — T-76 후속 캔버스에서 정함). SUPPLIES_TO가 아닌 유형은 `null`(값이 와도 F-16이 저장하지 않음). 이 필드는 F-16 [CR-13] "`product` 원문"의 입력이고 0.4 SUPPLIES_TO `props.product`로 그대로 간다. 필수 필드·TP 판정 조건이 아니다.
  - [v0.2.9, CR-14] `ExtractionResult`의 `model`·`prompt_version`은 F-16이 `ExtractionActivity`(+ F-16 `pipeline_version`)를 만드는 입력이다. `model`은 모델 ID 원문(설정값) 그대로. [v0.2.22, CR-22] `rule_version`도 같은 입력이다. 모델을 쓰지 않은 결과(경로 A)는 `model`과 `prompt_version`을 비운다.
- **인터페이스**:
  ```python
  class LlmExtractor:
      def __init__(self, settings: Settings, model: str, prompt_version: str): ...
      def extract(self, chunk: Chunk) -> ExtractionResult
  class ExtractionResult(BaseModel):
      chunk_id: str
      # [v0.2.22, CR-22] model·prompt_version은 선택으로 바뀌고 rule_version이 추가됨(spec 17.12, 구현 T-119).
      #   허용 조합은 0.4 ExtractionActivity의 A·B·C 세 가지뿐이다. LlmExtractor.extract()의 결과는 C다
      model: str | None = None
      prompt_version: str | None = None
      rule_version: str | None = None     # F-33 RULES_VERSION. LLM만 쓴 결과(C)는 None
      relations: list[dict]     # 위 스키마
      input_tokens: int; output_tokens: int; latency_ms: int
      raw_response_path: Path | None = None   # data/raw/llm/{chunk_id}_{prompt_version}.json. LLM 응답이 없으면 None(지금 코드와 같음)
  # CLI: python -m kgraph.extract.run --rcept-list targets.txt --model <설정값> --budget-usd 50
  ```
  - 프롬프트는 `src/kgraph/extract/prompts/{prompt_version}.md`로 버전 관리
  - [v0.2.15] **(D-304·D-305 반영, 2026-12-14) 프롬프트 v2의 공급계약 기준**: 프롬프트 v2부터 II.4의 건별 수주현황 표(발주처별 도급액·완성공사액·계약잔액)에서는 SUPPLIES_TO를 출력하지 않는다. II.4의 주요 매출처와 거래처가 적힌 매출실적은 지금처럼 출력한다. XI.1 실적표는 당기 판매·공급금액이 0보다 큰 계약만 당기 금액으로 출력한다. 이 XI.1 조건은 확정이다(사용자 결정 2026-12-14, 3장 U-14). 상세 기준은 `docs/specs/T-92.md` 2.3이며 정답셋과 같은 기준을 쓴다. 짝이 되는 F-14 규칙 v2는 T-92 단계 C에서 기본값이 된다. 프롬프트 v2는 실행할 때 `--prompt-version v2`로 지정한다(CLI 기본값은 `v1`).
  - 같은 (chunk_id, model, prompt_version)은 캐시 재사용, 재호출 없음. [v0.2.22, CR-22] `rule_version`을 더해도 캐시 형식은 바뀌지 않는다
  - 예산(`--budget-usd`) 초과 예상 시 중단
  - [v0.2.7, D-161 (1)(2)] ~~모델은 Haiku 5.5·Sonnet 5.5를 F-29 정답셋으로 비교해 SC-07·08을 넘는 것 중 싼 쪽, Opus 5.5는 둘 다 미달일 때만 시험.~~ ([v0.2.11] 아래 D-237 항목으로 대체) 추출 대상은 PRD Q4 (b) 유니버스(약 300~500사 × 3개년). **M2 전체 LLM 비용 상한 $300**(실행별 `--budget-usd`의 합이 이를 넘지 않게, 50% 사용 시 pm 알림). 대량 실행은 Batch API(50% 할인) 사용을 검토한다. 위 CLI 예시의 `50`은 예시값이다.
  - [v0.2.10, D-189 (3)·D-192·D-199·D-200] **비용 통제(실행 규칙)**:
    - **유지**: 실호출 작업은 실행 전 pm이 예상 비용을 사용자에게 보고하고 **사전 승인**을 받는다. 실행별 `--budget-usd` = min(사용자 승인액, 사용자가 알려 준 잔액). 누적 원장 **$150(50%) 도달 시 pm 알림 → 사용자 보고**, 누적 **$300을 넘게 될 실행은 시작 금지**. 구현 작업(T-76~T-78)은 실호출 0.
    - **Console 월 지출 한도는 설정하지 않는다**(D-192) — 이중 방어의 두 번째가 없으므로 `--budget-usd` 사전 중단이 유일한 코드 방어다(예산 초과 전 중단 테스트 필수).
    - **자동 충전(auto-reload)은 꺼져 있고 켜지 않는다**(D-199) — 사용자가 충전한 선불 크레딧(2026-12-07 기준 $20)이 실제 지출 상한이다.
    - **크레딧 소진 시**(D-200): 잔액 부족 오류가 나면 **즉시 중단**하고 그때까지의 부분 결과(캐시·원장)·비용을 기록한다. 재시도·우회 호출 금지. 사용자에게는 "Anthropic 크레딧이 소진됐다"는 **사실만**(어느 실행, 처리 문서 수, 누적 비용) 알리고 **충전을 요청하거나 재촉하지 않는다**. 실행 전 예상 비용이 잔액보다 크면 충전 요청 대신 예상 비용·잔액을 사전 승인 보고에 사실로 적는다. 소진 오류는 정상 중단 경로로 테스트한다(모의 응답 → 즉시 중단·부분 결과·원장 기록·종료 코드/메시지, 재시도 없음).
  - [v0.2.11] **(D-237 반영, 2026-12-09) 모델 선택·품질 게이트·예산 배정**:
    - **기본 모델 = Haiku 5.5**. "Haiku 먼저, SC-07·08 미달일 때만 상위 모델(사용자 승인 뒤)". Haiku가 기준을 넘으면 Sonnet 비교 실행은 하지 않는다. Opus 5.5는 Sonnet도 미달일 때만. `--model` 필수·기본값 없음 유지.
    - **품질 게이트(T-79)**: Haiku 5.5로 F-29 정답셋 50문서, 프롬프트 반복 최대 5회, **최종 프롬프트로 50문서 전체에서** SC-07·SC-08·SC-09 판정. **SC-07 또는 SC-08 미달이면 상위 모델을 부르지 않고 멈춰 사용자에게 올린다**(Sonnet 실호출은 사용자 승인 뒤에만). 판정 외 추가 보고 항목(층별 P·R, 스키마 위반 재시도율, `max_tokens` 잘림, 큰 표 청크 실패, F-16 `NO_EVIDENCE_MATCH` 폐기율)은 T-79 캔버스(pm)에서 정한다.
    - **파일럿(T-80)**: 층별 10문서(30문서) Batch를 먼저 제출하고, 스키마 실패·잘림·`NO_EVIDENCE_MATCH` 비율이 T-79 값의 2배를 넘으면 본 실행 전 멈추고 pm 보고, 아니면 나머지를 제출한다.
    - **예산 배정(상한 불변)**: M2 상한 $300·누적 $150 알림·실행별 `--budget-usd`·실행 전 사용자 승인은 위 그대로. 배정 = Haiku 정답셋 약 $3(2배 약 $6) + 유니버스 Haiku Batch 약 $8(2배 약 $15.5) = 중앙 약 $11·2배 약 $21. 나머지는 상위 모델 전환용 여유이며 쓰려면 사용자 승인 필요.
    - 정답셋 초안은 추출기와 다른 모델(GPT)이 쓴다(D-161 (4) Q9 유지 — 추출기가 Haiku여도 동일, Claude는 초안을 쓰지 않음).
- **완료 조건**:
  - [ ] JSON 스키마 위반 응답은 1회 재시도 후 실패 기록(파이프라인 중단 없음)
  - [ ] 토큰·비용 집계 리포트(문서당 평균, 전체)
  - [ ] F-29 평가로 SC-07, SC-08 측정 가능
  - [ ] 프롬프트에 "원문에 없는 관계 금지, 익명 거래처 실명 추정 금지" 규칙 포함
  - [ ] [v0.2.10, D-192·D-200] 예산 초과 예상 시 호출 전 중단 테스트, 크레딧 소진 오류 → 즉시 중단·부분 결과·원장 기록·재시도 0 테스트(모의 응답, 실호출 0)
  - [ ] [v0.2.9, CR-19·CR-12] 도구 스키마 `rel_type` enum에 HOLDS_SHARES 없음, MEMBER_OF_GROUP은 Q7 (b) 설정이 켜졌을 때만 포함(설정별 스키마 테스트) [v0.2.13] **(D-256 반영, 2026-12-09)** (D-248 (8): Q7 (b) 경로는 F-16에서 보류 — M2 실행은 기본값 꺼짐만 쓰고, 켜면 F-16이 오류. 이 AC는 F-15 도구 스키마 시험으로 유지). 출력 스키마에 `amount_basis` 필드(enum 3값)
  - [ ] [v0.2.14] **(D-258 (a) 사용자 결정 2026-12-10)** 도구 스키마·출력 검증 모델에 선택 필드 `product`(문자열 또는 null, 필수 목록에 없음) 포함 — `product` 있는 SUPPLIES_TO 응답이 스키마 위반으로 재시도되지 않고, `product` 없는 응답도 통과(모의 응답 테스트, 실호출 0). 프롬프트에 "SUPPLIES_TO 품목은 원문 그대로, 없으면 null, 다른 유형은 null" 규칙 포함. **값 존재율은 이 AC·M2 DoD의 측정 대상이 아니다**

### F-16 추출 후처리·적재 정책 (M2, Must)

> [v0.2.17] **D-367 — M2 구현 완료·측정 미달(T-79, D-366), 운영 실행·SC 판정은 M3.** M2에서는 LLM 관계를 적재하지 않는다(T-81b M3). `f16-0.2.0` 후처리는 M3에서 F-15·F-33 출력에 그대로 쓴다. 인터페이스·AC 불변. [v0.2.20] 다만 F-33 관계의 출처 기록(`method`, 추출 활동)은 T-118 결과에 맞춰 T-119에서 고친다(F-33). [v0.2.22] 고칠 내용은 아래 [CR-22] 항목이다. 금액·해소·임계값 규칙은 바뀌지 않는다.

- **설명**: LLM 결과를 검증·정규화해 `Relation`으로 만들고 F-09로 적재 가능한 JSONL을 쓴다.
- **처리 순서**: (1) `evidence_text`가 청크 원문에 존재하는지 검사(공백·줄바꿈 정규화 후 부분 문자열) — 없으면 폐기(SC-09) (2) 금액 단위 정규화(원/천원/백만원/억원, 외화는 원통화 보존 + KRW 환산 없음 표시) (3) subject/object 엔터티 해소(F-08), 익명은 `ANONYMOUS` 엔터티(보고 회사별 고유, ID는 `ids.make_anonymous_id(보고회사 corp_code, 원문명)` = `ANO:` 형식 [v0.2, CR-06]). Evidence `filer_id` = 보고 회사(CR-05). [v0.2.16, CR-21] **(D-359·T-98 반영, 2026-12-23) 자기 지칭어 가드**: 해소 전에 subject·object가 자기 지칭어(`config/extract_policy.yaml` `self_reference_names`, 공백·바깥 괄호 한 쌍 제거 뒤 완전 일치, 부분 일치 아님)이면 `UNR:` 엔터티를 만들지 않고 폐기(`SELF_REFERENCE`, 검토 대기열 기본 사유). 보고 회사로 바꾸지 않는다(지칭 대상은 문맥이 정함 — 지주회사 보고서의 자회사 항목 등, `docs/reports/t98_confidence_rule.md` 4.3) (4) ~~confidence = LLM confidence x 해소 점수~~ [v0.2.16, CR-21] confidence = LLM confidence × (**해소된 끝점** 점수의 최솟값, 해소된 끝점이 없으면 1). 해소된 끝점 = 기준 엔터티 ID를 얻은 끝점(CORP_CODE·EXACT·ALIAS 1.0, FUZZY 0.9~0.9999). 미해소(`UNR:`)·인물(`PER:`)·익명(`ANO:`) 끝점은 곱하지 않는다(해소기의 미해소 점수 0.0을 쓰지 않음). 미해소 끝점은 `UNR:` 엔터티(`is_resolved=false`)로 출력·적재하고, 미해소 끝점이 있는 관계 수는 후처리 리포트에 유형별로 집계한다(검토 대기열에 넣지 않음). F-08 CR-08·스키마 16.16과 같은 규칙 (5) 임계값(`config/extract_policy.yaml`, 기본 0.6) 미만은 `data/normalized/review_queue.jsonl`로 [v0.2.16, CR-21] — 임계값은 (4)의 confidence에 적용하며 미해소 여부는 폐기 사유가 아니다 (6) 같은 관계가 정형 API와 겹치면 정형 API 우선, LLM 관계는 evidence만 추가
- **인터페이스**:
  ```python
  def postprocess(results: Iterable[ExtractionResult], chunks: dict[str, Chunk], resolver: Resolver,
                  policy: ExtractPolicy, *, filings: Mapping[str, FilingMeta]) -> PostprocessOutput
      # [v0.2.12] (D-248 반영, 2026-12-09) 옛 시그니처 ~~`policy: ExtractPolicy) -> PostprocessOutput`~~ 에 키워드 인자
      #   filings(키 = rcept_no, F-05 FilingMeta) 추가 — 근거 filer_id·접수일·기준일의 출처(청크에 없음).
      #   기준일 = 보고서명(report_nm) 결산월 말일, LLM 출력 basis_date는 관계 기준일로 쓰지 않는다(D-248 (5))
  class PostprocessOutput(BaseModel):
      relations: list[Relation]; entities: list[Entity]; evidence: list[Evidence]
      dropped: list[dict]       # 사유 포함: NO_EVIDENCE_MATCH, LOW_CONFIDENCE, SCHEMA_ERROR, ...
                                # [v0.2.12] (D-253 반영, 2026-12-09) RELATION_ID_CONFLICT 추가(아래 [CR-14] 중복 합치기)
      extraction_activities: list[ExtractionActivity] = []   # [v0.2.9, CR-14]
  PIPELINE_VERSION: str         # [v0.2.9, CR-14] F-16 후처리 버전(~~모듈 상수 또는 ExtractPolicy 필드 — 캔버스에서 정함~~)
                                # [v0.2.12] (D-248 반영, 2026-12-09) 모듈 상수 PIPELINE_VERSION = "f16-0.1.0" = 정책 yaml 값
                                #   (불일치 시 오류). CR-20(D-254)은 T-77 review 전 반영이라 f16-0.1.0 유지
                                # [v0.2.22, CR-22] 지금 값은 "f16-0.2.0"(CR-21). 이 값이 바뀌면 경로 C의 활동 ID도 바뀐다.
                                #   T-119는 LLM 결과만 넣었을 때 출력이 전과 같은지 시험하고, 같으면 f16-0.2.0을 유지한다(spec 17.4).
                                #   예외는 extraction_activities에 "rule_version": null 키가 생기는 것 하나다. 이 키 말고는 같아야 한다.
                                #   다르면 버전을 올리지 않고 멈춰 pm에게 묻는다(T-119 캔버스 2.2)
  ```
  - [v0.2.9] **스키마 v0.2.0 규칙**(spec 16.2~16.5, `neo4j_mapping.md` 2.4). 위 처리 순서 (1)~(6)에 다음을 더한다:
    - **[CR-19] 유형 제한**: LLM 결과의 `rel_type`이 HOLDS_SHARES이면 관계를 만들지 않고 폐기(`REL_TYPE_NOT_ALLOWED`). MEMBER_OF_GROUP은 Q7 (b) 설정이 켜졌을 때만 받는다. 기존 (6)(정형 API와 겹치면 정형 우선, LLM은 evidence만 추가)은 그대로 — 이때 관계는 STRUCTURED_API이므로 `extraction_id`를 붙이지 않고, 추가된 DART_DOC 근거에는 `section_id`·`source_text_sha1`을 채운다.
    - **[CR-12] 보증·신용보강**: `enhancement_type` 한글 → **"채무보증"이면 rel_type = GUARANTEES**(enhancement_type 키 없음), "채무인수" → CREDIT_ENHANCEMENT + `DEBT_ASSUMPTION`, "자금보충" → `FUNDING_SUPPLEMENT`, "책임준공" → `COMPLETION_GUARANTEE`, "기타"·그 밖 → `OTHER`. CREDIT_ENHANCEMENT인데 유형이 없으면 `OTHER`로 채우지 않고 폐기(`SCHEMA_ERROR`) ~~**[제안 — 검토 대기열로 보낼지는 F-16 캔버스에서]**~~ [v0.2.12] **(D-248 반영, 2026-12-09) 확정 — 폐기 `SCHEMA_ERROR`**(검토 대기열 아님, `docs/specs/T-77.md` P3). 금액: `amount_orig` = `amount` × 단위(원/천원/백만원/억원/천달러 등), `currency` ISO 대문자, `amount_krw` = currency가 KRW일 때만 `int(amount_orig)`, 외화는 키 없음(환산 안 함, D-173 (1)). 금액이 있으면 `amount_basis` 필수(없으면 UNSPECIFIED). `creditor_name` 원문, `start_date`·`end_date` 날짜 변환(start > end면 폐기 `SCHEMA_ERROR`). src == dst(자기 보증)는 폐기(`SELF_RELATION`).
    - **[CR-13] 거래 비율**: F-15 `ratio_pct`를 공시 회사(근거 `filer_id`)가 src(공급사)면 `sales_ratio`, dst(매출처)면 `purchase_ratio`에 넣는다. 0~100 밖이면 비율만 비우고 리포트. `product` 원문 [v0.2.14] **(D-258 (a), 2026-12-10)** — 입력은 F-15 선택 필드 `product`, SUPPLIES_TO일 때만 값이 있으면 `props.product`에 그대로 저장(정규화 없음), 없으면 키 없음. 다른 유형의 `product`는 저장하지 않는다(T-77 구현 `CandidateFields.product`와 같음, F-16 변경 없음). filer가 src도 dst도 아니면 ~~**[제안]**~~ 비율을 넣지 않고 리포트(3장 U-08). [v0.2.12] **(D-248 반영, 2026-12-09)** U-08 확정 — 관계는 비율 없이 유지 + 리포트.
      - [v0.2.12] **(D-253 반영, 2026-12-09) 범위 밖 비율 처리 순서**: 이 규칙("0~100 밖이면 비율만 비움")이 기능 규칙이고, F-15 도구 스키마의 `ratio_pct` 0~100 제약은 F-15 쪽 제약이다. 관계 dict 처리 순서 = 결과 단위 검사(상태·청크·보고서) → **범위 밖 비율 전처리**(`int`/`float`, `bool` 제외, 유한수이고 0~100 밖 → `None` + `ratio_out_of_range` 리포트, 경계 0·100은 유지) → F-15 필드 검증 → 위 처리 순서 (1) 이하. SUPPLIES_TO가 아닌 유형의 `ratio_pct`는 저장하지 않고 `ratio_ignored` 건수로 리포트(범위 밖이면 `ratio_out_of_range`만 셈 — 중복 집계 없음).
    - **[CR-14] 추출 출처**: `ExtractionActivity(extraction_id=ids.make_extraction_id(model, prompt_version, PIPELINE_VERSION), …)`를 설정마다 1개 출력하고, method=LLM 관계 전부 `props.extraction_id`. Evidence: `source_type="DART_DOC"`, `section_id = chunk.section_id`, `source_text_sha1 = chunk.text_sha1`, `snippet` = 원문 발췌(500자 초과 시 말줄임표 없이 앞 500자), `doc_locator`에 섹션 ID 포함(표시용), `filer_id` = 보고 회사.
    - **[CR-14] 중복 합치기**: 한 문서(rcept_no) 안에서 (rel_type, src_id, dst_id, basis_date, amount_orig, currency, creditor_name, start_date, end_date)가 같은 후보(여러 청크에서 같은 행이 나온 경우)는 관계 1개 + 근거 여러 개로 합친다. 주 근거(`evidence_ids[0]`) = evidence_id 사전순 첫 건, ~~`relation_id`는 이 주 근거로 `ids.make_relation_id`~~ [v0.2.12, CR-20] **(D-254 반영, 2026-12-09) `relation_id`는 이 주 근거와 병합 키로 `ids.make_relation_id`**: 병합 그룹 키 = (rel_type, src_id, dst_id, basis_date, `mk`), `mk = ids.llm_merge_key(amount_orig, currency, creditor_name, start_date, end_date)`(인자는 props에 저장하는 정규화 뒤 값, 없으면 None — 병합 키 정규화를 F-16에서 따로 만들지 않는다), `relation_id = ids.make_relation_id(rel_type, src, dst, basis_date, None, 주 근거 ID, merge_key=mk)` — LLM 관계는 예외 없이 `merge_key`를 준다(0.4 `Relation.relation_id` 주석). confidence는 후보 중 최댓값 ~~**[제안 — spec에 규칙 없음, 3장 U-09]**~~ [v0.2.12] **(D-248 반영, 2026-12-09) U-09 확정**.
      - [v0.2.12] **(D-253 반영, 2026-12-09) 관계 ID 충돌 `RELATION_ID_CONFLICT`**: 병합 키가 다른 그룹 2개 이상이 같은 `relation_id`를 내면 그 그룹은 전부 관계로 내지 않고, 후보마다 `dropped` 사유 `RELATION_ID_CONFLICT`로 보낸다(검토 대기열 기본 사유에 추가). 그 그룹에만 쓰이던 근거는 내지 않는다(하나만 남기면 틀린 금액 적재 위험, 둘 다 내면 F-09 중복 ID 검사가 거부). **(D-254 반영)** CR-20 `merge_key` 도입 뒤에는 이 검사를 **방어선으로 유지**한다 — 기대 0건, 1건 이상이면 버그로 리포트. T-79·T-80 리포트에 건수(기대 0) 기록.
    - **[v0.2.22, CR-22] 여러 추출 경로의 출처와 병합**(spec 17.2~17.6). 경로가 C(LLM만) 하나면 위 [CR-14] 규칙과 결과가 같다.
      - **경로와 `method`**: 입력 결과의 버전 칸으로 경로를 정한다. `rule_version`만 있으면 A(RULE), 모델·프롬프트·`rule_version`이 모두 있으면 B(RULE), 모델·프롬프트만 있으면 C(LLM)다. 활동은 `ids.make_extraction_id(model, prompt_version, PIPELINE_VERSION, rule_version)`로 만들고, A·B·C 관계 모두 `props.extraction_id`를 갖는다. 근거에 넣는 값은 세 경로가 같다.
      - **입력과 출력**: A·B·C 결과를 **`postprocess` 한 번에 모두 넣고** 합친 출력 한 벌만 적재한다. 경로별로 따로 적재하지 않는다. 한 청크에 경로별 결과가 여러 개 올 수 있다. 다시 적재할 때 앞선 추출 관계를 지우는 일은 건수 확인, 백업, 사용자 확인 뒤에만 한다(D-419 (3), D-421).
      - **비교 범위**: 같은 문서(`rcept_no`) 안에서만 합친다.
      - **대표 경로**: A > B > C 순서로 하나를 고른다. 관계의 값, `method`, `extraction_id`는 대표 경로의 것이다. `confidence`는 **대표 경로 후보들**의 최댓값이며, 경로가 여럿 일치해도 올리지 않는다.
      - **근거 순서**: `evidence_ids` = 대표 경로의 근거(사전순) + 나머지 경로의 근거(사전순). 첫 근거가 주 근거다. 그래서 LLM 결과를 나중에 더해도 규칙 관계의 `relation_id`가 바뀌지 않는다.
      - **세 경우의 처리**: F-33 "두 경로가 같은 관계를 낸 경우"를 따른다. 후보를 (경로 순위, 근거 ID, 값의 JSON) 순으로 정렬하고, 경우 1을 모두 끝낸 뒤 경우 2를 그 결과의 표 쪽 관계(A·B)하고만 비교한다. 문장끼리는 비교하지 않는다. 입력 순서가 결과를 바꾸지 않는다.
      - **보고서**: 경우 1~3의 건수와 목록. 합치면서 남지 않는 정보 두 가지(대표가 아닌 경로의 활동, 그 경로에만 있던 병합 키 밖의 값과 `confidence`)의 건수와 관계 ID 목록.
      - 경우 2·3은 T-121 전에는 생기지 않는다. [v0.2.23] 구현은 T-121로 미뤘다(D-424).
    - [v0.2.12] **(D-248 반영, 2026-12-09) Q7 (b) 경로 미구현**: D-191로 Q7 (a)(공정위 API)가 확정되어 M2에서는 Q7 (b)를 쓰지 않는다. 아래 [CR-16] 집단 생성, MEMBER_OF_GROUP 받기, 처리 순서 (6)(정형 API와 겹침 → LLM은 근거만 추가)은 **구현을 보류**한다 — 범위 축소가 아니라 쓰지 않는 분기 보류(D-248 (8)). M2 LLM 유형(GUARANTEES·CREDIT_ENHANCEMENT·SUPPLIES_TO)에는 정형 API 대응 관계가 없어 (6)이 일어나지 않는다. MEMBER_OF_GROUP 결과는 관계 0·`REL_TYPE_NOT_ALLOWED`, Q7 (b) 설정을 켜면 오류(`docs/specs/T-77.md` P7). 위 [CR-19] 문구의 "Q7 (b) 설정이 켜졌을 때만 받는다"·"기존 (6)은 그대로"와 아래 [CR-16]은 Q7 (b)를 켜는 시점(별도 작업)의 규칙으로 남긴다.
    - **[CR-16] 집단(Q7 (b))**: 사업보고서에서 나온 집단은 공정위 코드가 없으므로 `ids.make_group_id(None, 집단명)` = `GRP:NAME-…`, `group_category = "UNKNOWN"`(공정위 자료로만 판정). 동일인 이름이 있으면 `controlling_person_name`.
- **완료 조건**:
  - [ ] [v0.2.9, CR-12] 유형 매핑 테스트: "채무보증" → GUARANTEES(enhancement_type 없음), 나머지 4개 → CREDIT_ENHANCEMENT + 영문 코드, 유형 없는 신용보강 폐기. 외화 금액(USD)은 `amount_orig`·`currency`만 있고 `amount_krw` 없음, KRW는 `amount_krw == amount_orig`, 금액 있는 관계 전부 `amount_basis`
  - [ ] [v0.2.9, CR-13] filer가 공급사면 `sales_ratio`, 매출처면 `purchase_ratio`(한 관계에 둘이 섞이지 않음)
  - [ ] [v0.2.9, CR-14] LLM 관계 전부 `extraction_id`가 출력 `extraction_activities`의 ID, 근거 전부 `section_id`·`source_text_sha1`(= 청크 sha1)·snippet ≤ 500자(600자 원문 → 말줄임표 없는 앞 500자이고 원문 부분 문자열), 중복 합치기 테스트(같은 행이 두 청크에서 → 관계 1·근거 2, 주 근거 = 사전순 첫 evidence_id)
  - [ ] [v0.2.22, CR-22] LLM 결과만 넣으면 출력이 고치기 전과 같다. 예외는 `extraction_activities`에 `"rule_version": null` 키가 생기는 것 하나이고, 이 키 말고는 같아야 한다. 후처리 보고서는 기존 키의 값이 같고, 새로 더한 키는 0이거나 빈 목록이다. 규칙 결과에서 나온 관계는 `method = RULE`이고 `rule_version`이 있는 활동을 가리킨다. 병합 키가 같은 A와 C 후보 → 관계 1, 값·활동·주 근거는 A의 것, 근거는 둘 다 남고 `relation_id`는 A만 넣었을 때와 같다. 입력 순서를 바꿔도 출력이 같다. 경우 2·3의 시험은 그 구현과 같은 작업에서 한다
  - [ ] [v0.2.12, CR-20] (D-254 반영, 2026-12-09) 같은 청크·같은 발췌문에서 채권자만 다른 두 후보, 금액만 다른 두 후보 → 각각 관계 2·`RELATION_ID_CONFLICT` 0·두 `relation_id` 다름·검토 대기열 0. 충돌 방어선은 `make_relation_id`가 같은 값을 돌려주게 바꾼 시험(monkeypatch)에서 관계 0·`RELATION_ID_CONFLICT` 2·검토 대기열 2. ID 판별자 자체는 F-00 AC(T-83 캔버스 S5)로 검증
  - [ ] [v0.2.9, CR-19] HOLDS_SHARES 결과 → 관계 0·`REL_TYPE_NOT_ALLOWED` 집계, Q7 (b) 꺼짐에서 MEMBER_OF_GROUP 결과 → 관계 0
  - [ ] 원문에 없는 evidence_text를 넣은 테스트 케이스가 100% 폐기
  - [ ] 단위 정규화 테스트(백만원, 억원, USD 등 10개 케이스)
  - [ ] 생성된 Evidence.snippet이 원문 부분 문자열, doc_locator에 섹션 ID 포함
  - [ ] 폐기·검토 대기 사유별 집계 리포트

### F-17 에이전트 도구 레이어 (M3, Must)

- **설명**: F-11~F-13 기능을 Claude tool 정의(JSON Schema)와 실행기로 감싼다. 도구 출력은 LLM 컨텍스트 절약을 위해 요약 형태 + ID(evidence_id, path_id, relation_id)를 반드시 포함.
- **도구 목록**:

  | 도구명 | 입력 | 출력(요약) | 대응 기능 |
  |---|---|---|---|
  | `search_entities` | query, limit<=10 | [{entity_id, name, stock_code, market}] | F-11 |
  | `get_entity_profile` | entity_id | 기본정보 + 최근 재무 요약 | F-11 |
  | `get_relations` | entity_id, rel_types?, direction?, as_of?, min_confidence? | [{relation_id, rel_type, 상대, 주요 수치, confidence, evidence_ids}] 최대 30 | F-11 |
  | `find_paths` | src_id, dst_id, max_hops<=4, rel_types?, as_of? | [Path 요약 + path_id] 최대 5 | F-12 |
  | `exposure` | entity_id, max_hops<=3, rel_types?, as_of? | [ExposureItem 요약] 최대 30 | F-12 |
  | `simulate_impact` | entity_id, event_type, as_of?, max_hops<=3, top_k<=30 | ImpactItem 요약 + path_id | F-13 |
  | `get_evidence` | evidence_ids(<=10) | [Evidence: 보고서명, 접수일, 발췌, url] | F-11 |
  | `get_events` | entity_id?, since?, types? | [Event 요약] | F-11 |

- **인터페이스**:
  ```python
  TOOL_SCHEMAS: list[dict]      # Anthropic tools 파라미터 형식
  class ToolExecutor:
      def __init__(self, svc: GraphService, finder: PathFinder, engine: ImpactEngine): ...
      def run(self, name: str, tool_input: dict) -> ToolOutput
  class ToolOutput(BaseModel):
      content: str              # LLM에 넘길 JSON 문자열(크기 상한 8,000자, 초과 시 잘라내고 truncated 표시)
      registry: dict            # 이번 호출로 등장한 {evidence_id: Evidence, path_id: Path, relation_id: PathEdge}
      truncated: bool
  ```
- **인용할 근거 [v0.2.25, T-123 G10]**: F-19는 registry에 있는 `Evidence`와 `Path`만 인용으로 인정한다. 그래서 도구가 근거까지 registry에 넣어야 한다.
  - 출력에 넣는 관계, 경로, 재무 값, 이벤트의 `evidence_ids`를 출력에 함께 적고, 그 `Evidence`를 조회해 registry에 넣는다. 재무 값도 같다(`FinancialFact.evidence_ids`).
  - 회사 기본정보는 `Entity.evidence_ids`를 쓴다. 비어 있으면 출력에 `"citable": false`를 붙인다. 에이전트는 그 값을 사실 문장으로 말하지 않는다. 이름은 회사를 가리키는 데만 쓴다.
  - 여러 관계를 센 건수에는 인용할 근거가 하나로 정해지지 않는다. 답변에서 어떻게 말할지는 F-17·F-18 캔버스에서 정한다.
- **완료 조건**:
  - [ ] [v0.2.25] 출력에 적힌 모든 `evidence_ids`가 registry에 `Evidence`로 있다. 재무 요약을 포함한다. 근거 없는 기본정보에는 `"citable": false`가 있다
  - [ ] 각 도구 입력 스키마 검증 실패 시 LLM이 이해할 오류 메시지 반환(예외 아님)
  - [ ] 출력 크기 상한 테스트
  - [ ] registry에 출력에 등장한 모든 ID가 들어 있음

### F-18 에이전트 오케스트레이터 (M3, Must, 난이도 상)

- **설명**: Claude tool use 루프. 시스템 프롬프트로 규칙을 강제하고, 최종 답변을 F-19로 검증한 뒤 반환한다.
- **규칙(시스템 프롬프트 + 코드 이중 강제)**:
  1. 모든 사실 문장 끝에 `[ev:...]` 또는 `[path:...]` 인용 표기. 도구 결과에 없는 ID 사용 금지.
  2. 그래프에 근거가 없으면 "공시 데이터에서 확인되지 않음"이라고 답한다(배경지식으로 채우지 않음).
  3. 투자의견·목표주가·매매 권유 요청은 거절 문구로 응답(`refused=true`).
  4. 도구 호출 최대 10회/질문, 시간 상한 60초.
  5. 질문에 시점이 있으면 `as_of`를 모든 도구 호출에 전달.
  6. [v0.2.25] 인용은 F-19 검증 규칙 1번의 표기만 쓰고, 문장·목록 항목·표의 행마다 붙인다. `relation_id`는 인용하지 않는다.
  7. [v0.2.25] 수혜 가설은 한 문장에 "가설"과 "공시 근거 없음"을 함께 적고 점수 같은 숫자를 넣지 않는다(사용자 확정 2026-12-29). 사실 문장이 아닌 8번의 문구와 9번의 제목 말고는 이 문장만 인용 없이 쓸 수 있다.
  8. [v0.2.26] 서론, 면책, 거절, 되묻는 말, "확인되지 않음"은 `verifier.py`에 정한 모양과 문구만 쓴다. 맺음말은 쓰지 않는다. 날짜는 `2023-12-27`로 쓴다.
  9. [v0.2.28] 인용 없는 제목은 제목의 끝도, 제목 끝의 괄호 안도 "-다", "-요", "-음", "-함"으로 끝내지 않는다. `개요` 대신 `요약`을 쓴다. [v0.2.29, D-458] 인용 없는 제목의 끝에는 이모지, 따옴표로 묶은 글, F-19의 14종이 아닌 괄호(`⦅⦆`, `≪≫`, `⟨⟩` 등), 폭 없는 공백 같은 보이지 않는 문자도 쓰지 않는다. F-19가 그 앞의 사실을 놓치기 때문이다(F-19 6번).
- **인터페이스**:
  ```python
  class AgentOrchestrator:
      def __init__(self, settings: Settings, executor: ToolExecutor, verifier: EvidenceVerifier, model: str): ...
      def chat(self, session_id: str, message: str, as_of: date | None = None) -> ChatResponse
  class Claim(BaseModel): claim_id: str; text: str; evidence_ids: list[str]; path_ids: list[str]
  class ChatResponse(BaseModel):
      session_id: str
      answer_markdown: str
      claims: list[Claim]
      highlight: dict           # {"node_ids": [...], "edge_ids": [...]}  ← path_ids에서 계산
      paths: dict[str, Path]
      evidence: dict[str, Evidence]
      tool_trace: list[dict]    # [{tool, input, truncated, latency_ms}]
      verification: dict        # {"passed": bool, "unsupported_claims": [...], "retries": int}
      refused: bool
  ```
  - 세션 대화 이력은 메모리(서버 재시작 시 소멸) — 영속화는 범위 밖
  - 검증 실패 시 미지원 주장 목록을 붙여 1회 재작성 요청, 그래도 실패하면 해당 문장을 제거하고 `verification.passed=false` 표시
  - 모든 요청/응답을 `data/logs/agent/{date}.jsonl`에 기록(키 제외)
- **완료 조건**:
  - [ ] LLM 모킹 테스트: 도구 호출 루프, 최대 횟수, 거절, 재작성 분기
  - [ ] 실호출 스모크 테스트 3문항(시나리오 A·B·E) 통과
  - [ ] SC-11(미지원 주장 0건), SC-12(거절 100%)를 F-31로 측정 가능

### F-19 근거 검증기 (M3, Must)

- **설명**: 답변 텍스트에서 인용 표기를 파싱하고, 인용 ID가 해당 세션의 도구 registry에 실재하는지, 인용 없는 사실 문장이 있는지 검사한다. LLM 독립적인 순수 코드.
- **인터페이스**:
  ```python
  class EvidenceVerifier:
      def split_claims(self, answer_markdown: str) -> list[Claim]     # 문장 단위, 인용 표기 추출
      def verify(self, claims: list[Claim], registry: dict) -> VerificationResult
  class VerificationResult(BaseModel):
      passed: bool
      unsupported_claims: list[str]      # 인용 없음 또는 존재하지 않는 ID
      unknown_ids: list[str]
  ```
  - [v0.2.25] "사실 문장" 판정: 아래 3번의 제외 문형에 맞지 않는 문장은 모두 사실 문장이다. 전에 적었던 "숫자·기업명·관계 동사를 포함한 문장"을 대신한다. 입력에 회사 이름 목록이 없어 기업명을 알아볼 수 없고, 사실을 놓치는 것보다 사실이 아닌 문장을 잡는 편이 낫기 때문이다.
  - [v0.2.25, 사용자 확정 2026-12-29] (Should) 인용한 근거와 문장의 숫자를 비교하는 검사(지분율·금액)는 F-17 뒤 별도 작업으로 미룬다. 지금은 범위 밖이다.
  - `Claim`(모양은 F-18)은 `src/kgraph/agent/verifier.py`에 두고 F-18이 가져다 쓴다.

#### F-19 검증 규칙 [v0.2.25, T-123 G1~G9]

**1. 인용 표기**
- 유효한 표기는 `[ev:…]`와 `[path:…]`뿐이다. 대괄호 안 전체가 ID이고 `ev:`·`path:`도 ID의 일부다(예: `[ev:f012025200000000]`). 접두어 뒤는 영문자, 숫자, `_`, `-`가 1자 이상이고 공백은 없다.
- 한 문장에 여러 개를 이어 붙일 수 있다: `[ev:…][path:…]`.
- **잘못된 인용**은 인용으로 치지 않는다. 유효한 표기를 뺀 나머지에 `ev:`·`path:`·`rel:`이 남아 있거나, 대괄호 안이 `fin:`처럼 다른 영문 접두어와 콜론으로 시작하면 잘못된 인용이다. 예: `[ev:a, ev:b]`, `(ev:a)`, 닫히지 않은 `[ev:a`, `[rel:…]`. 앞 글자가 영문자인 `ev:`·`path:`·`rel:`은 보지 않는다. [v0.2.26] 접두어와 콜론 사이, 여는 대괄호 바로 뒤에 공백이 있거나 콜론이 전각(`：`)이어도 잘못된 인용이다. 예: `[ev :b]`, `[ ev:b]`, `[ev：b]`.

**2. 문장 나누기**
- 줄바꿈은 항상 경계다. 한 줄 안에서는 `.`, `?`, `!` 뒤에 공백, 줄 끝, 인용이 오면 자른다. `3.5%`, `2023.12.27.`, `(주)`, `Co., Ltd.`, `Inc.`, `Corp.`에서는 자르지 않는다.
- 마침표 뒤 같은 줄에 온 인용은 앞 문장에 붙인다. 인용은 자기 문장만 덮는다. 문단 끝의 인용 하나가 앞 문장까지 덮지 않는다.
- 목록 항목은 항목마다 나누고, 한 항목에 문장이 여럿이면 문장마다 나눈다. 표는 본문 행 하나를 한 문장으로 본다. 항목과 행마다 인용이 있어야 한다.
- 인용만 있는 줄도 한 문장으로 돌려준다. 빈 줄과 가로줄은 버린다. 코드 블록 안의 줄은 일반 문장과 같게 본다.

**3. 제외 문형**(`split_claims`가 돌려주지 않는 문장)
- 문장 **전체**가 문형에 맞아야 한다. 유효한 인용이나 잘못된 인용이 있으면 어떤 문형이든 제외하지 않는다. 숫자는 표에 적은 것만 허용한다. 숫자는 유니코드 십진 숫자를 뜻한다.

| 문형 | 맞는 조건 | 허용하는 숫자 |
|---|---|---|
| 서론 | "다음은/아래는 … 결과/목록/표/요약입니다". 가운데에는 코드에 정한 낱말(조회, 검색, 분석, 관계, 기업, 경로, 재무 등)만 올 수 있다 | 개수(`15건`, `3곳`), 기준일 |
| 면책 | 코드에 정한 문장. 예: "이 답변은 투자 권유가 아닙니다." | 없음 |
| 거절 | 코드에 정한 문장. 예: "투자의견과 목표주가는 제공하지 않습니다." | 없음 |
| 되묻는 말 | 코드에 정한 문장. 예: "어느 회사를 말씀하시나요?" 물음표로 끝난다는 이유만으로 빼지 않는다 | 없음 |
| 확인되지 않음 | [v0.2.26] "공시 데이터에서 확인되지 않음/않습니다" 단독이거나, 앞부분 전체가 다음 중 하나다: ① 이름 하나 + 은/는/이/가 ② [이름와/과] 이름의 [이름에 대한] + 주제 낱말 + 은/는/이/가 ③ 주제 낱말 + 은/는/이/가. 대괄호 부분은 없어도 된다. 이름은 숫자와 공백이 없는 한 낱말이다. 주제 낱말은 코드에 정한 것만 쓰고, 일이나 관계가 있었음을 전제하는 말(지분율, 금액, 원인, 부도 등)은 넣지 않는다. 그 밖의 모양은 모두 사실 문장이다. 자세한 모양과 낱말 목록은 캔버스 `docs/specs/T-123.md` 2.7 A를 따른다 | 기준일 |
| 수혜 가설(사용자 확정) | 한 문장에 "가설"과 "공시 근거 없음"이 **모두** 있음 | 없음 |
| 제목 | [v0.2.26] `#`으로 시작하는 줄. 끝의 문장 부호와 괄호 묶음을 벗긴 뒤 "-다", "-요", "-음", "-함"으로 끝나면 제외하지 않는다. [v0.2.27] 괄호의 종류와 벗기는 방법은 표 아래 "제목 끝의 괄호"를 따른다 | "년"이 바로 붙은 연도(`2023년`), 날짜, 앞의 번호 |
| 표의 머리 행과 구분선 | [v0.2.27] 표의 **둘째 줄**에 있는 구분선과 그 윗줄인 첫 줄. 자세한 조건은 아래 "표의 구분선"을 따른다 | 제한 없음 |

- **제목 끝의 괄호 [v0.2.27, D-451]**
  - 벗기는 괄호: `()`, `[]`, `{}`, `<>`, `（）`, `［］`, `｛｝`, `＜＞`, `【】`, `〔〕`, `「」`, `『』`, `〈〉`, `《》`. 문장 부호와 괄호 묶음을 더 벗길 것이 없을 때까지 벗긴다. 예: `## 누리가 파산했다 【속보】`, `[참고]`, `（속보）`는 모두 사실 문장이다.
  - **인용을 먼저 본다.** 유효한 인용이나 잘못된 인용이 있는 제목은 이 문형으로 제외하지 않으므로 괄호를 벗기는 단계까지 가지 않는다. `## 누리가 파산했다 [ev:a]`는 인용이 있는 문장이고, `[fin:x]`나 `【ev:a】`가 붙으면 잘못된 인용이 있는 문장이다. `[참고]`처럼 1번의 인용에 해당하지 않는 것만 괄호 묶음으로 벗긴다.
  - 벗기기는 끝말을 볼 때만 쓴다. `Claim.text`와 ID는 원문 그대로이고, 숫자는 벗기기 전의 제목에서 본다.
  - **괄호 안도 본다 [v0.2.28, 사용자 승인 2027-01-02].** 위의 모든 괄호에 같은 규칙을 쓴다. `()`와 `（）`도 예외가 아니다. 벗긴 괄호 묶음마다 안의 글도 바깥과 같은 방법(끝의 문장 부호와 괄호를 벗긴 뒤 끝말)으로 본다. 바깥 글이나 괄호 안의 글 중 하나라도 위의 끝말로 끝나면 제외하지 않는다. 괄호가 겹치거나 여러 개 이어져도 모두 본다.
    - 사실 문장: `## 현황 (누리가 파산했다)`, `## 현황 （누리가 파산했다）`, `## 【누리가 파산했다】`, `## 속보 [누리가 파산했다]`, `## 현황 ((누리가 파산했다))`, `## 현황 (누리가 파산했다 [속보])`, `## 현황 (누리가 파산했다) (속보)`
    - 제외: `## 재무 현황 (요약)`, `## 재무 현황 (요약) [참고]`
    - 받아들인 오탐: `## 재무 현황 (개요)`처럼 괄호 안이 "-다", "-요", "-음", "-함"으로 끝나면 사실이 아니어도 사실 문장이 된다. F-18이 이런 제목을 쓰지 않게 한다(F-18 규칙 9번).
- **표의 구분선 [v0.2.27, D-451]**
  - 모양: `|`가 1개 이상 있고, 모든 칸이 대시 **1개 이상**이며 칸의 앞뒤에 `:`과 공백만 더 올 수 있는 줄이다. 예: `|-|-|`, `| -- | :-: |`, `|---|---|`.
  - 위치: `|`가 든 줄이 이어진 묶음의 **둘째 줄**일 때만 구분선이다. 묶음은 빈 줄이나 `|`가 없는 줄에서 끝난다.
  - 묶음의 첫 줄이나 셋째 줄부터 같은 모양이 오면 구분선이 아니다. 그 줄도, 바로 윗줄도 이 문형으로 제외하지 않는다. 그래서 본문 행 아래에 `|---|---|`나 빈 값 행 `| - | - |`이 와도 본문 행은 사실 문장이다.
- 기준일은 `2023-12-27 기준`처럼 날짜 뒤에 "기준"이 붙은 것이다.
- 회사 이름에 숫자가 든 가설 문장도 제외하지 않는다. 정한 조건이 "숫자가 없을 때만"이기 때문이다.
- 제외 문형의 전체 목록은 코드 한 곳에 두고 보고서에 옮겨 적는다.

**4. `split_claims`의 결과**
- 사실 문장만 나온 순서대로 돌려준다. 유효한 인용이 있는 문장은 항상 들어간다.
- `claim_id`는 `c1`, `c2`…다. `text`는 인용을 포함한 원문이고 `answer_markdown`에 그대로 들어 있는 문자열이다. 목록 기호는 빼고, 표의 행은 줄 전체다. `evidence_ids`에는 `ev:`, `path_ids`에는 `path:`를 나온 순서대로 중복 없이 넣는다.

**5. `verify`의 판정**

| 경우 | `unsupported_claims` | `unknown_ids` |
|---|---|---|
| 유효한 인용이 모두 registry에 있고 종류가 맞음 | 넣지 않음 | - |
| 인용이 없음 | 넣음 | - |
| registry에 없는 ID | 넣음 | 그 ID |
| 종류가 다름(`ev:`인데 값이 `Evidence`가 아님, `path:`인데 `Path`가 아님) | 넣음 | 그 ID |
| 잘못된 인용이 있음(`relation_id` 인용 포함) | 넣음 | 표기 그대로 |

- 한 문장에 유효한 ID와 문제 있는 ID가 섞여도 그 문장은 미지원이다. 잘못된 인용은 `Claim.text`에서 찾는다.
- `verify`는 제외 문형을 다시 보지 않는다. 인용 없는 `Claim`은 모두 미지원이다.
- `unsupported_claims`는 `Claim.text`를 나온 순서대로 담는다. `unknown_ids`는 처음 나온 순서이고 중복이 없다. `passed`는 두 목록이 모두 빌 때만 참이다. `claims`가 비어 있으면 참이다.
- 같은 입력에는 같은 결과를 내고, 입력 `claims`와 `registry`를 바꾸지 않는다.

**6. 알려진 한계**(보고서에도 적는다)
- **ID가 있는지만 본다. 인용한 근거가 문장을 실제로 뒷받침하는지는 보지 못한다.** 숫자가 틀려도, 다른 회사의 근거를 붙여도 통과한다. `passed=true`와 SC-11의 0건은 "근거가 연결됨"이지 "내용이 맞음"이 아니다.
- 한 문장이나 표의 한 행에 사실이 여럿이면 인용 하나로 통과한다. 약어나 날짜 뒤에서 문장이 끝나면 다음 문장과 붙을 수 있다.
- 가설 문장에 숫자 없는 사실이 섞여 있어도 두 표현이 있으면 통과한다. "-다"로 끝나지 않는 제목과 표의 머리 행, "확인되지 않음"의 주제, 서론의 개수에 든 사실도 찾지 못한다.
- [v0.2.26] `2023. 12. 27.`처럼 띄어 쓴 날짜, `Ltd.` 단독, `No. 1`에서는 문장이 잘린다. 사실이 통과하지는 않지만 인용이 있는 문장이 나뉠 수 있다.
- [v0.2.27] 머리 행 없이 쓴 표의 둘째 줄이 `| - | - |`이면 첫 줄의 사실을 머리 행으로 보고 놓친다. 본문의 빈 값 행 `| - | - |`은 인용이 없으면 미지원으로 나온다.
- [v0.2.28] 제목의 괄호는 끝에 있는 것만 본다. `## (누리가 파산했다) 현황`처럼 괄호 뒤에 다른 글이 있으면 놓친다.
- [v0.2.28, D-451] `파산했다가 공시 데이터에서 확인되지 않음`은 놓친다. "파산했다"를 이름, "가"를 조사로 보아 3번의 "확인되지 않음" ① 모양에 맞기 때문이다.
- [v0.2.28, D-451] `[ev<U+200B>:b]`처럼 폭 없는 공백이 낀 인용 표기는 잘못된 인용으로 알아보지 못한다. 같은 문장에 유효한 인용이 있으면 통과한다.
- [v0.2.29, D-458] 인용 없는 제목의 끝에 다음이 오면 그 앞의 사실을 놓친다: 변형 선택자가 붙은 이모지(`## 누리가 파산했다 ⚠️`, `‼️`), [v0.2.30, D-466] 여러 이모지를 폭 없는 결합자(ZWJ)로 이어 만든 이모지(`👨‍💻`), 따옴표로 묶은 글(`“속보”`), 3번의 14종이 아닌 괄호로 묶은 글(`⦅속보⦆`, `≪속보≫`, `⟨속보⟩`), 폭 없는 공백. 묶은 글 자체가 "-다", "-요", "-음", "-함"으로 끝나면 사실 문장으로 나온다. F-18이 이런 제목을 쓰지 않게 한다(F-18 규칙 9번).

- **완료 조건**:
  - [ ] 정상/인용 누락/가짜 ID/면책 문장 케이스 각 5개 이상 테스트
  - [ ] 오탐률 측정용 샘플 30문장 테스트 리포트(사실 15, 사실이 아닌 문장 15). 사실을 놓친 것이 0/15이고, 오탐은 수와 문장을 적는다. [v0.2.26] 사실이 아닌 15문장은 허용하는 모양 10개와 자연스러운 변형 5개다. 앞의 10개에서는 오탐이 0이어야 한다
  - [ ] [v0.2.26] "최대주주이나", "최대주주인데", "보유하나", "인수하면서"처럼 사실이 이어진 "확인되지 않습니다" 문장이 모두 사실 문장으로 나온다
  - [ ] [v0.2.27, v0.2.28] 3번의 "제목 끝의 괄호"와 "표의 구분선"에 적은 예가 모두 그대로 나온다. `()`와 `（）` 안의 사실, 겹친 괄호, 이어진 괄호, 받아들인 오탐 `(개요)`를 포함한다. 대시 1개, 2개, 3개 구분선이 있는 정상 표에서는 머리 행과 구분선이 나오지 않는다
  - [ ] [v0.2.25] 5번 표의 다섯 경우와 유효·문제 ID 혼합이 표대로 나온다. `[ev:유효][ev:a, ev:b]`와 `[ev:유효][rel:…]`도 미지원이다
  - [ ] [v0.2.25] 3번의 문형마다 제외되는 예와 제외되지 않는 예가 1개 이상 있다. 가설 문장은 두 표현이 모두 있음, 하나만 있음, 숫자가 있음, 인용이 있음을 각각 시험한다
  - [ ] [v0.2.25] 2번의 자르지 않는 예, 마침표 뒤 인용, 문장이 둘인 목록 항목, 인용 없는 표 행을 시험한다
  - [ ] [v0.2.25] 모든 `Claim.text`가 `answer_markdown`의 부분 문자열이다. 같은 입력에 같은 결과이고 입력이 바뀌지 않는다

### F-20 리서치 브리프 생성 (M4, Should)

- **설명**: 시나리오 D. 정해진 템플릿(재무 3개년 표 + 주요 관계 + 최근 이벤트)에 데이터를 채우고, 서술 부분만 LLM이 작성. 서술도 F-19 검증 통과 필수.
- **인터페이스**:
  ```python
  def generate_brief(entity_id: str, as_of: date | None = None, years: int = 3) -> BriefResult
  class BriefResult(BaseModel): markdown: str; evidence: dict[str, Evidence]; verification: dict
  ```
- **완료 조건**:
  - [ ] 표 수치는 LLM을 거치지 않고 FinancialFact에서 직접 생성
  - [ ] 투자의견·목표주가 표현 금칙어 검사 통과
  - [ ] 상장사 5개 샘플 브리프 생성, 검증 통과

### F-21 공시 감시·알림 (M4, Must)

- **설명**: 주기적으로 당일 공시 목록을 조회해 새 공시를 이벤트로 분류하고, 워치리스트와 경로로 연결되면 알림을 만든다.
- **처리**: (1) `list.json` 폴링(기본 5분, 당일 범위) → 신규 rcept_no만 (2) 분류: 주요사항보고서(`pblntf_ty=B`)는 F-06 매핑, 그 외는 `report_nm` 키워드 규칙(`config/monitor_rules.yaml`: 부도, 회생, 관리절차, 영업정지, 채무보증, 채무인수 등) (3) 대상 기업이 워치리스트 기업과 `max_hops` 이내인지 F-12 `find_paths`로 확인 (4) 알림 생성, 요약은 템플릿(LLM 요약은 Could)
- **인터페이스**:
  ```python
  class Watchlist(BaseModel): watchlist_id: str; name: str; entity_ids: list[str]; max_hops: int = 2
  class Alert(BaseModel):
      alert_id: str; watchlist_id: str; filing: FilingMeta; event_type: EventType | None
      affected: list[dict]      # [{entity_id, path: Path}]
      summary: str; detected_at: datetime; severity: Literal["HIGH", "MEDIUM", "LOW"]
  class Monitor:
      def poll_once(self, now: datetime | None = None) -> list[Alert]
      def run_forever(self, interval_s: int = 300) -> None
  ```
  - 워치리스트·알림 저장: SQLite(`data/app.db`) [제안] — 그래프 저장소와 분리
- **완료 조건**:
  - [ ] 과거 날짜 재생(replay) 모드: 2023-12-28 공시 목록으로 실행 시 태영건설 관련 공시가 건설 워치리스트에 알림 생성
  - [ ] 중복 알림 없음(같은 rcept_no x 워치리스트)
  - [ ] 탐지 지연 로그로 SC-15 측정

### F-22 백엔드 REST API (M1~M4, Must)

- **설명**: FastAPI. 응답은 0.4절 모델 JSON. 경로 접두사 `/api/v1`. OpenAPI 문서 자동 생성. 인증 없음(범위 밖), 로컬 바인딩 기본.
- **엔드포인트(마일스톤별로 추가)**:

  | 마일스톤 | 메서드·경로 | 요청 | 응답 |
  |---|---|---|---|
  | M1 | GET `/entities?q=&limit=&listed_only=` | - | `list[Entity]` |
  | M1 | GET `/entities/{id}` | - | `Entity` |
  | M1 | GET `/entities/{id}/relations?rel_types=&direction=&as_of=&min_confidence=` | - | `list[PathEdge]` |
  | M1 | GET `/paths?src=&dst=&max_hops=&rel_types=&as_of=` | - | `list[Path]` |
  | M1 | GET `/entities/{id}/exposure?max_hops=&rel_types=&as_of=&listed_only=` | - | `list[ExposureItem]` |
  | M1 | GET `/evidence/{id}` | - | `Evidence` |
  | M1 | GET `/meta/coverage` | - | 커버리지 수치 dict |
  | M1 | GET `/health` | - | `{"status":"ok","graph":"ok"}` |
  | M2 | GET `/entities/{id}/financials?years=` | - | `list[FinancialFact]` |
  | M2 | GET `/subgraph?ids=&as_of=&depth=1` | - | `{"nodes":[Entity],"edges":[PathEdge]}` |
  | M3 | POST `/impact` | `{entity_id, event_type, as_of?, max_hops?, top_k?}` | `ImpactResult` |
  | M3 | GET `/events?entity_id=&since=&types=` | - | `list[Event]` |
  | M3 | POST `/agent/chat` | `{session_id, message, as_of?}` | `ChatResponse` |
  | M4 | PUT/GET `/watchlists/{id}` | `Watchlist` | `Watchlist` |
  | M4 | GET `/alerts?watchlist_id=&since=` | - | `list[Alert]` |
  | M4 | POST `/brief` | `{entity_id, as_of?}` | `BriefResult` |

  - 오류 형식: `{"error": {"code": "NOT_FOUND|INVALID_ARG|UPSTREAM|INTERNAL", "message": "..."}}`
  - 날짜는 ISO 8601(`YYYY-MM-DD`)
  - [v0.2.4, D-93 — 사용자 확인 필요] **`rel_types` 미지정 기본값**: F-12와 같이 None(전 유형)을 그대로 전달한다(API 쪽 기본값 고정 없음). `/paths`·`/exposure`의 OpenAPI `rel_types` 설명에 "미지정 시 전 관계 유형. 같은 노드 쌍에 여러 유형이 평행하면 confidence 최대 관계가 대표 엣지, 나머지는 `props.alt_relation_ids`/`alt_evidence_ids`(다른 유형 포함 가능)"를 적는다. 반복 파라미터 형식 `?rel_types=HOLDS_SHARES&rel_types=...`(현 구현) 유지.
  - [v0.2.4, D-94] **행 상한 잘림(truncated) 노출**: `/paths`·`/exposure` 응답에 헤더 2개를 **항상** 붙인다 — `X-KGraph-Truncated: true|false`(= `last_query_info["truncated"]`), `X-KGraph-Rows: <정수>`(= `rows`). 본문은 `list[Path]`·`list[ExposureItem]` 그대로(0.4 모델·F-23 타입 불변). OpenAPI 응답 헤더로 문서화. 본문 봉투(`{"items":..., "truncated":...}`) 전환은 M2(F-23/F-24 착수 시) 재검토 — 웹 UI가 헤더를 읽으려면 CORS `Access-Control-Expose-Headers`가 필요(F-23 몫).
  - [v0.2.4] `PathFinder`는 요청마다 새로 만든다(`last_query_info` 인스턴스 상태 경쟁 방지, T-22 권고, T-24 반영됨).
  - [v0.2.6, C-1, D-153 (a)·D-157] **반환 상한 도달 구별**: `/paths`·`/exposure` **정상(200) 응답**에 헤더 2개를 추가로 **항상** 붙인다.
    - `X-KGraph-Result-Limited: true|false` = F-12 `last_query_info["result_limited"]`(키가 없으면 false). true면 반환 상한을 넘는 결과가 있어 상한까지만 반환했다는 뜻이다.
    - `X-KGraph-Result-Limit: <정수>` = 그 호출에 적용한 반환 상한(현재 노출 100·경로 10).
    - **호환**: 응답 본문 모델(`list[Path]`·`list[ExposureItem]`)·순서·내용, 기존 헤더 `X-KGraph-Truncated`·`X-KGraph-Rows`의 값, API 쿼리 인자는 바꾸지 않는다. 오류(404·422 등) 응답에는 새 헤더를 붙이지 않는다(기존 헤더와 같은 규칙).
    - `X-KGraph-Truncated` OpenAPI 설명은 "탐색 단계의 Cypher 행 안전 상한(20,000행)에 도달해 결과가 불완전할 수 있으면 true. 반환 개수 상한(노출 100·경로 10)과는 별개이며 그것은 `X-KGraph-Result-Limited`로 표시"로 명확히 한다(값 불변, "20,000" 유지).
    - OpenAPI 엔드포인트 설명: `/entities/{id}/exposure` = 최대 **100개 기업**, 정렬 (1) 최소 홉 오름차순 (2) 같은 홉은 경로(노드열) 수 내림차순 (3) entity_id — 상한 도달 시 홉 수가 큰 기업부터 빠짐, 기업마다 대표 경로 최대 3개. `/paths` = 최대 **10개 경로**, 정렬 (1) 홉 오름차순 (2) score 내림차순 (3) 노드열. 두 곳 모두 "결과가 완전하려면 `X-KGraph-Result-Limited`와 `X-KGraph-Truncated`가 모두 false", "전체 건수는 제공하지 않음"을 적는다. 문구 원안 `docs/reports/05_m2_prep_report.md` 4.1절.
    - **범위 밖**: 후보 수·정확 전체 건수 노출(`X-KGraph-Result-Total` 등), `limit`·`offset`·필터 인자 — M2 P-1 후보(사용자 결정 대기). 웹 UI용 CORS `Access-Control-Expose-Headers`는 F-23 몫(D-157 (7)).
- **완료 조건**:
  - [ ] 마일스톤별 엔드포인트에 대해 픽스처 그래프 기반 API 테스트(정상·404·잘못된 인자)
  - [ ] OpenAPI 스키마가 0.4절 모델과 일치
  - [ ] 응답 어디에도 비밀값 없음
  - [ ] [v0.2.4] `/paths`·`/exposure` 정상 응답에 `X-KGraph-Truncated`·`X-KGraph-Rows` 헤더 존재, 상한 monkeypatch 시 `true`, 평시 `false`; 오류(404·422) 응답에는 붙이지 않아도 된다. OpenAPI에 두 헤더와 `rel_types` 기본 정책 설명 존재
  - [ ] [v0.2.6, C-1] `/paths`·`/exposure` 정상 응답에 `X-KGraph-Result-Limited`(boolean)·`X-KGraph-Result-Limit`(integer) 존재, `result_limited` 값·limit이 헤더로 옮겨지고 키가 없으면 `false`, 오류 응답에는 새 헤더 없음. OpenAPI 응답 헤더 4개(`X-KGraph-Truncated` 설명에 "20,000" 유지)와 엔드포인트 설명의 상한(100·10)·"모두 false" 문구 존재. 기존 응답 본문·기존 헤더 값 불변(기존 API·e2e 테스트 통과). `KGRAPH_E2E=1` e2e는 헤더 존재·형식, "본문 길이 < limit이면 false", "true면 본문 길이 = limit"까지 단언하고 `true`를 고정 기대값으로 두지 않는다(D-157 (4)) (T-46)

#### F-22 M2(P-1) 확장 — T-46(C-1) 범위 아님 [v0.2.7, D-161 (5)]

> 이 소절은 M2 작업이다. T-46(C-1)은 위 v0.2.6 문구만 구현한다. P-1은 F-12 M2(P-1) 확장과 한 작업으로 묶는 것을 권장하며(같은 인자·같은 후보 수), **T-46 done 뒤** `main.py`를 확장한다.

- **쿼리 인자 추가(모두 선택, 생략하면 M1 동작과 같음)**:

  | 엔드포인트 | 추가 인자 | 기본값 | 전달 |
  |---|---|---|---|
  | GET `/entities/{id}/exposure` | `sides`(반복 파라미터 `?sides=UPSTREAM&sides=MIXED`, `rel_types`와 같은 형식) | 미지정 = 전부 | F-12 `exposure(sides=)` |
  | | `min_share_ratio`(float, %, 0~100) | 미지정 = 필터 없음(D-127·D-153 (c): API는 0주·"-" 관계를 전부 반환). [v0.2.18] 동작은 F-12 "거르기 규칙" | `min_share_ratio=` |
  | | `limit`(int) | 100 | `limit=` |
  | | `offset`(int) | 0 | `offset=` |
  | GET `/paths` | `limit`(int) | 10 | `find_paths(limit=)` |
  | | `offset`(int) | 0 | `offset=` |

  - `limit` 상한은 pm·architect가 성능 실측으로 정한다(P-1 캔버스). 범위 밖 값·정의 밖 `sides` 값은 422 `INVALID_ARG`.
- **헤더 추가**: `X-KGraph-Result-Total: <정수>` = F-12 `last_query_info["result_candidates"]`(필터 뒤·슬라이스 전 L1 후보 수, 추가 질의 0). `/paths`·`/exposure` 정상 응답에 항상 붙이고 오류 응답에는 붙이지 않는다. 키가 없는 조기 반환이면 본문 길이를 넣는다(P-1 캔버스에서 확정).
  - OpenAPI 설명: "`X-KGraph-Truncated=true`이면 이 값은 **하한**이다(탐색 행 상한에 걸려 더 있을 수 있음)."
  - `X-KGraph-Result-Limit`은 그 요청에 적용한 `limit` 값이 된다(v0.2.6 정의 그대로). `X-KGraph-Result-Limited`는 F-12 P-1 확정 정의를 따른다.
  - **v0.2.6 OpenAPI 문구 변경**: C-1의 "전체 건수는 제공하지 않음"은 P-1 반영 때 "후보 수는 `X-KGraph-Result-Total`(행 상한 도달 시 하한), 행 상한과 무관한 정확 건수는 제공하지 않음"으로 바꾼다. 이 문구 변경과 `tests/api/` 헤더 집합 단언(4개 → 5개) 수정은 P-1 캔버스에서 사전 승인한다.
- **봉투 전환 없음**: 응답 본문은 `list[Path]`·`list[ExposureItem]` 배열 그대로, 정보는 헤더로만 준다(v0.2.4 "M2 재검토"의 결론 = 헤더 방식 유지). 웹 UI가 헤더를 읽도록 F-23 CORS `Access-Control-Expose-Headers`에 `X-KGraph-*`를 넣는다(F-23 몫).
- 범위 밖: L2 정확 건수, 정렬 인자(Could), `/entities/{id}/relations`의 페이지·필터.
- **완료 조건(P-1)**:
  - [ ] **회귀**: 새 인자 없이 호출한 `/paths`·`/exposure`의 본문·기존 헤더 4개 값이 M1(v0.2.6 구현)과 같다 — 기존 API 테스트·`KGRAPH_E2E=1` e2e 통과
  - [ ] 인자별 픽스처 API 테스트(정상·경계·422), `X-KGraph-Result-Total` = 필터 뒤 후보 수, 페이지를 이으면 전체와 같음
  - [ ] OpenAPI에 새 인자·`X-KGraph-Result-Total` 헤더와 "Truncated=true면 하한" 문구 존재
  - [ ] 실데이터 SC-05 표본 p95 ≤ 2초(F-28 재측정)

#### F-22 거르기 설명 [v0.2.18, E-1 (가)]

- `/exposure`의 인자, 본문 모델, 헤더 5개는 그대로다. 거르기 동작은 F-12 "거르기 규칙"을 따르고 `main.py`는 설명 문구만 바꾼다. `/paths`의 응답과 설명, 공용 문구 `RESULT_COMPLETENESS`는 바꾸지 않는다.
- **"완전"의 조건**: `offset=0`이고 `X-KGraph-Result-Limited`와 `X-KGraph-Truncated`가 모두 false면, 그 응답은 요청 조건을 만족하는 기업을 모두 담고 있다. 여기서 "모두"는 다음 안에서다: 적재된 공시, `as_of`에 보이는 최신 관계, `max_hops`·`rel_types`·`listed_only`, 허브와 개인을 중간에 두지 않는 탐색 규칙. 두 회사 사이의 관계를 모두 보여 준다는 뜻은 아니다.
- **OpenAPI 문구**
  - `min_share_ratio` 설명: "경로 내 모든 HOLDS_SHARES 관계의 지분율(%)이 이 값 이상인 경로만 씁니다(같은 값 포함). 두 회사 사이에 관계가 여러 개면 조건을 만족하는 관계를 찾아 보여 줍니다. 홉끼리 곱하거나 주식 종류별 지분율을 더하지 않습니다. 양수이면 None과 '-'는 제외합니다. 다른 관계 유형은 이 조건과 무관하게 통과하므로 지분만 보려면 rel_types=HOLDS_SHARES를 함께 지정하세요. 미지정 또는 0이면 전부 포함합니다. 웹 UI 기본 숨김은 이 인자로 구현합니다."
  - `sides` 설명(새로 추가): "조회 기업에서 본 경로 방향입니다. UPSTREAM은 상대가 조회 기업 쪽으로 출자한 경로, DOWNSTREAM은 조회 기업이 상대 쪽으로 출자한 경로, MIXED는 두 방향이 섞인 경우입니다. 다른 관계 유형도 관계의 출발에서 도착 방향으로 같은 규칙을 씁니다. max_hops 안에 그 방향의 경로가 있으면 포함하므로 한 기업이 여러 방향의 조회에 나올 수 있습니다. 여러 값을 주면 합집합이며 기업마다 한 방향으로 보여 줍니다. min_share_ratio와 함께 주면 같은 경로가 두 조건을 모두 만족해야 합니다. 미지정이면 전부 포함합니다."
  - `/exposure` 설명 끝에 추가: `RESULT_COMPLETENESS` 뒤에 줄바꿈 하나(`\n`)를 넣고 아래 문구를 붙인다. 공백으로 이으면 `tests/api/test_api_p1_qa.py`가 금지하는 문자열("건수는 제공하지 않습니다. ", 마침표 뒤 공백)이 생기기 때문이다. 문구: "sides나 min_share_ratio를 주면 조건을 만족하는 경로만으로 hops, side, paths, 정렬과 건수를 계산합니다. 두 헤더가 모두 false이고 offset이 0이면 적재된 공시와 요청 범위 안에서 조건을 만족하는 기업이 모두 들어 있습니다. 두 회사 사이에 관계가 여러 개면 paths에는 노드열마다 하나만 보이고, 그 값이 가장 큰 지분이라는 보장은 없습니다. 나머지는 props.alt_relation_ids에 있습니다."
- **README 문구**("알려진 한계" 3번 뒤에 4번으로 추가. 3번의 두 헤더 문장은 유지)
  - "4. **노출 거르기와 대표 관계**: `sides`나 `min_share_ratio`를 주면 조건을 만족하는 경로가 있는 기업을 모두 찾는다. 위 두 헤더가 모두 false이고 `offset`이 0이면 적재 범위와 요청 범위 안에서 빠진 기업이 없다. 두 조건을 함께 주면 같은 경로가 둘 다 만족해야 한다. `hops`와 `side`는 거른 뒤의 값이다."
  - "두 회사 사이에 관계가 여러 개면 노출은 그중 하나만 보여 주고, 가장 큰 지분이라는 보장은 없다. 예를 들어 2023-12-27 기준 한진칼을 거르지 않고 조회하면 대한항공이 우선주 0.86%로 보인다(보통주는 26.13%). 두 회사 사이의 지분을 모두 보려면 `/entities/{id}/relations`를 쓴다(최대 200건)."
- **완료 조건(거르기 설명)**:
  - [ ] OpenAPI의 두 인자 설명과 `/exposure` 설명에 위 문구가 있고, 기존 문구 시험(`tests/api/test_api_c1.py`, `test_api_p1_qa.py`, `test_t24a_qa.py`)이 통과한다
  - [ ] `web/openapi.json`과 `web/src/api/schema.d.ts`를 다시 만들었고, 차이는 설명 문구뿐이다
  - [ ] README "알려진 한계"에 위 두 문단이 있다

#### F-22 요청 시간 상한과 DB 오류 구분 [v0.2.24, E-5, T-110]

> 구현 전 명세다. 지금 코드에는 시간 상한이 없고, 모든 DB 오류가 기록 없이 같은 503이 된다. 0.4 모델은 바꾸지 않는다.

**1. 상한이 걸리는 곳**

- 값은 **요청 하나에 10초**다. [v0.2.30] 5번의 측정으로 **확정**했다(D-452 (4)). T-81b 뒤 같은 방법으로 다시 잰다. 상수 한 곳에 두고(`REQUEST_TIMEOUT_S`), 시험에서는 `create_app(..., request_timeout_s=)`로 바꾼다.
- 질의마다가 아니라 요청 전체에 건다. API가 요청을 받은 때부터 재고, 질의마다 **남은 시간**을 DB에 넘긴다. 존재 확인, 압축 질의, 행 상한을 넘었을 때의 구 질의, 기업 정보 조회가 모두 같은 10초를 나눠 쓴다.
- 대상은 `GraphService`를 거치는 엔드포인트 전부다: `/entities`, `/entities/{id}`, `/relations`, `/financials`, `/paths`, `/exposure`, `/evidence/{id}`. 뒤에 추가되는 `GraphService` 사용 엔드포인트도 같다.
- `/meta/coverage`와 `/health`에는 이 상한을 걸지 않는다. 탐색 범위를 키우는 인자가 없고 `GraphService`를 쓰지 않기 때문이다. 오류 구분과 기록은 똑같이 적용하고, `/meta/coverage`의 시간은 5번에서 함께 잰다.
- DB에 붙지 못할 때도 오래 기다리지 않게 API 드라이버의 연결 시간과 연결 대기 시간을 각각 5초(잠정) 이하로 둔다. 드라이버 기본값은 상한보다 길 수 있다.
- F-17 도구는 HTTP를 거치지 않고 `GraphService`를 직접 쓴다. 그래서 상한은 API가 아니라 질의 계층에 둔다.

```python
# src/kgraph/query/deadline.py (새 파일)
class RequestTimeout(Exception): ...          # 남은 시간이 없거나 DB가 시간 초과로 질의를 끝냄
@contextmanager
def request_deadline(seconds: float) -> Iterator[None]: ...   # contextvar. 안에서 부른 GraphService._run에 적용
def remaining() -> float | None: ...          # 상한이 없으면 None
```

- `GraphService._run`은 질의 전에 `remaining()`을 본다. None이면 지금과 같은 인자로 부른다. 0 이하면 질의를 보내지 않고 `RequestTimeout`을 낸다. 0보다 크면 `neo4j.Query(text, timeout=남은 초)`로 보낸다.
- **놓치기 쉬운 곳 네 가지**
  1. 드라이버에서 `timeout=0`은 "제한 없음"이다. 남은 시간이 0이거나 음수일 때 그대로 넘기면 상한이 사라진다.
  2. `search_entities`는 전문검색의 `Neo4jError`를 잡아 부분일치 결과로 넘어간다. 시간 초과는 여기서 삼키지 말고 다시 낸다.
  3. FastAPI의 동기 의존성에서 설정한 contextvar는 엔드포인트로 이어지지 않는다. ASGI 미들웨어나 엔드포인트 안에서 설정한다.
  4. DB는 시간 초과를 일정 간격으로 확인한다(`db.transaction.monitor.check.interval`, 기본 2초). 그래서 504는 상한보다 조금 늦게 올 수 있다. 상한 + 3초까지 허용한다.
- 마지막 질의가 끝난 뒤의 Python 계산은 중간에 끊지 않는다. 계산을 마쳤을 때 10초를 조금 넘었어도 더 보낼 질의가 없으면 200으로 답한다.
- **막지 못하는 경우**: 연결된 채로 DB 프로세스가 멈춰 응답이 전혀 없으면 DB 쪽 제한이 동작하지 않는다. 이번 범위에서 다루지 않는다.

**2. 응답 코드와 본문**

| 구분(`kind`) | 해당하는 오류 | 응답 | 다시 보내면 |
|---|---|---|---|
| `TIMEOUT` | `RequestTimeout`, 코드에 `TransactionTimedOut`이 든 DB 오류, 상한이 지난 뒤의 `Transaction.Terminated` | **504** `TIMEOUT` | 같은 요청은 또 실패할 수 있다. 범위를 줄인다 |
| `DB_UNAVAILABLE` | `ServiceUnavailable`, `SessionExpired`, `ConnectionAcquisitionTimeoutError` | 503 `UPSTREAM` | 잠시 뒤 다시 시도 |
| `DB_TRANSIENT` | `TransientError`(메모리 부족, 잠금 충돌 등) | 503 `UPSTREAM` | 잠시 뒤 다시 시도 |
| `DB_AUTH` | `AuthError`, `Forbidden`, `ConfigurationError` | 503 `UPSTREAM` | 설정을 고쳐야 한다 |
| `DB_QUERY` | 그 밖의 `ClientError`(문법, 자료형 등) | **500** `INTERNAL`(지금은 503) | 소용없다. 코드 결함이다 |
| `DB_OTHER` | 그 밖의 `Neo4jError`·`DriverError` | 503 `UPSTREAM` | 모름 |

- 위에서부터 차례로 판정한다. `AuthError`와 `Forbidden`은 `ClientError`의 하위 클래스라서 `DB_QUERY`보다 먼저 봐야 한다.
- 504를 고른 이유: 503과 나눠야 호출자가 "잠시 뒤 다시"와 "범위를 줄여서 다시"를 구분할 수 있다. 인자 값 자체는 유효하므로 422는 맞지 않는다.
- 504 본문은 지금의 오류 형식을 그대로 쓴다. `/paths`와 `/exposure`에는 줄이는 방법을 붙이고, 다른 엔드포인트에는 첫 문장만 넣는다. 초 값은 적용한 상한에서 가져온다.

```json
{"error": {"code": "TIMEOUT", "message": "Request exceeded the 10 second limit. Reduce max_hops or narrow rel_types."}}
```

- 503과 500의 본문 문구는 지금과 같다. 응답에 DB 오류 코드, 주소, 질의문을 넣지 않는다. 오류 응답에는 `X-KGraph-*` 헤더를 붙이지 않는다.
- 일부 결과를 담아 200으로 답하지 않는다. 빠진 기업이 있는 목록을 완전한 것으로 읽을 수 있기 때문이다.

**3. T-110에서 바꿀 필드**(구현 전에는 위의 오류 형식 줄이 지금 동작이다)

| 대상 | 지금 | 바꾼 뒤 |
|---|---|---|
| `ErrorDetail.code`(`src/kgraph/api/main.py`) | `NOT_FOUND`, `INVALID_ARG`, `UPSTREAM`, `INTERNAL` | `TIMEOUT` 추가 |
| 라우터 공통 응답(OpenAPI) | 422, 503, 500 | 504(`ErrorBody`) 추가 |

`web/openapi.json`과 `web/src/api/schema.d.ts`도 다시 만든다. 차이는 이 두 가지뿐이어야 한다.

**4. 기록할 내용**

- DB 오류와 시간 초과마다 로그 한 줄을 남긴다(로거 `kgraph.api`, JSON). 항목은 `request_id`, `method`, `route`(경로 틀), `params`, `status`, `kind`, `exc_class`, `neo4j_code`(없으면 null), `message`(앞 300자), `elapsed_ms`, `limit_s`, `query_count`, `last_query_ms`다.
- `params`에는 `id`, `src`, `dst`, `max_hops`, `rel_types`, `direction`, `as_of`, `sides`, `min_share_ratio`, `limit`, `offset`, `years`만 넣는다. 검색어 `q`와 질의문은 넣지 않는다. `message`에 비밀번호 설정값이 있으면 가린다.
- 5초(상한의 절반)를 넘긴 정상 응답도 같은 항목으로 한 줄 남긴다(`kind` = `SLOW`).
- 질의에 `metadata={"app": "kgraph-api", "request_id": ...}`를 붙인다. 끊긴 뒤 DB에 남은 작업이 우리 것인지 `SHOW TRANSACTIONS`로 확인하기 위해서다.
- `search_entities`가 전문검색 오류를 잡고 200으로 답할 때는 지금의 경고 로그를 유지한다.

**5. 값을 확정하는 측정**

- **준비**: 7687은 읽기만 한다. 다른 부하가 없을 때 재고, 시작 전의 `docker stats`를 남긴다. 실제 시간을 보려고 상한을 60초로 올려 잰다. `as_of`는 측정일로 고정한다.

| 묶음 | 요청 | 횟수 |
|---|---|---|
| A | 관계가 많은 상장사 20곳의 `/exposure?max_hops=3`(나머지 기본값) | 곳마다 3회 |
| B | API를 다시 켠 뒤 첫 요청으로 삼성전자(`00126380`) `/exposure?max_hops=3` | 다시 켜기 3번 |
| C | SC-05 경로 표본의 `/paths`(기본값) | 표본마다 1회 |
| D | `/meta/coverage`, 삼성전자 `/relations` | 각 3회 |

- A의 20곳은 `as_of`에 보이는 관계 수(양방향, `MEMBER_OF_GROUP` 제외)가 많은 순이고, 같으면 `entity_id` 순이다. 고른 목록과 관계 수를 보고서에 적는다. DB 컨테이너를 다시 켠 직후의 값은 pm이 허용할 때만 B에 1회 더한다.
- **판정**: A·B·C가 모두 10초 이하면 10초로 확정한다. 하나라도 넘으면 구현자가 값을 바꾸지 않고 pm이 정한다. D의 `/meta/coverage`가 10초를 넘으면 상한 제외를 유지할지 pm에게 묻는다.
- 요청별 원자료(시각, 인자, 상태 코드, ms)를 남긴다. T-81b 뒤 같은 20곳과 같은 방법으로 다시 잰다.
- **503 재현**: 기록을 켠 채 상한을 끄고 M2 평가 때와 같은 순서로 한다. 삼성전자 6홉을 보내 60초에 클라이언트가 끊고, 이어서 3홉을 10번 보낸다. 이를 2회 한다. 503이 나오면 로그의 `kind`와 `neo4j_code`로 설명한다. 나오지 않으면 "재현되지 않음"이라고 적고 원인을 추정으로 단정하지 않는다. 이때 E-5 ④의 충족 여부는 pm이 정한다.
  - [v0.2.27, D-452, 사용자 승인 2027-01-02, **기준 완화**] 재현에서 상한 없는 6홉이 DB 힙 부족으로 503이 됐다. M2의 503(6홉을 끊은 뒤 3홉에서 난 것)은 로그가 없어 "원인 확인 못 함"으로 적고 E-5 ④를 닫는다. 503이 다시 나오면 다시 연다. 기준은 `docs/03_milestones.md` "E-5 판정 기준 완화"다.

**6. 완료 조건(T-110)**

- [ ] 남은 시간이 0 이하면 질의가 DB로 가지 않고 `RequestTimeout`이 난다. `timeout=0`이나 음수를 넘기는 호출이 없다(가짜 드라이버와 가짜 시계)
- [ ] 질의가 여러 번인 `/exposure`에서 뒤 질의의 `timeout`이 앞 질의에 쓴 시간만큼 줄어든다. 구 질의로 다시 받는 경우도 포함한다
- [ ] `request_deadline` 밖에서는 `GraphService`가 드라이버에 넘기는 인자가 변경 전과 같다
- [ ] 2번 표의 여섯 `kind`마다 예외를 하나 이상 넣어 상태 코드, `code`, 로그의 `kind`가 표와 같다. `AuthError`는 503이고 문법 오류는 500이다
- [ ] 전문검색 단계의 시간 초과는 504다. 인덱스 없음 오류는 지금처럼 200이다
- [ ] 504 본문이 2번과 같고, `/paths`·`/exposure`에만 줄이는 방법이 있다. 오류 응답에 `X-KGraph-*` 헤더, 주소, 비밀번호, 질의문이 없다
- [ ] 로그 한 줄에 4번의 항목이 모두 있고 검색어와 비밀번호가 없다
- [ ] 실데이터: 삼성전자 6홉이 200 또는 504로 상한 + 3초 안에 끝난다. 504 뒤 5초 안에 `SHOW TRANSACTIONS`에 그 `request_id`의 작업이 없다. 바로 이어 보낸 3홉 요청 10건이 모두 200이다
- [ ] 200 응답의 본문과 헤더가 변경 전과 같다(고정 요청 묶음, `as_of` 고정)
- [ ] 5번의 측정값과 판정, 503 재현 결과가 보고서에 있다

#### F-22 관계 목록 건수와 빠진 자료 표시 [v0.2.24, E-2·E-3 1단계, T-111]

> 구현 전 명세다. `/relations`와 `/financials`의 본문(`list[PathEdge]`, `list[FinancialFact]`), 순서, 인자는 바꾸지 않고 헤더만 더한다. 0.4 모델도 그대로다. 화면 쪽은 F-23의 "관계 건수와 빠진 자료 표시"에 있다.

**1. T-111에서 바꿀 필드**(200 응답 헤더. 오류 응답에는 붙이지 않는다)

| 엔드포인트 | 헤더 | 값 |
|---|---|---|
| `/entities/{id}/relations` | `X-KGraph-Result-Total` | 요청 조건(`rel_types`, `direction`, `as_of`, `min_confidence`)에 맞는 관계 수. 200건으로 자르기 전의 수 |
| | `X-KGraph-Result-Limit` | 200 |
| | `X-KGraph-Result-Limited` | 전체가 200건보다 많으면 `true`. 정확히 200건이면 `false` |
| | `X-KGraph-Truncated` | `X-KGraph-Result-Total`이 하한이면 `true`. 정확히 세는 동안은 항상 `false`(3번) |
| `/entities/{id}/relations`, `/entities/{id}/financials` | `X-KGraph-Missing` | 빠진 자료와 이유(4번) |

- 네 헤더의 이름과 뜻은 `/paths`·`/exposure`와 맞췄다. `/relations`에 `X-KGraph-Rows`와 `limit`·`offset` 인자는 넣지 않는다.
- CORS `Access-Control-Expose-Headers`에 `X-KGraph-Missing`을 더한다. `PATH_HEADERS`에는 넣지 않는다. 그 다섯 개는 `/paths`·`/exposure`의 헤더 집합이라 그대로 둔다.
- 정렬은 바꾸지 않는다. 소속 집단은 화면이 `rel_types=MEMBER_OF_GROUP`으로 따로 물어 해결한다(F-23).

**2. 질의 계층**

```python
# src/kgraph/query/service.py
@dataclass(frozen=True)
class RelationPage:
    items: list[PathEdge]
    total: int               # 자르기 전 건수
    total_is_lower_bound: bool = False

def get_relations_page(self, entity_id, rel_types=None, direction="BOTH", as_of=None,
                       min_confidence=0.0, limit=200) -> RelationPage: ...
```

- 기존 `get_relations(...) -> list[PathEdge]`는 인자와 결과를 유지한다. `get_relations(...) == get_relations_page(...).items`다.
- 건수와 목록은 **질의 한 번**에서 얻는다. 둘을 따로 물으면 그 사이의 적재로 어긋날 수 있고, 선택과 정렬도 두 번 하게 된다.
- `total`은 스냅샷 선택과 `min_confidence`까지 적용한 뒤의 수다. DB에 있는 관계를 모두 센 수가 아니다.

**3. 1초를 넘을 때 "200건 이상"으로 바꾸는 조건**

- **재는 법**: 삼성전자(`00126380`) `/relations`를 인자 없이 부른다. 예열 1회를 빼고 20회 재서 p95를 본다. 변경 전 코드도 같은 방법으로 재서 함께 적는다.
- **p95가 1,000 ms 이하**면 정확한 건수를 유지한다. **넘으면** 201건까지만 받는 방식으로 바꾼다. T-111에서 한 번, T-81b 뒤에 한 번 더 판정한다. 요청마다 자동으로 바꾸지 않는다.
- 바꾼 뒤 200건이 넘는 기업은 `X-KGraph-Result-Total: 200`, `X-KGraph-Truncated: true`, `X-KGraph-Result-Limited: true`다. 200건 이하인 기업은 정확한 건수와 `X-KGraph-Truncated: false`를 그대로 준다. 헤더 이름이 같아서 화면은 고치지 않아도 된다.
- 바꾸기 전에 201건 방식의 시간도 잰다. DB는 자르기 전에 모든 관계를 고르고 정렬하므로 줄지 않을 수 있다(추정). 줄지 않으면 바꾸지 않고 두 값을 pm에게 보고한다.

**4. 빠진 자료의 이유: `X-KGraph-Missing`**

- 형식은 `키=이유`를 쉼표로 이은 ASCII 문자열이다. 빠진 것이 없으면 `none`이다. 키 순서는 `/relations`는 `RelType` 정의 순, `/financials`는 연도 오름차순이다. 모르는 이유가 오면 `NO_DATA`로 읽는다.

| 이유 | 뜻 | 쓰는 곳 | 작업 |
|---|---|---|---|
| `OUT_OF_RANGE` | **적재하지 않음**. 요청한 시점, 연도, 관계 유형이 이 시스템의 적재 범위 밖이다 | 둘 다 | T-111 |
| `NO_DATA` | **자료 없음**. 적재 범위 안인데 이 시스템에 자료가 없다. 이유는 모른다. 공시가 없다는 뜻이 아니다 | `/financials` | T-111 |
| `FOREIGN_CURRENCY` | 외화로 공시한 연도라 싣지 않았다 | `/financials` | T-112(아래 "외화 공시 이유") |

- **적재 범위 표**(API 코드의 상수 한 곳): 지분 2021-05-10부터, 기업집단 2021-05-01부터, 재무 2021-06-10부터이고 사업연도 FY2021~FY2025다. 7687의 가장 이른 `disclosed_at`과 견줘 확인한다. 새로 적재하는 작업은 이 표도 고친다.
- **`/relations`의 키는 관계 유형**이다. `rel_types`를 주면 준 유형을, 주지 않으면 적재 범위 표에 있는 유형을 본다. `as_of`(없으면 오늘)가 시작일보다 앞이거나 표에 없는 유형이면 `OUT_OF_RANGE`다. 범위 안에서 0건인 것은 본문과 건수로 알 수 있어 적지 않는다.
- **`/financials`의 키는 사업연도**다. `years`를 주면 준 연도를, 주지 않으면 FY2021~FY2025를 본다. 자료가 한 건이라도 있는 연도는 적지 않는다. 한 건도 없는 연도는 `as_of`가 시작일보다 앞이거나 연도가 범위 밖이면 `OUT_OF_RANGE`, 아니면 `NO_DATA`다. 기준 시점에 아직 공시되지 않은 연도도 `NO_DATA`다.
- 예: 두산밥캣을 `years=2023&years=2024&years=2025`로 부르면 `2023=NO_DATA,2024=NO_DATA,2025=NO_DATA`다. 삼성전자 `/relations?as_of=2021-03-31`은 `HOLDS_SHARES=OUT_OF_RANGE,MEMBER_OF_GROUP=OUT_OF_RANGE`다.
- **T-112의 자리**: T-112는 두산밥캣의 세 값을 `FOREIGN_CURRENCY`로 바꾸고 화면 문구를 더할 뿐, 헤더 이름과 형식, 본문은 바꾸지 않는다. T-111은 이 값을 내보내지 않는다. [v0.2.30] 이유는 재무 수집 기록에서 읽는다(아래 "외화 공시 이유").

**5. OpenAPI와 README 문구 정정(D-394, D-395)**

- `/paths` 첫 문장: "두 기업 사이의 경로를 방향과 무관하게 기본 10개(limit으로 최대 50개) 반환합니다."
- `/exposure` 첫 문장: "max_hops 이내의 기업을 기본 100개(limit으로 최대 500개) 반환합니다." 두 설명의 나머지는 그대로 둔다.
- `RESULT_COMPLETENESS` 첫 문장: " 결과가 완전하려면 offset이 0이고 X-KGraph-Result-Limited와 X-KGraph-Truncated가 모두 false여야 합니다. " 뒤 문장은 그대로 둔다. T-108 때 이 문구를 바꾸지 않기로 한 것을 대신한다.
- `/relations` 설명(새로): "한 기업의 관계를 관계 유형 이름순으로 최대 200건 반환합니다. 조건에 맞는 전체 건수는 X-KGraph-Result-Total이며, X-KGraph-Truncated가 true이면 하한입니다. X-KGraph-Result-Limited가 true이면 200건에서 잘린 것이므로 rel_types와 direction으로 나눠 조회하세요. 적재 범위 밖의 관계 유형은 X-KGraph-Missing에 표시합니다."
- `/financials` 설명 (4): "(4) 빈 목록이나 빠진 연도는 이 시스템에 자료 없음을 뜻합니다. 0이 아니며, 공시가 없다는 뜻도 아닙니다(404도 아님). 연도별 이유는 X-KGraph-Missing에 표시합니다. 없는 기업만 404입니다."
- README "알려진 한계" 3번의 완전성 설명에 "`offset`이 0이고"를 더한다. 5번(200건)은 건수와 끊김이 표시된다고 고친다. 6번(외화 공시)은 T-112에서 고친다.

**6. 완료 조건(T-111, API)**

- [ ] 관계가 0, 199, 200, 201건인 경우 `X-KGraph-Result-Total`이 그 수와 같고 `X-KGraph-Result-Limited`는 201건에서만 `true`다. 본문은 최대 200건이다
- [ ] 같은 조건을 `limit`을 크게 준 `get_relations`로 센 수와 `total`이 같다. `rel_types`, `direction`, `min_confidence`를 준 경우도 포함한다
- [ ] `/relations`와 `/financials`의 본문이 변경 전과 바이트 단위로 같다(고정 요청 묶음, `as_of` 고정)
- [ ] 하한 방식일 때의 헤더(200, `true`, `true`)를 `RelationPage(total_is_lower_bound=True)`를 넣어 시험한다
- [ ] `X-KGraph-Missing`: 시작일 하루 전은 `OUT_OF_RANGE`, 시작일 당일은 아님. 표에 없는 유형, 범위 밖 연도, 자료가 있는 연도, `years` 생략, 빠진 것 없음(`none`)을 시험한다
- [ ] 실데이터: 삼성전자의 `X-KGraph-Result-Total`이 `rel_types`별 건수의 합과 같다. 4번의 두 예와 같은 값이 나온다
- [ ] OpenAPI에 5번의 문구와 새 헤더가 있고, `/paths`·`/exposure`의 헤더는 다섯 개 그대로다. `web/openapi.json`과 `web/src/api/schema.d.ts`를 다시 만들었다
- [ ] 3번의 측정값(변경 전과 후)과 판정이 보고서에 있다

**7. 영향을 받는 시험**(T-111 캔버스에서 수정을 미리 승인한다)

| 시험 | 이유 |
|---|---|
| `tests/api/test_api_p1_qa.py` `test_cors_allowed_both_origins_and_denied` | 노출 헤더 다섯 개를 정확히 비교한다. `X-KGraph-Missing`을 더한다 |
| `tests/api/test_api_p1.py` `test_exposure_pagination_headers_and_cors` | 노출 헤더가 `PATH_HEADERS`와 같다고 본다. 같은 이유로 고친다 |
| `tests/api/test_t24a_qa.py` 29~30행(변경 전 기준) | `/relations`에 헤더 문서가 없다고 단언한다. "다섯 개가 있고 `X-KGraph-Rows`는 없다"로 고친다([v0.2.30] 보충, D-459 (4)) |
| `web/src/App.test.tsx` 85·123·129행 | "공개된 주요 재무 자료가 없습니다" 문구를 찾는다. F-23의 새 문구로 고친다 |

- 고치지 않고 통과해야 하는 시험: `test_fields_match_doc`(0.4 모델 불변), `test_openapi_matches_models`와 `test_openapi_headers_params_text`(헤더 다섯 개), `test_documented_limits_and_dates`("모두 false"), `test_api_t108.py`(상수를 가져다 비교), `test_financials_openapi`("자료 없음"이 설명에 있어야 함).
- T-110은 지금 시험의 단언을 고칠 필요가 없을 것으로 본다(코드를 읽고 판단, 실행하지 않음). DB에 붙지 못하면 503 `UPSTREAM`이라는 `test_api_qa_full`의 단언도 유지된다. `PathFinder(graph)`를 두 곳에서 그대로 부르고 `graph`를 다른 객체로 감싸지 않아야 한다. 감싸면 `test_per_request_pathfinder_in_source`와 가짜 그래프를 쓰는 재무 시험이 깨진다.

#### F-22 외화 공시 이유 [v0.2.30, E-3 2단계, T-112]

> 구현 전 명세다. `X-KGraph-Missing`의 이름과 형식, 응답 본문, 요청 인자, 0.4 모델은 그대로다. `/financials`의 이유에 `FOREIGN_CURRENCY`가 생길 뿐이다. 화면은 F-23의 "외화 공시와 화면 보완"에 있다.

**1. 무엇으로 판단하나**

- 외화 공시라는 사실은 **DB에 없다.** F-04가 외화 값을 빼고 원화 값만 `FinancialFact`로 만들기 때문이다.
- 근거는 F-04가 이미 남긴 **재무 수집 기록**이다: `{DATA_DIR}/normalized/manifests/financials_{연도}.manifest.jsonl`(FY2021~FY2025, 한 줄이 회사 하나·연도 하나). DART 응답의 `currency`가 비어 있지 않고 `KRW`가 아닌 계정은 `missing_accounts`의 이유가 `FOREIGN_CURRENCY`다.
- API는 켜질 때 이 파일들을 한 번 읽어 메모리에 둔다. DB 쓰기, 스키마 변경, DART 호출이 없다. 회사 이름이나 ID를 코드와 설정에 적지 않는다.
- **외화 공시 연도의 조건**(모두 만족): `status`가 `NO_FACT`, `missing_accounts`에 여섯 계정이 모두 있고 이유가 전부 `FOREIGN_CURRENCY`, `rcept_no`가 14자리이고 앞 8자리가 날짜다. 이유가 섞인 연도는 외화 때문이라고 단정하지 않고 `NO_DATA`로 둔다. 지금 기록에는 섞인 줄이 없다.
- 지금 기록에서 이 조건에 맞는 것은 **118건**이다(FY2021·2022·2023 각 24, FY2024·2025 각 23). 회사로는 25곳이다(T-109 캔버스 3장).

```python
# src/kgraph/query/foreign_currency.py (새 파일)
def load_foreign_currency_years(manifest_dir: Path, years: Iterable[int]) -> dict[str, dict[int, date]]: ...
# entity_id → {사업연도: 접수일}. 접수일은 rcept_no 앞 8자리

# src/kgraph/api/main.py
def missing_financials(facts, years, as_of, foreign: Mapping[int, date] = {}) -> str: ...
```

- `create_app()`은 `app.state.foreign_currency_years = {}`로 시작하고, lifespan에서 `Settings.data_dir`의 기록으로 채운다. lifespan을 거치지 않는 시험은 빈 값으로 돈다.
- **파일이 없거나 읽지 못하면** API는 그대로 켜지고, 그 연도의 외화 공시는 `NO_DATA`로 나온다. 한 줄이라도 형식이 깨졌으면 그 파일 전체를 쓰지 않는다. 파일마다 경고 로그 한 줄(`kgraph.api`, 파일 이름과 이유)을 남긴다. 데모 컨테이너처럼 `data/`가 없는 환경이 여기에 해당한다.
- 재무를 다시 수집하면 API를 다시 켜야 반영된다. 일부 회사만 다시 수집해 기록을 덮어쓰면 나머지 회사는 `NO_DATA`로 돌아간다. 틀린 이유를 말하지는 않는다.

**2. 이유의 우선순위**(연도마다 위에서부터 보고 처음 맞는 하나만 적는다)

| 순서 | 조건 | 결과 |
|---|---|---|
| 1 | 응답 본문에 그 연도의 자료가 한 건이라도 있다 | 적지 않는다 |
| 2 | `as_of`가 재무 적재 시작일보다 앞이거나 연도가 적재 범위 밖이다 | `OUT_OF_RANGE` |
| 3 | 외화 공시 연도이고 접수일 ≤ `as_of`다 | `FOREIGN_CURRENCY` |
| 4 | 그 밖 | `NO_DATA` |

- **일부 연도만 외화인 회사**는 연도마다 따로 판단한다. 원화로 공시한 연도는 값이 나오고 이유가 없다.
- 접수일 전에는 외화로 공시했다는 사실을 아직 알 수 없으므로 `NO_DATA`다. 정정 공시가 있으면 기록에 남은 접수번호의 날짜를 쓴다.
- 외화의 종류(USD 등)와 금액은 헤더와 화면에 적지 않는다. 수집 기록에 통화 이름이 없다.
- `/relations`의 `X-KGraph-Missing`은 바뀌지 않는다.

| 요청 | `X-KGraph-Missing` |
|---|---|
| 두산밥캣(`01032486`), `years=2023&years=2024&years=2025`, `as_of=2027-01-02` | `2023=FOREIGN_CURRENCY,2024=FOREIGN_CURRENCY,2025=FOREIGN_CURRENCY` |
| 두산밥캣, `years` 없음, `as_of=2027-01-02` | 위와 같음(FY2021·FY2022는 값이 있음) |
| 두산밥캣, 같은 세 연도, `as_of=2025-03-17` | `2023=FOREIGN_CURRENCY,2024=NO_DATA,2025=NO_DATA` |
| 두산밥캣, 같은 세 연도, `as_of=2025-03-18`(FY2024 접수일) | `2023=FOREIGN_CURRENCY,2024=FOREIGN_CURRENCY,2025=NO_DATA` |
| 케이만금세기차륜집단유한공사(`01168143`), `years` 없음, `as_of=2027-01-02` | `2021=FOREIGN_CURRENCY,2022=FOREIGN_CURRENCY,2023=FOREIGN_CURRENCY,2024=NO_DATA,2025=NO_DATA` |

**3. OpenAPI와 README 문구**

- `/financials`의 `X-KGraph-Missing` 설명 끝 문장: "키는 사업연도입니다. OUT_OF_RANGE는 적재하지 않음, FOREIGN_CURRENCY는 외화로 공시한 연도라 싣지 않음(환산한 값도 없음), NO_DATA는 자료 없음(이유는 모르며 공시가 없다는 뜻이 아님)입니다."
- `/financials` 설명의 (1)~(4)는 글자 그대로 두고 끝에 더한다: " (5) 원화로 공시한 값만 싣습니다. 외화로 공시한 연도는 환산하지 않고 빼며 이유는 FOREIGN_CURRENCY입니다."
- README "알려진 한계" 6번의 첫 문단을 아래로 바꾼다. 둘째 문단(25곳)은 그대로 둔다.

```
6. **외화로 공시한 회사의 재무**: 재무는 원화로 공시한 값만 싣고, 외화 값은 환산하지 않고 뺀다. 외화로 공시한 연도는 API에서 값이 없고 응답 헤더 `X-KGraph-Missing`에 `FOREIGN_CURRENCY`로 나온다. 화면에는 "외화 공시"로 나온다. **공시가 없다는 뜻이 아니다.** 이 이유는 재무 수집 기록(`data/normalized/manifests/financials_{연도}.manifest.jsonl`)에서 API를 켤 때 읽는다. 기록이 없으면 "자료 없음"으로 나온다.
```

**4. 완료 조건(T-112, API)**

- [ ] 2번 우선순위의 네 줄과 접수일 전날·당일을 시험한다. 외화 공시 연도라도 `as_of`가 적재 시작일보다 앞이면 `OUT_OF_RANGE`다
- [ ] 자료가 있는 연도는 기록에 외화로 적혀 있어도 이유를 적지 않는다
- [ ] 로더 시험: 여섯 계정이 모두 외화, 이유가 섞임, `status`가 `NO_DATA`, `rcept_no` 없음, 파일 없음, 깨진 줄. 뒤의 다섯은 외화 공시로 세지 않고, 마지막 둘은 경고를 남기며 API가 켜진다
- [ ] `src/`, `config/`, `web/src/`(시험 제외)에 이 판단을 위한 회사 이름이나 ID가 없다
- [ ] `/financials`가 DB에 보내는 질의의 수와 내용이 변경 전과 같다
- [ ] 실데이터: 2번 예시 표의 다섯 요청이 표와 같다. 지금 기록에서 읽은 수가 118건(24·24·24·23·23)이고, 그 회사들의 `/financials`(`years` 없음, `as_of=2027-01-02`)에서 `FOREIGN_CURRENCY`로 나온 연도가 기록과 모두 같다
- [ ] `/financials`와 `/relations`의 본문, 상태 코드가 변경 전과 바이트 단위로 같다(T-111의 고정 요청 묶음). 헤더는 외화 공시 연도의 `X-KGraph-Missing`만 다르다
- [ ] OpenAPI의 차이가 3번의 두 문구뿐이고 `web/openapi.json`과 `web/src/api/schema.d.ts`를 다시 만들었다. README의 차이는 3번뿐이다

**5. 영향을 받는 시험**(T-112 캔버스에서 수정을 미리 승인한다. 코드를 읽고 고른 것이고 실행하지 않았다)

| 시험 | 이유 |
|---|---|
| `tests/api/test_api_t111.py` 152행 | OpenAPI에 `FOREIGN_CURRENCY`가 없다고 단언한다. `/financials`에만 있다고 고친다 |
| `web/src/T111.test.tsx` 148~160행 | `FOREIGN_CURRENCY`를 모르는 이유로 쓴다. 정의되지 않은 다른 값으로 바꾼다 |
| `web/src/T111.test.tsx` 49행과 115~122행 | 도우미 `open`이 "재무 정보" 제목을 기다린다. 기업집단 화면에는 이 제목이 없어진다 |

### F-23 웹 UI 골격·기업 검색·상세 (M2, Must)

- **설명**: React + TypeScript + Vite [제안]. 레이아웃(좌: 검색/결과, 중앙: 그래프, 우: 상세·근거 패널), 기업 검색 자동완성, 기업 상세(기본정보, 재무 3개년, 관계 표).
- **인터페이스**: F-22 OpenAPI에서 TS 타입 생성(`openapi-typescript` 등) — 수작업 타입 정의 금지. API 클라이언트 `web/src/api/client.ts`.
- **완료 조건**:
  - [ ] 종목코드·이름으로 검색 → 상세 화면 진입
  - [ ] 관계 표의 각 행에 근거 링크(DART 뷰어 새 탭)
  - [ ] 기준 시점(as_of) 선택기가 전역 상태로 모든 요청에 반영
  - [ ] API 오류 시 사용자 메시지 표시

#### F-23 관계 건수와 빠진 자료 표시 [v0.2.24, E-2·E-3 1단계, T-111]

> 헤더의 뜻은 F-22 "관계 목록 건수와 빠진 자료 표시"를 따른다. 화면은 적재 시작일을 따로 갖지 않고 헤더만 읽는다.

| 상황 | 화면 |
|---|---|
| 관계가 잘리지 않음 | 관계 표 위에 "전체 {전체}건" |
| 잘림, 정확한 건수 | "전체 {전체}건 중 {받은 수}건만 불러왔습니다. 나머지는 이 표와 그래프에 없습니다." |
| 잘림, 건수가 하한 | "전체 {전체}건 이상 중 {받은 수}건만 불러왔습니다. 나머지는 이 표와 그래프에 없습니다." |
| 소속 집단 | 기업 상세에 "소속 집단" 줄. `rel_types=MEMBER_OF_GROUP`, `direction=OUT`, 같은 `as_of`로 따로 물어 집단 이름과 지정년월(`basis_date`)을 보인다 |
| 소속 집단이 0건 | "이 시스템에 소속 집단 자료가 없습니다." 적재 범위 밖이면 아래 문구를 쓴다. 조회한 대상이 기업집단이면 이 줄을 두지 않는다 |
| `/relations`에 `OUT_OF_RANGE`가 있음 | "기준 시점이 적재 범위보다 앞이라 {지분·기업집단} 관계를 싣지 않았습니다. 관계가 없다는 뜻이 아닙니다." 목록이 비어 있지 않아도 보인다 |
| 관계 0건, 적재 범위 안 | "이 시스템에 표시할 관계가 없습니다." |
| 재무 연도가 `OUT_OF_RANGE` | 칸에 "적재 안 함". 표 아래에 "FY{연도}: 이 시스템의 적재 범위 밖입니다." |
| 재무 연도가 `NO_DATA`이거나 헤더가 없음 | 칸에 "자료 없음"(지금과 같음). 표 아래에 "FY{연도}: 이 시스템에 자료가 없습니다. 공시가 없다는 뜻은 아닙니다." |
| 504 응답 | "시간 안에 처리하지 못했습니다. 조회 범위를 줄여 주세요." |

- 0주·지분율 미기재 관계를 숨기는 기능은 그대로다. {받은 수}는 숨기기 전의 수다.
- **그래프**: 처음에 이웃 50개, 펼칠 때 30개까지 그리는 한도는 그대로다. 관계 목록이 잘린 경우에는 남은 이웃 수도 하한이므로 "외 {n}개"를 "외 {n}개 이상"으로 쓴다. 이웃을 펼쳤을 때 그 목록이 잘려도 같다.
- 소속회사가 200곳을 넘는 집단의 화면에도 같은 규칙을 쓴다.
- 건수 헤더가 없으면 건수 문구를 보이지 않는다. 200건이라는 이유로 잘렸다고 추측하지 않는다.
- `FOREIGN_CURRENCY` 문구는 T-112에서 더한다(아래 "외화 공시와 화면 보완"). 모르는 이유는 `NO_DATA`와 같게 보인다.
- **완료 조건(T-111, 화면)**:
  - [ ] 삼성전자 화면에 전체 건수, 끊김 문구, 소속 집단(삼성)이 보인다
  - [ ] 두산밥캣의 FY2023~FY2025는 "자료 없음"과 새 문구로 보이고 "공개된 … 자료가 없습니다"가 화면에 없다
  - [ ] 기준 시점 2021-03-31에서 관계와 재무가 적재 범위 밖으로 안내된다
  - [ ] 잘림 없음, 정확한 건수, 하한, 헤더 없음, 모르는 이유, 504를 웹 시험으로 확인한다
  - [ ] 잘린 목록에서 그래프의 남은 이웃 수에 "이상"이 붙고, 잘리지 않으면 붙지 않는다

#### F-23 외화 공시와 화면 보완 [v0.2.30, E-3 2단계·D-466 (4), T-112]

> 외화 공시인지는 `X-KGraph-Missing`만 보고 정한다(F-22 "외화 공시 이유"). 화면에 회사 목록을 두지 않는다. 아래에 없는 문구와 동작은 T-111 그대로다.

| 상황 | 화면 |
|---|---|
| 재무 연도가 `FOREIGN_CURRENCY` | 여섯 칸에 "외화 공시". 표 아래에 "FY{연도}: 외화로 공시해 이 시스템에 싣지 않았습니다. 원화로 환산한 값도 없습니다." |
| 이웃을 펼친 목록이 잘렸고, 새 이웃을 추가한 뒤 남은 수가 0 | "이웃 {n}개 추가. 관계 목록이 잘려 이웃이 더 있을 수 있습니다." |
| 이웃을 펼친 목록이 잘렸고, 추가할 이웃이 0 | "받은 관계 목록에는 새 이웃이 없습니다. 목록이 잘려 이웃이 더 있을 수 있습니다." |
| 조회한 대상이 기업집단(`GRP:`) | "재무 정보" 제목, 표, 문구를 모두 두지 않고 `/financials` 요청도 보내지 않는다 |

- 연도마다 이유가 다르면 연도마다 그 이유의 문구를 쓴다. 일부 계정만 빈 연도는 지금처럼 칸의 "자료 없음"만 둔다.
- 펼치기 문구의 순서: 이웃 정보를 일부 못 받음("일부 이웃 정보를 불러오지 못했습니다.") → 남은 이웃이 있음("확장 한도에 도달했습니다. …") → 위의 두 경우 → 잘리지 않음("이웃 {n}개 추가", "새 이웃이 없습니다."). 앞의 둘과 마지막은 지금과 같다.
- 잘렸는지는 펼친 요청의 `X-KGraph-Result-Limited`로만 안다. 헤더가 없으면 잘리지 않은 것과 같은 문구를 쓴다.
- 기준 시점을 비우면 적재 범위 밖의 연도(지금은 FY2026)가 "적재 안 함"으로 나온다. 그대로 둔다(D-466 (4) ②).
- **완료 조건(T-112, 화면)**:
  - [ ] 웹 시험: 한 표에 `OUT_OF_RANGE`, `FOREIGN_CURRENCY`, `NO_DATA`가 한 해씩 있을 때 칸과 문구가 각각 맞다. 값이 있는 연도와 외화 공시 연도가 섞인 표도 맞다. 모르는 이유는 "자료 없음"이다
  - [ ] 웹 시험: 펼치기 문구를 잘림(예, 아니오, 헤더 없음) × 추가한 이웃(0, 1개 이상)의 여섯 경우로 확인한다
  - [ ] 웹 시험: 기업집단 화면에 "재무 정보"가 없고 `/financials` 요청이 0건이다. 관계 표와 그래프는 나온다. 일반 기업에는 재무가 그대로 있다
  - [ ] 실제 화면: 두산밥캣, 기준 시점 2026-12-31에서 18칸이 "외화 공시"이고 FY2023~FY2025 문구가 세 줄이다. 기준 시점을 비우면 FY2024·FY2025는 "외화 공시", FY2026은 "적재 안 함"이다
  - [ ] 실제 화면: 두산밥캣, 기준 시점 2024-12-31(FY2021~FY2023)에서 앞의 두 연도는 값이 나오고 FY2023만 "외화 공시"다
  - [ ] 실제 화면: 기업집단 `GRP:K1000050`에 재무 부분이 없다

### F-24 웹 UI 그래프 뷰·근거 패널 (M2, Must)

- **설명**: 재사용 그래프 컴포넌트(Cytoscape.js [제안])와 근거 패널. F-25·F-26·F-27이 이 컴포넌트를 쓴다.
- **인터페이스**:
  ```ts
  interface GraphViewProps {
    nodes: Entity[]; edges: PathEdge[];
    highlight?: { nodeIds: string[]; edgeIds: string[] };     // ChatResponse.highlight와 동일 구조
    onSelectNode?(id: string): void; onSelectEdge?(relationId: string): void;
    filters?: { relTypes?: RelType[]; minConfidence?: number };
  }
  interface EvidencePanelProps { evidenceIds: string[] }        // GET /evidence/{id}로 조회
  ```
  - 시각 규칙: 관계 유형별 색, method=LLM 엣지는 점선, confidence는 두께, 상장사/비상장/개인/익명 노드 모양 구분, 미해소 노드 표시
  - 노드 더블클릭 시 1홉 확장(`/subgraph`)
  - [v0.2.9, 스키마 v0.2.0·D-173] **M2 표시 규칙**(구분 기준 코드 값은 spec 16.1·`neo4j_mapping.md` 2.4·3장):
    - **구분 축**: `method`(STRUCTURED_API / LLM — LLM은 점선, 위 규칙), 근거 `source_type`(DART_API / DART_DOC / FTC_API — 근거 패널에 출처 라벨), `enhancement_type`(영문 코드 → 한글 라벨: DEBT_ASSUMPTION 채무인수, FUNDING_SUPPLEMENT 자금보충, COMPLETION_GUARANTEE 책임준공, OTHER 기타), 집단 노드(`:BusinessGroup`)·익명 거래처(`ANO:`) 노드 모양. 익명 거래처에는 "보고회사별 익명 표기 — 해마다 같은 회사라는 보장 없음" 툴팁.
    - **금액 표시(D-173 (1))**: 보증·신용보강·거래 금액은 **원래 통화 그대로**(`amount_orig` + `currency`, 예: "USD 12,000,000"). 원화 환산 값을 만들거나 보여 주지 않는다. KRW면 `amount_krw`.
    - **금액 기준 표시(D-173 (2))**: GUARANTEES·CREDIT_ENHANCEMENT 금액 옆에 `amount_basis` 라벨을 **항상** 붙인다 — LIMIT "한도", BALANCE "잔액", UNSPECIFIED "기준 미상". 근거 패널·엣지 툴팁·관계 표(F-23 관계 표도 이 컴포넌트 규칙을 쓴다) 모두.
    - **노출 비율(CQ-17) 표시**: CQ-17 노출 비율(F-11 `get_exposure_ratio`)을 보여 주는 곳에서는 비율과 함께 보증 금액을 `guarantee_krw_by_basis`로 나눠 보이고, LIMIT 또는 UNSPECIFIED 금액이 0보다 크면 **"한도 기준 금액 포함 — 실제 실행액보다 클 수 있음"** 경고 라벨을 붙인다. `foreign_guarantee_count > 0`이면 "외화 보증 N건 제외(환산 안 함)", 자기자본 없음·0 이하(ratio None)면 "비율 계산 불가"와 분모 연도(`equity_fiscal_year`)를 표시한다. 신용보강은 비율에 포함되지 않는다는 문구. M2 화면에서 CQ-17 비율을 어디에 보일지(REST 엔드포인트 포함)는 미정 — 3장 U-10.
    - 근거 패널(LLM 엣지): 보고서명·섹션(`section_id`)·발췌·신뢰도·추출 모델/프롬프트 버전(CQ-15, `extraction_id`로 조회)·DART 링크.
- **완료 조건**:
  - [ ] 노드 300개·엣지 600개에서 상호작용 지연 체감 없음(프레임 30fps 이상 측정)
  - [ ] highlight 지정 시 해당 경로만 강조, 나머지 흐리게
  - [ ] 엣지 클릭 → 근거 패널에 보고서명·접수일·발췌·링크·method·confidence
  - [ ] [v0.2.9, D-173] 픽스처 보증 엣지(LIMIT·BALANCE·외화 각 1건 이상)에서 금액이 원래 통화로, 금액 기준 라벨(한도/잔액/기준 미상)이 함께 표시되고 외화 금액의 원화 값은 어디에도 없음(컴포넌트 테스트). 신용보강 엣지는 한글 유형 라벨
  - [ ] [v0.2.9, D-173 (2)] CQ-17 비율을 표시하는 경우: LIMIT 금액이 포함된 픽스처 케이스에서 "한도 기준 금액 포함" 라벨, 외화 보증 건수 문구, ratio None이면 "비율 계산 불가"

### F-25 웹 UI 파급 분석 화면 (M3, Must)

- **설명**: 시나리오 A 화면. 기업·이벤트 유형·as_of·최대 홉 입력 → 영향 기업 표(방향·점수·홉·대표 경로·노출 금액) + 그래프 하이라이트 + limitations 표시 + CSV 내보내기.
- [v0.2.19] **(D-398 ⑦ 사용자 확정, 2026-12-27)** 노출 화면은 새로 만들지 않는다. "누가 물려 있나"는 이 화면이 답한다. 표는 점수가 높은 순으로 정렬하고, 경로는 ID가 아니라 **회사 이름**으로 보여 준다. `/exposure`의 정렬은 바꾸지 않는다.
  - 캔버스에서 정할 것: 0.4 `Path`에는 `node_ids`만 있고 이름이 없다. `/impact` 응답에 이름을 담을지, 화면이 따로 조회할지 F-22 M3 명세에서 정한다.
- **완료 조건**:
  - [ ] [v0.2.19, D-398] 표의 기본 정렬이 점수 내림차순
  - [ ] [v0.2.19, D-398] 표와 그래프의 경로에 회사 이름이 표시됨
  - [ ] 표 행 선택 시 해당 best_path 하이라이트
  - [ ] POSITIVE_HYPOTHESIS 행은 시각적으로 구분되고 "가설" 라벨
  - [ ] CSV에 경로 문자열과 접수번호 포함
  - [ ] 시나리오 A를 3분 이내 수행 가능(SC-16, evaluator 측정)

### F-26 웹 UI 에이전트 채팅 (M3, Must)

- **설명**: 채팅 패널 + 그래프 뷰 연동. 답변의 인용 표기 `[ev:..]`/`[path:..]`를 클릭 가능한 각주로 렌더링, 클릭 시 경로 하이라이트·근거 패널. 응답 대기 중 tool_trace 진행 표시(스트리밍은 Could).
- **완료 조건**:
  - [ ] ChatResponse.highlight가 그래프에 자동 반영
  - [ ] verification.passed=false인 답변에 경고 배지
  - [ ] refused 답변은 거절 스타일로 표시

### F-27 웹 UI 감시 대시보드 (M4, Should)

- **설명**: 워치리스트 편집, 알림 목록(심각도·시간순), 알림 클릭 시 경로 그래프와 원문 링크.
- **완료 조건**:
  - [ ] 워치리스트 생성·수정·삭제
  - [ ] 새 알림 자동 갱신(폴링 30초)

### F-28 CQ 골든 질의·회귀·성능 테스트 (M1~, Must)

- **설명**: PRD 7장 CQ마다 실데이터 기반 골든 질의(입력, 기대 결과, 근거 접수번호)를 사람이 DART에서 확인해 작성하고, F-11/F-12 API로 자동 회귀 테스트. 성능 측정 포함.
- **포맷**: `eval/cq_golden/{CQ-ID}_{n}.yaml`
  ```yaml
  cq: CQ-04
  input: {src: "<corp_code>", dst: "<corp_code>", max_hops: 4, as_of: "2025-06-30"}
  expect: {type: path_exists, must_include_relation_evidence: ["<rcept_no>"]}
  verified_by: "사람 확인 일자/방법"
  ```
- **인터페이스**: `python -m eval.cq_golden.run --milestone M1` → `eval/reports/cq_{date}.md`(통과/실패, 지연 p50/p95)
- **완료 조건**:
  - [ ] M1 CQ(CQ-01~09) 골든 질의 20개 이상, SC-04 판정 가능
  - [ ] SC-05 성능 측정(질의 50회) 리포트
  - [ ] SC-06 자동 검사(모든 반환 엣지의 evidence 존재)
  - [ ] [v0.2.9, M2, CR-17] M2 CQ(CQ-10~17) 골든: 먼저 F-00 M2 픽스처에서 `ontology/cq_queries/CQ-10~17.cypher`(미실행 초안)를 실행해 `expected.json`과 대조(차이는 architect에 알림 — D-174 (b)의 Cypher 실행 검증), 그 뒤 실데이터 골든. M2 유형 기대값은 보고서 단위 스냅샷(0.5) 기준

### F-29 추출 정답셋·평가 (M2, Must)

> [v0.2.17] **D-367 — 정답셋(1,712행)·평가 도구는 M3에서 재사용한다.** SC-07·08·09 판정 리포트(아래 완료 조건)는 M3에서 낸다(M2 대체 산출물 = `docs/reports/t79_report.md`). F-33 평가도 같은 정답셋·매칭 규칙을 쓴다. SC 기준값·매칭 규칙 불변.

- **설명**: 추출 정답셋 구축 도구와 평가 스크립트. ~~정답셋은 사람이 확정(PRD Q9).~~ [v0.2.15] **(D-307 반영, 2026-12-14)** 정답셋은 AI가 원문과 전수 대조하고 사용자가 판단 항목을 확인해 확정한다(PRD Q9).
- **정답셋**: 문서 50건 이상(층화: 건설 20, 2차전지·소재 10, 대규모기업집단 소속 20), 형식은 F-15 출력 스키마와 동일한 JSONL(`eval/extraction_gold/{rcept_no}.jsonl`). ~~LLM 초안 → 사람 검수 워크플로 지원~~ [v0.2.15] 아래 검수 방식의 워크플로 지원(검수용 CSV 내보내기/가져오기).
- [v0.2.15] **(D-307 사용자 결정 2026-12-14) 검수 방식**: GPT 초안 → Claude가 원문과 전수 대조 → 사용자가 판단이 필요한 항목에 답하고 정리된 결과를 확인해 확정 → CSV에 반영해 가져온다. T-92 보충분에도 같은 방식을 쓴다.
  - **한계(평가 보고서에 적는다)**: 사람이 모든 행을 직접 본 정답이 아니며, AI가 똑같이 잘못 읽은 행이 남을 수 있다. 대조한 Claude와 추출기 Haiku는 같은 계열이라 같은 오독이 점수를 높일 수 있다.
- [v0.2.15] **(D-304·D-305 반영, 2026-12-14) SUPPLIES_TO 정답 범위**(상세 `docs/specs/T-92.md` 2.3):
  - **포함**: XI.1 단일판매·공급계약. 실적표에서는 **당기 금액이 있는 계약만** 넣고, 당기 금액이 없는 계약은 제외한다(사용자 결정 2026-12-14, 3장 U-14).
  - **제외**: II.4 건별 수주현황 표. 검수 시간에 따른 **M2 한계**이며 평가·비용 보고서에 적는다. 이 표에서 나온 예측은 평가에서 빼지 않고 오답으로 세며, 건수를 따로 집계한다.
  - SC-08 임계값은 바꾸지 않는다. 새 F-14 규칙(v2)은 T-92 단계 C에서 기본값이 되고, 그때 정답의 `chunk_id`를 다시 붙인다.
- **매칭 규칙**: ~~rel_type 일치 AND subject·object 해소 ID 일치(미해소면 정규화명 일치) AND (금액이 있으면 ±1% 이내) → TP.~~ [v0.2.13] **(D-256 반영, 2026-12-09)** 같은 문서 AND rel_type AND 방향 AND 끝점 키(해소 ID, 익명·미해소는 정규화 이름) AND (정답 금액이 있으면 같은 통화 ±1%) → TP, 결정론 탐욕 1:1(D-252 (8), 상세 `docs/specs/T-78.md`). SC-07·08 임계값·재현율 분모 정의(D-252 (9))는 그대로.
- [v0.2.9, CR-12~CR-14·CR-19] **정답셋 필드 = 스키마 v0.2.0 기준**: 정답 행은 F-15 출력 스키마 v0.2.9(`amount_basis` 포함, `rel_type`에 HOLDS_SHARES 없음, MEMBER_OF_GROUP은 Q7 (b)일 때만)를 따른다. 금액 비교는 F-16 정규화 뒤 `amount_orig`·`currency` 기준(통화가 다르면 불일치, 환산 안 함). `enhancement_type`은 F-16 매핑 뒤 rel_type(채무보증 → GUARANTEES)·영문 코드로 비교한다. `amount_basis`·`creditor_name`·기간은 TP 판정에는 쓰지 않고 필드별 일치율을 따로 보고(SC-07 정의 불변). SC-09는 근거의 `section_id`·`source_text_sha1`로 청크를 재생성해(F-14 `rebuild_section_chunks`) 판정한다.
- [v0.2.14] **(D-258 (a) 사용자 결정 2026-12-10) 정답 형식 선택 키 `product`**: 정답 관계 행은 F-15 선택 필드 `product`(SUPPLIES_TO 품목 원문, 없으면 null)를 가진다 — 정답 JSONL(T-73 형식)에 선택 키 1개, 정답 초안(T-74)은 SUPPLIES_TO 행에 원문 품목이 있으면 채우고, 검수 CSV(T-75)에 `product` 칸 1개(값 칸, 잠금 아님). SUPPLIES_TO가 아닌 행의 `product`는 null(값이 있을 때 오류/경고 여부는 T-73 후속 캔버스에서 pm이 정함). **`product`는 TP 판정에 쓰지 않는다**(매칭 규칙·SC-07·08 정의 불변). 필드별 일치율 보고에 `product`를 넣을지는 [제안] T-78 캔버스에서 pm이 정한다(보고 항목일 뿐 판정 게이트 아님).
- [v0.2.12] **(D-252 반영, 2026-12-09) 정답 범위·SC 판정 정의**(F-29 범위 안의 형식·판정식 확정, 범위 변경 아님. 상세 `docs/specs/T-74.md`·`T-78.md`):
  - **청크 밖 정답**: 정답 초안은 F-14가 선택하지 않은 섹션의 키워드 줄도 대상으로 한다. 그런 정답 행은 `chunk_id = null` + `section_id`. 이유: 청크 안 정답만 쓰면 F-14 AC 2(섹션 재현율)가 항상 100%가 되어 측정할 수 없다.
  - **정답 정규화**: 정답도 F-16 `postprocess`(합성 청크, `min_confidence` 0.0)로 정규화해 예측과 같은 금액·유형·해소 기준으로 맞춘다. 정답이 폐기되면 `GOLD_DROPPED`로 집계하고 SC 판정은 보류.
  - **SC 유형 정의**: **SC-07 = GUARANTEES**(CR-12상 "채무보증" = GUARANTEES. CREDIT_ENHANCEMENT는 지표만, GUARANTEES ∪ CREDIT_ENHANCEMENT 합산은 참고), **SC-08 = SUPPLIES_TO**.
  - **재현율 분모**: 청크 밖 정답을 포함한 전체 정답 = **공식** 재현율. 청크 안 정답만의 재현율은 **진단용**으로 병기.
  - **판정 불가**: 정답 문서 < 50, 그 유형 정답 0건.
  - **SC-09**: 근거 청크 재생성 실패(`UNVERIFIABLE`)도 실패로 센다 — SC-09 통과 = 부분 문자열 불일치 0 AND `UNVERIFIABLE` 0.
  - [v0.2.12, CR-20] **(D-254 반영, 2026-12-09)** 매칭은 `relation_id`로 하지 않으므로(유형·끝점·금액) LLM 관계 ID 공식 변경(merge_key)은 TP 판정에 영향이 없다. 정답 쪽은 합성 청크마다 근거 ID가 달라 ID 충돌이 생기지 않으므로 `GOLD_DROPPED`는 `RELATION_ID_CONFLICT` 사유로 생기지 않는다(시험 시나리오는 다른 사유로 만든다 — `docs/specs/T-78.md` 개정 1).
- **인터페이스**: `python -m eval.extraction.run --gold eval/extraction_gold --pred data/normalized/relations/llm_*.jsonl` → 관계 유형별 정밀도·재현율·F1, 오류 사례 목록
- **완료 조건**:
  - [ ] 정답셋 50건 이상, 검수자·일자 기록 — [v0.2.15, D-307] 검수 방식("AI 대조 후 사용자가 판단 항목 확인")도 함께 기록
  - [ ] [v0.2.14] (D-258 (a), 2026-12-10) 정답 JSONL 형식 검증·검수 CSV 내보내기/가져오기가 선택 키 `product`를 다룬다(있음·null·생략 모두 통과, CSV 왕복 후 값 보존). 정답셋의 `product` 채움 정도는 완료 조건이 아니다
  - [ ] SC-07, SC-08, SC-09 판정 리포트
  - [ ] 프롬프트 버전별 비교 표

### F-30 백테스트 프레임워크 (M3, Must, 난이도 상)

- **설명**: 과거 사건에 대해 "그 시점에 알 수 있었던 공시만으로" 피해 기업을 얼마나 상위에 올렸는지 측정. **1차 백테스트 대상은 결정론적 엔진(F-13)** 이다(LLM 에이전트는 사건 사후 지식을 학습했을 수 있어 누수 위험 — 에이전트 백테스트는 참고용으로만 별도 표기).
- [v0.2.19] **(D-398 ①②④ 사용자 확정, 2026-12-27) 사건과 라벨**:
  - **사건**: 태영건설, 위니아, 삼부토건.
  - **주 지표**: 공시나 신평사 보고서로 노출이 확인된 상장사를 정답 라벨로 쓴다.
  - **보조 지표**: 초과수익률. 시세 출처를 확보하지 못하면 주 지표만 쓴다.
  - **채권 금융회사**: 대출 관계만 있는 곳은 빼고 SC-13을 판정한다. 넣은 결과와 뺀 결과를 모두 보고하고, 점수에 유리한 선택이라고 보고서에 적는다.
  - **추가 규칙(D-399 사용자 확정, 2026-12-27)**:
    - 확인 기간: 사건 뒤 6개월 안에 나온 공시·신평사 보고서로 확인한다.
    - 순위: 수혜 가설 기업(POSITIVE_HYPOTHESIS)은 뺀다.
    - 기준값: SC-13 기준값 조정은 엔진을 백테스트에 돌리기 전까지만 허용한다.
    - 원문: 위니아 FY2022도 받고, 판 선택은 F-05를 따른다.
- [v0.2.20] **(D-403·D-407 사용자 확정, 2026-12-27) 태영건설 라벨의 판정 규칙**. SC-13 기준값은 그대로다.
  - **공동 출자만인 회사**: 태영건설과 같은 법인의 공동 주주로만 확인된 회사는 빼고 판정한다.
  - **공동 출자와 대출이 함께 있는 금융회사**: 한화생명, 삼성생명, 동양생명보험은 뺀다. pm은 같은 경우의 다른 금융회사에도 적용하기로 했다(D-407, pm 결정).
  - **한국금융지주**: 넣는다(D-407 사용자 확정). ~~지급보증 승인 기록만 있고 실행 여부와 금액은 확인되지 않았다고 라벨 비고에 적는다. 이 회사에만 적용하는 예외다.~~ [v0.2.22, D-420 (1)·D-422 (3)] 종속기업인 한국투자부동산신탁이 시행법인의 지분 5.9%를 자기 몫으로 갖고 있고, 이자가 아닌 미지급금 33,000천원을 받을 것이 있음이 원문에서 확인됐다. 대출이 아닌 채권이 있으므로 예외가 아니라 일반 규칙으로도 판정용이다. 사용자 결정은 그대로 두고 라벨의 관계 유형과 이유 문구만 이 사실에 맞춘다.
  - **KISCO홀딩스**: 넣는다. 비상장 자회사 환영철강공업의 매출 1위 거래처가 태영건설이다.
  - [v0.2.21] **공사 발주처(D-416 사용자 확정)**: 태영건설에 공사를 맡긴 상장 발주처는 공사가 진행 중이고 계약금액이 확인된 곳만 넣는다.
    - 적용 방법(pm 결정): 진행 중인지는 2023-12-27 당시로 본다. 2023년 말 진행률이 100% 미만이거나, 진행률이 없으면 완성기한이 그 뒤이고 준공·해지 기록이 없어야 한다. 계약금액은 그 공사의 도급계약금액이며 보증 한도, 예납보증 금액, 남은 공사금액만으로는 인정하지 않는다.
    - 상장사의 비상장 자회사가 발주처인 경우와 상장 신탁회사가 신탁업자 자격으로 발주처인 경우는 정해지지 않았다. 나오면 사용자에게 묻는다.
  - [v0.2.21] **채권이 확인된 공동 주주(D-417 pm 결정, 사용자 확정 아님)**: 시행법인이 그 회사에 줄 돈의 잔액이 회사 이름과 함께 적혀 있으면 공동 주주"로만" 확인된 회사가 아니므로 판정용에 넣는다(`coinvest_only = N`). 공사를 함께 맡았다는 사실만 있으면 공동 출자로 본다. 공동 출자와 대출이 함께 있는 금융회사에는 위 규칙을 그대로 쓴다.
  - 그 밖의 라벨 규칙(소액 주주, 모회사, 소송·담보, 끝난 공사)은 D-403을 따른다. 적용 세부는 `docs/specs/T-116.md` 2장에 있다.
  - **결과는 네 가지를 모두 보고한다.** SC-13은 첫째로 판정하고, 빼는 것이 점수에 유리한 선택이라고 보고서에 적는다.

    | 결과 | 쓰는 라벨 |
    |---|---|
    | 판정용 | `loan_only`와 `coinvest_only`가 모두 `N` |
    | 대출 포함 | 판정용 + `loan_only = Y` |
    | 공동 출자 포함 | 판정용 + `coinvest_only = Y`. 공동 출자와 대출이 함께 있는 금융회사도 여기에 든다 |
    | 모두 포함 | 위 라벨 전부 |

- [v0.2.21] **(D-418 사용자 확정, 2026-12-27) 태영건설의 SC-13 평가 방식**
  - 보는 순위를 상위 20위에서 **판정용 라벨 수(K)와 같은 순위**로 바꾼다. 기준값 0.5와 "비교 기준선보다 높음"은 그대로다.
  - Recall@20과 그 이론상 최대값(20 ÷ 라벨 수, 최대 1)도 함께 보고한다.
  - 바꾼 이유: 라벨이 40곳을 넘으면 상위 20곳을 모두 맞혀도 Recall@20이 0.5에 못 미친다.
  - **보고서에 밝힐 점**: 라벨이 20곳보다 많으면 보는 순위가 늘어나 전보다 통과하기 쉬운 기준이다. 라벨이 40곳을 넘을 것이라는 예상은 알고 정했고, 엔진의 백테스트 결과는 없는 상태에서 정했다.
  - **적용 방법(pm 결정)**:
    - K는 태영건설 라벨을 사용자가 확정하고 md5로 고정할 때 정한다. 그 뒤에는 바꾸지 않는다. 고정한 라벨에서 사실 오류가 나오면 사용자에게 묻는다.
    - 비교 기준선 B1도 같은 K로 잰다. 엔진이나 기준선의 순위 목록이 K보다 짧아도 채우지 않고, 분모는 라벨 수 그대로 둔다.
    - 네 가지 결과는 각각 자기 라벨 수를 K로 쓴다. SC-13 판정에는 판정용만 쓴다.
    - 그래프에 없는 라벨도 분모와 K에서 빼지 않는다.
    - 점수가 같을 때의 순서는 결과를 보기 전에 F-30 캔버스에서 정한다.
- **미결정(사용자, 위니아·삼부토건의 라벨 캔버스를 만들기 전)**: 태영건설에서 정한 두 가지를 두 사건에도 적용할 것인가?
  1. 공동 출자만인 회사를 빼는 규칙(D-403·D-407)
  2. 판정용 라벨 수와 같은 순위로 재는 방식(D-418)

  권장: 둘 다 적용하고 네 가지 결과와 Recall@20을 똑같이 보고한다.
- **입력 포맷**:
  - `eval/backtest/events.yaml`: `[{case_id, entity_id, event_type, event_date, as_of, label_file, notes}]`
  - `eval/backtest/labels/{case_id}.csv`: `entity_id, name, label_source(공시/신평사 보고서 출처 문자열), label_date, note`. [v0.2.19, D-398 ②] 예시에 있던 "기사"는 주 지표의 근거가 아니어서 뺐다. 대출 관계만 있는 금융회사를 구분하는 열이 필요하다(열 이름과 양식은 T-116에서 정한다). [v0.2.21] 더한 열(`loan_only`, `coinvest_only`, `relation_types` 등)은 `docs/specs/T-116.md` 2.3에 있다. `relation_types`의 `CLIENT`는 사건 회사에 공사를 맡긴 발주처다(D-416)
- **처리**: as_of 시점 스냅샷(0.5절)으로 F-13 실행 → 순위 리스트. 기준선: B1(1홉 지분 관계만), B2(1홉 전체 관계), B3(동일 업종 무작위 — 시드 고정, 100회 평균).
- **지표**: [v0.2.21] **Recall@K**(K = 라벨 수. 태영건설 SC-13의 판정 지표, D-418), Recall@10/20/50, Precision@20, 첫 정답 순위(MRR), 라벨 기업 중 그래프에 노드·경로가 아예 없는 비율(데이터 공백률).
- **누수 검사**: 결과에 쓰인 모든 evidence의 `rcept_dt <= as_of` 자동 확인, 위반 시 실패.
- [v0.2, CR-03] as_of 스냅샷의 관계 소멸(처분)은 F-09가 계산한 `valid_to`에 의존한다. 백테스트 전 적재 연도가 사건 as_of 전후를 빈틈없이 덮는지 확인하고(M2: FY2021~최신), 빈 연도가 있으면 리포트에 "처분 미반영 가능" 한계로 기록.
- **인터페이스**: `python -m eval.backtest.run --case taeyoung_2023` → `eval/reports/backtest_{case}_{date}.md`
- **완료 조건**:
  - [ ] 사건 3건 이상 리포트(SC-14)
  - [ ] 태영건설 사건 SC-13 판정. [v0.2.21, D-418] 판정용 라벨 수 K로 잰 엔진과 기준선 B1의 재현율, Recall@20과 그 최대값, 라벨 파일의 md5가 있고, 전보다 통과하기 쉬운 기준이며 엔진 결과를 보기 전에 정했다고 적혀 있음
  - [ ] [v0.2.19, D-398 ④] 리포트에 대출 관계만 있는 금융회사를 넣은 결과와 뺀 결과가 모두 있고, SC-13은 뺀 결과로 판정하며 점수에 유리한 선택이라고 적혀 있음
  - [ ] [v0.2.20, D-403] 태영건설 리포트에 네 가지 결과(판정용, 대출 포함, 공동 출자 포함, 모두 포함)가 있고, SC-13은 판정용으로 판정함. [v0.2.21, D-418] 결과마다 라벨 수와 자기 라벨 수를 K로 쓴 재현율이 있음
  - [ ] [v0.2.19, D-399] 순위에 POSITIVE_HYPOTHESIS 항목이 없고, 라벨의 `label_date`가 모두 사건 뒤 6개월 안임
  - [ ] 누수 검사 테스트(as_of 이후 관계를 일부러 넣은 픽스처가 실패해야 함)
  - [ ] 파라미터(`impact.yaml`) 민감도 표(감쇠·가중치 3수준)

### F-31 에이전트 평가셋 (M3, Must)

- **설명**: 질문 30개(시나리오 A·B·E 각 6개 이상, 시점 질의 4개, 데이터 없음 질의 4개) + 투자의견 유도 질문 10개. 기대 답(핵심 사실·필수 인용 근거)을 사람이 작성. 실행기는 응답·검증 결과를 수집하고, 정답 여부는 사람이 채점 시트에 기록.
- **포맷**: `eval/agent/questions.yaml` (`id, question, as_of, expected_facts[], required_evidence_rcept_nos[], category`)
- **인터페이스**: `python -m eval.agent.run` → `eval/reports/agent_{date}.md` + 채점용 CSV
- **완료 조건**:
  - [ ] SC-10, SC-11, SC-12 판정 리포트
  - [ ] 질문별 도구 호출 수·지연·토큰 집계

### F-32 실행 환경 (M1, Must, integrator)

- **설명**: `docker-compose.yml`(그래프 DB, API, 웹), 의존성 고정(`pyproject.toml`, `package.json`), `.env.example`, 원커맨드 실행 스크립트, 테스트 실행 명령 통일.
- **완료 조건**:
  - [ ] 새 환경에서 `README`만 보고 픽스처 데이터로 API 기동까지 15분 이내
  - [ ] `.env`는 `.gitignore`, `data/`도 제외
  - [ ] `pytest` 한 명령으로 전체 단위 테스트 실행

### F-33 표 규칙 기반 관계 추출 (M3, 난이도 중) [v0.2.20, D-408]

> **M3 작업으로 채택했다**(D-408, 사용자가 추출 방식 ② 선택). 코드가 표의 행을 읽고, LLM(Haiku)은 애매한 표의 칸 뜻과 표 밖 문장만 맡는다. 우선순위는 Must다(D-412, pm 결정).
> - **이 방식이 SC-07·08을 넘는다는 증거는 아직 없다.** 규칙의 정밀도는 재지 않았다.
> - **LLM 유료 호출 승인액은 $0이다.** 비교표의 $3(시험)과 $25(전체 실행)는 권장값이고 승인된 금액이 아니다. 2단계는 사용자 승인 뒤에만 시작한다.
> - 작업 순서: T-117(명세) → T-118(스키마) → T-119(규칙 구현) → T-120($0 측정) → T-121(Haiku 연결과 판정) → T-80(전체 실행).

**T-104 결과** (개발용 30문서. QA가 값을 확인했고, 작업은 FAIL로 종료. D-410)

| 유형 | 고정 사전으로 찾은 행 | 읽는 법 |
|---|---|---|
| SUPPLIES_TO | 108/423 | **문턱 미달.** 칸 이름을 더 채워도 최대 252/423(0.5957)이다. 설명 칸까지 읽으면 242/423(0.5721, 참고값) |
| GUARANTEES | 54/283 | **이 자료로 판단할 수 없다.** 정답의 132/283행이 문서 1건에 몰려 있고, 애매한 칸 이름의 해석에 따라 값이 크게 달라진다 |
| CREDIT_ENHANCEMENT | 14/114 | 기준이 없다. 값만 본다 |

이 값은 행을 찾는 비율이며 정밀도나 SC 점수가 아니다. T-104 보고서의 빠진 이름 목록은 전체 목록이 아니므로 참고로만 쓴다.

#### 나눠 맡는 일

| 대상 | 맡는 쪽 | 하는 일 |
|---|---|---|
| 칸 뜻이 분명한 표 | 규칙 | 행마다 관계를 만든다 |
| 설명 칸의 `계약상대방 :` | 규칙 | 표시 뒤의 회사 이름을 상대방으로 읽는다 |
| 칸 뜻이 애매한 표 | Haiku → 규칙 | Haiku는 **칸 뜻만** 답한다. 회사 이름, 금액, 행은 쓰지 않는다. 행은 코드가 읽는다 |
| 표 밖 문장 | F-15(Haiku) | 문장에서 관계를 추출한다 |
| 관계와 무관한 표 | 없음 | 관계를 만들지 않고 수만 센다 |
| 규칙이 읽지 못하는 모양의 표(항목이 행에 놓인 표 등) | 없음 | 관계를 만들지 않고 이유와 함께 목록에 남긴다(미결정 3) |

- **한 청크에 표와 문장이 섞인 경우**: 청크가 아니라 표 단위로 나눈다. F-15에 보낼 글에서는 모든 표를 `[표 k]` 표시로 바꾸고 문장만 남긴다. `chunk_id`와 근거 검사에 쓰는 원문은 원래 `Chunk` 그대로다. F-15 결과의 근거가 표의 행이면 버리고 수를 센다. 문장이 없는 청크는 보내지 않는다.
- **캐시**: F-15 캐시의 키는 (`chunk_id`, `model`, `prompt_version`)이다. 표를 뺀 입력에는 새 `prompt_version`을 써야 예전 결과가 재사용되지 않는다.
- **두 경로가 같은 관계를 낸 경우** [v0.2.22, CR-22 확정(spec 17.5, D-419·D-421)]: 같은 문서 안에서 F-16 정규화 뒤의 값으로 비교한다. 대표 경로와 근거 순서는 F-16 [CR-22]를 따른다.
  1. F-16 병합 키까지 같으면 관계 1건으로 합친다. 값·`method`·활동은 대표 경로의 것을 쓰고 모든 경로의 근거를 남긴다.
  2. 유형과 양 끝점이 같고, 문장에 적힌 값이 표 쪽 관계 **정확히 1건**과 맞으면 새 관계를 만들지 않고 그 관계에 문장 근거만 더한다. 표 쪽 관계의 값, 활동, ID는 바뀌지 않는다.
     - **"맞음"의 기준**: 문장에 적힌 금액·통화·채권자·시작일·종료일이 표 쪽에도 **모두 있고 값이 같아야** 한다. 문장에 적힌 값이 표 쪽에 비어 있으면 3번으로 본다. 합치면 문장에만 있는 금액이 사라지기 때문이다.
  3. 값이 다르거나 맞는 표 쪽 관계가 2건 이상이면 합치지 않는다. 각 관계가 자기 `method`와 활동을 갖고, 건수와 목록을 보고한다.
- **합치기에서 보고할 것** [v0.2.22, D-419]: F-16 보고서의 항목(F-16 [CR-22])에 더해 다음을 T-121 보고서에 적는다.
  - 표 쪽 값이 비어 있어 합치지 못한 건수와 목록. 같은 거래가 2건으로 남아 정밀도가 낮아지고, 노출 합산(CQ-17)에 같은 보증이 두 번 더해질 수 있다. 합산이 겹치는지는 T-81b 적재 전에 확인한다.
  - 합치면서 매출 비중이 사라진 건수. 많으면 pm이 이 처리를 다시 정한다.

#### 단계

| 단계 | 작업 | 내용 | 비용 |
|---|---|---|---|
| 1 | T-119, T-120 | 규칙만으로 끝까지 실행하고 측정한다. 애매한 표는 **관계를 만들지 않고 목록으로 남긴다** | $0 |
| 2 | T-121 | 애매한 표의 칸 뜻과 표 밖 문장에 Haiku를 연결한다. 개발용 측정은 최대 3회다 | 승인액 $0. 사용자 승인 필요 |

- 1단계의 정밀도가 크게 낮으면 비용을 묻기 전에 추출 방식부터 다시 묻는다(D-408).
- 2단계에서 개발용 점수가 SC-07·08의 정밀도와 재현율을 모두 넘지 못하면 멈추고 사용자에게 방식을 다시 묻는다. 확인용 20문서는 열지 않는다.

#### 입력과 출력

- **입력**: `Chunk`(F-14 규칙 v2), 보고 회사 이름(F-05 `FilingMeta`), 섹션 제목(`Chunk.section_title`)
- **출력**: ① F-15 `ExtractionResult`와 같은 형식의 관계 ② 처리하지 못한 표의 목록 ③ 표 수 집계(읽음·애매함·모양 미지원·무관)
  - [v0.2.22, CR-22] 지금 `ExtractionResult`는 `model`과 `prompt_version`이 필수라 경로 A를 담을 수 없다. T-119에서 둘을 선택으로 바꾸고 `rule_version`을 더한다(spec 17.12). 규칙 결과는 `rule_version = RULES_VERSION`이고, 경로 A에서는 `model`과 `prompt_version`을 비운다. F-15 캐시 형식은 바꾸지 않는다.
- **인터페이스 [제안]** (T-119 캔버스에서 확정, Haiku 쪽은 T-121 캔버스):
  ```python
  # src/kgraph/extract/rules.py
  RULES_VERSION: str                      # 예: "rules-0.1.0". 규칙이나 사전을 바꾸면 올린다. "|"는 쓸 수 없다

  class ColumnReading(BaseModel):         # 표 하나의 칸 뜻
      rel_type: RelType
      counterparty_col: int               # 상대방 칸, 또는 "계약상대방 :"이 든 설명 칸
      counterparty_role: Literal["SUBJECT", "OBJECT"]   # 상대방이 관계의 어느 쪽인가
      other_party_col: int | None         # 없으면 반대쪽은 other_party_name, 그것도 없으면 보고 회사
      attr_cols: dict[str, int]           # F-15 필드 이름 -> 열 번호

  class PendingTable(BaseModel):          # 관계를 만들지 않은 표
      chunk_id: str; table_index: int
      reason: Literal["AMBIGUOUS", "UNSUPPORTED_SHAPE"]
      header: list[list[str]]; row_count: int
      ambiguous_names: list[str]
      candidate: ColumnReading | None     # 규칙이 짐작한 칸 뜻. 1단계에서는 기록만 한다
      note: str | None = None             # [v0.2.23] 반대쪽 회사를 못 정한 표: "OWNER_UNCLEAR: <가장 가까운 묶음 제목 또는 없음>". T-121이 쓴다

  class RuleOutput(BaseModel):
      result: ExtractionResult            # 만든 관계가 없으면 relations = []
      pending: list[PendingTable]
      table_counts: dict[str, int]        # 키: "READ" | "AMBIGUOUS" | "UNSUPPORTED_SHAPE" | "IRRELEVANT"
      skipped_rows: list[dict]            # [v0.2.22] 건너뛴 행: chunk_id, table_index, row_index, reason. IRRELEVANT 표의 행은 넣지 않는다

  def extract_rules(chunk: Chunk, *, filer_name: str, section_chunks: Sequence[Chunk] | None = None) -> RuleOutput
      # [v0.2.23] section_chunks: 같은 문서, 같은 섹션의 청크(문서 순서). 없으면 그 청크만 본다
  def read_rows(chunk: Chunk, table_index: int, reading: ColumnReading, *, filer_name: str,
                other_party_name: str | None = None) -> list[dict]
      # 규칙이 정한 칸 뜻과 Haiku가 답한 칸 뜻에 같은 함수를 쓴다. 열 번호가 표 밖이면 ValueError

  # 2단계(T-121)
  def text_without_tables(chunk: Chunk) -> str | None     # 문장이 없으면 None
  def judge_columns(table: PendingTable, chunk: Chunk) -> ColumnReading | None
      # 답이 없거나 열 번호가 표 밖이면 None. 그 표는 목록에 남는다
  ```
  - [v0.2.22] **표의 네 부류**(T-119 캔버스 2.4). 모든 표는 정확히 하나에 들고, 네 부류의 합은 전체 표 수와 같다.

    | 부류 | 조건 |
    |---|---|
    | `READ` | 유형이 하나로 정해지고, 상대방 칸과 속성 칸이 서로 다른 열에 있고, 방향이 정해짐 |
    | `AMBIGUOUS` | `READ`가 아니고, 회사 칸(역할이 분명하거나 애매한 것)과 속성 칸이 서로 다른 열에 있음. 유형이 둘로 남거나 방향을 모르는 표도 든다. [v0.2.23] 반대쪽이 어느 회사인지 정할 수 없는 표도 든다 |
    | `UNSUPPORTED_SHAPE` | 머리 행이 없음, 또는 사전의 이름이 첫 열에 세로로 놓임 |
    | `IRRELEVANT` | 나머지. 관계를 만들지 않고 수만 센다 |

#### 규칙

- **표 분류**: 한 유형으로 읽으려면 상대방 칸과 속성 칸이 서로 다른 열에 하나씩 있어야 한다. 설명 칸 `계약상대방 :`이 있으면 그 칸이 상대방 칸을 대신한다. 이름은 정규화한 뒤 완전히 같을 때만 맞는 것으로 본다. CREDIT_ENHANCEMENT에는 신용보강의 종류나 약정 내용 칸이 반드시 필요하다.
- **칸 이름 사전**: `config/`의 규칙 파일에 둔다. **개발용 30문서의 머리 칸 이름 전수 분류(상대방·속성·애매함·제외, 미분류 0을 스크립트로 확인)는 T-119에서 한다**(D-410). 검색어나 길이로 미리 거르지 않고, 제외한 이름에는 이유를 적는다.
- **보증 방향**: 칸 이름이 보증을 준 쪽인지 받은 쪽인지로 정한다. 한쪽 칸만 있으면 반대쪽은 보고 회사다. [v0.2.23, D-427] 다만 같은 섹션에 다른 회사의 묶음 제목이 있거나 묶음·번호 제목에 `자회사`·`종속회사`·`종속기업`이 있으면, 그 표에 걸린 제목이 법인 이름이면 그 회사를, 걸린 제목이 없고 표 제목에 자기 지칭어가 있으면 보고 회사를 쓴다. 나머지와, 걸린 제목이 있는데 표 제목에 자기 지칭어도 있는 표는 애매한 표로 남긴다. 걸린 제목이 보고 회사 이름이면 보고 회사다. 칸에 적힌 자기 지칭어는 이렇게 정한 회사가 보고 회사일 때만 보고 회사 이름으로 바꾸고, 아니면 그 행을 건너뛰고 센다(D-428). 표 바로 앞 문장에서 보고 회사가 아닌 법인 이름이 주어이거나, 자기 지칭어와 보고 회사 이름 없이 다른 법인 이름만 있으면, 묶음 제목이 없어도 애매한 표로 남긴다. 표에 걸린 묶음 제목의 회사와 같은 이름은 예외다(D-430). 거래 표에도 똑같이 적용한다(T-119 캔버스 2.8). 방향을 알 수 없으면 애매한 표로 남긴다.
- **거래 방향**: 칸 이름, 섹션, 표 제목으로 매출처와 매입처를 구분한다. 정할 수 없으면 애매한 표로 남긴다.
- **정답셋과 같은 거래 범위**(F-29): II.4 건별 수주현황 표에서는 SUPPLIES_TO를 만들지 않는다. XI.1 실적표에서는 당기 금액이 0보다 큰 계약만 만든다.
- [v0.2.22] **추출 범위**: 무엇을 관계로 보는지는 F-15 프롬프트 v4(`src/kgraph/extract/prompts/v4.md`)의 추출 기준을 따른다. 예를 들어 이행·하자보증만 적힌 행은 관계로 만들지 않는다. [v0.2.23] 종류 칸에 적힌 보증이 지급 의무인지 알 수 없으면 건너뛰고 센다. 규칙과 LLM의 범위가 다르면 T-121에서 합칠 수 없기 때문이다. 표에 적용하는 세부는 T-119 캔버스 2.5와 2.8에 있고, 다르면 2.8이 먼저다. 신용보강 표에서 종류를 알 수 없는 행과, XI.1에서 우선협상대상자 선정·기본협약처럼 공급계약이 아닌 공시의 행은 건너뛰고 센다(D-430).
- **행 읽기**: 합계·소계 행, 빈 행, 상대방이 빈 행은 관계로 만들지 않는다. 익명 거래처는 원문대로 두고 실명을 추정하지 않는다.
- **근거**: `evidence_text`는 표의 행 원문이다. F-16의 원문 일치 검사를 규칙 관계에도 똑같이 적용한다.

**애매한 칸 이름** (`법인명`, `회사명`, `특수관계자명`처럼 이름만으로 역할을 알 수 없는 것. D-405, D-409)

- 분명한 이름과 다른 목록에 둔다. 같은 표의 다른 칸과 함께 보는 조합으로 뜻을 정한다. 문서 하나에서만 통하는 조합은 넣지 않는다.
- 조합 규칙은 아래 확인을 통과하기 전까지 `candidate`에 기록만 하고 관계를 만들지 않는다.
- **확인 방법**(T-120):
  1. 규칙을 먼저 고정한다.
  2. 저장된 FY2023~FY2025 원문에서 정답셋 50문서와 그 회사들을 모두 뺀다.
  3. 미리 정한 해시 순서로 해당 표를 최대 30개, 회사마다 1개씩 뽑는다.
  4. 규칙을 만들지 않은 담당자가 원문과 대조한다.
- **결과 처리**: 유형이나 상대방 칸을 잘못 읽은 표가 10%를 넘거나 해당 표가 10개보다 적으면, 그 이름은 규칙으로 읽지 않고 2단계의 Haiku 판단으로 넘긴다. 이 확인은 설계 점검이며 SC 판정이 아니다.

#### 평가

- **1단계 보고(개발용 30문서)**: 다음을 낸다. 30문서만으로는 SC를 판정하지 않는다.
  - 유형별 정밀도와 재현율(F-29의 매칭 규칙과 공식 분모)
  - 같은 유형의 정답이 없는 표에서 나온 관계 수
  - 유형마다 정답이 가장 많은 문서 1건을 뺀 값
  - 애매한 표와 모양 미지원 표의 수, 그 안에 든 정답 행 수
- **SC 판정(2단계)**: 정답셋 **50문서 전체**로 한다. 개발용 30문서와 확인용 20문서의 점수는 따로 적는다(D-409).
  - 확인용은 규칙과 프롬프트를 고정한 뒤 한 번만 연다.
  - 개발용은 규칙을 만들 때 본 문서라 50문서 점수도 좋게 나올 수 있다고 보고서에 적는다.
  - 확인용 점수가 SC에 못 미치면 T-80 비용을 물을 때 함께 알린다.
- **CREDIT_ENHANCEMENT**는 기준이 없으므로 값만 따로 적는다.
- SC-07·08·09 기준값, 매칭 규칙, 판정 불가 규칙은 바꾸지 않는다.

#### 스키마에 넘기는 내용 (T-118, ontology-architect)

[v0.2.22] **T-118에서 정해졌다**(스키마 v0.2.2, D-421, 변경 요청 CR-22). 원본은 `docs/04_ontology_spec.md` 17장이다. 관계가 만들어지는 경로는 셋이다.

| 경로 | 칸 뜻 | 행·문장 읽기 | `method` | 추출 활동에 적는 버전 |
|---|---|---|---|---|
| A. 규칙만 | 규칙 | 코드 | RULE | 규칙, 후처리 |
| B. LLM이 칸 뜻을 판단 | Haiku | 코드 | RULE | 모델, 칸 뜻 프롬프트, 규칙, 후처리 |
| C. LLM만 | - | Haiku | LLM | 모델, 추출 프롬프트, 후처리 |

- 세 경로 모두 근거에 `section_id`, `source_text_sha1`, 원문 발췌를 남긴다.
- A와 B는 `method`가 같다. 보고서와 화면에서 나눌 때는 추출 활동의 `model_id` 유무를 본다. `method = RULE`만 보고 "LLM을 쓰지 않았다"고 적지 않는다.
- 칸 뜻 프롬프트와 F-15 추출 프롬프트의 버전 이름은 서로 달라야 한다.
- 한 관계가 여러 경로에서 나오면 대표 경로의 `method`와 활동 하나만 남긴다(F-16 [CR-22]).
- 고치기 전 F-16은 모든 관계에 `method="LLM"`을 넣고, `ExtractionActivity`에는 규칙 버전 칸이 없다. 금액·해소 규칙과 병합 키는 유지하고, 출처 기록과 여러 경로의 병합을 고친다. 고칠 코드 목록은 spec 17.12에 있다. [v0.2.23] 경우 2·3, 규칙과 LLM 결과를 함께 넣는 실행, 합산 점수는 T-121로 미뤘고 나머지는 T-119에서 한다(D-424).

#### 의존과 완료 조건

- **의존**: F-14, F-15(`ExtractionResult` 형식, 표 밖 문장), F-16, F-29, T-118
- **완료 조건 [제안]** (구현 캔버스에서 확정)

  1단계 — T-119(규칙 구현. 정밀도와 재현율은 재지 않는다) [v0.2.22, 두 작업으로 나눔]
  - [ ] LLM 호출 없이 청크 입력부터 F-16 출력까지 실행된다
  - [ ] 같은 `Chunk`와 같은 `RULES_VERSION`이면 출력이 같다
  - [ ] 개발용 30문서의 머리 칸 이름이 모두 분류되고, 미분류 0을 스크립트로 확인했다
  - [ ] 애매한 표에서 나온 관계가 0건이고, 그 표가 모두 목록에 있다
  - [ ] 규칙 관계의 근거 발췌 불일치가 0건이다
  - [ ] II.4 건별 수주현황 표와 당기 금액이 없는 XI.1 계약에서 SUPPLIES_TO가 나오지 않는다

  1단계 — T-120($0 측정)
  - [ ] LLM 호출 없이 T-119의 출력으로 F-29 점수까지 낸다
  - [ ] 위 "1단계 보고"의 값과 애매한 칸 이름의 확인 결과가 보고서에 있다

  2단계(T-121, 비용 승인 뒤)
  - [ ] 표와 문장이 섞인 청크에서 표가 F-15 입력에 들어가지 않고, 표의 행을 근거로 쓴 F-15 결과가 버려진다(모의 응답)
  - [ ] Haiku의 칸 뜻 답에서 열 번호가 표 밖이면 관계를 만들지 않는다(모의 응답)
  - [ ] 두 경로가 같은 관계를 낸 세 경우를 시험한다. [v0.2.22, D-419] 위 "합치기에서 보고할 것"이 T-121 보고서에 있다
  - [ ] SC-07·08·09 판정 보고서에 50문서 점수와 개발용·확인용 점수가 따로 있다

#### 미결정

| # | 질문 | 권장 답 | 결정 | 시점 |
|---|---|---|---|---|
| ~~1~~ **해소(D-412)**: Must | 우선순위를 Must로 둘 것인가? 예전 [제안]은 T-104에서 한 유형이라도 미달이면 Must가 아니라고 했다 | Must. 방식 ②를 골랐으므로 T-80과 SC-07·08 판정이 이 기능에 달려 있다 | pm | T-119 캔버스 |
| ~~2~~ **해소(D-412 (3))**: T-120에서 확인(표 10개 이상, 오독 10% 이하)을 통과한 이름만 켠다 | 확인을 통과한 애매한 칸 이름은 언제부터 관계를 만드는가? | 권장대로 정했다. 1단계에서는 목록으로만 남기고, T-120에서 통과한 이름만 켠 뒤 `RULES_VERSION`을 올려 $0으로 다시 잰다. 켜기 전과 후의 값을 모두 보고한다 | pm | 절차는 T-120 캔버스 |
| 3 | 규칙이 읽지 못하는 모양의 표를 LLM에 통째로 맡길 것인가? 사용자가 정한 LLM의 몫은 애매한 칸 뜻과 표 밖 문장뿐이다 | 맡기지 않고 목록만 남긴다. T-120에서 그 안의 정답 행 수를 본 뒤 필요하면 사용자에게 묻는다 | pm → 사용자 | T-120 뒤 |
| 4 **일부 해소(D-412 (4))**: 경로 A는 임시 1.0 | 규칙 관계의 `confidence`는 얼마인가? F-16은 이 값에 회사 이름 연결 점수를 곱해 0.6 미만을 검토 대기열로 보낸다 | ~~경로 A와 B 모두 1.0으로 고정~~ 경로 A는 T-119에서 임시로 1.0을 쓴다. 정확도 100%가 아니라 모델 확신도가 없다는 뜻이다. **남은 것**: ① T-120에서 정밀도를 잰 뒤 A의 값을 다시 정한다 ② B의 값을 정한다 | pm | ① T-80으로 적재하기 전 ② T-121 캔버스 |

---

## 3. 미결정 사항 (기능 수준, v0.2 / v0.2.2 / v0.2.5 / v0.2.9 / v0.2.10 / v0.2.12 / v0.2.14 / v0.2.15 갱신)

PRD 9장(Q1~Q12)과 별개로, 구현 착수 전·중에 확인해야 하는 기능 수준의 질문이다.

[v0.2.2] 해소 현황: **U-01 해소(D-67)** `relate` 완전 일치 {본인, 최대주주, 최대주주본인, 최대주주의본인} → LARGEST, 보고서당 복수 허용(spec 부록 B) / **U-02 해소(D-66)** `stock_knd` 순서 규칙(spec 부록 A) / **U-06 해소(D-68)** F-08 합산(`neo4j_mapping.md` 2.5), relation_id 공식 불변 / **U-07 해소(D-69)** 원 단위, 환산 없음 / ~~U-04 미해소(메모 D-70)~~ → [v0.2.5] **U-04 해소(T-35, D-109, 매핑 6.1 v0.1.3)** — 아래 표 참조. 미해소: U-03, U-05.

| ID | 질문 | 관련 | 결정 주체 | 결정 필요 시점 |
|---|---|---|---|---|
| ~~U-01~~ **해소(D-67)** | 최대주주현황 `relate` 값 중 무엇을 LARGEST_SHAREHOLDER로 볼 것인가? ("본인"만인가, 법인 최대주주 행 표기는 무엇인가) | F-03, CQ-02 | F-03 담당이 실데이터 빈도표 제시 → architect 확인 | F-03 완료 전 |
| ~~U-02~~ **해소(D-66)** | `stock_knd` 변형값("의결권 있는 주식", "종류주식" 등) → COMMON/PREFERRED/OTHER 매핑 표는? | F-03, CR-01 | F-03 담당 → architect 확인 | F-03 완료 전 |
| U-03 | `Event.event_id`, `FinancialFact` ID 형식은? (내용 해시 규칙, 정정공시 시 ID 유지 여부) — [v0.2.9] **FinancialFact 부분 해소(CR-15, D-172 (5))**: `fin:`+sha1(entity_id\|fiscal_year\|account\|fs_div)[:16], 정정 시 같은 ID 덮어씀. **Event 부분만 남음** | F-04, F-06, F-10, CR-09 | planner + architect | ~~F-04 착수 전(M2)~~ 해소, F-06 착수 전(M3) |
| ~~U-04~~ **해소(T-35, D-109, 매핑 6.1 v0.1.3)** — 같은 기준일의 더 늦은 접수본도 "다음 보고서"로 보아 앞 접수본 관계를 닫는다(0.5절, 매핑 6장). 정정 여부 판별 불필요(DART 호출 0). 정기 기간 밖 접수(최종본만 응답)는 `disclosed_at` = 받은 보고서 접수일 유지(당기지 않음). 구현 F-09 T-42 | 같은 기준일의 정정보고서(기재정정)가 적재되면 원보고서 행 중 정정본에 없는 행을 어떻게 닫는가? (현재 valid_to 규칙은 "basis_date가 더 늦은 보고서"만 봄) | F-03, F-09, CR-03 | architect | M1 실데이터 적재 중 정정보고서 존재 여부 확인 후 — [v0.2.2 메모, D-70] API는 최종본 1개만 반환하므로 같은 (filer, API, basis_date) 2개는 M1에서 생기지 않음 → valid_to 규칙 변경 없음. 표본 13%가 정기 기간 밖 접수(정정본 추정): F-03 리포트(T-18) → integrator 확인(T-34) → **T-35에서 확정**(v0.2.5: 확정됨 — D-109. 전제 "API는 최종본 1개만 반환"은 T-34 실측으로 정정: 같은 stlm_dt 접수본 2개 응답 6건/3사) |
| U-05 | 해외 법인 표시 필드(`is_foreign` 등)가 필요한가? 0.4 `Entity`에 없음. M1 CQ에는 불필요 | F-08, F-13(해외 노출 표시), F-24(노드 모양) | planner (필요 시 architect에 요청, v0.1.x 추가 가능) | **M2 검토** |
| ~~U-06~~ **해소(D-68)** | 타법인출자현황 한 보고서 안에 같은 피출자 회사가 여러 행(취득 건별 등)으로 나오는 경우가 있는가? 있으면 relation_id가 충돌한다(share_class 없음) | F-03, F-08, CR-02 | F-03 담당이 실데이터 확인 → 있으면 planner/architect가 합산 또는 행 번호 해시 추가 결정 | F-03 완료 전 |
| ~~U-07~~ **해소(D-69)** | 장부가액(`trmend_blce_acntbk_amount`) 단위가 회사별로 다른가? | F-03 | F-03 담당 실데이터 확인 | F-03 완료 전 |
| ~~U-08 [v0.2.9]~~ **해소(D-248 반영, 2026-12-09)** — 관계는 비율 없이 유지 + 리포트(`ratio_filer_mismatch`, T-77 P4). 정답셋 빈도 확인 뒤 재검토가 필요하면 architect | 거래(SUPPLIES_TO) 추출에서 공시 회사(filer)가 공급사도 매출처도 아닌 경우(예: 자회사 거래처를 모회사 보고서에 기재)가 있는가? 있으면 비율을 `sales_ratio`·`purchase_ratio` 어디에도 넣지 않는 제안(F-16)이 맞는가, 관계 자체를 만들지 않을 것인가? spec 16.4는 filer = src/dst 두 경우만 정의 | F-16, F-29, CQ-12 | F-29 정답셋 작성 중 빈도 확인 → architect(필요 시 v0.2.x) | F-16 캔버스 |
| ~~U-09 [v0.2.9]~~ **해소(D-248 반영, 2026-12-09)** — 후보 중 최댓값(T-77 P5) | F-16 중복 합치기(CR-14)에서 합친 관계의 `confidence`는? (제안: 후보 중 최댓값. 대안: 최솟값 — M1 F-08 합산은 최솟값) spec·매핑에 규칙 없음 | F-16 | architect 확인 → F-16 캔버스 | F-16 캔버스 |
| U-10 [v0.2.9] | CQ-15(추출 모델·프롬프트)와 CQ-17(노출 비율)을 웹 UI에 보이려면 REST가 필요하다. F-22 M2 엔드포인트 표에는 둘 다 없다. 추가할 것인가(예: `GET /extraction-activities/{id}`, `GET /entities/{x}/exposure-ratio?counterparty=&as_of=`), M2 UI에서는 CQ-15 근거 패널만 하고 CQ-17은 M3 F-25에서 보일 것인가? D-173 (2) "화면에 표시"는 표시하는 곳의 규칙(F-24)으로 반영했다 | F-11, F-22, F-24, M2 DoD(CQ-10~17 골든은 F-11 API로 답하므로 REST 없이도 판정 가능) | pm(범위 영향 작음) — 엔드포인트 추가가 범위 변경이면 사용자 | F-24(T-58) 캔버스 전 |
| U-11 [v0.2.10] | F-14 AC "문서당 **평균** 선택 분량 20% 이하"의 평균은 문서별 비율(분자/분모)의 산술평균인가, 전체 분자 합 / 전체 분모 합인가? (분자·분모 정의는 v0.2.10 F-14에서 확정. 제안: 판정은 문서별 비율의 산술평균, 합 비율도 함께 리포트 — 비용은 합 비율이 맞음) | F-14, 비용 추정(T-72·T-79) | pm(정의 보충, 범위 변경 아님) | F-14(T-72) 캔버스 |
| U-12 [v0.2.14] | F-15 `product` 추가(D-258 (a))로 도구 스키마·프롬프트가 바뀐다. 실호출 이력이 없으므로(Anthropic 0, 캐시·원장 없음) `prompts/v1.md`를 그 자리에서 고칠 것인가, `prompt_version`을 올릴 것인가(`v2` 등 — `extraction_id` 입력이 바뀜)? 제안: 실호출 0이면 v1 그대로 수정 가능, T-79 첫 실호출 이후 변경은 반드시 버전 올림 | F-15, F-16 [CR-14], F-29 프롬프트 버전 비교 | pm | T-76 후속 작업 캔버스 |
| U-13 [v0.2.14] | 정답셋에서 SUPPLIES_TO가 아닌 행에 `product` 값이 있으면 오류인가 경고인가? (F-16은 저장하지 않고 무시. 제안: 경고 — 검수자 입력을 막지 않음) / T-78 필드별 일치율에 `product`를 넣을 것인가? (제안: 넣되 공백 정규화 후 완전 일치, 보고만) | F-29(T-73 후속·T-78) | pm | T-73 후속 캔버스, T-78 캔버스 |
| ~~U-14 [v0.2.15]~~ **해소(사용자 결정 2026-12-14)** — 당기 금액이 있는 계약만 정답에 넣는다 | XI.1 실적표에서 당기 판매·공급금액이 없는 계약(착공 전, 종료 등)도 SUPPLIES_TO 정답에 넣을 것인가? pm 추정 보충량은 당기 금액이 있는 계약만 약 170행, 모두 넣으면 약 290행이다. (pm 권장: 당기 금액이 있는 계약만. D-305) | F-29, F-15, SC-08 | 사용자 | T-92 단계 B2 시작 전 |
