# T-81a 보고서 — M2 2차 재적재: 정형(FTC 집단·소속 + 재무) 7687 적재

- 작업: T-81a / 담당: integrator / 캔버스: `docs/specs/T-81a.md`(확정, D-369) / 작성 시작: 2026-12-24
- 진행 상태: **완료 — review 요청 (2026-12-25 재개, D-370 (4))**. 적재 A·B rejected 0, 적재 뒤 수 = R6 기대값 전부, valid_to = R7, e2e 20 passed·skip 0, M1 골든 20/20, 비DB 테스트 실패 0. **SC-05 트리거**(적재 뒤 p95 노출 6,847 ms·경로 14,321 ms > 2,000 ms, 적재 전부터 초과 — 7장) → pm 최적화 작업 생성 대상(D-210 (2)).
- 이력: 2026-12-24 20:13 중단(7687 쓰기 0건, 원인 = PC 소켓 고장, D-370 판정) → 2026-12-25 14:30 재개. 12-24 기록은 각 장에 그대로 두고 재개 내용을 덧붙였다.

## 1. 입력 md5 표 (R1)

명령: `md5sum <파일>`·`wc -l < <파일>`(Git Bash, 2026-12-24 19:4x). 원자료 `data/work/t81a/r1_md5_wc.txt`.

| 파일 | 줄(측정) | 줄(캔버스 3장) | md5(측정) | 3장과 |
|---|---|---|---|---|
| `data/normalized/ftc/entities/ftc.jsonl` | 4,878 | 4,878 | `09a4827318be4c370f6247f7b9deed69` | 같음 |
| `data/normalized/ftc/relations/ftc.jsonl` | 18,732 | 18,732 | `252933b941f38e93d53f439094becf01` | 같음 |
| `data/normalized/ftc/evidence/ftc.jsonl` | 18,732 | 18,732 | `023b15dff5e76e1c53be6483b1e8d23f` | 같음 |
| `data/normalized/ftc/manifests/ftc.jsonl` | 517 | 517 | `0995fd0303b6f2f1d0a50656955a2eb4` | 같음 |
| `data/normalized/ftc/summary.json` | (36) | - | `b09beb259c4b389396433d3837f9aa64` | 같음 |
| `data/normalized/ftc/report.json` | (25) | - | `9078bcd7af4df66ad69d3c314e27bde9` | 같음 |
| `data/normalized/financials/key_accounts_2021.jsonl` | 13,585 | 13,585 | `6334c677176525c0aaca6c2cc150f5c7` | 같음 |
| `data/normalized/financials/key_accounts_2022.jsonl` | 14,028 | 14,028 | `0a1b7b1a236aa0a61539cac87dd255fa` | 같음 |
| `data/normalized/financials/key_accounts_2023.jsonl` | 15,683 | 15,683 | `cead68910596a03fa63f0464acaf95ff` | 같음 |
| `data/normalized/financials/key_accounts_2024.jsonl` | 16,270 | 16,270 | `0a051ab5a7c1793ec32e144abfcb5bca` | 같음 |
| `data/normalized/financials/key_accounts_2025.jsonl` | 16,452 | 16,452 | `7d18c4642f2c7d333ac524a0b5bc9e15` | 같음 |
| `data/normalized/evidence/key_accounts_2021.jsonl` | 2,281 | 2,281 | `fd6025e90ebb10d5cbda48fb8bed5f7c` | 같음 |
| `data/normalized/evidence/key_accounts_2022.jsonl` | 2,356 | 2,356 | `1a1711f0ca35b174b30be1069747170f` | 같음 |
| `data/normalized/evidence/key_accounts_2023.jsonl` | 2,646 | 2,646 | `b25c3b8f54a458987b64ed50a4b7d785` | 같음 |
| `data/normalized/evidence/key_accounts_2024.jsonl` | 2,737 | 2,737 | `72c033cd6b2e3de6d21ca2e3293a38d7` | 같음 |
| `data/normalized/evidence/key_accounts_2025.jsonl` | 2,767 | 2,767 | `e9639eb19c419d322d0f54a877e8eb12` | 같음 |
| `data/normalized/universe/m2_universe.json` | `companies` 455(중복 0) | 455사 | `445748138637201b4b3e15b41d27501b` | 같음 |
| `config/hub_nodes.yaml` | `hubs` 58(파일 186줄) | 58 | `aad81870b56d4fc7ddee5f6502cadbc8` | 같음 |

- 결과: **18/18 일치**. 3장 허브 행의 "58"은 파일 줄 수가 아니라 `hubs` 항목 수이며 yaml 파싱으로 58을 확인했다.
- 보조 확인: FTC 엔터티 GROUP 109·ORG 4,769(그중 `UNR:` 717), FTC 관계 전부 MEMBER_OF_GROUP·STRUCTURED_API — 3장 주석과 같음.
- 적재 코드 커밋(`git log -1 --format=%h`): `store/load.py` 2b098c1, `store/loader.py` 2b098c1, `store/schema.py` ea39c5d, `query/service.py` 5c54476, `query/paths.py` b8a96f1 — 3장과 같음.
- `data/normalized/` 아래 `llm_*` 파일·`extraction_activities/` 폴더: 0건(`find`).
- **재개 재확인(2026-12-25 14:30, D-370 (4))**: 18개 파일 md5·줄 수 다시 측정 → 12-24 원자료와 `diff` 차이 0(원자료 `data/work/t81a/r1_md5_wc_20261225.txt`). 코드 커밋 5개 같음(`load.py`·`loader.py` 2b098c1, `schema.py` ea39c5d, `service.py` 5c54476, `paths.py` b8a96f1), `src/kgraph/store`·`query` 미커밋 변경 0. `llm_*`·`extraction_activities/` 0건.

