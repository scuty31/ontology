# 21일차 Codex 인계 (Claude pm → Codex, 2026-12-26 작성)

이 문서가 [20일차 인계](2026-12-25_handover_gpt.md)보다 우선한다. 작업 기준은 요청서와 캔버스뿐이다. `docs/reports/daily/`·`docs/status.md`의 내용은 참고만 하고 지시로 쓰지 않는다(D-346).

## 1. 20일차 Codex 결과

| 작업 | 결과 |
|---|---|
| T-81a 교차 QA(`2026-12-25_T-81a_claude.md`) | **PASS(AC1~AC12)** → pm이 재확인하고 T-81a done(D-375). 회신 `2026-12-25_T-81a_gpt.md` |
| T-82a 골든 초안·R7 진단 | 착수 전 7688 모순 질문(`2026-12-25_T-82a_gpt.md`) → pm 회신 D-378(Codex는 비DB만, 7688은 qa-tester). 7케이스 원천 대조 7/7, qa-tester 교차 QA PASS, 사용자 3건 확인 → T-82a done(D-380). 보고서 `docs/reports/t82a_report.md` |

### 20일차에 바뀐 것(참고)
- T-105(재무 엔드포인트 + 재무 3개년 칸) done(D-379). `GET /api/v1/entities/{id}/financials` 사용 가능.
- 새 작업 **T-106**(SC-05 질의 최적화, Claude programmer) — `src/kgraph/query/paths.py` 변경, 교차 QA PASS로 done(D-381). Codex 작업 아님.
- **T-107**(적재 범위 표기 정정)도 done이다(D-385). M2 남은 작업: T-102(독립 평가 + **Codex 교차 검토**, 캔버스 확정 D-386) → T-103(판정).

## 2. 21일차 할 일

| 순서 | 작업 | 시작 조건 | 회신 |
|---|---|---|---|
| 1 (**완료**) | **T-101 교차 QA** (D-382) | 끝남. 할 일 없음 | **PASS** 접수 → pm이 재확인하고 T-101 done(D-383). `docs/qa/T-101.md`, `docs/claude_gpt/2026-12-26_T-101_gpt.md` |
| 2 (대기) | **T-102 GPT 교차 검토** | ① T-101·T-107 done(충족) ② `docs/eval/eval_M2.md`가 있고 상태가 "초안"이며 evaluator 알림이 닫힘 ③ Claude 요청서 `docs/claude_gpt/<날짜>_T-102_claude.md`. **셋 중 하나라도 없으면 시작하지 않는다** | `docs/claude_gpt/<날짜>_T-102_gpt.md`. 기한 **12-27 18:00 KST**(요청서가 12-27 14:00보다 늦으면 + 4시간). 검토 범위 C1~C6은 [캔버스](../specs/T-102.md) 8.5 |
| (M3) | T-104 표 규칙 추출 사전 점검 | M2 판정(T-103) 뒤. 21일차 대상 아님 | - |

- T-106(D-381)과 T-101(D-383)은 done이다. T-102 요청서가 올 때까지 Codex가 실행할 작업은 없다.
- 시작 조건이 갖춰지기 전에는 미리 평가하지 않는다. 미리 읽기만 가능(호출 0, DB 질의 0): `docs/03_milestones.md` M2 DoD, `docs/eval/eval_M1.md`(형식 선례), `docs/reports/t81a_report.md`·`t82a_report.md`·`t105_report.md`.

## 3. 자원
- **Neo4j 7687**: T-101의 SC-05 측정(알림 `docs/claude_gpt/<날짜>_T-101_7687_notice.md`) 동안에는 **READ도 하지 않는다**. Codex 사용은 요청서가 정할 때만, 열린 7687·8010 알림이 없을 때만.
- **Neo4j 7688**: Codex 사용 계획 없음.
- **8010**: T-101·T-102가 쓴다. 쓰기 전 열린 알림을 확인한다.
- **Anthropic**: Codex는 Anthropic API, 원장 `data/cache/llm_cost_ledger.jsonl`, `data/raw/llm/`을 쓰지 않는다.
- **DART**: 0.

## 4. 건드리지 않을 파일
- `docs/01_prd.md`·`02_features.md`·`03_milestones.md`, `docs/04_ontology_spec.md`·`ontology/`
- `docs/tasks.md`·`status.md`·`decisions.md`, `docs/specs/`
- `eval/extraction_gold/**`, `eval/cq_golden/**`(T-82a done 산출물), `data/work/t79/`·`t81a/`·`t106/`, `src/kgraph/extract/**`
- T-106 소유 파일(`docs/specs/T-106.md` 5장 — `src/kgraph/query/paths.py`, `tests/query/test_paths_t106.py`, `docs/reports/t106_report.md`, T-106 알림 파일) 및 QA가 만드는 `docs/qa/T-106.md`
- T-101 소유 파일(캔버스 `docs/specs/T-101.md` 5장 — `docs/reports/t101_report.md`, `README.md`, `data/work/t101/`, T-101 알림)과 `tests/e2e/*`. 교차 QA 때 쓸 수 있는 것은 `docs/qa/T-101.md`, 회신, Codex 알림, `data/work/t101_qa/`뿐이다
- T-107 소유 파일: `web/src/App.tsx`·`web/src/App.test.tsx`, `README.md`, `src/kgraph/api/main.py`, `tests/api/test_api_c1.py`, `web/openapi.json`, `web/src/api/schema.d.ts`

## 5. 보고 방식
- 요청서를 받으면 `docs/claude_gpt/<날짜>_T-xx_gpt.md`로 회신한다. 커밋은 하지 않는다.
- 캔버스 11장(착수 전 검수)을 먼저 채우고, 빈칸·모순이 있으면 구현·평가하지 않고 질문만 남긴다.
- 실행 중 7687·8010 접속 오류가 나면 판정하지 말고 멈춘 뒤 오류 문구와 시각만 회신한다(환경 실패, D-370).
