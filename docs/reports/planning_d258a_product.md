# 기획 변경 보고 — D-258 (a) SUPPLIES_TO `product` 추가

- 작성: planner, 2026-12-10 (10일차)
- 근거: `docs/decisions.md` D-258 ① (pm 권고 (a)/(b)), 사용자 답 2026-12-10 "추가해줘" → **(a) 추가**
- 범위: 기획 문서만. 코드·스키마(`ontology/`)·`docs/tasks.md`·`docs/decisions.md`·status·`docs/specs/`·`docs/qa/`·`eval/`·`tests/`·`src/` 수정 없음 (T-73 QA 동시 진행 중)

## 1. 변경 파일·버전

| 파일 | 변경 |
|---|---|
| `docs/02_features.md` | **v0.2.13 → v0.2.14** (머리 버전 줄, 변경 이력 v0.2.14 4행, F-15·F-16·F-29·3장) |
| `docs/reports/planning_d258a_product.md` | 이 보고서 (새 파일) |

`docs/decisions.md`는 이번 지시로 수정 금지 대상이라 손대지 않았다. D-258 (a) 결정 기록 append는 pm/오케스트레이터 몫이다(아래 5장).

## 2. 바뀐 문구 요약

### F-15 LLM 관계 추출기
- 출력 스키마 예시 JSON에 `"product": null` 1줄 (`ratio_pct` 다음).
- 규칙 1줄 [v0.2.14]: `product` = SUPPLIES_TO **거래 품목 원문 문자열**. 없으면 `null` 또는 키 생략(같은 뜻). 원문 그대로이며 요약·번역·코드화·재작성은 하지 않는다. 빈 문자열은 `null`과 같다(금지할지 변환할지는 T-76 후속 캔버스에서 정함). 다른 유형은 `null`이다. 필수 필드나 TP 판정 조건이 아니며, F-16 [CR-13] "`product` 원문"의 입력이다.
- AC 1줄: 도구 스키마·검증 모델(`_RelationFields`)에 선택 필드로 넣는다. `product`가 있는 응답도, 없는 응답도 통과해야 한다(모의, 실호출 0). 프롬프트 규칙을 포함한다. **값 존재율은 이 AC와 M2 DoD의 측정 대상이 아니라고 명시했다.**

### F-16 추출 후처리 [CR-13]
- "`product` 원문" 뒤에 문구를 정리했다. 입력은 F-15 `product`이고, SUPPLIES_TO일 때만 `props.product`에 그대로(정규화 없음) 저장한다. 값이 없으면 키를 만들지 않고, 다른 유형의 값은 버린다. 이는 T-77 구현(`postprocess.py` `CandidateFields.product`, SUPPLIES_TO 분기)과 같으므로 **F-16 코드·AC 변경은 없다**.

### F-29 추출 정답셋·평가
- 규칙 1줄 [v0.2.14]: 정답 형식에 선택 키 `product`를 둔다. T-73 JSONL에는 선택 키 1개, T-74 초안은 SUPPLIES_TO 행에 원문 품목이 있으면 채운다. T-75 검수 CSV에는 `product` 칸 1개를 둔다(값 칸, 잠금 아님). 다른 유형은 null이다. **TP 판정에 쓰지 않으며 SC-07·08 정의도 바뀌지 않는다.** 필드별 일치율에 넣을지는 [제안]으로 T-78 캔버스에 넘긴다.
- AC 1줄: 형식 검증과 CSV 내보내기/가져오기가 `product`를 다룬다(값 있음·null·생략 모두 통과, 왕복 후 값 보존). **채움 정도는 완료 조건이 아니다.**

### 3장 미결정 사항
- **U-12**: 프롬프트 변경 시 `prompts/v1.md`를 그 자리에서 고칠지, `prompt_version`을 올릴지. 제안: 실호출 0이면 v1을 그대로 고쳐도 된다. T-79 첫 실호출 뒤에 바꾸면 반드시 버전을 올린다. 결정 주체는 pm(T-76 후속 캔버스).
- **U-13**: 정답셋에서 SUPPLIES_TO가 아닌 행에 `product` 값이 있으면 오류인지 경고인지(제안: 경고). T-78 필드별 일치율에 `product`를 포함할지(제안: 포함하고 공백 정규화 후 완전 일치로 비교, 보고만). 결정 주체는 pm.

### 바꾸지 않은 것
- 0.4 공통 모델: `SUPPLIES_TO props.product: str | None — 품목 원문`(v0.2.9 CR-13)이 이미 있어 그대로 둔다.
- M2 DoD, SC-07·08·09 임계값·정의, F-29 매칭 규칙, F-16 병합 키(`product`는 병합 키에 넣지 않음, spec 16.12 "범위 밖" 유지).
- `docs/01_prd.md`, `docs/03_milestones.md`는 변경하지 않았다.

## 3. pm에게 넘길 후속 작업 목록