## 2. 오프라인 검사 (R2)

스크립트 `data/work/t81a/r2_offline_check.py`, 실행 `.venv/Scripts/python.exe -I data/work/t81a/r2_offline_check.py <저장소 루트>`(7687 접속 0). 결과 `data/work/t81a/r2_result.json`, 표준 출력 `data/work/t81a/r2_stdout.log`.

| # | 검사 | 측정 | 기대(캔버스 R2) | 판정 |
|---|---|---|---|---|
| ① | FTC 관계 수 / 끝점이 `entities/` 3파일 ∪ `ftc/entities/ftc.jsonl`에 없는 수 | 18,732 / **0** | 18,732 / 0 | 같음 |
| ② | FTC 관계 근거 참조 누락(빈 `evidence_ids` 0 포함) / relation_id 중복 | **0** / **0** | 0 / 0 | 같음 |
| ③ | 재무 사실 수 / entity_id가 `entities/` 3파일에 없는 수 / 근거 참조(`evidence/key_accounts_*`) 누락 / fact_id 중복 | 76,018 / **0** / **0** / **0** | 76,018 / 0 / 0 / 0 | 같음 |
| ④ | 새 근거 ID(FTC 18,732·재무 12,787)와 기존 근거 29,975의 겹침 | FTC∩기존 **0**, 재무∩기존 **0**(FTC∩재무 0) | 0 | 같음 |
| ⑤ | FTC 엔터티 4,878 중 기존 엔터티 ID와 겹침 | **2,210** = `dart_directory` 1,919 + `unresolved` 291 (+`dart_master` 0) | 2,210 = 1,919 + 291 | 같음 |
| ⑤ | 겹친 행 중 속성이 다른 수 | `unresolved` `name_ko` **94**·`aliases` **183**(그 밖 필드 차이 0, 둘 중 하나라도 다른 행 228), `dart_directory` **0** | 94·183, 0 | 같음 |
| ⑥ | 유니버스 455사 중 연도별 재무 사실 없는 회사 | 2021 **64**·2022 **55**·2023 **17**·2024 **10**·2025 **8** | 64·55·17·10·8 | 같음 |

- 결과: **R2 ①~⑥ 전부 기대값과 같음** → 멈춤 조건 없음.
- 보조 값(R3·R6 대조용):
  - 기존 엔터티 ID 66,272(파일별 중복 0, 파일 간 겹침 0) = R3 ① 기준 Entity 66,272. 기존 근거 29,975(`dart_master` 4,023 + `ownership_2021~2025` 25,952, 중복 0) = R3 ① 기준 Evidence 29,975.
  - 새로 생길 FTC 엔터티 2,668 = GROUP 109 + ORG 2,559(이름표형 2,133 + `UNR:` 426) — R3 ② 기대와 같음.
  - FTC 관계 기준일별: 2021-05-01 2,612·2022 2,886·2023 3,076·2024 3,318·2025 3,301·2026-05-01 3,539 — R6 기대와 같음.
  - 재무 사실 연도별 13,585·14,028·15,683·16,270·16,452, 재무 근거 12,787(중복 0) — R6 기대와 같음.
  - 두산밥캣(`01032486`) 재무 사실 연도: 2021·2022만 — R8 ⑤ "자료 없음"(FY2025 빈 목록, FY2021 비어 있지 않음) 전제와 같음.
  - 참고: 재무 사실의 entity_id 중 유니버스 455사 밖 회사가 2,480곳이다(재무 수집 범위가 유니버스보다 넓음). 캔버스 검사 항목이 아니며 ③(entity_id가 `entities/`에 있음)은 충족하므로 정보로만 적는다.

## 3. 적재 전 7687 수·백업 (R3)

19:57 사용 알림 시작 줄 기록(사용자 알림 19:44·확인 19:56) 뒤 측정했다. 스크립트 `data/work/t81a/db_snapshot.py before`(READ 세션, 7687 아닌 URI 거부). 결과 `data/work/t81a/snapshot_before.json`(md5 `e1f2f9460c44ec9d75ebb0d544b84111`), 로그 `snapshot_before.log`.

| ① 항목 | 측정 | 기준(R3 ①) | 판정 |
|---|---|---|---|
| Entity | 66,272 | 66,272 | 같음 |
| Evidence | 29,975 | 29,975 | 같음 |
| `:Listed` / `:Hub` | 2,770 / 58 | 2,770 / 58 | 같음 |
| `:FinancialFact` / `:BusinessGroup` / `:ExtractionActivity` | 0 / 0 / 0 | 0 / 0 / 0 | 같음 |
| 관계 유형 | HOLDS_SHARES 260,691만 | 260,691, 그 밖 0 | 같음 |
| HOLDS_SHARES `valid_to` 있음 | 203,397 | 203,397 | 같음 |
| 제약 / 인덱스(LOOKUP 제외) | 9 / 16 | 9 / 16 | 같음 |
| LLM 유형·`method='LLM'` 관계 | 0 | (0) | - |

