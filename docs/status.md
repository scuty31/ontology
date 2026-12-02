# 상태 보고 (status)

- 마지막 점검: 2026-12-02 (pm, 2일차 단계 B 판정 — T-07b·T-09·T-10·T-16 done, D-65)
- 현재 마일스톤: **M1 — 최소 그래프 + 경로 탐색** (LLM·UI 없음)
- 작업 보드: `docs/tasks.md` (M1 작업 44개: T-01~T-41 + T-07a·T-07b·T-09a)

## 1. 진척

| 구분 | 값 | 근거 |
|---|---|---|
| M1 작업 done | **15 / 44 (34%)** | T-01~T-08, T-07a, T-07b, T-09, T-10, T-11, T-12, T-16. 이전 점검 11/43(26%) |
| review | 1 | T-13(QA는 T-19, T-16 중 코드 변경분 포함) |
| doing | 2 | T-14(F-11, 테스트 인스턴스 사용 중), T-20(F-08) |
| M1 DoD 충족 | 0 / 9 | `docs/03_milestones.md` M1 DoD 체크리스트 미체크. SC-01 수치 근거(Entity 4,023, 현재 상장 2,770)는 확보, 판정은 T-34 coverage |
| 온톨로지 검증 | 통과 | `validate.py` CQ 26/26(T-01 시점). 스키마 변경 없음 |
| 테스트(부분) | 통과 | pm 재실행 2026-12-02 `pytest -q tests/ingest tests/common` → **391 passed, 1 deselected**(16.57s). neo4j 전체는 T-10 QA 출력 450 passed/2 skipped(성능)/1 xfailed(T-09a 대상) 인용, pm은 T-14 사용 중이라 미실행. 이전: pm 재실행 2026-12-01 밤 `.venv/Scripts/python -m pytest -q tests/ingest tests/common` → **373 passed, 1 deselected**(13.44s, xfail 0). neo4j 테스트는 미실행(T-10 QA가 테스트 인스턴스 사용 중 중단) → **다음 세션 시작 시 `scripts/neo4j.py reset-test` 후 `KGRAPH_REQUIRE_NEO4J=1 pytest -q` 전체** |
| F-00 공통 계약 | done | T-03/T-04 |
| F-01 DartClient | done | T-07/T-08 PASS, T-07a·T-07b 재검증 PASS(`docs/qa/T-08.md`) |
| F-02 기업 마스터 | **done** | T-11/T-12 PASS(`docs/qa/T-12.md`). Entity·Evidence 각 4,023행 |
| F-03 지분 수집 | 코드 review, 표본 done | T-13 review. T-16 done(`docs/reports/f03_sample_findings.md`). 범위 D-64(안 1). 다음 T-17 |
| F-09 GraphLoader | **done** (+T-09a todo) | T-10 PASS(`docs/qa/T-10.md`). 경미 이슈 1 보완 T-09a(T-34 전) |
| F-32 실행 환경 | Neo4j 부분 done | T-05 + T-06(실데이터 인스턴스 기동, 5.26.34 community, nodes=0). `docker ps` 두 인스턴스 healthy. 남은 것 T-28·T-29 |

### 실데이터 현황
| 항목 | 값 | 근거 |
|---|---|---|
| Entity(종목코드 보유 법인) | 4,023 | `data/normalized/entities/dart_master.jsonl` 4,023행 |
| 시장별 | KOSPI(Y) 828 / KOSDAQ(K) 1,834 / KONEX(N) 108 / 구분 E 1,253 | `docs/qa/T-12.md` |
| SC-01 분모(D-61) | **Y/K/N 2,770** (E는 별도 집계, Entity 유지) | D-61 |
| 개황 조회 실패 | 0 | `docs/qa/T-12.md` |
| DART 사용량(2026-12-01) | **4,412 / 19,000** (T-11 약 4,024 + T-16 약 388) | `data/cache/dart_usage.json` |

## 2. 완료·차단 작업

