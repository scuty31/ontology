# T-44 보고서 — 실데이터 7687 재적재 + 허브 기준 B(D-116)

- 담당: integrator(Claude) / 일자: 2026-12-03 / 기준: `docs/specs/T-44.md`(확정 캔버스, D-121 착수 조건 충족)
- 상태: **review** — 허브 기준 B 9개(≠ D-116 6개, 멈춤 조건)는 pm이 전부 채택(D-122) → `config/hub_nodes.yaml` A 49 + B 9 = 58 반영, `:Hub` 58
- 코드: main `21db79f`(T-42·T-43 done 이후). 코드·스키마·테스트 변경 0. DART 호출 0(`data/cache/dart_usage.json` count 11,941 전후 동일). 7688 미사용. `.env` 값 미출력. 커밋 없음.
- 7687 쓰기 알림: `docs/claude_gpt/2026-12-03_T-44_claude.md` 1차 시작 14:35:31 · 종료 14:39:19, 2차(허브 B 반영, D-122) 시작·종료 줄 별도
- 증거 파일(git 무시 경로 `data/work/t44/`): `backup_normalized/`(교체 전 8파일), `load_all_1.{json,log}`(재적재), `load_all_2_idem.{json,log}`(멱등), `load_all_3_hubB.{json,log}`(허브 B 반영), `load_all_4_idem.{json,log}`(허브 반영 뒤 멱등), `valid_to_before.jsonl`·`valid_to_after1.jsonl`(relation_id별 valid_to 전후), `valid_to_changed.json`(바뀐 80건 목록), `hubs_AB.txt`(허브 A·B 질의 결과), `analysis.json`(UNLISTED·SC-01·SC-02), `sc02_gap.json`
- 새 스크립트 없음(기존 `scripts/t34_query.py`·`t34_timed_load.py`·`t34_analyze.py`·`t34_sc02_gap.py` 실행만, 모두 `PYTHONPATH=src .venv/Scripts/python ...`).

## 0. 요약

| 항목 | 기대 | 결과 | 판정 |
|---|---|---|---|
| 착수 전 7687 | Entity 57,450 / Evidence 14,150 / HOLDS_SHARES 98,907 / Hub 49 / Listed 2,770 | 같음 | OK |
| 교체 6파일 md5 | t43 보고서 6장 "새" | 6/6 일치(교체 전 = "옛" 6/6) | OK |
| relations inserted / rejected | 5 / 0 | **5 / 0** (updated 98,907) | OK |
| HOLDS_SHARES | 98,912 | **98,912** | OK |
| Entity / Evidence | 57,450 / 14,150(불변) | 57,450 / 14,150 (inserted 0) | OK — R-1 끝점 UNR 5개는 이미 있었음 |
| relation_id·entity_id·evidence_id 중복 | 0 | 0 · 0 · 0 | OK |
| valid_to 값 변경 | 80 (U-04 32 + 하한 48) | **80** (32 + 48), 새 5관계는 모두 열림(값 없음) | OK |
| 열림 / 닫힘 | 합 98,912 (t35 예상 56,095/42,817) | **56,095 / 42,817** | OK |
| (가) 평행 쌍 | 0 | **0** (같은 5.2 키 쌍 32개, 가시 구간 겹침 0) | OK |
| (나) valid_to < disclosed_at | 0 | **0** | OK |
| (다) valid_to = disclosed_at | 172 안팎 | **172** | OK |
| (라) U-04 3사 앞 접수본 | 15/12/5 | 01011526 15 → 2023-08-25, 01098792 12 → 2025-03-05, 01494118 5 → 2023-12-15 | OK |
| (마) R-1 5관계 | 존재·share_ratio null | 5개 존재, 모두 null | OK |
| (바) SC-01 / SC-02 | 100% / FY2025 2,318/2,318 | **100%**(2,770/2,770) / **2,318/2,318 = 100%** | OK |
| (사) 적재 시간 | ≤ 10분 | 59.9초(재적재), 47.8초(멱등) | OK |
| 알림 01N51/01N52/01N50 | 기록 | 0 / 0 / 2 (각 회차) | 기록 |
| 허브 A | 49 = 현행 yaml | **49, 집합 동일** | OK |
| 허브 B | 정확히 6개 | **9개**(6개 + 3개 추가) | 멈춤 → pm 9개 채택(D-122) → 반영 |
| 최종 `:Hub` | 55(6개였다면) | **58**(A 49 + B 9, missing 0) | OK(D-122) |
| 멱등 | inserted 0, valid_to 변경 0 | 2회 모두(허브 B 전·후) inserted 0(세 단계 모두), closed 0 / opened 0 / unchanged 98,912 | OK |