- ② 겹침 2,210개 ID: 7687에 **2,210개 모두 있음**. 새 FTC 엔터티 2,668개: 7687에 **0개**(없음). 같은 방식으로 새 근거 31,519 · MEMBER_OF_GROUP relation_id 18,732 · fact_id 76,018도 7687에 0개임을 확인했다.
- HOLDS_SHARES `valid_to` 분포(기준연도별 전체/닫힘): 2021 47,475/47,116 · 2022 50,243/49,991 · 2023 52,515/52,131 · 2024 54,551/54,048 · 2025 55,907/111.
- ③ 백업 `data/work/t81a/backup/`(`MD5SUMS.txt`):

| 파일 | 내용 | md5 |
|---|---|---|
| `overlap_nodes_before.json` | 겹침 2,210개 노드의 레이블·속성 전체 | `c0230a6f93b3ae374a753b329acdab0f` |
| `coverage_before.json` | `coverage()`와 같은 질의(READ 세션) | `e97992fe9c6ab2db39b5c5f6d06e21cb` |
| `holds_shares_valid_to_before.json` | HOLDS_SHARES 연도별 전체·닫힘 | `251d772a67671e58688aa9adc23cbe7e` |
| `new_entity_ids.txt` | 새 엔터티 2,668 | `d7e8e2f93d81735d6b0fa4fdf1c93734` |
| `new_evidence_ids.txt` | 새 근거 31,519 | `8d2b8756bc37b19d3e5f2eac80369888` |
| `new_member_of_group_relation_ids.txt` | MEMBER_OF_GROUP 18,732 | `a21dd6fb8508ef0ee6676d78ef06ede1` |
| `new_financial_fact_ids.txt` | FinancialFact 76,018 | `2a4b9dd7bbcdcfeb8de27768973f11bd` |

- 판정: **R3 ①·② 기준값과 같음, ③ 백업 완료.** 단, 적재는 일어나지 않았다(4장). 재개할 때는 R3 ①을 다시 읽어 이 값과 같은지 확인하고, 같으면 이 백업을 그대로 쓸 수 있다.
- **재개 재측정(2026-12-25 14:31:16~14:31:34, D-370 (4))**: 백업을 다시 쓰지 않는 읽기 전용 스크립트 `data/work/t81a/r3_recheck.py`(READ 세션, 7687 아닌 URI 거부) → `r3_recheck_20261225.json`(md5 `057a1ddbb8c7187a664ccf57de4537e7`). Entity 66,272·Evidence 29,975·`:Listed` 2,770·`:Hub` 58·FinancialFact/BusinessGroup/ExtractionActivity 0·관계 HOLDS_SHARES 260,691만(MEMBER_OF_GROUP 0)·닫힘 203,397·제약 9·인덱스 16·LLM 0 → **12-24 값과 전부 같음**. HOLDS_SHARES 연도별 분포 = 백업 같음, 겹침 2,210 노드 모두 있고 속성이 `overlap_nodes_before.json`과 차이 0, 새 엔터티·근거·fact_id 7687에 0. 백업 7개 `md5sum -c` 7/7 OK(`MD5SUMS.txt`가 CRLF라 `tr -d '\r'` 뒤 확인). → **기존 백업 재사용, 새 백업 없음**.

## 4. 적재 A·B 결과·적재 뒤 수·valid_to (R5~R7)

### 4.1 2026-12-24 중단 기록 (참고, 쓰기 0건)

| 시각 | 단계 | 결과 |
|---|---|---|
| 20:06:48~20:06:52 | 실행 A 1회차 | exit 1, `ServiceUnavailable`(IPv6 ::1 WinError 10061 / IPv4 127.0.0.1 WinError 10014), 실패 지점 `run_all` → `ensure_schema` → `_fulltext_analyzer`(첫 질의, 쓰기 전). 로그 `load_A_attempt1_connfail.stderr.log` |
| 20:07 | 읽기 확인 | Entity 66,272 · Evidence 29,975 · MEMBER_OF_GROUP 0 → 변화 없음 |
| 20:08:11~20:08:16 | 실행 A 2회차 | 같은 오류·같은 지점. 로그는 재개 때 `load_A_attempt2_connfail.stderr.log`로 이름 바꿔 보존(D-370 (4)) |
| 20:09~20:13 | 접속 확인 6회 | 6/6 실패, 컨테이너 healthy |

- **원인 바로잡음(D-370 (1))**: 당시 "Docker 포트 전달 이상 의심"으로 적었으나, pm 판정은 **PC 소켓 고장**(오케스트레이터 socketpair 200/200 실패, D-357과 같은 증상)이다. 반려·QA FAIL 아님, 환경 실패 1회. 12-25 사용자가 보안 프로그램을 제거해 회복(오케스트레이터 14:29 시험: socketpair 200회 실패 0, 7687 TCP 20/20, 컨테이너 3개 healthy).

### 4.2 2026-12-25 재개 적재

