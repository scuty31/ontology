# T-61 M2 mini_graph 픽스처

## 1. 변경

| 파일 | 이전 → 현재 | 변경 |
|---|---|---|
| entities | 15 → 18 | 신규 가상 엔터티 3개, 라온 집단 속성·근거 갱신 |
| relations | 22 → 33 | 보증 3·신용보강 1·거래 2·소속 5 추가, 기존 M2 골격 4행 갱신 |
| evidence | 21 → 32 | 근거 11행 추가, 기존 DART_DOC 3행의 섹션·해시와 FTC 근거 1행의 서비스 이름 갱신 |
| financials | 4 → 18 | FY2023~FY2025 CFS 각 6계정, 기존 4행 보존 |
| extraction_activities | 0 → 2 | TTL 추출 활동 ID와 설정 유지 |
| events | 2 → 2 | 원본 보존 |

## 2. 요구사항 대응

| 요구 | 결과 |
|---|---|
| R1–R2 | TTL 합본의 ID·속성 반영. 책임준공 `COMPLETION_GUARANTEE`, FTC 소속 서비스 이름, 추출 활동·근거 연결 갱신. |
| R3 | 아래 M1 바이트 비교 통과. |
| R4–R5 | TTL 관계·추출·재무 ID 및 원본 근거 해시 검증. M2 관계 종료일은 README의 기대값 표에 기록. |
| R6 | 합본 크기·TTL 대조·회계연도별 자산 등식과 재무 18행 단언 반영. M1 직렬화 테스트의 허용 범위 충돌은 아래 기록. |
| R7–R8 | 변경 전 기준선 완료, 변경 후 집중 실패 2건 확인. 후속 7688 전체 영향 분석 대기. |
| R9 | README의 파일 행 수, 가상 시나리오와 M2 종료일 표 갱신. |
| R10 | API 및 경로 소스 변경 0. |

## 3. M1 바이트 불변

`git show b2cb006:<경로>`의 원본과 현재 JSONL을 ID별로 매핑하고 각 행을 개행 포함 바이트로 비교했다. 기존 엔터티 14행, HOLDS_SHARES 18행, 근거 17행, 재무 4행, 이벤트 2행이 동일하다. 바뀐 기존 행은 M2 집단 1개, M2 관계 4개, M2 근거 4개다.

## 4. 영향 분석

| 테스트 | 단언 위치 | 이전 → 현재 | 원인·조치 |
|---|---|---|---|
| `test_all_models_validate_and_sizes` | `tests/common/test_fixtures.py` | 관계 22→33, 근거 21→32, 엔터티 18·이벤트 2·재무 18을 정확히 검사 | TTL 추가 행 반영. |
| `test_matches_examples_ttl_entities_and_evidence` | 같은 파일의 TTL 로더 | M1 원본 → 합본 | 기존 지분 관계·M1 종료일 단언을 유지하고 M2 엔터티·근거를 포함. |
| `test_m2_events_and_financials` | 같은 파일 | 단일 계정 맵 → 회계연도별 계정 맵 | FY2023~FY2025 각 자산=부채+자본 검증. |
| `test_fixture_fact_ids_match_ontology` | `tests/common/test_models_m2.py:59` | 4→18 | 합본의 FY2023~FY2025 각 6계정. |
| `test_m1_jsonl_roundtrip[entities.jsonl-Entity-optional0]` | `tests/common/test_models_m2.py`, R6-b | 전체 행의 선택 필드 `None` → 집단 ID는 두 필드 필수, 그 밖은 `None` | `GRP:` 접두어로 판정하고 대상 존재를 검사한다. 전체 행 반복과 왕복 단언 두 줄을 그대로 유지했다. |
| `test_m1_jsonl_roundtrip[evidence.jsonl-Evidence-optional1]` | `tests/common/test_models_m2.py`, R6-b | 전체 행의 선택 필드 `None` → LLM 근거는 두 필드 필수, 그 밖은 `None` | LLM 관계에서 근거 ID 집합을 산출하고 대상 존재를 검사한다. 전체 행 반복과 왕복 단언 두 줄을 그대로 유지했다. |

### r3 변경 후 7688 영향

최초 전체 실행은 229 passed, 43 failed, skip 0이었다. M1 CQ 기대값은 전부 그대로 통과했다. 아래 43개 케이스의 기대값을 반영했다. QA 소유 두 파일의 변경은 엔터티 수 리터럴뿐이다.