## 1. 착수 전 검수 (캔버스 11장에 기록)

- 알림: `2026-12-03_T-36_gpt.md` 마지막 줄 "T-36 최종 읽기 종료 2026-12-03T14:27:59 … T-44를 위한 GPT 읽기 점유 해제"(13:38 종료 줄은 착수 검수용). 7687·7688 다른 열린 알림 없음(T-34·T-35 7687 종료, T-42qa_gpt 7688 14:27:59 종료 등).
- `git status --porcelain` → 출력 없음(HEAD 21db79f).
- 7687 읽기: Entity 57,450 / Evidence 14,150 / HOLDS_SHARES 98,907(관계 유형은 이것뿐) / Hub 49 / Listed 2,770.
- 참고: `scripts/neo4j.py status`에서 7688 컨테이너 CPU가 높게 보였으나(217%) 열린 알림은 없고 이 작업은 7688을 쓰지 않음.

## 2. 입력 교체 (AC 2)

백업: `data/work/t44/backup_normalized/` 8파일(md5 = t43 보고서 "옛" 값, report.md 2개 8dfa9c84…/85a127c2…).

| 파일 (`data/normalized/` 아래) | 교체 전(옛) | 교체 후(새) | t43 6장 대조 |
|---|---|---|---|
| raw_relations/ownership_2022.jsonl | 9cb36f38218fcb66641f64c9b5ff6237 | 7e083d357b00574178d8e42f8ca7060e | 일치 |
| raw_relations/ownership_2022.report.json | 4b7d4b56e61c94e43134a963729645b3 | a46194225b44a4237d51039d1c1a79fb | 일치 |
| raw_relations/ownership_2025.jsonl | aa79a71803f6b458b8933f2de708b643 | 52c6fef2e5041cc8e285cf534eaa5035 | 일치 |
| raw_relations/ownership_2025.report.json | 128dd33bb96f299416d1c4f13cd2b066 | ff80e44398d0a9eaddd66617882d0ecf | 일치 |
| relations/ownership_2022.jsonl | 0a852f5018d18bd45b3d33815e564b9c | c9bba9b019a67a2a62ef14ae23bf0cd4 | 일치 |
| relations/ownership_2025.jsonl | c3f40675793b4cf1794d3b777fbf7a11 | 55f708d41e46ef0a2e0de2be6b5812c7 | 일치 |
| raw_relations/ownership_2022.report.md | 8dfa9c84cdbde2f7321fe8e90bc3b1bc | 3c42fd27a3cb198de6401b617af64d21 | 대조 대상 아님 |
| raw_relations/ownership_2025.report.md | 85a127c2990f9767ed8db97052792310 | 0d7ec360da19b8f00f44a4802fbbf797 | 대조 대상 아님 |

- 관계 행 수 50,243 + 48,669 = 98,912.
- `data/work/t43/normalized/`의 entities(dart_directory·unresolved)·evidence(ownership_2022·2025) 4파일은 현행과 바이트 동일이라 교체 불필요. `resolve_summary.json`은 생성 시각·입력 경로(`data/work/t43/...`)만 달라 교체 목록에 없으므로 그대로 둠. `.parts`는 교체하지 않음(t43 6장대로).

## 3. 재적재 (AC 3·4)

