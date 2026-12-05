# T-39 M1 DoD 증거표 (integrator)

- 작성: integrator(Claude opus), 2026-12-05 KST. 캔버스 `docs/specs/T-39.md`(D-147). 입력: GPT 데모 보고 [t39_demo.md](t39_demo.md), GPT 답변 [2026-12-05_T-39_gpt.md](../claude_gpt/2026-12-05_T-39_gpt.md).
- 7687 사용: 읽기만. 14:07:43~14:08:53 KST([알림](../claude_gpt/2026-12-05_T-39_integrator_claude.md)). GPT 종료(14:00:09) 뒤 시작. 쓰기 0, DART 0, 7688 미사용, `.env` 미열람.
- 판정은 pm·evaluator가 한다. 아래 "충족/미충족"은 기준과 증거 수치를 대조한 결과다.

## 1. integrator 재실행 결과 (이번 세션 실측, 1회)

| 항목 | 명령 | 결과 |
|---|---|---|
| 7687 집계(읽기 전용 세션) | `MATCH ... count` 4종 | Entity 57,445 · Evidence 14,150 · HOLDS_SHARES 98,912 · Hub 58. 캔버스 3장과 같음 |
| 실데이터 인스턴스 | `scripts/neo4j.py status` / `docker port kgraph-neo4j 7687` | data running·healthy, ports 7474·7687 / `127.0.0.1:7687` |
| API 기동 | `.venv/Scripts/python -m uvicorn kgraph.api.main:app --host 127.0.0.1 --port 8010` | `/api/v1/health` → `{"status":"ok","graph":"ok"}`. 끝난 뒤 종료(8010 LISTEN 없음 확인) |
| GPT E2E 재실행 | `KGRAPH_E2E=1 .venv/Scripts/python -m pytest -q tests/e2e -p no:cacheprovider` | **6 passed**, 10.12 s, 종료 코드 0 |
| 골든 하네스 | `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --verified-receipts eval/cq_golden/receipts_verified.txt --report <scratchpad>` | **20/20 passed**(골든별 50회), 종료 코드 0. 케이스별 p95 최대 56.31 ms(CQ-01_3). `--report` 기본값이 `eval/reports/cq_2026-12-05.md`(pm 산출물)라 덮어쓰지 않도록 임시 경로로 출력함 |
| 비DB 회귀 (D-82) | `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` | **752 passed, 6 skipped(tests/e2e), 249 deselected**, 1 warning, 122.91 s, 종료 코드 0 |
| README 충돌 표식 | `grep -c '^<<<<<<<\|^>>>>>>>\|^=======$' README.md` | 수정 전 3(1·123·125행) → 수정 후 **0** |
| 키 grep | 3장 | 형식 패턴: 테스트 픽스처 2파일 8줄(가짜 값, 아래 설명) / 값 대조 **0/0/0** |

## 2. DoD 9항목 증거표

