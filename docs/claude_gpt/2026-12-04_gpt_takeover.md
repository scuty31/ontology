# 4일차 GPT 전면 인계 — Claude 작업 대행 지침 (2026-12-04)

- 작성: 오케스트레이터(Claude 4일차 세션) / 받는 쪽: 4일차 GPT 세션(들)
- 배경: 사용자 결정(D-136). Claude 사용량이 부족해 **4일차 Claude 몫 작업(pm·qa-tester·programmer·integrator)을 GPT가 대행**한다. Claude 세션은 오늘 에이전트를 호출하지 않는다.
- 이 문서는 [GPT 4일차 인계](2026-12-04_handover_gpt.md)에 **더하는** 문서다. 거기 있는 규칙·파일 보호·Neo4j 규칙은 그대로 지킨다. 겹치면 이 문서가 우선한다.
- 먼저 읽을 것(순서대로): 이 문서 → [4일차 계획](../reports/daily/2026-12-04_plan.md) 2·3·5장 → [GPT 인계서](../handover_gpt.md) 3장(규칙) → [4일차 GPT 인계](2026-12-04_handover_gpt.md) 3·4장 → `docs/tasks.md` T-32·T-33·T-37~T-41 행 → `docs/decisions.md` D-126~D-136

## 1. 바뀌는 것 / 안 바뀌는 것

| 항목 | 오늘(D-136) |
|---|---|
| pm 역할(캔버스 작성, 판정 초안, tasks·status·decisions 기록) | **GPT가 "pm 대행"으로** 한다. 기록 앞에 `[pm 대행 GPT]` 표시 |
| 작업 상태 `done` | **지정하지 않는다.** QA PASS면 상태는 `review`로 두고 비고에 `done 후보(pm 대행 GPT, 근거 …)`만 적는다. 다음 Claude 세션이 확인 후 done 지정 |
| 커밋·푸시 | 하지 않는다. 커밋 묶음 목록만 남긴다(6장). 사용자가 직접 하려면 `.claude/skills/commit-keycheck/SKILL.md` 절차대로 |
| 스키마(`ontology/`, `docs/04_ontology_spec.md`) | 수정 금지(architect 전용). 필요하면 멈추고 사용자에게 |
| 교차 검증(구현 ≠ QA) | **구현 세션과 QA 세션을 분리**한다(같은 GPT 대화에서 둘 다 하지 않음). QA 세션은 구현 세션의 대화를 보지 않고 파일만 본다 |
| 사용자 확인 칸(`verified_by`, SC-03 verdict) | 절대 채우지 않는다(F-28, D-135) |
| 캔버스 규칙(D-101), 중단·에스컬레이션 규칙(`CLAUDE.md`) | 그대로. 반려 상한 2회 → `blocked` |
| 판단 절차 | Claude 스킬 파일을 읽고 그대로 따른다: QA `.claude/skills/qa-verdict/SKILL.md`, done 판단 `.claude/skills/done-verdict/SKILL.md`(단, done 지정 대신 "done 후보"), 마감 `.claude/skills/daily-close/SKILL.md` |
| 역할 지침 | 각 역할은 `.claude/agents/{pm,qa-tester,programmer,integrator}.md`를 읽고 그 역할로 행동 |

## 2. 오늘 작업 목록 (순서·시작 조건)

| # | 작업 | GPT 역할 | 시작 조건 | Neo4j | 산출물 |
|---|---|---|---|---|---|
| 1 | T-37 지원(조건) — 사용자가 기대값 오류 발견 시 해당 골든만 수정 | programmer | 사용자가 오류를 알려 줄 때만 | 7687 읽기 | 골든 yaml, `2026-12-04_T-36fix_gpt.md` |
| 1′ | 위 수정의 재확인 | qa-tester(**별도 세션**) | 1 끝 | 7687 읽기 | `docs/qa/T-36.md` "T-37 수정 재확인" 절 |
| 2 | **T-37 판정 초안 + T-38b 캔버스** | pm 대행 | 사용자 "T-37 끝"(골든 20개 `verified_by` 채워짐 확인) | — | `docs/specs/T-38b.md`(상태 확정), tasks 비고 |
| 3 | **T-38b** 실데이터 골든 회귀(SC-04) + SC-05 재측정 1회 | qa-tester | 2의 캔버스 확정 | **7687 단독 읽기** | `docs/qa/T-38b.md`, `eval/reports/cq_{date}.md` |
| 4 | T-38b 판정 초안 | pm 대행 | 3 끝 | — | tasks 비고 "done 후보" 또는 수정 행 |
| 5 | **T-32 확인 + T-33 캔버스** | pm 대행 | 사용자 "T-32 끝"(verdict 200칸 입력 확인) | — | `docs/specs/T-33.md`(확정) |
| 6 | **T-33** SC-03 정확도 계산(+95% 미만이면 보정·재해소) | programmer(구현 세션) | 5 확정 | 안 씀(단위 테스트가 7688 쓰면 알림) | 정확도 리포트, 보정 시 `relations/*.jsonl`, `docs/reports/t33_report.md` |
| 7 | **T-33 QA** | qa-tester(**별도 세션**) | 6 review | — | `docs/qa/T-33.md` |
| 8 | (조건) relation_id 변경 시 reset 재적재 → T-38a·T-38b 재실행 | pm 대행 → integrator → qa-tester | 7 PASS + relation_id 변경 | **7687 쓰기 단독** → 읽기 | 재적재 행 캔버스, 재실행 결과 |
| 9 | (시간 남으면) T-39 캔버스 → E2E·DoD | pm 대행 → integrator | T-33·T-38b "done 후보" | 7687 읽기 | `docs/specs/T-39.md`, `tests/e2e/*` |
| 10 | **4일차 마감** | pm 대행 | 하루 끝 | — | 7장 |

