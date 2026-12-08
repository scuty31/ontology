# T-53 보고서 (F-03 M2 확장 수집)

## 1일차 (2026-12-07) — FY2024 → FY2023

- 착수 14:08 KST, 종료 14:41 KST. 실행자: programmer(Claude). 캔버스 11장 1일차 항목 기입 완료.
- `dart_usage.json`: 착수 직전 `{"date":"2026-12-02","count":11941}`(날짜 상이, u1=0) → 종료 `{"date":"2026-12-07","count":13774}`. 증가분 13,774 = 요약 `network_calls` 합(6,929 + 6,845) 일치. 다른 작업 DART 호출 0.
- `--daily-cap` = min(18000, 0+16092) = **16092**(두 연도 동일).
- dry-run(`data/work/t53/dryrun_{2024,2023}_1.json`): 각 targets 4,023, pending 4,023, `network_calls_upper_bound` 8,046, cache_hits_expected 0, usage_today 0, fits_today true. 합 16,092 ≤ 16,092, 0+16,092 ≤ 18,000.
- 실행 명령(각각 `--dry-run` 없이, 금지 옵션 없음): `.venv/Scripts/python -m kgraph.ingest.dart.ownership --year {2024|2023} --daily-cap 16092` → 둘 다 종료 코드 0, `pending=0 interrupted=False`. 로그 `data/work/t53/run_{year}_1.log`.

### 연도별 결과

| 항목 | FY2024 | FY2023 |
|---|---:|---:|
| target_size / universe_size | 4,023 / 4,023 | 4,023 / 4,023 |
| target_set_id | stock_code_all@1ed68c03 | stock_code_all@1ed68c03 |
| data(데이터 반환) | 2,906 | 2,821 |
| 013(데이터 없음) | 1,117 | 1,202 |
| errors / FAILED | 0 / 0 | 0 / 0 |
| 네트워크 호출(network_calls) | 6,929 | 6,845 |
| cache_hits | 0 | 0 |
| relation_rows = jsonl 줄 수 | 54,775 | 52,733 |
| jsonl md5 | 39bdb5097dc85421f6b93f7835109cc8 | bf92cd9be118f0f2fa4f9f34fce502be |
| `section_id`/`source_text_sha1` 키 포함 줄 | 0 / 0 | 52,733 / 52,733 (값 null) |
| models.py 커밋 / diff | 5f1113d / 변경 없음 | 5f1113d / +15줄(T-60 미커밋 수정, Evidence 선택 필드 추가 포함) |
| 시작~종료 | 14:08:16~14:27:10 | 14:27:30~14:41:50 |

- 호출 합계 13,774 ≤ 16,092. FY2023은 `otrCprInvstmntSttus` ReadTimeout 1회 재시도가 있었고 성공했다.
- FY2023 줄의 두 null 키는 캔버스 7장이 허용한 T-60 직렬화 영향이다(내용 동일). FY2024는 T-60 수정 전 import라 키가 없다. 두 연도 줄 형식이 다르므로 T-54 등 후속 소비 때 유의.
- 매니페스트 파일 md5: 2024 manifest d9f357d763778563fbfb26def15d5262 / summary e88d89cc51c3c94409480a08b14b0a9a, 2023 manifest 1b331abd19e8ad184495f8550f713b34 / summary 96f19a68e0ebf76e9296ddea3a256adc. report.json md5 2024 5ee61b58…, 2023 867aafd6….

### 불변식(`data/work/t53/check_inv.py`, 출력 `inv_{year}.txt`) — 두 연도 모두 전부 True

행 수 8,046; (corp_code, endpoint) 중복 0; hyslrSttus SKIPPED 0; 투자 SKIPPED = 최대주주 EMPTY(2024: 1,117, 2023: 1,202); NOT_TARGET 0; relation_rows 합 = jsonl 줄 수; OK 회사 수 = data_returned; data + 013 + errors = 4,023; 요약 interrupted/partial false, pending 0; error_kind_counts 에 RATE_LIMIT·DAILY_CAP·CACHE_MISS 없음(빈 객체).

### F-03 리포트 요약