| # | 작업 (제안 ID는 pm이 부여) | 기능 | 내용 | 선행·시점 | 규모·자원 |
|---|---|---|---|---|---|
| 1 | **T-76 후속** (도구 스키마·프롬프트) | F-15 | `extract/llm.py` `_RelationFields`·도구 JSON 스키마에 `product: str \| None` 선택 필드 추가(required 아님). 빈 문자열 처리 규칙. 프롬프트에 품목 규칙 1줄. 모의 응답 테스트(있음/없음/다른 유형). U-12 프롬프트 버전 결정 | T-73 QA·done 판정 뒤 착수 권장(T-73 R2가 `_RelationFields`를 상속하므로, T-73 QA 중에 바꾸면 QA 기준이 흔들림). **T-74 초안 전 완료** | 소규모, Anthropic 0회 |
| 2 | **T-73 후속** (정답 형식 선택 키 1개) | F-29 | `GoldRelation`은 R2에 따라 `_RelationFields`를 상속하므로 1번이 들어가면 필드가 자동으로 따라온다. 캔버스 G3 "16개" → 17개. 2.3 검수 CSV 열 순서에 `product` 추가(제안: `ratio_pct` 다음). R6 관용 파싱(빈 문자열 → null)과 U-13 비 SUPPLIES_TO 처리. 테스트·픽스처(있음/null/생략, CSV 왕복) | **T-73 done 뒤**(현재 review, 지금 수정 금지). 1번과 같은 날 또는 직후. T-74 초안 전 | 소규모, 자원 없음 |
| 3 | **T-74 정답 초안 칸** | F-29 | T-74 캔버스·GPT 요청 글에 "SUPPLIES_TO 행은 원문 품목을 `product`에 원문 그대로, 없으면 null" 지시를 넣는다. 검수 안내서(`REVIEW_GUIDE.md`)에 `product` 칸 설명 1줄 | 1·2번 뒤 T-74 착수 전(T-74는 아직 todo, 캔버스 보충만) | 문서 보충 |
| 4 | **T-75 검수 칸** (사용자) | F-29 | 검수 CSV에 `product` 칸 1개가 생긴다. SUPPLIES_TO 행만 확인하면 된다. **사용자 검수 작업량이 조금 늘어난다**(D-258에서 예고됨). 6~12시간 추정 범위 안으로 보이나, T-74 캔버스 때 사용자에게 확인 | T-74 done 뒤 | 사용자 작업 |
| 5 | (선택) **T-78 캔버스 보충** | F-29 | U-13 후단: 필드별 일치율에 `product`를 넣을지 결정. TP 판정·SC 게이트에는 넣지 않는다 | T-78 착수 전 | 결정만 |

순서 제안: T-73 QA → T-73 done → (1 T-76 후속 + 2 T-73 후속, 같은 담당이면 한 묶음) → 3 T-74 캔버스 보충 → T-74 → T-75. D-258에 적힌 대로 T-74 초안 작성 전에 끝내야 하고, 늦어도 T-79 실측 전에는 끝나야 한다.

영향 없음 확인:
- **T-77(F-16)**: `CandidateFields.product`가 이미 입력을 받는다. 1번이 `_RelationFields`에 같은 이름·타입을 추가해도 하위 클래스 재선언과 충돌하지 않을 것으로 보인다. 다만 T-76 후속 QA 때 `tests/extract` 전체 재실행으로 확인할 것.
- **F-09·온톨로지 매핑**: `product` STRING이 이미 매핑되어 있다(`neo4j_mapping.md` 110행).

## 4. 온톨로지(`ontology/`) 변경 필요 여부

**필요 없다.** 이미 다음이 모두 있다.
- `ontology/kgraph.ttl` `kg:product`(DatatypeProperty, FunctionalProperty, "거래 품목")
- `ontology/shapes.ttl` 377행 `sh:path kg:product ; sh:maxCount 1 ; sh:datatype xsd:string`
- `ontology/neo4j_mapping.md` 110행 `product` → `kg:product`, STRING, SUPPLIES_TO
- `ontology/examples_m2.ttl` 228·236행 예시, CQ-12(`.cypher`·`.rq`·`.expected.json`) 반환 열 `product`
- `docs/04_ontology_spec.md` CR-13(680행)

이번 갭은 스키마가 아니라 F-15 추출기 출력 명세에만 있었다. ontology-architect에게 보낼 요청은 없다. 참고로, `product`를 SUPPLIES_TO 병합 키에 넣는 문제(spec 712행 "범위 밖")는 이번 결정과 별개다. T-79 오류 사례에서 다시 본다는 기존 방침을 그대로 따른다.

## 5. pm 확인 사항·리스크

1. **결정 기록**: D-258 (a) 사용자 결정(2026-12-10 "추가해줘")은 아직 `docs/decisions.md`에 append되지 않았다. 이번 지시에서 decisions 수정이 금지되어 pm이 기록해야 한다.
2. **T-73 QA와의 경합**: T-73 R2가 `_RelationFields`를 상속하므로, T-73 QA가 끝나기 전에 1번(T-76 후속)이 커밋되면 T-73 테스트(필드 16개 가정 등)가 깨질 수 있다. 1번은 T-73 done 판정 뒤에 착수해야 한다.
3. **T-74 임계 경로**: 1·2번이 끝나야 T-74 초안을 시작할 수 있어 T-74 착수가 소규모 작업 1묶음만큼 늦어진다.
4. **사용자 작업량 소폭 증가(T-75)**: CSV 칸 1개, SUPPLIES_TO 행만 해당된다. CLAUDE.md 규칙상 사용자 작업량 증가는 보고 대상이지만 D-258에서 이미 예고했고 사용자가 (a)를 선택했다. T-74 캔버스 때 일정 확인만 하면 된다.
5. **M2 DoD 확장 안 함**: 품목 값 존재율은 게이트가 아니다. 필요하면 T-79·T-80 보고서에 SUPPLIES_TO 중 `product` 채움 비율을 **관찰 수치로만** 적는 것을 제안한다(판정 아님, pm 판단).
