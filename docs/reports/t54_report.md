# T-54 보고서 — 확장 연도 해소(0.2.3) + 7687 재적재 + C-5 (integrator, 2026-12-10, 최종)

**상태: R1~R13 실행 완료 → `review` 요청.** 1차 실행은 R6 뒤에서 멈췄고(Q1~Q3), pm 판정 D-271(캔버스 개정 2, 커밋 `f3df67c`) 뒤 재개했다. 남은 pm 판정: R12 골든 2건 차이(7장), 10장 8 비DB 실패는 R7 직후 목록과 같음(T-86 대상, 9장).

- 사용량: **7687 쓰기 1회(`--all`, MERGE, 삭제·reset 0)**, 8010 기동 1회, 7688 0, DART·data.go.kr·Anthropic 0.
- 사용 알림 `docs/claude_gpt/2026-12-10_T-54_claude.md`: **시작 17:51:21 KST, 종료(반납) 17:58:43 KST**(8010 LISTEN 0 확인).
- 사용자 확인: D-264 (2)(2026-12-10 16:10 KST "진행 승인", MERGE 적재·삭제 없음). 범위·자원 변경 없음.
- 오케스트레이터 시작 시각 알림: 이 에이전트에 SendMessage 도구가 없어 **보내지 못했다**. 시작 시각은 알림 파일 시작 줄(17:51:21)로 갈음한다.
- 시간 순서: 착수 전 검수 17:08 → R2 17:17 → 1차 재해소 17:18~17:20 → 멈춤 17:26 → (D-271) 재개 확인 17:37 → R4 재실행 17:37:57~17:39:27 → R7 17:40:46 → 비DB 테스트(10분 13초) → 알림 시작 17:51:21 → 적재 17:51:46~17:56:17 → 8010·e2e·골든 → 8010 종료 17:58:20 → 알림 종료 17:58:43.
- 캔버스 11장: 착수 전 검수 6항목, 1차 멈춤 질문 Q1~Q3, "개정 2 확인" 줄과 재개 전 확인 ①②③을 직접 기입했다.

## 1. FY2025 승격(R1·R2)

| 파일 | 작업 경로(= 승격 뒤 공식) | 승격 전 공식(= 백업) |
|---|---|---|
| `raw_relations/ownership_2025.jsonl` | `6b21f45c…` (56,145줄) | `52c6fef2…` (48,857줄) |
| `.report.json` | `3045876f…` | `ff80e443…` |
| `.report.md` | `15788bdc…` | `0d7ec360…` |
| `manifests/ownership_2025.manifest.jsonl` | `0bed8161…` (8,046행) | `91c2ee40…` (8,046행) |
| `ownership_2025.manifest_summary.json` | `de56c936…` | `8f82276c…` |
| `.parts/` 항목 수 | 8,046 | 5,540 |

- R1: 위 10개 md5와 `.parts` 개수가 캔버스 값과 전부 같다(17:08 측정).
- R2 ① 백업: 공식 6종을 `data/work/t54/backup_fy2025_ykn/`로 복사했다. 목록 `backup_fy2025_ykn.md5`(5,545행)와 복사 전 공식 목록 `official_fy2025_before.md5`의 `diff` 출력은 0이다.
- R2 ②③ 교체: 공식 `.parts/`를 통째로 교체하고 나머지 5종을 복사했다. 승격 뒤 공식 목록 `official_fy2025_after.md5`와 작업 경로 목록 `work_fy2025e.md5`(8,051행)의 `diff` 출력은 0, `.parts`는 8,046개다. `data/work/t53_fy2025e/`는 그대로 두었다.

## 2. M1 해소 산출물 백업(R3, 개정 2 보충 포함)

`data/work/t54/backup_m1_resolved/` 목록은 `backup_m1_resolved.md5`이고, 복사 전 공식 목록과 `diff` 출력이 0이다.

