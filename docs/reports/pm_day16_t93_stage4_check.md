# T-93 단계 4 반영 pm 원문 대조와 done 판정 (16일차, 2026-12-21)

작성: pm. 대상: 캔버스 `docs/specs/T-93.md` 2.3e(단계 4 반영), programmer 보고 `docs/reports/t93_claude_stage4.md`. 근거 결정: D-340~D-344. 절차: `.claude/skills/done-verdict/SKILL.md`. D-341에 따라 새 QA 라운드 없이 pm 원문 대조로 확인했다. 기준 커밋 `d7054c5`.

## 1. 판정

**T-93 done (D-345).** 2.3e 완료 조건 1~7과 캔버스 10장 7항을 모두 충족한다. 데이터는 고치지 않았다.

## 2. 재실행 (완료 조건 6)

- 산출 4종(`stage4_overrides.csv`·`stage4_ambig_resolution.csv`·`stage4_checks.json`·`stage4_supplement/`)을 세션 스크래치에 백업한 뒤 `PYTHONDONTWRITEBYTECODE=1 .venv/Scripts/python.exe -B data/work/t93_claude/stage4_scripts/build4.py`를 다시 돌렸다. 종료 코드 0. 스크립트는 `git archive HEAD src eval config`를 임시 폴더에 풀어 import한다(HEAD `d7054c5`, 정책 `f16-0.1.5`).
- 재실행 SHA256은 보고서·캔버스 11장 값과 같다.

| 산출 | SHA256 |
|---|---|
| `stage4_overrides.csv` | `d23b0a95…ea0b` |
| `stage4_ambig_resolution.csv` | `7be74a53…05e1` |
| `stage4_checks.json` | `5c9703ae…fae7` |
| `cat stage4_supplement/*.jsonl`(46개 = 문서 45 + index) | `0c54669e…b826` |
| `stage4_supplement/index.jsonl` | `e1a6a477…a0bc` |
| `stage4_supplement/20250325000491.jsonl`(D40) | `fc2f9644…ce6b` |

- 백업과 재실행 결과: `cmp` 3개 파일 같음, `diff -r stage4_supplement 백업` 종료 코드 0.
- 입력 SHA256: `stage4_checks.json`의 `input_unchanged` true(9개 시작 = 끝 = 2.3e 값), `guard_unchanged` true(`data/work/t93/` 전체, `data/work/t92/supplement/` 전체, `scripts/stage3b`, `stage1b_*`, `stage3b_*`, `stage3d_*`, `stage3d_scripts`, `eval/extraction_gold/` 전체). pm이 직접 다시 계산한 `stage3b_checks.json` `3416804b…`, `stage3d_checks.json` `d2a3d521…`, `stage1b_overrides.csv` `32347f67…`도 같다.
- `git status --short eval/` 출력 없음. `git diff HEAD -- eval/ src/ config/ ontology/` 변경 없음.

## 3. 12행 필드별 대조 (완료 조건 1)

pm이 따로 쓴 스크래치 스크립트로 캔버스 2.3e 표의 기대값(공통 필드 포함 28개 키)을 행마다 적고, 사본 행과 키별로 비교했다. 이어 `evidence_text`를 정규화 원문(`data/normalized/docs/`)의 그 표 행(`'|' + '|'.join(cells) + '|'`) 또는 본문(공백 정규화 후 부분 문자열)과 비교했다.

| # | `gold_id` | 필드 차이 | 원문 일치 | 원문 위치(0부터) | `chunk_id` |
|---|---|---|---|---|---|
| E1 | `G-20250319001063-046` | 0 | 예 | D11 XI.2 `tables[5]` 행 4 | `…_XI.2_000_d2dfda74` |
| E2 | `G-20240319000703-059` | 0 | 예 | D34 XI.2 본문 (6) | `…_XI.2_000_c3743edf` |
| E3 | `G-20260312001285-019` | 0 | 예 | D29 XI.2 `tables[5]` 행 1 | `…_XI.2_000_6a906704` |
| E4 | `G-20260312001285-020` | 0 | 예 | 같은 표 행 2 | 같음 |
| E5 | `G-20250325000491-006` | 0 | 예 | D40 XI.2 `tables[5]` 행 2 | `…_XI.2_000_22c77d48` |
| E6 | `G-20260318001427-219` | 0 | 예 | D47 III.3 `tables[588]` 행 2~4(전치 표 3줄) | `…_III.3_000_a37b356c` |
| E7 | `G-20260323001366-023` | 0 | 예 | D48 XI.2 본문 "다. 채무보증 현황" | `…_XI.2_000_a26baa42` |
| E8 | `G-20260630000672-008` | 0 | 예 | D19 III.3 `tables[791]` 행 14 | `…_III.3_000_544e0281` |
| E9 | `G-20260630000672-009` | 0 | 예 | 같은 표 행 36 | 같음 |
| E10 | `G-20250321001354-016` | 0 | 예 | D44 II.3 `tables[14]` 행 1 | `…_II.3_000_e4cb38b4` |
| M1 | `G-20250321001354-013` | `object_name`만(`삼표시멘트` → `삼표레미콘(주)`), 키 순서 같음 | 예 | 같은 표 행 2 | 그대로 |
| M2 | `G-20250321001354-014` | 같음 | 예 | 같은 표 행 3 | 그대로 |

