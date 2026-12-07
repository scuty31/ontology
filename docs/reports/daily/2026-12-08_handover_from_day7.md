# 8일차(2026-12-08) Claude 세션 인계 — 7일차에서

> **마감 뒤 갱신 (2026-12-07 23:40 KST, 오케스트레이터)** — 아래 본문보다 이 절이 우선한다.
> - **T-55 done(D-211)**: GPT r3 → qa-tester 2차 QA PASS(비DB 943 passed·실패 0, 7688 93 passed, e2e 11 passed) → pm done. 커밋 b8a96f1·5cadf83·bdb2d56, 푸시 완료(origin/main = bdb2d56). 본문 아침 일 2번(T-55 QA)은 끝났다.
> - `test_edge_args` 임시 알려진 실패는 종료. 남은 알려진 실패는 Neo4j 1건(D-174 ①, T-59가 해소)뿐.
> - GPT 진행 상태: T-57 실API 스모크 기록 완료(브라우저 클릭·새 탭 확인 기록만 남음), T-63 슬롯 B 착수(초기 테스트 9건, tasks 상태 갱신은 GPT 보고 뒤). 슬롯 A는 T-59 착수 가능(7688 비어 있음).
> - 미커밋(GPT 진행 중, 커밋하지 않음): T-57 `web/`·`docs/specs/T-57.md`·`docs/reports/t57_report.md`·`docs/claude_gpt/2026-12-0{7,8}_T-57_gpt.md`, T-63 `src/kgraph/ingest/ftc/groups.py`·`tests/ingest/test_ftc_groups.py`·`docs/specs/T-63.md`.
> - 8일차 Claude 첫 일: 아침 확인 → T-53 2일차, pm T-61 캔버스(T-54 캔버스에 D-211 (2)② 포함), U-11·T-72·T-64 캔버스, T-57 기록 오면 QA→판정, T-63·T-59 review 오면 QA→판정.

## 먼저 읽을 것
1. `docs/reports/daily/2026-12-07.md`: 7일차 결과·운영 사건·비DB 마감 측정
2. `docs/decisions.md` D-184~D-205. 특히 D-186(T-53 2일차 운영 규칙), D-188(2차 분해), D-189·D-192·D-199·D-200(Anthropic 비용 규칙), D-193(GPT 슬롯 순서), D-196(비DB 기준 = 실패 0), D-197(`test_edge_args` → T-55 QA), D-203(T-72 전달 10항), D-205(F-14 분모)
3. `docs/status.md` 1·4·5장, `docs/tasks.md` 2M2절·2M2b절
4. 캔버스 `docs/specs/T-55.md`·`T-53.md`·`T-63.md`·`T-57.md`·`T-59.md`
5. M2 기준 문서 `docs/02_features.md` **v0.2.10**, `docs/03_milestones.md` **v0.1.6**, `docs/01_prd.md` v0.1.8, `docs/04_ontology_spec.md` 16장
6. GPT 인계 `docs/claude_gpt/2026-12-08_handover_gpt.md`

## 작업 상태
| 구분 | 작업 |
|---|---|
| done(7일차) | T-60(GPT, D-195), T-62(D-190), T-70(D-201) — M2 6/35(1차 4/14, 2차 2/21) |
| doing | **T-53**(Claude, 1일차 완료·2일차 Go, D-186), **T-55**(GPT 구현 중, 미커밋, 답변 파일 없음) |
| review | **T-57**(GPT 로컬분, 추가 기록 2건 대기 — QA 보류) |
| blocked | 없음 |
| 바로 가능 — Claude | T-53 2일차(DART), T-55 QA(review 오면), pm U-11 결정·T-72 캔버스, pm T-64 캔버스(T-63 review 전 준비 가능) |
| 바로 가능 — GPT | T-55 마무리, T-63(T-55 review 뒤 슬롯 A), T-57 추가 기록(나)Python 회귀 |
| 사용자 | **T-49 검수(12-08)** |
| 대기 | T-50(T-49), T-54(T-53·T-50·T-59), T-56(T-60 충족·DART 2일차 — T-53 2일차와 같은 날이면 일 상한 확인), T-58(T-57), T-59(T-63 review 뒤·7688), T-61(T-55 done), T-64(T-63), T-65(T-64), T-71(T-65 + DART 사용자 승인), T-72(캔버스), T-73(캔버스) 외 2M2b절 |

