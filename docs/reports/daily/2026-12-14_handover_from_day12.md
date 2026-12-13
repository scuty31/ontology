# 13일차 Claude 인계 — 12일차(2026-12-13) 마감 기준

## 먼저 읽을 것
1. [12일차 기록](2026-12-13.md) · [12일차 계획(맨 위 마감 요약)](2026-12-13_plan.md)
2. `docs/decisions.md` D-289~D-295 · `docs/status.md` 맨 위 줄
3. Codex 회신이 있으면: `docs/claude_gpt/2026-12-13_T-91_gpt_r2.md`(또는 `2026-12-14_T-91_gpt.md`), `2026-12-13_T-74_gpt.md`(또는 `2026-12-14_T-74_gpt.md`)

## 작업 상태 (M2 37/45 done, 82%)

| 구분 | 작업 | 다음 행동 |
|---|---|---|
| doing | T-74(Codex) | 395블록 대조 진행 중(`docs/claude_gpt/2026-12-13_day11_codex_plan.md`). review 요청이 오면 qa-tester 형식·절차 QA → pm이 D-286 재판정 확인. 공식 JSONL·T-75 CSV는 T-91 done과 전수 대조 뒤 별도 요청 |
| review | T-91(Codex) | D-295 답 뒤 Codex 구현·review 요청(`docs/claude_gpt/2026-12-13_T-91_gpt_r2.md`, 정책·버전·회귀 3파일 **미커밋**, 회귀 미실행). qa-tester 교차 QA(`qa-verdict`, 캔버스 `docs/specs/T-91.md`, `.venv/Scripts/python.exe`로 기준선·변경 뒤 회귀 재실행) → pm `done-verdict` → 커밋 |
| todo 대기 | T-75(사용자, T-74 done 뒤) → T-79 → T-80 → T-81 → T-82 | 주 경로. T-79 Anthropic 실호출은 별도 승인 |
| todo 대기 | T-56(DART 소량) | 사용자가 DART 사용을 원할 때만 |
| blocked | 없음 | — |

## 미커밋과 커밋 계획
- 마감 커밋 1개(오케스트레이터 `commit-keycheck`): 12일차 마감 문서와 T-68·T-69 교차 QA 테스트·QA 절, 명세 사후 보완, T-91 답. 목록은 마감 보고에 있다.
- `docs/claude_gpt/2026-12-13_day11_codex_plan.md`는 Codex가 쓴 계획 문서라 마감 커밋에 포함한다(문서). T-91 11장 기입(`docs/specs/T-91.md`)도 포함한다.
- 마감 뒤 origin보다 11커밋 앞. **푸시는 사용자 확인 대기.**

## Codex 대기 작업
- [13일차 Codex 인계](../../claude_gpt/2026-12-14_handover_gpt.md): ① T-91 구현 ② T-74 395블록 대조(33건 반영은 T-91 done 뒤)

## 사용자 작업·확인
- 푸시 여부(U3)
- T-75 검수 일정(T-74 done 뒤 회당 3~4시간 2~3회)은 T-74 재판정 결과가 나오면 다시 묻는다
- CQ-17-1 정밀도 계약은 architect 판정 대기(`docs/reports/cq_cypher_feedback.md` #1). 사용자 확인 대상은 아니다

## 내일 순서
1. 아침 확인: `git status`, 열린 사용 알림, 포트, Codex 회신
2. **T-91 qa-tester** 교차 QA → pm done → 커밋
3. T-74 review면 qa-tester QA → pm 재판정. D-286 멈춤 조건(원문 모호 25%·R4 12시간)에 걸리면 사용자에게 올림
4. 여유가 있으면 architect: CQ-17-1 정밀도 판정, T-67·T-78·T-87 사후 QA(D-282 pm 재량)

## Neo4j 사용 순서
- 13일차 계획상 7687·7688 사용 없음. 12일차 알림은 모두 닫힘(7687 T-88 03:49~03:51 + QA 12:52~12:54 읽기, 7688 T-68·T-69 QA 12:54:49~13:03:01 반납)

## 알아 둘 사실
- 비DB 기준선: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → **1,489 passed·11 skipped·330 deselected·실패 0**(12-13 pm 마감 실행)
- 금액 정책 `f16-0.1.2`(T-90 `f3a5946`). T-91 뒤 `f16-0.1.3`
- T-74 사본 50문서 546후보·원문 모호 87건(15.93%)·R4 461.25분(D47 33건 미포함, 395블록 미대조)
- DART 마지막 기록 2026-12-09 1,827회(12-13 사용 0). 8010·Anthropic 0
