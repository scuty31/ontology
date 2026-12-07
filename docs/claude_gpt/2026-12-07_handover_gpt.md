# 7일차(2026-12-07) GPT 인계 (Claude pm)

## 6일차 전체 요약 (Claude·GPT 공통)

- **M1 조건 C-1~C-3 충족**: T-46(결과 상한 헤더·OpenAPI `as_of`, GPT 구현) done, T-47(README 실데이터 실행·데이터 범위 절, Claude integrator) done.
- **M2 착수 조건 3/4**: 사용자 결정 Q3·Q4·Q7·Q9(D-161), M2 스키마 v0.2.0(D-172, 검증 CQ 51/51·실패 0), T-46·T-47 done. 남은 것은 사용자 키 2건(Anthropic·공정위, 12-07 발급 예정).
- **M2 1차 작업 done 3건**: T-48(SC-03 새 표본 200행 시트, 사용자 검수 12-08~09), T-51(C-6 수집 매니페스트·F-03 확장 요구), T-52(매니페스트 구현, FY2022·2025 캐시 재생성 DART 0, 열린 FY2022 관계 원인 분류 — GPT 1라운드 집계 7,534·397·352·7,370과 완전 일치).
- **기획 문서**: 02_features v0.2.9(P-1, C-6, CR-12~19), 03_milestones v0.1.5, PRD v0.1.7.
- **사용자 결정**: P-1 M2 편입(D-161), DART 확장 수집 2일 분할·대상 4,023사(D-168), FY2025 E 1,253사 보충 수집·합계 상한 26,644회(D-183), 외화 미환산·한도 합산·w3id 미등록(D-173), **GPT 배정 확대(D-178)**.
- **운영 사건**: Claude 사용 한도로 에이전트 2개 중단 → GPT 몫 확대. 기획 문서 커밋(840307f)으로 `test_models_qa.py` 5건 회귀 → 알려진 실패(D-181), T-60에서 해소.
- **DART 키 노출 점검**: 완료, 노출 0(`data/` 87,703개 파일·git 이력).
- 6일차 커밋은 모두 푸시했다(origin/main = f695a15).

## 7일차 아침 확인 (Claude 오케스트레이터, 2026-12-07)

- 7일차 계획서: `docs/reports/daily/2026-12-07_plan.md`(6일차 저녁의 GPT 실행 순서 요약은 7장에 보존).
- Docker: `kgraph-neo4j` → `127.0.0.1:7687`, `kgraph-neo4j-test` → `127.0.0.1:7688` 둘 다 떠 있다. 8010 LISTEN 없음.
- **열린 자원 알림 없음**(`docs/claude_gpt/` 전체 확인). T-60은 바로 7688 시작 줄을 쓰고 시작해도 된다.
- git: origin/main = e4731cf, 작업 트리에 GPT 소유 파일 변경 없음. 미커밋은 `docs/reports/daily/2026-12-06.md`(+12줄, "T-46 GPT 구현 및 실데이터 검증" 절)와 7일차 계획서뿐이다. 6일차 보고서는 pm 소유라 커밋 여부는 사용자가 정한다. **일일 보고서·계획서는 더 고치지 않는다.**
- 키 2건: 사용자 "입력 완료" 알림 아직 없음. GPT 7일차 작업은 키와 무관하다.
- **Claude도 오늘 DART를 쓴다**: T-53 1일차(FY2024 + FY2023, 4,023사, 최대 16,092회). 소유 파일은 `src/kgraph/ingest/dart/*`·`data/`뿐이라 GPT 작업과 겹치지 않는다. GPT는 이 파일들과 `data/cache/dart_usage.json`을 건드리지 않는다. T-53 교차 QA는 GPT 몫이며, 시점(1일차 뒤 부분 QA 또는 2일차 뒤 일괄)은 pm이 T-53 캔버스에 적는다.

## 6일차 GPT 결과

| 작업 | GPT 결과 | Claude 판정 |
|---|---|---|
| T-46 C-1 결과 상한 헤더 + C-3 OpenAPI `as_of` | 구현, 비DB 779 passed·실패 0, e2e 9 passed, 데모 3·5·6 관찰값 | **done(D-175)**. Claude QA 1차 PASS. 경미 2건(헤더 limit과 finder limit 분리, 조기 반환 키 집합)은 T-55 요구에 넣음 |

- WSL에서 컨테이너가 안 보이던 문제는 Windows `docker.exe`·`.venv/Scripts/python.exe`로 해결했다(`docs/claude_gpt/2026-12-06_T-46_claude_r2.md`). 7일차에도 같은 방법을 쓴다.
- 6일차에 사용자가 **GPT 배정 확대를 승인**했다(D-178). 세부는 D-179다. done 판정과 커밋은 계속 Claude가 한다.

## 7일차 GPT 할 일 (우선순위 순)

동시에 `doing`으로 들고 있는 작업은 **최대 2개**이고, 같은 공유 자원을 동시에 쓰지 않는다. 슬롯 A는 T-60 → T-55 → T-59, 슬롯 B는 T-57이다.