## 미커밋과 커밋 계획
- 7일차 커밋 13개(ad5f2d9~ed37794)와 마감 커밋은 **모두 푸시했다**(사용자 지시 2026-12-07 밤, 오케스트레이터).
- 7일차 마감 커밋 묶음(pm, 오케스트레이터가 `commit-keycheck`로): `docs/reports/daily/2026-12-07.md`, `docs/reports/daily/2026-12-08_handover_from_day7.md`, `docs/claude_gpt/2026-12-08_handover_gpt.md`, `docs/status.md`, `docs/tasks.md`, `docs/decisions.md`.
- **커밋하지 않는 것(GPT 진행 중)**: T-55 `src/kgraph/api/main.py`·`src/kgraph/query/paths.py`·`tests/api/test_api.py`·`tests/api/test_api_qa.py`·`docs/specs/T-55.md`(11장 기입), T-57 `web/`·`docs/specs/T-57.md`·`docs/reports/t57_report.md`·`docs/claude_gpt/2026-12-07_T-57_gpt.md`. T-55·T-57 done 때 각각 커밋한다.

## GPT 대기 작업
- 슬롯 A: T-55(doing) → T-63 → T-59. 슬롯 B: T-57(review, 추가 기록 대기 = 점유).
- T-55 review 접수 시: 답변 파일에 R5 기대값 변경(`test_paths_qa.py::test_edge_args` 65~67행) 기록이 있는지 확인 → qa-tester 호출 프롬프트에 `.claude/skills/qa-verdict/SKILL.md`, 캔버스 `docs/specs/T-55.md`, D-196(비DB 실패 0), D-197(65~67행 `pytest.raises(ValueError)`로 갱신, 68~70행 유지)을 준다.
- T-50 캔버스는 T-49 검수 끝난 뒤 pm이 쓴다(GPT 요청 글 포함).
- T-53 교차 QA는 2일차 뒤 GPT에 일괄 1회(D-184).

## 사용자 작업
- 12-08 **T-49 검수**(시트 `eval/sc03/sc03_sheet_20261206_m2.csv`, 3~4시간). 누구도 이 시트를 건드리지 않는다.
- ~~푸시 여부~~ → 푸시 완료(사용자 지시).
- ~~사전 비용 승인 규칙 유지 여부~~ → **유지 확정**(사용자 2026-12-07, D-207).

## 내일 순서
1. 아침: `git status`, `docs/claude_gpt/` 열린 알림, 8010 LISTEN, `dart_usage.json` 날짜 확인. GPT T-55 답변 파일 유무 확인.
2. **Codex T-55 review → qa-tester T-55 QA**(7688·7687 읽기·8010) → pm done 판정 → T-55 커밋. 이로써 T-57 스모크·T-61 의존이 풀린다.
3. 사용자 T-49 검수 → pm T-50 캔버스 → GPT T-50.
4. **programmer(Claude) T-53 2일차**: FY2025 E 보충 → FY2021. `cap2 = min(18000, u2 + min(10552, 26644 − 13774))` = `min(18000, u2 + 10552)`. D-186 (2)③ 운영 규칙(실행 중 `dart_usage.json` 읽기 금지, 연도마다 count = 기준값 + network_calls 대조, 다르면 멈춤). 호출 지시에 "캔버스 11장 체크박스 직접 기입" 명시.
5. GPT 슬롯: T-63 우선(D-193) → T-57 추가 기록 → T-59.
6. pm: **U-11 결정**(제안: 판정 = 문서별 비율 산술평균, 합 비율 병기 — 02_features 3장) → **T-72 캔버스**(D-203 (2)(4) 전달 10항·선택 분량 실측), **T-64 캔버스**(F-07 AC 1 대조 기준: 응답 `sumCmpnyCo` vs 공정위 보도자료 — `docs/reports/08_m2_sync_planner.md` 4장).
7. 8일차 커밋의 푸시 시점은 다시 묻는다.

## Neo4j·포트·외부 API 사용 순서
- 7688: T-55(GPT, 남았으면) → T-55 QA → T-59(GPT) → T-59 QA. 동시 사용 금지.
- 7687 읽기·8010: T-55 → T-55 QA → T-57 스모크.
- 7687 쓰기: 8일차 없음.
- DART: T-53 2일차만(최대 10,552). T-56을 같은 날 하려면 그날 누계 + T-56 상한 ≤ 18,000 확인 후 사용자 승인 범위(D-168 (1)) 안에서.
- data.go.kr: 8일차 계획 없음(T-63은 네트워크 0). 7일차 12회.
- Anthropic: 0(실호출은 T-79부터, 사전 비용 보고·승인).

