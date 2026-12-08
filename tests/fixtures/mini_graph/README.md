# mini_graph 픽스처

F-00 공용 테스트 그래프(전부 가상: 기업명·corp_code `9999xxxx`·종목코드 `X…`·접수번호 `99xxxx`). 접수번호로 DART를 조회하지 말 것.

- 원본: `ontology/examples.ttl`과 `ontology/examples_m2.ttl`의 합본. `ontology/cq_queries/*.expected.json`이 이 구조 기준이다.
- 파일: `entities.jsonl`(18), `relations.jsonl`(33), `evidence.jsonl`(32), `events.jsonl`(2), `financials.jsonl`(18), `extraction_activities.jsonl`(2). UTF-8, 한 줄에 모델 1개(`kgraph.common.models`).
- 생성: 새 행과 갱신한 행은 `kgraph.common.io.write_jsonl`로 직렬화했다. M1 행은 원본 줄을 보존했고, M2 관계에서 `valid_to`는 생략했다. 기대 종료일은 아래 표에 있다.
- `tests/common/test_fixtures.py`와 `tests/common/test_fixtures_m2.py`가 원본과 모델 계약을 검증한다.

## 주의

- **relation_id / evidence_id는 examples.ttl의 값을 그대로 쓴다**(`rel:a101202520000001` 등). `ids.make_relation_id()`로 만든 해시 ID가 아니다. expected.json이 이 ID를 직접 인용하기 때문이다. 해시 규칙 검증은 `test_fixtures.py`에서 같은 입력으로 `make_relation_id`를 호출해 충돌 0건임을 따로 확인한다.
- `Event.event_id`(`e05202611020001`, `hyp-0001`)는 examples.ttl IRI 조각을 그대로 쓴 임시 값이다(형식은 U-03/CR-09로 미정).
- 합본 TTL의 추가 항목: 엔터티 `99990009`(하늘유통)·`99990010`(별빛상사)은 고립 노드, 이벤트 `hyp-0001`은 빈 근거를 가진 사용자 가정이다. `ANO:b1b1b1b1b1b1`·`ANO:c2c2c2c2c2c2`의 `is_resolved`는 false다.
- examples.ttl에서 `is_resolved=false`인 개인(PER)·미해소 법인(UNR)은 그대로 false.
- Evidence `url`은 examples.ttl `kg:viewerUrl`이 있는 2건(`ev:f012025200000000`, `ev:f012025100000000`)에만 채웠다(CQ-06 기대값과 일치). `filer_id`는 ttl `kg:filer`(FTC 근거는 없음).

## 엔터티 ID 대응

| entity_id | 이름 | 구분 / 시장 | 비고 |
|---|---|---|---|
| 99990001 | 라온홀딩스 | ORG / KOSPI | 개황 근거 `ev:f012025400000000` |
| 99990002 | 가온전자 | ORG / KOSPI | KSIC 26429 |
| 99990003 | 마루소재 | ORG / KOSDAQ | KSIC 26291 |
| 99990004 | 나래화학 | ORG / KOSDAQ | |
| 99990005 | 다솜건설 | ORG / KOSPI | |
| 99990006 | 바다에너지 | ORG / KONEX | 처분 대상 |
| 99990007 | 아라테크 | ORG / UNLISTED | KSIC 26299(비상장, CQ-09 제외 확인용) |
| 99990008 | 사랑개발피에프브이 | ORG / UNLISTED | PFV |
| UNR:9a1b2c3d4e5f | Gaon America Inc. | ORG / UNKNOWN, 미해소 | 해외 법인 |
| PER:a1a1a1a1a1a1 | 김가온 | PERSON | 최대주주 본인 |
| PER:a2a2a2a2a2a2 | 김나래 | PERSON | 특수관계인(친인척) |
| GRP:G9001 | 라온 | GROUP | M2 |
| ANO:b1b1b1b1b1b1 | A사 | ANONYMOUS | M2 (마루소재 매출처) |
| 99990009, 99990010 | 하늘유통, 별빛상사 | - | 추가 고립 노드 |
| 99990011 | 하늘개발 | ORG / UNLISTED | M2 PF 시행사 |
| UNR:c0ffee000011 | 라온물류 | ORG / UNKNOWN, 미해소 | 2026-05 소속회사 |
| ANO:c2c2c2c2c2c2 | B사 | ANONYMOUS | 가온전자 매입처 |

## HOLDS_SHARES 관계 대응 (FY2025 = 기준일 2025-12-31 / FY2022 = 2022-12-31)

"키"는 스냅샷 선택 키 `(rel_type, src, dst, share_class)`. share_class 없음 = `UNSPECIFIED`(타법인출자현황 행).