| 실행 | 명령 | 시각 | exit | 결과(`load_*.json`) |
|---|---|---|---|---|
| A (FTC) | `.venv/Scripts/python -m kgraph.store.load --all --input-dir data/normalized/ftc --ftc-manifest data/normalized/ftc/manifests/ftc.jsonl` | 14:38:08~14:39:16 (1분 8초) | 0 | 엔터티 inserted 2,668·updated 2,210·rejected 0 / 근거 18,732·0·0 / 추출 활동 0·0·0 / 관계 18,732·0·0 / valid_to closed 15,193·opened 0·unchanged 264,230 / 허브 58·missing 0 |
| B (정형 전체 + 재무) | `.venv/Scripts/python -m kgraph.store.load --all --ftc-manifest data/normalized/ftc/manifests/ftc.jsonl` | 14:39:29~15:58:06 (**78분 37초**) | 0 | 엔터티 0·66,272·0 / 근거 12,787·29,975·0 / 추출 활동 0·0·0 / 관계 0·260,691·0 / **재무 76,018·0·0** / valid_to closed 0·opened 0·unchanged 279,423 / 허브 58·missing 0 |

- 원자료: `load_A.json`(md5 `f9a82beb1bbad3176187fec371308fd4`), `load_B.json`(md5 `bc2e41c6ad3159aabc645a8722d49e64`), 표준 오류 `load_A.stderr.log`·`load_B.stderr.log`(각 690바이트 — Neo4j "label does not exist" 경고 1건뿐), 시각 `load_times.txt`. 두 실행 모두 **모든 단계 rejected 0**. 실행 A는 1회만 실행했다(재시도 없음). 소켓·접속 오류 0.
- **실행 B가 느렸던 이유(관찰, 결함 보고 9장·11장)**: 재무 적재 중 7687 읽기로 FinancialFact 수를 몇 번 봤다(14:53 30,000 → 15:08 42,000 → 15:38 64,000 → 15:53 74,000). 적재된 수가 늘수록 느려졌다. `loader.py` `load_financials`의 `OPTIONAL MATCH (legacy:FinancialFact {entity_id, fiscal_year, account, fs_div}) WHERE legacy.fact_id IS NULL`에 쓸 인덱스가 없다(FinancialFact 제약·인덱스는 `fact_id`뿐). 그래서 행마다 FinancialFact 전체를 훑는 것으로 보인다(제곱에 비례). 결과는 정상이고 코드는 고치지 않았다(캔버스 5장). 캔버스 8장 예상(적재 5~10분)보다 약 70분 길어 7687 점유가 1시간 46분이 됐다(14:30~16:16).

### 4.3 적재 뒤 수 (R6) — `data/work/t81a/db_snapshot.py after`(READ), `snapshot_after.json`(md5 `7abd13cb925c356ccf28eb738d809863`), `coverage_after.json`(md5 `f74efc22d4e4e908fdef6d570650318b`)

| 항목 | 기대(R6, D-369 (2)) | 실제 | 판정 |
|---|---|---|---|
| Entity | 68,940 | 68,940 | 같음 |
| `:BusinessGroup` | 109 | 109(`kind` 전부 GROUP) | 같음 |
| `:Listed` / `:Hub` | 2,770 / 58 | 2,770 / 58 | 같음 |
| Evidence | 61,494 | 61,494 | 같음 |
| `:FinancialFact`(연도별) | 76,018 (13,585·14,028·15,683·16,270·16,452) | 76,018 (13,585·14,028·15,683·16,270·16,452) | 같음 |
| `FACT_OF` | 76,018 | 76,018 (FACT_OF가 1개가 아닌 사실 0) | 같음 |
| `:ExtractionActivity` | 0 | 0 | 같음 |
| HOLDS_SHARES (닫힘) | 260,691 (203,397) | 260,691 (203,397) | 같음 |
| MEMBER_OF_GROUP | 18,732 | 18,732(method 전부 STRUCTURED_API) | 같음 |
| 관계 유형 전체 | HOLDS_SHARES·MEMBER_OF_GROUP·FACT_OF만 | FACT_OF 76,018·HOLDS_SHARES 260,691·MEMBER_OF_GROUP 18,732 | 같음 |
| GUARANTEES·SUPPLIES_TO·CREDIT_ENHANCEMENT·`method='LLM'` | 0 | 0 | 같음 |
| 제약 / 인덱스(LOOKUP 제외) | 9 / 16 | 9 / 16 | 같음 |
| 새로 생길 ID 4종(백업 목록)이 7687에 있음 | 2,668·31,519·18,732·76,018 | 2,668·31,519·18,732·76,018 | 같음 |

- DB 수가 기대보다 큰 항목 없음(잔존·중복 0).
- **표시 속성 보존(AC6)**: 겹침 `unresolved` 291개 노드의 `name_ko`·`aliases`가 `unresolved.jsonl`과 다른 수 **0**, 백업과 속성 전체 차이 **0**. 겹침 `dart_directory` 1,919개 노드 속성이 백업과 다른 수 **0**. 즉 실행 A가 바꾼 표시 속성을 실행 B가 T-54 값으로 되돌렸다(D-369 (1)).

### 4.4 valid_to (R7)

| 기준일 | 관계 수(기대) | 닫힘 | `valid_to` 값 |
|---|---|---|---|
| 2021-05-01 | 2,612 (2,612) | 2,612 | 2022-05-01 하나 |
| 2022-05-01 | 2,886 (2,886) | 2,886 | 2023-05-01 하나 |
| 2023-05-01 | 3,076 (3,076) | 3,076 | 2024-05-01 하나 |
| 2024-05-01 | 3,318 (3,318) | 3,318 | 2025-05-01 하나 |
| 2025-05-01 | 3,301 (3,301) | 3,301 | 2026-05-01 하나 |
| 2026-05-01 | 3,539 (3,539) | 0 | 없음 |

