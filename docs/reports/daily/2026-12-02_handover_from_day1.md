# 1일차 세션 → 2일차 세션 인계 (2026-12-02)

- 작성: 1일차 세션 오케스트레이터. 2일차 세션의 요청을 받아 작성했습니다.
- 마지막 커밋: `b28f860`. 그 뒤의 변경은 **모두 커밋되지 않았습니다.** 4장을 보세요.
- 1일차 세션의 에이전트는 모두 사용량 한도(15:30 KST 해제)로 **작업 도중에 멈췄습니다.** 1일차 세션은 이후 새 에이전트를 띄우지 않습니다.
- 에이전트 ID는 1일차 세션 안에서만 이어 쓸 수 있습니다. 그래서 2일차 세션은 **새 에이전트로 재개**해야 합니다.

## 1. 작업 상태

| 작업 | tasks.md 상태 | 실제 상태 | 산출물 / 다음 할 일 |
|---|---|---|---|
| T-07b, T-09, T-10, T-16 | done | done (D-65, 커밋 b28f860) | — |
| **T-14** F-11 GraphService | review | **재작업 중에 중단.** T-15 QA FAIL을 고치다가 한도에 걸렸습니다. | `src/kgraph/query/service.py`, `tests/query/`. 고칠 항목은 `docs/qa/T-15.md`에 있습니다. 중요: PathEdge.props에 시점 키를 항상 넣고 valid_to=None, get_industry_peers는 name_ko→entity_id 순으로 정렬. 경미: limit=min(limit,1000), CONTAINS 후보를 자르기 전에 정렬, 알림은 UNRECOGNIZED 분류만 끄기(neo4j_mapping 4.4). **service.py가 중간까지만 수정됐을 수 있으니 먼저 diff를 확인하세요.** 끝나면 T-15 재검증. |
| **T-15** F-11 QA | qa-FAIL | 판정은 끝남 | `docs/qa/T-15.md`, `tests/query/test_service_qa.py` (58건 중 2건 실패, 이 파일은 QA 소유) |
| **T-17** architect | review | 1차 결정은 끝남(D-66~D-71, 온톨로지 v0.1.1, validate.py 46/46). **추가 결정 3건을 진행하다 중단** — v0.1.2 문서를 쓰는 중이었습니다. | 추가 결정 요청: (1) 피출자명에 붙은 주식 종류를 이름에서 떼어 share_class로 옮길지(T-20의 `share_class_from_name` 옵션, 기본은 꺼짐). (2) F-08이 corpCode 전체 12만 개를 후보로 쓰고, 매칭된 비상장 법인을 `entities/dart_directory.jsonl`로 내보내는 것을 승인할지. (3) UNR id에 각주를 지운 이름을 쓸지. 함께 검토할 입력: `docs/reports/t20_trial_findings_session2.md` (한 회사 안의 동명이인 2명 합산 문제 포함). **`docs/04_ontology_spec.md`, `ontology/*`가 v0.1.2로 중간까지만 수정됐을 수 있습니다.** `ontology/tools/validate.py`를 다시 돌려 확인하세요. |
| **T-18** F-03 전체 수집 | **todo (갱신 안 됨)** | **수집 완료.** 셀을 갱신하기 전에 한도에 걸렸습니다. | 아래 2장. config yaml은 부록 A/B로 교체했습니다(`provisional: false`). 리포트 3항목(매핑 미적용, 최대주주 0명, 기한 밖 접수)은 report.json에 키로 들어가지 않았습니다. `out_of_window_count`만 있습니다. **3항목이 구현됐는지 ownership.py와 tests에서 확인이 필요합니다.** 그 뒤 T-19 QA를 진행하세요(T-16의 코드 변경 3건도 재확인). |
| **T-20** F-08 엔터티 해소 | review | 구현 완료 | `src/kgraph/resolve/*` (resolver, names, relations, directory, report, sc03, `__main__`), `tests/resolve/` (115 passed), `config/alias_overrides.csv`. 표본 해소율: 피출자 42.5%(해외 제외 63.2%), 주주 71.5%. 다음은 T-30(실데이터 해소 + SC-03 시트) → T-31 → 사용자 검수(T-32). T-17 추가 결정 (1)~(3)에 따라 옵션이 바뀔 수 있습니다. |
| T-09a | todo | 시작 전 | F-09 보완: props 예약 키 보호, v0.1.1 DDL(관계 유니크 제약, D-71), 한 입력 안의 relation_id 중복 거부, source_row_count. `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`가 현재 **실패**합니다. 매핑 4장이 15문장으로 늘었기 때문이고, integrator가 기대값을 15문장·제약 7개·인덱스 14개로 고쳐야 합니다. |

