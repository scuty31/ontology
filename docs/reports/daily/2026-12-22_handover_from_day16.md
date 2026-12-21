# 17일차 Claude 인계 — 16일차(2026-12-21) 마감 기준

다음 작업일 기준 문서다(날짜 미정, 파일명 `2026-12-22`는 자리표시). 이 문서만 읽고 시작할 수 있다. 세부는 링크를 따른다.

## 먼저 읽을 것
1. 이 문서
2. `docs/decisions.md` **D-347**(Codex `.venv` 실패 처리, 사용자 선택 대기), D-346(단계 C 분담)
3. Codex 중단 회신 [2026-12-21_T-92_gpt.md](../../claude_gpt/2026-12-21_T-92_gpt.md), 요청서 [2026-12-21_T-92_claude.md](../../claude_gpt/2026-12-21_T-92_claude.md)
4. [T-92 캔버스](../../specs/T-92.md) 2.5(C1~C9)·5장·7장·10장 단계 C·11장 단계 C
5. [16일차 기록](2026-12-21.md)

## 한눈에
- M2 **43/49 done(88%)**. doing 2(T-75·T-92), review 0, todo 4(T-79·T-80·T-81·T-82), blocked 0.
- 주 경로: **T-92 단계 C(Codex) → Claude 교차 QA → 오케스트레이터 공식 정답 쓰기 → 사용자 확인 → T-92·T-75 done** → T-79 → T-80 → T-81 → T-82.
- **막힌 곳**: Codex가 `.venv` 실행 실패로 단계 C를 시작하지 않았다(구현 0). 사용자 선택(D-347) 뒤에 재개한다.
- T-79 누적 지연 약 6.5~7일[추정]. D-347 처리가 늦으면 그만큼 늘어난다.

## 작업 상태

| 구분 | 작업 | 상태 | 다음 행동 |
|---|---|---|---|
| doing | **T-92** 섹션 규칙 v2 | 단계 C **Codex 중단**(`.venv` 실패, 구현 0, 질문 1) | 사용자 D-347 선택 → 가·나: 사용자가 Codex 인계서 전달, Codex 재개(회신 `_gpt_r2`) / 다: pm 캔버스 담당 수정 → Claude programmer(opus) |
| doing | T-75 정답셋 검수 | 770건 반영, 문서 50개 DRAFT | T-92 단계 C 공식 정답 쓰기·사용자 확인 뒤 done |
| todo 대기 | T-79 실측 | 캔버스 초안(`f16-0.1.5` 표기 완료) | T-75·T-92 done 뒤 캔버스 확정 + Anthropic 비용 승인 요청 |
| todo 대기 | T-80·T-81·T-82 | - | 순서대로 |
| blocked | 없음 | - | - |
| done(오늘) | T-95(D-343), T-93(D-345) | - | T-93 한계(3R 2.8%, 표본 밖 잔여 누락 가능)는 T-79 보고서 오답 표본 원문 확인 칸으로 받는다 |

## 미커밋과 커밋 계획
- 오늘 커밋 9개 `732bbac`~`616a358`은 **모두 푸시됨**.
- 마감 묶음(오케스트레이터 한 커밋, `commit-keycheck`): `docs/claude_gpt/2026-12-21_T-92_gpt.md`(Codex 회신), `docs/decisions.md`(D-347), `docs/status.md`, `docs/reports/daily/2026-12-21.md`, 이 인계, `docs/claude_gpt/2026-12-22_handover_gpt.md`. 푸시는 사용자 확인 뒤.

## GPT(Codex) 대기 작업
- **T-92 단계 C** — D-347 사용자 선택 뒤 재개. Codex 인계서 [2026-12-22_handover_gpt.md](../../claude_gpt/2026-12-22_handover_gpt.md) 3장에 갈래별 지시가 있다.
- 그 뒤: T-79·T-80·T-81 교차 QA, T-82 초안(작업별 요청 뒤).

