# T-35 보고서 — U-04 결정 + 실데이터 Cypher 피드백 (F-09, F-11, F-12)

- 담당: ontology-architect(Claude) / 일자: 2026-12-03 / 기준: `docs/specs/T-35.md`(확정 캔버스) / 결정: D-109
- 상태: **review**. 커밋 없음.
- 자원: 7687 **읽기 전용**(READ 세션, 13:15~13:33, 쓰기 0 — `docs/claude_gpt/2026-12-03_T-35_claude.md`). DART 호출 **0**: `data/cache/dart_usage.json` 착수 전 `{"date": "2026-12-02", "count": 11941}` = 종료 후 `{"date": "2026-12-02", "count": 11941}`. 7688·데모 인스턴스 미사용. `.env` 값 미출력.
- 조사 도구(새 파일, 읽기 전용): `ontology/tools/t35_probe.py`(단건 `query`/`profile`, 쓰기 키워드 거부, 7687 외 거부), `ontology/tools/t35_cq_profile.py`(CQ-01~09 PROFILE 묶음).

## 0. 요약

| 항목 | 결정 |
|---|---|
| 1. U-04 (a) 같은 basis_date 접수본 2개 | **채택(일반화)**: 범위 키 안 보고서를 (basis_date, rcept_no) 순서로 보고 바로 다음 보고서 접수일로 닫는다. 32쌍 계산: **닫히는(앞당겨지는) 관계 32, 남는 평행 쌍 0**(현재 32) |
| 1-추가. validTo 하한 | 조사 중 발견: FY2022 172관계가 `valid_to ≤ disclosed_at`(SHACL `disclosedAt < validTo` 위반). `valid_to = max(N.rcept_dt, disclosed_at)` + SHACL `sh:lessThanOrEquals` |
| 2. 6.1 첫 항목 전제 | 실측 문구로 정정(10,894응답 중 90, 84 = stlm_dt 다름, 6 = 같음) |
| 3. U-04 (b) 정기 기간 밖 | **유지**(disclosed_at 당기지 않음), 수치 갱신 |
| 4. U-04 (c) 정정 판별 | **불필요**(결정에 필요 없음). DART 0. 향후 필요 시 617/3,062회 |
| 5. R-1 범위 밖 지분율 5행 | **(나)** F-03이 share_ratio None + 행 목록 보존, F-09 거부는 방어선 유지 |
| 6. D-85 (a) 열 어긋남 복구 | **불필요**(1사·8행, 빈 결과, 사례 1건 규칙 위험) |
| 7. D-85 (b) 원천 행 다이제스트 | **불필요**(값 있는 완전 중복 1행 = 실제 중복) |
| 8. 실데이터 Cypher | CQ-09 수정(인덱스), 경로 질의 유지, 허브 효과·공제조합 발견 |
| 9. R-5 알림 | 매핑 4.4 기록, 조치 없음 |
| 스키마 버전 | **v0.1.3**(매핑 규칙 + SHACL 변경) |
| validate | **48/48 검사, CQ 케이스 26/26, 전체 실패 0건**. pytest 비Neo4j 714 passed |

## 1. 착수 전 검수

캔버스 11장에 기록(빈칸 0, 7687 수 Entity 57,450 / Evidence 14,150 / HOLDS_SHARES 98,907 / Hub 49 / Listed 2,770 / 열림 56,090 = D-107, 기준선 validate 26/26·실패 0, 소유 파일 미커밋 변경 없음 — tasks.md T-35 행의 pm "캔버스:" 추가만, 7687 쓰기 알림 0). 질문 없음 → 착수, tasks T-35 `doing`.

## 2. 항목별 결정과 근거

### 항목 1. U-04 (a) — 규칙 후보 채택

질의(읽기): 같은 범위 키·같은 basis_date에 rcept_no 2개 이상인 키를 전체 그래프에서 찾음.

```
MATCH ()-[r:HOLDS_SHARES]->() WITH r, r.evidence_ids[0] AS eid MATCH (e:Evidence {evidence_id: eid})
WITH e.filer_id AS f, e.api_endpoint AS api, r.basis_date AS b, collect(DISTINCT e.rcept_no) AS rc, count(r) AS n
WHERE size(rc) > 1 RETURN f, api, toString(b) AS basis, rc, n
```

