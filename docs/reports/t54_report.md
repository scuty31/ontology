# T-54 보고서 — 확장 연도 해소(0.2.3) + 7687 재적재 + C-5 (integrator, 2026-12-10)

**상태: R6 뒤·R7 전에서 멈춤(pm 판단 대기).** R1~R6(오프라인)과 R9·R10(e2e 파일 수정), R13 ②(README 호출량 칸)까지 했다. R7(해소 산출물 승격)·R8(7687 적재)·R11·R12·R13 ①③④는 하지 않았다. **7687 쓰기 0, 8010 기동 0, 7688 0, DART·data.go.kr·Anthropic 0.** 7687을 쓰지 않았으므로 사용 알림 파일은 만들지 않았다.

멈춘 이유(캔버스 7장 "소유 파일 밖 수정이 필요하면 멈추고 보고"): 해소 CLI가 `entities/dart_directory.jsonl`도 다시 쓰며, 그 파일을 승격하지 않으면 R8 ③ "rejected 0"을 지킬 수 없다. 그런데 이 파일은 캔버스 6장 "읽기만"이고 R7 승격 목록에 없다(9장 Q1).

- 시각: 착수 전 검수 17:08 KST, R2 승격 끝 약 17:17, 재해소 17:18~17:20(종료 코드 0), 대조·검사·테스트 끝 17:26.
- 캔버스 11장: 직접 기입(착수 전 검수 6항목 + 실행 중 멈춤 질문 Q1~Q3).

## 1. FY2025 승격(R1·R2)

| 파일 | 작업 경로(= 승격 뒤 공식) | 승격 전 공식(= 백업) |
|---|---|---|
| `raw_relations/ownership_2025.jsonl` | `6b21f45c…` (56,145줄) | `52c6fef2…` (48,857줄) |
| `.report.json` | `3045876f…` | `ff80e443…` |
| `.report.md` | `15788bdc…` | `0d7ec360…` |
| `manifests/ownership_2025.manifest.jsonl` | `0bed8161…` (8,046행) | `91c2ee40…` (8,046행) |
| `ownership_2025.manifest_summary.json` | `de56c936…` | `8f82276c…` |
| `.parts/` 항목 수 | 8,046 | 5,540 |

- R1: 위 10개 md5와 `.parts` 개수가 캔버스 값과 전부 일치(17:08 측정).
- R2 ①: 공식 6종을 `data/work/t54/backup_fy2025_ykn/`로 복사, md5 목록 `data/work/t54/backup_fy2025_ykn.md5`(5,545행) = 복사 전 공식 목록 `official_fy2025_before.md5` (`diff` 출력 0).
- R2 ②③: 공식 `.parts/`를 지우고 작업 경로 `.parts/`를 통째로 복사, 나머지 5종 복사. 승격 뒤 공식 목록 `official_fy2025_after.md5` = 작업 경로 목록 `work_fy2025e.md5`(8,051행, `diff` 출력 0), `.parts` 8,046개. `data/work/t53_fy2025e/`는 그대로 둠.

## 2. M1 해소 산출물 백업(R3)

`data/work/t54/backup_m1_resolved/`(목록 `backup_m1_resolved.md5` = 복사 전 공식 목록, `diff` 0):

| 파일 | md5 |
|---|---|
| `relations/ownership_2022.jsonl` | `6ab2a3f3…` (50,243) |
| `relations/ownership_2025.jsonl` | `ff695558…` (48,669) |
| `evidence/ownership_2022.jsonl` | `f20f6f73…` |
| `evidence/ownership_2025.jsonl` | `e0a1b413…` |
| `entities/unresolved.jsonl` | `7679cf3f…` (45,401) |
| `resolve_report.csv` | `c2aa1fb5…` |
| `resolve_exact_duplicates.csv` · `resolve_merged.csv` · `resolve_person_groups.csv` | `9e75fe32…` · `678fe671…` · `847108c4…` |
| `resolve_self_loops.csv` · `resolve_summary.json` · `resolve_summary.md` | `e36a96e9…` · `1ee079fe…` · `435986a3…` |

공식 `entities/dart_master.jsonl` `1ed68c03…`, `entities/dart_directory.jsonl` `6a4a0043…`, `evidence/dart_master.jsonl` `1f80afa5…` — 재해소 전후 동일(스테이징 출력이라 공식 파일은 안 바뀜). **단, 해소 CLI 출력에는 `dart_directory.jsonl`이 포함된다**(3장 R5 ③, 9장 Q1).