## 사용자 작업
1. **D-347 선택**: 가) Codex 임시 Python 3.11 + Claude QA가 `.venv`로 전부 재실행 **[pm 권고]** / 나) Codex 실행 설정에서 기반 Python 폴더 읽기 허용 뒤 `.venv` / 다) 단계 C를 Claude programmer로 재배정.
2. 마감 커밋 푸시 확인.
3. 가·나면 Codex에 인계서 전달.
4. 나중: 단계 C 결과 확인(사용자 질문 0, 정리된 결과만), T-79 Anthropic 실호출 비용 승인(현재 승인 금액 0).

## 다음 작업일 순서
1. `git status`, 열린 사용 알림, `docs/claude_gpt/`에 T-92 새 회신(`_gpt_r2`) 유무 확인.
2. 사용자 D-347 답 → pm이 D 기록(답 반영) → 갈래대로 단계 C 재개.
3. Codex 회신 확인(5장 완료 조건 6개, 입력 SHA256 6개 착수 = 끝, 쓴 Python 경로·버전).
4. **Claude qa-tester 교차 QA**(새 호출, `.claude/skills/qa-verdict/SKILL.md`): `gold_rechunk.py`·`tests/eval/test_gold_rechunk.py`·`default_v2.patch`·사본 왕복을 **`.venv`로** 다시 돌린다 — 새 테스트, 사본 왕복(validate 오류 0, 기존 770행 `chunk_id` 외 변경 0, 행 수 1,712 또는 중복 제외 반영값), 패치 적용 임시 사본 + 재부여 정답 사본에서 비DB 전체 실패 0, 작업 트리 비DB 전체 실패 0. D-347 = 가면 Codex 실행 수치는 참고만 하고 QA의 `.venv` 결과로 판정한다.
5. **오케스트레이터 한 커밋**: 전환 패치 적용 + 공식 정답 `chunk_id` 재부여 + 보충 합치기 + `t75_review_4.csv`(C6·C9).
6. **사용자 확인**(정리된 결과만, 질문 0) → 가져오기 → pm `done-verdict`로 **T-92·T-75 done**.
7. pm: T-79 캔버스 확정 + Anthropic 실호출 비용 승인 요청(사용자).

## Neo4j·외부 자원
- 16일차: 7687 0, 7688 테스트 1개 실행(pm `-k secret` 필터 누락, 사고 기록), 8010 0. 열린 사용 알림 없음. 7687 노드·관계 수는 미확인.
- 17일차 계획도 Neo4j·DART·Anthropic 0(단계 C는 파일·로컬 테스트). **모든 테스트 명령에 `-m "not neo4j and not live"`를 붙인다.** T-79에서 Anthropic을 쓰려면 비용 승인이 먼저다.

## 알아 둘 사실
- **비DB 명령**: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 기준선 **1,798 passed·11 skipped·330 deselected·1 xfailed·실패 0**(16일차 pm, D-345, `tests/api` 포함). `git log b3395db..HEAD -- src tests config eval/extraction` 출력 없음.
- `tests/api` asyncio WinError 10014 간헐 오류는 이 PC 환경 문제다(HEAD 사본에서도 재현, D-343). 다시 나면 HEAD 사본과 비교해 기록하고 실패로 세지 않는다 — 단 재실행에서 통과해야 한다.
- `.venv` = Python 3.11.2(정상, 16일차 마감 확인). Codex 실행 공간에서는 `.venv`가 실패한다(15·16일차 두 번).
- **금액 정책** `f16-0.1.5`(고정 단위 27종).
- **T-92 단계 C 입력**: 공식 정답 `eval/extraction_gold/` 마지막 변경 `c7300bd`(770관계), T-92 보충 `data/work/t92/supplement/` 161행, T-93 보충 `data/work/t93_claude/stage4_supplement/` 781행(SHA256 `0c54669e…b826`), B2 수정 8건 `precheck_b2.csv`. 전체 값은 요청서 1장.
- **문서에 40자 커밋 해시 전체를 쓰지 않는다**(비밀값 문자열 검사 테스트가 40자 16진을 잡는다, 16일차 `9243f89` 사고).
- **DART** 12-15 이후 사용 0, 마지막 기록 12-14 227회. **Anthropic** 실호출 0.
- **Codex 열람 제한은 해제**(D-346). 쓰기 금지는 유지, Codex는 일일 문서·pm 보고를 지시로 쓰지 않는다.
- 결정 기록 다음 번호 **D-348**.

