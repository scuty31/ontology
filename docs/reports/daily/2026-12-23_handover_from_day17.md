# 18일차 Claude 인계 — 17일차(2026-12-22) 마감 기준

## 먼저 읽을 것
1. [17일차 기록](2026-12-22.md) 5장(네트워크)·8장(첫 일)
2. `docs/decisions.md` D-356·D-357
3. [T-79 캔버스](../../specs/T-79.md) 2.0(R15·R16), 2.5(기준 실행 절차, 8번 재제출)
4. `docs/reports/t79_report.md`, 사용 알림 `docs/claude_gpt/2026-12-22_T-79_claude.md`

## 한눈에
- M2 **46/50 done(92%)**. doing 1(T-79), review 0, todo 3(T-80·T-81·T-82), blocked 0.
- T-79는 단계 0이 끝났고 비용 $10 승인을 받았다. 기준 실행은 **미제출**(지출 $0, 서버 배치 0개). 이유는 PC 네트워크 고장이다.
- 다음 결정 번호는 D-358이다.

## 작업 상태

| 상태 | 작업 | 메모 |
|---|---|---|
| doing | T-79 | 기준 실행 대기. 환경 실패 2회(D-357 기준 → 사용자에게 올림 완료) |
| todo(대기) | T-80 | T-79 done 뒤. Anthropic 금액은 합계 상한 $45 안에서 캔버스로 다시 요청한다 |
| todo(대기) | T-81·T-82 | T-80 뒤 |

## 미커밋과 커밋 계획
- 마감 묶음: `docs/reports/t79_report.md`, `docs/claude_gpt/2026-12-22_T-79_claude.md`, 일일 기록, 인계 2개, `docs/status.md`. 미푸시 `4d90dad`와 함께 푸시는 사용자 확인 뒤에 한다.
- `t75_review_4.csv.import_report.json`은 커밋하지 않는다.

## GPT(Codex) 대기 작업
- 없다. T-79 교차 QA는 T-79 review 뒤 요청서로 보낸다.

## 사용자 작업
- 재부팅하고 네트워크 회복 여부를 확인한다. 드라이버·보안 프로그램 조치는 사용자가 직접 한다.
- 회복이 안 될 때: 다음 후보(`ISMgr`·`VBoxNetLwf`)를 점검하거나 WSL 실행을 고른다.
- 기준 실행 뒤: 콘솔의 당일 Haiku 5.5 사용액과 잔액을 확인한다. 반복 회차(v3)를 열기 위한 조건이다(D-356 (3)).

## 다음 작업일 순서
1. **네트워크 시험(재부팅 뒤)**
   - `sc query KingsNET`·`sc query KINGS_IDEF`로 드라이버가 사라졌는지 본다.
   - 간격을 두고 3회 잰다. 기준은 api.anthropic.com HTTPS 20/20 성공, socketpair 1000회 실패 0이다.
2. **회복되면** Claude programmer(sonnet)에게 T-79 재개를 맡긴다(캔버스 2.5 8번).
   - 서버 배치 목록을 다시 조회한다.
   - 예약 파일 `data/raw/llm/batches/pending-d88d07e1….json`을 `data/work/t79/void/`로 옮긴다.
   - socketpair 200회 실패 0을 확인한다.
   - Batch 제출(`--budget-usd 10`) → 수거 → 실패 청크만 동기 재시도 → **멈춤·보고**(R15·R16·원장 재계산·개발용 1차 점수).
3. **회복되지 않으면** 제출하지 않는다. 다음 후보 점검과 WSL 실행 중 하나를 사용자에게 고르게 한다. WSL을 고르면 pm이 캔버스에 실행 환경 절을 더한 뒤에 시작한다.
4. 멈춤점 보고가 오면 pm이 판정하고, 사용자 콘솔 확인을 받아 반복 회차를 허용할지 정한다.

## Neo4j·외부 자원
- Neo4j 7687·7688: 계획 0.
- DART: 0(마지막 12-14 227회).
- Anthropic: T-79 상한 $10, T-79·T-80 합계 상한 $45. 누계 $0. 사용 알림은 **열림(18일차 재개)** 상태다.

## 알아 둘 사실
- 테스트: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`. 마지막 전체 1,803 passed·실패 0(C7 직후). 단계 0 뒤 `tests/extract tests/eval` 554 passed.
- 정답 `335fce8`(1,712행), 청크 규칙 v2(`a963b5f`·`ab06b8e`, 405청크), 프롬프트 v2, 후처리 `f16-0.1.5`. 이 기준은 C8로 고정했다.
- dry-run(`claude-haiku-5-5`, v2): 입력 5,263,963토큰, 출력 상한 1,687,552토큰. 1회 Batch 상단 $0.69, 동기 상단 $1.37.
- 소켓 원인 기록: D-350을 D-357로 보완했다. `TKFWFV`는 제거됐는데도 실패가 남았다. 지금 유력 후보는 KingsNET 잔여 드라이버, 그다음 `ISMgr`·`VBoxNetLwf`다.
- 에이전트는 서비스·드라이버를 멈추거나 지우지 않는다(D-357 (6)).