| 파일 | md5 |
|---|---|
| `relations/ownership_2022.jsonl` | `6ab2a3f3…` (50,243줄) |
| `relations/ownership_2025.jsonl` | `ff695558…` (48,669줄) |
| `evidence/ownership_2022.jsonl` · `evidence/ownership_2025.jsonl` | `f20f6f73…` · `e0a1b413…` |
| `entities/unresolved.jsonl` | `7679cf3f…` (45,401줄) |
| **[개정 2] `entities/dart_directory.jsonl`** | `6a4a0043…` (8,021줄, 17:37 보충) |
| `resolve_report.csv` | `c2aa1fb5…` |
| `resolve_exact_duplicates.csv` · `resolve_merged.csv` · `resolve_person_groups.csv` | `9e75fe32…` · `678fe671…` · `847108c4…` |
| `resolve_self_loops.csv` · `resolve_summary.json` · `resolve_summary.md` | `e36a96e9…` · `1ee079fe…` · `435986a3…` |

`entities/dart_master.jsonl`(`1ed68c03…`)과 `evidence/dart_master.jsonl`(`1f80afa5…`)은 해소·승격 전후 md5가 같다.

## 3. 재해소·M1 보존 대조·스테이징 검사(R4~R6)

### R4

- **1차**(디렉터리 입력, 파일 순서 2021→2025): 출력 `data/work/t54/normalized/`, 목록 `staging.md5`, 종료 코드 0. 비교용으로 남겨 두었다.
- **2차(개정 2, 승격 원본)**: 아래 명령으로 실행했다.
  ```
  R=data/normalized/raw_relations; .venv/Scripts/python -m kgraph.resolve --in $R/ownership_2022.jsonl --in $R/ownership_2025.jsonl --in $R/ownership_2021.jsonl --in $R/ownership_2023.jsonl --in $R/ownership_2024.jsonl --out data/work/t54/normalized_r2
  ```
  - 결과: **종료 코드 0**, 로그 `logs/resolve_r2.log`, 목록 `staging_r2.md5`.
- 해소기: `0.2.3+ov.1368ddae+fz.master0.9/0.05`, `skipped_overrides` 없음.
- 처리 수치:
  - 원천 261,786행 → 관계 260,691
  - 버린 행: 자기 고리 456, 완전 중복 25
  - 합산 그룹 581
  - 개인 그룹: split 19 · same_person 960 · indistinct 10
  - 신규 엔터티: 미해소·개인 53,515, 이름표 8,734
- **1차와 2차 md5 비교**:
  - 관계 5개·근거 5개·`dart_directory.jsonl`은 같다.
  - 1차와 다른 것은 `unresolved.jsonl`(`0bbfe5dc…` → `93a4d948…`)과 `resolve_*` 7개뿐이다.
  - 따라서 R5 ④의 "관계·근거·`dart_directory` md5 = 1차 `staging.md5`" 조건을 충족한다.

### R5 M1 보존 대조(`normalized_r2` 기준)

- 스크립트: `data/work/t54/compare_m1.py normalized_r2`, 결과 `compare_m1_r2.json`. 1차 결과는 `compare_m1.json`에 있다.
- 비교 방식: 줄을 JSON으로 읽어 비교한다. 나중에 추가된 null 기본값 키(`section_id`·`source_text_sha1`·`controlling_person_name`·`group_category`)는 값이 null이면 키가 없는 것과 같게 본다(D-186 (4)).

| 항목 | 결과 | 판정 |
|---|---|---|
| ① FY2022 관계 | 50,243 = 50,243. 한쪽에만 있는 것 0·0, 내용 다름 0. 파일도 바이트까지 같음(`6ab2a3f3…`) | 통과 |
| ① FY2022 근거 | 5,051 = 5,051, 차이 0 | 통과 |
| ② FY2025 관계 | 백업 48,669개 전부 같은 내용으로 있음. 추가 7,238개는 전부 `corp_cls = E` 제출사 | 통과 |
| ② FY2025 근거 | 백업 5,076개 전부 같음. 추가 367개는 전부 E 제출사 217곳이고, 이 중 백업에 있던 제출사는 0 | 통과 |
| ③ `resolve_person_groups` | 백업 376행 전부 있고 `entity_ids`·판정 변화 0(r2는 989행) | 통과 |
| ③ `resolve_report` | 백업 키 77,095개 전부 있음. 엔터티 집합이 다른 키 7개는 모두 백업 ID를 그대로 포함하고 새 연도 PER ID만 더해짐(포함 관계가 아닌 키 0) | 통과 |
| ③ `unresolved.jsonl` ID | 백업 45,401개 전부 있음 | 통과 |
| ④ `name_ko` 변경 | **61**(상한 61). 원인은 61건 모두 FY2025 E 보충 제출사 행에서 먼저 나온 이름이다. 58건은 원문명 그대로, 3건은 정제명(`name_clean`)으로 확인 | 통과 |
| ④ M1 별칭 빠짐 | **45**(상한 45). 별칭 최대 5개 규칙 때문에 새 연도 표기가 끼어들어 빠짐 | 통과 |
| ④ 그 밖 속성 변경 | 0 | 통과 |
| ④ 공식 `dart_directory` 8,021개 | 내용 변경 0, 빠짐 0, 추가 713 | 통과 |

