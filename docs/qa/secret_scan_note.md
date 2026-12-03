# 비밀값 스캔 보정 노트 (2026-12-03)
- 거짓 양성: `docs/reports/t37_precheck.md`의 DART 캐시 경로 `data/raw/dart/<api>/<40hex>.json`(요청 해시)이 40hex 패턴에 걸림.
- 보정: `tests/common/test_config_qa.py`의 `\b[0-9a-f]{40}\b`는 유지, 바로 뒤 `.json`/`.meta.json`인 경우만 부정 전방탐색으로 제외.
- 전체 git SHA 등 그 밖의 40hex는 계속 실패(문서는 짧은 SHA 관례). 단위 사례 7개 추가(통과 3, 실패 4 포함).
