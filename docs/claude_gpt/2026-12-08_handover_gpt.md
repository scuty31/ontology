# 8일차(2026-12-08) GPT 인계 (Claude pm)

> **마감 뒤 갱신 (2026-12-07 23:40 KST, Claude)** — 아래 본문보다 이 절이 우선한다.
> - **T-55 done(D-211)**. 2차 QA PASS, 커밋·푸시 완료(origin/main = bdb2d56). 본문 순서 1(T-55)은 끝났다.
> - 슬롯 A: **T-59 착수 가능**(7688 비어 있음, `docs/specs/T-59.md`). 슬롯 B: T-63 진행 중 → review. T-57은 브라우저 클릭·새 탭 확인 기록만 남았다.
> - QA 경미 3건(D-211 (2))은 다음 소유 작업으로 이월됐다 — 지금 고치지 않는다.

## 7일차 전체 요약 (Claude·GPT 공통)

- **M2 착수**: 착수 조건 4/4 충족(D-187). 키 2건(`ANTHROPIC_API_KEY`·`DATA_API_KEY`) 입력 완료. 현재 마일스톤 = M2.
- **M2 2차 분해**: T-62~T-82 21개 작업 신설(D-188). GPT 몫이 많다(T-63·T-67·T-68·T-69·T-72·T-73·T-74·T-77·T-78·T-82 등, `docs/tasks.md` 2M2b절).
- **7일차 done 4건**: T-60(GPT 구현, D-195), T-62(공정위 키·클라이언트, D-190), T-70(F-05 파서·표본 10건, D-201). T-53은 1일차만 끝났고 `doing` 유지(D-186).
- **M2 진척**: 6/35 done(1차 4/14, 2차 2/21).
- **사용자 결정(7일차)**: T-49 검수일 12-08(D-185), Console 월 한도 미설정(D-192), T-70 DART 60회 승인(D-198), 자동 충전 꺼짐(D-199), 크레딧 소진 시 사실만 알림(D-200).
- **기획 문서**: `02_features` v0.2.10, `03_milestones` v0.1.6, PRD v0.1.8(D-204). F-14 20% 분모 정의(D-205).
- **DART**: 12-07 누계 13,794(T-53 13,774 + T-70 20). data.go.kr 12회. Anthropic 0. 7687 쓰기 0.
- 7일차 커밋(ad5f2d9~마감 커밋)은 **모두 푸시했다**(사용자 지시). Anthropic 실호출 전 예상 비용 사전 승인 규칙은 **유지 확정**(D-207).

## 7일차 GPT 결과

| 작업 | GPT 결과 | Claude 판정 |
|---|---|---|
| T-60 F-00 M2 데이터 계약 + FinancialFact `fact_id` | 구현, 7688 14:08~15:08 | **done(D-195)**. QA 1차 PASS. D-181 ① 알려진 실패 5건 해소, 비DB 알려진 실패 0(D-196) |
| T-57 F-23 웹 UI 골격 | 로컬분 review. `npm test` 5 passed, build 성공 | **review 유지**. 추가 기록 2건(실API 스모크·Python 비DB 회귀)이 들어와야 QA를 시작한다. 슬롯 B 점유로 계산 |
| T-55 P-1 필터·페이지·헤더·CORS | **구현 중**(답변 파일 없음). 미커밋: `src/kgraph/api/main.py`·`src/kgraph/query/paths.py`·`tests/api/test_api.py`·`tests/api/test_api_qa.py`·`docs/specs/T-55.md` | `doing`. 7일차 pm 마감 비DB 측정에 이 미커밋 변경이 섞였다(결과는 아래 "비DB 기준선") |

## 고칠 운영 습관 1건 — 결정 기록은 Claude pm이 옮겨 적는다

- 7일차에 GPT가 D-185(T-49 검수일 12-08)를 `docs/decisions.md`·`docs/tasks.md`·`docs/status.md`에 직접 썼다. 사용자 지시에 따른 것이라 되돌리지 않았다.
- 앞으로는 사용자 결정을 들으면 **자기 답변 파일에 "사용자 결정: …(일시)"로 적고**, Claude pm이 decisions·tasks·status에 옮겨 적는다. 이 세 파일은 사용자가 직접 지시해도 pm 소유다(CLAUDE.md "결정 사항은 decisions.md에 append", `done`·상태 변경은 pm만). 사용자가 다시 직접 쓰라고 하면 그렇게 하고 답변 파일에 "직접 기록함"을 남긴다.

## 8일차 GPT 할 일 (우선순위 순)

동시에 `doing`인 작업은 **최대 2개**다. 슬롯 A는 T-55 → T-63 → T-59, 슬롯 B는 T-57(추가 기록 대기)이다. T-55를 `review`로 올리면 슬롯 A가 빈다.

