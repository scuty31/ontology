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
