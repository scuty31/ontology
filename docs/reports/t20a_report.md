# T-20a 보고서 — F-08 보완 (D-75~D-79, D-84)

- 작성: programmer, 2026-12-02 (2일차 세션)
- 기준: 커밋 7fbbc60의 `src/kgraph/resolve/*`, `docs/reports/t17_v012_report.md`, `ontology/neo4j_mapping.md` 2.5·2.6, `docs/04_ontology_spec.md` 14장, `docs/02_features.md` v0.2.3 F-08(T-17b, D-84)
- 상태: `review` (tasks.md T-20a 행)
- 소유 경로 밖은 수정하지 않았다(`src/kgraph/common` ID 공식, `ownership.py`, `docs/02_features.md`, `ontology/`). Neo4j·DART 호출 0건.

## 1. 구현 내용

| # | 요구 | 구현 | 파일 |
|---|---|---|---|
| 1 | D-75 `share_class_from_name` 기본 true | `resolve_relations(..., share_class_from_name=True)`. CLI `--share-class-from-name/--no-share-class-from-name`(BooleanOptionalAction, 기본 켬). 메타에 값 기록 | `relations.py`, `__main__.py` |
| 2 | D-76 FUZZY pool 기본 master | `FuzzyParams.pool = "master"`. CLI `--fuzzy-pool` 기본 master(값은 메타·해소기 버전 문자열에 기록). 이름표 후보는 EXACT·ALIAS(엄격 키·별칭·변형 키 완전 일치)만 쓴다 | `resolver.py` |
| 3 | 동명 후보 순서 | 기존 `_tiebreak`가 이미 법인 형태 일치 1개 → 상장사 1개 → UNR(`ambiguous`, 후보 기록) 순서였다. 동작은 그대로 두고 테스트로 고정 | `resolver.py`(변경 없음) |
| 4 | D-77 UNR id = 정리명 | 기존 구현이 이미 `make_unresolved_id(clean_name(raw).main)`였다. 각주 변형이 같은 UNR로 모이는지 테스트로 고정. `clean_name`의 main/core 규칙은 바꾸지 않았다(표본 UNR id 집합이 변경 전후 동일, 3장) | `resolver.py`(변경 없음) |
| 5 | D-78 동명이인 개인 분리 | `split_same_name_persons()`: 같은 evidence 안에서 같은 정리명인 PERSON 행이 2개 이상이고 (relate 비교 키, 각주 꼬리표) 조합이 2가지 이상이면 행마다 `make_person_id(filer, f"{정리명}#{relate키}\|{각주}")`. 조합이 1가지면 기본 이름키를 쓰고, 같은 종류 행은 2.5에 따라 합산한다. 표시명(`name_ko`)은 구분자 없는 정리명. relate 키 = 공백·개행 제거(D-67과 같은 정규화). 판정은 `ResolveLog.person_groups`에 기록하고 CLI가 `resolve_person_groups.csv`로 쓴다(`split` / `same_person` / `same_person_indistinct` = "동명 구분 불가 합산"). `split_persons=False`로 끌 수 있다 | `relations.py`, `__main__.py` |
| 5a | 각주 꼬리표 | `CleanName.footnotes`(새 필드)와 `footnote_tag` 속성: clean_name이 떼어 낸 **각주 표기만** 원문 순서대로 공백 없이 담는다(괄호 `(주N)`·`(*N)`·`(N)`·`(*)`, 꼬리 `*N`·`주N)`). 종류·상태 표기는 넣지 않는다. main/core는 바뀌지 않는다 | `names.py` |
| 6 | D-79 (1) otr 합>100 → 최댓값 | `MergeRule.over_cap_by_endpoint = ((otr, "max"), (hyslr, "cap"))`. otr는 서로 다른 값의 합이 100을 넘으면 최댓값을 쓰고 이상치 `share_ratio_over_cap_max`로 남긴다. hyslr는 지금처럼 100으로 자르고 `share_ratio_capped`로 남긴다. 이상치 행에 `endpoint`·`share_ratio_out` 열을 추가했다 | `relations.py`, `__main__.py` |
| 7 | D-79 (2) 완전 중복 행 1회 | `drop_exact_duplicates=True`(기본): 해소 전에 `row_fingerprint(rr)`(RawRelation 전체를 정렬한 JSON)가 같은 행을 버린다. 합산하지 않고 `source_row_count`에도 넣지 않는다. 버린 행은 `ResolveLog.exact_duplicate_rows`와 `resolve_exact_duplicates.csv`에 남는다 | `relations.py`, `__main__.py` |
| 8 | D-76 조건 5·D-84 후보 출처 | `Resolution.candidate_source: Literal["MASTER","DIRECTORY"] \| None = None`: 선택된 entity_id가 master에 있으면 MASTER, 이름표에만 있으면 DIRECTORY, UNRESOLVED·PERSON이면 None. `resolve_report.csv`에 같은 이름의 `candidate_source` 열을 추가했다. `summarize()`에 출처별 집계(`resolved_by_source_*`, `resolution_rate_by_source_*`)를 넣고 md에도 표시한다 | `resolver.py`, `report.py` |
| 9 | D-84 SC-03 시트 | 시트에 `candidate_source` 열을 추가했다. 추출 방식은 candidate_source 기준 **층화 비례 배분**(최대 나머지 방식, 결정론)이다. 두 비율을 시트 열 `population_directory_ratio`·`sheet_directory_ratio`와 meta.json(`population_sources`·`sheet_sources`·`sampling`)에 기록한다. 차이가 ±5%p(표본이 20건 미만이면 1/n)를 넘으면 오류로 멈춘다 | `sc03.py` |
| 10 | names.py 주석 | `(우1,2)`를 각주 예시에서 빼고, 상장 우선주 표기라는 점(PREFERRED, D-75)을 적었다. main이 UNR/PER ID의 입력이라 규칙을 바꾸려면 architect에 먼저 통지해야 한다는 점도 명시했다 | `names.py` |
| - | 버전 | `RESOLVER_VERSION` 0.1.0 → **0.2.0**. 해소기 버전 문자열 예: `0.2.0+ov.2bea20ba+fz.master0.9/0.05` | `resolver.py` |
| - | CLI 끄는 옵션 | `--no-directory`(기존), `--no-share-class-from-name`(신규) | `__main__.py` |

