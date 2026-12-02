# PM 점검 보고 — 2026-12-02 오후 점검 2 (D-85)

- 작성: pm. 갱신 문서: `docs/tasks.md`(T-13·T-17b·T-18·T-18a·T-19 done, T-18b 신설, T-20a·T-23·T-30·T-35 비고, W4 웨이브), `docs/status.md`(1~6장), `docs/decisions.md`(D-85)
- 규칙: Neo4j 테스트 미실행(T-14b·T-21 사용 중), commit 없음, `.env` 미열람, 코드 수정 없음

## 1. pm 직접 확인 (증거)

| 확인 | 결과 |
|---|---|
| `.venv/Scripts/python -m pytest -q tests/ingest tests/common -m "not neo4j and not live" -p no:cacheprovider` | **465 passed, 1 deselected** (72.5s) — T-19 보고와 일치 |
| `.venv/Scripts/python -m pytest -q tests/resolve tests/common -m "not neo4j and not live" -p no:cacheprovider` | **394 passed** (6.1s) — T-20a 보고와 일치 |
| `data/cache/dart_usage.json` 테스트 전후 | `{"date": "2026-12-02", "count": 11941}` 불변 |
| `wc -l ownership_{2025,2022}.jsonl` | 48,857 / 50,447 (17:08·17:14 재생성본) |
| `ownership_{2025,2022}.report.json` | `largest_inferred_reports` 67·89, `reports_without_largest` 2·4, `skipped_rows` FY2025 `column_shift` 8 |
| `largest_inferred_reports` 원소 | `{corp_code, rcept_no}`만 — **지정 주주명 없음** |
| column_shift 보고서 목록 | json에 키 없음, md에는 `skipped` 건수 한 줄뿐 — **목록 없음** |
| `docs/02_features.md` | v0.2.3, `candidate_source`(585행), 출처 구분 키(272·712행), F-03 D-80 완료 조건(490~493행), `dart_directory.jsonl`(596·637행) |
| `docs/01_prd.md` 3행 | 버전 표기 `v0.1.2`, 괄호 안 이력에 `v0.1.3` — **표기 불일치** |

## 2. 판정

### 2.1 F-03 묶음 — T-13·T-18·T-18a·T-19 **done**
- T-19 PASS: AC 13항 충족, 실데이터 전 최대주주 보고서(2,736·2,759) 독립 재계산 불일치 0, DART 0. pm 재실행 일치.
- T-19의 T-18a 판단 2개(nm ditto 행 relate 승계, fallback "첫 행" = 생성된 첫 행) 수용. 근거는 QA 독립 스캔(실데이터 차이 0건).
- **잔여 → T-18b 신설(sonnet, todo)**: 02_features v0.2.3 F-03 완료 조건(492행)의 "지정된 주주명"과 "column_shift 보고서 목록"이 산출물에 없다. T-17b가 T-18a 배정 이후 추가한 조건이고 T-18a 행 지시 (a)~(e)는 모두 충족했으므로 T-18a는 done, 잔여는 분리. jsonl은 바뀌면 안 되므로 임시 경로에서 재생성하고, md5가 같은지 확인한 뒤 report만 교체한다(T-30 입력 보호). T-30 비차단, T-34 전 완료.
- 경미 이슈 3건:
  | # | 처리 |
  |---|---|
  | 1 01540453 열 어긋남(1사 최대주주 행 소실) | M1 수용(1/2,770사, D-80 규칙대로). 복구 규칙 여부는 **T-35 후보**(architect) |
  | 2 매핑 2.7-1 문구 | **T-23 추가 항목 (5)**: 2.7-1 "원문 기호 그대로"는 relate만 ditto인 행에 한함 + yaml fallback "API 응답 첫 행" 문구 정리. 코드 변경 없음 |
  | 3 첫 행 stock_knd ditto | T-18b 선택 항목(anomaly 카운트). 실데이터 영향 0 |

### 2.2 T-17b — **done**, D-84 ±5%p **수용**
- 02_features v0.2.3·PRD SC-03 내용 확인. T-20a가 같은 필드명(`candidate_source`)과 옵션(`--no-share-class-from-name`)으로 구현했다.
- ±5%p 수용 이유: T-20a는 기본으로 층화 비례 배분(결정론)을 하고, ±5%p는 넘으면 오류로 멈추는 가드로만 쓴다. 표본 시험 차이는 0.2%p였다. 층화를 필수로 올려도 얻는 것이 없다.
- 남은 1건: PRD 3행 버전 표기(v0.1.2 → v0.1.3). planner가 1줄을 고치는 것이 **커밋 C11의 조건**이다.