| filer | API | basis | 접수본(앞 → 뒤) | 관계 |
|---|---|---|---|---|
| 01011526 | hyslrSttus | 2022-12-31 | 20230323001563 → 20230825000636 | 8 |
| 01011526 | otrCprInvstmntSttus | 2022-12-31 | 20230323001563 → 20230825000636 | 22 |
| 01098792 | hyslrSttus | 2022-12-31 | 20230322000606 → 20250305000334 | 10 |
| 01098792 | otrCprInvstmntSttus | 2022-12-31 | 20230322000606 → 20250305000334 | 14 |
| 01494118 | hyslrSttus | 2022-12-31 | 20230321000971 → 20231215000374 | 10 |

= 5키·3사·64관계(T-34와 같음). 시뮬레이션 질의(5.2 스냅샷 키 그룹 = (src, dst, basis, holder_role 유무, share_class)별, 규칙 적용 시 new_vt = 같은 키 안 더 늦은 rcept_no 보고서 중 가장 이른 접수일; 가시 구간 `[disclosed_at, valid_to)` 겹침 세기 — 질의 전문은 부록 A):

| 지표 | 값 |
|---|---|
| 그룹 수 / 관계 수 | 32 / 64 (모든 그룹이 앞·뒤 접수본 1쌍) |
| 규칙 적용 시 valid_to가 바뀌는 관계(= 닫히는 시점이 앞당겨짐) | **32**(앞 접수본 쪽 전부) — 01011526 15건 → 2023-08-25, 01098792 12건 → 2025-03-05, 01494118 5건 → 2023-12-15 (현재 모두 2026-03-23/26) |
| 가시 구간이 겹치는 평행 쌍 | 현재 **32** → 적용 후 **0** |
| 뒤 접수본 쪽 32건, 그 밖 관계 98,843건 | 불변. 열림/닫힘 수 56,090/42,817 불변(앞 접수본은 이미 닫혀 있고 날짜만 당겨짐) |
| 쌍 값 비교(share_ratio·share_count·book_value_krw, null 포함) | 32쌍 모두 **동일** |
| 앞·뒤 접수본 disclosed_at = 각 rcept_dt | 확인 |

결정 이유(04_ontology_spec 15.2): 같은 기준일 뒤 접수본은 정정이든 재제출이든 그 날짜의 최신 공시 → 기존 "다음 보고서" 규칙과 한 줄로 합쳐짐, 누수 없음, 정정 판별 불필요. 순서 키는 rcept_no(같은 날 2건도 순서 결정). 대안(현행 유지 = 과거 as_of 중복 엣지 / 앞 접수본 행 폐기 = 정보·근거 손실) 기각.

CQ 영향: 기본 as_of(2026-12-03)에서 64관계는 모두 이미 닫혀 있어 **CQ 결과 불변**. 과거 as_of 2023-08-25~2026-03-26 사이 3사 경로·집계에서만 중복 엣지가 사라진다. 단건(CQ-01/02/08)은 전에도 5.2가 뒤 접수본을 골라 같다.

**추가 발견 — validTo 하한(같은 규칙 개정에 포함)**: `MATCH ()-[r:HOLDS_SHARES]->() WHERE r.valid_to IS NOT NULL AND r.valid_to <= r.disclosed_at …` → `=` 124관계(3보고서: 00101044, 00102858, 00938721), `<` **48관계**(3보고서: 00140566, 00147222, 00994994), 전부 FY2022(직전 연도 최종본이 다음 연도 보고서와 같은 날 또는 뒤에 접수). 둘 다 어떤 as_of에도 안 보이는 것이 맞지만 v0.1.2 SHACL `disclosedAt sh:lessThan validTo`가 172건을 위반으로 본다(F-10 내보내기 실패 원인). → `valid_to = max(N.rcept_dt, disclosed_at)`(48건 값만 바뀜, 가시성 불변), SHACL `sh:lessThanOrEquals`. 같은 날 앞 접수본도 이 하한으로 빈 구간이 된다.