`name_ko` 변경 예 5행(M1 → r2, 처음 나온 곳):

| entity_id | M1 | r2 | 처음 나온 곳 |
|---|---|---|---|
| `UNR:00110fa8def5` | 에스지아이 세미콘 첨단소재 투자조합 | 에스지아이세미콘첨단소재투자조합 | FY2025 E 제출사 `00260356` |
| `UNR:03cedb79cee4` | 제이드 신기술조합 제79호 | 제이드신기술조합제79호 | FY2025 E `00972293` |
| `UNR:062082407fe9` | 주식회사 덴컴 | 덴컴 | FY2025 E `00164876` |
| `UNR:07c349eefb66` | 티아이피엠디엠제1호사모투자합자회사 | 티아이피엠디엠제1호사모투자 합자회사 | FY2025 E `00138321` |
| `UNR:029611dbf7b2` | 오아시스비즈니스(주) | 오아시스비즈니스 | FY2025 E `00158909`(정제명) |

별칭이 빠진 예: `UNR:0268b9057390` 롯데스타트업펀드 — M1의 `…1호(***)`가 빠지고 `…1호 (*8)`가 들어왔다. 나머지 예는 `compare_m1_r2.json`에 있다.

### R6 스테이징 검사(r2, 1차와 같은 값)

| 연도 | 관계 | 근거 | 근거 참조 누락 | 자기 고리 | `share_class` OTHER | 최소 `disclosed_at` |
|---|---:|---:|---:|---:|---:|---|
| 2021 | 47,475 | 4,871 | 0 | 0 | 116 | 2021-05-10 |
| 2022 | 50,243 | 5,051 | 0 | 0 | 145 | 2022-04-26 |
| 2023 | 52,515 | 5,209 | 0 | 0 | 149 | 2023-04-13 |
| 2024 | 54,551 | 5,378 | 0 | 0 | 167 | 2024-04-11 |
| 2025 | 55,907 | 5,443 | 0 | 0 | 185 | 2025-04-14 |
| 합 | **260,691** | **25,952** | 0 | 0 | — | — |

- 무결성: 같은 relation_id 중복(파일 간 포함) 0, 빈 `evidence_ids` 0, 끝점 엔터티 누락 0(마스터 + r2 이름표 + r2 미해소 기준).
- 해소율(5개 연도 합, `resolve_summary.md`): 이름 34.9%, 끝점 37.4%. 끝점 기준 내역은 EXACT 24.8%·ALIAS 1.6%·UNRESOLVED 44.2%·PERSON 29.3%다. 연도별 해소율은 CLI가 따로 내지 않는다.
- FY2024 숫자형 `stock_knd`(티이엠씨 사업보고서 1건)는 원천 단계에서 OTHER로 매핑됐다. 합산 뒤 관계 11개가 모두 OTHER로 남았다(보정 안 함).

## 4. 해소 산출물 승격(R7)

- 복사 대상(원본 `data/work/t54/normalized_r2/`, 17:40:46):
  - `relations/ownership_{2021..2025}.jsonl`
  - `evidence/ownership_{2021..2025}.jsonl`
  - `entities/unresolved.jsonl`, `entities/dart_directory.jsonl`
  - `resolve_*` 7개
- 검증: 승격 뒤 목록 `promoted_r7.md5`와 `staging_r2.md5`의 `diff` 출력이 0이다.
- 손대지 않은 것: `data/normalized/ftc/`, `dart_master` 두 파일.

## 5. 7687 재적재(R8)

### ① 쓰기 전 스냅샷(17:51, 읽기 세션, `logs/7687_before.txt`)

