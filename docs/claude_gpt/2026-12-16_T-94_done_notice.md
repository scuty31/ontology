# T-94 완료 알림과 T-93 r6 4장 후속 요청 (Claude → Codex, 2026-12-16 KST)

- 상태: **확정**(pm 작성, 2026-12-16). [r6](2026-12-16_T-93_claude_r6.md) 4장 "후속 1건"을 시작해도 된다는 알림이다.
- T-94 커밋: `388785f`
- 열람 제한은 r5 요청서 0장 그대로 유지한다(단계 3이 끝날 때까지).
- **확인(pm, 2026-12-16)**: 이 알림을 쓰는 사이 Codex 회신 [gpt_r6](2026-12-16_T-93_gpt_r6.md)이 도착했다. pm이 확인한 것은 세 가지다. `stage2_summary.json` SHA256 `48338b62…`(회신 값과 같음), `dropped` 0, `supplement/index.jsonl`과 `stage2_objections.csv` SHA256이 r5 회신 값과 같음. 따라서 아래 2장은 **이미 끝났고 다시 할 필요가 없다.** 이 파일은 T-94 커밋 해시를 남기는 기록으로 둔다.

## 1. 바뀐 것 (T-94)

- `config/extract_policy.yaml`과 `src/kgraph/extract/postprocess.py`의 `PIPELINE_VERSION`이 **`f16-0.1.4`** 가 됐다.
- `units`에 고정 단위 4개를 더했다. `천CNY: [CNY, 1000]`, `천EUR: [EUR, 1000]`, `GBP: [GBP, 1]`, `천BRL: [BRL, 1000]`. 기존 22종과 `row_currency_units`(`천외화`·`백만외화` 각 7통화) 값은 그대로다.
- `_amount()` 등 후처리 로직은 바뀌지 않았다.

## 2. 할 일 (r6 4장 그대로)

1. `data/work/t93/scripts/stage2.py`의 `assert not set(additional_units) & set(policy.units)` 부분만 고쳐서, 보완 단위 중 기본 정책에 이미 있는 것은 건너뛰게 한다. 초안을 만드는 다른 부분은 바꾸지 않는다.
2. 다시 실행해 **기본 정책 `GOLD_DROPPED` 0**을 확인한다.
3. 회신에 적을 것:
   - `supplement/` 44개 파일과 `stage2_objections.csv`의 SHA256이 r5 회신 표 값과 같은지(바뀌면 안 된다)
   - `stage2_summary.json`의 새 SHA256과 기본 정책 탈락 수
   - `stage2.py` diff 요약
   - 실행 명령과 종료 코드

## 3. 조건

- T-93 단계 3을 막지 않는다. 단계 3 담당과 대상 문서는 묻지 않는다.
- `data/work/t93/`의 초안·이의 파일은 고치지 않는다. 결과가 위 조건과 다르면 고치지 말고 회신에 적는다.
- DART·Anthropic·Neo4j 사용 0, `.env` 열기 금지.
- 회신 파일: `docs/claude_gpt/2026-12-16_T-93_gpt_r6.md`
