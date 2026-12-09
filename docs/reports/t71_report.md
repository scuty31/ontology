# T-71 결과 보고서 — F-05 유니버스 원문 수집 (실행 1 멈춤 -> D-250 개정 1 재개 완료, review 요청 가능)

작성: programmer(Claude), 2026-12-09. 캔버스 `docs/specs/T-71.md`(D-247, 개정 1 D-250).

## 1. 실행 개요
- 코드: `src/kgraph/ingest/dart/universe_docs.py`(수집 CLI), `doc_check.py`(대목차 검사). 테스트 `tests/ingest/test_universe_docs.py`(23)·`test_doc_check.py`(6).
- 입력: `m2_universe.json` md5 `44574813…`, 455사 x [2023, 2024, 2025], 목록 `bgn_de=20230101`·`end_de=20261209`(요약 `list_end_de` 고정 재사용 — 12-09 이후 접수된 정정은 보지 않음)·`pblntf_ty=A`.
- 명령: `python -m kgraph.ingest.dart.universe_docs --daily-cap 2200`(구간 1·2 모두 같은 명령). `filings.py` 변경 0.
- 구간 1(15:25:54~16:09:16 KST): 누적 실패 20건에서 멈춤(전부 `[첨부정정]`의 `014`). 구간 2(16:18:04~16:28:19 KST): 개정 1(R4-b `[첨부정정]` 후보 제외·R11 재선택) 적용, 정상 종료.

## 2. DART 기록
| 구간 | 시각(KST) | u 시작->끝 | --daily-cap | 호출(로그 합) | usage 증가분 | 멈춤 |
|---|---|---|---|---|---|---|
| dry-run | 15:25 | 0 | - | (최대 1,820 = 목록 455 + 원문 1,365) | 0 | - |
| 1 | 15:25:54~16:09:16 | 0 -> 1,436 | 2,200 | 1,436(목록 455·원문 981) | 1,436 | 누적 실패 20 |
| 2 | 16:18:04~16:28:19 | 1,436 -> 1,827 | 2,200(= min(18000, 1436 + 2200 - 1436)) | **391**(목록 0·원문 391) | 391 | 없음 |
- **T-71 누계 1,827회 <= 2,200**, 그날 누계 1,827 <= 18,000. 모든 호출 1회 시도(재시도 0). 예상 391회와 정확히 일치.

## 3. 매니페스트 요약 (1,365행, `status` 합 = 1,365)
| 연도 | OK | NOT_FOUND | FAILED | SKIPPED |
|---|---|---|---|---|
| 2023 | 446 | 9 | 0 | 0 |
| 2024 | 453 | 2 | 0 | 0 |
| 2025 | 455 | 0 | 0 | 0 |
| 합 | **1,354** | 11 | **0** | 0 |
- OK 1,354 = T-65 대리값(446·453·455 = 1,354)과 **차이 0**. NOT_FOUND 11건은 전부 `NO_ANNUAL_REPORT`(삼성에피스홀딩스 FY2023·2024, 삼양바이오팜 FY2023·2024, 성우·삼양엔씨켐·에이치디현대마린솔루션·SK이터닉스·에이치에스효성·한화비전·지에스피앤엘 FY2023 — 신설·분할). `ATTACH_CORRECTION_ONLY` 0건.
- 정정본 388(29%, `[기재정정]`·`[첨부추가]`), 폴백 0, 문서 평문 글자 수 중앙 85,009·최대 674,315.
- 층별 OK 문서: 집단 1,089 / 건설 179 / 2차전지 86.
- 요약 `attach_correction_excluded`: 33건(prev_status FAILED 20·SKIPPED 10·OK 3). 행별 목록은 요약 파일.

## 4. 대목차 검사(R8) — 1,354건 전수
MATCH **1,354**, MISMATCH 0, NA 0. (구간 1의 MISMATCH 3건은 `[첨부정정]` 본문이었고 재선택으로 해소.) 상세 `documents_m2.toc_check.json`.

## 5. E1 추가 조건(개정 1) 결과
- 매니페스트·rcept_list의 `[첨부정정]` 접수 **0건**. 제외 건수 33 >= 33.
- 구간 1 로그(문서 수집 966행) 대조: 제외 33행을 뺀 **비첨부 OK 963행의 `rcept_no` 불변 963/963**(변경 0).
- FAILED 0, SKIPPED 0. `OK` 1,354행 모두 `docs/{rcept_no}.json` 존재·`parsed=true`. rcept_list 1,354줄(중복 없음) = OK·parsed 수. 잘못 OK였던 3건의 JSON 삭제·toc_check 제거 완료(원문 ZIP 캐시 유지). `docs/` 폴더 1,359개 = 1,354 + T-70 표본 중 유니버스 밖 5개.
- 실패 목록: 없음.

## 6. 테스트 결과
- 신규 `pytest -q tests/ingest/test_universe_docs.py tests/ingest/test_doc_check.py -m "not neo4j and not live" -p no:cacheprovider` -> **29 passed**(U1~U9 포함: U8 제외 규칙 3, U9 재개 재선택 1).
- 착수 시 비DB 기준선(새 파일 추가 전): 1039 passed, 11 skipped, 274 deselected, 실패 0.
- 완료 후 비DB 고정 명령: **1068 passed, 11 skipped, 274 deselected, 실패 0**(1039 + 29). `tests/common/test_config_qa.py` 포함 통과.

## 7. 키 비노출
수집 캐시(list·document)·`data/normalized/docs/`·`data/work/t71/`·`documents_m2.*`·픽스처·알림·캔버스·보고서 총 5,030개 파일에 실제 키 값 포함 파일 **0건**(파이썬 안 `in` 비교, 건수만). 새 소스·테스트·픽스처에 40자리 16진수 리터럴 0건.

## 8. T-74·T-80 입력
- `documents_m2.rcept_list.txt` 1,354줄(전부 OK·parsed, 폴백 0). 매니페스트 행의 (`rcept_no`, `corp_code`, `corp_name`, `report_nm`, `rcept_dt`, `pblntf_ty`)가 `FilingMeta` 계약.
- 층별 OK 문서: 집단 1,089·건설 179·2차전지 86.

## 9. 알려진 한계
- 목록은 2026-12-09 기준 캐시 고정(`list_end_de`), 이후 접수된 정정은 반영 안 됨.
- 누적 실패 계수는 실행 구간마다 0에서 시작.
- 대목차 검사는 로마 숫자 TITLE 정규식 기준(금융업 등 다른 서식은 이번 유니버스에서 없음 — 1,354건 전부 12개 대목차).
