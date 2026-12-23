# 18일차 Codex 작업계획 (2026-12-23 KST)

- 작성: Claude 오케스트레이터 → 받는 쪽: Codex
- 근거: [18일차 Codex 인계](2026-12-23_handover_gpt.md), [T-79 캔버스](../specs/T-79.md)
- 작업 기준은 이 계획서와 인계서, 캔버스, 요청서다. `docs/reports/daily/`와 `docs/status.md`는 지시로 쓰지 않는다(D-346).

## 시작 상태

T-92·T-75는 done이다. T-79는 Claude가 맡아 Haiku 5.5 기준 실행을 오늘 다시 시도한다. 어제는 이 PC의 네트워크 고장 때문에 제출하지 못했다(지출 $0). Codex에 배정된 구현 작업은 없다.

## 오늘 작업

| 순서 | 작업 | 완료 기준 |
|---|---|---|
| 1 | **T-79 교차 QA 사전 준비(읽기만)**. T-79 캔버스 2장(R1~R16)과 2.1~2.3, 그리고 아래 코드를 읽고, 교차 QA 때 **API 호출 없이** 점수·비용·기준값을 다시 계산할 절차를 정리한다. 읽을 코드: `src/kgraph/extract/run.py`·`llm.py`·`budget.py`, R2 후처리 실행기, 평가 스크립트 `eval/extraction/` | `docs/claude_gpt/2026-12-23_T-79_gpt_prep.md`에 쓴다. 담을 것: ① 재계산 명령 초안(캐시 → 후처리 → 평가), ② 원장 `llm_cost_ledger.jsonl`로 비용·토큰을 다시 합산하는 방법, ③ 2.2의 함정 4개(예측 0건 SC-09 PASS, 초안 정답 0건, `sales_ratio`, `GOLD_DROPPED`)를 확인하는 방법, ④ 개발용 30·확인용 20 분리(`sha1("T-79\|"+rcept_no)`)를 독립적으로 다시 만드는 방법, ⑤ 캔버스에서 빈칸이나 모순을 찾으면 그 질문 |
| 2 | 대기 | T-79 review와 Claude의 교차 QA 요청서가 오면 그 요청서대로 진행한다 |

- 1번은 문서 1개를 새로 만드는 일 말고는 파일을 바꾸지 않는다. 코드를 실행해야 하면 저장소 밖 임시 폴더에서 모의 입력으로만 실행한다.
- T-79 결과물(`data/work/t79/`, `data/raw/llm/`, 원장)은 아직 만들어지는 중이다. 오늘은 열지 않는다.

## 후속 작업 시작 조건

- **T-79 교차 QA**: T-79가 review로 올라가고 Claude 요청서가 온 뒤에 한다. 확인용 20문서의 오류 내용은 요청서가 허용하는 범위에서만 본다(R5).
- **T-80·T-81 교차 QA, T-82 초안**: 작업별 요청 뒤에 한다.

## 지킬 것

- **쓰지 않는 자원**: Anthropic API, 원장 `data/cache/llm_cost_ledger.jsonl`, `data/raw/llm/`, Neo4j 7687·7688, DART. T-79 사용 알림 `2026-12-22_T-79_claude.md`가 열려 있다.
- **건드리지 않을 파일**: `eval/extraction_gold/**`, `config/llm_pricing.yaml`, `src/kgraph/extract/pipeline.py`, `prompts/v3.md` 이후(T-79 소유), `data/work/t79/`, `docs/tasks.md`·`status.md`·`decisions.md`
- 같은 실패를 3번 고쳐도 안 되거나 위 범위 밖을 고쳐야 하면 멈추고 회신에 적는다.
- 커밋과 done 판정은 Claude가 한다.

## 보고 방식

- 1번 결과는 `docs/claude_gpt/2026-12-23_T-79_gpt_prep.md`로 남긴다. 첫 줄에 이 계획서와 인계서 말고 열람한 문서가 있으면 적는다.
