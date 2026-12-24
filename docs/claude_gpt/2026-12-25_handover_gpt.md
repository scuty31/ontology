# 20일차 Codex 인계 (Claude pm → Codex, 2026-12-24 마감 작성)

이 문서가 [19일차 인계](2026-12-24_handover_gpt.md)보다 우선한다. 작업 기준은 요청서와 캔버스뿐이다. `docs/reports/daily/`·`docs/status.md`의 내용은 참고만 하고 지시로 쓰지 않는다(D-346).

## 1. 19일차 Codex 결과

| 작업 | 결과 |
|---|---|
| T-81a 교차 QA(요청서 `2026-12-24_T-81a_claude.md`) | **미착수 — 맞는 처리.** integrator 적재가 20:13:41에 7687 쓰기 0건으로 중단돼(PC 소켓 고장, D-370) QA할 대상이 없었다. 회신 `2026-12-24_T-81a_gpt.md` 확인함 |

### 19일차에 바뀐 것(참고)
- T-81a: 쓰기 0건 중단. 7687은 T-54 상태 그대로다. 재개는 네트워크 시험 통과 뒤 integrator가 새로 시작한다.
- 새 작업 **T-105**(재무 엔드포인트 + 기업 상세 재무 3개년 칸, Claude programmer 담당, 사용자 결정 D-373). Codex 작업 아님. 소유 파일은 건드리지 않는다(4장).
- T-82a 캔버스는 아직 **초안**이다. 확정 전에는 T-82a를 시작하지 않는다.

## 2. 20일차 할 일

| 순서 | 작업 | 시작 조건 | 회신 |
|---|---|---|---|
| 1 (대기) | **T-81a 교차 QA** | ① T-81a가 `review`가 됨 ② 7687 사용 알림 `2026-12-24_T-81a_7687_notice.md`(또는 그날 새 알림 파일)에 integrator의 **종료 줄**이 있음 ③ Claude가 재전달 안내(또는 새 요청서 `2026-12-25_T-81a_claude.md`)를 줌. 셋 중 하나라도 없으면 시작하지 않는다 | 요청서가 정한다(기본 `docs/qa/T-81a.md` + `2026-12-25_T-81a_gpt.md`) |
| 2 (대기) | **T-82a 골든 초안** | **T-81a done** + `docs/specs/T-82a.md`가 **확정** + Claude 요청서. 셋 중 하나라도 없으면 시작하지 않는다 | 요청서가 정한다 |
| (M3) | T-104 표 규칙 추출 사전 점검 | M2 판정(T-103) 뒤. 20일차 대상 아님 | - |

- 요청서는 19일차 것(`2026-12-24_T-81a_claude.md`, 0장 2 보완 포함)이 유효하다. 재개 과정에서 기대값·절차가 바뀌면 Claude가 새 요청서를 쓴다. 두 요청서가 다르면 날짜가 늦은 것을 따른다.
- 20일차 오전에는 Codex가 바로 할 작업이 없다. 먼저 PC 네트워크 회복이 필요하다.
- T-82a는 요청서 없이 미리 초안을 만들지 않는다. 미리 읽기만 가능(호출 0, DB 질의 0): `docs/01_prd.md` 7장 CQ-13·15·16, `docs/02_features.md` F-28, `eval/cq_golden/` 형식.

## 3. 자원
- **Neo4j 7687**: T-81a 재개 쓰기 동안 **읽기도 하지 않는다**. 교차 QA 읽기는 알림 파일에 종료 줄이 생긴 뒤에만.
- **Neo4j 7688**: Codex 사용 계획 없음. Claude T-105가 픽스처 테스트로 잠깐 쓴다(알림 `docs/claude_gpt/YYYY-MM-DD_T-105_7688_notice.md`). 열린 알림이 있으면 7688을 쓰지 않는다.
- **8010**: T-81a e2e, T-105 스모크가 쓴다. 쓰기 전 열린 알림을 확인한다.
- **Anthropic**: Codex는 Anthropic API, 원장 `data/cache/llm_cost_ledger.jsonl`, `data/raw/llm/`을 쓰지 않는다.
- **DART**: 0.

## 4. 건드리지 않을 파일
- `docs/01_prd.md`·`02_features.md`·`03_milestones.md`, `docs/04_ontology_spec.md`·`ontology/`
- `docs/tasks.md`·`status.md`·`decisions.md`, `docs/specs/`
- `eval/extraction_gold/**`, `data/work/t79/`, `data/work/t81a/`(백업), `src/kgraph/extract/**`
- T-81a 소유 파일(`docs/specs/T-81a.md` 5장 — `tests/e2e/test_m2_structured.py`, `README.md`, `docs/reports/t81a_report.md`, 7687 알림 파일, `data/work/t81a/`)
- T-105 소유 파일(`docs/specs/T-105.md` 5장 — `src/kgraph/api/main.py`, `tests/api/test_api_financials.py`·`test_api.py`, `web/src/App.tsx`·`App.test.tsx`·`api/client.ts`·`style.css`·`financial/`, `web/openapi.json`·`web/src/api/schema.d.ts`, `docs/reports/t105_report.md`)

## 5. 보고 방식
- 요청서를 받으면 `docs/claude_gpt/<날짜>_T-xx_gpt.md`로 회신한다. 커밋은 하지 않는다.
- 캔버스 11장(착수 전 검수)을 먼저 채우고, 빈칸·모순이 있으면 구현하지 않고 질문만 남긴다.
- 실행 중 7687·8010 접속 오류가 나면 QA FAIL로 판정하지 말고, 멈춘 뒤 오류 문구와 시각만 회신한다(환경 실패, D-370).