반영: `ontology/neo4j_mapping.md` 6장·6.1(단위 테스트 기준 포함), `ontology/kgraph.ttl` `kg:validTo` 정의, `ontology/shapes.ttl` RelationCommon, `ontology/tools/validate.py`(음성 이름 정정 + 같음 허용 양성 검사 1개).

### 항목 2. 6.1 첫 항목 전제 정정

"한 응답의 rcept_no는 하나(T-16)" → "행 있는 응답 10,894개 중 rcept_no 2개 이상 90(2개 80, 3개 이상 10), 그중 84는 stlm_dt가 서로 다름(basis_date가 달라 기본 규칙으로 처리), 6응답(3사)이 같은 stlm_dt" (t34_report 10절 수치, 위 5키와 일치). 매핑 6.1-1.

### 항목 3. U-04 (b) — 유지

`disclosed_at` = 받은 최종본 접수일 유지(당기면 정정 내용 누수). 실측: FY2025 532보고서/277사(5,334관계), FY2022 684/376(6,050관계) — 7687 질의 `WHERE r.disclosed_at > r.basis_date + duration({days:120})`의 보고서 수가 T-34 리포트 값과 일치. 기간 밖 회사의 거의 전부가 최종본만(276/277, 372/376). 효과(커버리지 감소, 누수 없음)를 매핑 6.1-3에 수치로 갱신. 극단 사례(직전 연도 최종본이 다음 연도 보고서와 같은 날 이후)는 항목 1 하한으로 처리.

### 항목 4. U-04 (c) — 판별 불필요

항목 1·3은 정정 여부(보고서명)를 몰라도 정해진다 → **DART 호출 필요 없음**, "사용자 확인 필요" 항목 없음. 향후 Evidence에 "[기재정정]" 보고서명이 필요해지면(CQ-06 표시 개선, M2 이후) `list.json`(corp_code별, pblntf_ty=A) 기간 밖 회사 617사 ≈ 617회 또는 전수 3,062사 ≈ 3,062회 — 그때 사용자 확인(매핑 6.1-4).

### 항목 5. R-1 — (나) 채택

| 안 | 평가 |
|---|---|
| (가) 현행 거부 | 보유 사실·주식수·장부가가 유효한 5관계를 잃음. 원천 오기 하나로 관계 전체가 사라지는 것은 근거 원칙(있는 공시는 보인다)에 어긋남 |
| **(나) F-03이 None + 행 목록** | 오류를 감지하는 곳(`ownership.py` `_ratio`가 이미 `ratio_out_of_range`를 셈)에서 고침 → 정규화 산출물이 0.4 계약(0~100)을 지킴, 2.5 합산(합·최댓값)에 오염값이 들어갈 여지 제거, F-09는 엄격한 방어선 유지 |
| (다) F-09가 share_ratio만 버림 | 재작업은 싸지만 적재기가 데이터를 고치는 역할을 떠맡고, 정규화 파일에 범위 밖 값이 남아 다른 소비자(F-28 골든 작성, F-10)가 다시 걸러야 함 |

5행 확인: 모두 피출자 UNR, `source_row_count` 없음(합산 그룹 아님) — `grep` 결과 신한은행 2(FY2022, 562500.35·12792631.44), 알에프텍 997.0, 산일전기 200.0, 대상홀딩스 204.0. 원천 보유자 허브 여부: 신한은행만 허브(열린 601 → 603, 목록 불변), 나머지 열린 관계 8~28이라 허브 기준(≥100)에 안 닿음 → **허브 목록 재계산 영향 없음**. SHACL 불변(`kg:shareRatio` 0~100, 결측은 경고). 매핑 2.3에 규칙 추가. 적용 전까지는 D-105(5건 거부 = M1 알려진 한계) 그대로.

### 항목 6. D-85 (a) — 복구 규칙 불필요

캐시 원응답(01540453 (주)에이직랜드 FY2025, rcept 20260319001064): 주주 8행이 `nm`="보통주", `relate`=이름(이종민·이종권·장성식 …), `stock_knd`=관계(최대주주·특수관계인·등기이사·미등기이사) — 세 열 회전. 7687: 이 회사로 들어오는 최대주주현황 관계 0(FY2022 포함) → CQ-02는 **빈 결과**(낡은 값이 대신 보이지 않음), 나가는 FY2025 관계 10건은 정상. 1/2,770사·8행, SC-01·SC-02 무영향, 사례 1건에서 만든 회전 규칙은 다른 꼴 어긋남에 잘못 적용될 위험 → 규칙 없음. 같은 꼴이 2개 이상 회사에서 나오면 "보고서 전 행 같은 회전" 조건으로 만든다. 매핑 2.7-2에 기록. F-03 행 요청 없음.