처리 순서(`neo4j_mapping.md` 2.6-4): 완전 중복 제거 → 끝점 해소 → PER 분리 → 피출자명 share_class → relation_id → 2.5 합산 → 중복이 남으면 오류.

## 2. 테스트

명령(실행 결과 그대로):

```
.venv/Scripts/python -m pytest -q tests/resolve tests/common -m "not neo4j and not live" -p no:cacheprovider
394 passed in 3.28s
```

변경 전 370 passed(common 255 + resolve 115) → 변경 후 394 passed(common 255 + resolve 139).

새 파일 `tests/resolve/test_t20a.py`(24개):
- D-75: 롯데칠성음료 보통주/우선주 → 기본값으로 COMMON·PREFERRED 2관계(45 / 21.14), 표기가 없으면 None, CLI 기본값과 끄는 옵션
- D-76: pool 기본 master(이름표 오타 이름이 FUZZY로 해소되지 않음), FUZZY 결과는 MASTER만, 이름표 EXACT·ALIAS의 candidate_source=DIRECTORY, UNR·PERSON은 None, 동명 순서(형태 → 상장 1개 → UNR 모호), 영문 전용 이름은 이름표로 해소하지 않음, 신규 엔터티에 master ID 0, 리포트 열·출처별 해소율
- D-77: `경포올림픽카운티(주) (주1)`/`㈜(주2)` → 같은 UNR, name_ko 정리명, 합산
- D-78: 두산에너빌리티 박상현(특수관계인 131 / 등기 임원 17,270) → 2명, 카카오 최용석 (주1)/(주2) → 2명, 코오롱글로벌 김종하(같은 표기 2행) → 1명 합산 + `same_person_indistinct`, 두산 박상현 친인척 보통+종류 → 1명 2관계, 보고서가 다르면 분리하지 않음, 끄는 옵션
- D-79: 파라다이스호텔부산 69.52/100 → 100(이상치 `share_ratio_over_cap_max`), 북팔 93.92/71.43 → 93.92, 합≤100이면 여전히 합, 강윤근 완전 중복 → 1회(shares 1,432,668, `source_row_count` 없음). 끄면 기존 합산
- names: 각주 꼬리표에 종류·상태 표기 제외, `솔루스첨단소재(우1,2)(주6)(주7)` → PREFERRED·꼬리표 `(주6)(주7)`
- SC-03: 층화(모집단 DIRECTORY 0.33 → 표본 0.33, 열·meta 기록), 작은 표본 반올림

기존 테스트 중 새 기본값 때문에 고친 것(의도된 변경):
- `test_resolver.py`: FUZZY 가드 테스트 4개는 이름표 후보를 쓰므로 `FuzzyParams(pool="all")`을 명시, 버전 접두는 `RESOLVER_VERSION`으로
- `test_relations.py`: `test_fuzzy_confidence`는 pool all을 명시. hyslr "같아도 합" 테스트는 두 행이 완전 중복이 되지 않게 shares를 다르게 했다. 상한 테스트는 hyslr(cap)로 옮겼다(otr는 이제 max). share_class 옵션 테스트는 기본 켬 기준으로 바꿨다