## 3. 재해소·M1 보존 대조·스테이징 검사(R4~R6)

### R4

`.venv/Scripts/python -m kgraph.resolve --in data/normalized/raw_relations --out data/work/t54/normalized` → **종료 코드 0**(로그 `data/work/t54/logs/resolve.log`, WARNING 0). 입력 5개(`.parts` 제외), `resolver_version` `0.2.3+ov.1368ddae+fz.master0.9/0.05`, `skipped_overrides` 없음. 원천 261,786행 → 관계 260,691, 자기 고리 버림 456, 합산 그룹 581(1,195행), 이상치 34, 완전 중복 버림 25, 개인 그룹 split 19·same_person 960·indistinct 10, 신규 엔터티 미해소·개인 53,515 + 이름표 8,734.

### R5 M1 보존 대조(JSON 비교, `data/work/t54/compare_m1.py` → `compare_m1.json`)

비교 규칙: 줄을 JSON으로 읽고, 나중에 추가된 null 기본값 키(`section_id`·`source_text_sha1`·`controlling_person_name`·`group_category`)는 값이 null이면 키 없음과 같게 본다(D-186 (4)). 이 규칙이 없으면 근거·엔터티 모든 줄이 "다름"으로 나온다(첫 실행 결과, 원인 = 모델 필드 추가뿐).

| 항목 | 결과 |
|---|---|
| ① FY2022 관계 | 백업 50,243 = 스테이징 50,243, 한쪽만 0·0, 내용 다름 0 (파일 md5도 `6ab2a3f3…`로 바이트 동일) |
| ① FY2022 근거 | 5,051 = 5,051, 한쪽만 0·0, 내용 다름 0 |
| ② FY2025 관계 | 백업 48,669개 전부 스테이징에 같은 내용(빠짐 0·다름 0). 추가 7,238개 전부 제출 법인 `corp_cls = E`(E 아닌 추가 0) |
| ② FY2025 근거 | 백업 5,076개 전부 같음. 추가 367개 전부 E 제출사(217사, 이 중 백업에 있던 제출사 0) |
| ③ 개인 그룹 `resolve_person_groups` | 백업 376행 전부 스테이징에 있고 `entity_ids`·판정 변화 0(스테이징 989행) |
| ③ `resolve_report` (역할·API·제출회사·원문명) | 백업 키 77,095개 전부 있음. 엔터티 집합이 다른 키 7개 — **7개 모두 백업 ID를 그대로 포함하고 새 연도 PER ID가 더해진 것**(예: `src·hyslrSttus·00184667·유석훈` 백업 `PER:6ccaba073852` → 스테이징 그 ID + 2개). M1 행의 ID 변화는 0(① ② 관계 끝점 비교로도 확인) |
| ③ `unresolved.jsonl` | 백업 45,401개 ID 전부 있음(빠짐 0). **표시 속성이 바뀐 엔터티 4,465개**: `aliases` 3,816, `name_ko` 1,101(전부 ORG). ID 불변 |
| 참고 `dart_directory.jsonl` | 공식 8,021개 전부 같은 내용, 스테이징 추가 713개 |

판정: **①② 차이 0, ③ 엔터티 ID 변화 0** → R5 정의상 통과. 다만 ③의 표시 속성 변화(Q2)와 `dart_directory` 추가(Q1)는 pm 판단이 필요하다고 보고 7687 쓰기 전에 멈췄다.

`name_ko` 변화 원인: 해소 CLI는 파일 순서대로 엔터티를 모으고 같은 ID면 첫 엔터티를 유지하며 별칭만 합친다(`_merge_entity`, 최대 5개). 입력 첫 파일이 FY2022 → FY2021로 바뀌어 미해소 이름의 대표 표기가 FY2021 원문으로 바뀌었다. 예 5행:

| entity_id | M1 `name_ko` | 스테이징 `name_ko` |
|---|---|---|
| `UNR:00110fa8def5` | 에스지아이 세미콘 첨단소재 투자조합 | 에스지아이세미콘첨단소재투자조합 |
| `UNR:00988d060893` | T&L EUROPEd.o.o | T&L EUROPE d.o.o |
| `UNR:009fb712454c` | 케이제이그린에너지 | 케이제이그린에너지(주) |
| `UNR:023f0c621424` | 에스케이에스 에코서비스 제일호 사모투자합자회사 | 에스케이에스에코서비스제일호사모투자합자회사 |
| `UNR:03221136a1a7` | 파인트리3호창업벤처전문사모투자합자회사 | 파인트리3호창업벤처전문사모투자 합자회사 |

