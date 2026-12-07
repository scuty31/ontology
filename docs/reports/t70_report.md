# T-70 보고서 — F-05 공시 원문 수집·섹션 파서

- 담당: programmer(Claude, opus) / 캔버스 `docs/specs/T-70.md`(확정, D-194) / DART 승인: 사용자 2026-12-07 "T-70 DART 최대 60회"(D-198, pm 기록)
- 단계: 오프라인 단계(코드·테스트, DART 0) → **DART 단계(2026-12-07 16:50 KST, 20회)** 완료.
- 결과: E1 대목차 인식 **10건 145/145 = 100%**, E2 표 5개 셀 대조 **불일치 0**, 정정본 5건, 결정론(파싱 2회·저장 2회 바이트 동일) 10/10. → **review 요청**(tasks.md 수정은 pm 몫이라 하지 않음).

## 0. 요약

| 항목 | 결과 |
|---|---|
| 새 코드 | `src/kgraph/ingest/dart/filings.py`(R1), `src/kgraph/ingest/dart/document.py`(R2~R7, R8 CLI·통계) |
| 새 테스트 | `tests/ingest/test_filings.py` 10개, `tests/ingest/test_document.py` 40개 = **50 passed** |
| 픽스처 | `tests/fixtures/dart/document/` 8개(손으로 만든 dart4 형식 본문·첨부·정정본(`correction.xml`) XML, 섹션 없는 XML, 손상 ZIP, `list.json` 2쪽·`013`). 최대 2,929바이트, 키 없음 |
| DART | **20회**(목록 10 + 원문 10) = 로그 합 20 = `dart_usage.json` 13,774 → 13,794 증가분 20 ≤ 60. 그날 누계 13,794 ≤ 18,000 |
| 의존성 | 추가 없음(표준 라이브러리 `zipfile`·`html.parser`) |
| Neo4j·8010·data.go.kr·Anthropic | 0 |
| DART 단계 중 파서 수정 | 1건 — 정정 보고서 `CORRECTION` 블록을 별도 `level 0` 섹션으로(3장 4). 같은 실패 반복 없음 |

## 1. 표본 계획 (DART 전 확정본 = 실행본)

`data/work/t70/sample_plan.json`(git 제외). 회사 선정은 `dart_master.jsonl`(md5 `1ed68c03…`)의 `market`·`induty_code`, 집단 소속은 T-62 캐시 202605 `appnGroupSttusList`의 `repreCmpny`(읽기만). 목록 기간 2022-01-01~2026-12-07, `pblntf_ty=A`(회사당 1회로 FY2021~FY2025를 모두 덮음).

| # | corp_code | 회사 | corp_cls | 업종 근거 | FY | 선택된 접수번호 · report_nm |
|---|---|---|---|---|---|---|
| 1 | 00126380 | 삼성전자(주) | Y | 264 전자, 연결 대형, 삼성 집단 대표회사 | 2024 | 20250311001085 사업보고서 (2024.12) |
| 2 | 00164478 | 현대건설(주) | Y | 41221 건설 | 2023 | 20240329003141 **[기재정정]**사업보고서 (2023.12) |
| 3 | 00102432 | 계룡건설산업(주) | Y | 412 건설 | 2022 | 20230320000720 사업보고서 (2022.12) |
| 4 | 00116408 | 동신건설(주) | K | 41221 건설 | 2021 | 20220318000386 사업보고서 (2021.12) |
| 5 | 00536541 | (주)에코프로 | K | 64992 지주(2차전지 소재 그룹), 에코프로 집단 대표회사 | 2025 | 20260318001612 사업보고서 (2025.12) |
| 6 | 00398701 | (주)엘앤에프 | Y | 28202 이차전지 | 2023 | 20240328001260 **[기재정정]**사업보고서 (2023.12) |
| 7 | 00897752 | (주)천보 | K | 201 기초화학(전해질 소재) | 2022 | 20230831001617 **[기재정정]**사업보고서 (2022.12) |
| 8 | 00688996 | (주)KB금융지주 | Y | 64992 금융지주 | 2024 | 20260324000822 **[기재정정]**사업보고서 (2024.12) |
| 9 | 00366517 | (주)케이씨산업 | N | 412 건설(코넥스) | 2023 | 20240321001777 사업보고서 (2023.12) |
| 10 | 00382199 | (주)신한금융지주회사 | Y | 64992 금융지주 | 2025 | 20261007000218 **[기재정정]**사업보고서 (2025.12) |

