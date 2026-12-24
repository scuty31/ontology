# 20일차 인계 (19일차 Claude 세션 → 20일차, 2026-12-24 마감 pm 작성)

> Codex는 이 문서의 내용을 지시로 쓰지 않는다(D-346). Codex용은 [20일차 Codex 인계](../../claude_gpt/2026-12-25_handover_gpt.md)다.

## 먼저 읽을 것
1. [19일차 기록](2026-12-24.md) 1·5·8장
2. `docs/decisions.md` **D-370**(T-81a 중단 판정·재개 절차 (4)), **D-373**(T-105 신설·T-82a 확인 3건), D-369(T-81a 기대값), D-371(T-82a 초안)
3. 캔버스: `docs/specs/T-81a.md`(확정), `docs/specs/T-105.md`(확정), `docs/specs/T-82a.md`(초안)
4. `docs/tasks.md` 241행 "[D-373] M2 마감 경로 갱신"

## 한눈에
- M2 **50/56 done(89%)**. doing 1(T-81a, 중단·재개 대기), review 0, todo 5(T-82a·T-105·T-101·T-102·T-103), blocked 0.
- **PC 소켓 고장이 모든 다음 일을 막고 있다.** 19일차 21:13 pm 시험: socketpair 200/200 실패, 7687 TCP 0/20. Wi-Fi를 꺼도 실패(PC 내부 문제), 외부 TCP 443도 실패, ping은 성공. 원인 미확정(`KingsNET`·`KINGS_IDEF` Running, IPinside LWS Agent 있음). 에이전트는 서비스·드라이버·컨테이너를 멈추거나 지우지 않는다(D-357 (6)).
- 마감 경로: **T-81a ∥ T-105 단계 1 → T-81a done → T-82a ∥ T-105 단계 2·done → T-101 → T-102 → T-103**.

## 작업 상태

| 구분 | 작업 | 비고 |
|---|---|---|
| doing | **T-81a**(integrator opus) | 쓰기 0건으로 중단. 재개는 네트워크 시험 통과 뒤 D-370 (4) 절차대로. 2단계 산출물 `docs/reports/t81a_report.md`·`tests/e2e/test_m2_structured.py`(미커밋), 백업 `data/work/t81a/backup/` 7개·`MD5SUMS.txt`(git 제외). R4(SC-05 적재 전)는 무효 → 재측정 |
| review | 없음 | |
| todo 바로 가능(네트워크 시험 통과 조건) | **T-105 단계 1**(programmer sonnet) | 캔버스 확정. 착수 조건에 당일 네트워크 시험(socketpair 200회 실패 0) 포함. 실행 중 소켓 오류 실패는 코드 결함·QA FAIL로 세지 않음. R10은 7688만(알림 필수) |
| 대기 | T-105 단계 2(T-81a done 뒤, 8010·7687 읽기), T-82a(T-81a done → pm 캔버스 확정 → Codex 요청서), T-101(T-81a·T-82a·T-105 done), T-102(T-101), T-103(T-102) | |
| blocked | 없음 | |

## 미커밋과 커밋 계획
- 마감 커밋 뒤 남는 미커밋: `docs/reports/t81a_report.md`·`tests/e2e/test_m2_structured.py`(T-81a done 때 함께 커밋), `eval/extraction_gold/review/t75_review_4.csv.import_report.json`(커밋하지 않음, D-352).
- T-105 소유 파일은 T-81a 소유 파일과 겹치지 않는다(T-105 캔버스 5·6장). `tests/e2e/test_m2_structured.py`·`README.md`·`docs/reports/t81a_report.md`는 T-81a 소유.
- 미푸시: `181ed6d`·`6298128` + 19일차 마감 커밋. **외부 TCP 회복 + 사용자 확인 뒤 푸시**.

## GPT 대기 작업
- **T-81a 교차 QA**: 19일차 요청서 `docs/claude_gpt/2026-12-24_T-81a_claude.md`가 그대로 유효(0장 2 보완 포함). Codex는 중단을 확인하고 미착수 회신(`2026-12-24_T-81a_gpt.md`). T-81a가 `review`가 되면 오케스트레이터가 "재개 완료·review" 한 줄과 함께 다시 전달한다(요청서 갱신이 필요하면 `2026-12-25_T-81a_claude.md`로 새로 쓴다).
- **T-82a 골든 초안**: T-81a done + 캔버스 확정 + 요청서 뒤.

