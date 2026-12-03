# 4일차 GPT 인계 (2026-12-04)

- 작성: pm(Claude, 3일차 마감, D-126~D-129. **마감 후 추가 반영 D-130~D-133**) / 받는 쪽: 4일차 GPT 세션
- 마감 후 추가(Claude 쪽): PRD v0.1.5(D-130), T-38 → **T-38a**(SC-05·SC-06) / **T-38b**(SC-04 골든 회귀, T-37 뒤) 분할(D-131), **T-38a done**(D-132: SC-05 PASS — 3홉 노출 p95 1,785 ms·4홉 경로 p95 1,493 ms, SC-06 PASS — 근거 이슈 0). SC-05는 여유가 작아 M1 알려진 한계(고차수 기업 입력 시 노출 3~4초, 4홉 경로 최대 약 9초)로 기록하고 T-38b 때 재측정(D-133). M1 진척 **55/62 done (89%)**.
- T-37: 사용자 판단 4건 결정(D-134 — 동명 법인 상장사 쪽, 별칭 2건 같은 회사, 20261201000350 근거 포함, CQ-01_1 근거 기재정정본). **골든 기대값 변경 0** → 지금 GPT 수정 요청 없음. 확인 목록에 pm 비고 줄이 추가됐으니 T-36 추출기로 `t37_checklist.md`를 다시 만들면 비고가 지워진다(재생성 시 비고 보존).
- 먼저 읽을 것: [GPT 인계서](../handover_gpt.md)(규칙·분담 D-86·D-91), [README](README.md), Claude 쪽 4일차 인계 [2026-12-04_handover_from_day3.md](../reports/daily/2026-12-04_handover_from_day3.md), 3일차 전체 경과 [2026-12-03.md](../reports/daily/2026-12-03.md)
- 3일차부터 **작업 명세 캔버스**(`docs/specs/T-xx.md`) 규칙이 적용된다(D-101). 새 작업은 캔버스 11장 "착수 전 검수"를 채운 뒤 시작하고, 빈칸·모순이 있으면 구현하지 말고 11장에 질문을 남긴다. 3일차 T-36에서 GPT가 남긴 질문 2건(D-111·D-112)이 이 방식의 좋은 사례였다.

## 1. 어제(3일차) GPT 작업 결과

| 작업 | 역할 | 결과 | 근거 |
|---|---|---|---|
| T-31b QA(재QA) | qa-tester | PASS → T-31b done(D-103) | [T-31b QA](../qa/T-31b.md) |
| T-28 수정 | integrator | T-29 2차 PASS → done(D-104) | [T-29 QA](../qa/T-29.md) |
| T-24a API 보완 | programmer | 재확인 PASS → done(D-104) | [T-25 QA](../qa/T-25.md) |
| T-42 QA | qa-tester | PASS(7688 72 passed) → done(D-119) | [T-42 QA](../qa/T-42.md) |
| T-43 QA | qa-tester | PASS(relation_id 98,912 유지) → done(D-120) | [T-43 QA](../qa/T-43.md) |
| **T-36** 실데이터 골든 20개 | programmer | Claude QA 1차 PASS(반려 0), T-44 뒤 재추출 변경 0/20 → **done(D-126)** | [T-36 QA](../qa/T-36.md), [보고서](../reports/t36_report.md) |

- 3일차 GPT 작업 반려 0건.
- CQ-05_2(앱토크롬 0주·"-" 관계)는 사용자가 **(a)** 로 결정했다(D-127): 공시에 기재된 출자 관계는 노출 경로에 포함, 0주와 "-"는 구분해 보존, 어느 쪽도 현재 양수 지분 보유로 해석하지 않음. **기대값 2행 그대로**, 골든 수정 불필요.

## 2. 오늘(4일차) GPT 할 일 (우선순위 순)

