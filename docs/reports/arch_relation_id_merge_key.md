# 제안서: LLM 관계 ID 공식(CR-02)과 F-16 병합 키(CR-14)의 정합

- 작성: ontology-architect, 2026-12-09 (D-253 후속 검토 요청)
- 상태: **제안 — pm 판정 대기.** 스키마·스펙·코드는 아직 바꾸지 않았다.
- 읽은 것: `docs/decisions.md` D-27~D-29·D-68·D-172·D-253, `docs/04_ontology_spec.md` 8장(CR-02)·13.4·16.2·16.8·16.12(CR-14), `ontology/neo4j_mapping.md` 2.4·4장, `docs/02_features.md` 0.4 F-00 인터페이스·F-15·F-16, `docs/specs/T-77.md` P5·P9·R7(개정 1)·R10, `docs/specs/T-78.md` E1·E5·E7, `docs/claude_gpt/2026-12-09_T-77_claude_r2.md`, `src/kgraph/common/ids.py`, `tests/common/test_fixtures.py`, `ontology/kgraph.ttl`·`shapes.ttl`

## 1. 요약

| 항목 | 내용 |
|---|---|
| 권고 | **안 A: `make_relation_id`에 선택 인자 `merge_key`(병합 키 정규 문자열)를 더한다.** 인자가 없으면 지금과 똑같이 6개 값으로 해시하고, F-16이 만드는 LLM 관계만 7번째 값으로 병합 키를 넣는다. T-77은 병합할 때와 ID를 만들 때 **같은 정규화 함수**를 쓴다 |
| 효과 | 병합 키가 다르면 ID도 다르다. 한 문서 안에서는 구조적으로 충돌할 수 없고, 다른 문서와는 주 근거의 `rcept_no`가 달라 충돌하지 않는다. `RELATION_ID_CONFLICT`는 방어선으로만 남고 기대값은 0건이다 |
| 하위 호환 | M1 HOLDS_SHARES(DART_API)·공정위 MEMBER_OF_GROUP·픽스처의 relation_id는 **바뀌지 않는다**(해시 입력 문자열이 같음). 7687 재적재 없음 |
| 스키마 | TTL 본문·SHACL·예시·CQ 질의는 바뀌지 않는다(ID 형식 `^rel:[0-9a-f]{16}$` 그대로). 버전은 **v0.2.1**(ID 규약 개정), planner 변경 요청 **CR-20** |
| 시한 | 권장: **T-77 review 전**(R7 개정 2로 흡수하면 재작업이 가장 적다). 늦어도 **T-79 실측 전**. 넘으면 안 되는 선: **T-80 유니버스 실행 전** |
| 사용자 확인 | 필요 없다(범위·비용·사용자 작업량 변화 없음). pm 판정 + planner CR 반영으로 충분 |

D-253 전제 정정: **정답(T-78 E1) 쪽에서는 이 충돌이 생길 수 없다**(3.2). 실제 위험은 예측 쪽 재현율이 낮게 측정되는 것이다.

## 2. 문제 정의

### 2.1 두 규칙

- 관계 ID(CR-02, `src/kgraph/common/ids.py` 19행):
  `rel:` + sha1(`rel_type | src_id | dst_id | basis_date | share_class or "" | primary_evidence_id`)[:16]
- F-16 병합 키(CR-14, 매핑 2.4, T-77 R7): 한 `rcept_no` 안에서
  (`rel_type, src_id, dst_id, basis_date, amount_orig, currency, creditor_name, start_date, end_date`)
  주 근거 = 그룹 안 evidence_id 사전순 첫 건

LLM 관계는 `share_class`가 늘 비어 있다. 그래서 ID가 실제로 구분하는 것은 (유형, 끝점, 기준일, 주 근거)뿐이고, 금액·통화·채권자·기간 5개 필드는 ID에 들어가지 않는다.

### 2.2 충돌 조건 (정확히)

같은 ID가 나오려면 서로 다른 병합 그룹 G1·G2가 (유형, src, dst, 기준일)이 같고 **주 근거가 같아야** 한다. LLM 근거 ID는 `make_evidence_id("DART_DOC", rcept_no, None, doc_locator, snippet)`이고 `doc_locator`에 `chunk_id`가 들어간다(T-77 P9). 따라서 충돌 ⇔ **같은 청크에서 같은 발췌문을 근거로 낸 후보 두 개가 금액·채권자·기간만 다르고, 그 공유 근거가 두 그룹 모두에서 사전순 첫 근거인 경우**다.

