# T-73 구현 보고 — F-29 정답셋 검수 도구

## 1. 구현

문서별 목록과 관계를 Pydantic으로 읽고 검증한다. 관계 필드의 타입과 범위는 추출기의 `_RelationFields`를 상속한다. 문서 키와 접수번호를 분리하고, O·M·A만 평가용 정답으로 읽는다. 원문 검증은 접수번호 목록에 있는 문서만 열어 선택된 청크 또는 섹션의 정규화 텍스트에서 근거를 확인한다.

Excel 검수 CSV를 내보내고, 가져오기 시 원본 키를 대조한 뒤 결정·검수자·일자를 기록한다. 파일을 쓰기 전에 CSV와 결과 모델을 검증하므로 오류가 있으면 가져오기 보고만 생성한다. 동일 CSV를 다시 적용해도 정답셋 파일 바이트가 같다.

## 2. 검수 열 안내

| 열 | 사용 방법 |
|---|---|
| `row_type`, `doc_key`, `gold_id` | 행 구분과 연결 키. 기존 행은 그대로 둔다. 추가 관계에는 `REL`, 기존 문서의 `doc_key`, 빈 `gold_id`를 사용한다. |
| `decision` | O 맞음, M 수정, X 틀림, A 추가. 빈칸은 기존 검수 상태를 유지한다. O 행의 편집은 M으로 기록된다. |
| `doc_done` | 해당 DOC 행에 Y를 쓰고 관계 행을 전부 판정하면 문서가 REVIEWED로 기록된다. 관계가 없는 문서도 Y로 완료할 수 있다. |
| `rcept_no`, `corp_code`, `corp_name`, `stratum`, `fiscal_year` | 문서 식별 및 표시용 잠금 열. A 행의 접수번호와 회사 코드는 문서 키로 채울 수 있다. |
| `chunk_id`, `section_id`, `section_title` | 기존 관계의 잠금 열. A 행의 섹션 ID는 필수이고 청크 ID는 선택이다. DOC 행의 제목 칸에는 공시 제목이 표시된다. |
| `rel_type`~`evidence_text` | 관계 유형, 주체, 상대, 금액·비율·기간, 근거. 근거는 원문에 있는 구절을 사용한다. |
| `review_note` | 관계 검수 메모. |

Excel은 **CSV UTF-8(쉼표로 분리)** 형식으로 저장하는 것이 권장된다. 일반 CSV로 저장한 CP949 파일도 가져올 수 있다. 첫 행의 열 이름을 그대로 둔다. 접수번호·회사 코드·섹션·청크는 내보낼 때 Excel 문자열 형태로 제공된다. 다른 텍스트의 수식 구문은 문자로 표시되도록 보호한다.

## 3. 검증 코드

| 검증 | 오류 또는 경고 |
|---|---|
| V1·V2 문법·모델·키 | `JSON_ERROR`, `MODEL_ERROR`, `KEY_FORMAT` |
| V3·V4 키 연계·ID | `DOCUMENT_MISMATCH`, `DUPLICATE_GOLD_ID` |
| V5 문서·파일 대응 | `READ_ERROR`, `ORPHAN_RELATIONS`, `DUPLICATE_DOC`, `UNEXPECTED_FILE` |
| V6·V7 관계 정합·검수 | `MODEL_ERROR`, `UNREVIEWED` |
| V8 중복 후보 | `DUPLICATE` 경고 |
| V9 원문·선택 목록 | `SOURCE_OPTIONS`, `SOURCE_ERROR`, `RECEIPT_NOT_ALLOWED`, `EVIDENCE_NOT_FOUND` |
| Excel 가져오기 | `KEY_RESTORED`, `ENCODING_CP949`, `EDIT_MARKED_M` 경고 또는 `LOCKED_FIELD_CHANGED`, `CSV_HEADER`, `CSV_READ_ERROR`, `CSV_ROW`, `CSV_VALUE`, `REVIEW_METADATA` 오류 |

## 4. Excel 변형 재현

| 입력 | 결과 |
|---|---|
| 회사 코드 `00123456` → `123456` | 원본 복구, KEY_RESTORED |
| 접수번호 `20260331000001` → `2.02603E+13` | 원본 복구, KEY_RESTORED |
| 금액 `2.5E3`, 날짜 `2023/3/31`, 비율 `15%` | 2500, 2023-03-31, 15 |
| CP949 저장 | 정상 판독, ENCODING_CP949 |
| 다른 회사 코드 입력 | LOCKED_FIELD_CHANGED, 정답셋 파일 변경 0 |

## 5. 검증

착수 비DB 기준선 1,179 passed·11 skipped·274 deselected·실패 0. T-73·T-66 최종 비DB 전체 1,210 passed·11 skipped·280 deselected·실패 0. 집중 실행은 T-73 17건, T-66 단위 14건, 비밀값 검사 56건 합계 87건이 통과했다. 별도 실 Excel 설치에서의 저장 동작은 수동 검수 단계에 남겨 두었다.

가상 정답셋 복사본에 `python -m eval.extraction.gold_tools` CLI 세 명령을 실행했다.

```text
validate    exit=0  {"issues":[]}
export-csv  exit=0  {"relations_exported": 1}
import-csv  exit=0  {"issues":[],"row_count":2,"decisions":{},"changed_documents":[]}
```
