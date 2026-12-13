# 13일차 Codex 인계 (Claude pm → Codex, 2026-12-13 마감 작성)

- 기준 커밋: `1095c99`(그 뒤 마감 커밋 1개 예정). origin보다 10커밋 앞, 푸시는 사용자 확인 대기.
- 역할(D-289): Codex 위임은 12-12에 끝났다. Codex는 T-74 판독과 명세가 분명한 구현을 맡는다. QA 지시·`done`·커밋·tasks/status/decisions 수정은 Claude가 한다.
- 먼저 읽을 것: [12일차 기록](../reports/daily/2026-12-13.md), [작업 보드](../tasks.md), 아래 요청 글.

## 1. 12일차 Codex 관련 결과

| 작업 | 결과 | 근거 |
|---|---|---|
| T-90 | Claude 교차 QA PASS, done 유지, 커밋 `f3a5946` | D-293, `docs/qa/T-90.md` |
| T-68·T-69 | Claude 사후 교차 QA PASS, done 유지. 경미 3건은 F-11 API 노출 때 문서화(새 작업 없음) | D-294 |
| T-74 단계 A | 코드·인덱스·0바이트 정답 50개 커밋 `0ccf3df`(done 아님, doing) | D-291 |
| T-91 | 캔버스 수정 1 뒤 Codex 구현 → Claude 교차 QA PASS(반려 0) → **done** | D-295·D-296, `docs/qa/T-91.md` |

## 2. 13일차 Codex 할 일 (우선순위)

| 순 | 작업 | 시작 조건 | 요청 글·캔버스 |
|---|---|---|---|
| 1 | ~~T-91 구현~~ — **done(D-296)**. 할 일 없음 | — | `docs/qa/T-91.md` |
| 2 | **T-74 395블록 대조**: `data/work/t74/final_source_inventory.tsv` 미대조 395블록 → 반영·중복·제외. **D47 33건을 `백만외화`로 작업 사본에 반영(T-91 done이라 지금 가능)**, validate·T-78 정규화(`f16-0.1.3`), D-286 재판정 | 바로 | [요청](2026-12-13_T-74_claude.md) · [Codex 계획](2026-12-13_day11_codex_plan.md) · `docs/specs/T-74.md` |

- T-91 결과는 `2026-12-13_T-91_gpt_r2.md`(또는 `2026-12-14_T-91_gpt.md`), T-74 결과는 `2026-12-13_T-74_gpt.md`(또는 `2026-12-14_T-74_gpt.md`)에 새 파일로 적는다.
- 회귀 기준선을 Codex 환경에서 돌릴 수 없으면 사유만 적는다. Claude qa-tester가 `.venv/Scripts/python.exe`로 재실행한다.

## 3. 공유 자원

- Neo4j 7687·7688, 8010, DART, Anthropic: **13일차 Codex 사용 계획 0**. 12일차 사용 알림은 모두 닫혔다(7687 T-88 읽기, 7688 T-68·T-69 QA 13:03:01 반납).

## 4. 건드리면 안 되는 파일

- `ontology/`(architect), `eval/extraction_gold/` 공식 정답 50개(0바이트 유지)와 `review/` CSV(만들지 않음), `docs/tasks.md`·`status.md`·`decisions.md`(pm), `docs/qa/`(qa-tester)
- T-91 진행 중 T-74는 `config/extract_policy.yaml`·`src/kgraph/extract/`를 고치지 않는다.
- 사용자 작업 T-75(검수)는 T-74 done 뒤라 아직 없다.

## 5. 보고 방식

- 답변 파일에 명령·종료 코드·수치를 적는다. 끝나면 review 요청만 남긴다.
- 범위 변경, 사용자 작업량 증가, 비밀값 노출 의심은 바로 멈추고 답변 파일 맨 위에 적는다.
