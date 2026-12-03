# T-43 보고서 (F-03 R-1 + D-108 지표, 캐시 재정규화 + F-08 재해소)

작성: programmer, 2026-12-03. 캔버스 `docs/specs/T-43.md`(11장 착수 전 검수 기입 완료). 커밋 없음.

## 1. 코드 변경
- `src/kgraph/ingest/dart/ownership.py`
  - `_ratio`: 0~100 밖이면 `None` 반환, `anomalies.ratio_out_of_range` 건수 유지, `OwnershipTally.ratio_out_of_range_rows`에 {corp_code, rcept_no, api(endpoint), name_raw(inv_prm 또는 nm), raw_value} 추가. 관계 행은 그대로 냄(shares·book_value 유지). 두 API 호출부에 문맥 전달.
  - `has_actual_investee_row()` 신설: inv_prm strip 값이 자리표시 집합(`scripts/t34_sc02_gap.py` PLACEHOLDER와 같은 집합)이 아니고 공백 제거 값이 "합계"가 아닌 행이 1개 이상.
  - meta에 `inv_actual` 저장, `build_report`가 `corps_with_actual_investment_rows`·`ratio_out_of_range_rows` 출력. `corps_with_investment_rows`는 이름·값 유지, 코드 주석·md에 의미 명시. md 리포트에 두 지표와 "범위 밖 지분율 원문 행" 절 추가.
- 테스트 `tests/ingest/test_ownership_t43.py`(새, 22건): 경계 0·100 통과, 100.01·-1·562500.35 -> None + 목록 1행(투자·최대주주 양쪽), tally 직렬화·merge, "-"만/"합계"만/"합 계"만/" 합계 "/이름+합계/빈 목록/자리표시 각 케이스, build_report 지표.
- 0.4 모델(RawRelation 필드) 변경 없음.

## 2. 테스트
- `.venv/Scripts/python -m pytest -q tests/ingest tests/common -m "not neo4j and not live" -p no:cacheprovider` -> 486 passed, 1 deselected.
- `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` -> 739 passed, 249 deselected.

## 3. 재정규화(DART 0)
명령(캔버스 AC 3 그대로, `--from-cache`):
- `python -m kgraph.ingest.dart.ownership --year 2025 --markets KOSPI,KOSDAQ,KONEX --from-cache --out-dir data/work/t43/raw_relations` -> targets=2770 data=2710 013=60 errors=0 pending=0 (3분 2초)
- `python -m kgraph.ingest.dart.ownership --year 2022 --from-cache --out-dir data/work/t43/raw_relations` -> targets=4023 data=2732 013=1291 errors=0 pending=0 (4분 23초)
- DART 사용량 `data/cache/dart_usage.json`: 전 `{"date": "2026-12-02", "count": 11941}` / 후 동일(호출 0).

| 지표 | FY2022 | FY2025 | 기대 |
|---|---:|---:|---|
| corps_with_actual_investment_rows | 2,275 | 2,318 | 2,275 / 2,318 일치 |
| corps_with_investment_rows(불변) | - | 2,710 | 2,710 불변 |
| 행 수 | 50,447 | 48,857 | 50,447 / 48,857 일치 |

## 4. 차이 확인 (AC 4) — 전문 `data/work/t43/diff_raw.txt`
옛 = `data/normalized/raw_relations/`, 새 = `data/work/t43/raw_relations/`(행 순서 비교).
- FY2022: 행 2개 다름, 필드 `/props/share_ratio`만(562,500.35 -> None, 12,792,631.44 -> None; corp 00149293 rcept 20230315001124).
- FY2025: 행 3개 다름, `share_ratio`만(997.0, 200.0, 204.0 -> None; corp 00309831, 00366438, 00539274).
- 합계 5행 = 기대(t35 항목 5). 다른 필드 0.
- report.json 차이: 새 필드 `corps_with_actual_investment_rows`, `ratio_out_of_range_rows`(2행/3행) 2개 + `output`(옛 값이 작업 임시경로라 경로 문자열만 다름, 값 의미 변화 아님). 그 밖 값 동일(anomalies 포함).

## 5. F-08 재해소 (AC 5) — 전문 `data/work/t43/diff_resolve.txt`
- 명령: `python -m kgraph.resolve --in data/work/t43/raw_relations --out data/work/t43/normalized` -> relations=98,912 (50,243 / 48,669), 해소기 버전 불변(resolve_summary meta 동일, diff는 input 경로 2줄 + generated_at뿐).
- relation_id 집합 `data/normalized/relations/`와 동일(2022·2025 모두 True, 유일).
- 다른 행 5개, 필드 `share_ratio`만: rel:f817b6d51400bba8, rel:888e853fccaf2358 (FY2022); rel:b64ec1d869439f3c, rel:8e83adebc3d1c35d, rel:b5a180cbf0907ca3 (FY2025).
- 동일한 산출물(md5 일치): resolve_exact_duplicates/merged/person_groups/report/self_loops.csv, entities/dart_directory.jsonl, entities/unresolved.jsonl, evidence/ownership_{2022,2025}.jsonl. `resolve_summary.md`는 generated_at 1줄만 다름. -> SC-03 시트(v022) 영향 0. (dart_master.jsonl은 resolve 산출물이 아니라 F-02 산출물이라 교체 대상 아님.)

## 6. T-44 교체 대상 파일과 md5 (data/normalized/ 아래 경로 <- data/work/t43/ 아래 같은 경로)
| 파일 | 옛 md5 | 새 md5 |
|---|---|---|
| raw_relations/ownership_2022.jsonl | 9cb36f38218fcb66641f64c9b5ff6237 | 7e083d357b00574178d8e42f8ca7060e |
| raw_relations/ownership_2022.report.json | 4b7d4b56e61c94e43134a963729645b3 | a46194225b44a4237d51039d1c1a79fb |
| raw_relations/ownership_2025.jsonl | aa79a71803f6b458b8933f2de708b643 | 52c6fef2e5041cc8e285cf534eaa5035 |
| raw_relations/ownership_2025.report.json | 128dd33bb96f299416d1c4f13cd2b066 | ff80e44398d0a9eaddd66617882d0ecf |
| relations/ownership_2022.jsonl | 0a852f5018d18bd45b3d33815e564b9c | c9bba9b019a67a2a62ef14ae23bf0cd4 |
| relations/ownership_2025.jsonl | c3f40675793b4cf1794d3b777fbf7a11 | 55f708d41e46ef0a2e0de2be6b5812c7 |
- `raw_relations/ownership_{2022,2025}.report.md`도 새 지표·절이 있어 함께 교체 권장(`.parts`는 불필요, 작업 폴더에만 있음). `data/normalized/`는 건드리지 않음.

## 7. 한계·메모
- `ratio_out_of_range_rows`는 meta 경유라 `--from-cache` 재생성 후에만 리포트에 나타남(캐시 재생성 필수는 이미 수행).
- 기존 `corps_with_investment_rows`는 013 회사(최대주주 013이면 출자 호출 생략) 때문에 캐시 기준 분모와 동일 정의를 따름; 새 지표는 2,318/2,275로 D-106 분모와 일치.