- 시작 조건이 안 되면 착수하지 않는다. 오늘 못 끝낸 것은 마감 문서에 남긴다.
- T-40(평가)·T-41(M1 판정)은 오늘 하지 않는다. M1 판정은 Claude pm 몫으로 남긴다.

## 3. 작업별 핵심 지시

### 2. T-38b 캔버스 (pm 대행)
- 양식 `docs/specs/_template.md`, 참고 예시 `docs/specs/T-38a.md`(같은 계열).
- 반드시 정할 것: `--verified-receipts` 파일 형식·경로(D-131·D-135 — 사용자가 확인한 골든의 근거 접수번호 목록; 후보 `eval/cq_golden/receipts_candidate.txt`와 비교해 실제 `verified_by`가 채워진 골든의 근거만), 명령:
  - `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --verified-receipts <파일>`
  - SC-05 재측정: `PYTHONPATH=src .venv/Scripts/python -m eval.cq_golden.tools.t38a_perf`(T-38a와 같은 시드·규칙)
- 완료 조건: SC-04 20개 중 19개 이상 통과, 실패는 원인 분류(데이터/질의/골든), 하네스 종료 코드 기록(D-126 경미 2), SC-05 노출·경로 p95 모두 2,000 ms 이하.
- SC-05 재측정이 2,000 ms를 넘으면 SC-05 FAIL → 개선 행 초안만 쓰고 **사용자 확인**(D-133 (c)).
- 7687 사용 알림: `2026-12-04_T-38b_gpt.md`에 시작·종료 줄. 이 동안 다른 7687 사용 없음.

### 6. T-33 (programmer, opus급 난도)
- 입력: 사용자가 입력한 `eval/sc03/sc03_sheet_20261202_v022.csv`(**읽기만**), 해소기 0.2.3, T-44가 교체한 R-1 반영 raw_relations(D-115).
- 계산: 공식 정확도 = 200행 기준(verdict "?"는 분모 제외), 참고값 = (제출회사, 원문명) 한 번씩(D-100, 11·24번 같은 판정). 해소율도 함께.
- 95% 이상: 리포트만 쓰고 보정 없음 → 8번 불필요.
- 95% 미만: 오류 유형 분석 → 규칙·별칭 보정(사전 대조 [t32_precheck.md](../reports/t32_precheck.md) 끝의 우선주·종류주 꼬리표 5건 49·121·122·140·144가 첫 후보) → 재해소 → 바뀐 행 목록을 사용자 재검수용으로 따로 출력(시트 원본은 수정 금지). `src/kgraph/resolve/`는 **T-32 완료 확인 뒤에만** 수정.
- relation_id가 바뀌면 멈추지 말고 리포트에 "재적재 필요"를 적고 review로 올린다 → 8번은 pm 대행이 행 신설.
- DART 호출이 필요해지면 멈추고 사용자에게(현재 11,941 / 19,000).

### 8. reset 재적재(조건)
- D-115: 실데이터 DB 초기화 + 전체 재적재(MERGE로 옛 관계가 지워지지 않음). integrator 역할, 7687 **쓰기 단독**, 시작·종료 알림. 참고 `docs/specs/T-34.md`·`T-44.md`.
- 재적재 후 T-38a·T-38b 재실행, 골든 영향 확인(특히 CQ-03_1·CQ-05_2, D-135 (3)). 골든 기대값이 바뀌면 사용자 재확인 필요 → 사용자에게 보고.

