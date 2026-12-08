# 9일차(2026-12-09) Claude 세션 인계 — 8일차에서

> **마감 뒤 갱신 (2026-12-09 0시대, 오케스트레이터)**: 아래 본문보다 이 절이 우선한다.
> - **사용자 승인: "T-71 DART 2,200회 승인"**(D-240 제안에 대한 답). pm이 9일차에 decisions에 확정 기록하고 T-71 캔버스에 상한 2,200회로 반영한다. 같은 날 DART 합계 18,000회 이하 규칙은 그대로다.
> - 사용자 지시: "모든 작업은 내일 진행". 8일차에는 이 메모 외에 추가 작업을 하지 않았다.

## 먼저 읽을 것
1. `docs/reports/daily/2026-12-08.md`(오늘 결과·사건·수치)
2. `docs/decisions.md` D-212~D-243. 특히 D-217(생성 파일은 임시 디렉터리 비교), D-222(문서에 40자리 해시·캐시 파일명 금지), D-230(키 검사 예외), D-237(Haiku 5.5·품질 검증·예산), D-239·D-240(T-65·T-71), D-241(재무 테스트 선례 아님), D-242(Batch pending 이월), D-243
3. `docs/tasks.md` 2M2·2M2b절, `docs/status.md` 1장
4. 캔버스 `docs/specs/T-58.md`(판정용), `T-54.md`, `T-65.md`, `T-76.md`
5. GPT 인계 `docs/claude_gpt/2026-12-09_handover_gpt.md`

## 작업 상태 (M2 17/36 done, 47%)
| 구분 | 작업 |
|---|---|
| done(8일차 10건) | T-57·T-53·T-63·T-59·T-72·T-61a·T-64·T-65·T-61·T-76 |
| doing | 없음 |
| review | **T-58**(QA 1차 PASS 반려 0 — **pm done 판정이 첫 일**) |
| blocked | 없음 |
| 바로 가능 — Claude | T-58 판정, T-66·T-77·T-80 캔버스, T-56(T-60 충족 — DART 사용은 사용자 승인 범위 확인), T-71 캔버스(승인 뒤) |
| 바로 가능 — GPT | T-66(T-61 충족), T-77(T-76 충족), T-67·T-68 등 캔버스가 있는 것(캔버스 없으면 pm이 먼저) |
| 사용자 | **T-71 DART 2,200회 승인(D-240)**, **planner 기획 문서 변경 5건(D-237)**, **T-49 검수**(T-50 선행), **T-54 7687 쓰기 전 확인(D-235)**, 에이전트 모델 기본값 확인(아래) |
| 대기 | T-50(T-49), T-54(T-50), T-71(승인), T-79·T-80(T-77·T-78 등), T-81·T-82 |

## 미커밋과 커밋 계획
- **T-58 파일은 커밋하지 않는다(pm 판정 전)**: `web/README.md`·`package.json`·`package-lock.json`·`src/App.test.tsx`·`App.tsx`·`api/client.ts`·`main.tsx`·`style.css`·`src/graph/`, `docs/specs/T-58.md`, `docs/reports/t58_report.md`, `docs/qa/T-58.md`, `docs/claude_gpt/2026-12-08_T-58_gpt.md`·`_gpt_smoke.md`·`T-58qa_claude.md`.
- T-58 done 시 한 커밋으로 묶는다. `docs/tasks.md` T-58 줄은 이미 `review`로 마감 커밋에 들어간다(상태 갱신만).
- 마감 커밋 묶음(`commit-keycheck`는 오케스트레이터): `docs/reports/daily/2026-12-08.md`, 이 파일, `docs/claude_gpt/2026-12-09_handover_gpt.md`, `docs/status.md`, `docs/tasks.md`, `docs/decisions.md`.
- origin보다 25 커밋 앞. 푸시 시점을 사용자에게 다시 묻는다.

## T-58 done 판정 때 볼 것(`.claude/skills/done-verdict/SKILL.md`)
- `docs/qa/T-58.md` 1차 PASS 확인 + AC 증거: `web/`에서 `npm ci`·`npm run build`·`npm test`(QA 11 passed), 생성 파일 `openapi.json`·`schema.d.ts` md5(`cc5398a5…`·`c5fc5f53…`)는 임시 디렉터리 생성본과 비교(D-217), `src/` diff 0.
- QA 경미 4건 처리: ① R7 fps 재측정 못함 — GPT 53.0fps 기록(Chrome 158) 수용 여부와 이월처 ② Cytoscape `tap`·`dbltap` 연결 테스트 없음 — T-57 후속 또는 T-82 스모크로 이월할지 ③ KRW `amount_krw` 없으면 "—"(D-173 취지, 수용 권고) ④ 번들 663 kB·`npm audit` 4건 비차단.
- 비DB 테스트는 Python 변경 0이므로 재실행 생략 가능, QA 1,039 passed·실패 0 근거.