| # | DoD (03_milestones M1) | 기준 | 최신 수치 | 증거 | 대조 결과 |
|---|---|---|---|---|---|
| 1 | SC-01 상장사 적재율 | ≥99% | 2,770/2,770 = 100% | GPT 데모 1 `/meta/coverage` 출력([t39_demo.md 1절](t39_demo.md): 상장 2,770, KOSPI 828·KOSDAQ 1,834·KONEX 108, HOLDS_SHARES 98,912 = FY2022 50,243 + FY2025 48,669), [t45_report.md](t45_report.md) 22행. E2E `test_demo_1_coverage`가 2,770·98,912를 단언하고 integrator 재실행 통과 | 충족 |
| 2 | SC-02 FY2025 출자 엣지 적재(D-106 정의) | ≥98% | 2,318/2,318 = 100% (참고 FY2022 2,274/2,275 = 99.96%) | [t45_report.md](t45_report.md) 22행, [qa/T-45.md](../qa/T-45.md) PASS | 충족 |
| 3 | SC-03 해소 정확도 + 해소율 | ≥95% | 보정 전 188/200 = 94.00% → 보정·사용자 재검수 후 200/200 = 100%. 표본 해소율 67/200 → 79/200(39.5%) | 시트 `eval/sc03/sc03_sheet_20261202_v022.csv`, [t33_report.md](t33_report.md) 5·47·55행, [qa/T-33.md](../qa/T-33.md) PASS(D-144) | 충족(보정 후 수치 기준). **한계**: 보정 후 200/200은 보정 대상을 고른 **같은 표본**의 재측정이라 일반화 정확도의 독립 추정이 아니다. 보정 전 원측정은 기준 미달(94.00%). 이 해석은 pm 판정 사항 |
| 4 | SC-04 골든 질의 | ≥19/20 | 20/20 | [eval/reports/cq_2026-12-05.md](../../eval/reports/cq_2026-12-05.md)(pm 재실행, D-146) + integrator 재실행 20/20·종료 0(1절) | 충족 |
| 5 | SC-05 3홉 노출·4홉 경로 p95 | ≤2 s | 노출 p95 906.61 ms·경로 p95 1,080.33 ms(T-38a 재측정), 노출 1,148.26 ms·경로 1,192.00 ms(T-38b 재측정) | [eval/reports/sc05_sc06_20261204_post_t45.md](../../eval/reports/sc05_sc06_20261204_post_t45.md) 15~18행, [qa/T-38b.md](../qa/T-38b.md) 42행, [cq_2026-12-04_post_t45.md](../../eval/reports/cq_2026-12-04_post_t45.md) | 충족(표본 p95 기준). 단 단건 2 s 초과 사례 있음 → 4절 한계·5절 관찰 |
| 6 | SC-06 반환 엣지 evidence 100% | 100% | 전 그래프 98,912관계 근거 빈 값 0, API 반환 엣지 9,882건(고유 2,350) 이슈 0 | [sc05_sc06_20261204_post_t45.md](../../eval/reports/sc05_sc06_20261204_post_t45.md) 20~24행. GPT 데모 3·5·6 반환 엣지의 빈 근거 0([t39_demo.md](t39_demo.md) 표), E2E `assert_path`가 모든 엣지 `evidence_ids` 비어 있지 않음을 단언하고 재실행 통과 | 충족 |
| 7 | 전 M1 기능 단위 테스트 통과·qa-tester PASS | 실패 0, QA PASS | 비DB 회귀 752 passed·실패 0. tasks.md T-01~T-45·T-37·T-38a/b 60행 모두 `done`(T-39~T-41만 todo) | 1절 회귀 + 아래 2.1 대응표 | 충족(대응표에 QA 파일 또는 pm 대체 결정 D-번호가 모두 있음) |
| 8 | 새 환경에서 README대로 기동 | 성공 | T-29 2차 QA PASS 재사용 + README 충돌 표식 제거 | 아래 2.2 | 충족(재사용 조건 성립). README 수정은 표식 4줄 삭제뿐 |
| 9 | 코드·로그·문서에 API 키 값 없음 | grep 0 | 값 대조 0/0/0, 형식 패턴은 테스트 가짜 값만 | 아래 3장 | 충족. 단 캔버스 10장 "형식 패턴 출력 없음"은 문자 그대로는 8줄 출력 → pm 확인 사항 |

### 2.1 M1 done 작업 → QA 근거 대응표

`docs/tasks.md` 작업표 기준(63행 중 done 60).

| 기능 | 작업(done) | QA 근거 |
|---|---|---|
| F-32 실행 환경 | T-01, T-05, T-28, T-29 | T-01·T-05: pm 재실행 done(2026-12-01, tasks 비고), 이후 F-32 전체를 [qa/T-29.md](../qa/T-29.md) 2차 PASS가 검증. T-28·T-29: D-104 |
| F-00 공통 계약 | T-03, T-04 | [qa/T-04.md](../qa/T-04.md) 2차 PASS |
| F-01 DART 클라이언트 | T-07, T-08, T-07a, T-07b | [qa/T-08.md](../qa/T-08.md) PASS(T-07a 재검증 절 포함), T-07b D-65 |
| F-02 기업 마스터 | T-11, T-12 | [qa/T-12.md](../qa/T-12.md) PASS |
| F-03 지분 수집 | T-13, T-16, T-18, T-18a, T-18b, T-19, T-43 | [qa/T-19.md](../qa/T-19.md) PASS(D-85, T-18a 재생성 포함), T-16 표본(D-65, 보고서 판정), [qa/T-43.md](../qa/T-43.md) PASS(D-120) |
| F-08 엔터티 해소 | T-20, T-20a, T-30, T-31, T-30a, T-31b, T-32, T-33 | [qa/T-31.md](../qa/T-31.md) PASS(D-88), T-30a는 T-31 5장 동일성 확인(D-89), [qa/T-31b.md](../qa/T-31b.md)(D-103), T-32 사용자 검수(D-144), [qa/T-33.md](../qa/T-33.md) PASS(D-144) |
| F-09 그래프 적재 | T-09, T-10, T-09a, T-34, T-34a, T-34b, T-42, T-44, T-45 | [qa/T-10.md](../qa/T-10.md) PASS(D-65, T-09a 재검증 절), [qa/T-34.md](../qa/T-34.md)(D-107), T-34a pm 재실행 대체(D-110), T-34b pm 재실행 대체(D-124), [qa/T-42.md](../qa/T-42.md) GPT 독립 QA(D-119), [qa/T-44.md](../qa/T-44.md)(D-123), [qa/T-45.md](../qa/T-45.md)(D-146) |
| F-11 그래프 질의 | T-14, T-15, T-14b | [qa/T-15.md](../qa/T-15.md) 2차 PASS(D-83), T-14b(D-88) |
| F-12 경로·노출 | T-21, T-22 | [qa/T-22.md](../qa/T-22.md) PASS(D-88) |
| F-22 API | T-24, T-25, T-24a | [qa/T-25.md](../qa/T-25.md) PASS(D-88), T-24a 재확인 절(D-104) |
| F-28 골든 질의 | T-26, T-27, T-36, T-37, T-38a, T-38b | [qa/T-27.md](../qa/T-27.md) PASS(D-88), [qa/T-36.md](../qa/T-36.md)(D-126), T-37 사용자 확인(D-144), [qa/T-38a.md](../qa/T-38a.md)(D-132), [qa/T-38b.md](../qa/T-38b.md)(D-146) |
| 문서·설계(코드 없음) | T-02, T-06, T-17, T-17b, T-17c, T-17d, T-21a, T-23, T-31a, T-35 | QA 대상 아님(사용자·planner·architect 산출물). pm done: T-17c D-114, T-17d D-118, T-23·T-31a D-99, T-35 D-113([qa/T-35.md](../qa/T-35.md) CQ-09 후속 PASS), 나머지는 tasks 비고의 pm done 기록 |

