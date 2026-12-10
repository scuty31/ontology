# T-85 보고서 — F-29 정답 형식·검수 CSV `product` 칸

## 1. P1~P8 대응
- P1: `GoldRelation(_RelationFields)` 상속 그대로 — `product` 재선언 없음(T1). `VALUE_FIELDS`에 자동 포함.
- P2: `product` 있음·null·생략 JSONL 모두 통과. `write_gold`는 `product`를 항상 쓰고(null 포함) 키 순서는 `ratio_pct` 바로 다음, 2회 쓰기 바이트 동일(T2). 기존 픽스처 3파일 불변.
- P3: `rel_type != SUPPLIES_TO`이고 `product`가 null이 아니면 경고 `PRODUCT_NOT_SUPPLY`. `_validate_records`(V6 옆)에 두어 `validate_gold`·`import_review_csv` 모두 적용. 값은 바꾸지 않음(T3).
- P4: `COLUMNS` 31열, `ratio_pct` 다음 `product`. `LOCKED` 미포함(값 칸). 수식 접두 방지는 `_excel_cell` 기존 규칙(T4).
- P5: 빈칸→null, 앞뒤 공백 제거(기존 `_parse_values`), O 행 수정 시 `EDIT_MARKED_M`, A 행 입력 가능(T5).
- P6: 한글·쉼표·따옴표·줄바꿈 값 왕복 바이트 동일, `utf-8-sig`·cp949 모두 보존, `product` 없는 머리 행은 `CSV_HEADER`(T6).
- P7: 중복 후보 키(signature)에 `product` 미포함 — `product`만 다른 두 행이 DUPLICATE 경고. `_addition_key`는 `VALUE_FIELDS` 기반이라 포함되며 재가져오기 결정론 유지(T7).
- P8: 아래 2장.
- 변경 코드: `eval/extraction/gold_tools.py` 2곳(COLUMNS 1열, 경고 3줄). `test_extraction_gold.py`·`_qa.py`는 수정 없이 통과.

## 2. `product` 칸 설명 (사람용)
`product`는 SUPPLIES_TO 행만 확인합니다. 원문 품목 표기 그대로 적고, 없으면 빈칸으로 둡니다. 다른 유형 행에 쓰면 경고만 나고 평가에 쓰이지 않습니다.

## 3. 새 경고 코드
| 코드 | 심각도 | 조건 |
|---|---|---|
| PRODUCT_NOT_SUPPLY | warning | rel_type이 SUPPLIES_TO가 아닌데 product가 null이 아님(validate·import 공통) |

## 4. 왕복 사례 (픽스처 `tests/fixtures/extraction_gold/gold_product/`)
| gold_id | rel_type | product | 결과 |
|---|---|---|---|
| -001 | SUPPLIES_TO | `2차전지용 양극재, "음극재"\n(비고) =원문` | CSV 왕복 바이트 동일(utf-8-sig·cp949) |
| -002 | SUPPLIES_TO | null | 유지 |
| -003 | SUPPLIES_TO | (키 생략) | null로 읽힘, 쓰기 시 null 키 기록 |
| -004 | GUARANTEES | 무관 품목 | 경고 PRODUCT_NOT_SUPPLY, 값 유지 |

## 5. 테스트 수치
- 새 `tests/eval/test_extraction_gold_product.py`: 9 passed.
- `tests/extract` + `test_extraction_gold.py` + `_qa.py` + 새 파일: 실패 0 (T-84 반영 직후 9건 CSV_VALUE 실패 → `COLUMNS` 반영 후 203 passed, 새 9건은 별도).
- 비DB 전체 `pytest -q -m "not neo4j and not live" -p no:cacheprovider`: **1317 passed, 11 skipped, 280 deselected, 실패 0** (109.6s, T-66 작업 트리 변경 포함 상태).
- `data/raw/llm/`·`data/cache/llm_cost_ledger.jsonl` 없음. `git diff -- ontology config eval/cq_golden eval/sc03 pyproject.toml` 0줄.

## 6. CLI 3개 (픽스처 gold_product를 임시 폴더에 복사해 실행)
- `validate` → PRODUCT_NOT_SUPPLY 경고 1건(-004) JSON, 종료 코드 0
- `export-csv --out r.csv` → `{"relations_exported": 4}`, 종료 코드 0
- `import-csv --csv r.csv --reviewer 검수자 --reviewed-at 2026-12-10` → `row_count: 5`, 오류 0, 경고 PRODUCT_NOT_SUPPLY 1건, `changed_documents: []`, 종료 코드 0