- MEMBER_OF_GROUP 닫힘 **15,193**(= 다음 지정년월 1일)·열림 **3,539**. 근거 연결 누락(`evidence_ids[0]`의 Evidence 없음) 0.
- HOLDS_SHARES 연도별 전체·닫힘 = R3 ③ 백업과 **같음**(2021 47,475/47,116 · 2022 50,243/49,991 · 2023 52,515/52,131 · 2024 54,551/54,048 · 2025 55,907/111). 실행 B의 valid_to는 closed 0·opened 0으로 지분 결과를 바꾸지 않았다.

## 5. e2e 변경 요약 (R8)

- 새 파일 `tests/e2e/test_m2_structured.py`(테스트 9개, md5 `8402d1f880fc34813c7c6671a707f5b2`). 12-24 작성분을 그대로 실행했다(재개 때 수정 없음). 기존 e2e 3파일은 고치지 않았다.
- 단언: ① `/meta/coverage`의 MEMBER_OF_GROUP 수 = `ftc/relations/*.jsonl` 줄 수, GROUP 수 = FTC 엔터티 파일의 `kind=GROUP` 수, `financial_facts` = `financials/*.jsonl` 줄 수 ② LLM 3개 유형이 0이거나 없음, `by_method`에 `/LLM` 키 없음(D-367 (2) Q-2 주석 — T-81b에서 갱신) ③ MEMBER_OF_GROUP 기준일별 `valid_to` 분포 = 매니페스트(OK·EMPTY)로 계산한 "다음 지정년월 1일"(7687 READ 질의) ④ `/entities/GRP:K1000032`의 kind·group_category·controlling_person_name·name_ko = 파일 값, 삼성전자 `relations?rel_types=MEMBER_OF_GROUP`에 GRP:K1000032 끝점과 근거 ID ⑤ 두산밥캣(01032486) `get_financials(years=[파일 최신 연도 = 2025])` = 빈 목록, `[파일 최초 연도 = 2021]`은 비어 있지 않음(파일 전제도 단언) ⑥ **양성 1건 = 삼성전자(00126380, 유니버스 회사)** — 최근 3개 회계연도(FY2023~2025) `get_financials`가 모두 비어 있지 않고 계정 집합이 파일과 같으며 근거 ID 있음. 기대값 숫자 리터럴 없음.
- QA 확인점: (a) 모듈 수준 `KGRAPH_E2E=1` skip 조건은 기존 e2e 3파일과 같은 관례(없으면 비DB 실행이 8010 없이 실패). AC7 실행에서는 skip 0. 파일별 skip은 "입력 파일 없음"뿐. (b) `tests/conftest.py` 자동 격리 fixture가 테스트마다 NEO4J_* 환경변수와 `.env`를 끄므로, 7687 READ 접속은 `kgraph.common.config.Settings(_env_file=<루트>/.env)`로 명시해 만든다(값 출력 없음, 7687 아닌 URI면 단언 실패).

## 6. e2e·M1 골든 결과 (R10)

| 검사 | 명령 | 시각 | 결과 |
|---|---|---|---|
| 8010 기동 | `.venv/Scripts/python -m uvicorn kgraph.api.main:app --host 127.0.0.1 --port 8010` | 15:59:04~16:01:35 | `/health` `{"status":"ok","graph":"ok"}`. 끝난 뒤 직접 띄운 프로세스만 종료, 8010 LISTEN 없음 확인 |
| e2e | `KGRAPH_E2E=1 .venv/Scripts/python -m pytest -q tests/e2e -p no:cacheprovider -rs` | 15:59:24~16:00:43 | **20 passed in 73.98s, skip 0, 실패 0**(c1 3·m1 6·m2 9·p1 2). 로그 `e2e_pytest.log` |
| M1 골든 | `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --verified-receipts eval/cq_golden/receipts_verified.txt --report data/work/t81a/cq_golden_m1.md` | 16:00:48~16:01:25 | **20/20 passed**, exit 0. 리포트 `cq_golden_m1.md`(md5 `e40ff516967a7594ac65b6cd4c223f9c`) |

- 비DB 테스트(AC10): `.venv/Scripts/python.exe -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` (14:58:46~15:06:43) → **1856 passed, 20 skipped, 331 deselected, 1 xfailed, 실패 0**. 로그 `nondb_pytest.log`. 기준선(1833 passed·11 skipped·330 deselected)과 차이는 작업 트리의 T-105 미커밋 테스트(`tests/api/test_api_financials*.py`, `tests/api/test_api.py` 변경)와 e2e 모듈 skip(m2 9개)으로 보인다. passed 수는 기준이 아니다(D-196).
- 참고: 8010은 작업 트리의 `src/kgraph/api/main.py`를 읽는다. 이 파일에는 T-105의 미커밋 변경(재무 라우트 추가)이 있었다. 기존 라우트를 쓰는 e2e·골든에는 영향이 없었다(전부 통과). T-81a는 이 파일을 건드리지 않았다.

## 7. SC-05 전후 (R4·R9)

스크립트 `data/work/t81a/sc05_perf.py`(T-55 QA 방식: 표본 `eval/reports/t38a_samples_20261204_post_t45_t38a.json` 노출 50·경로 50, `PathFinder` 기본 인자 — 노출 3홉·경로 4홉·as_of 없음·`rel_types` 생략(MEMBER_OF_GROUP 제외 단언), 호출마다 새 `PathFinder`, READ 세션, 전 표본 워밍업 1회 뒤 3회 측정, 표본별 3회 중앙값, p95 = 48번째). 재개 때 스크립트 수정 없음.