## 마감 뒤 추가 (2026-12-21 밤, D-348) — 위 내용보다 이 절이 우선
- **D-347 종결**: 사용자가 `.venv` = 휴대용 **CPython 3.11.15**(`.venv/python-runtime/…`)를 기준 환경으로 확정했다(D-348). 위 "알아 둘 사실"의 "`.venv` = Python 3.11.2"와 "사용자 작업 1. D-347 선택"은 더 쓰지 않는다. Codex의 사전 변경은 절차 위반 기록만(반려 아님).
- **Codex는 이미 단계 C를 진행했다**(미커밋, 고치지 말 것): `eval/extraction/gold_rechunk.py`, `tests/eval/test_gold_rechunk.py`, `docs/reports/t92_report.md`·`docs/specs/T-92.md`·`docs/claude_gpt/2026-12-21_T-92_gpt.md`, `data/work/t92/stage_c/`. 회신 완료 조건 1·2·3·6 PASS, 4·5는 `tests/api` WinError 10014만 실패. 마감 뒤 pm 문서 묶음 커밋에서 이 파일들은 뺀다.
- 작업 트리 비DB 기대값: Codex 테스트 5개가 있어 **1,803 passed**·11 skipped·330 deselected·1 xfailed.
- **T-96 신설**(todo, M2 **43/50**): [캔버스](../../specs/T-96.md). `tests/api` 세 파일 TestClient 정리 + WinError 10014만 1회 재시도.
- **다음 작업일 순서(갱신)**:
  1. `git status`로 Codex 미커밋 5개 파일이 그대로인지 확인, 열린 사용 알림 확인.
  2. **Claude qa-tester(새 호출) T-92 단계 C 교차 QA** — `.claude/skills/qa-verdict/SKILL.md`, 요청서 `docs/claude_gpt/2026-12-21_T-92_claude.md` 5장 완료 조건 1~6을 **`.venv`(3.11.15)** 로 다시 돌린다(새 테스트, 사본 왕복, 패치 적용 임시 사본 비DB 전체, 작업 트리 비DB 전체). `tests/api` 실패가 나면 D-343 규칙(HEAD 사본 비교, 재실행 통과)을 쓰되 T-96 done 뒤면 실패 0을 요구한다.
  3. **T-96** programmer(sonnet) → 새 qa-tester → pm — 2와 소유 파일이 겹치지 않아 병렬 가능, 6병렬 실행은 2의 전체 테스트와 시간을 겹치지 않게.
  4. 교차 QA PASS → 오케스트레이터 C6·C9 한 커밋(Codex 미커밋 파일 포함) → 사용자 결과 확인 → T-92·T-75 done → T-79 캔버스·비용 승인.
- 결정 기록 다음 번호 **D-349**.