| 항목 | FY2024 | FY2023 |
|---|---:|---:|
| unmapped_stock_knd | 11개 값(`0`,`180,000`,`248,400`,`270,000`,`30,000`,`45,000`,`5,126,212`,`51,000`,`60,000`,`696,000`,`81,000`) | 0 |
| unmapped_relate | 있음(회사명 포함 관계 문자열 다수, 예 `(전)임원`) | 있음 |
| reports_total / largest 0명 보고서 수 | 5,378 / 4 | 5,210 / 3 |
| largest_count_distribution | 1:2885 2:45 0:4 3:1 5:1 | 1:2797 2:46 0:3 3:1 5:1 |
| out_of_window_count (corps) | 747 (396) | 351 (193) |
| anomalies.ratio_out_of_range | 12 | 5 |
| 기타 anomalies | ditto_relate_related_party 34, ditto_stock_knd_inherited 28, unparsable_number 1 | ditto_relate_related_party 42, ditto_stock_knd_inherited 34, ditto_nm_inherited 2 |
| corps_with_actual_investment_rows | 2,418 | 2,345 |

- `report.json`·`report.md` 모두 캔버스 2장 키(`unmapped_stock_knd`, `unmapped_relate`, `reports_without_largest`, `largest_count_distribution`, `out_of_window_*`, `anomalies.ratio_out_of_range`, `ratio_out_of_range_rows`, `targets`·`data_returned`·`no_data_013`·`errors`·`relations`) 존재 확인.
- FY2023 `out_of_window_reports`에 접수일 2026-12-01(`20261201000342`)처럼 기준일 이후 늦은 공시가 포함된다(정정·재제출 가능성, 후속 판단 사안).
- FAILED 회사 목록: 없음(두 연도).

### 기존 산출물 불변

`data/work/t53/md5_before_day1.txt` / `md5_after_day1.txt`(dart_master, config yaml 2종, ownership_2022·2025 raw_relations 전부(.parts 제외 파일), manifests 전부) 대조 → 신규 2023·2024 제외 동일("MD5_UNCHANGED"). ownership_2022.jsonl 7e083d35…, ownership_2025.jsonl 52c6fef2… 3장 값 유지.

### 특이사항

- FY2024 실행 중 `dart_usage.json` 쓰기 실패 경고 3회(WinError 5, 파일 교체 중 접근 충돌 추정 — 실행 중 내가 파일을 읽은 시점과 겹침). 클라이언트가 메모리 카운터로 계속했고 최종 파일 값 = network_calls 합과 일치. 이후 실행 중에는 파일을 읽지 않았고 FY2023 경고는 0. 상한 영향 없음.
- 변경 파일: `docs/specs/T-53.md`(11장 1일차 체크), `docs/reports/t53_report.md`, `data/` 아래 신규 산출물과 `data/work/t53/` 스크립트·로그. 코드 변경 없음, 커밋 없음.

### 2일차 준비

- pm 1일차 점검 후 12장 기록 필요. 2일차 cap2 = min(18000, u2 + min(10552, 26644 − 13774)) = u2 + 10,552(N1 = 13,774, 잔여 허용 12,870).
- FY2025 E 보충 실행 시 T-60의 models.py 변경(Evidence 두 null 키)이 줄에 붙으므로 캔버스 2장 4.(a) 규칙(null 키 제거 후 비교)을 쓴다. models.py 현재 미커밋 상태이므로 2일차 시작 직전 상태를 다시 기록.

## 2일차 (2026-12-08) — FY2025 E 보충 → FY2021

