# pm 작업 기록 — 2026-12-10 10일차 T-84·T-85 done 판정 (D-267)

절차: `.claude/skills/done-verdict/SKILL.md`. 판정: **T-84 done, T-85 done (한 묶음)**.

## 1. 체크리스트

| # | 항목 | 결과 | 근거 |
|---|---|---|---|
| 0 | 캔버스 11장 직접 기입 | 충족 | `docs/specs/T-84.md`·`T-85.md` 11장 체크 전부 [x], 해시(llm a3016c8, postprocess a5d5876, gold_tools 2ff36e5)·기준선 195 passed·질문 없음 |
| 1 | QA PASS | 충족 | `docs/qa/T-84.md`·`docs/qa/T-85.md` 1차 PASS, 반려 0 |
| 2 | AC 증거 | 충족 | T-84 R1~R6, T-85 P1~P8 항목별 근거가 QA 표에 있음. pm 직접 확인: `git diff` — `_RelationFields`에 `product: str \| None = None`(`ratio_pct` 다음) + `field_validator`(공백만 → None), `v1.md` +1줄(R4 문구 그대로), `gold_tools.py` `COLUMNS`에 `product`(`ratio_pct` 다음) + `PRODUCT_NOT_SUPPLY` 경고 3줄 |
| 3 | pm 재실행 | 충족 | 아래 2장 |
| 4 | 변경 범위 | 충족 | `src` diff = `llm.py`(+7 −1)·`v1.md`(+1). `gold_tools.py`(+4 −1). 새 파일: `tests/extract/test_llm_product.py`·`_qa.py`, `tests/eval/test_extraction_gold_product.py`·`_qa.py`, `tests/fixtures/extraction_gold/gold_product/`(2파일). `git diff -- ontology config eval/cq_golden eval/sc03 pyproject.toml tests/eval/test_extraction_gold.py tests/eval/test_extraction_gold_qa.py tests/fixtures/extraction_gold/gold` 출력 0 |
| 5 | 스펙 위반 없음 | 충족 | `ontology/` 변경 0. `kg:product`는 기존 속성(F-16 CR-13), 결정 D-264·D-265 있음 |
| 6 | 키 안전 | 충족 | 새 테스트·픽스처·보고서·QA 파일 40자리 16진수 0건, `sk-ant`·`api_key=` 0건. `test_config_qa` 통과 |
| - | 실호출 0 | 충족 | `data/raw/llm/`·`data/cache/llm_cost_ledger.jsonl` 둘 다 없음 |

## 2. pm 재실행

- `.venv/Scripts/python -m pytest -q tests/extract tests/eval/test_extraction_gold.py tests/eval/test_extraction_gold_qa.py tests/eval/test_extraction_gold_product.py tests/eval/test_extraction_gold_product_qa.py -m "not neo4j and not live" -p no:cacheprovider` → **232 passed**(7.47s). QA 기록 212는 QA 보강 20건(11 + 9) 추가 전 수치 → 212 + 20 = 232로 일치.
- 위 + `tests/common/test_config_qa.py` → **288 passed**·실패 0(10.21s).
- 비DB 전체: QA 실측 **1,337 passed·11 skipped·280 deselected·실패 0**(139s)으로 갈음. 이유: 트리에 T-66 미커밋 변경이 있고 T-66 QA(7688)가 진행 중이며, T-84·T-85 변경은 `store`·`query`와 겹치지 않는다(D-196·D-263 선례).

## 3. QA 경미 4건 처리

| # | 내용 | 처리 |
|---|---|---|
| ① | T-84 R5 ⑥ "16→17"은 `rel_type` 포함 수 | 모순 아님. T-84 캔버스 12장에 정오 1줄, 본문 유지 |
| ② | `llm.py` 작업 트리 CRLF(HEAD LF) | 조치 없음. `.gitattributes` `* text=auto eol=lf`, `git ls-files --eol` = `i/lf w/crlf attr/text=auto eol=lf` → 스테이징 때 LF로 정규화(`git diff`도 7줄만 잡음). 두 캔버스도 같은 상태. 커밋 뒤 `git ls-files --eol src/kgraph/extract/llm.py`가 `i/lf`이면 끝 |
| ③ | `product` 앞뒤 공백: JSONL 보존, CSV 가져오기 제거 | P5 명시 규칙이라 유지. T-78 E9는 양쪽 `normalize_ws` 비교라 평가 영향 0. **T-74 캔버스 개정 2**: A14에 "앞뒤 공백은 넣지 않는다" 1문장(11장 빈칸 = GPT 미착수라 본문 수정, 범위·완료 조건 불변) |
| ④ | 옛 CSV `CSV_HEADER` 거부 | P6 명시 규칙. 실제 검수 CSV 아직 없음 → 영향 0, 조치 없음 |

## 4. 커밋 묶음 (오케스트레이터, commit-keycheck)

