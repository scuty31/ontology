# 상태 보고 (status)

- 마지막 점검: 2026-12-02 밤 (pm — 2일차 마감 판정 D-88: done 12건, T-09a doing, SC-03 시트 0.2.2 재생성, 후속 5행 신설). 이전: 오후 점검 2(D-85)
- 현재 마일스톤: **M1 — 최소 그래프 + 경로 탐색** (LLM·UI 없음)
- 작업 보드: `docs/tasks.md` (M1 작업 54개: T-01~T-41 + T-07a·T-07b·T-09a·T-14b·T-17b·T-18a·T-18b·T-20a·**T-21a·T-24a·T-30a·T-31a·T-31b**)

## 1. 진척

| 구분 | 값 | 근거 |
|---|---|---|
| M1 작업 done | **35 / 54 (65%)** | 이번 추가 12건(D-88): T-14b, T-18b, T-20, T-20a, T-21, T-22, T-24, T-25, T-26, T-27, T-30, T-31. 이전 점검 23/49(47%) |
| doing | 1 | T-09a(QA 재검증 FAIL → GPT가 tests/infra 기대값 수정 중) |
| review | 1 | T-28(GPT, QA T-29 미실시) |
| todo | 17 | 신설 5(T-21a·T-24a·T-30a·T-31a·T-31b) + T-23, T-29, T-32~T-41 |
| blocked | 0 | 반려 2회 이상 작업 없음(T-09a 반려 1회째) |
| M1 DoD 충족 | 0 / 9 | `docs/03_milestones.md` M1 DoD 미체크. 판정은 T-34·T-38·T-39 |
| 온톨로지 검증 | 통과 (v0.1.2) | pm 재실행 2026-12-02 오후. 이번 미실행(`ontology/neo4j_mapping.md` D-87 문구 변경만, TTL 변경 없음) |
| 테스트(비Neo4j) | 통과 | **pm 재실행 2026-12-02 밤**: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → **705 passed, 248 deselected**(56.2s), 경고 1(Starlette TestClient 사용 중단, 테스트 한정). T-09a QA 재검증의 비Neo4j 수치(705)와 같음 |
| 테스트(Neo4j) | QA 결과 근거(pm 미실행) | tests/query service 123 passed(T-14b), paths 71 passed(T-22), tests/api·eval 통과(T-25·T-27), tests/store·infra 74 passed·1 failed(T-09a) |
| 알려진 실패 | 1 | `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`(`assert 15 == 10`) → T-09a integrator 몫(GPT 수정 중) |
| F-00 / F-01 / F-02 | done | T-03·T-04 / T-07·T-08(+a·b) / T-11·T-12 |
| F-03 지분 수집 | **done**(T-13·T-18·T-18a·T-18b·T-19) | T-18b로 v0.2.3 완료 조건 잔여(지정 주주명·column_shift 목록) 충족 |
| F-08 엔터티 해소 | **done**(T-20·T-20a·T-30·T-31) + 후속 T-30a·T-31a·T-31b | 해소기 0.2.2: 98,912관계(48,669/50,243), 중복 0, 피출자 해소율 34.63%(no-dir 8.91%). SC-03 판정은 T-32·T-33 |
| F-09 GraphLoader | done + **T-09a doing** | T-34 전 필수 |
| F-11 GraphService | **done**(T-14·T-15·T-14b) | CR-11 출처 구분 키 반영 |
| F-12 PathFinder | **done**(T-21·T-22) + 명세 보완 T-21a | SC-05 성능은 T-38 이월 |
| F-22 REST API | **done**(T-24·T-25, GPT 구현) + 경미 T-24a | 8 엔드포인트, OpenAPI = 0.4절 모델 |
| F-28 골든 하네스 | **done**(T-26·T-27, GPT 구현) | 실데이터 골든 T-36 |
| F-32 실행 환경 | T-28 review(GPT), T-29 todo | T-29는 T-09a 뒤 |