- 노드: Entity 57,445, Evidence 14,150, `:Hub` 58, `:Listed` 2,770, ExtractionActivity 0
- 관계: HOLDS_SHARES 98,912(FY2022 50,243 · FY2025 48,669). 이 중 닫힘 42,817 · 열림 56,095
- DDL: 제약 7, 인덱스 RANGE 13 · FULLTEXT 1 · LOOKUP 2

### ② 실행

`.venv/Scripts/python -m kgraph.store.load --all`(기본 입력·허브 파일, `--ftc-manifest` 없음)을 17:51:46~17:56:17에 실행했다. **rc 0**, 출력 `logs/load_all.json`.

### ③ 결과

| 항목 | 값 | 기대 | 판정 |
|---|---|---|---|
| entities | inserted 8,827 · updated 57,445 · **rejected 0** | — | 충족 |
| evidence | inserted 15,825 · updated 14,150 · **rejected 0** | — | 충족 |
| extraction_activities | inserted 0 · rejected 0 | 0 · 0 | 충족 |
| relations | inserted 161,779 · updated 98,912 · **rejected 0** | — | 충족 |
| Entity | **66,272** | 4,023 + 8,734 + 53,515 = 66,272 | 일치 |
| Evidence | **29,975** | 4,023 + 25,952 = 29,975 | 일치 |
| HOLDS_SHARES | **260,691** | 파일 줄 수 합 260,691 | 일치 |
| HOLDS_SHARES 연도별 | FY2021 47,475 · FY2022 50,243 · FY2023 52,515 · FY2024 54,551 · FY2025 55,907 | 파일 줄 수와 같음 | 일치 |
| `valid_to` 재계산 | closed 202,958 · opened 0 · unchanged 57,733. DB 상태는 닫힘 203,397 · 열림 57,294 | — | 기록 |
| 연도별 열린 관계 | FY2021 359 · FY2022 252 · FY2023 384 · FY2024 503 · FY2025 55,796 | — | 기록(재분류는 범위 밖) |
| `:Hub` | 58(missing 0) | 58 | 충족 |
| `:Listed` | 2,770 | `dart_master` 상장 3시장 2,770 | 일치 |
| 제약 / 인덱스 | **9 / 16**(RANGE 15 = 제약 소유 9 + 단독 6, FULLTEXT 1. 그 밖에 LOOKUP 2) | 9 / 16 | 충족 |

시장별 Entity: UNLISTED 8,734 · UNKNOWN 54,768 · KOSDAQ 1,834 · KOSPI 828 · KONEX 108. 종류별: ORG 44,181 · PERSON 22,091.

### ④ 옛 관계 잔존

DB 관계 수 260,691 = 파일 관계 수 260,691이다. 잔존 0이고 삭제한 것도 없다.

## 6. e2e(R9·R10·R11)

- **R9** `tests/e2e/test_m1_demo.py`
  - `expected_coverage()`가 파일에서 기대값을 계산한다: `data/normalized/entities/dart_master.jsonl`에서 `market` ∈ {KOSPI, KOSDAQ, KONEX} 수, `relations/ownership_*.jsonl` 줄 수 합, 관계 `basis_date` 연도 집합.
  - 파일이 없으면 이유를 적고 skip한다.
  - `test_demo_1_coverage`는 같음 비교 2개와 연도 집합 ⊆ 비교 1개로 이뤄진다.
  - `grep "2_770\|98_912"` 결과 0건이다.
- **R10** `tests/e2e/test_p1_pages.py`: `assert filtered` 1줄을 추가했다.
- **R11**
  - 8010은 README 명령으로 기동했다: `.venv/Scripts/python -m uvicorn kgraph.api.main:app --host 127.0.0.1 --port 8010`, `/health` = `{"status":"ok","graph":"ok"}`.
  - `KGRAPH_E2E=1 .venv/Scripts/python -m pytest -q tests/e2e -p no:cacheprovider` → **11 passed**(skip 0, 실패 0, 32.37s).
- 데모 3 응답 시간(3회, curl `time_total`): **4.16초 · 1.62초 · 1.27초**(`logs/demo3_times.txt`).
- 데모 3 내용은 README 기대와 같다: 100개이고, 앞 세 곳은 `01319808`·`00162993`·`00896285`, 첫 경로는 1홉, 근거는 `ev:2ef68460f76c54b6`이다.

## 7. M1 골든(R12)

