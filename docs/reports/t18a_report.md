# T-18a 보고서 (F-03, D-80 전처리 + 산출물 재생성)

2026-12-02, programmer. 상태: tasks.md T-18a `review`.

## 1. 변경 파일
- `src/kgraph/ingest/dart/ownership.py`
  - `ShareClassMap`·`HolderRoleMap`: yaml `ditto_marks`(공백 제거 후 완전 일치, `is_ditto()`), `HolderRoleMap.fallback_first_row`(`fallback_first_row_if_none`) 로더 반영. yaml 은 수정하지 않음.
  - `to_raw_relations`(최대주주현황): 같은 rcept_no 안 앞 행 승계 상태로 (a) nm ditto -> 앞 행 nm·relate 승계, (b) stock_knd ditto -> 앞 행 원문 stock_knd(분류·빈도표 모두 승계한 원문으로 집계), (c) relate만 ditto -> RELATED_PARTY(`holder_relation_raw`는 ditto 기호 그대로), (d) nm이 주식 종류 단어(보통주·보통주식·우선주·우선주식·종류주식, 공백 제거) -> skip 사유 `column_shift`, (e) 보고서 단위로 LARGEST 0명이면 첫 행 주주 fallback(지분율 최댓값이 보고서 최댓값과 같을 때만, 지분율 없으면 미적용). 첫 행이 ditto면 승계할 값이 없어 원문 그대로(anomaly `ditto_nm_first_row`).
  - `OwnershipTally.largest_inferred`(fallback 적용 목록), 리포트 키 `largest_inferred_reports` + md 절. 남은 0명은 기존 `reports_without_largest`.
  - anomalies 카운트 추가: `ditto_nm_inherited`, `ditto_stock_knd_inherited`, `ditto_relate_related_party`, `ditto_nm_first_row`.
  - `CacheOnlyClient`(DartClient 캐시 레이아웃을 읽기만 함, 캐시 없으면 `DartApiError`, 네트워크·사용량 없음), CLI `--from-cache`(= restart + 캐시 클라이언트; API 키 불필요한 경로).
- `tests/ingest/test_ownership_d80.py`(신규, 17건), `tests/ingest/test_ownership.py`(기존 1건: fallback 비활성 맵으로 0명 보고서 테스트 유지).

## 2. 재생성 전후 (캐시 재생성, DART 호출 0)
`data/cache/dart_usage.json` 전 `{"date":"2026-12-02","count":11941}` -> 후 동일.

| 항목 | FY2025 전 -> 후 | FY2022 전 -> 후 |
|---|---|---|
| 대상/데이터/013/오류 | 2770/2710/60/0 (동일) | 4023/2732/1291/0 (동일) |
| RawRelation (`wc -l`) | 48,865 -> 48,857 | 50,447 -> 50,447 |
| 보고서 수 | 5,077 -> 5,076 | 5,052 (동일) |
| LARGEST 0명 보고서 | 138 -> 2 | 152 -> 4 |
| fallback 적용(`largest_inferred_reports`) | 67 | 89 |
| 최대주주 보고서 LARGEST 인원 분포 | {1:2566, 0:138, 2:32, 5:1} -> {1:2700, 2:33, 0:2, 5:1} | {1:2556, 2:49, 0:152, 3:1, 5:1} -> {1:2701, 2:52, 0:4, 3:1, 5:1} |
| stock_knd 미적용 행 | 92 -> 8 (+ column_shift 8 = 16) | 116 -> 1 |
| 미적용 stock_knd 값 | `-`,`0`,`2,593,000`,`23,160`,`5,040`,`8,260` | `-` |
| relate 미적용 종류 | 856 -> 794 | 799 -> 751 |
| skipped | total 8245, empty_name 550, column_shift 8 | total 8319, empty_name 702 |
| ditto 처리 | stock_knd 27, relate-only 30 | stock_knd 36, relate-only 42, nm 6 |
| 기한 밖 접수 | 532 (동일) | 684 (동일) |

## 3. architect 재계산과 비교
- LARGEST 0명 138->2, 152->4, FY2022 미적용 116->1, ditto 건수(27·36·6)는 그대로 재현.
- **미적용 FY2025 16행**: 재생성 후 리포트에는 8행만 남는다. 나머지 8행은 column_shift 보고서(01540453)의 행으로, 주주명이 주식 종류 단어라 건너뛰어 stock_knd 빈도표에서 빠졌다(8 + 8 = 16). 테스트는 이 합으로 검증.
- **fallback 적용 FY2025 67건**(architect 68). 해당 column_shift 보고서가 건너뛴 뒤 최대주주 행이 하나도 없어 보고서 자체가 사라져(보고서 5,077 -> 5,076, 해당 corp의 hyslrSttus 보고서 0건) fallback 대상에서 빠진 1건으로 판단한다. 0명 138->2는 그대로 맞는다. (직접 대조는 아니고 위 정황에 근거한 추정이다.)
- FY2022 fallback 89는 architect 값과 같다.