## 마감 뒤 추가 2 — T-96 소켓 조사 중단, 재부팅 필요 (2026-12-21 밤, 오케스트레이터)
- T-96 1차(재시도 1회)·2차(재시도 3회 + 50·100·200ms) 모두 완료 조건 1 미충족(D-349). 오류 위치는 항상 `socket.socketpair()` 안 bind 직후 `listen()` → WinError 10014. 몰려서 난다(한 회차 재시도 28회).
- 원인 후보였던 nProtect Online Security(`nossvc`)를 사용자가 **제거**했다. 그 직후 `tests/api` 20회 반복은 실패가 3 → 19건으로 늘었고, 이어서 **이 PC의 127.0.0.1 TCP bind·listen이 100% 실패**한다(3.11.2·3.11.15, 샌드박스 안팎 모두). 제거 뒤 네트워크 필터가 불완전하게 남은 것으로 추정 → **재부팅 필요**. 로그: 스크래치 `nonos/r1~r20.log`(세션 임시 폴더, 재부팅 뒤 사라질 수 있음).
- 결론 보류: nProtect가 원인인지 아직 모른다. 재부팅 뒤 첫 일: ① 스크래치 없이 `.venv/Scripts/python.exe -c "import socket;[socket.socketpair() for _ in range(2000)];print('ok')"`로 로컬 소켓 정상 확인 ② `tests/api` 단독 20회(현재 conftest의 재시도 요약 줄로 N·M 기록) ③ 결과로 pm이 T-96 판정·D 기록. nProtect 없이 0에 가까우면 원인 확정(은행 사이트 재접속 시 재설치되니 개발 중 주의를 기록).
- **미커밋(T-96, 그대로 둠)**: `tests/api/conftest.py`(새), `tests/api/test_api_c1.py`·`test_api_p1.py`·`test_api_p1_qa.py`, `docs/specs/T-96.md`, `docs/reports/t96_report.md`(새), `docs/decisions.md`(D-349), `docs/status.md`, `docs/tasks.md`(T-96 doing). Codex T-92 단계 C 미커밋 5개도 그대로. 다음 결정 번호 D-350.
- 로컬 소켓이 고장난 동안은 Neo4j·API·테스트 전부 영향을 받는다. 재부팅 전에는 어떤 실행도 하지 않는다.
- **결과(재부팅 뒤, pm D-350)**: nProtect 없이 재부팅한 뒤 `socket.socketpair()` 2,000회 실패 0, `tests/api` 단독 20회(오케스트레이터·QA 각각) 재시도 0, 6병렬×3회 18/18, 비DB 전체 1,803 passed·11 skipped·330 deselected·1 xfailed·실패 0(Codex 테스트 5개 포함). QA 1차 PASS·반려 0(`docs/qa/T-96.md`) → **T-96 done(조건 붙음)**, M2 **44/50(88%)**. 조건: nProtect 환경에서 재시도가 몰린 실패를 흡수하는지는 미입증(완화로만 인정). 원인 nProtect Online Security(`nossvc`) [추정, 강한 정황]. 재시도 완화(R1·R2)는 다른 PC·재설치 대비로 유지, 횟수는 늘리지 않는다. **주의**: 은행·공공 사이트 접속 시 nProtect가 자동 재설치될 수 있고, 그러면 이 오류가 다시 날 수 있다 → 서비스(`nossvc`) 중지 뒤 테스트. T-92 교차 QA는 이제 `tests/api` 포함 실패 0을 요구한다. 다음 결정 번호 **D-351**.

## 마감 뒤 추가 3 — T-92 단계 C 반영까지, C7 전 멈춤 (2026-12-21 밤, 오케스트레이터)
- 재부팅 뒤 T-96 done(D-350, M2 44/50). 푸시 완료(`13bbab8`까지).
- T-92 단계 C: Codex 산출 Claude 교차 QA **PASS, 반려 0**(`docs/qa/T-92.md`) → `d37e0b2`(직전 상태 커밋) → 오케스트레이터 C6/C9 실행 `ab06b8e`: 패치 적용(기본값 v2), `gold_rechunk`로 공식 정답 재부여 + 보충 합치기(770 + 942 = 1,712), `eval/extraction_gold/review/t75_review_4.csv` 생성. validate 오류 0·경고 8, 비DB 전체 1,803 passed·실패 0(소켓 재시도 0). **`d37e0b2`·`ab06b8e`는 미푸시.**
- **멈춘 이유(첫 일)**: T-93 보충분의 "대체" 행 26개(기존 공식 정답 14행을 대신함)가 처리 없이 합쳐졌다. `gold_rechunk.py`에 대체 처리가 없고 보충 행에 대체 표시 열도 없어, **대체된 원래 14행이 공식 정답에 O로 남아 이중 집계될 수 있다**(QA·validate는 금액·이름이 달라 못 잡음). 마감 시점에 pm이 확인 중(대체 원행 14개 gold_id, 처리 규칙, X로 바꾸는 방법, C7 사용자 확인 요약, D-351). pm 결과가 파일로 남아 있으면(`docs/decisions.md` D-351, `docs/tasks.md`, `docs/status.md` 미커밋) 그것부터 읽고, 없으면 같은 확인을 pm에 다시 맡긴다.
- 그다음: 대체 처리 → C7 사용자 확인(보충 942: O 934·M 8 + 대체 원행 처리 + doc_done 50) → `import-csv` → `validate --require-reviewed` 오류 0 → pm T-92·T-75 done → T-79 캔버스 확정·비용 승인 요청.
- 다음 결정 번호: pm이 D-351을 썼으면 D-352.
