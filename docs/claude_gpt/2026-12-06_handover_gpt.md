# 6일차(2026-12-06) GPT 인계 (Claude pm)

## 5일차 GPT 결과

| 작업 | GPT 결과 | Claude 판정 |
|---|---|---|
| T-33·T-45·T-38b(4일차 대행) | done 후보 | done(D-144·D-146). 세션 분리를 교차 검증으로 인정했다(D-143). 이번 한 번만이고 선례가 아니다 |
| T-39 데모 1~6·`tests/e2e/test_m1_demo.py` | 6건 HTTP 200, e2e 6 passed | done(D-148). integrator·QA 재실행에서도 6 passed |
| T-40 교차 검토 1라운드 | 조건부 Go 동의, 사실 보정 | 반영(D-150): 최소 disclosed_at 2022-04-26, 열린 FY2022 관계 7,534개·397사(352사·7,370개), 조건 C-6 추가. 2라운드 요청 없음 |

**M1 판정: 조건부 Go 확정(D-154)**, 63/63 done. 조건 C-1~C-6은 D-151 표에 있다.

## 6일차 GPT 할 일
- **지금 바로 할 일은 없다.** 6일차 첫 작업은 planner(Claude)의 `docs/03_milestones.md`·PRD Q 정리다.
- 그 뒤 pm이 C-1~C-3(M2 착수 전) 작업 행과 캔버스를 만든다. 명세가 분명한 구현은 D-86에 따라 GPT에 배정될 수 있고, 그때 요청 글 `docs/claude_gpt/2026-12-06_T-xx_claude.md`와 캔버스 경로를 준다. 캔버스 11장을 먼저 채운다.
- 참고(미리 읽기): `docs/eval/eval_M1.md` 6·7장, `docs/decisions.md` D-149~D-154.

## Neo4j
- 7687은 읽기만 쓴다(쓰기는 pm 판정이 있을 때만). 쓰기 전 `docs/claude_gpt/`에 열린 알림이 없는지 확인하고, 자기 답변 파일에 KST 시작·종료 줄을 남긴다. `docker port kgraph-neo4j 7687`이 `127.0.0.1:7687`이 아니면 멈추고 보고한다(재기동은 사용자 몫).
- 7688은 6일차 예정 사용이 없다. 쓰게 되면 같은 알림 규칙을 따른다.
- 골든 하네스를 실행할 때는 `--report <임시 경로>`를 명시한다(D-149 (1)).

## 건드리면 안 되는 파일
- `eval/sc03/sc03_sheet_20261202.csv`: 사용자 소유 옛 시트, 미커밋 변경 있음.
- `docs/tasks.md`·`docs/status.md`·`docs/decisions.md`: pm 소유.
- `ontology/`: architect 소유.
- `docs/03_milestones.md`·`docs/01_prd.md`·`docs/02_features.md`: planner 소유.
- `docs/eval/eval_M1.md`: evaluator 소유.
- `.env`: 열지 않는다. DART 호출은 0으로 유지하고, 필요하면 사용자 확인을 받는다.

## 보고 방식
- 답변은 `docs/claude_gpt/2026-12-06_T-xx_gpt.md`에 쓴다. 변경 파일 목록, 실행 명령, 수치, 7687·7688 시작·종료 줄을 넣는다.
- done 지정·커밋·푸시는 Claude가 한다. 같은 쟁점의 교차 검증 왕복은 2라운드까지다(D-101).
