# pm 10일차 — T-73 done·사용자 답 기록·`product` 후속 작업(T-84·T-85)·T-74/T-78 순서

- 작성: pm, 2026-12-10 / 절차: `.claude/skills/done-verdict/SKILL.md`
- 결정: D-263(T-73 done), D-264(사용자 답 3건), D-265(T-84·T-85, U-12·U-13), D-266(T-74·T-78 순서·캔버스 개정·요청 보충)
- M2: 22/37 → **23/39 done(59%)**. done 23·review 2(T-66·T-50)·todo 14·doing 0·blocked 0(tasks.md 실측)

## 1. T-73 done 판정 (D-263)

| 체크 | 결과 | 근거 |
|---|---|---|
| 0 캔버스 11장 기입 | 충족 | `git diff docs/specs/T-73.md` = 11장 6줄만(체크 5 + 결과 줄, 입력 버전 llm a3016c8·sections 94b0269·document f5525cb, 기준선 1,179 passed) |
| 1 QA PASS | 충족 | `docs/qa/T-73.md` 1차 PASS, 반려 0, R1~R9·완료 조건 5 PASS |
| 2 AC 증거 | 충족 | QA 표(R1~R9 각 근거), 보고서 5장 CLI 3개 종료 코드 0 |
| 3 pm 재실행 | **139 passed**, 실패 0(21.55s) | `tests/eval/test_extraction_gold.py`(17) + `test_extraction_gold_qa.py`(66) + `tests/common/test_config_qa.py` |
| 3' 비DB 전체 | QA 실측으로 갈음: 1,210 passed·11 skipped·280 deselected·실패 0 | T-73은 새 파일만 추가했다. 트리에 T-66 미커밋 변경이 있고 T-66·T-50 QA가 동시에 진행 중이다(D-196) |
| 4 변경 범위 | 충족 | 미추적 파일은 모두 캔버스 5장 범위 또는 QA 파일이다. `git diff -- src config ontology eval/cq_golden eval/sc03 pyproject.toml`에는 T-66 `store/load*.py`만 있다. `eval/extraction_gold/`는 없다 |
| 5 스펙 위반 | 없음 | `ontology/` 변경 0 |
| 6 키 안전 | 충족 | T-73 파일·QA·보고서에서 40자리 16진수 0건. `__pycache__`는 `.gitignore`로 제외 |

QA 경미 4건 처리:

| # | 내용 | 처리 |
|---|---|---|
| ① | A(추가) 행의 `section_id`/`chunk_id`는 엑셀 변형을 복구하지 않는다 | 수용. 원본이 없어 복구할 수 없고, V9가 잡는다. **가져오기는 항상 `--docs-dir`·`--rcept-list`와 함께 실행한다**: T-74 캔버스 개정 1(R6), `2026-12-10_T-74_claude_r2.md`, `REVIEW_GUIDE.md` |
| ② | CLI `--gold` 기본값 | 수용. 없는 경로면 exit 1로 끝난다 |
| ③ | 보고서 1장이 대응표 형식이 아니다 | 수용. QA 표로 대신한다 |
| ④ | `write_gold`는 파일 단위로만 원자적이다 | 수용. T-75 회차마다 가져오기 전에 `eval/extraction_gold/`를 커밋해 둔다(T-74 개정 1) |

## 2. 사용자 답 (D-264)

1. `product`: (a) 추가. planner가 v0.2.14로 반영했다. `ontology/` 변경은 필요 없다.
2. T-54 7687 쓰기: 진행 승인. 착수 조건은 T-50 done이고, 담당은 integrator다. 시작할 때 시각만 알린다.
3. 푸시: 완료(f362122..fe67829).

## 3. 후속 작업 (D-265·D-266)

| ID | 기능 | 내용 | 담당 | 순서 |
|---|---|---|---|---|
| **T-84** | F-15 | `_RelationFields.product`(선택, required 밖, 빈 문자열 → None), `prompts/v1.md` 1줄, 모의 테스트 | programmer(Claude, sonnet) → qa-tester | 지금. T-85와 한 세션에서 진행한다 |
| **T-85** | F-29 | 정답 형식 17필드, CSV `product` 칸(`ratio_pct` 다음, 값 칸), `PRODUCT_NOT_SUPPLY` 경고, 왕복 테스트 | 같은 programmer → qa-tester | T-84 바로 뒤. QA·done·커밋을 T-84와 함께 한다 |