### R6 스테이징 검사

| 연도 | 관계 | 근거 | 근거 참조 누락 | 자기 고리 | `valid_to` null | `share_class` OTHER | 최소 `disclosed_at` | 공식 `dart_directory`로 적재 시 끝점 없음 |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 2021 | 47,475 | 4,871 | 0 | 0 | 47,475 | 116 | 2021-05-10 | 451 |
| 2022 | 50,243 | 5,051 | 0 | 0 | 50,243 | 145 | 2022-04-26 | 0 |
| 2023 | 52,515 | 5,209 | 0 | 0 | 52,515 | 149 | 2023-04-13 | 191 |
| 2024 | 54,551 | 5,378 | 0 | 0 | 54,551 | 167 | 2024-04-11 | 265 |
| 2025 | 55,907 | 5,443 | 0 | 0 | 55,907 | 185 | 2025-04-14 | 216 |
| 합 | **260,691** | **25,952** | 0 | 0 | — | — | — | **1,123** |

- 같은 relation_id 중복(파일 간 포함) 0, 빈 `evidence_ids` 0, 미해소 엔터티 ID 중복 0. 스테이징 엔터티(마스터 + 스테이징 이름표 + 스테이징 미해소) 기준 끝점 누락 0.
- 해소율(5개 연도 합, `resolve_summary.md`): 이름 34.9%·끝점 37.4%(EXACT 24.8%·ALIAS 1.6%·FUZZY 0.0%·UNRESOLVED 44.2%·PERSON 29.3%, 끝점 기준). 연도별 분리 해소율은 CLI가 내지 않는다(요약은 5개 연도 합).
- FY2024 숫자형 `stock_knd`(티이엠씨 사업보고서 1건): 원천 단계에서 이미 `share_class = OTHER`로 매핑돼 있고 스테이징 관계 11개도 전부 OTHER로 남음(보정 안 함). 캔버스의 "12행"은 원천 F-03 리포트 행 수, 관계는 합산 뒤 11개.
- 열린 관계(`valid_to` null): 스테이징은 해소 단계라 전부 null — 종료일은 적재 때 `compute_valid_to`가 정한다(재분류 규칙은 범위 밖).
- 스테이징 md5 목록 `data/work/t54/staging.md5`(관계 `4eef16d2…`·`6ab2a3f3…`·`676e00d6…`·`1a6f167f…`·`f0cc9be6…`, 미해소 `0bbfe5dc…`, 이름표 `cf1d740e…`).

## 4. 해소 산출물 승격(R7) — **하지 않음**

`data/normalized/relations`·`evidence/ownership_*`·`unresolved.jsonl`·`resolve_*`는 M1 그대로다(공식 md5 = R3 기준). Q1 답에 따라 `dart_directory.jsonl` 포함 여부를 정해 승격한다.

## 5. 7687 재적재(R8) — **하지 않음**

7687 쓰기·읽기 0. 적재 전 스냅샷도 아직 측정하지 않았다(적재 직전에 잼). Q1을 (a)로 정해 승격하면 기대값은 다음과 같다(파일 기준 계산):

- Entity = 마스터 4,023 + 이름표 8,734 + 미해소·개인 53,515 = **66,272**(현재 57,445 = 4,023 + 8,021 + 45,401)
- Evidence = 마스터 근거 4,023 + 지분 근거 25,952 = **29,975**(현재 14,150)
- HOLDS_SHARES = **260,691**(FY2021 47,475·FY2022 50,243·FY2023 52,515·FY2024 54,551·FY2025 55,907), 현재 98,912 → MERGE라 옛 관계 잔존 없음이 기대(FY2022·FY2025 M1 관계 ID 전부 유지)

## 6. e2e(R9·R10·R11)

- R9 `tests/e2e/test_m1_demo.py`: `expected_coverage()` 추가 — `data/normalized/entities/dart_master.jsonl`의 `market` ∈ {KOSPI, KOSDAQ, KONEX} 수, `relations/ownership_*.jsonl` 줄 수 합, 관계 `basis_date` 연도 집합을 계산하고 파일이 없으면 이유 있는 skip. `test_demo_1_coverage`는 같음 비교 2개 + 연도 집합 ⊆ 비교. 숫자 리터럴 `2_770`·`98_912` 제거(`grep` 0). 현재(M1) 파일로 계산하면 `(2770, 98912, {'2022','2025'})` — 옛 고정값과 같음.
- R10 `tests/e2e/test_p1_pages.py`: `assert filtered` 1줄 추가(`grep` 1건).
- R11 실행: **하지 않음**(재적재 전). `KGRAPH_E2E` 없이 수집만: 11 skipped.

