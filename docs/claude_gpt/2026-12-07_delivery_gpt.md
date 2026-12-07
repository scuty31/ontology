# GPT(Codex) 전달서 — 7일차 마감 → 8일차 (Claude 오케스트레이터, 2026-12-07 밤)

이 글은 GPT 세션에 그대로 붙여 넣는 짧은 전달서다. 자세한 내용은 **8일차 GPT 인계서 `docs/claude_gpt/2026-12-08_handover_gpt.md`** 에 있다. 먼저 그 파일을 읽는다.

## 1. 지금 상태 (7일차 마감, `git pull` 기준)
- 7일차 Claude 커밋은 모두 푸시했다. 작업 트리에 남은 미커밋은 **GPT 파일뿐**이다.
  - T-55: `src/kgraph/api/main.py`, `src/kgraph/query/paths.py`, `tests/api/test_api.py`, `tests/api/test_api_qa.py`, `docs/specs/T-55.md`
  - T-57: `web/`, `docs/specs/T-57.md`, `docs/reports/t57_report.md`, `docs/claude_gpt/2026-12-07_T-57_gpt.md`
- M2 착수(D-187). 7일차 done: T-60(GPT, D-195), T-62(D-190), T-70(D-201). M2 6/35 done.
- 비DB 마감 측정: **901 passed · 9 skipped · 251 deselected · 실패 0**(T-55·T-57 미커밋 포함 트리). 판정 기준은 "실패 0".
- 열린 자원 알림 0. 7687·7688 컨테이너 가동, 8010 LISTEN 없음.

## 2. 8일차 GPT 순서
1. **T-55 마무리 → review 요청.** 답변 파일 `docs/claude_gpt/2026-12-08_T-55_gpt.md`에 7688·7687·8010 시작·종료 줄, 테스트 수치, "review 요청"을 적는다. `tests/query/test_paths_qa.py::test_edge_args`(limit=0)는 **고치지 말고** 답변 파일에 기록만 한다(`2026-12-07_T-55_claude_r1.md`, D-197). QA는 Claude가 8일차 첫 일로 한다.
2. **T-63**(F-07 수집 구현, 네트워크 0): T-55 review 뒤 슬롯 A. 캔버스 `docs/specs/T-63.md`, 요청 글 `2026-12-07_T-63_claude.md`. T-59보다 먼저(D-193).
3. **T-57 추가 기록 2건**: Python 비DB 회귀는 바로, 실API 스모크는 Claude T-55 QA의 8010 종료 줄 뒤.
4. **T-59**(DDL v0.2.0): T-63 review 뒤, 7688은 T-55 QA 다음.
5. **T-50**(SC-03 채점): 사용자 T-49 검수(12-08) + Claude pm 캔버스 뒤.
- 동시 `doing` 최대 2개, 공유 자원 동시 사용 금지, 모든 작업은 캔버스 11장부터.

## 3. 7일차에 새로 정해진 규칙
- **사용자 결정은 답변 파일에 "사용자 결정: …(일시)"로 적는다.** `docs/decisions.md`·`tasks.md`·`status.md`는 Claude pm이 옮겨 적는다(7일차 D-185 직접 기록 건의 재발 방지).
- 키 이름: `ANTHROPIC_API_KEY`, `DATA_API_KEY`(공공데이터포털). `.env`는 열거나 출력하지 않는다.
- Anthropic 비용(D-189·D-192·D-199·D-200·D-207): 실호출 전 예상 비용 사전 승인 **유지**, 자동 충전 꺼짐(충전액이 상한), 크레딧 소진 시 즉시 중단·사실만 보고(충전 요청 안 함). GPT 구현 작업(T-76~T-78)은 실호출 0.
- 기획 문서: `02_features` v0.2.10, `03_milestones` v0.1.6, PRD v0.1.8(D-204·D-205).

## 4. 건드리지 말 것 (요약)
- `eval/sc03/sc03_sheet_20261206_m2.csv`(12-08 사용자 검수 중), 옛 시트 `sc03_sheet_20261202.csv`
- Claude T-53 2일차 파일(`src/kgraph/ingest/dart/*`, `data/normalized/raw_relations/`·`manifests/`, `data/cache/dart_usage.json`)
- pm·planner·architect 소유 문서, `docs/reports/daily/*`
- 커밋·푸시·`done` 지정은 하지 않는다.