## 4. 테스트
`.venv/Scripts/python -m pytest -q tests/ingest tests/common -m "not neo4j and not live" -p no:cacheprovider` -> **409 passed, 1 deselected**.
- 부록 A.2·B.2 값, ditto 3종(+ 보고서 경계·첫 행), column_shift, fallback 적용/미적용(최대 지분 아님·이미 LARGEST·플래그 off·지분율 없음), `CacheOnlyClient`(캐시 없으면 호출 대신 오류, 이미 끝난 회사도 재생성), `--markets` 필터 `_listed_corp_codes` 1건, 재생성 산출물 수치 재현(0명 2·4, 미적용 16·1) 포함. 마지막 테스트는 재생성 산출물이 없으면 skip.

## 5. 알려진 한계·확인 요청
- nm ditto 행의 `holder_relation_raw`는 승계한 앞 행 relate 원문("본인" 등). spec 2.7은 relate 원문 보존이라 했으나 nm ditto 행에서는 "승계"가 우선이라 판단. 다르게 원하면 알려 달라.
- 첫 행 = 건너뛰지 않고 실제 생성된 첫 행(합계·빈 이름·column_shift 행 제외)으로 해석.
- 재생성은 FY2022 4분 이상(캐시 파일 읽기만, 호출 없음).
- 인터페이스 변경 요청 없음. 스키마 변경 요청 없음. 소유 외 파일(resolve, 02_features)은 건드리지 않음. commit 하지 않음.


## T-18b (F-03 리포트 보완, 2026-12-02, programmer)

### 변경
- `src/kgraph/ingest/dart/ownership.py`
  - `largest_inferred_reports` 원소: `{corp_code, rcept_no, holder_name}` (holder_name = fallback으로 LARGEST가 된 첫 행 주주 원문명).
  - `column_shift_reports` 신설: `{corp_code, rcept_no, skipped_rows}` 목록(보고서별 건너뛴 행 수). `OwnershipTally.column_shift`로 집계·병합, md 리포트에 절 추가.
  - (선택) 첫 행이라 승계 못 한 stock_knd ditto를 anomaly `ditto_stock_knd_first_row`로 카운트(동작은 종전과 같이 원문 그대로 -> OTHER 미적용). 실데이터 FY2025·FY2022 모두 0건.
- `tests/ingest/test_ownership_d80.py`: holder_name 단언 갱신, 첫 행 ditto anomaly, column_shift 보고서 목록(보고서별·병합), report json/md 반영 테스트 추가.

### 재생성 (DART 호출 0)
- 임시 경로(scratchpad)에 `--from-cache --out-dir`로 생성. `data/cache/dart_usage.json` 전후 동일(`{"date":"2026-12-02","count":11941}`).
- md5 비교: FY2022 `9cb36f38218fcb66641f64c9b5ff6237` 동일. FY2025 `aa79a71803f6b458b8933f2de708b643` 동일 -- 단 **`--markets KOSPI,KOSDAQ,KONEX`(2,770사)로 실행해야** 동일. 필터 없이 실행하면 4,023사(캐시 미스 1,220 error, 48,905행)가 되어 md5가 달라진다(원인 확인 후 필터 포함 재실행).
- jsonl은 교체하지 않고 `ownership_{2025,2022}.report.{json,md}`만 교체. 교체 후 현행 jsonl md5 불변 확인.
- 새 수치: FY2025 `largest_inferred_reports` 67건(전부 holder_name 포함), `column_shift_reports` 1건(01540453, 건너뛴 행 8 = skipped.column_shift 8과 일치). FY2022 89건, column_shift 0건.

### 테스트
`.venv/Scripts/python -m pytest -q tests/ingest tests/common -m "not neo4j and not live" -p no:cacheprovider` -> 466 passed, 1 failed, 1 deselected. 실패 1건은 QA 소유 `tests/ingest/test_ownership_qa.py::test_fallback_requires_first_emitted_row_and_max_ratio`(169행): `t.largest_inferred == [{"corp_code","rcept_no"}]` 완전 일치 단언이라 holder_name 추가로 깨짐. 규칙상 수정하지 않음 -> qa-tester가 `"holder_name": "김가상"` 추가로 갱신 필요(코드 결함 아님).

### 한계·요청
- 인터페이스/스키마 변경 요청 없음. commit 안 함.