| relation_id | src → dst | 출처 API(filer) | share_class | 지분율% | 접수일 | 기대 valid_to | 케이스 | 사용 CQ(expected.json) |
|---|---|---|---|---|---|---|---|---|
| rel:a101202520000001 | 김가온 → 라온홀딩스 | hyslrSttus(라온) | COMMON | 35 | 2026-03-18 | - | 최대주주 본인, 보통·우선 쌍 | CQ-02 |
| rel:a101202530000001 | 김가온 → 라온홀딩스 | hyslrSttus(라온) | PREFERRED | 10 | 2026-03-18 | - | **보통·우선 동시 보유**(같은 근거 공유, ID 충돌 회귀) | CQ-02 |
| rel:a201202520000001 | 김나래 → 라온홀딩스 | hyslrSttus(라온) | COMMON | 3 | 2026-03-18 | - | 특수관계인 | CQ-02(합계 38) |
| rel:a101202220000001 | 김가온 → 라온홀딩스 | hyslrSttus(라온) | COMMON | 37 | 2023-03-20 | 2026-03-18 | **시점 다른 스냅샷**(FY2022) | CQ-02 |
| rel:0102202510000001 | 라온홀딩스 → 가온전자 | otrCprInvstmntSttus(라온) | (없음) | 40 | 2026-03-18 | - | **평행 출처 ①**(출자현황) | CQ-01, CQ-04 |
| rel:0102202210000001 | 라온홀딩스 → 가온전자 | otrCprInvstmntSttus(라온) | (없음) | 45 | 2023-03-20 | 2026-03-18 | FY2022 스냅샷 | CQ-01 |
| rel:0102202520000002 | 라온홀딩스 → 가온전자 | hyslrSttus(가온) | COMMON | 40 | 2026-03-19 | - | **평행 출처 ②**(최대주주현황, 법인 최대주주 본인) | CQ-01, CQ-02, CQ-04 |
| rel:0302202510000001 | 마루소재 → 가온전자 | otrCprInvstmntSttus(마루) | (없음) | 5 | 2026-03-24 | - | | CQ-03, CQ-04, CQ-05 |
| rel:0302202210000001 | 마루소재 → 가온전자 | otrCprInvstmntSttus(마루) | (없음) | 5 | 2023-03-24 | 2026-03-24 | FY2022 | CQ-03, CQ-05 |
| rel:0207202510000001 | 가온전자 → 아라테크 | otrCprInvstmntSttus(가온) | (없음) | 60 | 2026-03-19 | - | | CQ-01, CQ-03, CQ-04 |
| rel:0207202210000001 | 가온전자 → 아라테크 | otrCprInvstmntSttus(가온) | (없음) | 60 | 2023-03-21 | 2026-03-19 | FY2022(장부가 250억 → 최신 300억) | CQ-01 |
| rel:0209202510000001 | 가온전자 → Gaon America | otrCprInvstmntSttus(가온) | (없음) | 100 | 2026-03-19 | - | **미해소 UNR 해외 법인**(FY2025만) | CQ-01, CQ-07 |
| rel:0708202510000001 | 아라테크 → 사랑개발PFV | otrCprInvstmntSttus(아라테크) | (없음) | 20 | 2026-03-30 | - | 비상장 제출인 | CQ-03, CQ-04, CQ-05 |
| rel:0708202210000001 | 아라테크 → 사랑개발PFV | otrCprInvstmntSttus(아라테크) | (없음) | 20 | 2023-03-30 | 2026-03-30 | FY2022 | CQ-03, CQ-05 |
| rel:0508202510000001 | 다솜건설 → 사랑개발PFV | otrCprInvstmntSttus(다솜) | (없음) | 30 | 2026-03-25 | - | **신규 출자**(FY2025만, 2023-12-27엔 안 보임) | CQ-03, CQ-04, CQ-05, CQ-08 |
| rel:0408202510000001 | 나래화학 → 사랑개발PFV | otrCprInvstmntSttus(나래) | (없음) | 10 | 2026-03-20 | - | **FUZZY, confidence 0.93** | CQ-03, CQ-05, CQ-08 |
| rel:0408202210000001 | 나래화학 → 사랑개발PFV | otrCprInvstmntSttus(나래) | (없음) | 10 | 2023-03-22 | 2026-03-20 | FUZZY 0.93, FY2022 | CQ-03, CQ-08 |
| rel:0406202210000001 | 나래화학 → 바다에너지 | otrCprInvstmntSttus(나래) | (없음) | 15 | 2023-03-22 | 2026-03-20 | **처분 지분**(FY2022만, FY2025 나래 보고서 접수일에 종료) | CQ-05(4홉 제외 확인) |

기대 valid_to가 있는 7건 = examples.ttl의 `kg:validTo` 전부. 나머지 HOLDS_SHARES 10건은 valid_to 없음(최신 스냅샷).

### 필수 케이스 위치