- 실행 17:24:47 ~ 17:44:18 KST(`data/work/t53/run_day2.sh`, 로그 `run_2025e_2.log`·`run_2021_2.log`, 종료 코드 `rc_day2.txt` 둘 다 0, `pending=0 interrupted=False`). 실행자 programmer(Claude).
- 착수 직전 `dart_usage.json` = `{"date":"2026-12-07","count":13794}`(17:23 한 번 읽음, 날짜 상이 → u2=0). `cap2` = min(18000, 0+10552) = **10552**(두 실행 동일). N1 = 13,774.
- dry-run(`dryrun_2025e_2.json`·`dryrun_2021_2.json`): FY2025 E 상한 2,440(≤2,506, cache_hits_expected 5,518, investment_skips_expected 88), FY2021 상한 8,046. 합 10,486 ≤ 10,552.
- 명령: `--year 2025 --out-dir data/work/t53_fy2025e/raw_relations --manifest-dir data/work/t53_fy2025e/manifests --daily-cap 10552` / `--year 2021 --daily-cap 10552`. 금지 옵션 없음.
- `models.py`: 두 실행 모두 `e11c22a`, diff 없음. `src/kgraph/ingest/dart` 마지막 커밋 f5525cb(T-70, 미커밋 변경 없음).
- D-186 (가) 준수: 실행 중 `dart_usage.json`을 읽지 않음.
- D-186 (나) 대조: FY2025 E 종료 뒤 파일 `{"date":"2026-12-08","count":1432}` = 0 + network_calls 1,432 → OK. FY2021: 요약 `dart_usage_before` 1,432 → `dart_usage_after` 8,095 = 1,432 + 6,663. FY2021 종료 뒤 파일 `{"date":"2026-12-08","count":8095}`(코디네이터 허용으로 1회 읽음) = 1,432 + 6,663 → OK. `usage file write failed` 경고 0회(두 로그).
- 호출: 1,432 + 6,663 = **8,095** ≤ 10,552. T-53 누계 13,774 + 8,095 = **21,869** ≤ 26,644. 일 누계 8,095 ≤ 18,000. 기준값 13,794 중 20은 T-53 외 호출(1일차 파일값-합계 차이, 12-07분이라 오늘 무관).
- 시작 후 FAILED·RATE_LIMIT·DAILY_CAP·CACHE_MISS 0, 오류 회사 0.

### 연도별 결과

| 항목 | FY2025 E 보충(병합본, 작업 경로) | FY2021 |
|---|---:|---:|
| target_size / target_set_id | 4,023 / stock_code_all@1ed68c03 | 4,023 / stock_code_all@1ed68c03 |
| data / 013 / errors | 2,927 / 1,096 / 0 | 2,640 / 1,383 / 0 |
| network_calls | 1,432 | 6,663 |
| cache_hits | 5,518 | 0 |
| relation_rows = jsonl 줄 수 | 56,145 | 47,686 |
| jsonl md5 | 6b21f45c3e6c04f0a52ed94e28b0d9f9 | 2e6bafc0fe0e09a6d5757c10ba51d0f4 |
| section_id / source_text_sha1 키 줄 | 56,145 / 56,145 (값 null) | 47,686 / 47,686 (값 null) |
| 시간 | 17:24:47~17:31:0x | 17:31:01~17:44:18 |
| manifest md5 | 0bed81610563a47c8b12315892060e4e | 4ef8cb3e5e8035e4dd60b14500e0798a |
| summary md5 | de56c936756db3c889e3b83f9ff21b36 | df08b08273e87b9cebcf38296c887cb4 |
| report.json md5 | (작업 경로) | 9abff1b57e35ce3780b15be471d20040 |
| report.md md5 | | ac77897e42b5919680735f91622e9de8 |

산출 경로: FY2025 E = `data/work/t53_fy2025e/{raw_relations,manifests}/ownership_2025.*`, FY2021 = 공식 경로 `ownership_2021.*`.

### 불변식(`check_inv.py`, `check_inv_2025e.py`; `inv_2021.txt`·`inv_2025e.txt`) — 두 곳 모두 전부 True
행 8,046, 중복 0, hyslrSttus SKIPPED 0, 투자 SKIPPED = 최대주주 EMPTY(FY2025 E 1,096 / FY2021 1,383), NOT_TARGET 0, relation_rows 합 = 줄 수, OK 회사 수 = data_returned, data+013+errors = 4,023, 요약 interrupted/partial false·pending 0·error_kind_counts 빈 객체.