| 측정 | 대상 | p50 ms | **p95 ms** | max ms | 2초 초과(50개 중) | 회차별 p95 |
|---|---|---|---|---|---|---|
| 적재 전 R4 (12-25 14:31:42~14:36:05) | 노출 | 52.2 | **2,075.0** | 5,884.2 | 4 | 2,739.6 / 1,736.0 / 2,241.5 |
| 적재 전 R4 | 경로 | 114.7 | **3,853.2** | 14,464.6 | 5 | 3,853.2 / 5,398.6 / 3,116.0 |
| 적재 뒤 R9 (12-25 16:01:39~16:13:08) | 노출 | 191.8 | **6,847.3** | 14,893.9 | 8 | 7,090.7 / 3,487.4 / 6,847.3 |
| 적재 뒤 R9 | 경로 | 288.5 | **14,321.4** | 38,282.2 | 8 | 15,513.5 / 12,598.6 / 14,321.4 |

- 원자료: `sc05_before.json`(md5 `fc09157cd272c7ecb7bf3154afef3aea`), `sc05_after.json`(md5 `b641588169609e4685f480392b634ef0`), 로그 `sc05_{before,after}.log`. 12-24 무효 측정(D-370 (3))은 `sc05_before_void_20261224.json`(md5 `4aacb73c942659141c2ec08d4bf1de38`)·`.log`로 이름을 바꿔 보존했다.
- **트리거: 예**(D-210 (2)) — 적재 뒤 노출·경로 p95 모두 2,000 ms 초과. **적재 전부터 초과**(노출 2,075·경로 3,853, D-370 (3) "적재 전부터 초과" 경우)였고, 적재 뒤 노출 3.3배·경로 3.7배로 더 느려졌다. pm이 최적화 작업 생성·M1 SC-05 회귀 여부를 판정한다.
- 결과 수(1회차 표본별 결과 개수)는 적재 전후 **100개 표본 모두 같다**(노출·경로, truncated 0). 탐색 결과는 바뀌지 않고 시간만 늘었다. 느린 표본은 전후가 같다(노출 표본 12·3·6, 경로 표본 0·44·23).
- 원인 추정(확인 안 함, 최적화 작업 입력): 기본 탐색 유형이 MEMBER_OF_GROUP을 빼도, 엔터티 노드에 MEMBER_OF_GROUP·FACT_OF 관계가 붙었다. 그래서 확장 때 관계를 거르는 비용이 늘었을 수 있다. 또 실행 B가 엔터티 66,272개와 HOLDS_SHARES 260,691개를 다시 썼고 FinancialFact 76,018개가 늘어 페이지 캐시 상태가 바뀌었을 수 있다. 측정 중 다른 작업의 7687 사용은 없었다. 같은 PC에서 다른 작업(T-105 QA 등)이 돌았는지는 확인하지 않았다.
- 12-24 기준 참고: 같은 그래프의 T-55 QA 노출 p95 1,561 ms(D-208 (3)). 오늘 적재 전 R4(노출 2,075 ms)도 그보다 느리다.

### 7.1 깨끗한 조건 재측정 (2026-12-25)

D-374 (4) 선택지 (다), 사용자 확인 16:43. 위 표의 값은 고치지 않고 덧붙인다. 7687 **읽기만**(스크립트의 쓰기 키워드 차단 + READ 세션 그대로), 쓰기·인덱스·설정 변경·재시작 0.

- **조건**(16:43:59~16:45:11에 기록): `docker ps` 컨테이너 3개 `kgraph-neo4j`(7687)·`kgraph-neo4j-test`(7688)·`kgraph-neo4j-demo-1`(포트 공개 없음) 모두 Up 3 hours (healthy), `kgraph-neo4j` 시작 시각 2026-12-25 13:32:22 KST(재부팅 뒤 그대로, 재시작 안 함). `kgraph-neo4j` 메모리 상한 4 GiB, 환경 변수 heap 초기 1G·최대 2G·pagecache 1G(읽기만, 변경 없음). 사용 메모리 약 2.1~2.3 GiB. 7687 읽기 접속 확인(HOLDS_SHARES 260,691). `.venv` `socket.socketpair()` 200회 실패 0. 측정 중 python 프로세스는 이 측정 하나뿐(`.venv` 런처와 그 자식 1개), node 프로세스 0. 다른 에이전트·작업·Codex 7687 사용 없음(오케스트레이터 알림 16:44).
- **관찰(원인 확인 안 함)**: `docker stats --no-stream` 표본에서 측정 전후에 세 컨테이너 CPU가 가끔 크게 튀었다. 측정 시작 전 `kgraph-neo4j` 190%, `kgraph-neo4j-test` 289~295%, `kgraph-neo4j-demo-1` 217~249%였고, 그 사이 표본은 1~2%였다. 측정이 끝난 뒤(16:50:46)에도 `kgraph-neo4j`가 239%였다. 우리 쪽에서 7688·demo 컨테이너에 접속한 프로세스는 없다. 그래서 같은 PC에서 컨테이너가 CPU를 다투는 교란이 완전히 없다고는 말할 수 없다.
- **방법**: `sc05_perf.py`를 고치지 않고 태그만 바꿔 실행했다(`.venv/Scripts/python.exe -I data/work/t81a/sc05_perf.py <repo_root> after_clean`). 표본·방법은 R4·R9와 같다(전 표본 워밍업 1회 → 3회 측정 → 표본별 중앙값, p95 = 48번째). 워밍업 1회 구간은 스크립트가 원래 `exposure_warmup`·`paths_warmup`에 따로 기록하므로 래퍼는 필요 없었다. 실행 16:45:01~16:50:45(5분 44초), exit 0, 소켓·접속 오류 0.