구성 조건 충족: 사업연도 2021·2022·2023·2024·2025 = 5개(≥ 4) / Y 6(연결 대형 삼성전자) · K 3 · N 1 / 건설 4 / 2차전지·소재 3 / 대규모기업집단 2(삼성전자·에코프로 — 202605 집단 대표회사라 캐시로 확인) / 금융업 2 / **정정 사업보고서 5**(교체 불필요). 예비 5개(대우건설·에코프로비엠·한화생명·포스코퓨처엠·지에이이노더스)는 쓰지 않음.

## 2. 실행 기록

| 항목 | 값 |
|---|---|
| 승인 | D-198(사용자 2026-12-07, 최대 60회) |
| 알림 | `docs/claude_gpt/2026-12-07_T-70_claude.md` 시작 16:50 KST, 종료 16:57 KST. T-53은 오늘 실행 없음(2일차 12-08) → 시간 겹침 0 |
| 실행 직전 `u` | 13,774(`{"date": "2026-12-07", "count": 13774}`, md5 `c15f5004…`) |
| `--dry-run` | `{"companies": 10, "list_calls_min": 10, "document_calls_max": 10, "expected_total": 20}` |
| 명령 | `.venv/Scripts/python -m kgraph.ingest.dart.document --sample data/work/t70/sample_plan.json --daily-cap 13834 --out-dir data/work/t70` |
| `--daily-cap` | min(18000, 13,774 + 60) = **13,834** |
| 실행 시각 | 16:50:13 ~ 16:51:00 KST(로그 `data/work/t70/run_20261207_165012.log`) |
| 호출 | 로그 `list` 10줄 × 1 + `document` 10줄 × 1 = **20**, 요약 `network_calls` 20, usage 13,774 → **13,794**(증가분 20). 재시도·오류 0, `stopped=null`, ok 10 |
| 이후 DART | 0(검증·재파싱은 캐시만 읽음) |

## 3. 본문 파일 선택·섹션·표·평문 규칙 (`document.py` 모듈 docstring과 같음)

1. **본문 파일 선택**: ZIP 항목 중 `.xml`·`.htm`·`.html`만 후보. (a) `{rcept_no}.xml` (b) 없으면 이름에 `_` 없는 후보 중 가장 큰 것 (c) 그래도 없으면 가장 큰 것. **실물 근거**: 10건 모두 본문이 `{rcept_no}.xml`(규칙 (a)), 첨부는 `{rcept_no}_00760.xml`·`_00761.xml`(감사보고서·연결감사보고서, 문서 `DOCUMENT-NAME` 기준). ZIP 항목 수 1~3, 첨부 0~2. 정정본 5건은 첨부 0(본문만). 첨부는 파싱하지 않음.
2. **인코딩**: BOM → XML 선언 → UTF-8 → CP949. **실물 근거**: 동신건설 FY2021(20220318000386)은 선언이 `utf-8`인데 실제 바이트는 CP949 → 선언 디코딩 실패 후 CP949로 성공(제목·본문 한글 정상). 나머지 9건 UTF-8.
3. **해석기**: `html.parser`. **실물 근거**: 현대건설 본문에 이스케이프 안 된 `&` 118개 → XML 파서는 실패할 원문. `DOCUMENT-NAME`(→ `report_nm`)·`FORMULA-VERSION`·`COMPANY-NAME`·`SUMMARY`(안의 `EXTRACTION` 포함)는 본문에서 뺌.
4. **섹션 트리**: `SECTION-n` = 섹션, `level = n`. 실물 10건 태그 수 = 파싱 수(SECTION-1 14~15, SECTION-2 36~47, SECTION-3 2, 전부 일치). 제목 = 섹션 안 첫 `TITLE`. 첫 `SECTION-1` 앞 내용 = `COVER`(`표지`, level 0, 항상 맨 앞).
   - **(DART 단계 수정)** 정정 보고서의 `CORRECTION` 블록(`<LIBRARY><CORRECTION><TITLE>정 정 신 고 (보고)</TITLE>…`, 첫 `SECTION-1` 앞)은 `section_id="CORRECTION"`·`level 0`·제목 그대로 별도 섹션(정정 5건 모두 1개씩). 수정 전에는 표지 텍스트에 섞였음. 대목차 순번에는 넣지 않음.
   - **`LIBRARY` 처리 확인**: `LIBRARY`는 투명. 실물(현대건설)에서 `LIBRARY` 안 `SECTION-1` 1개(`【 대표이사 등의 확인 】` — 정정 전 확인서), `SECTION-2` 묶음 2개(II.1~4, III.2~5) 확인. `SECTION-1`은 실제 대목차이므로 level 1이 맞고(원문 서식상 독립 항목), `SECTION-2`는 부모 아래로 정상 배치. 오분류 0.
   - `TABLE-GROUP` 안 `TITLE`(재무제표 표 제목 예 `2-1. 연결 재무상태표`, 문서당 수십~100개)은 섹션 제목이 아니라 본문 줄 → `[TABLE:k]` 바로 앞 줄.