## 알아 둘 사실
- 비DB 고정 명령: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`(D-82). 판정 기준 = **실패 0**(D-196).
  - 7일차 마감 측정: **901 passed·9 skipped·251 deselected·실패 0**(556.88s, 경고 1, pm 마감 재실행 19:57~20:06 KST, 종료 코드 0). 섞인 미커밋: T-55(`main.py`·`paths.py`·`tests/api/test_api.py`·`test_api_qa.py`, 실행 중 파일 변경 없음 — mtime 16:49 이전) + T-57(`web/`, Python 테스트 없음). T-70 QA 실측 897 + QA 보강 `test_document_qa.py` 4 = 901로 설명됨. T-55 원인 비DB 실패 0. skip 9 = e2e 8010 필요 테스트
- Neo4j 알려진 실패 2건: `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`(D-174 ①, T-59에서 해소), `tests/query/test_paths_qa.py::test_edge_args`(D-197, T-55 QA에서 기대값 갱신).
- 데이터 버전: 7687 Entity 57,445·Evidence 14,150·HOLDS_SHARES 98,912·Hub 58(7일차 쓰기 0이라 6일차 값 그대로, 7일차 재조회 안 함). 해소기 0.2.3. `dart_master.jsonl` md5 `1ed68c03…`(4,023사).
- T-53 1일차 산출물: `ownership_2024.jsonl` 54,775행·`ownership_2023.jsonl` 52,733행(FY2023 줄에만 null 키 `section_id`·`source_text_sha1` — T-54는 JSON으로 읽을 것, D-186 (2)④).
- T-70 산출물: `data/normalized/docs/*.json` 표본 10건. T-72 전달 10항은 D-203 (4).
- DART 사용량: `data/cache/dart_usage.json` = 2026-12-07 / 13,794(T-53 13,774 + T-70 20). T-53 누계 13,774 / 승인 합계 26,644. 12-08은 날짜가 바뀌어 0부터.
- data.go.kr: `data/raw/ftc/ftc_usage.json` = 2026-12-07 / 12.
- Anthropic: 크레딧 $20, 자동 충전 꺼짐(D-199), Console 한도 미설정(D-192), 사용 0. 소진 시 사실만 알림(D-200).
- 키 노출 점검(7일차 마감, pm 패턴 점검·값 미출력): 미커밋·미추적 파일 0건, 7일차 커밋 diff 0건, `data/` 전체 0개 파일(DART `crtfc_key` 40자리·data.go.kr `serviceKey`·`sk-ant-` 패턴), `.env`는 git 제외 확인. 실제 키 값 대조는 오케스트레이터 `commit-keycheck`.

## 주의사항(7일차 교훈)
- **Claude 사용 한도(5시간)에 7일차에 한 번 걸렸다** — 19시경 planner가 중단됐다가 재개해 완료(D-204). 긴 opus 호출(planner·T-53·QA)은 오전에 배치하고, 명세가 분명한 구현은 GPT로 넘긴다(D-178). 중단되면 소유 파일 상태와 열린 자원 알림부터 확인한다.
- **사용자 지시(7일차)**: GPT review가 늦게 오면 QA는 다음 날로 넘기고 마감을 먼저 한다. 7일차 T-55가 그렇게 넘어왔다.
- GPT가 사용자 지시로 D-185를 decisions·tasks·status에 직접 썼다. 소유 규칙상 GPT는 답변 파일에 적고 pm이 옮긴다 — GPT 인계서에 적었다.
- 비DB 측정에는 항상 다른 작업의 미커밋 변경이 섞인다(D-196). QA는 passed 수가 아니라 실패 0으로 판정하고, 실패가 나면 어느 미커밋 작업 몫인지 분리한다.
- `kgraph-neo4j-demo-1` 컨테이너가 호스트 포트 게시 없이 떠 있다(7일차 19:57 `docker ps`). 7687·7688 사용과 충돌하지 않으나 출처는 확인하지 않았다 — 정리는 사용자 판단.