명령: `PYTHONPATH=src .venv/Scripts/python scripts/t34_timed_load.py --all > data/work/t44/load_all_1.json 2> data/work/t44/load_all_1.log` (= `python -m kgraph.store.load --all` + 단계 시간·알림 기록, 허브 = 현행 yaml 49). 적재 전 HOLDS_SHARES 98,907 확인. reset 없음.

| 단계 | inserted | updated | rejected | 시간 |
|---|---|---|---|---|
| ensure_schema | - | - | - | 2.3s |
| entities | 0 | 57,450 | 0 | 10.5s |
| evidence | 0 | 14,150 | 0 | 2.1s |
| relations | **5** | 98,907 | **0** | 30.2s |
| compute_valid_to | closed 80 / opened 0 / unchanged 98,832 | | | 13.7s |
| apply_hubs | hubs 49, missing [] | | | 0.0s |
| coverage | | | | 0.9s |
| 합계(벽시계) | | | | **59.9s** |

coverage: entities 57,450(UNLISTED 8,016 / UNKNOWN 46,664 / KOSDAQ 1,834 / KOSPI 828 / KONEX 108; ORG 37,801 / PERSON 19,649), listed 2,770, hub 49; relations 98,912(2022 50,243 / 2025 48,669), valid_to open 56,095 / closed 42,817; evidence 14,150.

### 3.1 valid_to 변경 80건 (relation_id 전후 비교)

`valid_to_before.jsonl`(적재 전 98,907) ↔ `valid_to_after1.jsonl`(적재 후 98,912) 비교. 사라진 관계 0, 새 관계 5, 값이 바뀐 기존 관계 **80**(목록 `data/work/t44/valid_to_changed.json`).

| 이전 → 이후 | 건수 | 분류 |
|---|---|---|
| 2026-03-26 → 2023-08-25 | 15 | U-04 앞 접수본(filer 01011526, rcept 20230323001563) |
| 2026-03-23 → 2025-03-05 | 12 | U-04 앞 접수본(01098792, 20230322000606) |
| 2026-03-23 → 2023-12-15 | 5 | U-04 앞 접수본(01494118, 20230321000971) |
| 2026-02-27 → 2026-04-02 | 20 | 하한(새 값 = disclosed_at) |
| 2026-03-23 → 2026-04-29 | 18 | 하한 |
| 2026-03-19 → 2026-06-02 | 10 | 하한 |

- U-04 32 + 하한 48(새 값 = disclosed_at인 건수 48 확인) = 80, 기대와 같음. 뒤 접수본 쪽(같은 3사, 각 15/12/5)은 2026-03-26/2026-03-23 그대로.
- ValidToStats `closed` 80은 바뀐 기존 관계만이다: 새 5관계의 계산값은 모두 "없음(열림)"이라 None → None으로 `unchanged`에 들어감.
- **새 5관계 계산분(따로 적음)**: 5개 모두 열림. FY2025 3건(00309831·00366438·00539274)은 다음 보고서가 없으니 당연히 열림. FY2022 2건(신한은행 00149293, rcept 20230315001124)도 열림 — 신한은행은 FY2022 보고서만 있고(Evidence `otrCprInvstmntSttus` 접수 1건) FY2025 보고서가 없어 범위 키 안 다음 보고서가 없음(신한은행 FY2022 나감 602건 전부 열림, 기존 600건과 같은 처리). 그래서 열림/닫힘이 56,090+5 / 42,817 = t35 예상과 같다.

### 3.2 R-1 5관계 (AC 5 마)

| relation_id | 연도 | src | dst | share_ratio | disclosed_at | valid_to |
|---|---|---|---|---|---|---|
| rel:f817b6d51400bba8 | 2022 | 00149293 | UNR:b70dc30f3f28 | null | 2023-03-15 | 없음 |
| rel:888e853fccaf2358 | 2022 | 00149293 | UNR:1bb6b3745838 | null | 2023-03-15 | 없음 |
| rel:b64ec1d869439f3c | 2025 | 00309831 | UNR:8c54e5dacb59 | null | 2026-03-19 | 없음 |
| rel:8e83adebc3d1c35d | 2025 | 00366438 | UNR:108593012d44 | null | 2026-04-03 | 없음 |
| rel:b5a180cbf0907ca3 | 2025 | 00539274 | UNR:475a41369d2e | null | 2026-03-27 | 없음 |

