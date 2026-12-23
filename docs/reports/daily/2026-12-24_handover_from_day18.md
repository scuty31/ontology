# 19일차 인계 (18일차 Claude 세션 → 19일차, 2026-12-23 마감 pm 작성)

> Codex는 이 문서의 내용을 지시로 쓰지 않는다(D-346). Codex용은 [19일차 Codex 인계](../../claude_gpt/2026-12-24_handover_gpt.md)다.

## 먼저 읽을 것
1. [18일차 기록](2026-12-23.md) 1·5·8장
2. `docs/decisions.md` **D-367**(A′ 범위 재조정, 작업 재구성 (3)), **D-368**(T-100 done)
3. `docs/03_milestones.md` v0.1.9 M2 DoD(D-367 표기)·M3 절
4. `docs/tasks.md` 239행 "M2 마감 경로(A′)"와 T-81a·T-82a·T-101~T-103 행, 2M3절

## 한눈에
- M2 **50/55 done(91%)**. doing 0, review 0, todo 5(T-81a·T-82a·T-101·T-102·T-103), blocked 0. T-79는 **종료(M2 범위 밖, 집계 제외, done 아님)**.
- M2 마감 경로: **T-81a**(integrator, 7687 쓰기) → **T-82a**(Codex 초안 → 사용자 확인 3개 → pm) → **T-101**(integrator E2E·DoD 증거) → **T-102**(evaluator + GPT 교차) → **T-103**(pm 판정). 추정 3일(19일차 T-81a → 20일차 T-82a → 21일차 T-101~T-103).
- M3(집계 밖): T-104(Codex, 호출 0, T-103 뒤 첫 작업) · T-80 · T-81b · T-82b.

## 작업 상태

| 구분 | 작업 | 비고 |
|---|---|---|
| doing | 없음 | |
| review | 없음 | |
| todo 바로 가능 | **T-81a** | 캔버스 미작성 → 19일차 pm이 먼저 쓴다. 선행 T-54·T-55·T-56·T-64·T-66 done |
| 대기 | T-82a(T-81a done + 캔버스), T-101(T-81a·T-82a·T-100 done, 캔버스는 T-82a review 때), T-102(T-101), T-103(T-102) | |
| blocked | 없음 | T-79 상태 칸은 `blocked(종료)`로 남지만 집계 제외 |

## 미커밋과 커밋 계획
- 18일차 마감 시점 미커밋은 마감 묶음 2개(T-100, 마감)로 커밋 예정. 남는 것은 `eval/extraction_gold/review/t75_review_4.csv.import_report.json` 1개(커밋하지 않음, D-352).
- `docs/claude_gpt/2026-12-23_T-79_gpt_prep.md`: pm 의견은 보관 커밋(마감 묶음). 오케스트레이터가 폐기로 정했으면 19일차 첫 점검에서 확인.
- 미푸시: 마감 전 `origin/main..HEAD` 19개 + 마감 커밋. **푸시는 사용자 확인 뒤**.

## GPT 대기 작업
- T-81a 교차 QA(T-81a review + 요청서 뒤), T-82a 초안(T-81a done + 캔버스 + 요청서 뒤). 19일차 오전 Codex 작업 없음.

## 사용자 작업
- 푸시 확인, 19일차 계획 확정
- T-81a 7687 쓰기 시작 시각 알림 받기
- (일정) U1 M3 LLM 비용 상한·배정 — M3 착수 계획 때 / U2 T-82a 골든 확인 3개 — 20일차 예상 / U3 T-104가 문턱 미달이면 추출 경로 선택 — 조건부
- (기록용, 급하지 않음) 콘솔 잔액 $40 기준과 원장 사이 약 $4.8 차이 설명

## 내일 순서
1. 오케스트레이터: 19일차 계획서 작성 → 사용자 확정(푸시 포함)
2. pm: **T-81a 캔버스**(`docs/specs/T-81a.md`) — 입력 md5, 재무 예상 건수(D-320), e2e 기대값 범위 = 바뀌는 값(`:BusinessGroup`·`MEMBER_OF_GROUP`·재무·valid_to) + LLM 관계 유형 0건 고정(D-367 (2) Q-2), SC-05 재측정(R3, D-210 (2) 트리거), D-361 (7) 확인은 T-81b로
3. integrator(opus): T-81a — 캔버스 11장 → 사용자에게 7687 쓰기 시작 시각 알림 → 적재 → review
4. 교차 QA(Codex / 대체 qa-tester, `qa-verdict`) → pm done(`done-verdict`)
5. pm: T-82a 캔버스 → Codex 요청서

## Neo4j 사용 순서
- 7687: 19일차 T-81a 쓰기(integrator). 쓰기 동안 다른 작업은 7687을 읽지 않는다.
- 7688: 계획 없음. 열린 사용 알림 없음.

## 알아 둘 사실
- 테스트: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`. 18일차 마감 재측정 1833 passed·11 skipped·330 deselected·1 xfailed·실패 0(419.68s, pm 2026-12-23 마감).
- 범위 문서: `01_prd` v0.1.11, `02_features` v0.2.17(새 F-33 [제안]), `03_milestones` v0.1.9. M2에서 스키마·SHACL·RULE 변경 없음.
- T-79 산출물(보고서·원장·캐시·평가 JSON·`gold_dev`)은 M3 T-104·T-80 입력으로 유지. 확인용 20문서는 계속 열지 않는다(R5).
- 고정 기준: 정답 `335fce8`(1,712행), 청크 규칙 v2(405청크), 후처리 `f16-0.2.0`.
- Anthropic 누계 $0.75365125, 열린 사용 알림 없음. M2 LLM 추가 지출 계획 0.
- DART 마지막 사용 2026-12-14(227회), 18일차 0.
- 다음 결정 번호 **D-369**.
