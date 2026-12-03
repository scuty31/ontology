# 3일차 세션 → 4일차 세션 인계 (2026-12-04)

- 작성: pm, 2026-12-03 마감(D-126~D-129 직후). 독자: 4일차 오케스트레이터.
- 먼저 읽을 것: 이 문서 → `docs/reports/daily/2026-12-03.md`(3일차 전체 경과) → `docs/status.md` 1·4·5장 → `docs/tasks.md` T-32·T-33·T-37~T-41 행 → `docs/decisions.md` D-126~D-129. 운영 규칙은 `CLAUDE.md` + `.claude/skills/`(done-verdict, daily-close, qa-verdict, commit-keycheck), 캔버스 양식 `docs/specs/_template.md`.

## 1. 작업 상태 (M1 54/61 done, 89%)

| 상태 | 작업 |
|---|---|
| doing / review / blocked | 없음 |
| todo, 바로 가능 | **T-37**(사용자 골든 확인, 첫 작업, D-128) · **T-32**(사용자 SC-03 검수, 진행 상황 미보고) |
| todo, 대기 | T-38(T-37 뒤) · T-33(T-32 뒤) · T-39(T-29 done·T-33·T-38) · T-40(T-39) · T-41(T-40) |
| 행 없는 잔여 | PRD SC-02 측정 방법 문구(D-114, planner, D-129 (3)) |

## 2. 미커밋과 커밋 계획

마감 시점 미커밋은 아래 두 묶음뿐이다(`data/` 제외). 오케스트레이터가 3일차 마감에서 `commit-keycheck`로 커밋하지 못했다면 4일차 시작 때 먼저 한다.

| # | 작업 | 파일 | 메시지 초안 |
|---|---|---|---|
| 1 | T-36 done | `docs/qa/T-36.md`, `docs/claude_gpt/2026-12-03_T-36qa_claude.md`, `docs/reports/t36_report.md`, `docs/claude_gpt/2026-12-03_T-36_gpt.md` | `T-36 done: real-data goldens 20 (QA PASS, post-T-44 re-extract 0 changes) (D-126)` |
| 2 | pm 마감 | `docs/decisions.md`, `docs/tasks.md`, `docs/status.md`, `docs/reports/daily/2026-12-03.md`, `docs/reports/daily/2026-12-04_handover_from_day3.md`, `docs/claude_gpt/2026-12-04_handover_gpt.md` | `pm: day-3 close - T-36 done, CQ-05_2 policy (a) and day-4 schedule by user, handovers (D-126..D-129)` |

- **푸시 보류**(사용자, D-128). origin/main 대비 ahead 30 + 위 2개.
- 문서에는 짧은 git SHA(7자)만 쓴다(D-125, 전체 SHA는 비밀값 검사 테스트에 걸림).

## 3. GPT 대기 작업

GPT 인계 `docs/claude_gpt/2026-12-04_handover_gpt.md`. 요약:
- T-37 중 골든 오류가 나오면 GPT(T-36 소유)가 수정 → Claude qa-tester 재확인. 사용자 확인 중에는 `eval/cq_golden/CQ-*.yaml`·`t37_checklist.md`를 GPT가 건드리지 않는다.
- T-33 QA(Claude 구현 → GPT QA, D-91), T-39 E2E 시나리오(D-91), T-40 독립 평가(D-86) — 선행 작업 뒤.

## 4. 사용자 작업

| 작업 | 내용 | 자료 |
|---|---|---|
| **T-37**(첫 작업) | 골든 20개의 기대 결과를 DART 원문으로 확인하고 `verified_by` 기입. 판단 4건: 동명 법인 선택(CQ-03_1·CQ-05_2), 별칭 동일 회사 여부(CQ-08_1·CQ-08_2), 시점 경계(CQ-03_1·CQ-05_2), 정정 여부(CQ-01_1). CQ-05_2의 0주·"-" 관계는 (a)로 결정됨(D-127) | `eval/cq_golden/t37_checklist.md`, `docs/reports/t37_precheck.md`(사전 대조 35/35 일치, 사용자 확인 대체 아님) |
| **T-32** | SC-03 200건 검수. 진행 상황을 세션 시작 때 알려 주기 | `eval/sc03/sc03_sheet_20261202_v022.csv`(D-100: No.11·No.24 같은 판정) |
| 푸시 | 시점 결정 | — |