## 3. T-16 표본 시험 실행 (변경 전후 비교)

- 입력: `data/normalized/raw_relations_sample/`(`--recursive`, E_extra 포함, RawRelation 7,884행), master `data/normalized/entities/dart_master.jsonl`, corpCode ZIP 캐시
- 출력: 스크래치 폴더(정식 산출물 아님, 정식 실데이터 해소는 T-30)
- 실행 4종: **before** = 7fbbc60 코드·기본값(share_class 끔, pool all) / **before+T30** = 7fbbc60 코드 + `--share-class-from-name --fuzzy-pool master` / **after** = T-20a 기본값 / **after --no-directory** = SC-03 참고 수치

### 3.1 관계·중복

| 항목 | before | before+T30 | after | after --no-directory |
|---|---:|---:|---:|---:|
| 출력 Relation | 7,763 | 7,808 | 7,810 | 7,815 |
| **합산 후 relation_id 중복** | **0** | **0** | **0** | **0** |
| 합산 그룹 / 합친 원천 행 (= 합산 전 중복 relation_id 그룹) | 111 / 231 | 74 / 149 | 68 / 136 | 63 / 126 |
| 지분율 이상치 | 10 (cap) | 1 (cap) | 1 (max) | 1 |
| 완전 중복으로 버린 행 | - | - | 5 | 5 |
| PER 그룹 split / same / indistinct | - | - | 2 / 65 / 36 | 2 / 65 / 36 |
| 자기 루프 | 1 | 1 | 1 | 1 |
| 신규 UNR / PER / 이름표 엔터티 | 2,082 / 1,070 / 1,095 | 2,085 / 1,070 / 1,094 | 2,085 / 1,074 / 1,094 | 3,190 / 1,074 / 0 |

- `--dup-rule error`(합산 없음) 실행은 첫 파일(ownership_2022)에서 중복 relation_id 36개·72행으로 멈췄다(종료 코드 2, 의도된 진단 동작).
- after의 UNR id 집합은 before+T30과 **완전히 같다**(한쪽에만 있는 것 0/0). `clean_name` 변경이 ID에 영향을 주지 않았다.
- 이상치 1건(after): 제출회사 00123772 → 01642335, `[14.2, 95.0]`. 변경 전에는 100으로 잘렸고 이제 95.0이다(spec 14.5의 "바른인천가좌PFV (3종)14.2/(4종)95"와 같은 유형).
- 분리 2그룹: 두산에너빌리티 박상현(특수관계인 / 등기임원), 카카오 최용석(특수관계인 (주1)/(주2)). architect 판정과 같다.
- PER +4 = 분리 2그룹 × 1명씩 늘어남. 이 밖의 변화(+2 관계 등)는 완전 중복 5행 제거, 분리, share_class 분리가 함께 만든 결과다.

### 3.2 해소율 (끝점 가중, 분모 = PERSON 제외)

| 범위 | 실행 | EXACT | ALIAS | FUZZY | UNR | 해소율 | MASTER | DIRECTORY |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 타법인출자 피출자(dst) | before | 2,439 | 108 | 3 | 3,283 | 43.72% | 8.38% | 35.33% |
| | before+T30 | 2,439 | 108 | 0 | 3,286 | 43.67% | 8.38% | 35.28% |
| | **after** | 2,437 | 108 | 0 | 3,286 | **43.65%** | 8.35% | 35.29% |
| | after --no-directory | 425 | 74 | 0 | 5,332 | 8.56% | 8.56% | - |
| 최대주주 주주(src, 법인) | before / after | 218 | 28 | 0 | 85 | 74.32% | 28.10% | 46.22% |
| | after --no-directory | 71 | 22 | 0 | 238 | 28.10% | 28.10% | - |
| 원문명 전체(CORP_CODE 제외) | before | 2,657 | 136 | 3 | 3,368 | 45.36% | 9.44% | 35.92% |
| | **after** | 2,655 | 136 | 0 | 3,371 | **45.29%** | 9.41% | 35.88% |
| | after --no-directory | 496 | 96 | 0 | 5,570 | 9.61% | 9.61% | - |

- pool을 master로 바꿔 이름표 FUZZY 3건이 UNR로 돌아갔다(-0.05%p). 이름표 오답 위험을 줄이는 대신 받아들인 손실이다(D-76).
- after 분모가 2 줄어든 것(5,833 → 5,831)은 완전 중복 행 제거 때문이다(SYTS 2행 등).
- SC-03 주 수치(이름표 포함)는 피출자 43.65%, 참고 수치(master만)는 8.56%다. 이 값은 T-16 표본 기준이고 정식 값은 T-30에서 낸다.

### 3.3 SC-03 시험 시트 (스크래치)

