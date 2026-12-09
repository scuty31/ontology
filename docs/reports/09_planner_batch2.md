# 09. planner — 기획 문서 보충 묶음 2 보고 (2026-12-09)

- 요청: 오케스트레이터, 기획 문서 보충 묶음(2026-12-09) 5개 항목
- 근거: `docs/decisions.md` D-248·D-250·D-251·D-252·D-253·D-254, `docs/reports/arch_relation_id_merge_key.md`, `docs/specs/T-83.md`·`T-71.md`(개정 1)·`T-77.md`·`T-66.md`·`T-74.md`·`T-78.md`(모두 읽기만)
- 원칙: 새 결정 없음. 결정·캔버스 문구 그대로 반영. 옛 문구는 취소선, 바뀐 곳마다 "(D-xxx 반영, 2026-12-09)" 표시. 범위·기존 AC 의미 불변(AC는 결정이 지정한 시험만 추가).
- 수정 파일: `docs/02_features.md`만(v0.2.11 → **v0.2.12**, 머리말 버전 줄 + 변경 이력 v0.2.12 행 5줄). `decisions.md`·`tasks.md`·`status.md`·`01_prd.md`·`03_milestones.md`·캔버스·`04_ontology_spec.md`·`ontology/*`·`src/*` 건드리지 않음.

## 항목별 변경

| # | 위치 (`docs/02_features.md`) | 변경 전 | 변경 후 |
|---|---|---|---|
| 1-a | 0.4 `Relation.relation_id` 주석 | CR-02 6개 값 공식만 | [v0.2.12, CR-20] 추가: method=LLM 관계는 예외 없이 7번째 해시 입력 `merge_key = ids.llm_merge_key(amount_orig, currency, creditor_name, start_date, end_date)`(모든 칸 비어도 `'["","","","",""]'`), 그 밖(M1 DART_API·FTC·픽스처)은 6개 값 그대로 → ID 불변, 형식 불변, 스키마 v0.2.1 |
| 1-b | F-00 인터페이스 `ids.py` | `make_relation_id(..., primary_evidence_id) -> str` | 시그니처에 `merge_key: str \| None = None`(옛 끝부분 취소선), None/"" = 6개 값 공식, 값 있으면 7번째 부분. 새 함수 `llm_merge_key` 시그니처·정규화 요약(상세 T-83 S3) |
| 1-c | F-00 완료 조건 | — | 1줄 추가: T-83 S5 ①~⑨ + S6(기존 ids·픽스처 테스트 무수정 통과) |
| 1-d | F-16 [CR-14] 중복 합치기 | "`relation_id`는 이 주 근거로 `ids.make_relation_id`" | 취소선 → "relation_id는 이 주 근거와 병합 키로": 그룹 키 = (유형, src, dst, 기준일, `llm_merge_key`(저장값)), `make_relation_id(..., None, 주 근거, merge_key=mk)` |
| 1-e | F-16 완료 조건 | — | 1줄 추가: 채권자만/금액만 다른 두 후보 → 관계 2·충돌 0·ID 다름·검토 대기열 0, monkeypatch 충돌 경로 → 관계 0·충돌 2·대기열 2 (D-254 (3)) |
| 2 | F-05 T-70 규칙 "정정본 선택" | `[꼬리표]*사업보고서` 중 연도별 최신 | 뒤에 추가: `[첨부정정]` 접수 후보 제외(꼬리표 조합 포함), `[기재정정]`·`[첨부추가]`·원본 유지, 후보 0이면 NOT_FOUND(`ATTACH_CORRECTION_ONLY`), 구현은 T-71 `universe_docs.py`에서 거름·`filings.py`/`pick_annual_report` 불변(D-250 (1)), T-71 결과 제외 33·선택 0(D-251) |
| 3-a | F-16 인터페이스 `postprocess` | `policy) -> PostprocessOutput` | `*, filings: Mapping[str, FilingMeta]` 추가(옛 끝부분 취소선), 기준일 = 보고서명 결산월 말일, LLM `basis_date`는 관계 기준일 아님(D-248 (5)) |
| 3-b | F-16 `dropped` 주석 | 사유 예시 3개 | `RELATION_ID_CONFLICT` 추가 표시 |
| 3-c | F-16 `PIPELINE_VERSION` 주석 | "모듈 상수 또는 ExtractPolicy 필드 — 캔버스에서 정함" | 취소선 → 모듈 상수 `f16-0.1.0` = 정책 yaml 값(불일치 시 오류, D-248 (7)), CR-20 뒤에도 유지(D-254 (3)) |
| 3-d | F-16 [CR-12] 신용보강 유형 없음 | [제안 — 캔버스에서] | 취소선 → 확정 폐기 `SCHEMA_ERROR`(검토 대기열 아님, D-248 (6)) |
| 3-e | F-16 [CR-13] U-08 | [제안] 비율 없이 리포트 | [제안] 취소선 → U-08 확정(관계 유지 + 리포트) |
| 3-f | F-16 [CR-13] 아래 새 하위 항목 | — | 범위 밖 비율 처리 순서(결과 단위 검사 → 범위 밖 전처리 → F-15 필드 검증 → (1) 이하), `ratio_ignored`(중복 집계 없음) (D-253 (1)) |
| 3-g | F-16 [CR-14] U-09 | [제안 — 3장 U-09] | 취소선 → U-09 확정(최댓값) |
| 3-h | F-16 [CR-14] 아래 새 하위 항목 | — | `RELATION_ID_CONFLICT` 규칙(D-253 (2)) + D-254 뒤 방어선(기대 0, T-79·T-80 리포트 건수) |
| 3-i | F-16 [CR-16] 앞 새 항목 | — | Q7 (b) 경로 미구현(D-248 (8)): CR-16 집단·MEMBER_OF_GROUP 받기·처리 순서 (6) 보류, 범위 축소 아님, 기존 CR-19·CR-16 문구는 Q7 (b)를 켤 때의 규칙으로 남김 |
| 3-j | 3장 U-08·U-09 행 | 미결 | ID 칸 취소선 + "해소(D-248 반영)" 표시, 질문 본문 유지. 3장 제목에 v0.2.12 |
| 4 | F-29 [v0.2.9] 정답셋 필드 항목 아래 새 항목 | — | 청크 밖 정답(`chunk_id = null` + 이유), 정답도 `postprocess` 정규화·`GOLD_DROPPED` 보류(D-252 (7)), SC-07 = GUARANTEES·SC-08 = SUPPLIES_TO, 재현율 분모(공식/진단), 판정 불가 조건, SC-09 `UNVERIFIABLE` = 실패, CR-20 영향 메모(매칭에 relation_id 안 씀, 정답 쪽 충돌 없음 — D-254 (4)(5)). AC 불변 |
| 5 | F-09 [v0.2.9] ExtractionActivity 항목 | "입력 파일 경로는 M2 적재 캔버스에서 확정(제안 `extraction/activities.jsonl`)" | 취소선 → kind = `extraction_activities`(T-66 R8 파일 찾기 규칙), [제안] 경로 미사용, F-16 출력 폴더 같은 kind(D-248 (2)(9)) |

