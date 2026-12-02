# T-18 F-03 전체 실데이터 수집 결과 (2026-12-02)

- 산출물: `data/normalized/raw_relations/ownership_{2025,2022}.jsonl` (+ `.report.json`, `.report.md`, `.parts/`)
- 매핑: `config/share_class_map.yaml`, `holder_role_map.yaml` = T-17 확정본 (`provisional: false`). 이 작업에서 yaml은 수정하지 않았다.
- 이 마무리 세션: DART 재호출 0건. 캐시 `.parts`의 meta로 리포트만 재생성했다(재개 기능, 모든 회사가 data/013 상태라 건너뜀, 호출하면 예외를 던지는 클라이언트로 실행해 호출 수 0 확인). 최종 jsonl md5는 재생성 전후 동일. `data/cache/dart_usage.json` = `{"date": "2026-12-02", "count": 11941}`로 전후 동일(한도 19,000).

## 1. SC-02 근거 수치

| 연도 | 대상 | 데이터 반환 | 013 | 오류 | 미처리 | RawRelation | 보고서 수 |
|---|---:|---:|---:|---:|---:|---:|---:|
| FY2025 (Y/K/N) | 2,770 | 2,710 | 60 | 0 | 0 | 48,865 | 5,077 |
| FY2022 (전체) | 4,023 | 2,732 | 1,291 | 0 | 0 | 50,447 | 5,052 |

- 데이터 반환 비율: FY2025 97.8%, FY2022 67.9% (FY2022는 E=UNKNOWN 비상장 포함 분모라 013이 많다).
- 건너뛴 행: FY2025 total_row 8,245 / empty_name 550, FY2022 total_row 8,319 / empty_name 702. 이상치 ratio_out_of_range: 3 / 2.
- U-06(같은 보고서 내 같은 피출자 다중 행): FY2025 50보고서·추가 52행, FY2022 61보고서·추가 63행.

## 2. 실행 리포트 3항목 구현 여부

모두 `ownership.py`에 구현돼 있고 `report.json`·`report.md`에 들어 있다(인계 문서의 "키 없음"은 사실과 다름).

| 항목 | report.json 키 | 구현 | 테스트 |
|---|---|---|---|
| 매핑 미적용 값 | `unmapped_stock_knd`, `unmapped_relate` (+빈도표 `matched`) | `OwnershipTally.unmapped`, `build_report` | `test_frequency_and_unmapped` |
| 최대주주 0명 | `reports_without_largest`, `largest_count_distribution` | `report_facts`, `build_report` | `test_report_lists_largest_and_out_of_window` |
| 기한 밖 접수 | `out_of_window_count/_corps/_reports`, `reports_total` | `report_facts`(기준일 다음 날 ~ +120일 밖) | 같은 테스트 |

## 3. 최대주주 0명 보고서 (부록 B 보강 대상)

| 연도 | 보고서당 LARGEST 인원 분포 | 0명 보고서 |
|---|---|---:|
| FY2025 | 1명 2,566 / 2명 32 / 5명 1 / 0명 138 | 138건 (137사) |
| FY2022 | 1명 2,556 / 2명 49 / 3명 1 / 5명 1 / 0명 152 | 152건 (150사) |

0명 보고서 목록은 `report.json`의 `reports_without_largest`. 최대주주 표기가 holder_role_map에 없는 relate 값(아래)이 원인 후보이므로 architect 검토 대상.

## 4. 기한 밖 접수 (U-04/T-35 근거)

| 연도 | 기한 밖 보고서 | 회사 수 | 전체 보고서 |
|---|---:|---:|---:|
| FY2025 | 532 | 277 | 5,077 |
| FY2022 | 684 | 376 | 5,052 |

기준일 다음 날 ~ +120일 밖(약 10~13%). 정정보고서로 추정되나 구분 필드가 없어 미확정.

## 5. 매핑 미적용 값 (명시 매핑에 없어 기본값 적용된 원문)