- **2026-12-02 판정(D-65)**: done T-07b·T-09·T-10·T-16. 신설 T-09a(F-09 props 예약 키 제거, T-34 전 필수). T-19에 T-16 중 ownership.py 변경 3건 재확인 지시. T-18 비고에 D-64(수집 범위 안 1, 약 12,500호출) 반영. blocked 없음

이전(2026-12-01 밤):

- done(이번 점검): T-06, T-07a, T-11, T-12 (D-63). 누적 done 11건
- review 유지: T-07b(소규모, 다음 세션 QA 재실행 1회 후 done), T-09(T-10 PASS 후), T-13(T-19 PASS 후)
- 중단: **T-10**(F-09 QA, 사용자 마감 요청으로 중단, 판정서 미작성) / **T-16**(F-03 표본, DART 약 388건 호출 후 마감으로 중단, `docs/reports/f03_sample_findings.md` 미작성)
- blocked: 없음
- 결정 반영: D-61(SC-01 분모 = Y/K/N 2,770), D-62(F-03 전체 범위는 T-16 결과로 T-17에서 결정, 한도 초과 시 날짜 분할)
- planner 후속: PRD SC-01 문구 정정(D-61) — tasks.md T-11 비고에 기록. PRD는 pm이 수정하지 않음

## 3. 리스크 (상위 순)

| # | 리스크 | 영향 | 대응 |
|---|---|---|---|
| R1 | **엔터티 해소 정확도(SC-03 95%)** | M1 DoD 핵심 | F-08 opus 배정(T-20/T-30/T-31), T-16 표본으로 조기 튜닝, 미달 시 변경 행만 재검수(T-33) |
| R2 | **U-06·U-01/U-02 결과가 공통 계약 변경 가능성** | done인 F-00 재작업 | T-16 → T-17을 전체 수집 전에 둠. T-16 분석 문서가 아직 없어 T-17 착수 불가 |
| R3 | Cypher CQ 미실행 + SC-05 성능 | F-11/F-12 재작업 | T-05 실측으로 일부 해소. CQ 픽스처 실행(T-14/T-21), 실데이터 성능(T-38) 남음 |
| R3a | 관계 일반 인덱스 계획 문제(D-56) | T-34 적재 시간 | T-23 결정, T-34 의존에 T-23 |
| R4 | **DART 일일 한도** — 오늘 4,412 사용. F-03 전체(T-18)는 대상이 Y/K/N 2,770이면 2년×2API 약 1.1만 건, E 포함 4,023이면 약 1.6만 건(추정 = 대상 × 4) | 수집 지연 | D-62: 범위는 T-17에서 결정, 한도 초과 시 날짜 분할(재개 기능 있음, T-13) |
| R5 | `.env` 접근(보안) | API 키 유출 가능성 | **대응 완료(일부)**: `.claude/settings.json` deny 규칙 21개(커밋 69add3d: Read/Edit `.env`, cat·head·tail·grep·rg·sed·awk·Get-Content 등). 한계: 명령 문자열 패턴 차단이라 다른 형태(스크립트 안에서 여는 경우 등)는 막지 못함 → tasks 1장 5항 규칙과 `get_settings()` 단일 경로 유지 |
| R6 | Windows 파일 잠금(PermissionError) | 수집 중단 | T-11 실데이터에서 발생 → T-07b(client 원자적 쓰기 재시도) + corp_master `_get_json_retry`로 대응, 이후 개황 실패 0. T-07b QA 대기 |
| R7 | 사람 작업량 — T-32 3~4시간 + T-37 1~2시간(추정) | 임계 경로 지연 | 준비 시점 사전 공지 |
| R8 | Neo4j 테스트 인스턴스 동시 사용·중단 상태 | 거짓 FAIL | D-57(3) 잠금. T-10 중단으로 테스트 DB 상태 불명 → 다음 세션 reset-test 먼저 |
| R9 | 종목코드 영숫자 78건(`0010V0` 등) | 하위 기능 정규식 오류 | T-12 경미 이슈. F-03·F-08·F-11·F-22에서 `[0-9A-Z]{6}` 사용 |

