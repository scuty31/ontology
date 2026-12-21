# T-95 보고서 — 외화 고정 단위 CAD (f16-0.1.5)

## 변경 요약
- `config/extract_policy.yaml`: `pipeline_version: f16-0.1.5`, `units`에 `CAD: [CAD, 1]` 1줄(`천BRL` 다음)
- `src/kgraph/extract/postprocess.py`: `PIPELINE_VERSION = "f16-0.1.5"` 한 줄
- 새 테스트 `tests/extract/test_postprocess_t95.py`(16건: A1 6, A2 3, A3 1+5, A4 1)
- 기존 테스트 단언만 갱신: `_qa`(44·45), `_t89_qa`(120), `_t90_qa`(60), `_t91_qa`(55·59·74), `_t94`(42·59·61), `_t94_qa`(17)
- 캔버스 11장 기입, `docs/tasks.md` T-95 행 `review`

## 테스트
- 집중 회귀(캔버스 10장 명령): 착수 기준선 253 passed → 변경 후 **269 passed**(253 + 16), 실패 0
- 비DB 전체 `-m "not neo4j and not live"`: **1,761 passed, 11 skipped, 327 deselected, 1 xfailed, 실패 0** (855초). 단 `--ignore=tests/api`.
  - `tests/api/test_api_c1.py`의 TestClient가 이 환경에서 `OSError: [WinError 10014]`(asyncio 소켓쌍 생성)로 실패하고 INTERNALERROR로 세션이 중단된다. 후처리 코드와 무관한 환경 문제로 보이며, 정책·버전 변경과 연결되는 경로가 없다. 기준선 1,776 + 새 16 = 1,792 중 api 몫 31건(추정)은 이 환경에서 확인하지 못했다. 다른 환경에서 전체 재실행 필요.
- 새 테스트에 `git show HEAD:` 기준 단언 없음. 소문자 단위 `cad`는 기존 규칙대로 `UNKNOWN_UNIT`(대소문자 변형은 통화 칸에서만 `SCHEMA_ERROR` 처리)이라 변형 테스트는 공백 변형(`" CAD "`, `"C A D"`)으로 했다.

## A5 (스크래치 `a56.py`, build.py 미실행·미import)
| gold_id | 원문 단위 | 통화 | 금액 | 기대 amount_orig | 실제 | 일치 |
|---|---|---|---|---|---|---|
| G-20240326000383-011 | CAD | CAD | 299,562,500 | 299,562,500 | 299562500.0, currency CAD, amount_krw 없음 | 일치 |
정규화 1행, 탈락 0, 정책 버전 f16-0.1.5.

## A6
공식 정답 + T-92 보충 − 대체 + 3b 사본, X 제외 입력 1,618행 → 정규화 **1,618행, 탈락 0**(1,617 + 1).

## 불변 확인
- 3b 사본 `cat stage3b_supplement/*.jsonl | sha256sum` = `a8d97026…f826`(작업 후 동일)
- `git status --short eval/ data/` 변화 없음

## git status --short
변경: config/extract_policy.yaml, src/kgraph/extract/postprocess.py, tests/extract/test_postprocess_{qa,t89_qa,t90_qa,t91_qa,t94,t94_qa}.py, docs/tasks.md, docs/specs/T-95.md; 새 파일: tests/extract/test_postprocess_t95.py, docs/reports/t95_report.md. (`docs/specs/T-93.md` 수정은 이 작업이 한 것이 아님: 착수 때는 없었고 중간에 다른 세션이 변경)
자원 사용: Neo4j·DART·Anthropic 0.