## 반영하지 않은 것 (질문으로 남김)

1. **F-09 D-248 (1)(3) 나머지**: `compute_valid_to(*, ftc_completeness=None)` 키워드 인자·`load_ftc_completeness`·CLI `--ftc-manifest`, 적재 전 검사 4번째 `extraction_not_found`. D-248이 "F-09 인터페이스에 키워드 인자 추가"라고 적었으나 이번 묶음 지시는 "추출 활동 경로"만이고, 검사 4종은 F-09 AC "적재 전 검사 3개 각각 거부 테스트"의 문구(개수)를 바꾸게 된다 → 다음 묶음에 반영할지 pm 확인.
2. **F-05 규칙과 `pick_annual_report`의 차이**: 기능 규칙은 "`[첨부정정]` 제외"가 되었지만 `pick_annual_report` 자체는 거르지 않는다(D-250 (1)). 다른 호출처(`document.py` T-70 표본 CLI)는 `[첨부정정]`을 고를 수 있다. 앞으로 새 소비자는 T-71 매니페스트/rcept_list만 쓴다(D-251 ①)는 전제로 두는지, 함수 쪽 정합 작업이 필요한지 pm 확인.
3. **F-29 매칭 규칙 본문(D-252 (8))**: TP = 문서·유형·방향·끝점 키 + 같은 통화 ±1%, 결정론 탐욕 1:1. 기존 "매칭 규칙" 줄(문서·통화·1:1 명시 없음)은 이번 지시 목록 밖이라 고치지 않음 — 반영 여부 확인.
4. **F-15 Q7 (b) 설정 문구**: F-16은 Q7 (b)를 켜면 오류가 되었는데 F-15 AC "MEMBER_OF_GROUP은 Q7 (b) 설정이 켜졌을 때만 포함(설정별 스키마 테스트)"는 그대로다. 모순은 아니나(켜는 경로 자체가 보류) F-15에도 보류 표시를 둘지 확인.

