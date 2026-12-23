# T-99 보고서 — F-16 (a′) 후처리 `f16-0.2.0`

## 변경 요약
| 요구 | 파일·함수 |
|---|---|
| R1 | `postprocess.py` `PIPELINE_VERSION = "f16-0.2.0"` |
| R2 | `REVIEW_REASONS`에 `SELF_REFERENCE`, `ExtractPolicy.self_reference_names`, `_is_self_reference`(+`_self_ref_key`: 공백 전부 제거 → 바깥 괄호 한 쌍 제거 → 완전 일치) |
| R3 | `_candidate`: `_amount` 뒤·`_resolve` 전 subject/object 검사 → `_Drop("SELF_REFERENCE", "subject"/"object")`(`is_anonymous` 무관). `_resolve`: `method == "UNRESOLVED"` 또는 `UNR:` 접두이면 확신도용 점수 1.0(기존 모의 해소기에 `method`가 없어 `getattr` 사용). 확신도 식 불변 |
| R4 | `drop_report`: `unresolved_endpoint_relations`(유형별, 키 정렬), `unresolved_entities` |
| R5 | `config/extract_policy.yaml`: 버전, `review_reasons`, `self_reference_names` |
| R6 | `tests/extract/test_postprocess_t98.py` 15개(사례 (1)~(10), 6번 파라미터 4개 + 우변/익명, 결정론) |
| R7 | 버전 단언 7개 파일 갱신(`replace("f16-0.2.0", "f16-0.1.4")` 포함) |
| R8 | 옛 규칙 단언으로 실패한 기존 테스트 **없음**(표 비어 있음). `test_postprocess.py` 91~103행 그대로 통과 |

## 완료 조건 결과
1. 새 테스트: 15 passed.
2. 집중 회귀: 착수 기준선 283 → 298 passed (283 + 15), 실패 0.
3. 비DB 전체: `1832 passed, 11 skipped, 330 deselected, 1 xfailed` 실패 0 (322s). T-97·T-79 파일 때문에 실패한 테스트 없음.
4. GOLD_DROPPED: `extraction_eval_t99_gold_check.json` `gold_dropped = []`, `gold_documents = 30` (`--docs-dir data/normalized/docs`, `--manifest data/normalized/manifests/documents_m2.manifest.jsonl`, 출력은 스크래치 폴더. 예측 점수·오류 CSV는 열지 않음).
5. 결정론: `test_determinism`(출력·리포트·검토 대기열 직렬화 2회 동일).
6. `rg "f16-0\.1\.5" src config tests` → `test_postprocess_t95.py`·`test_postprocess_t95_qa.py` 1행 docstring만 남음.
7. `git status --short`: 소유 파일(postprocess.py, extract_policy.yaml, test_postprocess_{qa,t89_qa,t90_qa,t91_qa,t94,t95,t95_qa}.py, 새 test_postprocess_t98.py, 캔버스, 이 보고서) 외 변경은 모두 T-97·T-79 몫(llm.py·pipeline.py·run.py·test_llm_context.py·t97_report.md·test_llm_qa.py·test_pipeline.py·t79_report.md·claude_gpt 파일들·t75_review_4 import_report). 건드리지 않음.

## 한계
- `test_postprocess_t94_qa.py`, `test_postprocess.py`는 수정 필요 없었다.
- 미해소 판정은 `method` 또는 `UNR:` 접두 중 하나면 충족(실제 해소기에서는 동치).
- `unresolved_entities`는 출력 엔터티 중 `UNR:` 접두 수(합치기 뒤).
- tasks.md 상태는 캔버스 6장이 pm 소유라 바꾸지 않음(pm이 review로 변경 필요).