현실 예: "A사에 대해 KB은행 100억원, 신한은행 50억원 채무보증"처럼 한 문장이나 한 표 셀에 채권자가 여럿 있을 때, LLM이 두 관계에 같은 문장을 근거로 단다. 재현(스크래치 실행, 현재 `ids.py`): 두 후보 모두 `rel:dd1951703c8f180c`.

### 2.3 지금의 임시 처리(D-253)와 그 비용

충돌 그룹은 전부 버리고(`RELATION_ID_CONFLICT`) 검토 대기열로 보낸다. 틀린 금액이 적재되는 것은 막지만, **실제로 있는 보증 관계가 그래프에서 사라진다.** 채권자가 여럿인 보증은 CQ-10(보증 목록)·CQ-17(노출 합계)에 직접 영향을 준다.

## 3. 현재 영향 실태

### 3.1 이미 만들어진 데이터

| 대상 | 상태 | 공식을 바꾸면 |
|---|---|---|
| M1 HOLDS_SHARES(DART_API, 7687 적재) | 6개 값 공식 | 불변(안 A·D는 인자 없이 부르면 같은 문자열) |
| 공정위 MEMBER_OF_GROUP(`ingest/ftc/groups.py` 246행, T-64 산출, T-81 적재 예정) | 6개 값 공식 | 불변 |
| LLM 관계 실데이터 | **없음** — `src/kgraph/extract/postprocess.py` 아직 없음, `data/normalized/relations/`에 `llm_*` 없음, 7687에 LLM 관계 0 | 이행 비용 없음 |
| 픽스처 `tests/fixtures/mini_graph` LLM 10건 | relation_id가 해시가 아닌 고정값(D-49) | 불변. `test_fixtures.py`의 해시 충돌 검사는 6개 값 호출 그대로 통과 |
| `examples.ttl`·`examples_m2.ttl` | 고정 ID(`rel:0508202260000001` 등) | 불변 |

### 3.2 정답(T-78 E1) 쪽은 충돌하지 않는다

T-78 E1은 정답 행마다 합성 청크 `chunk_id = gold_id`를 만든다. `doc_locator`에 `chunk_id`가 들어가므로 정답 행마다 근거 ID가 다르다. 정답 행 두 개가 같은 주 근거를 가질 수 없으니 `RELATION_ID_CONFLICT`가 생길 수 없고, 이 사유로 `GOLD_DROPPED`가 생기지도 않는다(같은 병합 키의 정답 행은 충돌이 아니라 병합된다). 단, T-78 E1 조건(합성 청크 ID = gold_id, gold_id 유일)이 유지된다는 전제다.

### 3.3 실제 위험은 예측 쪽

예측 관계는 실제 청크를 쓰므로 2.2 조건이 그대로 걸린다. 충돌로 버린 예측은 T-78에서 FN이 되어 SC-07(GUARANTEES R ≥ 0.75)·SC-08(SUPPLIES_TO R ≥ 0.70)이 **추출기 성능과 상관없이** 낮게 나온다. D-237 품질 게이트상 미달이면 상위 모델 전환 판단(사용자 승인·비용)으로 이어지므로, 측정 왜곡이 의사결정 왜곡이 된다. T-80 유니버스 실행에서는 같은 이유로 실제 관계가 빠진 채 T-81에 적재된다.

## 4. 선택지 비교