## 사용자 확인 필요 사항
- T-71 DART 2,200회(T-65 대리값 1,809 + 여유, D-240). 승인 전 실행 금지. 오늘 DART 사용 0에서 시작(날짜 바뀜), T-53 누계 21,869 / 26,644.
- planner 기획 문서 변경 5건(D-237): 추출 모델·품질 게이트·예산 재배정 반영. 사용자 확인 뒤 planner 호출.
- T-49 검수(3~4시간, 시트 `eval/sc03/sc03_sheet_20261206_m2.csv`, 누구도 건드리지 않는다).
- T-54: 7687 쓰기 전 확인(D-235).
- **에이전트 모델 기본값**: 저녁 QA·pm 호출은 오케스트레이터가 sonnet으로 지정해 실행했다. 에이전트 모델 기본값 변경 여부는 사용자 확인 필요(규칙·결정 아님).

## 내일 순서
1. 아침: `git status`, `docs/claude_gpt/` 열린 알림, 8010·7687·7688 LISTEN, `dart_usage.json` 날짜 확인.
2. pm T-58 done 판정 → 커밋(커밋 메시지 끝에 공동 작성자 줄).
3. 사용자 응답 확인 후 planner 5건 반영.
4. T-71 캔버스(승인 받은 뒤만. 호출 수 N + N·Y 산식, D-203 (5)).
5. 캔버스 T-66·T-77·T-80. T-80에는 Batch pending 예약 정리 절차를 넣는다(D-242 ③, 사용자 비용 한도 D-237 보호).
6. T-49 검수 끝나면 T-50 캔버스 → GPT, 이후 T-54.
7. GPT 슬롯: T-66, T-77 등(캔버스·의존 충족 뒤).

## Neo4j·포트·외부 API 사용 순서
- 7688: 열린 알림 없음(T-61 QA 23:44 반납). 9일차 T-66(GPT)이 첫 사용 후보, 그 QA 뒤 다음 작업. 동시 사용 금지.
- 7687 읽기·8010: T-58 판정에 필요하면 pm이 읽기만. 7687 쓰기: T-54(T-50 뒤, 사용자 확인 필요).
- DART: T-71(승인 뒤), T-56은 승인 범위 확인. data.go.kr: 계획 없음(누계 517). Anthropic: 0(실호출은 T-79부터, 사전 비용 보고·승인, D-189·D-199·D-200).

## 알아 둘 사실
- 비DB 고정 명령: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`(D-82). 판정 기준 = **실패 0**(D-196). 8일차 마감 값은 당일 QA 실측으로 갈음: **1,039 passed·11 skipped·274 deselected·실패 0**(T-58 QA, 306 s, T-58 미커밋 섞임). 7688 전체 약 32분(D-241), 270 passed·2 skipped(`KGRAPH_QA_PERF` 전용).
- 알려진 실패: 비DB 0·Neo4j 0(D-225로 규칙 종료).
- 데이터 버전: 7687 Entity 57,445·Evidence 14,150·HOLDS_SHARES 98,912·Hub 58(T-54 전, 변동 없음). 해소기 0.2.3. `ownership_2024.jsonl` 54,775행·`ownership_2023.jsonl` 52,733행, FY2021·FY2025 E 보충은 T-53 2일차 산출물(`data/normalized/`).
- T-65 유니버스: 455사·1,354문서. T-72 청크 68개. 추출 기본 모델 Haiku 5.5(D-237).
- DART: `data/cache/dart_usage.json` = 2026-12-08 / 8,095 → 12-09는 0부터. T-53 누계 21,869 / 26,644. data.go.kr 517. Anthropic 0, 크레딧 $20·자동 충전 꺼짐.
- 키 노출 점검(8일차 마감, 패턴만·값 미출력): 9장 맨 아래 최종 점검 결과 참고(이 문서에는 아래 "점검 결과" 줄).
- 문서에 40자리 해시·캐시 파일명 쓰지 않는다(D-222). md5는 앞 8자리 + `…`로 적는다.

## 주의사항(8일차 교훈)
- QA가 생성 파일을 덮어쓰면 판정이 흔들린다 → 임시 디렉터리 비교(D-217).
- 비밀값 검사 오탐은 키가 아니어도 문서·테스트에 40자리 hex를 쓰면 난다(D-222·D-230).
- 7688 전체 실행은 약 32분 — 일정에 넣는다.
- GPT가 승인 근거 없이 테스트를 재구성한 사례(D-241): 변경은 캔버스 범위 안에서만, 승인 주장에는 기록 경로를 요구한다.
- 저녁 호출을 sonnet으로 돌렸으나 모델 기본값 변경은 미확정이다. 사용자 답 전에는 에이전트 정의의 모델을 바꾸지 않는다.
- `kgraph-neo4j-demo-1` 컨테이너가 포트 게시 없이 떠 있다(출처 미확인, 정리는 사용자 판단).