`python -m kgraph.resolve.sc03 make`로 after 리포트에서 만들었다. 모집단 4,157(타법인출자 dst)의 출처는 미해소 2,394 / MASTER 337 / DIRECTORY 1,426이고, 표본 200건은 115 / 16 / 69다. DIRECTORY 비율은 모집단 0.343, 표본 0.345로 차이 0.2%p다(기준 ±5%p).

## 4. 인터페이스·스키마 변경 요청

- 스키마 변경 요청: 없음.
- 인터페이스(추가만, 모두 기본값 있음, 02_features v0.2.3과 일치):
  - `Resolution.candidate_source`
  - `resolve_relations(..., share_class_from_name=True, drop_exact_duplicates=True, split_persons=True)`
  - `MergeRule.over_cap_by_endpoint`·`default_over_cap`
  - `ResolveLog.exact_duplicate_rows`·`person_groups`(ResolveLog 행 키에 entity_id 추가 — 같은 원문명이 분리되면 리포트에 2행)
  - `CleanName.footnotes`·`footnote_tag`
  - 새 리포트 파일 `resolve_exact_duplicates.csv`·`resolve_person_groups.csv`
  - SC-03 시트 열 3개(`candidate_source`, `population_directory_ratio`, `sheet_directory_ratio`)
- **F-03(T-18a 담당)에 선택 요청**: D-79의 "API 응답 모든 필드가 같은 행"을 정확히 판정하려면 RawRelation에 원천 행 다이제스트(예: `props` 밖의 필드 또는 별도 키)가 필요하다. 지금은 RawRelation 전체가 같은지로 판정한다(5장 한계 1). 필요하다고 판단되면 pm·architect가 결정한다.

## 5. 알려진 한계

1. **완전 중복 판정 범위**: RawRelation에는 API 응답 필드 일부만 실린다(기초 주식수·증감·비고 없음). 그래서 이 필드들만 다른 행도 중복으로 처리된다. T-18 전체 산출물(D-80 반영 전)로 RawRelation이 완전히 같은 행을 세어 보면 FY2025 4행·FY2022 6행이다(architect의 API 전체 필드 기준은 0·1). 강윤근을 빼면 전부 지분율·주식수·장부가가 0 또는 None인 행(대신증권 노머스 등 0/0/0, SYTS·신한은행 None, 두산 친인척 0주 OTHER)이라, 합산하든 1회만 세든 값은 같고 `source_row_count`만 다르다. 값이 있는 행은 강윤근 1행뿐이라 architect 수치와 일치한다.
2. **표본의 `same_person_indistinct` 36그룹**: 대부분 두산 FY2022·FY2025(각 15)와 01524093(5)의 OTHER/OTHER 2행이다. T-16 표본은 D-80 전처리(stock_knd ditto → 앞 행 값) 이전 산출물이라, 원래 보통/우선이어야 할 두 번째 행이 OTHER로 들어가 같은 종류 합산 대상처럼 보인 것이다. 대부분 0주라 수치 영향은 작다. T-18a 재생성 산출물로 T-30을 돌리면 architect 수치(FY2025 1·FY2022 5)에 가까워질 것으로 예상하며 T-30에서 확인한다.
3. 분리된 PER id는 연도마다 달라질 수 있다(다음 해에 1행만 나오면 기본 이름키). 매핑 2.6-3에서 수용한 한계다.
4. D-76 조건 6(이름표가 현재 이름 기준이라 생기는 오매칭)은 코드로 해결할 수 없다. T-30·T-32 검수에서 DIRECTORY 출처를 따로 집계해 확인한다.
5. 해소율 수치는 T-16 표본 기준이다. 정식 수치는 T-30(T-18a 재생성 산출물)에서 낸다.

## 6. 변경·생성 파일

- 수정: `src/kgraph/resolve/names.py`, `src/kgraph/resolve/resolver.py`, `src/kgraph/resolve/relations.py`, `src/kgraph/resolve/report.py`, `src/kgraph/resolve/sc03.py`, `src/kgraph/resolve/__main__.py`, `tests/resolve/test_resolver.py`, `tests/resolve/test_relations.py`, `docs/tasks.md`(T-20a 행만)
- 생성: `tests/resolve/test_t20a.py`, `docs/reports/t20a_report.md`
- `config/alias_overrides.csv`: 변경 없음
- 스크래치(정식 산출물 아님): `C:/Users/jihoo/AppData/Local/Temp/claude/557d02bda0ad5bb7/a6509e4d-8b4a-48fe-bdc4-7847f9cd5c82/scratchpad/{before,before_t30flags,after,after_nodir,after_err,sc03}/`, 비교 스크립트 `.../scratchpad/compare.py`, 결과 `.../scratchpad/compare.txt`