relation_id는 T-34 거부 목록과 같다(relation_id 불변 전제 성립). 끝점 엔터티는 이미 있어 Entity inserted 0. DB 전체 share_ratio 0~100 밖 0건.

## 4. 검증 질의 (AC 5, 읽기 전용 `scripts/t34_query.py`)

- (가) 평행 쌍: `MATCH (s)-[r:HOLDS_SHARES]->(t) MATCH (e:Evidence {evidence_id: r.evidence_ids[0]}) WITH e.filer_id, e.api_endpoint, s, t, r.basis_date, r.holder_role IS NOT NULL, coalesce(r.share_class,'UNSPECIFIED'), collect({d: r.disclosed_at, v: coalesce(r.valid_to, date('9999-12-31'))}) AS g WHERE size(g) > 1` → 쌍마다 `[d, v)` 두 구간이 모두 비어 있지 않고 `max(d) < min(v)`이면 겹침 → **same_key_pairs 32, parallel_overlap_pairs 0**(t35 부록 A "after 0"과 같음. 32쌍은 U-04 3사 앞·뒤 접수본).
- (나) `WHERE r.valid_to < r.disclosed_at` → **0**
- (다) `WHERE r.valid_to = r.disclosed_at` → **172**(t35 = 124 + 48)
- (라) filer별 FY2022 접수본별 valid_to: 01011526 20230323001563 → 2023-08-25 (15) / 20230825000636 → 2026-03-26 (15); 01098792 20230322000606 → 2025-03-05 (12) / 20250305000334 → 2026-03-23 (12); 01494118 20230321000971 → 2023-12-15 (5) / 20231215000374 → 2026-03-23 (5)
- 중복: relation_id 0, entity_id 0, evidence_id 0
- (사) 알림 코드(각 회차 같음): 00NA1 1(DROP INDEX IF EXISTS no-op), 00NA0 14, 03N90 50(배치 결과 영향 없음, T-34 R-5와 같음), **01N50 2**(coverage가 M2 레이블 `Event`·`FinancialFact`를 세는 질의 — 아직 없는 레이블, 결과 0으로 정상), **01N51 0, 01N52 0**.

## 5. 허브 (AC 6, D-105 + D-116)

### 5.1 기준 A (열린 HOLDS_SHARES in+out ≥ 100, 나감 ≥ 80%, 8자리 corp_code)
재적재 그래프 계산 결과 **49개**, 49개 모두 이미 `:Hub`(= 현행 yaml 49, 집합 동일). 신한은행만 열린 601 → 603(나감 600 → 602, R-1 2건)으로 바뀌었고 목록 불변(t35 예상과 같음). 전체 목록 `data/work/t44/hubs_AB.txt`.

### 5.2 기준 B (`:Listed` 아님, 열린 들어옴 ≥ 40, 열린 나감 = 0) — **9개, 멈춤**

| entity_id | 이름 | market | 열린 들어옴 | 열린 나감 | D-116 6개 |
|---|---|---|---|---|---|
| 01643635 | 건설공제조합 | UNLISTED | 89 | 0 | 포함 |
| UNR:e5c004493660 | 전문건설공제조합 | UNKNOWN | 68 | 0 | 포함 |
| UNR:2f8933727c00 | 소프트웨어공제조합 | UNKNOWN | 67 | 0 | 포함 |
| UNR:f131a281fc79 | 정보통신공제조합 | UNKNOWN | 63 | 0 | 포함 |
| **00199030** | **매일방송** | UNLISTED | **62** | 0 | **추가** |
| UNR:5caa8dd2d9b1 | 전기공사공제조합 | UNKNOWN | 60 | 0 | 포함 |
| UNR:0a265d22785c | 엔지니어링공제조합 | UNKNOWN | 49 | 0 | 포함 |
| **UNR:6933f49a3d90** | **자본재공제조합** | UNKNOWN | **46** | 0 | **추가** |
| **00922702** | **제이티비씨** | UNLISTED | **42** | 0 | **추가** |