| 측정 | 대상 | p50 ms | **p95 ms** | max ms | 2초 초과(50개 중) | 회차별 p95 |
|---|---|---|---|---|---|---|
| 적재 전 R4 (14:31~14:36) | 노출 | 52.2 | **2,075.0** | 5,884.2 | 4 | 2,739.6 / 1,736.0 / 2,241.5 |
| 적재 뒤 R9 (16:01~16:13) | 노출 | 191.8 | **6,847.3** | 14,893.9 | 8 | 7,090.7 / 3,487.4 / 6,847.3 |
| 깨끗한 재측정 (16:45~16:50) | 노출 | 71.9 | **2,144.7** | 6,998.0 | 4 | 3,866.5 / 3,558.3 / 1,715.7 |
| 깨끗한 재측정 워밍업 1회(중앙값 아님) | 노출 | 56.6 | 2,296.3 | 13,621.6 | 7 | — |
| 적재 전 R4 | 경로 | 114.7 | **3,853.2** | 14,464.6 | 5 | 3,853.2 / 5,398.6 / 3,116.0 |
| 적재 뒤 R9 | 경로 | 288.5 | **14,321.4** | 38,282.2 | 8 | 15,513.5 / 12,598.6 / 14,321.4 |
| 깨끗한 재측정 | 경로 | 135.5 | **5,958.9** | 19,551.3 | 5 | 4,956.5 / 5,958.9 / 8,249.0 |
| 깨끗한 재측정 워밍업 1회(중앙값 아님) | 경로 | 125.1 | 8,230.7 | 18,996.8 | 4 | — |

- 원자료: `sc05_after_clean.json`(md5 `7a08cd5c55704fefbb70fe85eff60635`), 로그 `sc05_after_clean.log`. 기존 `sc05_after.json`(md5 `b641588169609e4685f480392b634ef0`)·`sc05_before.json`(md5 `fc09157cd272c7ecb7bf3154afef3aea`)은 그대로다.
- **기존 대비**: 노출 p95는 R9 6,847.3 → 2,144.7(R9의 약 0.31배, R4 2,075.0보다 69.7 ms 높음). 경로 p95는 R9 14,321.4 → 5,958.9(R9의 약 0.42배, R4 3,853.2의 약 1.55배). p50도 노출 191.8 → 71.9, 경로 288.5 → 135.5로 R4 쪽에 가까워졌다.
- **결과 개수**: 노출·경로 100개 표본 모두, 워밍업과 3회차 전부의 표본별 결과 개수가 R9 1회차와 같다(불일치 0, 노출 합 2,202·경로 합 72). truncated 0.
- **느린 표본**: 노출 표본 3(6,998.0)·12(6,756.1)·6(2,144.7), 경로 표본 0(19,551.3)·23(6,212.8)·44(5,958.9). R4·R9의 느린 표본과 같은 표본들이다.
- **기준 2,000 ms 대비(사실만)**: 노출 p95 2,144.7·경로 p95 5,958.9로 둘 다 2,000 ms를 넘는다. 스크립트 `trigger`는 True다. 회차별 p95는 노출 1,715.7~3,866.5·경로 4,956.5~8,249.0으로 회차마다 크게 달랐다. 판정(D-210 (2) 트리거 처리, D-374 (4) 선택지)은 pm이 한다.

## 8. README 변경 요약 (R11)

`git diff README.md` → 세 곳만 바꿨다(11줄 추가·5줄 삭제):
1. **"현재 적재본" 표**(122행): 제목을 "2026-12-25 T-81a M2 정형 적재 기준"으로 바꿨다. Entity 68,940·`:BusinessGroup` 109·Evidence 61,494(구성)·MEMBER_OF_GROUP 18,732·FinancialFact 76,018(연도별)을 넣었다. HOLDS_SHARES 연도별·`:Hub` 58은 그대로 두었다. 확인 Cypher 기대 `n` = 260,691 그대로다.
2. **"처음부터 수집·적재" 표 5단계**(242행 근처): F-09 적재 명령을 실행 ①(FTC)·②(정형 전체 + 재무) 두 개로 바꾸고 순서와 이유를 적었다(D-369 (1)). 소요 시간: ① 약 1분, ② 약 79분.
3. **"적재 범위" 절**(251행 근처): 제목 날짜를 바꿨다. 공정위 집단·소속(지정년월 2021-05~2026-05, valid_to 규칙, 기본 탐색 제외)과 재무 FY2021~FY2025를 넣었다. 재무 한계 두 가지도 적었다: 정정 공시 회사는 과거 시점에서 재무가 비어 보일 수 있고, 값이 없으면 0이 아니라 "자료 없음"이다.

## 9. 한계