### 실데이터 현황
| 항목 | 값 | 근거 |
|---|---|---|
| Entity(종목코드 보유 법인) | 4,023 (Y 828 / K 1,834 / N 108 / E 1,253) | `data/normalized/entities/dart_master.jsonl` |
| SC-01 분모(D-61) | Y/K/N 2,770 | D-61 |
| F-03 RawRelation(T-18a 재생성) | FY2025 **48,857**행(대상 2,770, 데이터 2,710, 013 60, 오류 0, column_shift 8행 제외) / FY2022 50,447행(대상 4,023, 데이터 2,732, 013 1,291, 오류 0) | `wc -l`(pm 점검 2), `docs/reports/t18a_report.md` |
| 리포트 | LARGEST 0명 2·4(fallback 적용 67·89), stock_knd 미적용 8(+column_shift 8)·1행, relate 미적용 794·751종, 기한 밖 532·684 | `ownership_*.report.json`(pm 확인) |
| F-08 해소 산출물(0.2.2) | relations 98,912(FY2025 48,669 / FY2022 50,243), 중복 0, 끝점·evidence 누락 0 | `docs/qa/T-31.md` 5장 3항 |
| SC-03 시트 | 0.2.1 `eval/sc03/sc03_sheet_20261202.csv`(200행) 존재. **사용자용 0.2.2 `sc03_sheet_20261202_v022.csv`는 T-30a에서 생성 예정** | D-88 |
| DART 사용량(2026-12-02) | **11,941 / 19,000** | `data/cache/dart_usage.json`(최종 수정 11:26, pm 테스트 실행 뒤에도 불변) |

## 2. 완료·차단 작업

- **2026-12-02 밤(D-88)**: done **T-14b·T-18b·T-20·T-20a·T-21·T-22·T-24·T-25·T-26·T-27·T-30·T-31**. T-09a review → **doing**(QA FAIL). T-28 review 유지. 신설 T-21a·T-24a·T-30a·T-31a·T-31b. blocked 없음
- **2026-12-02 오후 점검 2(D-85)**: done **T-13·T-18·T-18a·T-19**(F-03), **T-17b**(planner). review 유지 T-20a(QA T-31). 신설 **T-18b**(F-03 리포트 보완, T-30 비차단). T-30 착수 가능. blocked 없음. 반려 2회 이상 작업 없음
- **2026-12-02 오후 추가(D-83)**: done **T-14·T-15**(T-15 2차 재검증 PASS, pm 재실행 tests/query 118 passed). T-14b 착수 가능(경로 (a)), T-21 착수 조건 충족
- **2026-12-02 오후(D-81)**: done **T-17**. review 유지 T-14(T-15 재검증 대기)·T-18(T-18a 후 T-19)·T-20(T-31). T-15 상태 표기 `qa-FAIL` → `doing`(1장 상태 값으로 정리). 신설 T-18a·T-20a·T-14b·T-17b. T-09a 범위 보강(v0.1.1 DDL·중복 거부·source_row_count + integrator infra 기대값). T-19 의존 += T-18a, T-30 의존 += T-20a. blocked 없음
- 2026-12-02 오전(D-65): done T-07b·T-09·T-10·T-16
- 2026-12-01 밤(D-63): done T-06·T-07a·T-11·T-12

## 3. 리스크 (상위 순)

