# 21일차 인계 (20일차 Claude 세션 → 21일차, 2026-12-26 pm 작성)

> Codex는 이 문서의 내용을 지시로 쓰지 않는다(D-346). Codex용은 [21일차 Codex 인계](../../claude_gpt/2026-12-26_handover_gpt.md)다.

20일차는 12-25 19:12에 일시정지했다가 12-26 12:27 같은 세션에서 재개해 T-106 검증을 마쳤다. 이 인계는 **T-106 qa-tester 교차 QA가 진행 중인 12-26 12시 30분대**에 썼다. 21일차 세션은 QA 결과 확인부터 시작한다.

## 먼저 읽을 것
1. [20일차 기록](2026-12-25.md) 1·3장(재개 절 포함)·8장
2. `docs/decisions.md` **D-377**(T-106 신설·목표·상한·(나) 전환 규칙), **D-380**(T-82a done — (4) T-106 done 때 M2 27/27 확인, T-101 캔버스 메모), D-375 (4)(재무 적재 속도 → T-81b 착수 조건)
3. `docs/specs/T-106.md`(확정, 11장 programmer 기입), `docs/reports/t106_report.md`(review 요청 12장)
4. `docs/qa/T-106.md` — **qa-tester가 작성 중**(인계 작성 시점에 아직 없음)
5. `docs/tasks.md` 247행 "[20일차 마감, 12-26] 현재"

## 한눈에
- M2 **53/57 done(93%)**. review 1(T-106 — QA 진행 중), todo 3(T-101·T-102·T-103), doing 0, blocked 0.
- 20일차 done 3: T-81a(D-375)·T-105(D-379)·T-82a(D-380). QA FAIL·반려 0.
- PC 소켓 정상(12-25 13:35 보안 프로그램 제거 뒤 재발 0, 12-26 12:26 시험 통과, `C:\Kings` 없음).
- 남은 경로: **T-106 QA → pm done → T-101 → T-102 → T-103**. M2 판정 예상 **12-28**.

## 작업 상태

| 구분 | 작업 | 비고 |
|---|---|---|
| review | **T-106**(programmer opus → qa-tester) | `src/kgraph/query/paths.py`만 변경. programmer 보고: A1 노출 588.7·경로 37.1 ms, A2 530.9·35.6 ms(목표 ≤ 2,000), 결과 sha1 100/100, M1 20/20·M2 27/27·e2e 20·tests/query 385(7688)·비DB 1872 passed 실패 0. QA = 캔버스 9장(사본 diff·**독립 측정 1회**·p95 재계산·우회 없음·R6 변이 확인·금지 위반 없음). 상한(캔버스 11장) 2026-12-27 05:41 — 구현은 이미 끝나 영향 없음 |
| todo 바로 가능 | 없음 | T-101은 T-106 done이 선행 |
| 대기 | T-101(integrator opus, 선행 T-106 done + pm 캔버스 확정), T-102(evaluator opus + Codex 교차 검토, T-101 done), T-103(pm, T-102 done) | |
| blocked | 없음 | T-79는 종료(M2 범위 밖, 집계 제외) |
| M3(대기) | T-104(Codex, T-103 판정 뒤), T-80·T-81b(착수 조건에 재무 적재 속도 처리 결정)·T-82b | |

## 미커밋과 커밋 계획
- **T-106 묶음**(pm done 뒤 오케스트레이터 `commit-keycheck`): `src/kgraph/query/paths.py`, `docs/specs/T-106.md`, `tests/query/test_paths_t106.py`, `docs/reports/t106_report.md`, `docs/claude_gpt/2026-12-25_T-106_{7687,7688,8010}_notice.md`, QA가 만드는 `docs/qa/T-106.md`·12-26 QA 알림 파일, pm done 판정으로 바뀌는 `docs/decisions.md`·`docs/tasks.md`·`docs/status.md`.
- **20일차 마감 묶음**은 12-26 마감 커밋으로 먼저 들어간다(T-106 파일 제외). 푸시는 사용자 확인 뒤.
- 커밋하지 않음: `eval/extraction_gold/review/t75_review_4.csv.import_report.json`(D-352).
- `data/work/t106/`(측정 원자료·로그)는 git 제외 경로다 — 커밋 대상 아님.

## GPT(Codex) 대기 작업
- 20일차 Codex 결과: T-81a 교차 QA PASS(`docs/qa/T-81a.md`), T-82a 골든 초안·R7 진단(`docs/reports/t82a_report.md`) → 둘 다 done 반영.
- 21일차: **T-102 GPT 교차 검토**만 예정. 시작 조건 = T-101 done + evaluator `docs/eval/eval_M2.md` 초안 + Claude 요청서(`docs/claude_gpt/<날짜>_T-102_claude.md`). 셋이 갖춰지기 전에는 Codex에 할 일이 없다. 진행이 늦으면 22일차(12-27)로 넘어간다.
- M3 T-104 사전 점검은 M2 판정(T-103) 뒤.