## 5. 4일차 순서 (D-129)

1. 미커밋 2묶음 커밋(위 2장).
2. **사용자 T-37**. 병렬로 **planner** PRD SC-02 측정 방법 문구(문서만): `docs/01_prd.md` SC-02 행의 "`scripts/t34_sc02_gap.py`" → F-03 리포트 필드 `corps_with_actual_investment_rows`. 완료 조건 `grep -c "t34_sc02_gap" docs/01_prd.md` → 0, 새 필드명 1회 이상. 캔버스 예외(D-129), pm diff·grep 판정.
3. T-37 끝(골든 20개 `verified_by` 채움, 수정 골든 있으면 GPT 수정·재확인 끝) → pm이 **T-38 캔버스** 작성 → qa-tester(sonnet) **T-38**: `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --verified-receipts eval/cq_golden/receipts_candidate.txt` 7687 읽기, SC-04(20개 중 19개 이상)·SC-05(3홉 노출·4홉 경로 p95 2초, 50회)·SC-06(100%), 실패 원인 분류(데이터/질의/골든), 하네스 종료 코드 기록(D-126 경미 2) → `docs/qa/T-38.md`, `eval/reports/cq_{date}.md` → pm 판정.
4. 사용자 T-32 → pm **T-33 캔버스** → programmer(opus) **T-33** → GPT QA. relation_id가 바뀌면 reset 재적재 행 신설(D-115) + T-38 재실행, 골든 영향은 pm 판정.
5. integrator **T-39**(E2E·DoD 증거, GPT E2E 시나리오) → **T-40**(evaluator / GPT) → pm **T-41** M1 판정.

## 6. Neo4j 사용 순서

- **7687 실데이터**: 현재 T-44 최종 상태(쓰기 끝). 4일차 쓰기 예정 없음 — T-33 보정이 relation_id를 바꿀 때만 reset 재적재(integrator 단독). 읽기: T-38(qa-tester), T-37 중 골든 수정 시 GPT 재추출. 쓰기와 읽기를 겹치지 않는다. 시작·종료 줄은 `docs/claude_gpt/2026-12-04_*`.
- **7688 테스트**: 한 번에 한 작업(D-57). 4일차 예정 사용 없음(T-33 단위 테스트가 쓰면 알림).
- 3일차 알림은 모두 닫힘(마지막 T-36 QA 7687 읽기 17:20 종료).

## 7. 알아 둘 사실

- 테스트 명령(고정, D-82): `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 3일차 마감 **747 passed, 249 deselected, 실패 0**(56.50 s).
- 스키마 **v0.1.3**(validate 48/48, CQ 26/26). 해소기 **0.2.3**. 허브 **58**(`config/hub_nodes.yaml`, A 49 + B 9, UNR 6).
- 7687: Entity 57,450 · Evidence 14,150 · HOLDS_SHARES 98,912(rejected 0) · `:Listed` 2,770 · valid_to 변경 80 · 평행 쌍 0.
- SC-01 100%, SC-02 FY2025 2,318/2,318 = 100%(D-106 분모). SC-03·SC-04~06 미측정.
- DART **11,941 / 19,000**(`data/cache/dart_usage.json` 날짜 2026-12-02, 3일차 0회). T-33 보정이 DART 호출을 필요로 하면 멈추고 사용자 확인.
- 골든 기본 실행은 `verified_by`가 빈 동안 일부러 실패한다(T-37 전 T-38 실행 불가).
- 캔버스 규칙: 새 작업은 pm이 `docs/specs/T-xx.md`를 확정한 뒤 호출. 담당자는 11장 기입 후 착수(미기입 2회째면 반려, R16).
- 막혔던 에이전트는 새로 띄우지 않고 이어서 재개한다(3일차 integrator 사용량 한도 중단 1회 → 재개로 완료).
