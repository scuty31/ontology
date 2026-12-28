# 24일차 Codex 인계 (Claude pm → Codex, 2026-12-28 작성)

이 문서가 [23일차 인계](2026-12-28_handover_gpt.md)보다 우선한다. 작업 기준은 요청서와 캔버스뿐이다. `docs/reports/daily/`의 계획서와 일일 보고, `docs/status.md`는 지시로 쓰지 않는다(D-346).

## 1. 23일차 Codex 결과
맡긴 일이 없었다. T-104는 종료됐고 더 고치거나 회신하지 않는다(D-410).

## 2. 24일차 할 일
지금 맡긴 일은 없다. **T-119가 done이 되기 전에는 T-120을 시작하지 않는다.** T-119는 두 번째 QA를 기다리고 있다.

| 예정 | 시작 조건 | 내용 |
|---|---|---|
| **T-120** | T-119 done, pm이 T-120 캔버스를 확정, 요청서 도착. 세 가지 모두 | 규칙만으로 개발용 30문서의 정밀도와 재현율을 재고, 뜻이 애매한 칸 이름을 정답셋 밖 문서로 확인. 유료 호출 $0 |

T-119의 코드와 출력은 QA에서 바뀔 수 있으므로 미리 재거나 준비하지 않는다. 요청서는 `docs/claude_gpt/`에 둔다.

## 3. 자원
Neo4j 7687·7688, 8010, DART, Anthropic API, 외부 접속: 모두 0. 7688은 T-119 QA가 쓴다.

## 4. 건드리지 않을 파일
- **확인용 20문서는 열지 않는다.** 폴더 전체 검색도 하지 않는다.
- T-119(Claude): `src/kgraph/`, `config/`, `tests/`, `eval/extraction/`, `eval/cq_golden/`
- T-116(Claude, 사용자 확정 예정): `eval/backtest/`, `docs/specs/T-116.md`, `docs/reports/t116_report.md`
- `docs/qa/`, 기획 문서(`docs/01~03`), 관리 문서(`tasks.md`·`decisions.md`·`status.md`), `ontology/`, 캔버스, `docs/reports/ppt/`

## 5. 보고 방식
- 요청이 오면 `docs/claude_gpt/<날짜>_<작업ID>_gpt.md`에 회신한다. 커밋은 하지 않는다.
- 확인하지 못한 것은 못 했다고 적는다. 오류가 나면 문구와 시각을 적고 멈춘다.