### stock_knd (FY2025 20종 / 92행, FY2022 9종 / 116행)
- FY2025: `"`, `-`, `//`, `0`, `2,593,000`, `23,160`, `5,040`, `8,260`, `〃`, `등기이사`, `미등기이사`, `보퉁주`, `상환전환주`, `의결권이 있는 주식`, `의결권이있는 주식`, `전환주`, `종류주`, `증권예탁증권(DR)`, `최대주주`, `특수관계인`
- FY2022: `"`, `-`, `〃`, `의결권有`, `의결권이 있는 주식`, `의결권이있는 주식`, `전환주`, `종류주`, `증권예탁증권(DR)`
- 적용 값은 OTHER(리포트의 `mapped` 열). 눈에 띄는 것: `의결권이 있는 주식`/`의결권이있는 주식`/`의결권有`는 COMMON 후보(기존 `의결권 있는 주식`은 COMMON 매핑됨, FY2022 48행이 OTHER로 떨어짐), `보퉁주`는 오타 COMMON 후보, `전환주`·`종류주`·`상환전환주`는 OTHER 유지 가능. `"`/`〃`/`-`/숫자/`등기이사` 등은 열 어긋남·ditto 표기(데이터 품질).

### relate (FY2025 856종 / 3,427행, FY2022 799종 / 3,454행)
- 전량은 각 `report.json`의 `unmapped_relate`, 건수는 `relate` 빈도표(`matched=false`). 유형: 회사명이 붙은 합성 표기(`(주)OO 최대주주의 특수관계인`), 촌수 표기(`4촌혈족`, `2촌인척`), `2대주주`, `(전)대표이사`, `CFO`, `前 최대주주 본인`, ditto/숫자 오염(`"`, `〃`, `0`, `//`).
- 전체 relate 행 대비 미적용 비중이 작지 않으므로 holder_role_map 보강 여부는 architect 판단 요청(아래).

## 6. T-16 유래 ownership.py 변경 3건 테스트 커버리지

(1)·(2)·(3)은 커밋 b28f860에 이미 포함. 이번 미커밋 diff는 리포트 3항목(`report_facts`, `build_report` 확장, `--markets` 옵션)이다.

| 변경 | 테스트 |
|---|---|
| 최대주주현황 013이면 타법인출자 호출 생략 | `test_skips_investment_call_when_major_shareholder_013` |
| kind_hint 마커 보강(`guess_kind_hint`) | `test_kind_hint_t16_samples`, `test_roles_classes_and_kind_hint` |
| '-' 값 결측 처리 | `test_acquisition_purpose_dash_is_none`, `test_placeholder_dash_row_skipped` |

`--markets` 필터(`_listed_corp_codes`)는 전용 단위 테스트가 없다(실행은 CLI로 수행됨). 알려진 한계.

## 7. 테스트
`.venv/Scripts/python -m pytest -q tests/ingest tests/common -p no:cacheprovider` -> 393 passed, 1 deselected (Neo4j 테스트는 실행하지 않음).

## 8. architect 요청 (yaml 변경은 하지 않음)
1. share_class_map: `의결권이 있는 주식`, `의결권이있는 주식`, `의결권有`, `보퉁주`를 COMMON으로 추가 검토.
2. holder_role_map: 5장의 relate 패턴(회사명 접두 합성 표기, `최대주주` 포함 표기) 보강 검토 - 최대주주 0명 보고서 138/152건과의 관련 확인.

## 재생성 (T-18a, 2026-12-02): D-80 전처리 반영, DART 호출 0

`python -m kgraph.ingest.dart.ownership --year {2025 --markets KOSPI,KOSDAQ,KONEX | 2022} --from-cache`로 원응답 캐시(`data/raw/dart`)만 읽어 산출물·리포트를 재생성했다. `data/cache/dart_usage.json` 전후 모두 `{"date": "2026-12-02", "count": 11941}`. 결과: FY2025 RawRelation 48,865 -> 48,857(column_shift 8행 제외), FY2022 50,447 -> 50,447. LARGEST 0명 138 -> 2, 152 -> 4. 상세는 `docs/reports/t18a_report.md`.