## 사용자 작업
1. **소켓 조치(급함)**: D-357 (6) 갈래 — Kings i-Defense(KingsNET·KINGS_IDEF) 제거 등. 12-22에 회복된 때 무엇을 했는지 기억나면 공유.
2. T-81a 재개 시각 알림 받기(7687 쓰기 동안 7687 UI·다른 세션·8010 데모 안 씀).
3. 푸시 확인(외부 TCP 회복 뒤).
4. (21일차 예상) T-82a 확인 3건 U-A·U-B·U-C(약 20~30분).
5. (기록용, 급하지 않음) 콘솔 잔액 $40 기준과 원장 사이 약 $4.8 차이.

## 내일 순서
1. 오케스트레이터: 20일차 계획서 → 사용자 확정. 사용자 소켓 조치 결과 받기.
2. 오케스트레이터: **네트워크 시험** — socketpair 200회 실패 0 + 7687 TCP 성공 + 컨테이너 healthy(+ 외부 HTTPS, 푸시용). 실패면 아무 작업도 시작하지 않고 사용자에게 D-357 (6) 갈래로 다시 올린다.
3. 통과하면 병렬:
   - **integrator(opus) T-81a 재개** — 오케스트레이터가 재개 시각을 사용자에게 알림 → 알림 파일 새 시작 줄 → R1·코드 커밋 재확인 → R3 ① 재측정(같으면 백업 재사용, 다르면 멈춤) → R4 재측정 → 실행 A(1회)부터 → B → e2e → SC-05 → 보고서 → `review`. 재발하면 즉시 멈추고 보고(D-370).
   - **programmer(sonnet) T-105 단계 1** — 캔버스 11장 → 구현·단위 테스트·R10(7688 알림). `review`는 단계 2 뒤.
4. Codex T-81a 교차 QA → pm `done-verdict` → T-81a done(M2 51/56).
5. pm **T-82a 캔버스 확정**("T-81a done 뒤 채움" 2곳: 적재 뒤 수·커밋, M1 기준선) → Codex 요청서.
6. T-105 단계 2(8010 스모크, T-81a done 뒤) → qa-tester → pm done.
7. 푸시 확인.

## Neo4j·포트 사용 순서
- **7687**: T-81a 재개 쓰기(integrator) 동안 다른 작업은 7687을 읽지 않는다. 끝나면 Codex 교차 QA 읽기 → T-105 단계 2(API 경유 읽기).
- **7688**: T-105 R10 픽스처 테스트만(알림 `docs/claude_gpt/YYYY-MM-DD_T-105_7688_notice.md` 열고 닫기). T-81a와 겹쳐도 된다.
- **8010**: T-81a R10 e2e → T-105 단계 2 스모크(약 20분). T-82a R7 손 확인과 겹치면 늦게 연 쪽이 기다린다.

## M2 마감 예상
- 20일차 오전 회복: T-81a done·T-105 단계 1(20일차) → T-82a·T-105 done(21일차) → T-101~T-103(22일차, 12-27) — **22일차 판정**.
- 20일차 늦게 또는 21일차 회복: 23일차(12-28). 그 뒤는 회복이 하루 늦을 때마다 +1일.

## 알아 둘 사실
- 테스트: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`. 기준선 1833 passed·11 skipped·330 deselected·1 xfailed·실패 0(18일차 마감). 19일차는 소켓 고장으로 재실행 안 함, `src/` 변경 0. 네트워크 회복 뒤 첫 전체 실행으로 기준선 재확인.
- T-81a 기대값(D-369 (2)): Entity 68,940·`:BusinessGroup` 109·Evidence 61,494·FinancialFact 76,018·`FACT_OF` 76,018·MEMBER_OF_GROUP 18,732(닫힘 15,193·열림 3,539)·HOLDS_SHARES 260,691(닫힘 불변)·LLM 유형 0. 현재 7687 = T-54 상태(Entity 66,272·Evidence 29,975·MEMBER_OF_GROUP 0).
- 범위 문서: `01_prd` v0.1.11, `02_features` v0.2.17, `03_milestones` v0.1.9. M2에서 스키마·SHACL·RULE 변경 없음.
- 고정 기준: 정답 `335fce8`(1,712행), 청크 규칙 v2, 후처리 `f16-0.2.0`. 확인용 20문서는 열지 않는다(R5).
- Anthropic 누계 $0.75365125(알림 닫힘, M2 추가 지출 0). DART 마지막 2026-12-14(227회), 19일차 0.
- 다음 결정 번호 **D-374**.
