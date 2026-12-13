# 13일차 Claude 인계 — 12일차(2026-12-13) 마감 기준

## 먼저 읽을 것
1. [12일차 기록](2026-12-13.md) · [12일차 계획(맨 위 마감 요약)](2026-12-13_plan.md)
2. `docs/decisions.md` D-289~D-295 · `docs/status.md` 맨 위 줄
3. Codex 회신이 있으면: `docs/claude_gpt/2026-12-13_T-91_gpt_r2.md`(또는 `2026-12-14_T-91_gpt.md`), `2026-12-13_T-74_gpt.md`(또는 `2026-12-14_T-74_gpt.md`)

## 작업 상태 (M2 39/45 done, 87% — T-91 done D-296, T-74 done D-299 반영)

| 구분 | 작업 | 다음 행동 |
|---|---|---|
| todo 사용자 | **T-75 사용자 검수(착수 가능)** | CSV 3개 `eval/extraction_gold/review/t75_review_{1,2,3}.csv`(2.55·3.10·2.97시간), 안내서 `eval/extraction_gold/REVIEW_GUIDE.md`. 회차별 저장 후 알리면 오케스트레이터가 `import-csv`(가져오기 전 `eval/extraction_gold/` 커밋 상태 확인). 일정 사용자 확인 |
| todo 대기 | T-79 → T-80 → T-81 → T-82 | T-75 뒤. T-79 Anthropic 실호출은 별도 승인 |
| todo 대기 | T-56(DART 소량) | 사용자가 DART 사용을 원할 때만 |
| blocked | 없음 | — |

## 미커밋과 커밋 계획
- 마감 커밋 1개(오케스트레이터 `commit-keycheck`): 12일차 마감 문서와 T-68·T-69 교차 QA 테스트·QA 절, 명세 사후 보완, T-91 답. 목록은 마감 보고에 있다.
- `docs/claude_gpt/2026-12-13_day11_codex_plan.md`는 Codex가 쓴 계획 문서라 마감 커밋에 포함한다(문서). T-91 11장 기입(`docs/specs/T-91.md`)도 포함한다.
- 마감 뒤 origin보다 11커밋 앞. **푸시는 사용자 확인 대기.**

## Codex 대기 작업
- [13일차 Codex 인계](../../claude_gpt/2026-12-14_handover_gpt.md): T-74 done으로 Codex 대기 작업 없음(T-82는 T-81 뒤)

## 사용자 작업·확인
- 푸시 여부(U3)
- **T-75 검수 일정(사용자 확인 필요)**: 3회차, 약 2.6·3.1·3.0시간. 회차별로 CSV를 저장해 알려 주면 가져온다
- CQ-17-1 정밀도 계약은 architect 판정 대기(`docs/reports/cq_cypher_feedback.md` #1). 사용자 확인 대상은 아니다

## 내일 순서
1. 아침 확인: `git status`, 열린 사용 알림, 포트, Codex 회신
2. (T-91은 12-13 done·커밋 완료)
3. (T-74는 12-13 done D-299.) 사용자에게 T-75 일정 확인 → 회차별 CSV 가져오기
4. 여유가 있으면 architect: CQ-17-1 정밀도 판정, T-67·T-78·T-87 사후 QA(D-282 pm 재량)

## Neo4j 사용 순서
- 13일차 계획상 7687·7688 사용 없음. 12일차 알림은 모두 닫힘(7687 T-88 03:49~03:51 + QA 12:52~12:54 읽기, 7688 T-68·T-69 QA 12:54:49~13:03:01 반납)

## 알아 둘 사실
- 비DB 기준선: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → **1,489 passed·11 skipped·330 deselected·실패 0**(12-13 pm 마감 실행)
- 금액 정책 `f16-0.1.3`(T-91 done D-296). 비DB 기준선 갱신: 1,538 passed·11 skipped·330 deselected(T-91 QA 실행)
- T-74 공식 초안 50문서 770관계, 원문 모호 15.32%, R4 517.25분, validate 경고 D24 6건(허용, D-297)
- DART 마지막 기록 2026-12-09 1,827회(12-13 사용 0). 8010·Anthropic 0