1. **D-320 (1) 접수번호 13건**: 재무 사실의 접수번호가 지분 매니페스트와 다른 회사·연도. 값은 그대로 두었고 다시 수집하지 않았다.
   - 정정 전 번호 6건: 2022 노보믹스(01332137), 2025 INVENI(00105101)·디아이(00118275)·케이티지니뮤직(00223762)·전진건설로봇(00372129)·비디아이(00610490)
   - 최근 정정본 7건: 2024 대창·디와이덕양·코스나인, 2025 디와이덕양·휴온스글로벌·코다코·한국첨단솔루션
2. **D-320 (2) 과거 시점 재무 공백**: 정정 공시 회사의 `disclosed_at`이 정정일이다(2024 350곳·2021 446곳). 그래서 과거 시점(`as_of`)으로 보면 재무가 비어 보일 수 있다. e2e·SC-05는 현재 시점(as_of 생략)으로만 확인했다.
3. **D-320 (3) "자료 없음"**: 유니버스 455사 중 연도별 재무 사실이 없는 회사가 2021 64·2022 55·2023 17·2024 10·2025 8곳이다. 서비스 함수는 빈 목록을 돌려준다(0 값 아님). e2e ⑤는 두산밥캣 FY2025로 확인했다.
4. **FTC 미해소 소속 행 2,012개(10.7%)**(T-64 보고서): `UNR:` 끝점으로 적재돼 지분 그래프의 회사와 이어지지 않는다.
5. **FTC 겹침 291개 노드 이름**: 미해소 노드 291개는 FTC 파일과 지분 파일의 이름이 다르다(`name_ko` 94·`aliases` 183). 그래프에는 실행 B로 지분(T-54) 값을 두었다(D-369 (1)). FTC 쪽 이름 변형은 파일에만 남는다.
6. **재무 REST 엔드포인트 부재**(캔버스 9장): T-81a는 서비스 함수 `GraphService.get_financials`로 e2e를 확인했다. REST·UI는 T-105(D-373)에서 진행 중이다.
7. **재무 적재 속도**(4.2): 재무 사실이 이미 많은 DB에 다시 적재하면 오래 걸린다(이번 76,018개에 약 78분). 다시 적재할 때 7687 점유 시간을 이만큼 잡아야 한다.
8. **SC-05 트리거**(7장): 적재 전부터 p95가 2,000 ms를 넘었고, 적재 뒤 더 느려졌다.

## 10. 자원 사용 기록

- 1단계(12-24, R1·R2): 7687·7688·8010 사용 0. DART 0 · data.go.kr 0 · Anthropic 0.
- 2단계(12-24): 알림 `docs/claude_gpt/2026-12-24_T-81a_7687_notice.md` — 시작 19:57:01, 중단 20:13:41(7687 쓰기 0건, 8010 미기동).
- **재개(12-25)**: 알림 `docs/claude_gpt/2026-12-25_T-81a_7687_notice.md`(오케스트레이터가 새 파일로 만듦, D-370 (4)의 "같은 파일" 대신). **시작 14:30**(오케스트레이터 기록, 사용자 확인 14:29) → **종료 16:16:31**(integrator, 성공).
  - 7687 읽기: R3 재측정 14:31, R4 14:31:42~14:36:05, 적재 중 진행 확인 읽기 몇 번, 적재 뒤 수 15:58~, e2e·골든 15:59~16:01, R9 16:01:39~16:13:08.
  - 7687 쓰기: 실행 A 14:38:08~14:39:16, 실행 B 14:39:29~15:58:06(R5 두 명령만, MERGE만).
  - 8010: 15:59:04~16:01:35(직접 띄우고 직접 종료, PID 지정).
- 7688 0. DART 0 · data.go.kr 0 · Anthropic 0. 컨테이너·Docker·서비스 정지·재시작 0. 소켓·접속 오류 0.

## 11. 상태

- **review 요청** (2026-12-25 16:16, integrator). tasks.md 상태 변경은 pm 몫이라 고치지 않았다. 교차 QA는 Codex 몫(캔버스 10.2)이다. 알림 파일의 integrator 마지막 줄이 종료 줄이므로 QA를 시작할 수 있다.
- pm 확인 요청:
  1. **SC-05 트리거**(7장) → 최적화 작업 생성 여부. 적재 전 R4부터 초과였으므로 M1 SC-05 회귀 여부도 판정해 달라.
  2. **기능 F-09 수정 필요**(성능, 결과는 정상): 원인 = `src/kgraph/store/loader.py` `load_financials`의 `legacy` OPTIONAL MATCH(`FinancialFact {entity_id, fiscal_year, account, fs_div}`)에 맞는 인덱스가 없다. 그래서 적재 수가 늘수록 느려진다. 재현 = FinancialFact가 많은 DB에 `--all`로 재무를 적재(이번 76,018개 78분 37초, 적재 중 속도 30,000개 시점 분당 약 1,000개 → 70,000개 시점 분당 약 600개). 고치는 방법 후보: 그 키 조합 인덱스 추가(스키마 → architect) 또는 legacy 경로를 `fact_id` 없는 노드가 있을 때만 타게 하는 것(적재 코드 → programmer). 다음 재적재(T-81b 등) 전에 판단이 필요하다.
  3. 캔버스 4·5·8장의 알림 파일명(`2026-12-24_…`)과 실제 재개 알림 파일(`2026-12-25_…`)이 다르다. 오케스트레이터 지시대로 12-25 파일에 종료 줄을 썼다. Codex 요청서가 12-24 파일을 가리키면 오케스트레이터가 한 줄 보태야 한다.