### 2.3 T-20a — **review 유지**, T-30 **착수 가능**
- QA는 T-31. pm 재실행 394 passed.
- T-30 의존: T-19 **done**, T-20·T-20a **review**. tasks 3장 W6 시작 조건("F-03 done(T-19) + T-20·T-20a review")과 같아서 충족이다. F-08 QA는 실데이터 해소 뒤에 T-31이 하도록 설계돼 있다.
- T-30 비고에 착수 지시 11항을 적었다. opus, 입력은 T-18a 재생성 jsonl(48,857·50,447행)이고 T-16 표본은 쓰지 않는다. 해소기 0.2.0 기본값을 쓰고, SC-03 주/참고 수치는 `--no-directory` 별도 실행으로 출력 경로를 나눠 낸다. 시트는 층화 200건, 보고서는 `docs/reports/t30_report.md`.
- T-20a 후속:
  - RawRelation 원천 행 다이제스트: **M1에는 넣지 않는다**(D-85). 차이가 나는 행은 값이 0/None인 행뿐이고, 값이 있는 행은 강윤근 1행으로 architect 수치와 같다. 영향은 `source_row_count`에 그친다. T-30에서 값 있는 완전 중복 행이 더 나오면 T-35에서 다시 본다.
  - `same_person_indistinct`: T-30 지시 ⑧로 넣었다. architect 수치(FY2025 1·FY2022 5)와 비교하고, 크게 다르면 원문 5건과 함께 보고한다.

## 3. 진척

- M1 작업 done **23 / 49 (47%)**, 이전 18/48(38%). 이번 점검에서 T-13·T-18·T-18a·T-19·T-17b가 done이 되었고 T-18b를 신설했다.
- review 3(T-14b, T-20, T-20a). T-21은 진행 중(보드상 todo). blocked 0. 2회 이상 반려된 작업 0.
- M1 DoD 0/9. 판정은 T-34·T-38·T-39에서 한다.

## 4. 커밋 계획 추가 (status.md 6장)

순서: **C9 → C10 → C11 → C7**. C8은 T-14b done 뒤. C1~C6은 완료(79c7776까지).

| # | 파일 | 메시지 |
|---|---|---|
| C9 | `src/kgraph/ingest/dart/ownership.py`, `tests/ingest/test_ownership.py`, `tests/ingest/test_ownership_d80.py`, `tests/ingest/test_ownership_qa.py`, `docs/reports/t18_f03_full_collection.md`, `docs/reports/t18a_report.md`, `docs/qa/T-19.md` | `T-13/T-18/T-18a/T-19 done: F-03 D-80 preprocessing (ditto, column_shift, LARGEST fallback), cache regeneration with 0 DART calls, QA PASS (D-80, D-85)` |
| C10 | `src/kgraph/resolve/{__main__,names,relations,report,resolver,sc03}.py`, `tests/resolve/test_relations.py`, `tests/resolve/test_resolver.py`, `tests/resolve/test_t20a.py`, `docs/reports/t20a_report.md` | `T-20a (review): F-08 share_class from name by default, fuzzy pool master, candidate_source, same-name person split, merge fixes (D-75..D-79, D-84)` |
| C11 | `docs/01_prd.md`, `docs/02_features.md`, `docs/reports/t17b_report.md` | `docs(plan): T-17b done - features v0.2.3, PRD v0.1.3 for ontology v0.1.2 (D-84, D-85)` (PRD 3행 수정 뒤) |
| C7 | `docs/tasks.md`, `docs/status.md`, `docs/decisions.md`, `docs/reports/daily/2026-12-02_plan.md`, `docs/reports/daily/2026-12-02_handover_from_day1.md`, `docs/reports/pm_2026-12-02_midday.md`, `docs/reports/pm_2026-12-02_afternoon.md` | `pm: day-2 afternoon - F-03 done (T-13/T-18/T-18a/T-19), T-17b done, T-18b added, T-30 go, commit plan (D-81..D-85)` |

- 제외(진행 중): T-14b `src/kgraph/query/service.py`, `tests/query/test_service_cq.py`, `tests/query/test_service_qa.py`, `docs/reports/t14b_report.md` / T-21 `src/kgraph/query/paths.py`, `tests/query/test_paths.py`. 네 커밋 뒤 `git status --porcelain`에는 이 6개만 남아야 한다.
- C9는 T-18b 착수 전에, C10은 T-30이 resolve 코드를 고치기 전에 커밋해 기준선을 남긴다. 커밋마다 6.2 키 검사를 한다.

## 5. 다음 실행 (우선순위 순)

0. 오케스트레이터: planner가 PRD 3행 1줄 수정 → C9 → C10 → C11 → C7
1. programmer(**opus**) **T-30**: 실데이터 해소 + SC-03 시트. 임계 경로다. 이어서 qa-tester(opus) T-31 → 사용자 T-32
2. qa-tester **T-14b** 짧은 재확인(Neo4j) → pm done → C8 → T-21 neo4j 테스트
3. programmer(sonnet) **T-18b**: T-30과 병렬로 진행하고 jsonl은 교체하지 않는다
4. programmer **T-21** 계속 → T-22
5. programmer + integrator **T-09a**: T-34 전 필수. Neo4j를 쓰므로 2·4와 시간을 나눈다

## 6. 사용자 확인 필요

- 결정이 필요한 사항은 없다.
- 참고: 01540453 1사의 FY2025 최대주주 행 소실을 M1에서 수용했다. 이견이 있으면 T-35 대신 지금 architect 작업으로 올린다.