- D-116 6개는 모두 포함(누락 0), **추가 3개** → D-116 멈춤 조건에 따라 `config/hub_nodes.yaml`을 쓰지 않았고 두 번째 허브 적재도 하지 않았다. 현재 `:Hub` 49(기준 A만).
- 추가 3개 참고: 매일방송 보유자 62(그중 `:Listed` 57, 최대 지분율 5.0%), 제이티비씨 42(`:Listed` 39, 최대 4.4%), 자본재공제조합 46(`:Listed` 41, 최대 11.54%). 셋 다 "상장사 다수의 소액 출자처"로 D-116 이유(공동 출자처를 통한 간접 노출)와 같은 모양이다. 자본재공제조합은 이름 그대로 공제조합이고, 매일방송·제이티비씨는 종합편성 방송사 출자(공제조합 아님).
- 차이 원인 추정: 재적재로 바뀐 것은 R-1 5관계(끝점 UNR 들어옴 각 1)와 valid_to 80건(모두 FY2022 닫힘 날짜만 이동 — 열림/닫힘 불변)뿐이라 B 결과는 재적재 전 그래프에서도 같았을 것이다. 즉 D-116의 6개는 기준 B 전수 계산이 아니라 CQ-05에서 관찰된 공제조합 목록에서 온 것으로 보인다(pm 확인 필요).
- 경계 근처(들어옴 30~39, 비상장, 참고): 채널에이 00927008 39/나감 0, 기계설비건설공제조합 UNR:c660bb644bd8 37/0, 한국예탁결제원 00159652 31/0, (주)셀트리온헬스케어 00554024 31/나감 34(B 아님).
- pm 선택지(제안, 결정은 pm): (1) 기준 B 그대로 9개 채택 → A ∪ B = 58, (2) "공제조합 6개만"으로 기준 문구 변경 → 55(단 자본재공제조합이 빠지는 이유가 필요), (3) 임계값 조정. 결정되면 yaml 기입 + `--all` 1회(약 1분) + 멱등 1회로 반영 가능.

- **pm 결정(D-122)**: 선택지 (1) 9개 모두 채택 → 허브 = A 49 + B 9 = 58.

### 5.3 최종 허브 수 (D-122 반영)
- `config/hub_nodes.yaml`: 기존 49개 앞에 `# 기준 A (D-105)` 주석, 그 뒤 `# 기준 B (D-116, D-122): 비상장, 열린 들어옴 >= 40, 열린 나감 0` 주석 아래 9개를 `{entity_id, name, note: "기준 B, 열린 들어옴 N, 나감 0 (2026-12-03)"}`로 추가(N = 5.2 표 값, UNR ID는 따옴표 문자열). `load_hub_ids` 파싱 58개·중복 0.
- 명령: `PYTHONPATH=src .venv/Scripts/python scripts/t34_timed_load.py --all > data/work/t44/load_all_3_hubB.json 2> data/work/t44/load_all_3_hubB.log` → entities/evidence/relations inserted 0·0·0, rejected 0, valid_to closed 0 / opened 0 / unchanged 98,912, **apply_hubs hubs 58, missing []**, coverage hub 58, 관계 98,912, 열림/닫힘 56,095/42,817, listed 2,770, 60.0s, 01N51 0 / 01N52 0.
- 읽기 확인: `MATCH (n:Hub) RETURN count(n)` → **58**(그중 `:Listed` 35 — 기준 A 상장사, 기준 B 9개는 모두 비상장), HOLDS_SHARES 98,912.
- 최종 `:Hub` **58**.