| # | 리스크 | 영향 | 대응 |
|---|---|---|---|
| R1 | **엔터티 해소 정확도(SC-03 95%)** | M1 DoD 핵심 | **D-88 갱신**: 실데이터 해소 완료(0.2.2, 피출자 34.63%, ambiguous 830 등 알려진 한계 `docs/qa/T-31.md`). 시트 200건(DIRECTORY 49·MASTER 18·미해소 133) 사용자 검수 T-32 대기 → T-33. 이전 메모:  T-20a 표본(T-16) 피출자 해소율 이름표 포함 43.65% / master만 8.56%. DIRECTORY 출처 오매칭 정확도는 미측정 → T-30 시트(층화, 표본 시험 DIRECTORY 69/200)에서 출처별 집계, T-32 검수. 출처별 정확도는 표본이 작아(약 70건) 신뢰구간이 넓음 — SC-03 판정은 전체 200건 기준 |
| R2 | ~~U-06·U-01/U-02 결과가 공통 계약 변경~~ | — | **해소**(T-17 done): relation_id·make_person_id·make_unresolved_id 공식 불변, F-00 재작업 없음 |
| R2a | LARGEST fallback 정확도(첫 행 = 최대 지분 조건만 확인) | CQ-02 일부 보고서 | T-18a 리포트 `largest_inferred_reports`로 추적, T-36 골든에서 CQ-02 표본 확인(architect 권고) |
| R3 | Cypher CQ 실데이터 성능(SC-05) | F-11/F-12 재작업 | 픽스처 CQ는 T-14에서 실행. 실데이터는 T-38 |
| R3a | 관계 인덱스 계획(D-56) | T-34 적재 시간 | D-71로 유니크 제약 채택 → T-09a 구현 필요(T-34 전) |
| R4 | DART 일일 한도 | 수집 지연 | 오늘 11,941 사용. T-18a는 캐시 재생성(호출 0) 조건 — 호출이 생기면 중단·보고 |
| R5 | `.env` 접근(보안) | 키 유출 | deny 규칙 21개(69add3d). **D-82**: `-m`이 addopts를 덮어써 live 테스트가 실행될 수 있음(이번엔 캐시 적중, 사용량 불변, 키 미출력) → 명령 `-m "not neo4j and not live"` 고정 |
| R6 | 같은 파일 동시 편집(세션·에이전트 병렬) | 산출물 손상 | 오전 T-20 중복 실행 사례. T-14b를 T-15 재검증과 분리(D-81). T-18a(ownership.py)·T-20a(resolve/)·T-17b(02_features)는 소유 파일이 겹치지 않음 |
| R7 | 사람 작업량 — T-32 3~4시간 + T-37 1~2시간(추정) | 임계 경로 | 준비 시점 사전 공지 |
| R8 | Neo4j 테스트 인스턴스 순차 사용 | 거짓 FAIL·대기 | 순서: T-15 → T-14b(짧음) / T-21 / T-09a(+infra) — 동시 실행 금지(D-57 잠금) |
| R9a | G1 `_listed_variant` 명세 밖 우선순위 예외 | 6행·9관계, SC-03 시트 0행 | T-31a(architect) → T-31b. T-34 전 |
| R9b | T-09a 반려 누적(1회) | T-34·T-29 지연 | GPT 수정 중. 2회째 FAIL이면 integrator(Claude)로 재배정 검토 |
| R9 | 미커밋 변경 누적(점검 2 기준 수정 20 + 신규 12, 79c7776 이후 — T-14b·T-21 진행분 포함) | 작업 손실·추적 불가 | C1~C6 커밋 완료(a127b34~79c7776). 남은 것 C9→C10→C11→C7(6장). T-14b·T-21 파일 제외 |
| R10 | T-18b 재생성이 T-30 입력 jsonl을 덮어쓸 위험 | T-30 결과 오염 | T-18b는 임시 경로 재생성 → md5 동일 확인 → report만 교체(D-85) |

## 4. 사용자 확인 필요

- **T-32 SC-03 검수(3~4시간, 추정)**: T-30a(시트 0.2.2 재생성, 수 분) 완료·pm 확인 뒤 `eval/sc03/sc03_sheet_20261202_v022.csv`를 넘긴다. 착수 시점을 정해 주면 된다. 0.2.1 시트(`sc03_sheet_20261202.csv`)는 쓰지 않는다(D-88).
- 3일차 시작 시 `CLAUDE.md`·`.claude/` 변경안(우아한형제들 방식 3개, `docs/reports/daily/2026-12-02_plan.md` 3b절) 초안 확인.
- 예정: T-37 골든 확인(W7, D-51). T-21a에서 rel_types 기본 정책·truncated 노출이 사용자 판단 사항으로 올라올 수 있음.

