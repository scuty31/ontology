# pm 10일차 — T-54 실행 중 멈춤 판정 (D-271)

- 작성: pm, 2026-12-10 / 대상: T-54(integrator), 새 작업 T-86(qa-tester)
- 입력: `docs/reports/t54_report.md`, `docs/specs/T-54.md` 11장 질문 Q1~Q3, 오케스트레이터 메모(T-74 정답셋 폴더 건)
- 결과: 캔버스 `docs/specs/T-54.md` 개정 2, 새 캔버스 `docs/specs/T-86.md`, `docs/decisions.md` D-271, `docs/tasks.md`(T-54 doing·T-86 행·D-271 배치 줄), `docs/status.md`

## 1. 보고 내용 검증 (pm 직접)

| 항목 | 확인 방법 | 결과 |
|---|---|---|
| 7687 쓰기 0·외부 API 0 | 보고서 1·5장, `data/work/t54/` 구성(백업 2종·스테이징·로그) | 보고와 일치(적재 로그·알림 파일 없음) |
| 공식 FY2025 원천 승격 | `md5sum data/normalized/raw_relations/ownership_2025.jsonl` | `6b21f45c…` = 캔버스 R1 작업 경로 값 |
| 해소 산출물 미승격 | `md5sum data/normalized/relations/ownership_{2022,2025}.jsonl` | `6ab2a3f3…`·`ff695558…` = R3 기준(M1 그대로) |
| Q1 `dart_directory` | `src/kgraph/resolve/__main__.py` 152행 `write_jsonl(out / "entities" / "dart_directory.jsonl", …)` + JSON 대조 | CLI 출력 맞음. 공식 8,021개 전부 스테이징에 같은 내용(빠짐 0·다름 0), 스테이징 8,734 |
| Q2 표시 속성 | JSON 대조(null 키 무시) | 4,465개 변경(`aliases` 3,816·`name_ko` 1,101) — 보고와 같음. 추가: **M1 이름이 새 이름·별칭 어디에도 없는 엔터티 958**, M1 별칭이 빠진 엔터티 45 |
| Q2 골든 영향 | `eval/cq_golden/CQ-01_{1,2,3}.yaml`의 UNR 3개 | 3개 모두 `name_ko` 불변 |
| Q3 실패 원인 | 테스트 코드 + 현재 `ownership_2025.report.json` | FY2025 M1 고정값(48,857·`reports_without_largest` 2 등). 현재 값 56,145·4·81 — R2 승격 때문 맞음 |
| R7 뒤 추가 실패 예상 | `grep` M1 수치 | `tests/resolve/test_t31_qa.py` 254행 `{"2025": 48669, "2022": 50243}`·98,912, 295~310행 실데이터 합계 — R7 승격 뒤 실패 예상 |
| 정답셋 폴더 | `docs/specs/T-74.md` 5장·S6, `docs/specs/T-73.md` G1, `tests/eval/test_extraction_gold_qa.py` 50~51행 | T-74가 만드는 것이 캔버스 허용. 가드는 `assert not Path("eval/extraction_gold").exists()` — T-74 전까지만 유효한 전제 |

## 2. pm 시험 실행 (Q2 대안 검증)

- 명령: `kgraph.resolve`를 `--in` 파일 5개 순서 2022 → 2025 → 2021 → 2023 → 2024로, `--out` = pm scratchpad(저장소 밖). `data/normalized`·7687 변경 0, 네트워크 0, 74초, 종료 코드 0.
- 결과(1차 스테이징 `data/work/t54/normalized/`·M1 백업 대비):

| 항목 | 값 |
|---|---|
| 관계 5개 연도·근거·`dart_directory.jsonl` md5 | 1차 스테이징과 같음(`4eef16d2`·`6ab2a3f3`·`676e00d6`·`1a6f167f`·`f0cc9be6`, 이름표 `cf1d740e`) |
| 미해소 엔터티 ID 집합 | 1차와 같음(53,515), M1 45,401개 전부 있음 |
| M1 `name_ko` 변경 | 1,101 → **61** |
| M1 별칭 빠짐(5개 상한) | 45(순서와 무관) |
| 그 밖 속성 변경 | 61(= name_ko 행) |
| `resolve_person_groups.csv` | md5 다름 → R5 ③ 재대조 필요 |