- E6은 첫 대조 때 pm 스크립트가 표의 0~2행을 잘못 잡아 불일치로 나왔다. 표 `tables[588]`을 직접 출력해 보니 머리 2행(`지급보증의 구분`·`제공받은 지급보증`) 다음 2~4행이 근거 3줄과 정확히 같다. 사본 문제가 아니다.
- 금액 빈칸 행(E2·E6·E7·E9)은 `amount`·`amount_unit_raw`·`currency`·`amount_basis` 모두 null이고 `amount_blank_reason`이 캔버스 값(`2.2-4`·`2.2-4`·`2.2-2`·`D-344 Q12 가-2`)과 같다. 원문 금액(267억원, 619,828백만원, 1,000,000천원, AED 6,617,880)은 `stage4_overrides.csv` `source_cells`에만 있다.
- 바뀐 7개 문서와 D40 파일 안의 모든 행은 키 순서가 하나다(새 행이 기존 행과 같은 순서).
- D40 index 줄: 공식 정답 index의 D40 줄과 키 순서가 같고, 다른 값은 `drafted_by`(`GPT (Codex)` → `Claude (T-93 stage 4)`)·`drafted_at`(`2026-12-10` → `2026-12-21`) 두 개뿐이다. `doc_status` DRAFT와 `reviewer`·`reviewed_at` null은 공식 줄도 같은 값이다. 위치는 D39 줄 다음, D42 줄 앞이다.

## 4. AMBIG 18행 (완료 조건 5)

`stage4_ambig_resolution.csv` 18행, 열 16개가 캔버스 지정과 같다. 결정은 포함 7·이미 있음 3·제외 8로 캔버스 표와 행마다 같다(seq·출처·문서·질문·답·결과 `gold_id`). `table_no`는 0부터 센 값이다(3b 표 390·516·589·471 → 389·515·588·470, 1b r4 T16 → 15). "이미 있음" 3행의 `gold_id`가 실제로 있음을 확인했다: `G-20250808000499-001`·`G-20260312001285-003`(공식 정답 파일), `G-20250319001063-027`(사본 D11 파일).

## 5. 불변 증명 직접 diff (완료 조건 2)

pm이 `diff -rq stage3d_supplement stage4_supplement`와 파일별 `diff`를 직접 돌렸다.

- 3d 문서 44개 중 **37개 바이트 동일**(`cmp`). 다른 파일은 문서 7개 + `index.jsonl`, 새 파일은 D40 1개.
- 줄 차이: D11 `24a25`(1줄 추가), D19 `5a6,7`(2줄), D29 `12a13,14`(2줄), D34 `20a21`(1줄), D44 `10,11c10,11`(2줄 변경) + `12a13`(1줄 추가), D47 `95a96`(1줄), D48 `19a20`(1줄), index `35a36`(D40 1줄 삽입). 추가 행은 모두 파일 끝이다(마지막 줄 `gold_id`가 새 번호).
- 합계 추가 10행 + 변경 2행 + index 1줄. 사본 행 수 771 → 781(문서 파일 합).
- 캔버스 F-b·완료 조건 2의 "바뀐 8개 파일 + 새 1개"는 D40을 8개 안에 넣어 센 표기 오류다. 실제는 바뀐 7 + 새 1이고 37 + 7 = 44(3d 문서 수)라 기대 diff 목록과 모순은 없다(보고서 5장 지적과 같음). 캔버스 12장에 정정 기록을 남겼다.

## 6. 점검 규칙·B4·상한 (완료 조건 3·4·5)

재실행 `stage4_checks.json` 값이다.

| 항목 | 값 | 기대 |
|---|---|---|
| 3b 점검 로직 재현(3b 사본에서 `stage3b_checks.json` 재현) | true | true |
| 규칙 1~10 위반 | 모두 0 | 0 |
| 공개 예외 | 41(3b 40 + E6 규칙 5 1행) | 41 |
| AMBIG 인자 | 0행 | 0 |
| 확장 규칙 2 | 3d 사본 16행 = D-344 오탐 16행, 단계 4 사본 16행 모두 제외 목록, 새 적중 0, 12행 적중 0 | 새 적중 0 |
| B4 코드 | `git archive HEAD` 사본 `d7054c5`, 정책 `f16-0.1.5`, 검증 전용 보완 없음 | `f16-0.1.5` |
| `validate_gold` | 오류 0, 경고 6(3d와 같음) | 오류 0 |
| 채권자 포함 새 중복 / `gold_id` 중복 | 0 / 0 | 0 |
| `normalize_gold` 기본 정책 `GOLD_DROPPED` | 0(`UNKNOWN_UNIT` 0, E9 포함) | 0 |
| 정규화 건수 | 1,631 | 1,631 |
| 행 수 / 포함(대체 26 제외) | 781 / **755 ≤ 850** | 781 / 755 |
| AMBIG / 남은 질문 | **0 / 0** | 0 / 0 |
| SUPPLIES_TO / GUARANTEES / CREDIT_ENHANCEMENT | 245 / 355 / 181 | 245 / 355 / 181 |