## 5. 다음 액션 (우선순위 순)

**2026-12-02 밤 기준(D-88)**
0. 오케스트레이터 → 커밋 6장(C8·C12~C16·C7) — T-09a·T-28 파일 제외
1. programmer(Claude, sonnet) → **T-30a** SC-03 시트 0.2.2 재생성 → pm 확인 → **T-32 사용자 검수** (임계 경로)
2. GPT → **T-09a** tests/infra 기대값·01N51/52(진행 중) → qa-tester 재검증(`docs/qa/T-10.md`) → pm → 이어서 qa-tester **T-29**(T-28 교차 QA)
3. ontology-architect → **T-31a + T-23** 한 번에(T-34 전 필수 항목: D-56 관계 유니크 제약 확인·G1 결정·D-87 문구)
4. programmer(Claude) → **T-31b**(G2는 T-31a 없이 먼저 가능) → qa-tester 짧은 재확인
5. planner → **T-21a** → GPT **T-24a** → qa-tester 짧은 재확인(T-39 전)
6. integrator → **T-34** 실데이터 적재(의존: T-09a·T-23·T-31b; T-33 보정 시 재적재 — T-33 비고)

**이력 — 2026-12-02 오후 점검 2 기준(D-85)**
0. 오케스트레이터 → planner 1줄 수정(`docs/01_prd.md` 3행 버전 표기 v0.1.3) → 커밋 C9 → C10 → C11 → C7(6장)
1. programmer(**opus**) → **T-30** 실데이터 해소·SC-03 시트(지금 착수 가능, 임계 경로, Neo4j·DART 안 씀, 지시는 T-30 비고 11항) → qa-tester(opus) T-31 → T-32 사용자 검수
2. qa-tester → **T-14b** 짧은 재확인(Neo4j, tests/query 1회) → pm done → 커밋 C8. 그 뒤 T-21 neo4j 테스트(순서 D-83)
3. programmer(sonnet) → **T-18b** F-03 리포트 보완(T-30과 병렬 가능 — 소유 파일 겹치지 않음, jsonl 교체 금지)
4. programmer → **T-21** 계속 → T-22
5. programmer + integrator → **T-09a**(T-34 전 필수, Neo4j — T-14b·T-21 테스트와 시간 분리)

**2026-12-02 오후(중간 점검) 기준 — 이력**
0. 오케스트레이터 → 커밋 C1~C7(6장, C6은 T-14/T-15 done 메시지)
1. ~~T-15 재검증 → pm 판정~~ 완료(D-83)
2. programmer(sonnet) → **T-18a** F-03 전처리 + 캐시 재생성(DART 0) — 임계 경로(T-19 → T-30). 지금 착수 가능, Neo4j 안 씀
3. programmer(opus) → **T-20a** F-08 보완 — T-30 선행. 지금 착수 가능, T-18a와 병렬
4. planner → **T-17b** 02_features 주석·설명 갱신 — 문서만, 병렬
5. programmer(sonnet) → **T-14b**(CR-11 키, C6 커밋 뒤) → qa-tester 짧은 재확인(tests/query 1회 약 12분) → pm done → 커밋 C8
6. programmer → **T-21** F-12 PathFinder(착수 가능, CR-11 키 사용; 코드 작성은 T-14b와 병행, neo4j 테스트는 T-14b 뒤) → T-22
7. programmer + integrator → **T-09a**(범위 보강, T-34 전 필수, Neo4j 사용 — 5·6과 시간 분리)
8. qa-tester → **T-19**(T-18a 뒤)

## 6. 커밋 계획 (f502110 이후 미커밋 변경, 2026-12-02 밤 pm 갱신 — 실행은 오케스트레이터)