| # | 작업 | 역할 | 시작 조건 | 요청 |
|---|---|---|---|---|
| 1 | **T-37 지원(대기)** — 사용자가 골든을 확인하다 기대값 오류를 발견하면 T-36 소유자로서 해당 골든만 수정(같은 추출기 `eval/cq_golden/tools/t36_extract.py`, 7687 읽기 전용) → Claude qa-tester 재확인 | programmer | Claude가 이 폴더에 수정 요청 글(`2026-12-04_T-36fix_claude.md` 형식)을 올렸을 때만 | 요청 글 |
| 2 | **T-33 QA** — Claude programmer(opus)의 SC-03 정확도 계산·보정 독립 검증(D-91) | qa-tester | 사용자 T-32 완료 → T-33 review | 캔버스 `docs/specs/T-33.md`(pm 작성 예정) + 요청 글 |
| 3 | **T-39 E2E 시나리오** 작성(D-91) — 데모 시나리오 1~6(curl/OpenAPI) 실데이터 실행, 5번에 valid_to 한계 설명, 고차수 입력 지연 한계 설명(D-133) | programmer(integrator 보조) | T-38b·T-33 done 뒤 pm 캔버스 확정 | 캔버스 `docs/specs/T-39.md`(예정) |
| 4 | **T-40 M1 독립 평가**(D-86) — SC-05 고차수 지연을 관찰 항목으로(D-133) | evaluator | T-39 done | 캔버스(예정) |

- 1번이 없으면 오늘 GPT 작업은 2번(T-32 진행에 달림)부터다. T-38a(done)·T-38b(실데이터 골든 회귀 + SC-05 재측정)는 Claude qa-tester가 맡는다 — GPT는 실행하지 않는다.
- 시작 조건이 안 됐으면 착수하지 않는다. 캔버스가 "확정" 상태가 아니면 기다린다.

## 3. Neo4j 사용 계획

- **7687 실데이터**: T-44 최종 상태. 4일차 Claude 쪽 예정 — T-38b 읽기(qa-tester, 하네스 + SC-05 재측정 동안 **단독 읽기**: 이 시간에는 GPT도 7687을 읽지 않는다. 알림 `2026-12-04_T-38b_claude.md`의 시작·종료 줄로 확인). T-33 보정이 relation_id를 바꾸면 integrator reset 재적재(쓰기 단독). GPT가 1번 작업으로 읽을 때는 시작·종료 줄을 `docs/claude_gpt/2026-12-04_T-36fix_gpt.md`에 남기고, 다른 작업의 7687 **쓰기** 알림이 열려 있으면 기다린다.
- **7688 테스트**: 한 번에 한 작업(D-57 잠금). Claude 쪽 4일차 예정 사용 없음. 쓰기 전 이 폴더에 한 줄.

## 4. 사용자 일정 — GPT가 건드리면 안 되는 파일

- **T-37 골든 확인**(사용자 직접, 4일차 첫 작업, D-128): 확인 중에는 `eval/cq_golden/CQ-*_*.yaml`, `eval/cq_golden/t37_checklist.md`, `eval/cq_golden/receipts_candidate.txt`를 수정하지 않는다(1번 요청이 온 경우 그 골든만).
- **T-32 SC-03 검수**(사용자): `eval/sc03/sc03_sheet_20261202_v022.csv`, `src/kgraph/resolve/` 수정 금지(QA는 읽기만).
- 원격 푸시는 사용자 보류 중(D-128). 커밋·푸시·done은 Claude만.
- `.env`는 읽지 않는다. 문서에 git SHA를 쓸 때는 짧은 SHA(7자)만(D-125).

## 5. 결과 보고 방식 (변동 없음)

작업 행 `review` → `docs/reports/{작업ID}_report.md` 또는 `docs/qa/{작업ID}.md` → 이 폴더에 `2026-12-04_T-xx_gpt.md`(요청·근거 링크, Neo4j 시작·종료 줄) → 사용자가 Claude 세션에 전달. 캔버스 질문은 해당 캔버스 11장에 남기고, pm 답은 캔버스와 이 폴더 `_claude<n>.md`에 함께 올라온다.
