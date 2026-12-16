# 16일차 Claude 인계 — 15일차(2026-12-16) 마감 기준

이 문서만 읽고 시작할 수 있다. 세부는 링크를 따른다. **Codex에는 이 문서를 주지 않는다**(D-322).

## 먼저 읽을 것
1. 이 문서
2. [T-93 캔버스](../../specs/T-93.md) 2.2c·2.3c·2.5(Q5 = 3R)·11장 3R 칸
3. [pm 3b 확인](../pm_day15_t93_stage3b_check.md) 4장(결정 5건)·5장(3R 관찰)·6장(3R 착수 조건)
4. [T-95 캔버스](../../specs/T-95.md)
5. [15일차 기록](2026-12-16.md)

## 한눈에
- M2 **41/49 done(84%)**. doing 3(T-75·T-92·T-93), review 0, todo 5(T-79·T-80·T-81·T-82·T-95), blocked 0.
- 주 경로: **T-93(3R → 단계 4 → done)** → T-92 단계 C(Codex) → T-75 done → T-79 → T-80 → T-81 → T-82. T-95는 곁가지이고 3R과 병렬이다.
- T-93 수치(3b 사본): 768행, 포함(대체 제외) 742, 대체 26, AMBIG 18, 단계 4 질문 11개·약 33분. 모두 상한(850·60·25개·45분) 안.
- 반려 횟수: T-93 작업 전체 **4회**(단계 1 pm 3 + 단계 3 QA 1). **3R FAIL이면 반려 5 → 재작업 없이 범위 축소를 사용자에게 묻는다**(D-337).
- T-79 누적 지연 약 6.5~7일[추정].

## 작업 상태

| 구분 | 작업 | 상태 | 다음 행동 |
|---|---|---|---|
| doing | **T-93** 빠진 관계 보충 | **3R 진행 중**(새 qa-tester, 15일차 저녁 백그라운드 호출, 결과 없음) | 아래 "3R 처리" |
| todo 바로 가능 | **T-95** CAD 단위 | 캔버스 확정(D-339) | Claude programmer(sonnet) → 새 qa-tester → pm done. 3R과 병렬 |
| doing | T-92 섹션 규칙 v2 | 단계 C 대기 | 남은 시작 조건은 T-93 done. 단계 C는 Codex, `stage3b_supplement/`(pm 확인본)를 가져온다(D-337 (6)) |
| doing | T-75 정답셋 검수 | 770건 반영, 문서 50개 DRAFT | T-92 단계 C에서 보충분을 합친 뒤 done |
| todo 대기 | T-79 실측 | 캔버스 초안 | T-75·T-92·T-93 done과 비용 승인 뒤 |
| todo 대기 | T-80·T-81·T-82 | - | 순서대로 |
| blocked | 없음 | - | - |

## 3R 처리 — 내일 첫 일
- **3R 진행 중** — 결과가 `docs/qa/T-93.md` "단계 3R" 절에 생기면 내일 첫 일로 판정을 확인한다. 없으면 새 qa-tester로 3R을 다시 시작한다(시드 새로, 오늘 호출과 다른 새 호출).
- 3R 입력 고정값(착수 때 다시 계산해 같아야 함, 캔버스 11장): `cat data/work/t93_claude/stage3b_supplement/*.jsonl | sha256sum` = `a8d97026…f826` 등 5개. 마감 시점 사본 SHA256은 이 값과 같다(pm 확인).
- 다시 시작할 때: 담당은 1b·단계 3·3b·pm 3b 확인·오늘 3R에 참여하지 않은 새 호출이다. 오케스트레이터가 캔버스 11장 3R 칸의 기입 줄을 새 호출 일자로 고친다. 시드는 판정서에만 적는다. 판단 절차 `.claude/skills/qa-verdict/SKILL.md`.
- 판정 뒤:
  - **PASS** → pm 확인(`done-verdict` 전 단계) → 사용자에게 단계 4 질문 11개(1b Q1~Q4 + 3b Q5~Q11, 약 33분) → 답 반영 → pm done 판정. done 판정 때 기본 정책으로 3b 사본 탈락 0을 다시 확인한다(T-95 done이면 `f16-0.1.5`, 아니면 CAD 검증 전용 보완, D-339).
  - **FAIL** → 반려 5, `blocked`. 재작업 없이 범위 축소 선택지를 사용자에게 올린다(D-337 (1)).
- 3R 관찰 9개(캔버스 11장, pm 3b 확인 5장)는 재작업 사유가 아니다. ⑦ CAD는 T-95가 먼저 끝나면 `f16-0.1.5` 기본 정책으로 확인한다.

## 미커밋과 커밋 계획
- `7476482`(D-338)는 **미푸시**. 마감 커밋과 함께 푸시는 사용자 확인.
- 마감 묶음(오케스트레이터 한 커밋): `docs/decisions.md`(D-339), `docs/tasks.md`(T-95 행·T-93 비고), `docs/specs/T-95.md`, `docs/status.md`, `docs/reports/daily/2026-12-16.md`, 이 인계, `docs/claude_gpt/2026-12-17_handover_gpt.md`.
- **`docs/specs/T-93.md`**(11장 3R 칸 오케스트레이터 기입 1줄)는 마감 묶음에 넣지 않고 **3R 결과(`docs/qa/T-93.md`)와 함께 커밋**한다.
- T-95는 done 뒤 따로 커밋(`commit-keycheck`).