## 추가로 반영한 것 (지시 목록 밖이지만 같은 결정 문구)

- 3-c `PIPELINE_VERSION` 위치(D-248 (7)), 3-d 신용보강 유형 없음 확정(D-248 (6) "[제안] 3건 확정"의 세 번째), F-09 쪽 F-16 출력 경로(D-248 (9)) — 모두 기존 문서가 "캔버스에서 정함"·"[제안]"으로 남겨 둔 자리를 결정 문구로 채운 것이라 함께 반영했다. 되돌려야 하면 알려 달라.

## v0.2.13 — D-256 판정 4건 반영 (2026-12-09)

- 근거: `docs/decisions.md` D-256 (1)~(4), D-248 (1)(2)(3)(8), D-251 ①, D-252 (8)(9), `docs/specs/T-66.md` R5·R6·R7·R8(읽기만)
- 수정 파일: `docs/02_features.md`만(v0.2.12 → **v0.2.13**, 머리말 버전 줄 + 변경 이력 v0.2.13 행 4줄). 새 결정 없음, 커밋 안 함.

| # | 위치 (`docs/02_features.md`) | 변경 |
|---|---|---|
| 1-a | F-09 인터페이스 코드 블록 | 옛 `compute_valid_to(self) -> ValidToStats` 줄을 주석 + `~~ ~~`로 표시(코드 블록 안이라 렌더링 취소선 아님), 새 시그니처 `compute_valid_to(self, *, ftc_completeness: Mapping[str, Mapping[str, bool]] \| None = None)`, None이면 FTC 관계 불변. 모듈 함수 `load_ftc_completeness(path: Path) -> dict[str, dict[str, bool]]`(전부 OK·EMPTY면 True). CLI `--ftc-manifest PATH` 주석(없으면 None, 기존 동작 유지) |
| 1-b | F-09 [v0.2.9] 적재 전 검사 항목 | "3개" 취소선 → 4개, "노드 없으면 evidence 미존재와 같이 거부" 취소선 → `extraction_not_found`, 순서 = 기존 검사 다음 `extraction_id_rule` → `extraction_not_found` → `amount_krw_non_krw` → `missing_enhancement_type`(T-66 R5). 기존 3개 의미 불변 |
| 1-c | F-09 [v0.2.9] `compute_valid_to()` M2 규칙 | 완전 수집 판정 전달 경로(`ftc_completeness`·`--ftc-manifest`)와 주 근거 `source_type`별 범위 키 1구절 추가 |
| 1-d | F-09 AC(옛 954행) | "적재 전 검사 3개 각각 거부 테스트(…)" 취소선 → "4개(… · `extraction_not_found`, D-248 (3))" |
| 2 | F-05 T-70 규칙 "정정본 선택" 아래 | 하위 1줄: 적용 범위 = T-71 `universe_docs.py`, `pick_annual_report`·T-70 표본 CLI(`document.py`)는 거르지 않음, 소비자는 매니페스트 OK 행·rcept_list만(D-251 ①), 새 직접 호출 작업은 캔버스에 제외 명시 |
| 3 | F-29 "매칭 규칙" 줄 | 옛 문구 취소선 → 같은 문서 AND rel_type AND 방향 AND 끝점 키(해소 ID, 익명·미해소는 정규화 이름) AND (정답 금액 있으면 같은 통화 ±1%) → TP, 결정론 탐욕 1:1. SC-07·08 임계값·분모 불변 명시 |
| 4 | F-15 AC(도구 스키마 `rel_type` enum) | "Q7 (b) 설정이 켜졌을 때만 포함(설정별 스키마 테스트)" 뒤에 보류 표시(D-248 (8)) — AC 유지 |

- 기존 대기(D-252 (4)(9) F-29 문구) 확인: (4) 청크 밖 정답·(9) SC-07/08 유형·재현율 분모·판정 불가 조건은 v0.2.12 F-29 [D-252 반영] 항목에 이미 들어가 있어 이번에 추가할 것 없음.
- 반영하지 않은 것: F-09 AC에 `--ftc-manifest` 유무·`load_ftc_completeness` 단위 시험 줄은 지시 범위 밖이라 추가하지 않음(T-66 캔버스 U5·U6·N6가 이미 시험 기준).
