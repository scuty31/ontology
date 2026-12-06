# T-48 보고서 — SC-03 새 표본 200건 시트 (C-4)

작성 2026-12-06, programmer(sonnet). 상태 review 요청(tasks.md 상태는 바꾸지 않음 — 캔버스 허용 없음).

## 1. 착수 전 검수(캔버스 11장)
- 1~10장 빈칸·미정 없음.
- 입력 md5: `resolve_report.csv` c2aa1fb568b92a4e3d7cd95901b79978, 77,745줄 / `sc03_sheet_20261202_v022.csv` 02ffe2785971f84464acd1774d4feece (`md5sum`, `wc -l`로 확인, 캔버스와 일치).
- `git status`: 소유 파일(`sc03.py`, `eval/sc03/*_m2.*`, `tests/resolve/test_sc03_exclude.py`)에 남의 변경 없음. `sc03_sheet_20261202.csv`의 미커밋 변경은 건드리지 않음(작업 후에도 동일, md5 3622a6ae…).
- doing 중복 없음, 공유 자원 사용 없음.

## 2. 변경
- `src/kgraph/resolve/sc03.py`: `--exclude-sheet`(여러 번 가능), `apply_exclusions`, `make_sheet(exclude_rows, exclude_sheets)`, 메타 키 추가. 옵션 없으면 코드 경로·메타 동일.
- `tests/resolve/test_sc03_exclude.py`: 신규 6개 테스트.
- 산출: `eval/sc03/sc03_sheet_20261206_m2.csv`, `.meta.json`.

## 3. 규칙 구현
- 추출 전에 모집단에서 제외. (a) `(filer_id, name_raw)` 일치, (b) 그 외 `name_clean` 일치(다른 제출회사 포함). 겹치면 (a)에만 셈. 빈 `name_clean`은 제외 근거로 쓰지 않음(빈 이름 전체 제거 방지, 구현 판단).
- 메타: `excluded_sheets`(경로·md5), `excluded_by_key`, `excluded_by_name_clean`, `population_size_before_exclude`, `population_size`(제외 뒤), `unmatched_exclude_keys`.

## 4. 시트 생성(1회 실행, 재실행 없음)
명령: 캔버스 5장 명령 그대로(시드 20261206). 출력: `sheet=eval\sc03\sc03_sheet_20261206_m2.csv rows=200 population=47461 version=0.2.3+ov.1368ddae+fz.master0.9/0.05`

| 항목 | 값 |
|---|---|
| 모집단(제외 전) | 47,836 |
| 제외 후 | 47,461 (375 제외) |
| key 제외 / name_clean 제외 | 203 / 172 |
| unmatched_exclude_keys | 0 |
| 표본 행 | 200 |
| 이전 시트와 (filer_id,name_raw) 겹침 | 0 |
| name_clean 겹침 | 0 |
| resolver_version 고유값 | 1개(0.2.3+ov.1368ddae+fz.master0.9/0.05) |
| verdict / correct_entity_id / reviewer_note 빈칸 | 200 / 200 / 200 |
| DIRECTORY 비율 모집단 / 표본 | 0.2468 / 0.2450 (차 0.0018 ≤ 0.05) |

key 제외 203이 이전 시트 200행보다 큰 것은 같은 (filer_id, name_raw)가 모집단에 여러 행(서로 다른 role 외 키 중복) 있기 때문이다.

방법별: 모집단 EXACT 14,806 / UNRESOLVED 31,591 / ALIAS 1,059 / FUZZY 5 → 표본 EXACT 61 / UNRESOLVED 133 / ALIAS 6 / FUZZY 0.
출처별: 모집단 DIRECTORY 11,712 / MASTER 4,155 / 빈칸 31,594 → 표본 49 / 18 / 133.
참고: 표본에 FUZZY 0건, ALIAS 6건뿐이라 이 방법들의 정확도 추정은 약하다(층화는 candidate_source 기준).

## 5. 테스트
- `.venv/Scripts/python -m pytest -q tests/resolve -m "not neo4j and not live" -p no:cacheprovider` → 195 passed (새 6개 포함, 첫 실행에서 내 테스트 기대값 오류 1건을 수정: 같은 name_clean 행이 key 제외와 겹치지 않는 경우를 잘못 셈. 구현 결함 아님).
- 전체 `-m "not neo4j and not live"` → 758 passed, 6 skipped, 249 deselected (기준 752 + 6 신규). T-46 변경 영향 없음, 실패 0. 소요 약 9분.
- AC3: `test_no_option_unchanged`, `test_empty_exclude_equals_no_exclude_rows` + 기존 `tests/resolve` 통과.

## 6. QA 재현
```
.venv/Scripts/python -m pytest -q tests/resolve/test_sc03_exclude.py -p no:cacheprovider
md5sum data/normalized/resolve_report.csv eval/sc03/sc03_sheet_20261202_v022.csv
.venv/Scripts/python -I -c "import csv;n=list(csv.DictReader(open('eval/sc03/sc03_sheet_20261206_m2.csv',encoding='utf-8-sig')));o=list(csv.DictReader(open('eval/sc03/sc03_sheet_20261202_v022.csv',encoding='utf-8-sig')));print(len(n),len({(r['filer_id'],r['name_raw']) for r in n}&{(r['filer_id'],r['name_raw']) for r in o}),len({r['name_clean'] for r in n}&{r['name_clean'] for r in o}))"
```
시트 재생성은 D-40상 파일이 있으면 FileExistsError. 같은 결과 재현은 다른 `--out`/`--stem`으로(생성 시각 외 동일).

## 7. 사용자 검수 안내(T-49)
기존 시트와 같은 규칙: verdict 열에 O(맞음)/X(틀림, correct_entity_id에 정답 corp_code, 해소되면 안 되는 경우 UNR)/?(판단 불가, 분모 제외). 200행, 예상 3~4시간. 133행이 UNRESOLVED라 "DART에 해당 법인이 실제로 없는지" 확인이 많다. 일정은 사용자 확인(D-166 (2)). 보정 전 수치가 공식값이며 해소기·별칭 수정 금지(T-50 끝까지).

## 8. 한계·요청
- 인터페이스·스키마 변경 요청 없음. tasks.md 상태는 pm이 갱신.