## GPT 대기 작업
- Codex는 **대기**다. T-93 단계 2 이후 Codex 몫이 없다. T-93 단계 3R·4 동안 열람 제한 유지(아래 "알아 둘 사실").
- T-93 done 뒤 Codex: T-92 단계 C(pm이 요청서를 새로 쓴다). 그 뒤 T-79·T-80·T-81 교차 QA, T-82 초안.
- [Codex 인계](../../claude_gpt/2026-12-17_handover_gpt.md).

## 사용자 작업
- `7476482`와 마감 커밋 푸시 확인.
- 단계 4 질문 11개(약 33분) — **3R PASS 뒤**.
- 나중: T-79 Anthropic 실호출 비용 승인(지금 승인 금액 0).

## 내일 순서
1. `git status`, 열린 사용 알림, `docs/qa/T-93.md` 3R 절 유무 확인.
2. 3R 결과 있음 → pm 판정 확인 / 없음 → 새 qa-tester 3R 재시작(시드 새로).
3. **병렬**: T-95 programmer(sonnet, 캔버스 11장 먼저) → 새 qa-tester(`docs/qa/T-95.md`) → pm done → 커밋. 3R과 소유 파일이 겹치지 않는다. 단 T-95는 `data/work/t93_claude/`를 읽기만 하고 `build.py`를 돌리지 않는다(3R 입력 고정).
4. T-95 done 뒤 pm: T-79·T-92·T-93 캔버스 3장 버전 표기 `f16-0.1.5`.
5. 3R PASS → 단계 4 질문(사용자) → T-93 done → T-92 단계 C 요청서(Codex).

## Neo4j·외부 자원
- 7687·7688·8010 오늘 사용 0, 열린 사용 알림 없음. 7687 노드·관계 수는 미확인.
- 16일차 계획에도 Neo4j·DART·Anthropic 사용은 없다(T-93·T-95는 파일·로컬 테스트). 쓰게 되면 사용 알림을 먼저 연다.

## 알아 둘 사실
- **비DB 명령**: `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 기준선 **1,776 passed·11 skipped·330 deselected·xfail 1·실패 0**(15일차 pm, D-333). 그 뒤 `src/`·`tests/`·`config/` 변경 없음(`git log 388785f..HEAD -- src tests config` 출력 없음). 집중 회귀(T-94 캔버스 10장 + `test_postprocess_t94_qa.py`) 253 passed.
- `.venv` Python 3.11.2(정상). Codex는 r6 후속을 임시 Python 3.11.15로 돌렸다.
- **금액 정책**: `f16-0.1.4`(고정 단위 26종), `config/extract_policy.yaml` md5 `05ac4e0c…248a3`, 커밋 `388785f`. T-95 뒤 `f16-0.1.5`.
- **T-93 데이터**: 3b 사본 `data/work/t93_claude/stage3b_supplement/` SHA256 `a8d97026…f826`, overrides `a1d44e24…7a74`, table `4ab0c6a4…6e24`, sentence `add2ac71…b466`, checks `3416804b…9499`. 공식 정답 마지막 커밋 `c7300bd`.
- **DART**: 12-15·12-16 사용 0. 마지막 기록 12-14 227회.
- **Anthropic** 실호출 0.
- **Codex 열람 금지**(D-322 + 15일차 추가): `docs/reports/daily/` 전체, `docs/reports/pm_*`(특히 `pm_day15_t93_stage3_fail.md`·`pm_day15_t93_stage3b_check.md`), `docs/qa/T-75_precheck_*`, **`docs/qa/T-93.md`**, **`docs/reports/t93_claude_stage3b.md`**, `data/work/t75/`, **`data/work/t93_claude/stage3b_*`**, `docs/status.md`, decisions D-309·D-314·D-317·D-325~D-330·D-336~D-338. 추가로 pm 판단으로 **`docs/specs/T-95.md`**(3b 수치 인용)와 T-93 캔버스는 Codex가 열기 전에 묻게 했다. Codex에 보내는 글에 이 내용을 옮기지 않는다.
- 결정 기록 다음 번호 **D-340**.

## 마감 뒤 추가 (2026-12-16, 오케스트레이터)
- **단계 3R 결과가 나왔다: FAIL(반려 5).** R3 놓친 관계 3/106 = 2.8%(기준 2%). 3b 변경 185행 오류 0, 단계 3 중요 8행 모두 반영. 놓친 것은 r4·1b 시기 행: D21 X장 표 7 2관계(더블유씨피↔더블유스코프코리아 매출 575억·매입 1,895억), D39 `G-20250317000701-002` 규칙 2 위반(종속회사 LG헬로비전 보증을 LG유플러스로 적음, 고치면 1행 추가 필요). 단계 4 질문 후보 2개 추가(총 13개). 판정서 `docs/qa/T-93.md` 단계 3R 절.
- 커밋 `f5a63df`(판정서·캔버스 11장)는 **미푸시**. 작업 트리는 이 추가 기록 커밋 뒤 깨끗하다.
- **내일 첫 일 1번 대체**: pm이 3R 판정을 확인하고(D-340), D-337대로 재작업 없이 범위 축소를 사용자에게 묻는다. 오케스트레이터 권고 후보: "3R 지적 3관계(D21 2행 추가, D39 수정·1행 추가)만 반영하고 확정, 2% 초과분은 한계로 기록" / 현재 사본 그대로 확정하고 3건을 한계로 기록 / 기타. CAD(T-95)와 단계 4 질문 13개는 그 뒤 순서대로.