### FY2025 병합 검증(`verify_merge.py`, 출력 `verify_merge_out.txt`)
- 병합본 = corp_code 정렬 shard 이어 붙임과 같음(56,145줄). E 1,253사, Y/K/N 2,770사.
- (a) Y/K/N shard 이어 붙인 48,857줄 vs 기존 공식 `ownership_2025.jsonl`(md5 52c6fef2…): **바이트는 다르고**(null 키 2개 때문), `section_id`·`source_text_sha1` null 키만 제거한 JSON 비교는 불일치 0, 줄 수 같음 → 인정.
- (b) Y/K/N 5,540행의 status·dart_status·rcept_nos·source_rows·relation_rows·skipped_rows 차이 0 → 인정.
- (c) E relation_rows 합 7,288, 병합본 56,145 = 48,857 + 7,288 → 일치.
- 공식 경로 승격은 하지 않음(T-54).

### F-03 리포트 요약

| 항목 | FY2025 병합본 | FY2021 |
|---|---:|---:|
| reports_total / largest 0명 | 5,443 / 4 | 4,874 / 6 |
| largest_count_distribution | 1:2912 2:39 0:4 5:1 | 1:2585 2:59 0:6 3:1 5:1 |
| unmapped_stock_knd | 6개 값(`-`,`0`,`2,593,000`,`23,160`,`5,040`,`8,260`) | 3개 값(`무의결권전환주`,`보좉주`,`전환사채`) |
| out_of_window (corps) | 568 (298) | 1,037 (553) |
| anomalies.ratio_out_of_range | 3 | 2 |
| 기타 anomalies | ditto_relate_related_party 30, ditto_stock_knd_inherited 27 | ditto_relate_related_party 73, ditto_stock_knd_inherited 25, ditto_nm_inherited 5 |
| corps_with_actual_investment_rows | 2,465 | 2,214 |

report.json 키(`unmapped_*`, `reports_without_largest`, `largest_count_distribution`, `out_of_window_*`, `anomalies`, `targets`·`data_returned`·`no_data_013`·`errors`·`relations`) 두 곳 모두 존재. FY2025 병합본 unmapped 숫자형 값은 FY2024와 같은 원천 오류 유형이다(보고만, 보정 없음). FAILED 회사 목록: 없음.

### 기존 산출물 불변
`md5_before_day2.txt` / `md5_after_day2.txt` diff = 새 FY2021 5개 파일 추가뿐(dart_master, yaml 2개, ownership_2022·2025·2023·2024 jsonl·report·manifest 모두 불변). `ownership_{2022,2025}.parts/`에 2일차 시작(`day2_start.txt`)보다 새 파일 0개(`find -newer`, 확인 완료).

### 합계
- T-53 네트워크 호출: 1일차 13,774 + 2일차 8,095 = **21,869** ≤ 26,644.
- SC-02 지표(연도별):

| 연도 | targets | data | 013 | errors | 관계(줄 수) |
|---|---:|---:|---:|---:|---:|
| FY2021 | 4,023 | 2,640 | 1,383 | 0 | 47,686 |
| FY2022(T-52 기존) | 4,023 | 2,732 | 1,291 | 0 | 50,447 |
| FY2023 | 4,023 | 2,821 | 1,202 | 0 | 52,733 |
| FY2024 | 4,023 | 2,906 | 1,117 | 0 | 54,775 |
| FY2025 병합본 | 4,023 | 2,927 | 1,096 | 0 | 56,145 |

- 주석: FY2024 숫자형 stock_knd 11개 값은 원천 오류 1개 보고서(D-186 판정).
- FY2025 병합본(작업 경로) report md5: `ownership_2025.report.json` 3045876fb34c323f6426a11cc405996e, `ownership_2025.report.md` 15788bdc27107d6d9dfd86a04c45cc5a.
- 비DB 회귀(캔버스 10장 ②)는 이번에 실행하지 않았다(미실행, 코드 변경 없음).

### review 요청
T-53 전체 수집 완료. `docs/specs/T-53.md` 11장 2일차 항목 기입 완료. 상태 `review` 전환(tasks.md는 pm이 편집 중이라 고치지 않음)과 GPT 교차 QA(캔버스 9장)를 요청한다. 남은 분량 없음.
