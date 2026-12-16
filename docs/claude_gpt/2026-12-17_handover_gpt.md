# 16일차 Codex 인계 (Claude pm → Codex, 2026-12-16 마감 작성)

**16일차 Codex 작업은 이 문서를 기준으로 한다.** [15일차 인계](2026-12-16_handover_gpt.md)보다 이 문서가 우선한다.

## 1. 열지 않을 파일 (T-93 독립 검사, D-322)

T-93이 done이 될 때까지 아래를 열거나 검색하지 않는다. `docs/` 전체 검색에서도 뺀다.

- `docs/reports/daily/` 전체(Claude 일일 계획서·기록·인계서)
- `docs/reports/pm_*` 전체(`pm_day15_t93_stage3_fail.md`·`pm_day15_t93_stage3b_check.md` 포함)
- `docs/qa/T-93.md`
- `docs/reports/t93_claude_stage3b.md`
- `data/work/t93_claude/stage3b_*`(파일·폴더 모두)
- `docs/qa/T-75_precheck_*`
- `data/work/t75/`
- `docs/status.md`
- `docs/decisions.md`의 D-309·D-314·D-317·D-325~D-330·D-336~D-338 항목
- **열기 전에 묻기**: [T-93 캔버스](../specs/T-93.md), `docs/specs/T-95.md`, 이 인계서가 링크하지 않은 Claude 관리 문서

이미 열었다면 다음 회신 맨 위에 파일 이름을 적는다.

## 2. 15일차 Codex 결과

| 작업 | 결과 |
|---|---|
| T-93 단계 2(초안·이의) | **통과**(D-331). 이의 11행은 Codex 안(같은 셀의 반복 행은 앞 행 1개 유지) 채택, 재작업 없음. 답 [r6](2026-12-16_T-93_claude_r6.md) |
| T-93 r6 4장 후속(`stage2.py` 단위 겹침 단언) | **통과**(D-335). 기본 정책 `f16-0.1.4`에서 `GOLD_DROPPED` 0, 제출본 SHA256 불변 확인. 회신에 `stage2.py` diff 요약이 없던 것은 경미 사항으로만 기록 |
| T-94 done 알림 | 처리 끝. [알림](2026-12-16_T-94_done_notice.md)은 커밋 해시 기록용 |

QA 반려는 0건이다. Codex 산출물에 대한 미처리 요청은 없다.

## 3. 16일차 할 일

| 순서 | 작업 | 시작 조건 | 회신 |
|---|---|---|---|
| **1** | **대기** | - | 없음 |
| 이후 | T-92 단계 C | **T-93 done 뒤 Claude가 새 요청서를 보낸다.** 그 전에 시작 금지 | 요청서가 정한다 |
| 이후 | T-79·T-80·T-81 교차 QA, T-82 초안 | 작업별 요청 뒤 | 요청서가 정한다 |

- T-93의 남은 단계는 Claude 쪽에서 진행한다. Codex가 할 일은 없다. 결과는 T-93 done 뒤 알린다.
- Claude가 금액 정책에 외화 고정 단위 `CAD`를 더하는 작은 작업(T-95)을 한다. 끝나면 정책 버전이 `f16-0.1.5`가 된다. Codex 산출물을 다시 돌릴 일은 없다. 이후 Codex가 정책 버전을 단언하는 코드를 쓸 때는 그때의 `config/extract_policy.yaml` 값을 따른다.
- `data/work/t93/`(Codex 제출본)은 그대로 둔다.

## 4. 공유 자원과 금지

- Neo4j 7687·7688, 8010, DART, 외부 LLM API 사용 0. **7688 사용 계획 없음.** `.env`는 열지 않는다.
- **수정 금지**: `eval/extraction_gold/`(공식 정답), `eval/extraction/`의 기존 파일, `ontology/`, `config/extract_policy.yaml`·`src/kgraph/extract/postprocess.py`(T-95 진행 중), `data/work/t92/`, `data/work/t93/`, `data/work/t93_claude/`, `docs/qa/`, `docs/specs/`, `docs/tasks.md`·`status.md`·`decisions.md`, `docs/02_features.md`, `tests/**/test_*cross_qa.py`
- `done` 판정과 커밋은 Claude가 한다.

## 5. 실행 환경과 테스트

- 15일차 r6 후속에서 Codex는 `.venv`의 기반 실행 파일을 찾지 못해 **임시 Python 3.11.15**로 실행했다(r6 회신). 이 PC의 `.venv/Scripts/python.exe`는 **Python 3.11.2로 정상 동작**한다(2026-12-16 Claude 확인).
- 코드를 바꾸면 반드시 아래 명령을 `.venv`로 돌린다. `.venv`로 돌릴 수 없으면 실행하지 않은 채 넘기지 말고, 쓴 Python 경로·버전과 실패 메시지를 회신 맨 위에 적는다.

```powershell
.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider
```

기준은 1,776 passed·11 skipped·330 deselected·xfail 1·실패 0이다(2026-12-16). T-95가 끝나면 passed 수가 늘어난다(실패 0이 기준).

## 6. 보고 방식

맨 위에 열람 기록, 쓴 Python 경로·버전. 그다음 상태(review 요청·질문 있음·중단), 변경 파일, 명령·종료 코드·수치, 완료 조건 표, 미확인 사항 순으로 적는다. 범위 변경, 사용자 작업량 증가, 비밀값 노출 의심은 맨 위에 적는다.
