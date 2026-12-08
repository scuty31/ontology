# T-61a 보고서 — 비밀값 검사 보정 (qa-tester, 2026-12-08)

## 변경 요약
- `tests/common/test_config_qa.py` 188~(약 250)행 구역: `_SHA1_FIELD_PAT`·`_SHA1_DENY`·`_SERVICEKEY_PAT`·`_has_secret(상대경로, 텍스트)` 추가, 새 parametrize 17개(`test_secret_scan_units_sha1_and_servicekey`), 실제 `Evidence`+`write_jsonl` 사례 1개, `test_no_secret_literals_in_src_and_tests`가 `_has_secret` 사용(삭제 3줄은 이 함수 내부 줄만).
- `_SECRET_PAT` 정의·기존 7개 사례·검사 대상 디렉터리·확장자 불변. 파일에 40자리 리터럴 없음(`"0a"*19+"01"` 형태로 조립).
- `serviceKey` 규칙은 이름 뒤 선택 따옴표를 허용(JSON `"serviceKey": "..."`도 검출 — 명세보다 약간 넓은 쪽, 강도 증가).
- `docs/qa/secret_scan_note.md` 2026-12-08 절 추가, 캔버스 11장 채움.

## 수치
- 집중: `pytest -q tests/common/test_config_qa.py` -> 56 passed (38 + 새 18).
- 비DB 전체: `pytest -q -m "not neo4j and not live"` -> 986 passed, 11 skipped, 274 deselected, 실패 0 (112s). 실행 시점 미커밋 파일: tests/common/test_config_qa.py, docs/qa/secret_scan_note.md, docs/specs/T-61a.md, (본 보고서).
- 전수 스캔(src/tests/docs) 적중 0 (`test_no_secret_literals_in_src_and_tests` 통과).

## 변이 시험 (모두 원복, cmp 동일 확인)
| # | 변이 | 결과 |
|---|---|---|
| M1 | 이름 거부 목록을 비움 | 1 failed (`api_key_sha1` 검출 사례) |
| M2 | serviceKey 최소 길이 40 -> 400 | 2 failed (인코딩·base64 serviceKey 사례) |
| M3 | `tests/` 경로 조건 제거 | 3 failed (docs/src 경로 사례, S5) |
| M4 | `crtfc_key=` 사례 기대값 True -> False | 1 failed |

## 한계 (기록)
이름 없는 base64 키, `tests/` 아래 `*_sha1` 필드에 넣은 실제 DART 키는 형태로 구분 불가 -> commit-keycheck가 최종 방어선.

## review 요청
pm done-verdict: 집중 명령 재실행 + diff·사례 표 대조(D-107). 커밋 안 함. 변경 파일: 위 3개 + 본 보고서.