5. **section_id**: 제목 앞 번호(로마 숫자·전각 로마 숫자, `3.`·`3)`·`(3)`, `③`, `가.`·`(가)`) 토큰, 없으면 같은 부모 아래 순번, 중복은 `_2`. 실물: 대목차 I~XII는 로마 숫자 ID, `【 대표이사 등의 확인 】`·`【 전문가의 확인 】`은 순번(`1`·`14` 또는 정정본 `1`·`2`·`15`), `7-1.` 같은 제목은 순번(`III.7.1`).
6. **표**: 가장 바깥 `TABLE` = `tables` 원소, 본문에 `[TABLE:k]`(섹션 안 0부터). 셀 `TD`·`TH`·`TE`·`TU`. **병합 셀 = 덮는 모든 칸에 같은 값 반복**, 직사각형. 셀 공백·줄바꿈·`BR`·`P` → 공백 1개. 숫자 표기 원문 그대로. 중첩 표는 바깥 셀 텍스트에 이어 붙임(실물: 삼성전자 99개·신한 40개 중첩 표, 나머지 0~). 실물 바깥 표 수(정규식 독립 계수) = 파싱 표 수(삼성 1,928·현대 2,251·신한 3,383 확인).
7. **본문 줄**: 인라인 태그(`SPAN`·`A`·`B`·`I`·`U`·`FONT`·`SUP`·`SUB`·`STRONG`·`EM`·`USERMARK`) 외 태그 경계에서 줄 나눔, 공백 정규화, 빈 줄 제거.
8. **평문**: 섹션 블록(`title`·`text` 중 비지 않은 것 `\n`) 을 `\n\n`으로 이음, 표는 `[TABLE:k]`만. `plain_text_sha1` = UTF-8 sha1, `char_offset` = 코드포인트 인덱스.
9. **폴백**: `bad_zip`·`no_body` → 빈 1섹션, `parse_error` → 태그 지운 텍스트 1섹션, `no_sections` → 모은 본문·표 1섹션(`ALL`, level 0) + `logging.warning`(rcept_no·원인만). 실물 10건 폴백 0.
10. **정정본 선택**: `[꼬리표]*사업보고서 (YYYY.MM)`만, 사업연도 = 괄호 안 연도, `(rcept_dt, rcept_no)` 최대. 실물: 5건이 `[기재정정]` 최신본으로 선택(예 KB FY2024 → 2026-03-24 정정본, 신한 FY2025 → 2026-10-07 정정본).
11. **저장**: `data/normalized/docs/{rcept_no}.json` = `model_dump_json()` UTF-8, 원문 ZIP은 클라이언트 캐시 한 벌(`data/raw/dart/document/{sha1}.zip` + meta, `{rcept_no}.zip` 복사본 없음).
12. **`ParsedDoc.report_nm`** = 본문 `DOCUMENT-NAME`(10건 모두 `사업보고서`). 목록 이름(`[기재정정]사업보고서 (2023.12)`)은 `FilingMeta.report_nm`, 둘 다 `results_*.json`에 있음.

## 4. 대목차 인식표 (R9, E1)

정답 추출(파서와 독립): 원문 문자열에 정규식만 사용 — ① 각 `<SECTION-1 …>`부터 다음 `<SECTION-n` 전까지에서 첫 `<TITLE>…</TITLE>` 텍스트(태그 제거·엔티티 해제·공백 정규화) 목록, ② 문서 전체 `TITLE` 중 로마 숫자 제목(`^[IVXⅠ-Ⅻ]+\.\s`) 목록, ③ `SECTION-1/2/3` 태그 수. 대조: ① 순서·제목 = `level == 1` 섹션 제목, 로마 숫자 제목이면 `section_id` = 그 숫자 / ② = 파싱 로마 숫자 대목차 / ③ = level별 섹션 수. 자료: `data/work/t70/toc_truth.json`(①), `toc_check2.json`(②③).

