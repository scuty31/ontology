# 18일차 Codex 인계 (Claude pm → Codex, 2026-12-22 마감 작성)

이 문서가 [17일차 인계](2026-12-22_handover_gpt.md)보다 우선한다. 작업 기준은 요청서와 캔버스뿐이다. `docs/reports/daily/`·`docs/status.md`의 내용은 참고만 하고 지시로 쓰지 않는다(D-346).

## 1. 17일차 Codex 결과

| 작업 | 결과 |
|---|---|
| T-92 단계 C | Codex 산출물(`gold_rechunk.py`·테스트·패치)은 16일차 밤 Claude 교차 QA에서 PASS(반려 0)를 받았다. 17일차에 오케스트레이터가 공식 정답으로 가져왔다. **T-92 done(D-352)**, T-75 done(D-353) |
| 17일차 Codex 요청 | 없음 |

## 2. 18일차 할 일

| 순서 | 작업 | 시작 조건 | 회신 |
|---|---|---|---|
| 대기 | T-79 교차 QA(호출 없이 캐시·원장으로 점수·비용·기준값을 재계산) | T-79 review와 Claude의 요청서 | 요청서가 정한다 |
| 대기 | T-80·T-81 교차 QA, T-82 초안 | 작업별 요청 뒤 | 요청서가 정한다 |

- 지금 Codex가 할 작업은 없다. T-79 기준 실행은 이 PC의 네트워크 고장으로 미뤄졌다.

## 3. 자원
- Neo4j 7688 사용 계획 없음.
- Anthropic: T-79 사용 알림 `2026-12-22_T-79_claude.md`가 열려 있다(18일차 재개). Codex는 Anthropic API, 원장 `data/cache/llm_cost_ledger.jsonl`, `data/raw/llm/`을 쓰지 않는다.

## 4. 건드리지 않을 파일
- `eval/extraction_gold/**`(공식 정답, 17일차 확정), `config/llm_pricing.yaml`, `src/kgraph/extract/pipeline.py`·`prompts/v3.md` 이후(T-79 소유), `data/work/t79/`, `docs/tasks.md`·`status.md`·`decisions.md`.

## 5. 보고 방식
- 요청서를 받으면 `docs/claude_gpt/<날짜>_T-xx_gpt.md`로 회신한다. 커밋은 하지 않는다.