전제: 이전 계획 C1~C6·C9~C11 완료(마지막 f502110). 남은 C7(pm 문서)·C8(T-14b)을 이번 판정(D-88)에 맞춰 다시 짰다. 파일 단위로만 나눈다(`git add -p` 불가). 공용 문서(`tasks.md`, `status.md`, `decisions.md`)는 마지막 C7에 모은다. 각 커밋 전 **6.2 키 검사** 실행, 출력 없음(3번은 전부 `0`)일 때만 커밋. 메시지 끝에 세션 규칙의 Co-Authored-By 줄.

### 6.1 커밋 목록 (순서대로)

| # | 작업 | 파일 | 메시지 초안 | 조건 |
|---|---|---|---|---|
| C8 | **T-14b done** | `src/kgraph/query/service.py`, `tests/query/test_service_cq.py`, `tests/query/test_service_qa.py`, `docs/qa/T-15.md`, `docs/reports/t14b_report.md` | `T-14b done: F-11 snapshot key adds source distinction (CR-11, D-75, D-88)` | 즉시 가능 |
| C12 | **T-18b done** | `src/kgraph/ingest/dart/ownership.py`, `tests/ingest/test_ownership_d80.py`, `tests/ingest/test_ownership_qa.py`, `docs/qa/T-19.md`, `docs/reports/t18a_report.md` | `T-18b done: F-03 report adds LARGEST holder_name and column_shift_reports, jsonl unchanged (D-85, D-88)` | 즉시 가능 |
| C13 | **T-21·T-22 done** | `src/kgraph/query/paths.py`, `tests/query/test_paths.py`, `tests/query/test_paths_qa.py`, `docs/qa/T-22.md`, `docs/reports/t21_report.md`, `docs/reports/cq_cypher_feedback.md` | `T-21/T-22 done: F-12 PathFinder find_paths/exposure, CQ-03/04/05 on fixtures (D-81, D-88)` | 즉시 가능. `cq_cypher_feedback.md` 변경 14줄은 전부 T-21 절(pm 확인) |
| C14 | **T-20·T-20a·T-30·T-31 done + D-87** | `src/kgraph/resolve/__main__.py`, `src/kgraph/resolve/names.py`, `src/kgraph/resolve/relations.py`, `src/kgraph/resolve/resolver.py`, `config/alias_overrides.csv`, `ontology/neo4j_mapping.md`, `tests/resolve/test_t30.py`, `tests/resolve/test_t31_qa.py`, `docs/qa/T-31.md`, `docs/qa/T-31_gpt_review.md`, `docs/reports/t30_report.md`, `eval/sc03/sc03_sheet_20261202.csv`, `eval/sc03/sc03_sheet_20261202.meta.json` | `T-20/T-20a/T-30/T-31 done: F-08 real-data resolution 0.2.2 (98,912 relations, 0 duplicates), PER birth-year split, SC-03 sheet (D-87, D-88)` | 즉시 가능. `ontology/neo4j_mapping.md` 변경 4줄은 D-87(architect). T-30a가 먼저 끝나면 `eval/sc03/sc03_sheet_20261202_v022.csv`·`.meta.json`도 여기에 넣는다(아니면 C7에) |
| C15 | **T-26·T-27 done (GPT)** | `eval/cq_golden/`(디렉터리 전체: `__init__.py`, `queries.py`, `run.py`, `fixtures/CQ-*.yaml` 26개), `eval/reports/cq_2026-12-02_fixture.md`, `tests/eval/test_cq_golden.py`, `tests/eval/test_cq_golden_qa.py`, `docs/qa/T-27.md`, `docs/reports/t26_report.md` | `T-26/T-27 done: F-28 CQ golden harness, 26 fixture goldens, latency and SC-06 checks (D-86, D-88)` | 즉시 가능 |
| C16 | **T-24·T-25 done (GPT)** | `src/kgraph/api/main.py`, `tests/api/test_api.py`, `tests/api/test_api_qa.py`, `docs/qa/T-25.md`, `docs/reports/t24_report.md`, **`pyproject.toml`** | `T-24/T-25 done: F-22 REST API 8 endpoints, error format, OpenAPI models (D-86, D-88)` | 즉시 가능. **pyproject 포함 이유(pm 판단)**: `git diff pyproject.toml`은 `fastapi==0.165.0`·`uvicorn==0.55.0` 3줄 추가뿐이고 F-22가 이 의존성 없이 import되지 않는다. T-28 범위 파일이지만 변경 내용은 F-22 의존성이라 여기서 커밋한다. 오케스트레이터는 커밋 전 `git diff pyproject.toml`이 이 3줄뿐인지 다시 확인 — 다르면 pyproject를 빼고 C18로 미룬다 |
| C7 | **pm·운영 문서(D-86~D-88)** | `docs/tasks.md`, `docs/status.md`, `docs/decisions.md`, `docs/handover_gpt.md`, `docs/claude_gpt/`(디렉터리 전체), `docs/reports/daily/2026-12-02_plan.md`, `docs/reports/daily/2026-12-02_gpt_plan.md`, `docs/reports/daily/2026-12-02_handover_from_day1.md`, `docs/reports/daily/2026-12-02.md`, `docs/reports/daily/2026-12-03_handover_from_day2.md`, `docs/reports/pm_2026-12-02_midday.md`, `docs/reports/pm_2026-12-02_afternoon.md` | `pm: day-2 close - 12 tasks done, T-09a back to doing, SC-03 sheet v0.2.2, follow-ups T-21a/T-24a/T-30a/T-31a/T-31b, GPT handover (D-86..D-88)` | C8·C12~C16 뒤 |
| C17 | T-09a done(나중) | `src/kgraph/store/loader.py`, `src/kgraph/store/schema.py`, `tests/store/test_loader.py`, `tests/store/test_loader_qa.py`, `tests/store/test_loader_unit.py`, `tests/infra/*`(GPT 수정분), `docs/qa/T-10.md`, `docs/reports/t09a_report.md` + 그때의 `docs/tasks.md`·`status.md`·`decisions.md` | `T-09a done: F-09 v0.1.1 DDL (relation unique constraints), duplicate relation_id rejection, source_row_count, reserved props` | **보류**: QA 재검증 PASS + pm done 뒤 |
| C18 | T-28 done(나중) | `docker-compose.yml`, `README.md`, `scripts/Dockerfile.api`, `scripts/Dockerfile.api.dockerignore`, `scripts/demo.py`, `docs/reports/t28_report.md`(+C16에서 빠졌다면 `pyproject.toml`), `docs/qa/T-29.md` | `T-28/T-29 done: F-32 compose API service, one-command fixture demo, README` | **보류**: T-29 PASS + pm done 뒤 |