## 7. done 체크리스트 (`done-verdict` 1장)

| # | 항목 | 결과 |
|---|---|---|
| 0 | 캔버스 11장 기입 | 단계 4 반영 칸 6개 항목 [x], 질문 없음, 결과 기입(담당자). 1b·3b·3d·3R 칸도 이전 단계에 기입됨 |
| 1 | QA PASS | 3R은 FAIL(D-340, 반려 5). 사용자 범위 축소 가(D-341)로 10장 7항이 "3R PASS"를 단계 3d 완료 조건 pm 원문 대조(D-342)와 2.3e 완료 조건 pm 원문 대조(이 문서)로 대신한다. 새 QA 라운드 없음은 사용자 결정 사항이다 |
| 2 | AC 증거 | 10장 1~4: 단계 1·1b·2 확인(D-327·D-330·D-331), 3: B4 통과(6장), 5·6·7: 위 1번과 같고 사용자 답 반영(D-344 → 이 문서) |
| 3 | pm 재실행 | `build4.py` 재실행 SHA256 일치(2장). 비DB 전체 1,798 passed·실패 0(8장) |
| 4 | 변경 범위 | 미커밋 변경: `docs/specs/T-93.md`(11장 단계 4 칸, 담당자) + `docs/reports/t93_claude_stage4.md`(새 파일) + `data/work/t93_claude/stage4_*`(gitignore 대상, 5장 소유 경로). 소유 범위 밖 변경 없음 |
| 5 | 스펙 위반 | `ontology/`·`src/`·`config/`·`eval/` 변경 0 |
| 6 | 키 안전 | 보고서·캔버스에 키 값 없음. 40자 hex는 SHA256(64자)과 짧은 커밋 해시뿐 |

## 8. 테스트

`.venv/Scripts/python -m pytest -q tests -m "not neo4j and not live" -p no:cacheprovider` — **1,798 passed·11 skipped·330 deselected·1 xfailed·실패 0**(703.6초). D-343 기준 1,798(= 1,776 + 22)과 같다. 이번에는 `tests/api`를 빼지 않고 돌렸고 asyncio 오류가 나지 않았다. 이 작업은 데이터만 바꿔 테스트 대상 코드 변경이 없다.

## 9. 한계 (done 기록에 함께 남김)

1. **2% 기준 초과의 범위 축소 처리(D-341)**: 단계 3R 무작위 10문서 누락 비율 2.8%(3/106)는 캔버스 2.5 Q3 기준 2%를 넘었다. 사용자 결정으로 재작업 없이 3R 지적 3관계(4행)만 반영했다. 기준을 통과한 것이 아니라 범위를 줄여 끝낸 것이다.
2. **표본 밖 잔여 누락**: 표본 밖 40문서에도 r4·1b 시기 `제외`·AMBIG 판정 행에서 같은 유형 누락이 남아 있을 수 있다. T-79 재현율 측정에서 정답 누락 때문에 오답으로 세는 예측이 생길 수 있다.
3. 3b 검토 CSV의 D39 메모와 AMBIG 6문장 처분은 3d·단계 4 이후 사실과 다르다(3b 파일 읽기만). `stage3b_checks.json` 규칙 2 위반 0은 틀린 값이었다.
4. D-344 pm 정정 2건(E2 보증인 (주)디앤오, E7 금액 빈칸). 사용자가 원하면 되돌릴 필드는 보고서 10장 4에 있다.
5. E9 AED 금액은 `source_cells`에만 있고 그래프에는 금액이 없다.
6. D34 `G-20240319000703-055` subject `LG`는 범위 밖이라 그대로 두었다(pm 관찰, 후속 후보).
7. `stage4_checks.json`의 `diff_r_brief`에 이 PC 절대 경로가 들어 있다(판정 무관).

## 10. 후속

- T-92 캔버스: 단계 C가 가져올 T-93 보충 경로를 `data/work/t93_claude/stage4_supplement/`(SHA256 고정)로 적고 시작 조건 "T-93 done" 충족을 기록했다.
- Codex 열람 제한: D-346에서 판단(T-93 독립 검사용 제한은 풀고 쓰기 금지는 유지).
- T-92 단계 C 요청서: `docs/claude_gpt/2026-12-21_T-92_claude.md`.
