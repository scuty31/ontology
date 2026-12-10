# T-86 보고서 — 실데이터 고정값·정답셋 가드 테스트 갱신 (2026-12-10)

- 담당 qa-tester. 상세(테스트별 옛값·새값·독립 근거, 가드 변이 확인, 강도 grep)는 `docs/qa/T-86.md` 1~5장.
- 결과: 대상 8건 전부 통과. 비DB 전체 **1341 passed, 11 skipped, 0 failed**(착수 시 8 failed). `tests/common/test_config_qa.py` 56 passed.
- 변경 파일: `tests/ingest/test_ownership_qa.py`, `tests/ingest/test_ownership_d80.py`, `tests/resolve/test_t31_qa.py`, `tests/eval/test_extraction_gold_qa.py`, `docs/qa/T-86.md`, `docs/specs/T-86.md`(11장), 이 파일. `src/`·`data/`·`eval/` 0, 커밋 0.
- FY2025: 행 `48_857 + 7_288`, 0줄 보고서 `2 + 2`, 추정 최대주주 `67 + 14`(증가분 전부 E 제출사, 단언 추가). 해소 산출물: 5개 연도 관계 {47475, 50243, 52515, 54551, 55907} 등. FY2022 값 불변.
- 가드: `test_no_real_gold_dir_created` → `test_real_gold_dir_state_unchanged_during_module` + 모듈 fixture teardown 비교. 변이 1회 감지 확인 후 원복.
- 남은 문제: ① 투자 dst 해소 출처 분해(MASTER 13,906 등)는 합계만 독립 검증, 세부는 리포트 CSV값. ② 가드는 T-74 진행 중 폴더가 바뀌면 오탐 가능.