| 안 | 내용 | 충돌 | M1·FTC ID | 데이터 손실 | 작업량 | 판정 |
|---|---|---|---|---|---|---|
| **A** | `make_relation_id`에 선택 인자 `merge_key` 추가. F-16 LLM 관계는 항상 넣고 그 밖에는 안 넣는다(6개 값 공식 유지) | 구조적으로 0 | 불변 | 없음 | ids.py 함수 1개·인자 1개 + 테스트, T-77 R7 두 줄 | **권고** |
| B | 병합 키를 ID 수준(유형·끝점·기준일·주 근거)으로 줄인다 | 0 | 불변 | **있음** — 금액·채권자가 다른 보증을 하나로 합치므로 금액 하나를 고르거나 더해야 한다. 고르면 틀린 금액, 더하면 한도·잔액·통화가 섞인다. 게다가 주 근거는 병합 뒤에 정해지므로 키 정의가 순환한다 | 중간 | 기각 |
| C | 현행 유지 + 충돌 폐기 영구화(D-253 규칙을 정식 규칙으로) | 그룹 전부 폐기 | 불변 | **있음** — 채권자가 여럿인 보증이 통째로 빠진다(CQ-10·17), 예측 재현율 과소 측정(3.3) | 0 | 기각(임시로는 유효) |
| D | 충돌이 났을 때만 판별자를 붙인다 | 0 | 불변 | 없음 | A와 비슷 | 기각 — 관계 ID가 같은 문서의 **다른 관계 유무**에 따라 바뀐다. 재추출에서 형제 관계가 하나 늘거나 줄면 기존 관계 ID가 바뀌어 F-09 MERGE·평가 대조가 흔들린다 |
| E | 주 근거 대신 그룹의 근거 ID 전체를 해시 | 같은 근거 집합이면 여전히 충돌 | 불변(LLM만 적용 시) | 2.2 예(근거 1개 공유)는 못 막음 | 중간 | 기각 |
| F | `share_class` 자리에 판별자를 넣는다 | 0 | 불변 | 없음 | 작음 | 기각 — 칸의 뜻이 바뀐다. T-77 7장 금지 사항과 D-29 취지(공식은 한 함수에서 명시적으로)에 어긋난다 |

안 A가 13.4(U-06)의 "안 B 기각"과 모순되지 않는 이유: 그때 기각한 것은 **원천 행 번호**(공시 표시 순서라 정정본에서 바뀜)였고, M1 스냅샷이 쌍당 1건만 보여 주는 구조였다. 이번 판별자는 관계의 **내용 필드**(금액·통화·채권자·기간)이고, M2 스냅샷(16.8)은 보고서 단위로 같은 쌍의 행을 전부 보여 주도록 이미 설계되어 있다. 내용 해시 원칙(0.3-5)과도 맞는다.

## 5. 권고안 A 상세

### 5.1 F-00 `ids.py` (CR-20)

```python
def make_relation_id(rel_type: str, src_id: str, dst_id: str, basis_date: date,
                     share_class: str | None, primary_evidence_id: str,
                     merge_key: str | None = None) -> str:
    """[v0.2, CR-02] share_class None == "".
    [CR-20] merge_key가 None 또는 ""이면 6개 값 공식 그대로(M1·DART_API·FTC ID 불변).
    값이 있으면 7번째 해시 입력으로 덧붙인다. merge_key는 llm_merge_key()로만 만든다."""

def llm_merge_key(amount_orig, currency: str | None, creditor_name: str | None,
                  start_date: date | None, end_date: date | None) -> str:
    """[CR-20] F-16 CR-14 병합 키 중 ID에 없는 5개 필드의 정규 문자열.
    json.dumps([amount, currency, creditor, start, end], ensure_ascii=False, separators=(",", ":"))"""
```

정규화 규칙(같은 키 ⇔ 같은 문자열이 되도록):

| 필드 | 규칙 |
|---|---|
| `amount_orig` | None → `""`. 그 밖 → `format(Decimal(repr(float(x))).normalize(), "f")`, 0(−0 포함)은 `"0"`. 예: 100 / 100.0 → `"100"`, 1.5e8 → `"150000000"`, 1e20 → `"100000000000000000000"` (스크래치 실행으로 확인) |
| `currency` | 저장값(ISO 대문자) 그대로, None → `""` |
| `creditor_name` | props에 저장되는 값 그대로(추가 정규화 없음), None → `""` |
| `start_date`·`end_date` | ISO `YYYY-MM-DD`, None → `""` |

- JSON 배열로 직렬화하므로 채권자 이름에 `|`·`,`가 있어도 경계가 모호하지 않다. 6개 값 공식의 마지막 값(`ev:` + 16진수)에는 `|`가 없으므로 6개 값 문자열과 7개 값 문자열이 같아질 수 없다.
- 모든 필드가 비어 있어도 `merge_key`는 `["","","","",""]`(빈 문자열이 아님)이다. 그래서 **F-16 LLM 관계는 예외 없이 7개 값 공식**을 쓴다. 금액 유무에 따라 공식이 갈리지 않는다.

