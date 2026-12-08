# T-64 보고서 — F-07 공정위 기업집단 실수집 (2026-12-08, programmer/Claude)

상태 review 요청. 코드 수정 0, 캔버스 11장 체크 완료.

## 1. 실행 개요
- 지정년월 6개: 202105·202205·202305·202405·202505·202605 (R1 일치).
- 코드 `src/kgraph/ingest/ftc/groups.py` 최종 커밋 aec47c5, md5 9e352fbd1a73b337e1fb93065b684c0a(3장과 동일, 미수정). 설정 md5 e631b79f..., dart_master 1ed68c03..., corpCode ZIP df24c309..., alias_overrides 16b21d8c...(전부 3장과 동일).
- 해소기 RESOLVER_VERSION = "0.2.3"(재해소 없음, 수집 CLI 내부 해소 1회).
- 명령: `python -m kgraph.ingest.ftc.groups --since-year 2021 --max-calls 1300 --out-dir data/normalized/ftc` (exit 0).

## 2. 실행 기록
- dry-run: estimated_requests 1207, assumed_months 6 (가정 범위 내).
- 실행 20:03~20:04 KST (자원 알림 `docs/claude_gpt/2026-12-08_T-64_claude.md`).
- u = 0(파일 date 2026-12-07이라 오늘 아님), `--max-calls` = 1300, u' = 517 (`ftc_usage.json` {"date":"2026-12-08","count":517}).
- 로그·매니페스트 attempts 합 = 517 = u' - u (R9 일치). publicYmList 1회는 T-62 캐시 적중(attempts=0). 구성: 집단 목록 6 + 소속 511(71+76+82+88+92+102).
- 상태: OK 517, FAILED 0, SKIPPED 0, EMPTY 0, NOT_TARGET 0. 지정년월 x 엔드포인트 FAILED 전부 0. `row_count_mismatches` = [].

## 3. AC 1 대조
| 년월 | 집단 수 API totalCount | 목록 rows | 출력 distinct dst_id | Σ sumCmpnyCo | Σ 소속 totalCount | Σ 출력 행 | 보도자료 |
|---|---|---|---|---|---|---|---|
| 202105 | 71 | 71 | 71 | 2612 | 2612 | 2612 | 미확인 |
| 202205 | 76 | 76 | 76 | 2886 | 2886 | 2886 | 미확인 |
| 202305 | 82 | 82 | 82 | 3076 | 3076 | 3076 | 미확인 |
| 202405 | 88 | 88 | 88 | 3318 | 3318 | 3318 | 미확인 |
| 202505 | 92 | 92 | 92 | 3301 | 3301 | 3301 | 미확인 |
| 202605 | 102 | 102 | 102 | 3539 | 3539 | 3539 | 미확인 |

- (b) 집단별 sumCmpnyCo = 소속 totalCount = rows = 출력 행: 전 년월 전 집단 불일치 0건(`check_result.txt`, 집단별 비교).
- GRP 엔터티 수(6개 년월 합집합) 109.
- R4 보도자료: 이 세션에 웹 열람 수단이 없어 **미확인**(R3만으로 판정). pm이 확인이 필요하면 별도.
- 불일치 집단: 없음.

## 4. AC 2 해소율
총 소속 행 18,732. 방법별(report.json): CORP_REG_NO 2,226 (11.9%), EXACT 14,302 (76.4%), ALIAS 192 (1.0%), UNR 2,012 (10.7%), FUZZY 0. 해소 행 합 16,720, 상장(stock_code) 해소 행 2,251, duplicate_corp_reg_no 0. 법인등록번호 2건 이상 일치 건수는 report.json에 항목이 없어 미산출. 방법별 년월 분해도 출력에 저장되지 않아(재해소 금지) 년월별은 해소/UNR만 적는다.

| 년월 | 소속 행 | 해소 | UNR | UNR % | 상장 해소 행 | 상장 distinct corp |
|---|---|---|---|---|---|---|
| 202105 | 2612 | 2217 | 395 | 15.1 | 321 | 320 |
| 202205 | 2886 | 2462 | 424 | 14.7 | 339 | 338 |
| 202305 | 3076 | 2714 | 362 | 11.8 | 373 | 372 |
| 202405 | 3318 | 3005 | 313 | 9.4 | 399 | 399 |
| 202505 | 3301 | 3043 | 258 | 7.8 | 398 | 398 |
| 202605 | 3539 | 3279 | 260 | 7.3 | 421 | 420 |

(년월 합 해소 16,720 = 전체 해소, 상장 합 2,251 = report.json resolved_listed.)

202605 집단별 상장 계열사 상위 10: 에스케이(K1000050) 22, 삼성(K1000032) 18, 한화(K1000082) 13, 현대백화점(K1000087) 13, 현대자동차(K3000027) 12, 엘지(K1000051) 12, 엘에스(K3000062) 12, 롯데(K1000027) 11, 효성(K1000086) 11, 지에스(K3000076) 9.

## 5. AC 3 출력 검사
명령 `python -I data/work/t64/check_outputs.py` (결과 `data/work/t64/check_result.txt`): violations {} (근거 endpoint·doc_locator, 관계 basis_date == disclosed_at == 지정년월 1일, method STRUCTURED_API, props {}, rel_type, evidence 참조, GRP ID·group_category 전부 위반 0). group_category UNKNOWN 0건 (DISCLOSURE_SUBJECT 59, CROSS_SHAREHOLDING_RESTRICTED 50). missing_group_codes 0, missing_controlling_person_names 0, report.json skipped_year_only_values 10(CLI가 건너뛴 연도만 값, 정보).

## 6. 산출물 (data/normalized/ftc/, git 제외 확인)
| 파일 | 행 | md5 |
|---|---|---|
| entities/ftc.jsonl | 4,878 | 09a4827318be4c370f6247f7b9deed69 |
| relations/ftc.jsonl | 18,732 | 252933b941f38e93d53f439094becf01 |
| evidence/ftc.jsonl | 18,732 | 023b15dff5e76e1c53be6483b1e8d23f |
| manifests/ftc.jsonl | 517 | 0995fd0303b6f2f1d0a50656955a2eb4 |
| summary.json | - | b09beb259c4b389396433d3837f9aa64 |
| report.json | - | 9078bcd7af4df66ad69d3c314e27bde9 |

참고: 관계 src 5,235 distinct 중 466은 dart_master 엔터티(ftc 엔터티 파일에는 마스터 밖 4,769 ORG + GRP 109만 있음).

## 7. T-65·T-81 입력
- 년월별 상장 계열사 distinct corp 수: 320 / 338 / 372 / 399 / 398 / 420 (4장).
- 202605 상장 계열사 corp_code 목록: `data/work/t64/listed_202605_corp_codes.json`(420개).

## 8. 키 비노출
키 값(원문·URL 인코딩 2종)을 값 출력 없이 `in` 비교: 산출물·작업자료·캔버스·알림 12개 파일에서 0건. `ServiceKey=` 문자열은 캔버스의 금지사항 문구 1곳뿐(값 없음). 로그에는 키 파라미터 없음.

## 9. 기타
- 변경 파일: `docs/specs/T-64.md`(11장), `docs/claude_gpt/2026-12-08_T-64_claude.md`, 이 보고서. 코드 diff 0. tasks.md·status.md·decisions.md 미수정.
- 한계: R4 보도자료 미확인, 방법별 년월 분해·법인등록번호 2건 일치 수 미산출(CLI 출력에 없음).