| rcept_no | 회사 | 정답 대목차 수 | 파싱 level 1 | 일치 | 로마 숫자 I~XII | ③ 태그 수(1/2/3) = 파싱 |
|---|---|---|---|---|---|---|
| 20250311001085 | 삼성전자 | 14 | 14 | 14/14 | 12 | 14/37/2 ✔ |
| 20240329003141 | 현대건설(정정) | 15 | 15 | 15/15 | 12 | 15/36/2 ✔ |
| 20230320000720 | 계룡건설산업 | 14 | 14 | 14/14 | 12 | 14/36/2 ✔ |
| 20220318000386 | 동신건설 | 14 | 14 | 14/14 | 12 | 14/36/2 ✔ |
| 20260318001612 | 에코프로 | 14 | 14 | 14/14 | 12 | 14/46/2 ✔ |
| 20240328001260 | 엘앤에프(정정) | 15 | 15 | 15/15 | 12 | 15/36/2 ✔ |
| 20230831001617 | 천보(정정) | 15 | 15 | 15/15 | 12 | 15/36/2 ✔ |
| 20260324000822 | KB금융지주(정정) | 15 | 15 | 15/15 | 12 | 15/47/2 ✔ |
| 20240321001777 | 케이씨산업 | 14 | 14 | 14/14 | 12 | 14/36/2 ✔ |
| 20261007000218 | 신한금융지주(정정) | 15 | 15 | 15/15 | 12 | 15/45/2 ✔ |
| **합계** | | **145** | **145** | **145/145 = 100%** | 120/120 | 10/10 |

대목차 목록(10건 공통): `【 대표이사 등의 확인 】`(정정본은 2개 — 정정 전·후 확인서), `I. 회사의 개요` ~ `XII. 상세표`(12개), `【 전문가의 확인 】`. FY2021~FY2025 모두 같은 서식이라 과거 서식·금융업 대목차 차이는 없었다(금융업은 중목차가 다름 — 9장).

## 5. 표 5개 대조 (R10, E2)

방법: 원문 XML에서 파서와 독립된 정규식 추출(섹션 제목으로 원문 구간 찾기 → 바깥 `TABLE` k번째 → `TR`·`TD/TH/TE/TU` 정규식, 태그 제거·엔티티 해제·공백 정규화, ROWSPAN/COLSPAN을 별도 코드로 펼침)한 격자와 `ParsedDoc.tables`를 셀마다 비교. 병합 머리글은 원문 속성(아래 인용)을 사람이 직접 보고 규칙대로 펼쳐졌는지 확인. 자료 `data/work/t70/table_check.json`.

| # | 문서 · 섹션 · k | 종류 | 크기(행×열 = 셀) | 원문 병합 셀 | 불일치 |
|---|---|---|---|---|---|
| 1 | 삼성전자 20250311001085 · `XI.2` · 1 (`나. 채무보증내역`) | 채무보증(F-14 대상) + **병합 셀** | 34×13 = 442 | 10 | **0** |
| 2 | 현대건설 20240329003141 · `XI.2` · 1 (`(1) 사업개시일 현재 계속중인 소송`) | 우발부채(소송, F-14 대상) | 37×6 = 222 | 0 | **0** |
| 3 | 계룡건설산업 20230320000720 · `III.1` · 1 (`가. 요약 연결재무제표`) | **숫자 표(재무)** | 49×4 = 196 | 0 | **0** |
| 4 | 에코프로 20260318001612 · `VII` · 1 (`1. 최대주주 및 특수관계인의 주식소유 현황`) | **숫자 표(지분)** + 병합 셀 | 22×8 = 176 | 8 | **0** |
| 5 | KB금융지주 20260324000822 · `X` · 0 (`4. 대주주 이외의 이해관계자와의 거래` · 신종자본증권 인수) | 특수관계자 거래(F-14 대상) | 2×7 = 14 | 0 | **0** |

5개 표, 1,050셀, 불일치 0(R5 규칙 차이도 0).

