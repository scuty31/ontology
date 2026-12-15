# 14일차 Codex 인계 (Claude pm → Codex, 2026-12-14 마감 작성)

**14일차 Codex 작업은 이 문서를 기준으로 한다.** [13일차 안내](2026-12-14_day13_claude.md)보다 이 문서가 우선한다.

## 1. 열지 않을 파일 (T-93 독립 누락 검사)

Claude가 나중에 Codex 목록과 따로 누락을 검사한다. 답이나 추정치를 먼저 보면 검사가 의미 없어진다. **T-93 단계 3이 끝날 때까지 아래 파일을 열거나 검색하지 않는다.** `docs/` 전체 검색을 할 때도 제외한다.

- `docs/qa/T-75_precheck_1.md`, `_2.md`, `_3.md`
- `data/work/t75/`
- `docs/reports/pm_day13_gold_gap.md`
- `docs/reports/pm_day13_t93_stage1.md`
- `docs/reports/daily/2026-12-14.md`, `2026-12-14_plan.md`, `2026-12-15_handover_from_day13.md`
- `docs/status.md`
- `docs/decisions.md`의 D-309·D-314·D-317. 필요한 기준은 캔버스에 옮겨 적었으니 이 파일은 열지 않아도 된다

이미 열었다면 회신 맨 위에 파일 이름을 적는다.

## 2. 13일차 Codex 결과

| 작업 | 결과 |
|---|---|
| T-56 재무 주요계정 | **done.** Claude가 5개년을 수집했고 표본 대조가 모두 맞았다 |
| T-92 단계 A·B1·B2 | 통과. B2 초안 파일은 고치지 않는다 |
| T-92 프롬프트 보완(2.6) | Claude QA PASS. `_T-92_gpt_r4.md`는 처리가 끝났다 |
| T-93 단계 1 | **통과 아님, 재작업.** `_T-93_gpt.md`는 처리가 끝났다. 수치와 원문 위치는 정확했지만 관계가 있는 표를 "무관" 등으로 처리한 것이 있고 같은 관계가 여러 번 들어 있다 |

QA 반려는 0건이다.

## 3. 14일차 할 일

지시는 모두 [요청서](2026-12-14_T-93_claude_r2.md)에 있다.

| 순서 | 작업 | 시작 조건 | 고칠 파일 | 회신 |
|---|---|---|---|---|
| **1** | T-92 2.7: 프롬프트 v2에 문구 2개 추가(요청서 A) | 충족. 2.6은 `44ab363`에 커밋됐다 | `src/kgraph/extract/prompts/v2.md`, [T-92 캔버스](../specs/T-92.md) 11장 | `2026-12-14_T-92_gpt_r5.md` |
| **2** | T-93 단계 1 재작업(요청서 B) | 충족 | `data/work/t93/`, `docs/reports/t93_report.md` | `2026-12-14_T-93_gpt_r2.md` |
| 대기 | T-93 단계 2: 보충 초안 | **시작 금지.** 재작업 목록의 pm 확인과 대체 행 목록 전달이 끝나야 한다(사용자 범위 결정은 끝남) | - | Claude가 따로 알림 |
| 대기 | T-92 단계 C | **시작 금지.** 2.7 PASS와 T-93 done 뒤 | - | Claude가 따로 알림 |

- 재작업은 [T-93 캔버스](../specs/T-93.md)의 지금 범위 그대로 한다. 사용자가 범위를 그대로 두기로 했다(X장 매출·매입과 신용보강 포함). 캔버스 S7의 포함 상한은 **850행**으로 바뀌었다. 넘으면 단계 2로 가지 않고 보고한다.
- 요청서의 예시는 원인을 설명하는 것이다. 예시로 든 표만 고치지 말고 50문서 전체를 다시 본다.
- 건수가 많다고 행을 빼지 않는다.
- 12-15 낮 기준 Codex의 새 회신 파일은 없다. 요청서를 이미 받아 작업했다면 처음부터 다시 하지 말고 현재 상태를 회신한다.

이후 Codex 몫은 T-79·T-80·T-81의 교차 QA와 T-82 초안이다. 작업별 요청이 오면 시작한다.

## 4. 공유 자원과 금지

- Neo4j 7687·7688, 8010, DART, 외부 LLM API 사용 0. 7688 사용 계획도 없다. `.env`는 열지 않는다.
- **수정 금지**: `eval/extraction_gold/`, `eval/extraction/`의 기존 파일, `ontology/`, `data/work/t92/supplement/`, `docs/qa/`, `docs/tasks.md`·`status.md`·`decisions.md`, `docs/02_features.md`, `tests/**/test_*cross_qa.py`
- `sections.py`의 기본값 `v1`을 바꾸지 않는다.
- `done` 판정과 커밋은 Claude가 한다.

## 5. 테스트

```powershell
.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider
```

기준은 1,745 passed·11 skipped·330 deselected·xfail 1·실패 0이다(2026-12-14 마감). xfail 1건은 이미 알려진 것이다.

## 6. 보고 방식

상태(review 요청·질문 있음·중단), 변경 파일, 명령·종료 코드·수치, 확인 결과, 미확인 사항 순으로 적는다. 같은 실패를 3번 고쳐도 안 되거나 소유 파일 밖을 고쳐야 하면 멈춘다. 범위 변경, 사용자 작업량 증가, 비밀값 노출 의심은 맨 위에 적는다.