- 남는 61은 FY2025 병합본에서 E 보충 제출사 행이 Y/K/N 행보다 먼저 나와 생기는 것으로 보인다(integrator가 R5 ④에서 분류). 코드(대표 표기 규칙)를 바꾸지 않고는 0으로 만들 수 없다.

## 3. 판정

| 건 | 판정 | 승인 범위 |
|---|---|---|
| Q1 | **(a) 채택** — R3 백업에 공식 `dart_directory.jsonl` 추가, R7 승격 목록·5장 소유 파일에 추가. 캔버스 R3 "해소가 바꾸지 않는다"는 pm 오기 | D-264 (2) 안(MERGE 추가 노드 713, 기존 노드 값 변경 0·삭제 0). 범위 변경 아님 |
| Q2 | **그대로는 수용 안 함 → R4 입력 순서 지정 재실행**(`data/work/t54/normalized_r2`), R5 ④ 상한: `name_ko` 변경 ≤ 61, 별칭 빠짐 ≤ 45, 그 밖 속성 변경 0(61 행 제외), 관계·근거 md5 = 1차 스테이징. 넘으면 멈춤 | 남는 61·45는 D-264 (2) 안(ID 변화 0·삭제 0, MERGE 속성 갱신). 사용자에게 정보 보고 |
| Q3 | **새 작업 T-86(qa-tester)** — 독립 근거로 기대값 갱신, 강도 유지. integrator는 R7 직후 비DB 실패 목록만 기록. T-54 done 의존 += T-86 | 범위·사용자 작업량 변화 없음 |
| 정답셋 가드 | T-74의 폴더 생성은 **허용**. T-73 가드는 T-86 R5에서 "모듈 실행 전후 폴더 상태 동일" 가드로 대체(삭제·skip 금지). GPT T-74 파일 불변 | 해당 없음 |
| T-54 상태 | **doing 유지**(QA FAIL 아님·반려 0). blocked 아님 | — |
| 알려진 실패 | D-181 규칙으로 5종 등록(D-271 (5)), T-86 done까지 | — |

## 4. integrator 재개 지시문 (그대로 전달)