셀 인용(짧게):
- #1 원문 1행: `TH ROWSPAN=2` `법인명(채무자)`·`관계`·`채권자`·`내용`·`목적`·`보증시작일`·`보증종료일`, `TH COLSPAN=2` `채무보증한도`, `TH COLSPAN=3` `채무금액`, `TH ROWSPAN=2` `이자율` / 2행: `기초`·`기말`·`기초`·`증감`·`기말`. → 파싱 1행 `[법인명(채무자), 관계, …, 채무보증한도, 채무보증한도, 채무금액×3, 이자율]`, 2행 `[법인명(채무자), …, 보증종료일, 기초, 기말, 기초, 증감, 기말, 이자율]`. 3행 `SEA | 계열회사 | BOA 등 | 지급보증 | 운영자금 | 2024.04.20 | 2025.11.08 | 1,278,000 …`.
- #3 4행 `Ⅰ. 유동자산 | 1,703,568,860,436 | 1,598,100,581,406 | 1,351,939,390,136`(쉼표 원문 그대로).
- #4 원문 1행 `TH ROWSPAN=3` `성 명`·`관 계`·`주식의종류`, `TH COLSPAN=4` `소유주식수 및 지분율`, `TH ROWSPAN=3` `비고` / 2행 `TH COLSPAN=2` `기 초`·`기 말` → 파싱 3행까지 머리글 반복, 4행 `이동채 | 최대주주 | 보통주 | 25,074,470 | 18.83 | 25,575,959 | 18.84 | -`.
- #5 2행 `KB증권 | 계열회사 | 제1회 사모원화 신종자본증권 | 2,000억원 | 자본확충 | 4.300% | 2052.3.31 (연장가능)`.

## 6. 실측 통계 (R11)

`data/work/t70/stats.json`(`doc_stats`, 캐시 재파싱 기준 — 파싱 시간은 같은 PC 한 번 측정값).

| 회사 | 평문 글자 | 표 셀 글자 | 섹션(level 0/1/2/3) | 표 | ZIP 바이트 | 본문 바이트 | 항목/첨부 | 파싱 초 |
|---|---|---|---|---|---|---|---|---|
| 삼성전자 | 93,118 | 622,199 | 1/14/37/2 | 1,928 | 676,026 | 6,298,681 | 3/2 | 2.31 |
| 현대건설(정정) | 83,441 | 519,851 | 2/15/36/2 | 2,251 | 465,143 | 6,795,713 | 1/0 | 4.49 |
| 계룡건설산업 | 110,076 | 190,468 | 1/14/36/2 | 724 | 435,599 | 2,593,989 | 3/2 | 0.84 |
| 동신건설 | 47,888 | 56,818 | 1/14/36/2 | 235 | 143,292 | 807,463 | 2/1 | 0.27 |
| 에코프로 | 100,597 | 372,565 | 1/14/46/2 | 1,846 | 662,385 | 6,626,382 | 3/2 | 2.10 |
| 엘앤에프(정정) | 64,927 | 306,553 | 2/15/36/2 | 2,117 | 256,431 | 4,138,693 | 1/0 | 2.69 |
| 천보(정정) | 136,501 | 160,055 | 2/15/36/2 | 861 | 241,232 | 2,065,081 | 1/0 | 1.89 |
| KB금융지주(정정) | 337,564 | 986,413 | 2/15/47/2 | 2,125 | 1,034,776 | 12,089,181 | 1/0 | 3.49 |
| 케이씨산업 | 63,823 | 76,998 | 1/14/36/2 | 476 | 201,783 | 1,133,266 | 2/1 | 0.62 |
| 신한금융지주(정정) | 227,580 | 1,455,999 | 2/15/45/2 | 3,383 | 1,243,378 | 23,620,736 | 1/0 | 5.73 |

- 평문(표 자리표시만): 47,888~337,564자, 중앙값 약 96,900자. **05 보고서 2.0 가정(20만~50만 자)보다 작다** — 일반 기업 8건은 4.8만~13.7만 자, 금융지주 2건만 22만~34만 자.
- 평문 + 표 셀 글자: 10.5만~168만 자(중앙값 약 42만 자). 표 셀이 본문보다 많다(재무제표 주석 표가 대부분 — `III.3`·`III.5`에 문서당 수백 개). F-14 비용 추정은 "선택 섹션의 평문 + 그 섹션 표 셀"로 다시 잡아야 한다.
- 파싱 실패 0/10(폴백 0), 파싱 시간 0.27~5.73초(본문 크기에 비례, 최대 23.6MB).