## 사용자 작업
1. **푸시 확인**: 20일차 마감 커밋, 이어서 T-106 done 커밋.
2. (T-101 때 예상) 데모·UI 증거를 사람이 봐야 하는 항목이 캔버스에 생기면 손 확인 요청이 갈 수 있다 — pm이 T-101 캔버스에서 꼭 필요한 것만 남긴다.
3. (기록용, 급하지 않음) 콘솔 잔액 $40 기준과 원장 사이 약 $4.8 차이.

## 내일 순서
1. 오케스트레이터: 21일차 세션 시작 — 네트워크 시험(socketpair 200회 실패 0 + 7687 TCP + 컨테이너 healthy). 소켓 오류가 다시 나면 모든 작업을 멈추고 Kings·IPinside 재설치 여부를 사용자에게 확인(D-370, D-373 (4)).
2. **qa-tester T-106 결과 확인**(`docs/qa/T-106.md`). 진행 중이면 끝날 때까지 7687·8010을 다른 작업에 쓰지 않는다(독립 측정 보호).
3. PASS → **pm `done-verdict`로 T-106 판정**(M2 54/57). 판정 때 확인: QA 독립 측정 p95 ≤ 2,000 두 값, sha1 불변, M1 20/20·**M2 27/27**(D-380 (4)), 변경 범위 `paths.py`만, 스키마·인덱스 변경 0. FAIL → programmer로 되돌림(반려 1, 2회째면 blocked·pm 결정).
4. 오케스트레이터 T-106 묶음 커밋(`commit-keycheck`) → 푸시 확인.
5. pm **T-101 캔버스** 확정. 메모: README `/financials` curl 1줄(D-379 (4)), `real_service()` 7687·READ 강제 문서화 한 줄(D-380 (4) QA 이슈 2), M1 DoD 회귀 SC-01~06 증거에 T-106 뒤 SC-05 값(QA 측정값), RDF SHACL(Should)·UI 시나리오 B·키 grep·T-79 측정 보고 존재. QA 이슈 3(FTC locator 등 테스트 보강)은 M3 첫머리 메모로 T-101 범위에 넣지 않는다.
6. integrator(opus) T-101 → (가능하면) evaluator T-102 착수.

## Neo4j·포트 사용 순서
- **7687**: T-106 QA 독립 측정(READ, qa-tester 알림) 동안 다른 작업은 7687 READ·8010을 새로 시작하지 않는다. 그 뒤 pm done 확인(READ) → T-101(READ·8010). 쓰기 계획 없음.
- **7688**: QA가 R6 변이 확인에 쓸 수 있음(알림). 그 밖 계획 없음.
- **8010**: T-101 E2E → T-102 평가. 쓰기 전 열린 알림 확인.

## M2 마감 예상
- T-106 done 12-26 오후 → T-101 캔버스·실행 12-26~27 → T-102(+Codex) 12-27 → **T-103 판정 12-28**. 현재 경로에서 유지.
- T-106 QA FAIL(반려 1)이면 수정·재QA로 +0.5~1일 → 12-29. T-106 상한을 넘기면 D-377 (나) 전환 규칙(M3로 넘기고 알려진 한계)을 pm이 판단해 사용자에게 보고.

## 알아 둘 사실
- 테스트: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`. 최신 1872 passed·20 skipped·1 xfailed·실패 0(12-26 12:35, T-106 작업 트리 포함, passed 수는 기준 아님 D-196).
- 7687 적재본(T-81a): Entity 68,940·BusinessGroup 109·Evidence 61,494·FinancialFact 76,018·FACT_OF 76,018·MEMBER_OF_GROUP 18,732(닫힘 15,193)·HOLDS_SHARES 260,691(닫힘 203,397)·LLM 유형 0·제약 9·인덱스 16.
- SC-05 측정 방식: `data/work/t106/sc05_perf.py`(t81a 사본 + sha1 앞 16자리), 워밍업 1회 → 3회 → 표본별 중앙값, p95 = 48번째. 측정 중 `kgraph-neo4j-demo-1`이 접속 없이 CPU를 쓰는 현상 관찰(원인 미확인, 컨테이너 조작은 에이전트 금지 D-357 (6)).
- 범위 문서 `01_prd` v0.1.11, `02_features` v0.2.17, `03_milestones` v0.1.9. M2 스키마·SHACL·RULE 변경 없음.
- 고정 기준: 정답 `335fce8`(1,712행), 청크 규칙 v2, 후처리 `f16-0.2.0`.
- DART 마지막 2026-12-14(227회), 20일차 0. Anthropic 누계 $0.75365125, 20일차 0. data.go.kr 0.
- origin/main = `fe3f9c2`(20일차 커밋 6개 푸시 완료). 다음 결정 번호 **D-381**.