**실행 순서**: C8 → C12 → C13 → C14 → C15 → C16 → C7. 끝나면 `git status --porcelain`에 **C17·C18 파일과 진행 중 작업이 새로 만든 파일만** 남아야 한다: ` M README.md`, ` M docker-compose.yml`, ` M docs/qa/T-10.md`, ` M src/kgraph/store/loader.py`, ` M src/kgraph/store/schema.py`, ` M tests/store/test_loader.py`, ` M tests/store/test_loader_qa.py`, ` M tests/store/test_loader_unit.py`, `?? docs/reports/t09a_report.md`, `?? docs/reports/t28_report.md`, `?? scripts/Dockerfile.api`, `?? scripts/Dockerfile.api.dockerignore`, `?? scripts/demo.py`(+ GPT가 그사이 고친 `tests/infra/*`). 다른 파일이 남으면 pm에 알린다.
- 디렉터리 단위 add(`eval/cq_golden/`, `docs/claude_gpt/`) 근거: 두 디렉터리 모두 전부 신규(untracked)이고 각각 T-26, 운영 문서만 들어 있다(pm 확인 `git ls-files --others`).
- 커밋 사이 테스트 재실행은 생략 가능 — pm 재실행(2026-12-02 밤, 비Neo4j 705 passed)이 C8~C16 전체 작업 트리 기준이다.

### 6.2 API 키 검사 명령 (커밋마다, 스테이징 후)

