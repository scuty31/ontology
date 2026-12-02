# T-17b 보고서: planner 문서 갱신 (온톨로지 v0.1.2 반영, 2026-12-02)

- 작성: planner (opus), 2일차 세션
- 입력: `docs/reports/t17_v012_report.md` 6장, `docs/04_ontology_spec.md` 14장, `ontology/neo4j_mapping.md` 2.3·2.5·2.6·2.7·5.2, `docs/decisions.md` D-74~D-83, `docs/tasks.md` T-17b·T-18a·T-20a 행. 인터페이스를 맞추려고 `src/kgraph/resolve/{resolver,relations,__main__}.py`를 읽기만 함
- 규칙 준수: 코드·`ontology/` 수정 없음. tasks.md는 T-17b 행만 수정(`review`). 결정 번호: 작업 중 pm이 D-83을 먼저 써서 planner 결정은 **D-84**

## 1. 바뀐 파일과 절

| 파일 | 절 | 변경 | 근거 |
|---|---|---|---|
| `docs/02_features.md` → **v0.2.3** | 머리글, 변경 이력 | 버전 줄, v0.2.3 행 1줄 | D-84 |
| | 0.4 `Entity.entity_id` 주석 | UNR: 이름 인자 = `clean_name(원문).main`, PER: 이름키 = 정리명 또는 `정리명#relate키\|각주`(같은 보고서 안에서 (relate, 각주) 조합이 2가지 이상일 때), `clean_name` 바꾸면 ID 바뀜 → architect 통지·재적재. 공식 불변 | D-77, D-78 |
| | 0.4 `Relation.props.share_class` 주석 | 타법인출자 행은 피출자명에 종류 표기가 있을 때만 F-08이 채움, 없으면 None(CR-01 좁힘). relation_id 입력이라 보통·우선 행은 서로 다른 관계 | D-75 |
| | 0.5 스냅샷 선택 | 키에 출처 구분 `r.holder_role IS NOT NULL` 추가(CR-11), 이유와 "기존 결과 불변" 기록, F-11·F-12·CQ-01/08이 같은 5개 키를 쓴다고 명시 | D-75, 매핑 5.2 |
| | F-03 | 처리 설명에 D-80 전처리 3종(ditto, column_shift, LARGEST 0명 fallback). 완료 조건 3개 추가: 전처리 단위 테스트, 리포트 `largest_inferred_reports` + `reports_without_largest` + column_shift 목록, 캐시 재생성 수치 재현(0명 2·4, 미적용 16·1, DART 0) | D-80, 매핑 2.7 |
| | F-08 설명 | "후보 집합" 항목 신설(master + corpCode 이름표, EXACT·ALIAS만, FUZZY는 master만, 영문 전용명 제외, 현재 이름표 한계). 규칙 (4) 유사도를 편집거리·master 후보만으로 정정, 동명 tie-break(법인 형태 → 상장사 1개 → UNR), FUZZY 가드 확정. 옛 문구 "make_unresolved_id(원문명)" → 정리명 | D-76, D-77 |
| | F-08 인터페이스 | T-20 실제 시그니처에 맞춤: `Resolver(..., directory=, fuzzy=)`, `resolve_relations(..., log=, merge=, share_class_from_name=True)`. `Resolution.candidate_source` 추가. CLI 기본값·끄는 옵션(`--no-directory`, `--no-share-class-from-name`). 출력 목록에 `entities/dart_directory.jsonl`·evidence·리포트 파일 전부 | D-75, D-76, D-84 |
| | F-08 처리·완료 조건 | 피출자명 종류 → share_class, UNR·PER 이름 인자 후 합산, 합산 보완 2건(otr 합>100은 최댓값, 완전 중복 1회). 완료 조건 5개 추가(이름표·출처 열·SC-03 주/참고 수치·표본 비율, 롯데칠성 2관계, UNR 각주 변형·동명이인 4사례, 파라다이스·북팔·강윤근) | D-75~D-79 |
| | F-09 | 입력 파일 목록(`dart_master`·`dart_directory`·`unresolved`·evidence·relations, 엔터티 먼저). 완료 조건 2개: coverage에 이름표 엔터티 수 별도 줄(SC-01 불변), 이름표 파일 누락 시 거부 테스트 | D-76 조건 7·8 |
| | F-11 | `_SNAPSHOT` 키 출처 구분(T-14b) + 완료 조건(이름 유래 COMMON 타법인출자 행 + 최대주주현황 COMMON → 2행) | CR-11 |
| | F-12 | 대표 경로 선택 키에 출처 구분 포함 | CR-11 |
| `docs/01_prd.md` → **v0.1.3** | 버전 줄, SC-03 | 해소율 주 수치 = 이름표 포함, 참고 = master만, 검수 표본에 DIRECTORY 비율 반영 | D-76 |
| `docs/decisions.md` | append | **D-84** [planner] [확정] | - |
| `docs/tasks.md` | T-17b 행만 | 상태 `review`, 비고 한 줄 | - |

## 2. planner가 정한 것 (D-84)

- `Resolution.candidate_source: Literal["MASTER", "DIRECTORY"] | None = None` — 선택된 entity_id의 출처(UNRESOLVED·PERSON은 None). `resolve_report.csv`·SC-03 검수 시트의 열 이름도 같다. T-20a 구현이 이 이름을 따른다.
- SC-03 참고 수치(master만)는 같은 입력을 `--no-directory`로 해소한 결과로 낸다(근사치가 아닌 별도 실행).
- "검수 표본에 DIRECTORY를 비율대로" 판정 기준: 층화 추출이거나, 표본 DIRECTORY 비율이 전체 해소 결과 비율과 ±5%p 이내. 시트 머리에 두 비율을 적는다.
- coverage의 이름표 엔터티 수는 그래프에 출처 속성이 없으므로 센 방법을 구현자(T-34)가 정해 리포트에 적는다. 새 노드 속성이 필요하면 architect에 요청.

## 3. F-00 공통 계약

공식·모델 필드 변경 없음. share_class는 기존 props 키이고, UNR·PER은 함수에 넘기는 이름 인자만 바뀐다. pm에 멈춤 보고할 사항 없음.

## 4. 미결정·확인 필요

- coverage `directory_entities`를 세는 방법(파일 기준 집계로 충분한지, 노드 속성이 필요한지) — T-34 착수 시 integrator가 판단, 속성이 필요하면 architect.
- ±5%p 기준은 planner 제안 수치다. 200건 표본에서 무작위 추출로도 대체로 들어오는 폭이지만, pm이 더 엄격하게(층화 필수) 하려면 D-84를 갱신.

## 5. 리스크 (pm 확인)

- T-20a가 이미 다른 필드명으로 출처 열을 구현했다면 D-84 이름(`candidate_source`)과 맞춰야 한다. T-20a 시작 전에 이 보고서를 전달하는 것을 권장.
- 현재 CLI `--share-class-from-name`은 `store_true`(기본 끔)다. 기본을 켜면 끄는 옵션(`--no-share-class-from-name`)이 필요하다. T-20a 범위에 넣어야 한다.
- 이름표 해소의 실데이터 정확도는 아직 모름(architect 리스크와 같음). SC-03 200건 검수에서 DIRECTORY 출처를 따로 집계하는 것이 유일한 확인 수단이다.