## 6. 멱등 (AC 7)

`PYTHONPATH=src .venv/Scripts/python scripts/t34_timed_load.py --all > data/work/t44/load_all_2_idem.json 2> ...log` → entities/evidence/relations inserted 0·0·0(rejected 0), valid_to closed 0 / opened 0 / unchanged 98,912, hubs 49 missing [], 관계 98,912, 열림/닫힘 56,095/42,817, 47.8s. 허브 B 반영 뒤 멱등: `... t34_timed_load.py --all > data/work/t44/load_all_4_idem.json 2> ...log` → inserted 0·0·0, rejected 0, valid_to closed 0 / opened 0 / unchanged 98,912, hubs 58 missing [], 관계 98,912, 57.9s, 01N51 0 / 01N52 0.

## 7. SC-01 · SC-02 · UNLISTED (`scripts/t34_analyze.py --out data/work/t44/analysis.json`, `scripts/t34_sc02_gap.py`)

- SC-01: `:Listed` KOSPI·KOSDAQ·KONEX 2,770 / 2,770 = **100%**(KOSDAQ 1,834, KOSPI 828, KONEX 108).
- SC-02(D-106 정의, 판정 FY2025): 분모 = 수집 리포트 `corps_with_actual_investment_rows`(T-43 지표) **2,318**, 분자 = DB에서 투자 관계를 가진 분모 회사 **2,318** → **100%**. FY2022 = 2,274 / 2,275 = 99.96%(미달 1 = 01511558 네오이뮨텍 자기 루프, R-3 → T-33, 변화 없음).
- 옛 정의 참고: FY2025 2,318/2,710 = 85.54%, FY2022 2,274/2,732 = 83.24%(T-34와 같음). `sc02_gap.json`: 분모 밖 회사 FY2025 392(placeholder·합계만 390 + 이름 있는 행 2), FY2022 457(455 + 2) — T-34와 같음.
- UNLISTED 8,016 = `dart_directory.jsonl` 8,016, 집합 동일, UNLISTED 중 `:Listed` 0.

## 8. CQ 영향 메모 (T-36 갱신용)

- 허브: **49 → 58**(기준 B 9개 추가, D-122). 9개는 경로 중간 노드에서 제외되므로 CQ-03/04/05 기대값이 바뀔 수 있음(D-116, 예: CQ-05 현대건설·삼성전자 공동 출자처 경로 감소). 데이터·허브 모두 최종 상태이므로 T-36 기대값 재추출을 지금 할 수 있다.
- valid_to가 바뀐 relation_id 목록: `data/work/t44/valid_to_changed.json`(80건, old/new/disclosed_at). 모두 FY2022 관계의 닫힘 날짜 이동이라 기본 as_of(2026-12-03)에서는 이미 닫혀 있어 결과 불변, 과거 as_of(2023-08-25~2026-06-02 사이) 질의만 영향.
- 새 관계 5개(R-1, 열림, share_ratio null): 기본 as_of에서 보임. 신한은행·00309831·00366438·00539274의 나감 목록/CQ-01·02류 결과에 1행씩 늘 수 있음(신한은행은 허브라 경로 중간 노드로는 제외).

## 9. 이슈·요청

1. 허브 기준 B 9개 ≠ 6개(멈춤) → pm 9개 채택(D-122)으로 해소, 반영 완료(5.3절).
2. 코드 결함 발견 없음. 기능 수정 요청 없음.
3. 정보: 01N50 2건은 coverage의 M2 레이블 조회(Event·FinancialFact)로 정상. 조치 불필요.

## 10. 변경 파일

`git status --porcelain`: `docs/specs/T-44.md`(11장), `docs/tasks.md`(T-44 행), `docs/claude_gpt/2026-12-03_T-44_claude.md`(새), `docs/reports/t44_report.md`(새), `config/hub_nodes.yaml`(기준 A/B 주석 + B 9개 추가, D-122). `data/normalized/` 8파일 교체·`data/work/t44/`는 git 무시.
