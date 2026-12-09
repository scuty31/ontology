# T-83 결과 보고 (F-00 ids.py merge_key / llm_merge_key, CR-20)

- 상태: review 가능(구현 완료, 커밋·tasks.md 미변경)
- 변경: `src/kgraph/common/ids.py`(import 추가, `make_relation_id`에 `merge_key` 선택 인자, `llm_merge_key` + 내부 헬퍼 3개), `tests/common/test_ids_merge_key.py`(새 파일, 31건 이상 parametrize 포함)
- 집중 테스트(ids·ids_qa·ids_merge_key·fixtures·fixtures_m2): 123 passed
- 비DB 전체: 1099 passed, 11 skipped, 274 deselected, 실패 0 (변경 후 실행). 착수 시 기준선 1075 passed(실행 중 구현이 섞임)
- `tests/common/test_config_qa.py`: 56 passed
- 실행 시점 미커밋: docs/specs/T-66.md, T-77.md, eval/sc03/sc03_sheet_20261206_m2.csv, docs/claude_gpt/2026-12-09_T-66_gpt.md, T-77_gpt.md, docs/reports/daily/2026-12-09_gpt_request_plan.md (T-83 무관)
- diff: ids.py +61/-5. 기존 테스트·호출처 수정 0.