## 7. M1 골든(R12) — 하지 않음

## 8. README(R13)

- ② 처음부터 수집·적재 표만 반영: 2단계 칸 "수집 전 추정: 2·3단계 합계 약 12,500회(최악 13,586)", 3단계 칸 "2026-12-02 하루 누적 11,941회(`dart_usage.json`, 단계별 분리 미확인)", 행 3-1 FY2024(`--daily-cap 16092`, 6,929회)·3-2 FY2023(6,845회)·3-3 FY2021(`--daily-cap 10552`, 6,663회) 추가(T-53 보고서 실측 `network_calls`). `git diff --stat README.md` = 7줄(+5 −2), 이 표 hunk 하나.
- ①③④(현재 적재본 수치·데모 3 시간·적재 범위)는 재적재 뒤.

## 9. 테스트·남은 문제·pm 질문

### 테스트(캔버스 10장 8)

- `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → **4 failed, 1,336 passed, 11 skipped, 280 deselected**(118s, 로그 `data/work/t54/logs/pytest_nondb.log`).
  - 3건은 **R2 승격 때문**(FY2025 M1 원천 고정값): `tests/ingest/test_ownership_qa.py::test_real_row_counts_and_report_consistency[2025-48857]`(지금 56,145), `::test_real_regenerated_numbers[2025-2-67-8]`(지금 `reports_without_largest` 4·`largest_inferred_reports` 81·미매핑 stock_knd 8), `tests/ingest/test_ownership_d80.py::test_regenerated_report_matches_architect_recalc[2025-2-16]`(지금 `reports_without_largest` 4). 둘 다 `tests/**` 읽기만이라 고치지 않음.
  - 1건은 **이 작업과 무관**: `tests/eval/test_extraction_gold_qa.py::test_no_real_gold_dir_created` — `eval/extraction_gold/`가 17:15에 생김(동시 진행 중인 T-74 GPT 미추적 산출물).
- `tests/common/test_config_qa.py` → 56 passed.

### pm 질문(캔버스 11장에도 기입)

- **Q1 `dart_directory.jsonl`**: 해소 CLI 출력에 `entities/dart_directory.jsonl`이 있다(스테이징 8,734 = 공식 8,021 전부 동일 + 신규 713). 승격하지 않으면 1,123개 관계가 끝점 없음으로 rejected(R8 ③ 위반). 제안 (a) R3 백업에 공식 `dart_directory.jsonl`을 더하고 R7 승격 목록·5장 소유 파일에 넣는다(기존 8,021개 내용 불변 확인됨). (b) 넣지 않으면 R8 ③ 완료 조건을 바꿔야 한다.
- **Q2 미해소 엔터티 표시 속성**: ID 변화는 0이지만 4,465개(`name_ko` 1,101·`aliases` 3,816)가 MERGE로 7687 값이 바뀐다(검색 문자열 포함). 해소 규칙 변경 없이 입력 연도가 늘어서 생기는 결과. 수용하면 그대로 진행, 수용하지 않으면 해소 규칙(대표 표기 선택) 변경 = 별도 작업.
- **Q3 실데이터 고정값 테스트 3건**: R2로 실패. 기대값 갱신(FY2025 병합본 값) 담당 지정 필요(완료 조건 8 "실패 0"은 이것 없이 못 맞춤).

### 재개 방법(답을 받으면)

현재 상태 그대로 이어서 R7(스테이징 → 공식 복사, md5 = `staging.md5`) → 7687 알림 시작 줄 → R8 → 8010 → R11·R12 → README ①③④ → 알림 종료 줄. 되돌리기가 필요하면 `backup_fy2025_ykn/`(R2)·`backup_m1_resolved/`(R3)로 복원.

### 생성·변경 파일

- 추적 변경: `docs/specs/T-54.md`(11장만), `tests/e2e/test_m1_demo.py`, `tests/e2e/test_p1_pages.py`, `README.md`(R13 ② 표 1곳), 새 `docs/reports/t54_report.md`.
- `data/`(git 제외): 공식 FY2025 원천 6종 교체(R2), `data/work/t54/`(백업 2종·md5 목록 6개·스테이징 `normalized/`·`compare_m1.py`·`compare_m1.json`·`logs/`).
- `src/`·`config/`·`ontology/` 변경 0. 커밋 없음. 다른 작업 파일(`docs/specs/T-74.md`, T-74 미추적 파일)은 건드리지 않음.
