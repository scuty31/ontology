# 비밀값 스캔 보정 노트 (2026-12-03)
- 거짓 양성: `docs/reports/t37_precheck.md`의 DART 캐시 경로 `data/raw/dart/<api>/<40hex>.json`(요청 해시)이 40hex 패턴에 걸림.
- 보정: `tests/common/test_config_qa.py`의 `\b[0-9a-f]{40}\b`는 유지, 바로 뒤 `.json`/`.meta.json`인 경우만 부정 전방탐색으로 제외.
- 전체 git SHA 등 그 밖의 40hex는 계속 실패(문서는 짧은 SHA 관례). 단위 사례 7개 추가(통과 3, 실패 4 포함).

# 2026-12-08 보정 (T-61a, D-226)
- 계기: T-61 가상 근거의 `source_text_sha1`(40자리 16진수)을 JSONL로 직렬화하면 기존 40hex 규칙에 적중.
- 예외(전부 만족할 때만, 검사 전 해당 부분을 자리표시자로 치환): ① 경로가 `tests/` 아래(`src/`·`docs/`는 예외 없음) ② 필드 이름이 `[a-z_]*sha1`(앞이 영숫자·밑줄이 아님) ③ 이름에 `key`·`token`·`secret`·`password` 미포함 ④ 이름 뒤 선택 따옴표·`:` 또는 `=`·선택 따옴표 다음에 40hex가 바로 붙음. 같은 줄의 다른 40hex는 계속 검출.
- 추가 검출: data.go.kr `serviceKey`(대소문자 무시, 이름 뒤 선택 따옴표) + `:`/`=` + `[A-Za-z0-9%+/=]` 40자 이상.
- 판정을 `_has_secret(상대경로, 텍스트)` 한 함수로 모아 전수 스캔과 단위 사례가 같은 코드를 쓴다. 기존 `_SECRET_PAT`·7개 사례·대상 디렉터리·확장자는 불변.
- 단위 사례: 새 parametrize 17개 + 실제 `Evidence`/`write_jsonl` 사례 1개 = 18개 추가(집중 38 -> 56).
- 한계: ① 필드 이름 없이 놓인 base64 디코딩 키는 못 잡음 ② `tests/` 아래 `*_sha1` 필드에 실제 DART 키를 넣으면 형태로 구분 불가 — 커밋 전 `commit-keycheck`(실제 값 대조)가 최종 방어선.