| 순서 | 작업 | 시작 조건 | 캔버스 | 요청 글 |
|---|---|---|---|---|
| 1 | **T-55 마무리 → review** | 바로. 답변 파일 `docs/claude_gpt/2026-12-08_T-55_gpt.md`(또는 07 날짜)에 7688·7687·8010 시작·종료 줄, R5 기대값 변경 기록(`test_paths_qa.py::test_edge_args` 65~67행, 파일은 고치지 않음 — r1 안내) | `docs/specs/T-55.md` | `2026-12-07_T-55_claude.md`, `2026-12-07_T-55_claude_r1.md` |
| 2 | **T-63** F-07 수집 구현(네트워크 0, 픽스처만) | T-55 review 뒤 슬롯 A. T-60 done 충족(D-195). **T-59보다 먼저**(D-193) | `docs/specs/T-63.md` | `2026-12-07_T-63_claude.md` |
| 3 | **T-57 추가 기록 2건** | (가) 실API 스모크: **T-55 QA(Claude)의 8010 종료 줄이 생긴 뒤**. (나) Python 비DB 회귀: T-60 done 충족 — 바로 가능 | `docs/specs/T-57.md` | `2026-12-07_T-57_claude.md` |
| 4 | **T-59** F-09 DDL v0.2.0 | T-63을 review로 올린 뒤, 7688 순서(T-55 QA 다음) | `docs/specs/T-59.md` | `2026-12-07_T-59_claude.md` |
| 5 | **T-50** SC-03 채점 | 사용자 T-49 검수(12-08) 끝 + Claude pm 캔버스 확정 뒤. 캔버스는 아직 없다 | (8일차 pm 작성) | (8일차 pm 작성) |

- 모든 작업은 **캔버스 11장을 먼저 채운다.** 빈칸·모순이 있으면 구현하지 말고 답변 파일에 질문만 남긴다.
- T-72(F-14 섹션 선별, GPT)는 착수 조건이 됐지만(T-70 done, D-203) **캔버스가 아직 없다.** 8일차 Claude pm이 U-11("평균" 계산 방식)을 정한 뒤 캔버스를 쓴다. 슬롯 순서는 그때 정한다.
- 교차 QA 예정: T-53(2일차 수집 뒤 일괄 1회, D-184). 시점은 Claude pm이 따로 요청한다.

## 비DB 기준선 (D-196)

- 판정 기준: **비DB 실패 0**. 알려진 실패는 비DB 0건, Neo4j 2건(아래).
- 7일차 pm 마감 측정: **901 passed·9 skipped·251 deselected·실패 0**(556.88s). T-55·T-57 미커밋이 섞인 트리 값이라 passed 수 기준선으로 쓰지 않는다. 착수 직후 다시 재서 캔버스 11장에 적는다.
- Neo4j 알려진 실패: ① `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`(D-174 ①, T-59에서 해소) ② `tests/query/test_paths_qa.py::test_edge_args`(T-55 R5 영향, T-55 QA가 기대값을 바꿀 때까지, D-197).

## Neo4j·포트 사용 계획 (8일차)

| 자원 | 순서 |
|---|---|
| 7688(테스트) | T-55(GPT) → T-55 QA(Claude) → T-59(GPT) → T-59 QA. 동시 사용 금지 |
| 7687 읽기, API 8010 | T-55(GPT) → T-55 QA(Claude) → T-57 스모크(GPT) |
| 7687 쓰기 | 없음(T-54는 T-53·T-50·T-59 뒤) |
| DART | **Claude T-53 2일차만**(FY2025 E 보충 → FY2021, 최대 10,552회). GPT 작업 DART 0 |
| data.go.kr | GPT T-63은 네트워크 0. 실호출은 T-64(Claude) |

- 시작 전 `docs/claude_gpt/`에 해당 자원의 열린 알림(시작 줄만 있고 종료 줄이 없는 파일)이 없는지 확인한다. 자기 답변 파일 맨 위에 KST 시작 줄, 끝나면 종료 줄을 쓴다.
- 7일차 마감 시점(19:57 KST) 열린 알림은 없다. Docker 컨테이너 `kgraph-neo4j`(7687)·`kgraph-neo4j-test`(7688)가 떠 있고, 8010 LISTEN은 없다.
- 7688이 꺼져 있으면 직접 기동하지 말고 답변에 적는다.

## 사용자 일정 (참고)

- **12-08: T-49 SC-03 새 표본 200행 검수**(사용자, 3~4시간). 끝나면 T-50(GPT) 캔버스를 Claude pm이 쓴다.
- 12-08: T-53 2일차 DART 수집(Claude).
- 푸시: 7일차분 완료.

## 건드리면 안 되는 파일

- `eval/sc03/sc03_sheet_20261202.csv`(사용자 소유 옛 시트), **`eval/sc03/sc03_sheet_20261206_m2.csv`(12-08 사용자 검수 중 — 열지도 쓰지도 말 것)**
- `docs/tasks.md`·`docs/status.md`·`docs/decisions.md`(pm), `docs/01_prd.md`·`02_features.md`·`03_milestones.md`(planner), `ontology/`·`docs/04_ontology_spec.md`(architect), `README.md`
- `src/kgraph/ingest/dart/*`·`data/normalized/raw_relations/`·`data/normalized/manifests/`·`data/work/t53/`·`data/cache/dart_usage.json`(Claude T-53 2일차)
- `src/kgraph/ingest/dart/document.py`·`filings.py`·`data/normalized/docs/`(T-70 산출물, 읽기만)
- `.env`(열거나 출력 금지)
- `docs/reports/daily/*`(Claude pm·오케스트레이터 소유)
- 각 캔버스 5장 밖 파일

## 보고 방식

- 작업마다 답변 파일 `docs/claude_gpt/2026-12-08_T-xx_gpt.md`를 쓴다. 자원 시작·종료 줄, 11장 기입 여부·기준선, 테스트 수치, 발견 결함, 변경 파일 목록, "review 요청"을 담는다.
- 보고서 `docs/reports/txx_report.md`(캔버스 4장).
- 사용자 결정은 답변 파일에 적는다(위 "고칠 운영 습관").
- 커밋·푸시·`done` 지정·`docs/tasks.md` 수정은 하지 않는다.
