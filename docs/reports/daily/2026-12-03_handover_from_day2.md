# 2일차 세션 → 3일차 세션 인계 (2026-12-03)

- 작성: pm, 2026-12-02 밤(D-88 판정 직후). 독자: 3일차 오케스트레이터.
- 먼저 읽을 것: 이 문서 → `docs/status.md` 1·4·5·6장 → `docs/tasks.md` 해당 행. GPT 쪽 규칙은 `docs/handover_gpt.md`, 주고받은 요청은 `docs/claude_gpt/`.

## 1. 작업 상태 (M1 35/54 done, 65%)

| 상태 | 작업 |
|---|---|
| doing | **T-09a**(GPT, F-09 보완 + tests/infra 기대값). QA 재검증 FAIL 1회 — 요청서 `docs/claude_gpt/2026-12-02_T-09a_claude.md` |
| review | **T-28**(GPT, 실행 환경). QA T-29 미실시 |
| todo — 바로 가능 | T-30a, T-31a, T-23, T-21a, T-31b의 G2 부분 |
| todo — 대기 | T-32(사용자, T-30a 뒤), T-29(T-09a 뒤), T-24a(T-21a 뒤), T-31b(T-31a 뒤), T-33(T-32·T-31b), T-34(T-09a·T-23·T-31b), T-35~T-41 |
| blocked | 없음 |

## 2. 미커밋 변경

- 2일차 마지막 커밋 `f502110`. 미커밋은 `docs/status.md` 6장 계획대로 **C8 → C12 → C13 → C14 → C15 → C16 → C7** 순으로 커밋한다(각각 6.2 키 검사 후).
- 2일차 세션에서 커밋하지 못했으면 3일차 첫 작업으로 실행. 시작 전 `git status --porcelain`이 6장 목록과 같은지 확인하고, 다르면(GPT가 그사이 파일을 바꿨으면) 바뀐 파일은 해당 작업 커밋에서 빼고 pm에 알린다.
- **보류(판정 전)**: C17 T-09a(`src/kgraph/store/*`, `tests/store/*`, `tests/infra/*`, `docs/qa/T-10.md`, `docs/reports/t09a_report.md`), C18 T-28(`docker-compose.yml`, `README.md`, `scripts/*`, `docs/reports/t28_report.md`).
- `pyproject.toml`(fastapi·uvicorn 3줄)은 C16(T-24)에 넣는다. diff가 3줄이 아니면 C18로 미룬다.

## 3. 진행 중인 GPT 작업

| 작업 | 내용 | 끝나면 |
|---|---|---|
| T-09a | `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches` 기대값 15문장·제약 7·인덱스 14, 01N51/01N52 소멸 실측 기록 | qa-tester `docs/qa/T-10.md`에 재검증 append(Neo4j `tests/store tests/infra`) → pm. **2회째 FAIL이면 Claude integrator 재배정 검토**(R9b) |
| T-28 | 구현은 review | T-09a done 뒤 qa-tester(Claude) T-29 |

Neo4j 테스트 인스턴스(7688)는 한 번에 한 작업만. 순서: T-09a 재검증 → T-29 → T-24a 재확인.

## 4. 사용자 대기 — T-32 SC-03 검수

- 넘길 시트: **`eval/sc03/sc03_sheet_20261202_v022.csv`**(+ `.meta.json`) — 아직 없음. **T-30a가 만든다**(D-88).
- 순서: programmer(Claude, sonnet) T-30a 실행 → 보고에서 확인 3가지(meta 버전 `0.2.2+`, 버전·생성일 열 외 200행이 0.2.1 시트와 동일, utf-8-sig·모집단 47,836) → pm 확인 → 사용자에게 경로와 입력 방법 안내.
- 0.2.1 시트 `sc03_sheet_20261202.csv`는 지우지 않지만 사용자에게 주지 않는다.
- T-31b로 해소기 버전이 다시 올라도 시트는 재발행하지 않는다(G1 대상 시트 0행). T-33에서 동일성만 기록.

## 5. 3일차 첫 할 일 (순서)

1. **운영 개선 3가지 적용 — `docs/reports/daily/2026-12-02_plan.md` 3b절(사용자 결정 2026-12-02)**. 우아한형제들 기술블로그(28663, 28696) 방식 중 우선순위 "높음" 3개. `CLAUDE.md`·`.claude/` 변경이므로 **초안을 사용자에게 먼저 보여 주고** 승인 뒤 반영.
   1. 작업 명세 캔버스(요구사항·데이터·금지사항·소유 파일) + programmer 착수 전 빈칸 검수(막히면 질문)
   2. 판단 규칙 스킬화(QA 판정, done 판정, 일일 보고·인계, 커밋·키 검사 → `.claude/skills/`)
   3. 중단·에스컬레이션 규칙(수정 횟수 상한, 리뷰 라운드 상한, 다른 세션·에이전트 작업 감지 시 시작 금지)
   - 오늘 사례를 규칙 근거로 쓸 수 있다: T-09a 기대값 누락(소유 파일 경계에서 생긴 빈칸), T-31 재검증 직후 QA 테스트 3건 실패(데이터 재생성 전 테스트 실행), T-20 두 세션 중복 실행.
2. 미커밋이 남아 있으면 2장 순서로 커밋.
3. **T-30a** → pm 확인 → **T-32 사용자 전달**(임계 경로).
4. 병렬: architect **T-31a + T-23**(한 번의 호출), programmer(Claude) **T-31b G2 부분**, planner **T-21a**.
5. T-09a 재검증 → T-29 → (T-31b 완료 후) integrator **T-34** 실데이터 적재.

## 6. 알아 둘 사실

- DART 사용량 2026-12-02 = 11,941 / 19,000. 3일차 계획에는 DART 호출이 없다(T-31b 재실행도 캐시 사용).
- 테스트 명령은 `-m "not neo4j and not live"` 고정(D-82). pm 2일차 밤 재실행 705 passed.
- F-08 정식 산출물 `data/normalized/`는 해소기 0.2.2. T-34 적재 대상이다.
- 알려진 F-08 한계(박상준 연도 간 연결, 구상호 오매칭, ambiguous 830, D-79 완전 중복 기준 차이)는 `docs/qa/T-31.md`·`docs/qa/T-31_gpt_review.md`에 있고 T-33·T-35에서 다룬다.