### 2.2 새 환경 판정

- `git log d80c724..HEAD -- README.md docker-compose.yml pyproject.toml scripts/bootstrap.py scripts/demo.py` → **출력 없음**. `scripts/` 전체 변경은 9046b77(t34 분석 스크립트)·096bed5(neo4j.py reset-data)뿐. 캔버스 2장 조건대로 [qa/T-29.md](../qa/T-29.md) 2차 증거를 재사용: 새 venv에서 README대로 bootstrap 성공(67초), `scripts/demo.py` 8000·`KGRAPH_API_PORT=8001` health ok·`/docs` 200, 비DB 686 passed.
- 실데이터 인스턴스: `scripts/neo4j.py status` → data running·healthy(7474, 7687), `docker port kgraph-neo4j 7687` → `127.0.0.1:7687`.
- README 수정(D-147): 2026-12-02 Initial commit 병합 잔재 4줄 삭제 — 1행 `<<<<<<< HEAD`, 원래 123~125행 `=======`·`# ontology`·`>>>>>>> 24bbfca…`. `git diff --stat README.md` → 4 deletions, 추가 0. HEAD 쪽 본문은 그대로. T-29 QA가 이 표식을 놓쳤으나 표식은 본문 지시(명령·경로)에 영향이 없어 재사용 판단은 유지된다.

## 3. 키 grep

- 범위: `git ls-files` 394개 + `git ls-files --others --exclude-standard` 4개 = 397개 검사(작업 트리 내용, README 수정 반영). `.env`류·`data/` 경로는 목록에 0개(이미 gitignore)라 제외 대상 없음. 4·5일차 새 파일(`docs/claude_gpt/`, `eval/reports/`, `docs/qa/`, `docs/reports/`, `tests/e2e/`) 포함.
- (2) 형식 패턴(commit-keycheck 2-(2)와 같은 정규식): **2파일 8줄** — `tests/common/test_config.py`(85·100·110행), `tests/common/test_config_qa.py`(116·117·126·143·146행). 모두 테스트가 임시 `.env`에 쓰는 가짜 상수·f-string 변수 참조(`DART_API_KEY={DA…}` 형태)다. 두 파일의 마지막 변경 커밋은 f403e6d(D-125)이고 이번 4·5일차 새 파일이 아니다. SKILL 2항 "테스트 픽스처의 가짜 키 상수가 걸리면 내용 확인 후 진행"에 해당.
- (3) 실제 값 대조(`get_settings()` 값과 397개 파일 내용 비교, 값 출력 없음): `dart_api_key 0`, `anthropic_api_key 0`(미설정), `neo4j_password 0`.

## 4. 알려진 한계 (M1)

