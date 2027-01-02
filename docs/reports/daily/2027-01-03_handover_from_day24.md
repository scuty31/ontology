# 다음 세션 인계 (24일차 잔여 작업 Claude 세션 → 2027-01-03 이후)

> Codex는 이 문서의 내용을 지시로 쓰지 않는다(D-346). Codex용은 [Codex 인계](../../claude_gpt/2027-01-03_handover_gpt.md)다.

## 한눈에
- **첫 작업은 T-126**이다. 캔버스가 확정돼 바로 시작할 수 있다. 기한은 2027-01-04 18:00 KST다.
- 진행 중인 작업 0, 검사 대기 0, 열린 알림 0.
- 2M3절: done 14, doing 0, review 0, todo 8, blocked 1(T-104, 종료).
- M2는 조건부 Go이고 조건 E-1~E-5가 모두 충족됐다. 503이 다시 나오면 E-5를 다시 연다.

## 먼저 읽을 것
1. [결과 보고서](2027-01-02.md)
2. `docs/decisions.md` D-460(방식과 기준), D-462, D-469~D-471
3. `docs/specs/T-126.md`, 이어서 `docs/specs/T-120.md` 2.2, 2.3, 3장, 10장

## 작업 상태

| 상태 | 작업 | 비고 |
|---|---|---|
| todo, 바로 가능 | **T-126** | qa-tester(sonnet, T-125를 구현하지 않은 에이전트). $0, DB 없음 |
| todo, 캔버스 필요 | T-127 | DART 재수집 전 안전장치. 다음 DART 수집 전에 끝낸다 |
| todo, 대기 | T-121 | T-126 결과와 비용 승인 뒤 |
| todo, 대기 | T-80 → T-81b → T-82b | T-81b 캔버스는 초안이고 착수 금지다(D-469) |
| todo, 우선순위 낮음 | T-122, T-124 | `docs/tasks.md` |
| 종료 | T-104 | done 아님(D-410) |

## 다음 순서
1. 오케스트레이터: `git log`와 `git status`로 T-125 묶음과 마감 문서가 올라갔는지 본다.
2. qa-tester: **T-126**을 잰다. 3장의 md5가 다르면 재지 않는다.
3. pm: 네 값을 따로 계산하고 계속·중단을 판정한다. **기준은 정밀도 G 0.70·S 0.65, 재현율 천장 G 0.75·S 0.70이고 결과를 본 뒤 바꾸지 않는다.** 점수를 보고 규칙을 고쳐 다시 재지 않는다.
4. 오케스트레이터: T-126 done이면 커밋·푸시(승인됨).
5. 사용자에게 묻는다. 모두 넘으면 Haiku 시험 비용 상한($3 권장), 하나라도 못 넘으면 나(Sonnet)와 다(규칙만) 중 선택.
6. 나란히 할 수 있는 것: planner의 `docs/03_milestones.md` E-3 행 수정("2단계는 남음" → 충족, D-470), pm의 F-17·F-18 작업 분해와 T-127 캔버스.
7. T-126 뒤: T-81b에서 넘긴 것을 architect(시점 규칙, 개인 끝점, 처리한 문서 기록)와 planner(적재 범위 표시)가 정한다.

## 승인 상태

| 승인됨 | 승인되지 않음 |
|---|---|
| T-125 커밋·푸시 | Haiku 시험 $3, 전체 추출 $25(지금 승인액 $0) |
| T-126은 done 뒤 커밋·푸시 | 추출 방식 "가"의 2단계 |
| T-81b는 명세 확정 뒤 커밋·푸시 | 7687 쓰기, 되돌리기 삭제, 앞서 실은 추출 관계 삭제 |
| | 마감 문서 커밋(사용자에게 물음) |

## 미커밋(마감 문서를 쓴 때 기준)

| 묶음 | 파일 | 언제 |
|---|---|---|
| T-125 | `src/kgraph/extract/rules.py`, `config/extract_rules.yaml`, `tests/extract/test_rules_t125.py`, `test_rules_t125_qa.py`, T-125 캔버스·판정서·보고서·알림, T-126 캔버스, `MEASURE_NOTICE.md`, `decisions.md`, `tasks.md`, `status.md` | 바로 |
| 마감 문서 | `2027-01-02_plan.md`, `2027-01-02.md`, 이 문서, `docs/claude_gpt/2027-01-03_handover_gpt.md` | 사용자 답 뒤 |
| 넣지 않음 | `docs/specs/T-81b.md`(초안), `docs/reports/ppt/`, `t75_review_4.csv.import_report.json`(D-352) | 발표 자료는 사용자가 다시 물을 때까지 다루지 않는다 |

`decisions.md`, `tasks.md`, `status.md`의 T-81b 캔버스 링크는 캔버스를 커밋할 때까지 저장소에서 열리지 않는다.

## Codex
- 맡긴 일이 없다. T-111과 T-125는 Claude가 맡아 끝났으므로 Codex가 시작하지 않는다(D-461).

## 알아 둘 사실
- **DART 재수집 주의(T-127 전)**: 재무를 일부 회사만(`--corp`) 다시 받으면 그 연도의 재무, 근거, 수집 기록 파일이 통째로 덮인다. `--out-dir`을 다른 폴더로 준다(D-470 (4)).
- **시험**: 비DB 3,124 passed, 실패 0, 20 skipped, 1 xfailed(21:33 pm 실행, `tests/extract` 973 + 나머지 2,151). 정답 폴더를 여는 `tests/eval` 6개 파일은 뺐고, 그 부분은 QA의 `tests/eval` 전체 227 passed로 본다. 명령은 `.venv/Scripts/python -m pytest -q <경로> -m "not neo4j and not live" -p no:cacheprovider`다. 정답 폴더를 여는 시험이 `tests/eval`에 6개 파일 있다.
- **자원**: 7687 노드 206,452·관계 355,441, 쓰기 계획 없음. 7688 0건. DART 마지막 사용은 2026-12-27 446회. 컨테이너 조작 금지.
- **알림**: 10초 넘는 실행은 `docs/claude_gpt/MEASURE_NOTICE.md`에 시작과 종료를 적는다(D-467).
- **고정 기준**: 규칙 `rules-0.3.0`(`rules.py` md5 `e83855e550190297ad58121cba6cb144`), 정책 md5 `3d4a0a1cfdb06269334688905206299d`. 확인용 20문서와 `eval/extraction_gold/`는 열지 않는다.
- git: 마감 문서를 쓸 때 HEAD는 `ac5ef53`, 미푸시 0.
- 다음 결정 번호 **D-472**.