> integrator, T-54를 이어서 진행해 주세요. 캔버스 `docs/specs/T-54.md`는 **개정 2(D-271)** 입니다. 시작 전에 캔버스의 `[개정 2]` 표시 부분(R3·R4·R5 ④·R7·R8 ③·5장·6장·9장·10장 4·8)과 `docs/reports/pm_day10_t54_hold.md`를 읽고, 11장 끝에 "개정 2 확인(일시)" 한 줄과 아래 확인 결과를 직접 적으세요(기존 11장 내용은 지우지 않음).
>
> 재개 전 확인: ① `git status --porcelain -- src/kgraph/resolve src/kgraph/store config` 빈 출력 ② `data/normalized/relations/ownership_2022.jsonl`·`ownership_2025.jsonl` md5 = `6ab2a3f3…`·`ff695558…`(M1 그대로), `raw_relations/ownership_2025.jsonl` = `6b21f45c…` ③ `docs/claude_gpt/`에 7687·8010 열린 알림 없음.
>
> 1. **R3 보충**: 공식 `data/normalized/entities/dart_directory.jsonl`(`6a4a0043…`, 8,021줄)을 `data/work/t54/backup_m1_resolved/entities/`에 복사하고 md5 목록에 추가.
> 2. **R4 재실행**(입력 순서 지정, 1차 스테이징은 지우지 않음): `R=data/normalized/raw_relations; .venv/Scripts/python -m kgraph.resolve --in $R/ownership_2022.jsonl --in $R/ownership_2025.jsonl --in $R/ownership_2021.jsonl --in $R/ownership_2023.jsonl --in $R/ownership_2024.jsonl --out data/work/t54/normalized_r2` → 종료 코드 0, 목록 `data/work/t54/staging_r2.md5`.
> 3. **R5 ①~④·R6 재대조**(`normalized_r2` 기준): ①② 차이 0, ③ 엔터티 ID 변화 0(`resolve_person_groups` 포함 — md5가 1차와 다르므로 반드시 다시), ④ M1 `unresolved` 대비 `name_ko` 변경 ≤ 61(원인 분류 — E 제출사 행에서 먼저 나온 이름인지 — 와 예시 5행), M1 별칭 빠짐 ≤ 45, 그 밖 속성 변경 0, 공식 `dart_directory` 8,021개 내용 변경 0, 관계 5개·근거·`dart_directory` md5 = 1차 `staging.md5`. **하나라도 넘거나 다르면 7687 쓰기 전에 멈추고 보고.**
> 4. **R7 승격**: 관계·근거 `ownership_{2021..2025}.jsonl`, `entities/unresolved.jsonl`, **`entities/dart_directory.jsonl`**, `resolve_*`를 `normalized_r2`에서 `data/normalized/`로 복사, md5 = `staging_r2.md5`.
> 5. **R7 직후 비DB 실행**: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 실패 목록(테스트 ID·실제값·원인 R2/R7/T-74)을 보고서 9장 "R7 직후 실패 목록"에 적는다. **테스트는 고치지 않는다**(T-86 몫). 실패가 `tests/ingest/test_ownership_{qa,d80}.py`·`tests/resolve/` 실데이터 고정값·`tests/eval/test_extraction_gold_qa.py::test_no_real_gold_dir_created` 밖에서 나오면 R8 전에 멈추고 보고.
> 6. **R8~R13**: 캔버스 그대로(사용자 승인 D-264 (2) 유효 — 시작 시각은 오케스트레이터가 사용자에게 알림). 7687 알림 시작 줄 → R8(기대: Entity 66,272·Evidence 29,975·HOLDS_SHARES 260,691 연도별, rejected 0, `:Hub` 58, 제약 9·인덱스 16, DB 관계 > 파일 관계면 멈춤) → 8010 → R11 e2e → R12 골든 → README ①③④ → 알림 종료 줄.
> 7. 제출: 상태 `review` 요청 시 10장 8은 "R7 직후 목록과 같은 실패만 있음"으로 적는다(실패 0 판정은 T-86 done 뒤 pm). 커밋 금지. `eval/extraction_gold/**`·T-74 파일·`tests/**`(e2e 2개 제외)는 건드리지 않는다.

## 5. 사용자에게 알릴 것 (질문 아님, 정보)

- T-54 재해소로 7687의 기존 미해소 회사 노드 중 **61개의 대표 이름 표기**가 띄어쓰기·`(주)` 같은 차이로 바뀌고, **45개는 기존 별칭 1개 이상이 빠진다**(별칭 최대 5개 규칙). ID·관계·근거는 그대로이고 삭제는 없다. 승인하신 "MERGE 재적재, 삭제 없음" 범위 안이라 진행한다.
- 이를 0으로 만들려면 해소기의 대표 이름 선택 규칙을 바꾸는 별도 작업이 필요하다(T-54 지연). 원하시면 말씀해 주세요 — pm 권고는 "지금대로 진행"(1차 결과 1,101개 → 61개로 이미 줄임, 골든 이름 불변).

## 6. 커밋 제안 (오케스트레이터, `commit-keycheck`)

- **지금 가능(pm 문서 묶음)**: `docs/decisions.md`, `docs/tasks.md`, `docs/status.md`, `docs/specs/T-54.md`(11장 integrator 기입 + 개정 2), `docs/specs/T-86.md`(새), `docs/reports/pm_day10_t54_hold.md`(새), `docs/reports/t54_report.md`(중간본 — 재개 뒤 덮어씀). 메시지 예: `pm: T-54 hold verdict (D-271) - dart_directory promote, ordered re-resolve, new T-86 canvas`.
- **T-54 done 때**: `tests/e2e/test_m1_demo.py`, `tests/e2e/test_p1_pages.py`, `README.md`, 최종 `t54_report.md`.
- **넣지 않음(GPT)**: `docs/specs/T-74.md` 변경, `docs/claude_gpt/2026-12-10_T-74_gpt.md`, `docs/reports/t74_report.md`, `eval/extraction/gold_select.py`, `eval/extraction_gold/`, `tests/eval/test_extraction_gold_select.py`, `docs/reports/daily/2026-12-09_gpt_request_plan.md`.