| # | 작업 | 파일 | 메시지 초안 |
|---|---|---|---|
| 1 | T-84·T-85 + pm 문서 | `src/kgraph/extract/llm.py`, `src/kgraph/extract/prompts/v1.md`, `eval/extraction/gold_tools.py`, `tests/extract/test_llm_product.py`, `tests/extract/test_llm_product_qa.py`, `tests/eval/test_extraction_gold_product.py`, `tests/eval/test_extraction_gold_product_qa.py`, `tests/fixtures/extraction_gold/gold_product/20260331000001.jsonl`, `tests/fixtures/extraction_gold/gold_product/index.jsonl`, `docs/specs/T-84.md`, `docs/specs/T-85.md`, `docs/specs/T-74.md`, `docs/qa/T-84.md`, `docs/qa/T-85.md`, `docs/reports/t84_report.md`, `docs/reports/t85_report.md`, `docs/reports/t84_t85_report.md`, `docs/reports/pm_day10_t84_t85_done.md`, `docs/decisions.md`, `docs/tasks.md`, `docs/status.md` | `T-84+T-85 done: product optional field (F-15 _RelationFields + prompt v1 1 line, blank -> None) and gold tools product column/PRODUCT_NOT_SUPPLY warning (F-29), QA PASS x2, pm 232 passed, non-DB 1337 passed 0 failed (QA); QA minor 4 handled, T-74 canvas rev 2 (A14 no leading/trailing spaces) (D-267), M2 25/39` |

**넣지 않음**(D-196): T-66 — `src/kgraph/store/load.py`·`loader.py`, `tests/store/*`(수정·새 파일), `tests/query/conftest.py`, `tests/eval/test_cq_golden.py`·`_qa.py`, `tests/fixtures/store/`, `docs/specs/T-66.md`, `docs/qa/T-66.md`, `docs/reports/t66_report.md`, `docs/claude_gpt/2026-12-09_T-66_gpt.md`, `docs/claude_gpt/2026-12-10_T-66_qa.md`, `docs/reports/daily/2026-12-10_T-66_codex_qa.md`. T-50 — `eval/sc03/sc03_sheet_20261206_m2_result.json`·`.md`, `docs/qa/T-50.md`, `docs/reports/t50_report.md`, `docs/specs/T-50.md`, `docs/claude_gpt/2026-12-10_T-50_gpt.md`, `docs/reports/daily/2026-12-10_T-50_codex_qa.md`. 그 밖 — `docs/reports/daily/2026-12-09_plan.md`(수정분), `docs/reports/daily/2026-12-09_gpt_request_plan.md`.

주의: `docs/status.md`·`tasks.md`·`decisions.md`에는 이번 pm 갱신만 들어 있다(시작 시 미변경 확인). `git add`는 파일 이름을 하나씩 지정한다(`git add -A`·디렉터리 단위 금지 — `tests/eval/`·`docs/qa/`에 T-66·T-50 파일이 섞여 있음).

## 5. GPT 전달 문구 (커밋 뒤, `<HASH>` 자리는 오케스트레이터가 채움)

새 요청 글은 만들지 않는다. 기존 r2 두 파일이 "커밋 해시와 함께 알림"을 전제로 쓰여 있다.

**T-78 착수 알림(GPT 슬롯 2)** — 전달 파일: `docs/claude_gpt/2026-12-09_T-78_claude.md`(원 요청) + `docs/claude_gpt/2026-12-10_T-78_claude_r2.md`(보충), 캔버스 `docs/specs/T-78.md`(개정 2).

> T-84·T-85가 done·커밋됐습니다(커밋 `<HASH>`, D-267). T-78 착수 조건(D-266 (2))이 모두 충족됐으니 시작하세요. 캔버스 `docs/specs/T-78.md` 11장에 이 해시를 적고, `src/kgraph/extract/llm.py`·`prompts/v1.md`·`eval/extraction/gold_tools.py`가 `git diff` 0인지 확인하세요. `GoldRelation.product`는 이제 있고, JSONL에는 `product` 키가 항상 쓰입니다(null 포함). 앞뒤 공백은 정답 JSONL에서 보존되므로 E9 비교는 캔버스대로 양쪽 `normalize_ws` 뒤에 하세요. 답변은 `docs/claude_gpt/{착수일}_T-78_gpt.md`.

**T-74 (단계 A 진행 중 GPT에게 — 참고 알림)** — 전달 파일: `docs/claude_gpt/2026-12-10_T-74_claude_r2.md`, 캔버스 `docs/specs/T-74.md`(개정 2).

> T-84·T-85가 커밋됐습니다(`<HASH>`). 단계 B 허가는 D-266 (1)대로 단계 A 결과에 대한 pm 선정 확인 회신에서 함께 드립니다(단계 A 끝에서 멈추세요). 캔버스가 개정 2로 바뀌었습니다: A14 `product` 값에 앞뒤 공백을 넣지 않습니다(JSONL은 공백을 보존하고 CSV 가져오기는 지우기 때문에 왕복 때 값이 달라짐). 11장 "단계 B 착수 전 T-84·T-85 커밋 확인(해시: )" 칸에 `<HASH>`를 적으세요.

## 6. 진척

- M2 **25/39 done(64%)**. tasks.md 실측(T-48~T-85 + T-61a): done 25·review 2(T-66·T-50)·todo 12·doing 0·blocked 0.
- 다음: ① 오케스트레이터 커밋 ② GPT T-78 착수 알림 ③ GPT T-74 단계 A → pm 회신(단계 B 허가) ④ qa-tester T-66·T-50 → pm done → GPT T-67 / integrator T-54.
- 사용자 확인 필요: 새 항목 없음.