1. **valid_to 한계(데모 5)** — M1은 FY2022와 최신 보고서만 적재하고 `valid_to`는 "알려진 다음 보고서" 기준이라, 두 보고서 사이에 처분된 지분이 중간 시점 as_of(2023-12-27 이후 ~ 최신 보고서 접수 전)에 계속 보일 수 있다. M2의 FY2021~최신 전체 적재로 해소([03_milestones.md](../03_milestones.md) 53행). GPT 데모 보고 5절에 같은 설명이 들어 있음을 확인했다. 데모 3·5의 "추가 34·제외 34·공통 66"은 두 응답 모두 반환 상한 100개에 걸린 **잘린 목록끼리의 차이**라, 실제 시점 차이 크기로 읽으면 안 된다(GPT 보고서도 "반환된 목록 기준"으로 명시).
2. **D-133 고차수 입력 지연** — 삼성전자 등 고차수 입력은 3홉 노출 3~4초, 4홉 경로 최대 약 9초(T-38a 1차 max 8,982 ms). T-45 재적재 후 재측정에서도 노출 max 6,110.18 ms(00126256), 경로 max 5,894.96 ms(삼성전자→삼성물산), 2초 초과 노출 2건·경로 1건. SC-05 판정은 표본 50개의 p95 기준이라 통과다.

## 5. 관찰: GPT 데모 응답 시간과 SC-05의 관계 (판정은 pm)

GPT 데모 시간은 데모별 **최초 요청 1회**의 curl `time_total`이다(캔버스 7장대로 재측정하지 않음).

| 데모 | 시간 | SC-05와의 관계 |
|---|---:|---|
| 1. `/meta/coverage` | 7,228 ms | SC-05 대상(3홉 노출·4홉 경로)이 아니다. 전체 그래프 집계 질의다. 다만 데모 첫 화면이 7초 걸린다는 사용 관점 관찰은 evaluator(T-40) 몫 |
| 3. 태영건설 노출(as_of 2023-12-27) | 2,681 ms | SC-05와 같은 질의 종류(3홉 노출)이지만 단건·워밍업 없는 첫 요청이다. 태영건설(00153861)은 SC-05 시드 38 표본에 없다(T-38a/T-38b 표본 JSON grep 0). 표본 p95(906~1,148 ms) 판정과 직접 비교할 수 없고, 2초 초과 단건이 존재한다는 사실은 4절 2의 한계와 같은 성격이다 |
| 5. 태영건설 노출(최신) | 2,613 ms | 3과 같음. 두 응답 모두 상한 100개에 도달(경로 238·252개)해 고차수 입력에 가깝다 |
| 6. 와이즈넛→삼성증권 경로 | 920 ms | 2초 이하. 골든 CQ-04_1의 1홉 쌍이라 4홉 탐색 부하를 대표하지 않는다 |

사실 요약: 데모 6건 중 SC-05 대상 질의 3건(3·5·6) 가운데 2건이 단건 기준 2초를 넘었다. SC-05는 표본 p95 기준이므로 이 관찰이 SC-05 판정을 바꾸지는 않지만, "데모 시연 시 2초 넘는 응답"이 M1 Go 판단에 영향을 주는지는 pm이 정한다.

## 6. 발견 사항·pm 확인 필요

1. **골든 하네스 `--report` 기본값 덮어쓰기 위험**: 캔버스 10장 명령을 그대로 실행하면 `eval/reports/cq_{오늘}.md`, 즉 pm 산출물 `cq_2026-12-05.md`를 덮어쓴다. 이번엔 `--report`로 임시 경로를 지정해 피했다. 이후 캔버스에는 `--report` 경로를 명시하길 권한다(코드 결함 아님).
2. **키 grep 형식 패턴 8줄**: 테스트 가짜 값이며 값 대조 0/0/0. 캔버스 10장 "형식 패턴 출력 없음"을 문자 그대로 적용하면 미충족이므로 pm이 SKILL 예외로 인정할지 판단.
3. **SC-03 해석**: 보정 후 100%는 같은 표본 재측정(4절이 아닌 2장 3행 한계). 보정 전 94.00%는 기준 미달.
4. **데모 응답 시간**: 5절. 판정은 pm.
5. `git status`의 `eval/sc03/sc03_sheet_20261202.csv` 변경은 사용자 소유 옛 시트(handover 기록)로, 이 작업에서 손대지 않았다.
6. 결함(API·데이터) 발견 없음.

## 7. 변경 파일

- `docs/reports/t39_report.md`(신규, 이 파일)
- `README.md`(충돌 표식 4줄 삭제)
- `docs/claude_gpt/2026-12-05_T-39_integrator_claude.md`(7687 시작·종료 줄)
- `docs/specs/T-39.md` 11장 integrator 줄
- `docs/tasks.md` T-39 행 integrator review 한 줄(오케스트레이터 지시)