- **한 묶음으로 처리하는 이유**(코드 대조): `gold_tools.py` 42행 `VALUE_FIELDS`가 `_RelationFields`에서 자동으로 필드를 가져온다. 그런데 386행 `_parse_values`는 `row[key]`를 읽고, `COLUMNS`는 고정이다. 그래서 T-84만 반영하면 가져오기에서 `KeyError` → `CSV_VALUE` 오류가 나고 T-73 테스트가 실패한다.
- **U-12**: v1을 그 자리에서 고친다(`data/raw/llm/`과 원장이 없어 실호출 0을 확인했다). T-79 첫 실호출 이후 프롬프트를 바꾸면 반드시 버전을 올린다.
- **U-13**: ① SUPPLIES_TO가 아닌 행에 `product` 값이 있으면 경고만 하고 값은 그대로 둔다. ② T-78 E9에 `product`를 넣되 보고만 하고 판정에는 쓰지 않는다.
- **GPT 순서**: 슬롯 1은 T-74로, 단계 A를 지금 시작한다. 단계 B는 T-84·T-85 커밋 뒤에 시작하며, 단계 A 회신에서 허가한다. 슬롯 2는 T-67(T-66 done 뒤)과 T-78(T-84·T-85 커밋 뒤) 중 먼저 준비된 것을 넣고, 둘 다 준비됐으면 T-78을 넣는다.
- **캔버스·요청**: T-74 개정 1, T-78 개정 2를 반영했다. 보충 요청 글 `docs/claude_gpt/2026-12-10_T-74_claude_r2.md`·`2026-12-10_T-78_claude_r2.md`를 새로 썼고, 원본은 그대로 두었다. T-78 원 요청은 착수 조건과 E9를 빼면 유효하다.

## 4. 커밋 묶음 (오케스트레이터, commit-keycheck)

| # | 작업 | 파일 | 메시지 초안 |
|---|---|---|---|
| 1 | T-73 done | `eval/extraction/__init__.py`, `eval/extraction/gold_tools.py`, `tests/eval/test_extraction_gold.py`, `tests/eval/test_extraction_gold_qa.py`, `tests/fixtures/extraction_gold/gold/index.jsonl`, `tests/fixtures/extraction_gold/gold/20260331000001.jsonl`, `tests/fixtures/extraction_gold/parsed.json`, `docs/specs/T-73.md`, `docs/qa/T-73.md`, `docs/reports/t73_report.md`, `docs/claude_gpt/2026-12-09_T-73_gpt.md` | `T-73 done: F-29 gold-set tools (JSONL validate, Excel-safe review CSV export/import, reviewer/date), QA PASS, pm 139 passed, non-DB 1210 passed 0 failed (QA); QA minor 4 accepted (D-263)` |
| 2 | pm·planner 문서 | `docs/decisions.md`, `docs/tasks.md`, `docs/status.md`, `docs/specs/T-84.md`, `docs/specs/T-85.md`, `docs/specs/T-74.md`, `docs/specs/T-78.md`, `docs/claude_gpt/2026-12-10_T-74_claude_r2.md`, `docs/claude_gpt/2026-12-10_T-78_claude_r2.md`, `docs/02_features.md`, `docs/reports/planning_d258a_product.md`, `docs/reports/daily/2026-12-10_plan.md`, `docs/reports/pm_day10_t73_done.md` | `pm: day-10 (D-263..D-266) - user answers (product (a), T-54 7687 approved, push done); features v0.2.14 product; new T-84/T-85 canvases (one bundle), U-12/U-13; T-74 rev 1 (stage A now, B after T-84/85), T-78 rev 2, r2 requests; M2 23/39` |

넣지 않는 파일(D-196):
- T-66: `src/kgraph/store/*`, `tests/store/*`, `tests/query/conftest.py`, `tests/eval/test_cq_golden*.py`, `tests/fixtures/store/`, `docs/specs/T-66.md`, `docs/reports/t66_report.md`, `docs/claude_gpt/2026-12-09_T-66_gpt.md`, `docs/claude_gpt/2026-12-10_T-66_qa.md`, `docs/reports/daily/2026-12-10_T-66_codex_qa.md`
- 동시 QA가 만든 파일: `docs/qa/T-50.md`, `tests/store/test_loader_m2_qa.py`. 그 밖에 T-66 미추적 `tests/store/test_loader_m2.py`·`test_loader_m2_unit.py`도 넣지 않는다
- T-50: `eval/sc03/*_result.*`, `docs/reports/t50_report.md`, `docs/specs/T-50.md`, `docs/claude_gpt/2026-12-10_T-50_gpt.md`, `docs/reports/daily/2026-12-10_T-50_codex_qa.md`
- GPT 소유: `docs/reports/daily/2026-12-09_gpt_request_plan.md`
- 판단 보류: `docs/reports/daily/2026-12-09_plan.md`(수정됨). 작성자는 오케스트레이터이고, 넣을지는 오케스트레이터가 정한다.