## 4. 고정 명령·수치

- 테스트(D-82): `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 기준 747 passed, 실패 0
- 스키마 v0.1.3, 해소기 0.2.3, 허브 58. 7687: Entity 57,450 · HOLDS_SHARES 98,912
- 문서에 git SHA는 7자만(D-125). `.env` 읽지 않음.

## 5. 사용자에게 바로 올릴 것

범위 변경, 사용자 작업량 증가(T-33 재검수 포함), DART 호출 필요, 스키마 변경 필요, 비밀값 노출 의심, SC-05 FAIL, 반려 2회(blocked), 골든 기대값 변경.

## 6. 커밋 묶음 목록 (커밋은 하지 않음)

마감 때 아래 형식으로 `docs/reports/daily/2026-12-04.md` 끝에 남긴다. 다음 Claude 세션(또는 사용자)이 `commit-keycheck`로 커밋한다.

| # | 작업 | 파일 | 메시지 초안 |
|---|---|---|---|
| 0 | 오늘 계획·인계(이미 작성됨) | `docs/reports/daily/2026-12-04_plan.md`, `docs/claude_gpt/2026-12-04_gpt_takeover.md`, `docs/decisions.md`(D-136) | `pm: day-4 plan and GPT takeover of Claude tasks (D-136)` |
| … | 작업별 1묶음 | | |

- `eval/sc03/sc03_sheet_20261202_v022.csv`는 사용자 파일이라 사용자 지시 없이는 묶음에 넣지 않는다(현재 줄끝 변경만 있음).

## 7. 마감 (daily-close 절차, pm 대행)

1. `docs/reports/daily/2026-12-04.md` — 오늘 경과, 작업별 결과, "done 후보" 목록과 근거, 미커밋 묶음(6장), Neo4j 알림 닫힘 확인, DART 사용량
2. `docs/reports/daily/2026-12-05_handover_from_day4.md` — 5일차 Claude 세션용. **첫 일 = done 후보 확인·done 지정 → 커밋**, 그다음 남은 작업
3. `docs/claude_gpt/2026-12-05_handover_gpt.md` — 5일차 GPT용
4. `docs/status.md`·`docs/tasks.md` 갱신(`[pm 대행 GPT]` 표시)

## 8. GPT 세션 시작 프롬프트 (복사해서 사용)

**세션 A — pm 대행 + 진행 담당**
```
너는 이 저장소(금융 기업관계 온톨로지)의 4일차 작업을 Claude 대신 맡는 pm 대행이다.
docs/claude_gpt/2026-12-04_gpt_takeover.md 를 먼저 읽고 그 1장 규칙과 2장 순서를 따른다.
역할 지침은 .claude/agents/pm.md, 판단 절차는 .claude/skills/done-verdict/SKILL.md 와 daily-close/SKILL.md 를 읽는다.
done 지정·커밋·푸시·스키마 수정·verified_by/verdict 기입은 하지 않는다.
지금 상태를 확인하고(사용자 T-37·T-32 진행 여부, docs/claude_gpt/ 의 열린 Neo4j 알림), 시작 가능한 첫 작업을 알려 줘.
```

**세션 B — 구현 담당(programmer/integrator)**
```
너는 이 저장소의 programmer(또는 integrator) 역할이다. 작업: <T-xx>. 캔버스: docs/specs/<T-xx>.md.
docs/claude_gpt/2026-12-04_gpt_takeover.md 1·3·4장과 .claude/agents/programmer.md(또는 integrator.md)를 먼저 읽는다.
캔버스 11장(착수 전 검수)을 먼저 채우고, 빈칸·모순이 있으면 구현하지 말고 11장에 질문만 남긴다.
끝나면 작업 상태를 review로 바꾸고 보고서와 docs/claude_gpt/2026-12-04_<T-xx>_gpt.md 를 남긴다. 커밋하지 않는다.
```

**세션 C — QA 담당(구현 세션과 다른 대화)**
```
너는 이 저장소의 qa-tester 역할이다. 작업: <T-xx> QA. 캔버스: docs/specs/<T-xx>.md.
구현자의 대화는 보지 않고 파일만으로 검증한다.
docs/claude_gpt/2026-12-04_gpt_takeover.md 1·4장, .claude/agents/qa-tester.md, .claude/skills/qa-verdict/SKILL.md 를 읽고 그 절차대로 PASS/FAIL 판정서를 docs/qa/<T-xx>.md 에 쓴다.
```
