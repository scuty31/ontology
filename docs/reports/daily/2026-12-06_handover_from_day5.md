# 6일차(2026-12-06) Claude 세션 인계 — 5일차에서

## 먼저 읽을 것
1. `docs/reports/daily/2026-12-05.md`: 5일차 결과와 M1 조건 표
2. `docs/decisions.md` D-142~D-154. 특히 D-151 조건표, D-153 사용자 결정, D-154 M1 판정
3. `docs/eval/eval_M1.md` 6·7장(조건·M2 제안)과 `docs/claude_gpt/2026-12-05_T-40_gpt.md`(사실 보정)
4. `docs/status.md` 1·4·5장, `docs/03_milestones.md` M2 절

## 작업 상태
| 구분 | 작업 |
|---|---|
| M1 | **63/63 done, 조건부 Go 확정(D-154)** |
| doing / review / blocked | 없음 |
| 바로 가능 | planner: 03_milestones 반영, PRD Q3·Q4·Q7·Q9 정리 |
| 대기 | C-1~C-3 작업 행(planner 반영 뒤 pm). C-4 SC-03 새 표본(M2 첫 주, 사용자 검수 3~4시간). C-5(M2 첫 재적재). C-6(M2 첫 재수집 전 설계) |
| M2 착수 조건 | C-1~C-3 done, Q3·Q4·Q7·Q9 결정, architect M2 스키마(CQ-10~17) |

## 커밋
- 5일차 커밋 12개(65e565f~5ba17b2)와 마감 묶음(일일 보고, 인계 2개, tasks·status·decisions D-153·D-154)이 있다. 마감 커밋 전 기준으로 origin/main보다 19커밋 앞서 있고, 푸시는 사용자가 정한다.
- 남은 미커밋은 `eval/sc03/sc03_sheet_20261202.csv`(사용자 소유 옛 시트) 하나다. 누구도 커밋하거나 되돌리지 않는다. 사용자가 정한다.

## GPT 대기 작업
- 없음. GPT 인계는 `docs/claude_gpt/2026-12-06_handover_gpt.md`.
- 6일차 GPT 몫은 planner 결과가 나온 뒤 C-1~C-3 중 명세가 분명한 구현이다. 배정은 pm이 D-86 기준으로 한다.

## 사용자 작업
- PRD Q3(에이전트 구현·모델), Q4(LLM 추출 범위·비용 상한), Q7(계열 데이터 출처·공정위 키 발급), Q9(정답셋 라벨링 인력)를 planner 정리를 보고 결정한다.
- C-4 SC-03 새 표본 검수는 M2 첫 주에 한다(D-153 (d)).
- 푸시 시점을 정한다.
- 옛 시트 처리를 정한다.

## 6일차 순서
1. 오케스트레이터가 5일차 마감 커밋을 확인한다(아직이면 commit-keycheck).
2. planner(opus):
   - `docs/03_milestones.md`에 M1 DoD 체크박스, 판정 결과(조건부 Go, D-154), 조건 C-1~C-6, M2 선행 조건을 반영한다.
   - PRD Q3·Q4·Q7·Q9 선택지를 정리한다.
   - C-1의 정확한 전체 건수와 M2 P-1(정렬·필터·limit/offset)을 범위 검토한다.
3. 사용자가 Q 결정을 한다.
4. pm이 C-1~C-3 작업 행과 캔버스를 만든다(`docs/specs/T-xx.md`). C-3 문구는 "최소 disclosed_at 2022-04-26"을 쓰고, "2023-03 시작"은 쓰지 않는다.
5. architect가 M2 스키마를 설계한다(Q 결정 뒤).

## Neo4j
- 7687(실데이터): T-45 재적재 상태다. Entity 57,445, Evidence 14,150, HOLDS_SHARES 98,912, `:Hub` 58. 5일차 쓰기는 0이고 열린 알림도 없다.
- **Docker를 재시작한 뒤에는 `docker port kgraph-neo4j 7687` → `127.0.0.1:7687`을 꼭 확인한다.** 5일차에 컨테이너가 healthy인데 포트가 비어 있었다(D-145). 재기동은 사용자 몫이고, `reset-data`는 쓰지 않는다.
- 7688(테스트): 5일차 사용이 없고 열린 알림도 없다.
- 6일차 예정 사용: 없음(문서 작업).

## 알아 둘 사실
- 테스트 명령(D-82): `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`. 기대값은 752 passed, 6 skipped(tests/e2e), 실패 0. 5일차 마감 결과는 752 passed, 6 skipped, 249 deselected, 실패 0(312.01s).
- e2e: `KGRAPH_E2E=1`과 API 8010(`.venv/Scripts/python -m uvicorn kgraph.api.main:app --host 127.0.0.1 --port 8010`)이 필요하다. 끝나면 API를 종료한다.
- 골든 하네스를 다시 돌릴 때는 **`--report <임시 경로>`를 명시한다**(D-149 (1)). 기본값은 그날의 `eval/reports/cq_{날짜}.md`를 덮어쓴다.
- 데이터 버전: 해소기 0.2.3, 별칭 지문 1368ddae(T-33), 관계 98,912(FY2022 50,243, FY2025 48,669).
- DART: 11,941 / 19,000. 기록 날짜는 2026-12-02이고 4·5일차 호출은 0이다.
- 인용 규칙:
  - 데모 5의 "추가 34·제외 34"는 인용하지 않는다(D-149 (5)).
  - SC-03은 "같은 표본 재측정"이라고 밝혀서 쓴다.
  - 열린 FY2022 관계 7,534개·352사·7,370개는 "GPT 1라운드 오프라인 집계"로 표기한다(D-150).