## 7. 테스트 결과

```
.venv/Scripts/python -m pytest -q tests/ingest/test_filings.py tests/ingest/test_document.py -m "not neo4j and not live" -p no:cacheprovider
50 passed in 0.79s

.venv/Scripts/python -m pytest -q tests/ingest -m "not neo4j and not live" -p no:cacheprovider   (오프라인 단계, 새 49 포함)
334 passed, 1 deselected in 81.75s

.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider   (비DB 고정 명령, DART 단계 뒤)
897 passed, 9 skipped, 251 deselected, 1 warning in 284.84s — 실패 0 (skip 9 = 8010 실데이터 API 전용 e2e)
```

비DB 전체는 같은 작업 트리에 **GPT T-55·T-57 미커밋 변경**(실행 종료 시점 `git status`: `src/kgraph/query/paths.py`, `src/kgraph/api/main.py`, `tests/api/test_api.py`·`test_api_qa.py`, `docs/specs/T-55·57.md`, `docs/reports/t57_report.md`, `docs/claude_gpt/2026-12-07_T-57_gpt.md`)과 `web/`이 섞인 상태에서 돌린 결과다(T-60 파일은 그 사이 커밋되어 목록에서 빠짐). T-70 파일은 이들과 겹치지 않는다. `git status --porcelain`의 T-70 몫 = `docs/specs/T-70.md`(11장), `docs/claude_gpt/2026-12-07_T-70_claude.md`, `docs/reports/t70_report.md`, `src/kgraph/ingest/dart/{filings,document}.py`, `tests/ingest/test_{filings,document}.py`, `tests/fixtures/dart/document/` — 5장 소유 범위 안(알림 파일은 8장 규칙).

10장 U1~U5 대응:

| 완료 조건 항목 | 테스트 |
|---|---|
| 목록 다중 페이지 | `test_list_filings_multi_page`, `test_list_filings_single_page_without_type`, `test_list_filings_dedup_and_bad_range` |
| `013` 빈 목록 | `test_list_filings_013_empty` |
| 정정본 선택 규칙 | `test_pick_latest_correction`, `test_pick_same_day_tiebreak_by_rcept_no`, `test_pick_order_independent_and_none`, `test_period_and_prefix_parsing` |
| `fetch_document` 캐시 재사용(두 번째 네트워크 0), 복사본 없음 | `test_fetch_document_cache_reuse`, `test_fetch_document_error_body_no_key` |
| 섹션 트리·`section_id`·`[TABLE:n]`·`char_offset` | `test_section_tree_ids_levels`, `test_body_text_rules`, `test_table_placeholders`, `test_char_offset_and_sha1`, `test_title_token`(13), `test_section_without_title_and_cdata`, `test_correction_block_and_library_sections`(실물 구조) |
| 같은 ZIP 2회 → 바이트 동일, 저장 바이트 동일 | `test_deterministic_same_zip_twice`, `test_deterministic_member_order_and_timestamp`, `test_save_parsed_byte_identical` |
| 병합 셀 규칙 | `test_merged_cells_repeat_rule`, `test_build_grid_edge_cases`, `test_span_attr_clamp` |
| 폴백 3종 + `caplog` 경고 | `test_fallback_bad_zip`, `test_fallback_no_body`, `test_fallback_parse_error`, `test_fallback_no_sections` |
| 본문 파일 선택 | `test_body_selection_exact_name_beats_larger_attachment`, `test_body_selection_without_exact_name` |
| 견고성 | `test_cp949_declared_encoding`, `test_unclosed_cells_rows_and_sections`, `test_nested_table_flattened_into_cell` |
| 가짜 키 0건 | `test_key_not_leaked`, `test_fetch_document_cache_reuse`, `test_fetch_document_error_body_no_key`, `test_run_sample_end_to_end` |
| R8 실행 흐름(MockTransport) | `test_run_sample_end_to_end`, `test_run_sample_stops_on_daily_cap`, `test_load_plan_validation_and_window`, `test_cli_parse_zip_offline` |

실물 결정론(E1): 10건 각각 `parse_document` 2회 `model_dump_json()` 바이트 동일, `save_parsed` 2회 파일 바이트 동일, `plain_text_sha1` 재계산 일치 — 10/10(`data/work/t70/determinism.json`, JSON sha1 기록).