```
# (1) .env·data 스테이징 금지 — 출력 없어야 함
git diff --cached --name-only | grep -E '(^|/)\.env' | grep -v '\.env\.example$'
git diff --cached --name-only | grep -E '^data/'

# (2) 형식 패턴 — 출력 없어야 함(키 값을 몰라도 되는 검사)
git diff --cached -U0 | grep -nE 'crtfc_key=[0-9A-Za-z]{20,}|sk-ant-[A-Za-z0-9_-]{20,}|(DART_API_KEY|ANTHROPIC_API_KEY|NEO4J_PASSWORD)[[:space:]]*=[[:space:]]*[^<"$[:space:]]{6,}'

# (3) 실제 키 값 대조 — 값은 출력하지 않고 항목별 0/HIT만 출력(.env는 get_settings()로만 읽음, tasks 1장 5항)
.venv/Scripts/python - <<'PY'
import subprocess
from kgraph.common.config import get_settings
s = get_settings()
diff = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True, encoding="utf-8").stdout
for name in ("dart_api_key", "anthropic_api_key", "neo4j_password"):
    v = getattr(s, name)
    v = v.get_secret_value() if v is not None else ""
    print(name, "HIT" if len(v) >= 6 and v in diff else "0")
PY
```
- (3)에서 HIT가 나오면 커밋하지 말고 `git restore --staged <파일>` 후 해당 파일을 고친 에이전트에게 반려.
- 참고: (2)의 `crtfc_key=` 패턴은 마스킹된 값(`crtfc_key=***`)에는 걸리지 않는다. 테스트 픽스처의 가짜 키(예: `KEY = "x"*40` 같은 상수)가 걸리면 내용 확인 후 진행.

## 운영 기록
- 2026-12-02 밤: pm 마감 판정 D-88. GPT(D-86)가 T-24·T-26·T-09a·T-28 구현, Claude QA 교차 검증. 일일 보고 `docs/reports/daily/2026-12-02.md`, 3일차 인계 `docs/reports/daily/2026-12-03_handover_from_day2.md`.
- 2026-12-01 저녁: 에이전트 사용량 한도(5시간 제한, 22:40 KST 해제)에 걸려 T-05(integrator)·T-08(qa-tester)이 중단 → 해제 후 같은 에이전트를 재개해 완료. 중단 중 오케스트레이터가 git init·초기 커밋(5f1113d) 수행.
- 2026-12-01 밤: 사용자 요청으로 일시 정지. T-09(F-09)·T-11(F-02)·T-13(F-03 코드) 에이전트를 작업 중 중단 — 산출물은 미완성·미검토 상태로 작업 트리에 남음(커밋 안 함). tasks.md 상태는 doing 유지. T-07a는 QA PASS, PM 판정 대기. T-11 실데이터 수집은 시작 전(DART 사용량 1건). 재개 시 같은 에이전트를 이어서 실행하고, 재개 전 미완성 파일을 점검할 것.
- 2026-12-01 밤(재개 후): `.env` deny 규칙 21개 추가(커밋 69add3d). T-09·T-11·T-13 재개 완료(review). T-07b 추가(Windows 파일 잠금). T-11 실데이터 4,023 수집, T-12 PASS. 사용자가 `.env`에 Neo4j 값 입력 → 실데이터 인스턴스 기동(T-06). D-61·D-62 사용자 결정. 마감 요청으로 T-10·T-16 중단. pm 마감 판정 D-63.
- 2026-12-02 오전: 일차별 세션 운영으로 전환(1일차 세션 인계 `docs/reports/daily/2026-12-02_handover_from_day1.md`). 1일차 에이전트가 사용량 한도로 작업 중 멈춤 → 2일차 세션이 새 에이전트로 재개. T-20 두 세션 중복 실행(1일차 구현 채택).
- 2026-12-02 오후: pm 중간 점검(D-81·D-82). pm 테스트 실행 중 `-m "not neo4j"`가 live 테스트를 포함시킨 사례 1건(캐시 적중, DART 사용량 불변) → 명령 고정.