### 5.2 F-16 / T-77

- **병합 그룹 키 = (rel_type, src_id, dst_id, basis_date, `llm_merge_key(...)`)**. 그룹을 묶을 때와 ID를 만들 때 같은 함수를 쓰면 "병합 키가 다르면 ID가 다르다"가 코드상 보장된다. float 비교나 Decimal과 float이 섞이는 문제가 그룹핑과 ID 사이에서 어긋나지 않는다.
- `relation_id = make_relation_id(rel_type, src, dst, basis_date, None, 주 근거 ID, merge_key=그 그룹의 llm_merge_key)`.
- `RELATION_ID_CONFLICT` 검사는 **남겨 둔다**(방어선). 기대값 0건이고, 1건 이상이면 버그로 보고 리포트에 남긴다. 검토 대기열 사유 목록에도 그대로 둔다. T-77 테스트 T7 ①②(채권자만 다름, 금액만 다름)의 기대값은 "관계 0·충돌 2"에서 **"관계 2·충돌 0, 두 ID가 다름"**으로 바뀐다. 충돌 경로를 시험하는 테스트는 `make_relation_id`를 같은 값을 돌려주게 바꿔(monkeypatch) 유지한다.
- 정형 API 겹침(F-16 (6))·Q7 (b) 집단은 영향 없다(앞의 것은 정형 관계 ID를 그대로 쓰고, 뒤의 것은 미구현 P7). Q7 (b)를 나중에 켜면 그 관계도 F-16 병합을 거치므로 같은 규칙(7개 값)을 따른다.

### 5.3 하위 호환 확인 방법 (구현 작업 완료 조건 제안)

1. 기존 `tests/common/test_ids.py`·`test_ids_qa.py`가 수정 없이 통과한다(6개 값 공식 고정값 포함).
2. 새 테스트: `merge_key=None`과 `merge_key=""`는 인자를 생략했을 때와 같은 ID. 채권자만 / 금액만 / 통화만 / 기간만 다른 두 키는 서로 다른 ID. `llm_merge_key(100, …)` == `llm_merge_key(100.0, …)`. 채권자 이름에 `|`가 들어 있는 경우.
3. `tests/common/test_fixtures.py`는 그대로 통과한다(6개 값 호출).
4. 7687의 M1 관계 ID 표본을 다시 계산했을 때 같은 값이 나온다(선택 — 1번으로 충분).

## 6. 영향 작업

| 작업 | 영향 | 조치 |
|---|---|---|
| **F-00 `ids.py`**(새 소작업) | 함수 1개·선택 인자 1개 추가 + 테스트 | pm이 작은 캔버스로 배정(Claude programmer 권장). T-77은 `ids.py` 수정 금지(7장)이라 T-77 안에서 하면 안 된다. 인터페이스가 덧붙이기만 하므로 T-77은 위 시그니처로 미리 코딩할 수 있다 |
| **T-77**(GPT, doing) | R7 개정 2: 그룹 키를 `llm_merge_key`로, ID에 `merge_key` 전달, 충돌 테스트 기대값 변경(5.2). `PIPELINE_VERSION`: 산출물이 아직 없으므로 T-77 review 전에 반영하면 `f16-0.1.0` 유지, review 뒤에 반영하면 `f16-0.1.1`로 올린다 | pm 캔버스 개정 2 + GPT 회신 |
| T-66(F-09 적재기, GPT doing) | 없음 — relation_id는 불투명 문자열이고 중복 ID 거부 검사는 그대로. 픽스처 LLM 10건은 고정 ID | 없음 |
| T-78(평가) | 매칭은 유형·해소 ID·금액으로 하고 relation_id로 하지 않는다(E5). E5 정렬 키(정답·예측 relation_id) 값만 바뀌고 결정론은 유지된다. 픽스처 기대 파일에 relation_id를 직접 적었다면 T-77 반영 뒤 다시 생성한다. ⑨ `GOLD_DROPPED` 시나리오는 다른 사유(예: `NO_EVIDENCE_MATCH`)로 만들어야 한다 — ID 충돌로는 정답이 버려지지 않는다(3.2) | 캔버스 비고 1줄 |
| T-73·T-74 | 없음 | 없음 |
| T-79 | 안 A 반영 전에 실측하면 예측 재현율이 낮게 나올 수 있다(3.3) | 반영 후 실측. 리포트에 `RELATION_ID_CONFLICT` 건수(기대 0)를 넣는다 |
| T-80 | 유니버스 산출 relation_id가 T-81에서 7687에 처음 들어간다 | **반드시 반영 후 실행** |
| T-54(7687 HOLDS_SHARES 재적재) | 없음(6개 값 공식 불변) | 없음 |
| T-81(7687 M2 적재) | LLM 관계 첫 적재이므로 재적재 비용이 없다. T-80 전에 반영되면 영향 없음. T-81 뒤에 공식을 바꾸면 LLM 관계 전체를 삭제하고 다시 적재해야 한다 | 시한 준수 |
| F-10(SHACL)·CQ-10~17 | 없음(ID 형식 패턴 그대로) | 없음 |