| 테스트 | 변경 위치 | 이전 → 새 기대값 | 근거 |
|---|---|---|---|
| `test_id_parameters_are_bound_not_interpolated` | `test_paths_qa.py:61` (QA 소유) | 엔터티 15→18 | 하늘개발·라온물류·B사 추가. |
| `TestAsOf::test_subgraph_as_of` | `test_service.py:128–129` | 최신 관계 4→5, `rel:0207202560000001` 추가 | 가온전자→아라테크 보증. 과거 기대값 유지. |
| `TestSnapshotRows::test_limit_and_rel_type_filter` | `test_service.py:190` | 보증 1→2, `rel:0511202560000001` 추가 | 다솜건설→하늘개발 신규 보증. |
| `TestFinancialsEvents::test_financials` | `test_service.py:233–256`, 사용자 승인 | 전체 4→18, FY2024 0→6, 2개 연도 4→12 | FY별 6계정. FY2024 ID·계정·금액·법인·CFS·공시일·근거를 정확히 확인한다. 자산 등식은 연도별로 검증한다. |
| `TestSearchRobust::test_special_inputs_do_not_raise_nor_mutate` 31개 | `test_service_qa.py:140` (QA 소유) | 엔터티 15→18 | 특수 입력의 검사 방식 유지, 픽스처 노드 3개 추가 반영. |
| `test_idempotent_double_load` | `test_loader.py:65–66,71` | 삽입·재적재 (15,21,22,2,4)→(18,32,33,2,18) | 엔터티+3, 근거+11, 관계+11, 이벤트 변화 0, 재무+14. |
| `test_reject_events_and_financials` | `test_loader.py:109` | 재무 삽입 4→18 | 14건 추가, 잘못된 근거 거부 1 유지. |
| `test_labels_consistent_with_market` | `test_loader.py:122` | 엔터티 15→18 | 비상장·미해소·익명 각 1개. 기존 상장 집합 유지. |
| `test_valid_to_matches_examples_ttl` | `test_loader.py:191` | 관계 22→33 | 보증+3·신용보강+1·거래+2·소속+5. M1 종료일 7건 유지. |
| `test_coverage_shape` | `test_loader.py:280,283,286–289` | 엔터티 15→18, 관계 22→33, 보증/LLM 1→4, 2022년 7→8·2025년 15→22, open 15→26, 근거 21→32 | FY2022 보증 1행, FY2025 7행, FY2026 소속 3행. closed 7 유지. |
| `test_cli_run_all_on_fixture` | `test_loader.py:296,298` | 엔터티 15→18, 관계 22→33, 재무 4→18 | 합본 픽스처 총계. 이벤트 2, M1 종료일 7 유지. |
| `test_cli_main_with_env` | `test_loader.py:317` | 관계 22→33, 엔터티 15→18 | 합본 픽스처 총계. |
| `test_coverage_empty_db_and_serializable` | `test_loader_qa.py:209` (QA 소유) | 엔터티 15→18 | base가 엔터티만 적재. 관계 0 유지. |

특수 입력 31개 테스트의 케이스 접미어:

```text
["]
[\\]
[*]
[?]
[~]
[^]
[{]
[}]
[[]
[]]
[(]
[)]
[:]
[/]
[!]
[&&]
[||]
[+]
[-]
[\uac00\uc628 OR \ub9c8\ub8e8]
[\uac00\uc628 AND NOT]
[name_ko:"\uac00\uc628"]
[\uac00\uc628*]
[\uac00\uc628~2]
[q24]
[') RETURN 1 //]
[' OR 1=1 //]
[}) MATCH (n) DETACH DELETE n //]
[\uac00\uc628\x00]
[\uac00\uc628\n\uc804\uc790]
[\u202e\uac00\uc628]
```

## 5. 테스트

- 변경 전 비DB 986 passed, 11 skipped, 274 deselected, 실패 0.
- 변경 전 7688 272 passed, 0 skipped, 실패 0. `KGRAPH_QA_PERF=1`로 합성 적재 성능 포함.
- 변경 후 집중 55 passed, 2 failed. 신규 TTL 대조 3건과 `test_fixtures_qa.py` 통과. 변경 후 7688은 중단해 전체 판정 없음.
- 변경 후 비DB 전체 987 passed, 2 failed, 11 skipped, 274 deselected. 유일한 실패는 4장의 M1 직렬화 두 케이스다.
- r3 집중 실행 57 passed, 실패 0.
- r3 비DB 전체 989 passed, 11 skipped(실API e2e), 274 deselected, 실패 0.
- 기대값 수정 후 최종 비DB 1,001 passed, 11 skipped, 274 deselected, 실패 0. 이전 r3 실행 이후 T-65 커밋의 테스트 12건이 추가됐다.
- 기대값 수정 후 최종 7688 전체 272 passed, 0 skipped, 1,014 deselected, 실패 0(합성 성능 2건 포함, 1,433.35초). M1 CQ 테스트와 기대값은 수정 없이 통과했다.

## 6. 7688

2026-12-08 20:17:45 KST 시작, 20:44:02 KST 반납. 7687 및 외부 서비스 호출 0.

r3 사용은 2026-12-08 21:09:30 KST에 시작했고 2026-12-08T22:48:39+09:00에 7688을 반납했다.

## 7. 키 비노출

신규 근거의 본문 해시는 TTL의 가상 값이다. 임시 JSONL 직렬화에서 T-61a 검사 통과, 대조 문서 경로와 키 필드명은 검출했다. 픽스처에 비밀값을 추가하지 않았다.

## 8. 직렬화 관찰

신규 엔터티 3행과 해당 FTC·DART_API 근거 5행에는 M2 선택 필드가 명시적 `null`로 들어 있다. 신규 또는 갱신한 행은 모델의 기본값을 함께 기록하는 `write_jsonl`로 생성했다. 입력과 모델이 같으면 해당 키와 값도 동일하게 기록된다. 기존 M1 행은 원래 바이트를 복사했기 때문에 선택 필드 키가 없다.