### 항목 7. D-85 (b) — 다이제스트 불필요

`docs/reports/t30_report.md` 70행: 완전 중복으로 버린 10행 중 값 있는 행은 **1행**(강윤근 → 코나솔, 20230321001547, 24.6%·1,432,668주)이고 T-18·T-20a가 이미 실제 중복으로 확인한 그 행이다. 나머지 9행은 값이 0/None이라 다이제스트로 판정이 바뀌어도 `source_row_count`만 달라진다. D-85 (7) "값 있는 완전 중복이 더 나오면 재검토" 조건 미충족 → M1 미도입 유지, 매핑 변경 없음.

### 항목 8. 실데이터 Cypher 피드백

전체 표는 `docs/reports/cq_cypher_feedback.md` "실데이터 7687 (T-35)" 절. 요약:

- 단건(CQ-01/02/06/07/08): 유니크 인덱스 시작, db hits 10~10,366, 계획 문제 없음.
- **CQ-09 수정**: `peer:Listed`가 `:Entity(ksic_div2)` 인덱스를 못 써 NodeByLabelScan + CartesianProduct(6,771 hits) → `peer:Entity:Listed`로 NodeIndexSeek(2,228 hits), 결과 307행 동일. SPARQL·기대 결과 불변.
- 경로(CQ-03/04/05): 관계 가시성 조건은 확장 안, 중간 노드 조건(개인·허브)은 경로 생성 후 → 허브 제외가 db hits를 줄이지 못함. **CQ-04** 삼성전자–삼성물산 13.86M hits·PROFILE 없이 4.3~6.1s(참고값). QPP 변형은 결과 동일(상위 50행·홉별 경로 수 같음)·db hits 3.4M이나 시간 이득 비일관(한 쌍은 빨라지고 한 쌍은 0.6s → 3.4s) → CQ 유지, T-38 후보로 매핑 5.1 기록. SC-05 판정 안 함.
- **허브 효과(허브 제외 없음 → 49 제외)**: CQ-03 삼성전자 201 → 103, 카카오 31 → 26 / CQ-04 삼성전자–삼성물산 엣지 경로 3,407 → 1,965, 노드열 1,269 → 544 / CQ-05 삼성전자 10,092 → 4,572, 카카오 1,918 → 867.
- **새 발견 — 공제조합**: D-105 기준(나감 ≥ 80%)이 들어옴 위주 비상장 노드(건설공제조합 들어옴 89, 전문건설·소프트웨어·정보통신·전기공사·엔지니어링공제조합 49~68)를 잡지 못함. CQ-05 현대건설 1,050 → 6개 추가 제외 시 322행(-69%), 삼성전자 4,572 → 3,995. 스키마·질의 변경 없음(`$hub_ids`로 가능) → 9장 요청 4.
- 매핑 5.1(측정), 5.4(허브 효과·공제조합), 4.4(CartesianProduct 무해) 갱신.

### 항목 9. R-5 — 기록

매핑 4.4에 실데이터 실측 추가: 01N52 빈 DB 첫 `compute_valid_to` 1건(2회차 0), 01N50 `coverage()`의 없는 레이블, 03N90 관계 MERGE 배치당 1건(1×1 유니크 조회, 무해). F-09는 오류로 다루지 않고 숨기지도 않는다. 조치 없음.

## 3. 스키마 버전 판단 — v0.1.3