## 7. 버전 표기 (승인 시 architect가 반영)

- **스키마 v0.2.1** (`docs/04_ontology_spec.md` 12장, 새 16.15절 "LLM 관계 ID 판별자"). `kgraph.ttl`은 `owl:versionInfo`·`versionIRI`만 0.2.1로 올리고 `owl:priorVersion` 0.2.0을 둔다. `kg:relationId` 정의 문구에 "LLM 관계는 병합 키 포함(CR-20)"을 1줄 추가하고, 클래스·속성·SHACL·예시·CQ 본문은 바꾸지 않는다. `validate.py` 재실행(기대 101/101).
- `ontology/neo4j_mapping.md` 2.4 마지막 줄(중복 합치기)에 ID 규칙 1줄 추가.
- **CR-20**(planner, `docs/02_features.md`): 0.4 `Relation.relation_id` 주석과 F-00 인터페이스(`make_relation_id` 선택 인자, `llm_merge_key`), F-16 [CR-14] 중복 합치기 문장("`relation_id`는 이 주 근거와 병합 키로"), F-00·F-16 완료 조건(5.3 테스트). 영향 기능: F-00, F-16, F-29(T-78 비고).
- `decisions.md`: pm 판정 시 append(예: "D-2xx LLM 관계 ID에 병합 키 판별자 추가, M1·FTC ID 불변").

## 8. 결정 시한

1. **권장: T-77 review 전.** R7 개정 2로 흡수하면 테스트·`PIPELINE_VERSION` 재작업이 없다. `ids.py` 소작업은 작다(반나절 미만).
2. **늦어도 T-79 실측 전.** 그 전에 결정하지 않으면 SC-07·08 측정이 아래로 치우칠 수 있다(3.3).
3. **넘으면 안 되는 선: T-80 실행 전.** 그 뒤에 바꾸면 Batch 재후처리와 T-81 LLM 관계 재적재가 필요하다.

D-253과 `docs/status.md` 278행의 조건("T-74 정답 정규화에서 `RELATION_ID_CONFLICT` > 0이면 T-79 전 필수")은 3.2 때문에 발동하지 않는다. 그래서 시한의 근거를 **예측 쪽**으로 바꾸기를 제안한다.

## 9. 범위 밖 메모 (이번 결정과 별개)

- SUPPLIES_TO 병합 키에는 `product`·비율이 없다. 같은 청크·같은 발췌문에서 품목·비율만 다른 후보는 한 관계로 합쳐지고, P5대로 주 근거 후보의 값을 쓴다. ID 충돌은 아니고 병합 규칙의 정밀도 문제다. 판단 근거가 생기는 시점(T-79 오류 사례)에 다시 본다. 지금은 바꾸지 않는다(과설계 금지).

## 10. pm 판정 요청 항목

1. 안 A 채택 여부(기각하면 안 C를 정식 규칙으로 하고, 리포트에 충돌 건수 공개를 의무화).
2. `ids.py` 소작업 배정(담당·캔버스)과 T-77 개정 2 시점.
3. 승인되면 architect가 v0.2.1 반영(7장), planner가 CR-20 반영.