## 8. 키 비노출 확인

- 방법: 파이썬 안에서 `Settings`로 키를 읽어 각 파일 바이트에 키(원문·URL 인코딩)가 들어 있는지 `in` 비교, **건수만 출력**(`.env` 직접 열지 않음, 값 미출력).
- 대상·결과: `data/raw/dart/document/` 20파일 0, `data/raw/dart/list/` 20파일 0, `data/normalized/docs/` 10파일 0, `data/work/t70/` 8파일 0, `tests/fixtures/dart/document/` 8파일 0, 보고서·알림·소스 2·테스트 2 각 0 → **72파일 0건**.
- 실행 콘솔의 httpx 로그 URL은 `crtfc_key=***`로 가려져 출력됨(클라이언트 `_RedactFilter`).

## 9. T-71·T-72 입력

- **문서당 호출 수 실측**: 회사당 `list.json` 1회(5년 정기공시가 1쪽 100건 안 — 10개사 모두 1쪽) + 사업보고서 원문 1회. 한 회사 여러 연도면 목록 1회 + 연도당 원문 1회. 유니버스 N개사 × Y년 ≈ N + N·Y회(재시도 0 관측).
- **파싱 실패율**: 0/10(폴백 0). 인코딩 선언 불일치 1/10(CP949 폴백으로 정상 처리).
- **정정본 비율**: 표본 10건 중 5건이 최신본 = `[기재정정]`. 정정본에는 `CORRECTION` 섹션(정정 사항 표)과 `【 대표이사 등의 확인 】` 2개가 있다.
- **섹션 제목 변이**(F-14 `config/extract_sections.yaml` 재료):
  - 대목차: 10건 동일(3장·4장). `section_id`는 로마 숫자 대목차만 문서 간 안정. `【…】` 대목차와 그 하위는 순번 ID라 정정본 여부에 따라 달라진다(`14.1` vs `15.1`) → **F-14는 섹션을 `section_id`가 아니라 제목으로 고를 것**.
  - 중목차 공통 28개(10건 모두 같은 제목), 전체 70종. 일반 기업 II: `2. 주요 제품 및 서비스`·`3. 원재료 및 생산설비`·`4. 매출 및 수주상황`·`5. 위험관리 및 파생거래`·`6. 주요계약 및 연구개발활동`·`7. 기타 참고사항`. **금융지주(KB·신한) II**: `2. 영업의 현황`·`3. 파생상품거래 현황`·`4. 영업설비`·`5. 재무건전성 등 기타 참고사항`. 금융지주 IV만 중목차 6개(`1. 예측정보에 대한 주의사항`~`6. 그 밖에 투자의사결정에 필요한 사항`), 일반 기업 IV는 중목차 없음. XII(상세표) 하위는 회사별 상이.
  - F-14 대상 섹션(`XI.2 2. 우발부채 등에 관한 사항`·`X 대주주 등과의 거래내용`·`IX 계열회사 등에 관한 사항`)은 10건 모두 같은 제목. `X`는 중목차 없이 대목차 본문에 `1. 대주주에 대한 신용공여…` 같은 문단 번호로 나옴.
  - `TABLE-GROUP` 안 `TITLE`(표 제목)은 본문 줄로 남아 `[TABLE:k]` 앞 줄에서 찾을 수 있다.
- F-14 계약 알림: `[TABLE:k]`의 k는 섹션 안 0부터, `level 0` 섹션(`COVER`·`CORRECTION`·폴백 `ALL`) 있음, 병합 셀은 값 반복.

## 알려진 한계

- 중첩 표(삼성 99·신한 40개)는 바깥 셀 텍스트로 이어 붙여 구조가 사라진다(R5 규칙대로). F-14에서 문제가 되면 별도 요청.
- `【…】` 대목차·`7-1.` 형식 제목은 순번 ID(위 9장).
- `ParsedDoc.report_nm`은 본문 `DOCUMENT-NAME`(인터페이스상 목록 이름을 받을 수 없음).
- 표본은 FY2021~FY2025 같은 서식만. 2019 이전 서식·HTML 원문은 미검증(T-71 범위 밖이면 무관).
- `results_20261207_165012.json`의 `stats`는 CORRECTION 수정 전 파싱 값(정정본 level 0 수 1)이다. 최종 통계는 `stats.json`.