## 4. 사용자 확인 필요

- 없음(이번 점검 기준). D-64(2일차 계획·수집 범위 안 1) 승인 완료. 앞으로 예정: T-32 SC-03 검수(W6), T-37 골든 확인(W7, D-51).

## 5. 다음 액션 (우선순위 순)

**2026-12-02 단계 B 이후**
1. ontology-architect → **T-17**(U-01/U-02/U-06/U-07, `f03_sample_findings.md` 권고 검토) — 임계 경로, 지금 착수 가능
2. programmer → **T-14** 계속(F-11, doing) → qa-tester T-15
3. programmer(opus) → **T-20** 계속(F-08, doing)
4. programmer → **T-09a**(작음, neo4j 테스트는 T-14와 시간 분리)
5. programmer → **T-18**(T-17 done 후, D-64 범위) → T-19(ownership.py 변경 3건 재확인 포함)

이전(2026-12-01 밤 기준, 참고):

0. **세션 시작 점검**: `scripts/neo4j.py reset-test` → `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q` 전체(skip 0 확인)
1. **qa-tester → T-10 재개**(F-09 검증, `docs/qa/T-10.md`). PASS면 pm이 T-09·T-10 done. 이어서 같은 qa-tester가 T-07b 재검증 1회(`docs/qa/T-08.md` append)
2. **programmer → T-16 재개**: 캐시로 재실행(추가 DART 호출 0 기대) → `docs/reports/f03_sample_findings.md`(stock_knd·relate 빈도표, U-06, U-07, E 법인 데이터 반환율·호출 수)
3. **ontology-architect → T-17**(U-01/U-02/U-06/U-07 + D-62 수집 범위)
4. **integrator → 기업 4,023개 실데이터 적재**(T-09 done 후, 실데이터 인스턴스 7687) — 원래 T-34 범위의 일부를 앞당기는 것이라 오케스트레이터가 작업 행 추가 또는 T-34 분할 필요. T-23(D-56 유니크 제약) 결정 전이면 관계 없이 엔터티·근거만 적재해 위험 낮음
5. **programmer → T-18 전체 지분 수집**(T-17 후, 날짜 분할 가능) / **programmer(opus) → T-20 F-08 구현**(착수 조건 T-12 done·T-13 review 충족, 병렬 가능)
6. 그래프 레인: T-10 done 후 T-14(F-11)

## 운영 기록
- 2026-12-01 저녁: 에이전트 사용량 한도(5시간 제한, 22:40 KST 해제)에 걸려 T-05(integrator)·T-08(qa-tester)이 중단 → 해제 후 같은 에이전트를 재개해 완료. 중단 중 오케스트레이터가 git init·초기 커밋(5f1113d) 수행.
- 2026-12-01 밤: 사용자 요청으로 일시 정지. T-09(F-09)·T-11(F-02)·T-13(F-03 코드) 에이전트를 작업 중 중단 — 산출물은 미완성·미검토 상태로 작업 트리에 남음(커밋 안 함). tasks.md 상태는 doing 유지. T-07a는 QA PASS, PM 판정 대기. T-11 실데이터 수집은 시작 전(DART 사용량 1건). 재개 시 같은 에이전트를 이어서 실행하고, 재개 전 미완성 파일을 점검할 것.
- 2026-12-01 밤(재개 후): `.env` deny 규칙 21개 추가(커밋 69add3d). T-09·T-11·T-13 재개 완료(review). T-07b 추가(Windows 파일 잠금). T-11 실데이터 4,023 수집, T-12 PASS. 사용자가 `.env`에 Neo4j 값 입력 → 실데이터 인스턴스 기동(T-06). D-61·D-62 사용자 결정. 마감 요청으로 T-10·T-16 중단. pm 마감 판정 D-63.