## 2. T-18 실데이터 수집 결과 (`data/normalized/raw_relations/`)

| 연도 | 대상 | 데이터 반환 | 013 | 오류 | 중단 | RawRelation | 보고서 | 기한 밖 접수 |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| FY2025 | 2,770 (Y/K/N) | 2,710 | 60 | 0 | 아님 | 48,865 | 5,077 | 532 (277사) |
| FY2022 | 4,023 (전체) | 2,732 | 1,291 | 0 | 아님 | 50,447 | 5,052 | 684 (376사) |

- 파일: `ownership_{2025,2022}.jsonl` (각 약 35MB), `.report.json`, `.report.md`, `.parts/`(이어받기 상태)
- 오늘 DART 사용량: **11,941건** (`data/cache/dart_usage.json`, 한도 19,000). 예상치 약 12,500건 이내입니다.
- 기한 밖 접수가 많습니다(13% 안팎). 정정보고서로 추정되며 U-04/T-35의 근거가 됩니다.

## 3. 기록되지 않았거나 남은 사항

1. **decisions.md 마지막 번호는 D-73입니다.** 아래는 아직 결정 기록에 없습니다.
   - T-20의 corpCode 전체 목록 사용 방식과 `share_class_from_name` — T-17 추가 결정으로 처리하면 됩니다.
   - T-18 완료 사실.
2. **다른 세션이 남긴 파일 정리:** 2일차 세션이 남긴 `src/kgraph/resolve/normalize.py`, `pipeline.py`는 어디에서도 참조하지 않습니다. 그래서 삭제하지 않고 아래 위치로 옮겨 백업했습니다.
   `C:/Users/jihoo/AppData/Local/Temp/claude/557d02bda0ad5bb7/96f4a257-2e37-4a86-9498-afd83cc3b86c/scratchpad/session2_resolve_backup/`
   옮긴 뒤에도 tests/resolve 115건이 통과했습니다.
3. **T-09 경미 이슈**(props의 relation_id 덮어쓰기)는 T-09a 행에 있습니다. T-34 전에 해결해야 합니다.
4. 기업 4,023개를 실데이터 Neo4j(7687)에 미리 적재하는 작업은 아직 하지 않았습니다. tasks.md에 해당 행이 없습니다. 7687은 비어 있습니다(nodes=0).
5. **세션 운영:** 이 프로젝트에 세션이 세 개 열려 있었습니다(1일차, 2일차, ontology-6f). 같은 파일을 동시에 편집할 위험이 있으니 한 세션에서만 작업하세요.

## 4. 커밋되지 않은 변경 (`b28f860` 이후)

- **docs:**
  - `01_prd.md` (v0.1.2, SC-01 분모)
  - `02_features.md` (v0.2.2, D-72·D-73)
  - `04_ontology_spec.md` (v0.1.1, v0.1.2 진행 중일 수 있음)
  - `decisions.md` (D-66~D-73)
  - `tasks.md`
  - `reports/cq_cypher_feedback.md` (T-14 절)
  - `qa/T-15.md`
  - `reports/t20_trial_findings_session2.md`
  - 이 문서
- **ontology:** `kgraph.ttl`, `shapes.ttl`, `examples.ttl`, `neo4j_mapping.md`, `tools/validate.py`, `cq_queries/*` (T-17 v0.1.1, v0.1.2 진행 중일 수 있음)
- **config:** `share_class_map.yaml`, `holder_role_map.yaml` (D-66/D-67 확정본), `alias_overrides.csv` (신규)
- **src:**
  - `ingest/dart/ownership.py` (T-18)
  - `query/service.py` (T-14, 재작업 중)
  - `resolve/*` (T-20)
- **tests:**
  - `ingest/test_ownership.py`
  - `query/` (T-14, T-15 QA)
  - `resolve/` (T-20)

**권고:** 먼저 다음 명령으로 상태를 확인하세요.
- `.venv/Scripts/python ontology/tools/validate.py`
- `.venv/Scripts/python -m pytest -q tests/ingest tests/common tests/resolve`
- Neo4j 테스트는 Docker가 켜진 상태에서 `KGRAPH_REQUIRE_NEO4J=1`로 실행

이 확인으로 중간까지만 수정된 파일을 가려낸 뒤, pm 판정을 거쳐 작업 단위로 커밋하세요.