매핑 규칙(6장 valid_to: 같은 기준일 뒤 접수본 + 하한, 2.3 R-1) **와** SHACL(`disclosedAt <= validTo`)이 바뀌므로 캔버스 10장 기준에 따라 "보완 3"이 아니라 **v0.1.3**. `ontology/kgraph.ttl`: `owl:versionIRI <…/0.1.3/>`, `owl:versionInfo "0.1.3"`, `owl:priorVersion <…/0.1.2/>`, `dcterms:modified 2026-12-03`, `kg:validTo` 정의 문구. `shapes.ttl`·`examples.ttl` 머리 줄, `cq_queries/README.md` 머리 줄, `neo4j_mapping.md` 제목·버전 줄, `docs/04_ontology_spec.md` 머리·6.4·9·11·12(변경 이력)·13.6 제목·**15장 신설**. ID 공식·0.4 모델 필드·클래스·속성 집합 변경 없음, CQ SPARQL·기대 결과 변경 없음(CQ 케이스 수 26 그대로).

## 4. 영향 기능 목록

| 기능 | 영향 | 바뀌는 동작 | 재작업 |
|---|---|---|---|
| **F-09** | 있음 | `compute_valid_to`: 보고서(primary evidence rcept_no) 단위로 범위 키 안 (basis_date, rcept_no) 정렬, 바로 다음 보고서 N으로 `valid_to = max(N.rcept_dt, disclosed_at)`. 단위 테스트 기준 매핑 6장 끝 | **필요**(programmer) → integrator 7687 재계산 |
| **F-03** | 있음 | `_ratio`가 0~100 밖이면 None(anomaly 건수 유지) + 리포트에 행 목록(corp_code, rcept_no, API, 원문 이름, 원문 값) | **필요**(programmer, R-1) → 캐시 재정규화(DART 0) |
| F-08 | 없음(코드) | 입력 5행 share_ratio None → 출력 5행만 바뀜 | 재실행만(F-03 뒤) |
| F-11 | 경미 | `get_industry_peers` `peer:Listed` → `peer:Entity:Listed`(결과 동일) | 선택(권장, 비차단) |
| F-12 | 없음 | 질의 규칙 불변. 과거 as_of 3사 중복 엣지 감소는 데이터 효과 | 없음 |
| F-28 / T-36 | 경미 | 기본 as_of 골든 불변. 3사 과거 as_of 경로, R-1 5관계, 에이직랜드 CQ-02는 피하거나 재적재 후 확인 | T-36 담당 확인 |
| F-10 (M2) | 있음 | SHACL `disclosedAt <= validTo` | 구현 시 반영(코드 아직 없음) |
| F-00 | 없음 | - | 없음 |

## 5. 9장 경계 밖 요청 (pm 행 신설)

1. **F-09 재작업 행**(programmer, sonnet 가능): `src/kgraph/store/loader.py` `compute_valid_to`를 매핑 6장 v0.1.3대로 + 단위 테스트(매핑 6장 "단위 테스트 기준" 4건 + 멱등). 근거: 매핑 6장·6.1, 이 보고서 항목 1.
2. **F-03 재작업 행**(programmer, R-1 (나)): `src/kgraph/ingest/dart/ownership.py` `_ratio` 범위 밖 → None, 리포트 행 목록, 단위 테스트. 이어서 캐시로 FY2022·FY2025 raw_relations 재생성(DART 0, 기대: 5행의 share_ratio만 None, 나머지 행 동일 — diff 확인) → F-08 재실행(기대: relations 5행만 변경, relation_id 불변).
3. **integrator 재적재**(1·2 QA PASS 뒤 한 번에): `--all` 멱등 재실행으로 충분(relation_id 불변이라 reset 불필요). 기대값: relations inserted 5 / rejected 0 / 총 98,912, valid_to 값 변경 = U-04 32 + 하한 48 = **80**(R-1 5관계는 새로 계산), 열림 56,095·닫힘 42,817, 검증 질의 "같은 범위 키·basis에서 가시 구간이 겹치는 평행 쌍 = 0"과 "valid_to < disclosed_at = 0". 허브 목록 재계산 불필요(항목 5 근거)하나 D-105 질의로 49개 불변 확인. 순서: T-35 review → pm 판정 → 1·2 병렬 → QA → 재적재 → T-36 영향분 갱신 → T-37/T-38. 1만 먼저 끝나면 F-09만으로 재계산 가능(R-1은 다음 재적재 — 예: T-33 — 에 묶어도 됨, 그동안 D-105 한계 유지).
4. **허브 기준 보완 검토(pm, D-105)**: 들어옴 위주 비상장 공제조합 6개(01643635, UNR:e5c004493660, UNR:2f8933727c00, UNR:f131a281fc79, UNR:5caa8dd2d9b1, UNR:0a265d22785c)를 허브에 넣을지. 근거 항목 8. 스키마 변경 아님(`config/hub_nodes.yaml`).
5. **planner**: `docs/02_features.md` 3장 U-04 → 해소(T-35, 매핑 6.1 v0.1.3), F-09 valid_to 설명에 "같은 기준일 더 늦은 접수본도 다음 보고서, disclosed_at 하한", F-03 완료 조건에 "범위 밖 지분율 None + 행 목록"(다음 planner 호출에 묶어).
6. **F-11 CQ-09 동급 질의**(선택): `peer:Entity:Listed`. 필수 아님 → 행 신설 여부 pm 재량. F-12 코드 변경 필요 **없음**.
7. T-38 참고: CQ-04 4홉 시간(참고 4~6s)과 QPP·양방향 분할 후보(매핑 5.1).