- 명령: `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --verified-receipts eval/cq_golden/receipts_verified.txt --report data/work/t54/logs/cq_golden_m1.md`(T-39 명령, 7687 읽기, 보고서는 작업 폴더에 둬서 `eval/reports/`를 덮어쓰지 않음)
- 결과: **18/20 passed**, 종료 코드 1. M1 적재본에서는 20/20(T-39)이었다. 골든 yaml은 고치지 않았다.

| 케이스 | 차이 | 원인(integrator 판단, pm 판정 필요) |
|---|---|---|
| CQ-01_1 (`as_of` 2024-06-30) | 기대는 FY2022 관계 3행(`rel:34f1e9c4…`·`rel:341ee021…`·`rel:b52d1956…`, 2022-12-31). 실제는 같은 세 상대방의 FY2023 관계(2023-12-31, `rel:603f00e6…` 등) — 에코프로비엠 주식 수·장부가, 자본재공제조합 지분율이 FY2023 값이다. 근거 접수번호가 오프라인 확인 목록에 없음(`ev:8442d3ea…`) | 확장 연도 때문에 생긴 정당한 변화로 보인다. 2024-06-30 시점에는 FY2023 사업보고서(2024년 3월 접수)가 최신이라 FY2022 관계가 닫혔다 |
| CQ-02_1 (`as_of` 2024-06-30) | 기대는 FY2022 최대주주 5행. 실제는 같은 5명(같은 PER ID·지분율·주식 수)의 FY2023 관계(2023-12-31, 새 relation_id). 근거 접수번호가 확인 목록에 없음(`ev:f521d19c…`) | 위와 같음(시점 의미상 맞는 답). 골든 기대값·확인 접수번호 갱신은 pm·architect 판단 |

나머지 18건은 통과했다. 케이스별 p95 최대는 39.17ms(CQ-01_1)다.

## 8. README 변경(R13)

`git diff --stat README.md` = 14줄 추가·11줄 삭제, hunk 5개로 모두 네 곳 안에 있다.

1. **"현재 적재본" 표**(119행 근처): 제목을 "2026-12-10 T-54 재적재 기준"으로 바꾸고 Entity 66,272 · Evidence 29,975 · HOLDS_SHARES 260,691(연도별 5개)을 넣었다. `:Hub` 58, 해소기 0.2.3, 별칭 지문 1368ddae는 그대로다. 확인 Cypher 기대값은 `{"n": 260691}`이다(136행 hunk).
2. **"처음부터 수집·적재" 표**(230행 근처): 2단계 칸은 "수집 전 추정", 3단계 칸은 "2026-12-02 하루 누적 11,941회(`dart_usage.json`, 단계별 분리 미확인)"로 바꿨다. 3-1 FY2024 6,929회, 3-2 FY2023 6,845회, 3-3 FY2021 6,663회 행을 추가했다(T-53 명령·`network_calls`).
3. **데모 3 응답 시간**(212행): "관측 1.3~4.2초 — 2026-12-10 재적재 뒤 3회 4.2·1.6·1.3초, 첫 요청이 가장 느림"으로 바꿨다.
4. **"적재 범위" 절**(245행 근처): FY2021~FY2025(FY2025 E 보충 포함), 관계 260,691개, 최소 `disclosed_at`을 **2021-05-10**으로 바꿨다(DB에서 다시 잰 값).

키 패턴 grep 결과 0건, 40자리 16진수 0건이다.

## 9. 테스트·남은 문제

### 비DB 테스트(10장 8): R7 직후 실패 목록 — T-86 입력

`.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`(R7 직후, 7687 쓰기 전) → **8 failed, 1,332 passed, 11 skipped, 280 deselected**(613.91s). 로그는 `data/work/t54/logs/pytest_nondb_r7.log`이고, 실패는 모두 허용 목록 안이다. 테스트는 고치지 않았다.

