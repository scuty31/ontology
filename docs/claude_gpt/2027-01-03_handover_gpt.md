# Codex 인계 (Claude pm → Codex, 2027-01-02 작성)

이 문서가 [이전 인계](2026-12-29_handover_gpt.md)보다 우선한다. 이전 인계의 "T-111은 2027-01-02에 맡겼다"는 더 이상 맞지 않는다. 작업 기준은 요청서와 캔버스뿐이다. `docs/reports/daily/`와 `docs/status.md`는 지시로 쓰지 않는다(D-346).

## 1. 지난 작업의 결과

| 작업 | 결과 |
|---|---|
| T-110, T-120, T-123 | done. 더 고치거나 회신하지 않는다 |
| **T-111, T-125** | 2027-01-02 20시까지 Codex가 멈춰 Claude가 맡았고 **모두 done이다.** Codex는 시작하지 않는다(D-461) |
| T-112 | Claude가 맡아 done |

## 2. 할 일
**지금 맡긴 일이 없다.** T-126도 Claude가 맡는다. 새 요청서가 오기 전에는 시작하지 않는다.

## 3. 자원
- 7687, 7688, 8010을 쓰는 계획이 없다. DART와 Anthropic API는 0이다. 컨테이너를 조작하지 않는다.
- 새 요청을 받으면 10초 넘는 실행은 [알림판](MEASURE_NOTICE.md)에 시작과 종료를 적는다(D-467).

## 4. 건드리지 않을 파일
- **확인용 20문서와 `eval/extraction_gold/`는 열지 않는다.** 폴더 전체 검색도 하지 않는다.
- `src/kgraph/extract/`, `config/`, `tests/extract/`: T-126이 md5를 고정하고 잰다.
- `docs/qa/`, 기획 문서(`docs/01~03`), 관리 문서(`tasks.md`·`decisions.md`·`status.md`), `ontology/`, `docs/specs/`, `docs/reports/ppt/`, `eval/backtest/`

## 5. 보고 방식
- 요청이 오면 `docs/claude_gpt/<날짜>_<작업ID>_gpt.md`에 회신한다. 커밋은 하지 않는다.
- 확인하지 못한 것은 못 했다고 적는다. 오류가 나면 문구와 시각을 적고 멈춘다.