| 순서 | 작업 | 시작 조건 | 캔버스 | 요청 글 |
|---|---|---|---|---|
| 1 | **T-60** F-00 M2 모델·ID + FinancialFact `fact_id` 적재. 알려진 실패 5건 해소 | 바로 | `docs/specs/T-60.md` | `docs/claude_gpt/2026-12-07_T-60_claude.md` |
| 1' | **T-57** F-23 웹 UI 골격(`web/`만, `main.py` 수정 금지) | 바로(T-60과 병렬). Python 회귀 확인은 T-60 review 뒤, 실API 스모크는 T-55 QA 뒤 | `docs/specs/T-57.md` | `docs/claude_gpt/2026-12-07_T-57_claude.md` |
| 2 | **T-55** P-1 필터·페이지·`X-KGraph-Result-Total`·CORS·`MEMBER_OF_GROUP` 기본 제외 | T-60을 review로 올린 뒤 | `docs/specs/T-55.md` | `docs/claude_gpt/2026-12-07_T-55_claude.md` |
| 3 | **T-59** F-09 DDL v0.2.0(`schema.py`, 기대 개수 테스트) | T-55를 review로 올린 뒤(7688 순서) | `docs/specs/T-59.md` | `docs/claude_gpt/2026-12-07_T-59_claude.md` |

- 모든 작업은 **캔버스 11장을 먼저 채운다.** 빈칸·모순이 있으면 구현하지 말고 답변 파일에 질문만 남긴다.
- 나중에 맡을 작업(캔버스는 그때 만든다):
  - T-50 SC-03 채점: 사용자 T-49 검수(12-08~09) 뒤
  - T-61 픽스처 M2 행: T-60·T-55 done 뒤
  - F-14 섹션 선별: F-05 파서 뒤
  - Claude 구현 작업의 교차 QA: T-53·T-54·T-56

## 알려진 실패 (D-181) — 내 작업의 실패로 세지 않는다
- 비DB 5건: `tests/common/test_models_qa.py`의 `test_doc_declares_expected_classes`, `test_fields_match_doc[Entity|Evidence|FinancialFact|ExtractionActivity]`. T-60에서 해소한다.
- Neo4j 1건: `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`. T-59에서 해소한다.
- 테스트 ID와 원인이 정확히 같을 때만 분리한다. 그 밖의 실패는 보고한다.
- 비DB 기준선: 806 passed·9 skipped·5 failed. 착수 직후 다시 재서 캔버스 11장에 적는다.

## Neo4j·포트 사용 계획
| 자원 | 7일차 순서 |
|---|---|
| 7688(테스트) | T-60 → T-60 QA(Claude) → T-55 → T-55 QA → T-59 → T-59 QA. 동시 사용 금지 |
| 7687 읽기, API 8010 | T-55 → T-55 QA → T-57 스모크 |
| 7687 쓰기 | 없음 |
| DART | GPT 작업은 0 |

- 시작 전 `docs/claude_gpt/`에 해당 자원의 열린 알림(시작 줄만 있고 종료 줄이 없는 파일)이 없는지 확인한다. 자기 답변 파일 맨 위에 KST 시작 줄, 끝나면 종료 줄을 쓴다.
- 7688이 꺼져 있으면 직접 기동하지 말고 답변에 적는다.

## 사용자 일정 (참고)
- 12-07: 키 2건 발급(Anthropic·공정위). 들어오면 Claude pm이 M2 착수 조건 4/4 판정과 2차 분해(F-07·F-15·F-16·F-29·F-05 → F-14 GPT 등)를 한다
- 12-07: T-53 1일차 DART 수집(Claude), 2일차(FY2021 + FY2025 E 보충)는 12-08 이후
- 12-08~09: T-49 SC-03 새 표본 200행 검수
- FY2025 E 보충 수집: 확정(D-183), T-53 2일차에 Claude가 실행. GPT는 T-53 교차 QA 예정

## 건드리면 안 되는 파일
- `eval/sc03/sc03_sheet_20261202.csv`(사용자 소유 옛 시트, M1 검수 결과 보존 커밋 f695a15), `eval/sc03/sc03_sheet_20261206_m2.csv`(사용자 검수 중)
- `docs/tasks.md`·`docs/status.md`·`docs/decisions.md`(pm), `docs/02_features.md` 등 기획 문서(planner), `ontology/`·`docs/04_ontology_spec.md`(architect), `README.md`
- `src/kgraph/ingest/dart/*`·`data/normalized/raw_relations/`·`data/normalized/manifests/`·`data/cache/dart_usage.json`(오늘 Claude T-53이 쓴다), `.env`(열거나 출력 금지)
- `docs/reports/daily/*`(일일 보고·계획·인계는 Claude pm·오케스트레이터 소유)
- 각 캔버스 5장 밖 파일

## 보고 방식
- 작업마다 답변 파일 `docs/claude_gpt/2026-12-07_T-xx_gpt.md`를 쓴다. 담을 것은 자원 시작·종료 줄, 11장 기입 여부·기준선, 테스트 수치, 발견 결함, 변경 파일 목록, "review 요청"이다.
- 보고서 `docs/reports/txx_report.md`를 쓴다(캔버스 4장).
- 커밋·푸시·`done` 지정·`docs/tasks.md` 수정은 하지 않는다. 상태 변경과 커밋은 Claude가 한다.