1. 시점이 다른 스냅샷: `0102202510000001`/`0102202210000001`(as_of 2023-12-27 → 45%, 최신 → 40%) 외 다수
2. 평행 출처: `0102202510000001`(UNSPECIFIED) + `0102202520000002`(COMMON) — CQ-01 라온홀딩스 최신 2행, CQ-04 마지막 홉 2행
3. 처분 지분: `0406202210000001`
4. FUZZY 0.93: `0408202510000001`, `0408202210000001`
5. 보통·우선 동시: `a101202520000001` / `a101202530000001`
6. 최대주주 본인(LARGEST_SHAREHOLDER)·특수관계인(RELATED_PARTY), 미해소 UNR, 신규 출자(`0508202510000001`)

### 3홉·4홉 경로 (CQ-03/04/05)

`다솜건설 → PFV ← 아라테크 ← 가온전자 ← 라온홀딩스` (CQ-04 4홉). 사랑개발PFV 기준 CQ-03: 1홉 나래·다솜, 2홉 가온, 3홉 라온·마루.

## M2 RelType·Event·FinancialFact (가상)

| relation_id / 항목 | 내용 | 비고 |
|---|---|---|
| rel:01c1202540000001 | MEMBER_OF_GROUP 라온홀딩스 → GRP:G9001 | 근거 `ev:fc12025500000000`(FTC_API, filer 없음) |
| rel:0508202560000001 | GUARANTEES 다솜건설 → PFV, 300억, LLM 0.88 | CQ-06 3번째 케이스 |
| rel:0508202570000001 | CREDIT_ENHANCEMENT 다솜건설 → PFV, LLM 0.80 | 책임준공을 `COMPLETION_GUARANTEE`로 저장 |
| rel:03b1202580000001 | SUPPLIES_TO 마루소재 → ANO:b1b1b1b1b1b1(A사), sales_ratio 32, LLM 0.90 | |
| Event `e05202611020001` | CREDITOR_MGMT_START, 다솜건설, 2026-11-02, 근거 `ev:f052026600000000` | |
| Event `hyp-0001` | USER_HYPOTHETICAL, 가온전자, evidence 없음 | 빈 evidence_ids 허용 사례 |
| rel:0508202260000001 | GUARANTEES 다솜건설 → PFV, FY2022 KRW 200억 잔액 | 근거 `ev:f052022300000001` |
| rel:0511202560000001 | GUARANTEES 다솜건설 → 하늘개발, USD 1,000만 한도 | `amount_krw` 생략 |
| rel:0207202560000001 | GUARANTEES 가온전자 → 아라테크, KRW 500억 한도 | 근거 `ev:f022025300000001` |
| rel:0511202570000001 | CREDIT_ENHANCEMENT 다솜건설 → 하늘개발, KRW 200억 한도 | `FUNDING_SUPPLEMENT` |
| rel:0302202580000001 | SUPPLIES_TO 마루소재 → 가온전자, 매출 비중 18.5% | 전자소재 |
| rel:c202202580000001 | SUPPLIES_TO B사 → 가온전자, 매입 비중 45% | 반도체 기판 |
| rel:02c1202540000001 | MEMBER_OF_GROUP 가온전자 → 라온, 2025-05 | 근거 `ev:fc12025500000000` |
| rel:01c1202640000001, rel:02c1202640000001, rel:ac11202640000001 | MEMBER_OF_GROUP 라온홀딩스·가온전자·라온물류 → 라온, 2026-05 | 근거 `ev:fc12026500000000` |
| rel:07c1202590000001 | MEMBER_OF_GROUP 아라테크 → 라온 | 사업보고서 LLM, 근거 `ev:f022025300000003` |
| 추출 활동 2건 | `ext:9e0000000000a001` 관계 추출, `ext:9e0000000000a002` 소속 추출 | LLM 관계 `props.extraction_id`; 근거의 섹션 ID·본문 해시로 출처 연결 |
| FinancialFact 18건 | 가온전자 FY2023~FY2025 CFS 각 6계정(매출·영업이익·당기순이익·총자산·총부채·총자본) | 회계연도별 `ev:f022023700000000`, `ev:f022024700000000`, `ev:f022025700000000` |

라온 집단의 동일인은 김가온, 지정 구분은 `DISCLOSURE_SUBJECT`다. 집단 속성 근거는 `ev:fc22026500000000`이고, 2025년 소속 근거 `ev:fc12025500000000`의 서비스 이름은 `affiliationCompSttusList`다.

### M2 종료일 기대값

| relation_id | TTL의 기대 `valid_to` |
|---|---|
| rel:0508202260000001 | 2026-03-25 |
| rel:01c1202540000001 | 2026-05-01 |
| rel:02c1202540000001 | 2026-05-01 |

## CQ-06 근거 대응

`rel:0102202510000001` → `ev:f012025100000000`(rcept 20260318990101, filer 99990001, url 있음). `rel:0406202210000001` → `ev:f042022100000000`(url 없음). `rel:0508202560000001` → `ev:f052025300000001`(DART_DOC, doc_locator·snippet).