## 6. 검증

```
$ .venv/Scripts/python ontology/tools/validate.py
  ... [PASS] validTo < disclosedAt → 위반 검출 (Value does not conform to Shape kgs:RelationCommon)
  ... [PASS] validTo = disclosedAt → 위반 없음 (v0.1.3)
CQ 케이스 26/26 통과
전체 실패 0건            (PASS 48개, 종료 코드 0)

$ .venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider
714 passed, 249 deselected, 1 warning in 42.34s
```

- CQ-09.cypher 변경은 `neo4j` 마커 테스트(`tests/query/test_service_cq.py`, 7688)에서 쓰이나 이 작업은 7688을 쓰지 않는다(캔버스 7장). 7687에서 원본과 수정본 결과 동일(307행) 확인. pm/QA가 다음 7688 실행 때 같이 확인 바람.
- 7687 쓰기 0(알림 파일 "쓰기 없음"), 실행 질의는 MATCH/RETURN 읽기와 PROFILE 읽기뿐. DART 0(사용량 11,941 전후 동일).
- 동시 읽기: T-36(GPT) 7687 읽기 시작이 13:37(`docs/claude_gpt/2026-12-03_T-36_gpt.md`)로 이 작업의 읽기 종료(13:33) 뒤라, 측정 시간은 단독 실행 값이다(그래도 PROFILE 오버헤드 때문에 참고값, 판정은 T-38).

## 부록 A. 32쌍 시뮬레이션 질의 (읽기 전용)

```cypher
MATCH (s)-[r:HOLDS_SHARES]->(t)
MATCH (e:Evidence {evidence_id: r.evidence_ids[0]})
WITH e.filer_id AS f, e.api_endpoint AS api, r.basis_date AS b, s, t, r, e
WITH f, api, b, collect({s:s, t:t, r:r, rc:e.rcept_no, rdt:e.rcept_dt}) AS xs, collect(DISTINCT [e.rcept_no, e.rcept_dt]) AS reps
WHERE size(reps) > 1
UNWIND xs AS x
WITH x, [p IN reps WHERE p[0] > x.rc | p] AS later
WITH x, CASE WHEN size(later) = 0 THEN x.r.valid_to
             ELSE reduce(m = later[0][1], p IN later | CASE WHEN p[1] < m THEN p[1] ELSE m END) END AS new_vt
WITH x.s AS s, x.t AS t, x.r AS r, new_vt
WITH s, t, r.basis_date AS b, r.holder_role IS NOT NULL AS hr, coalesce(r.share_class,'UNSPECIFIED') AS sc,
     collect({rid: r.relation_id, d: r.disclosed_at, old: r.valid_to, new: new_vt}) AS g
// 그룹 안 두 관계의 [d, old) 구간 겹침(현재)과 [d, new) 구간 겹침(규칙 적용 후)을 센다
RETURN count(*) AS groups, sum(size(g)) AS rels, ...
```
결과: `groups 32, rels 64, pair_groups 32, rels_vt_changed 32, parallel_groups_now 32, parallel_groups_after 0`. 값 비교 질의(coalesce로 null 포함): 5키 모두 `identical = pairs`(4, 11, 5, 7, 5).