| 테스트 ID | 실제값(기대값) | 원인 |
|---|---|---|
| `tests/ingest/test_ownership_qa.py::test_real_row_counts_and_report_consistency[2025-48857]` | 56,145줄(48,857) | R2 |
| `tests/ingest/test_ownership_qa.py::test_real_regenerated_numbers[2025-2-67-8]` | `reports_without_largest` 4(2). 참고: `largest_inferred_reports` 81(67), 미매핑 stock_knd 8(8) | R2 |
| `tests/ingest/test_ownership_d80.py::test_regenerated_report_matches_architect_recalc[2025-2-16]` | `reports_without_largest` 4(2) | R2 |
| `tests/resolve/test_t31_qa.py::test_real_relation_counts_and_unique_ids` | 연도별 관계 {2025: 55,907, 2022: 50,243} vs ({2025: 48,669, 2022: 50,243}) | R7 |
| `tests/resolve/test_t31_qa.py::test_real_fuzzy_master_only_and_confidence` | 해당 행 6(5) | R7 |
| `tests/resolve/test_t31_qa.py::test_real_investment_dst_rate` | 168,005(62,093) — 5개 연도 합 | R7 |
| `tests/resolve/test_t31_qa.py::test_real_same_person_indistinct_by_year` | `KeyError: 'ev:1c0c355f94602002'` — 테스트가 FY2022·FY2025 근거만 읽는 가정 | R7 |
| `tests/eval/test_extraction_gold_qa.py::test_no_real_gold_dir_created` | `eval/extraction_gold/` 있음(17:15 생성) | T-74 |

- 1차(R2 직후, 17:26)에는 위 1~3행과 8행, 4건이었다. R7 승격으로 `tests/resolve/test_t31_qa.py` 4건이 늘었다.
- 그 밖에서 새로 생긴 실패는 0이다. R7 뒤 이 작업이 데이터를 바꾼 곳은 7687뿐이고, 비DB 테스트는 7687을 읽지 않으므로 제출 시점 실패는 위 목록과 같다고 본다. 10장 8 "실패 0"은 T-86 done 뒤 pm이 재실행해 판정한다.
- `.venv/Scripts/python -m pytest -q tests/common/test_config_qa.py -p no:cacheprovider` → **56 passed**.

### 남은 일·한계

- **R12 2건(CQ-01_1·CQ-02_1)**: 골든 기대값이 M1(FY2022·FY2025 두 해) 기준이다. 확장 연도에서 `as_of` 2024-06-30의 답이 FY2023 관계로 바뀐다. 갱신할지는 pm 판정, 고칠 경우 골든 yaml은 architect 몫이다.
- **확장 연도 열린 관계**: FY2021 359 · FY2022 252 · FY2023 384 · FY2024 503(수치만 보고). `classify_open_relations` 재분류는 범위 밖이다(D-153 (b)).
- **미해소 엔터티 표시 속성**: `name_ko` 61개·별칭 45개가 7687에서 바뀌었다. 상한 안이다(D-271).
- **T-86**: 위 8건(실데이터 고정값 7건 + 정답 폴더 1건)의 기대값 갱신.
- **오케스트레이터 알림**: SendMessage 도구가 없어 R8 시작 시각을 따로 알리지 못했다(알림 파일 시작 줄 17:51:21로 갈음).
- 되돌리기가 필요하면 `backup_fy2025_ykn/`(R2)와 `backup_m1_resolved/`(R3, `dart_directory` 포함)로 파일을 복원할 수 있다. 다만 7687을 M1 상태로 되돌리려면 reset이 필요하므로 그때 사용자 확인을 받아야 한다.

### 생성·변경 파일

- 추적 변경:
  - `docs/specs/T-54.md`(11장만)
  - `tests/e2e/test_m1_demo.py`, `tests/e2e/test_p1_pages.py`
  - `README.md`(R13 네 곳)
  - `docs/reports/t54_report.md`(이 파일)
  - 새 파일 `docs/claude_gpt/2026-12-10_T-54_claude.md`(알림 시작·종료 줄)
- `data/`(git 제외):
  - 공식 FY2025 원천 6종 교체(R2)
  - 해소 산출물 승격(R7)
  - `data/work/t54/`: 백업 2종, md5 목록(`backup_*`·`official_fy2025_*`·`work_fy2025e`·`staging`·`staging_r2`·`promoted_r7`), 1차·2차 스테이징, `compare_m1.py`, `compare_m1.json`, `compare_m1_r2.json`, `logs/`(해소·적재·7687 전후·데모 3·e2e·골든·pytest)
- `src/`·`config/`·`ontology/`·골든 yaml 변경 0, 커밋 0. `eval/extraction_gold/**`·T-74 파일·`tests/**`(e2e 2개 외)는 건드리지 않았다.
