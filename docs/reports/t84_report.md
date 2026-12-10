# T-84 보고서 — F-15 선택 필드 `product`

## 1. R1~R6 대응
- R1: `src/kgraph/extract/llm.py` `_RelationFields`에 `product: str | None = None`을 `ratio_pct` 다음에 추가. `extra="forbid"`·`strict=True` 유지. 도구 스키마 `required`에 없음(T1).
- R2: `field_validator("product", mode="before")` — 빈 문자열·공백만 → None, 그 밖은 원문 그대로(공백 포함 보존), 숫자 등은 strict 오류(T2).
- R3: 검증 모델은 rel_type과 무관하게 통과, `MEMBER_OF_GROUP` 허용 설정 포함(T3).
- R4: `prompts/v1.md` 그 자리 1줄 추가(파일명·prompt_version 유지, 기존 9줄 불변, 총 10줄)(T4).
- R5: 모의 응답 6종(T5), 필드 이름·순서(T6). R6: postprocess 연동 1건(T7), `tests/extract` 실패 0.
- 필드 수 메모: 캔버스의 "16개→17개"는 `rel_type`을 포함한 수. `_RelationFields` 자체는 15개 → 16개(`rel_type`은 `_tool_model`이 따로 추가). 기존 15개 이름·순서 불변.

## 2. 도구 스키마 변경 (ExtractedRelation)
- properties: `ratio_pct` 다음에 `product`(anyOf string/null, default null) 추가.
- required: 기존 목록 그대로, `product` 없음.

## 3. 프롬프트 추가 줄 (enhancement 규칙 뒤, 마지막 chunk_id 줄 앞)
SUPPLIES_TO의 거래 품목은 원문 표기 그대로 product에 넣는다(요약·번역·분류 금지, 한 칸에 여러 품목이면 그 칸 그대로). 품목이 없으면 null, SUPPLIES_TO가 아닌 유형은 null.

## 4. R5 ② 실제 동작
`product` 키가 없는 SUPPLIES_TO 응답은 통과하며 결과 `relations[0]`에 `"product": None` 키가 **들어 있다**(`model_dump`가 기본값을 포함). 재시도 0.

## 5. 테스트
- `tests/extract/test_llm_product.py` 새 테스트 7개 함수(파라미터 포함 8건). `tests/extract` 전체 통과, 실호출·원장·`data/raw/llm` 0.
- T-84만 반영한 중간 상태에서 `tests/eval/test_extraction_gold*.py` 9건이 `CSV_VALUE`('product')로 실패 — 예상된 상태, T-85에서 해소.
- 합친 비DB 전체 수치는 `t85_report.md`.
