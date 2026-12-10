# pm 10일차 — T-66·T-50 done 판정, T-54 준비, T-67 캔버스 (2026-12-10)

결정: D-268(T-66 done), D-269(T-50 done·해석 한계), D-270(T-54 준비·개정 1, T-67 캔버스·요청). 절차: `.claude/skills/done-verdict/SKILL.md`.

## 1. T-66 — done (D-268)

| 항목 | 근거 |
|---|---|
| 0 캔버스 11장 | GPT 직접 기입, `git diff docs/specs/T-66.md` = 11장 2줄 |
| 1 QA PASS | `docs/qa/T-66.md` 1차 PASS, 반려 0, R1~R10 충족 |
| 2 AC 증거 | QA 표 R1~R10(7688 `-m neo4j` 276 passed·2 skipped PERF·실패 0, 21분 30초) |
| 3 pm 재실행 | `test_loader_m2_unit.py`·`test_loader_m2_qa.py`·`test_loader_m2.py`·`test_loader.py`·`test_loader_qa.py` `-m "not neo4j and not live"` → **38 passed, 56 deselected**, 1.60s. 7688은 QA 실측으로 갈음 |
| 4 변경 범위 | 추적 8파일 + 미추적 테스트 3·픽스처 1·보고서·답변 — 캔버스 5장 안. conftest·cq_golden diff = import + 추출 활동 적재 줄만 |
| 5 스펙 | `git diff --stat -- ontology src/kgraph/store/schema.py src/kgraph/common tests/fixtures/mini_graph config pyproject.toml` 출력 0 |
| 6 키 | 새 파일·보고서·QA 파일 40자리 16진수 0, 키 패턴 0 |

경미 3건: ① 매니페스트 깨진 줄 명시 오류 없음 → 수용(DB 쓰기 전 실패), T-81 캔버스에 사전 읽기 확인 1줄 ② FTC 빈 `api_endpoint`·`basis_date` 무로그 건너뜀 → 수용, T-81 캔버스에 빈 값 0 확인 1줄 ③ 보고서 1,210 → 기록만.
Codex 검증 파일: 커밋 포함, 참고 기록(같은 계열 자체 검증이라 D-91 교차 QA 아님, done 근거는 Claude QA).

## 2. T-50 — done (D-269)

| 항목 | 근거 |
|---|---|
| 0 캔버스 11장 | GPT 직접 기입 |
| 1 QA PASS | `docs/qa/T-50.md` 1차 PASS, 반려 0, AC1~6 PASS, 독립 재계산 일치 |
| 3 pm 재실행 | 시트 md5 `d9f6d8d9…`·메타 `81f188f1…` 불변. `tests/resolve`+`tests/common/test_config_qa.py` → **254 passed**, 6.59s. `_result.json` 192/200·0.96·Wilson 0.9231·버전 단일값·pass true |
| pm 독립 대조 | (b)+(c) 113행 전부 UNRESOLVED·O, 해소 67/67, UNRESOLVED X 8/133 = 0.0602, 직접 UNRESOLVED 20행 중 X 8, 직접 37행 29 O = 0.7838 |
| 4 변경 범위 | 캔버스 4장 출력 4개 + 11장 + QA 파일 |

SC-03 공식 판정 충족. 해석 한계 ①~④는 D-269 본문(M2 evaluator 필수 참조). QA 경미 3건은 보고서 수정 없이 D-269 기록으로 갈음.

## 3. 커밋 묶음 (실행은 오케스트레이터 commit-keycheck)

| # | 작업 | 파일 | 메시지 초안 |
|---|---|---|---|
| 1 | T-66 | `src/kgraph/store/load.py`, `src/kgraph/store/loader.py`, `tests/store/conftest.py`, `tests/query/conftest.py`, `tests/eval/test_cq_golden.py`, `tests/eval/test_cq_golden_qa.py`, `tests/store/test_loader.py`, `tests/store/test_loader_qa.py`, `tests/store/test_loader_m2.py`, `tests/store/test_loader_m2_unit.py`, `tests/store/test_loader_m2_qa.py`, `tests/fixtures/store/ftc_manifest_m2.jsonl`, `docs/specs/T-66.md`, `docs/reports/t66_report.md`, `docs/claude_gpt/2026-12-09_T-66_gpt.md`, `docs/claude_gpt/2026-12-10_T-66_qa.md`, `docs/qa/T-66.md`, `docs/reports/daily/2026-12-10_T-66_codex_qa.md` | `T-66 done: F-09 M2 loader (extraction activities, M2 relation props, pre-load checks, compute_valid_to DART_DOC/FTC, --ftc-manifest), QA PASS, 7688 276 passed 2 skipped (QA), pm non-DB 38 passed; Codex check kept as reference (D-268)` |
| 2 | T-50 + pm | `eval/sc03/sc03_sheet_20261206_m2_result.json`, `eval/sc03/sc03_sheet_20261206_m2_result.md`, `docs/reports/t50_report.md`, `docs/claude_gpt/2026-12-10_T-50_gpt.md`, `docs/specs/T-50.md`, `docs/qa/T-50.md`, `docs/reports/daily/2026-12-10_T-50_codex_qa.md`, `docs/decisions.md`, `docs/tasks.md`, `docs/status.md`, `docs/specs/T-54.md`, `docs/specs/T-67.md`, `docs/claude_gpt/2026-12-10_T-67_claude.md`, `docs/reports/pm_day10_t66_t50_done.md` | `T-50 done: SC-03 new sample 192/200 = 0.9600 (Wilson 0.9231) met, QA PASS, pm 254 passed, interpretation limits recorded (D-269); pm: T-54 canvas rev 1 ready after T-66 commit, T-67 canvas + GPT request (D-270), M2 27/39` |

제외: `docs/reports/daily/2026-12-09_plan.md`(GPT 추가 절, 사용자 판단 대기), `docs/reports/daily/2026-12-09_gpt_request_plan.md`(GPT 소유).
순서: 1 → 2(T-54 착수 조건이 1의 커밋).

## 4. 다음

1. 커밋 1 직후 integrator T-54(사용자에게 시작 시각 알림).
2. GPT T-78·T-74 진행, 슬롯 비면 T-67.
3. M2 evaluator 프롬프트에 D-269 한계.
