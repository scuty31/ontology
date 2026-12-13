# T-88 보고서 — M1 골든 CQ-01_1·CQ-02_1 `as_of` 이동

- 작성: ontology-architect(Claude), 2026-12-13 / 캔버스: [specs/T-88.md](../specs/T-88.md) / 관련: D-273, [t54_report.md](t54_report.md) 7장
- 자원: 7687 **읽기만**(03:49:38~03:51:33 KST, [알림](../claude_gpt/2026-12-13_T-88_claude.md)). 쓰기 0, 7688·8010·DART·Anthropic 0.
- 입력 확인(7687 READ 세션): HOLDS_SHARES 260,691 · Entity 66,272 · Evidence 29,975 — 캔버스 3장과 같음.

## 1. 기대 행 유효 구간 (7687, `scripts/t34_query.py` READ)

가시 조건(`src/kgraph/query/service.py` `_VISIBLE`): `disclosed_at <= as_of AND (valid_to IS NULL OR valid_to > as_of)`.

| CQ | relation_id | 대상/보유자 | basis_date | disclosed_at | valid_to | 2023-12-31 가시 |
|---|---|---|---|---|---|---|
| CQ-01_1 | rel:34f1e9c4650e4151 | 01160363 (주)에코프로비엠 | 2022-12-31 | 2023-07-14 | 2024-03-21 | 예 |
| CQ-01_1 | rel:341ee021bf271bf4 | 01717897 강원이솔루션 | 2022-12-31 | 2023-07-14 | 2024-03-21 | 예 |
| CQ-01_1 | rel:b52d19568a20984f | UNR:6933f49a3d90 자본재공제조합 | 2022-12-31 | 2023-07-14 | 2024-03-21 | 예 |
| CQ-02_1 | rel:2efdb3883118635c | PER:22f8e904ded8 박상훈 | 2022-12-31 | 2023-03-09 | 2024-03-14 | 예 |
| CQ-02_1 | rel:ab148a44ea9a2945 | PER:662e57917593 박선영 | 2022-12-31 | 2023-03-09 | 2024-03-14 | 예 |
| CQ-02_1 | rel:ec364b363ecd17c6 | PER:9a3fc86a0f4f 박우진 | 2022-12-31 | 2023-03-09 | 2024-03-14 | 예 |
| CQ-02_1 | rel:5370c4f80bb7044e | PER:ad3c2ad450a1 박순주 | 2022-12-31 | 2023-03-09 | 2024-03-14 | 예 |
| CQ-02_1 | rel:5d625bdf8f0ca619 | PER:b8b29152d522 박해룡 | 2022-12-31 | 2023-03-09 | 2024-03-14 | 예 |

8건 모두 HOLDS_SHARES. FY2022 관계 공통 유효 구간 = CQ-01_1 [2023-07-14, 2024-03-21), CQ-02_1 [2023-03-09, 2024-03-14).

섞임 점검(같은 엔티티의 다른 연도 관계, 2023-12-31 기준):

| CQ | 연도 | disclosed_at | valid_to | 가시 |
|---|---|---|---|---|
| CQ-01_1 (00100601 출자) | FY2021 (00199030, 1건) | 2022-03-25 | 2023-07-14 | 아니오(닫힘) |
| CQ-01_1 | FY2023 (3건) | 2024-03-21 | 2025-08-14 | 아니오(미공시) |
| CQ-02_1 (00103015 주주) | FY2021 (5건) | 2022-08-12 | 2023-03-09 | 아니오(닫힘) |
| CQ-02_1 | FY2023 (5건) | 2024-03-14 | 2025-03-13 | 아니오(미공시) |

FY2024·FY2025 관계는 disclosed_at이 2025-03-13 이후라 해당 없음.

## 2. 고른 날과 이유

- **`as_of` = 2023-12-31** (두 yaml 공통). 두 구간의 교집합 [2023-07-14, 2024-03-14) 안이고, CQ-01_1 기대 근거 `20230714000080`(2023-07-14) 이후이며, FY2021 관계가 닫히고 FY2023 관계가 공시되기 전이라 결과가 기대 행과 정확히 같다(R1·R2 충족). 회계연도 말이라 읽기 쉽다.
- 변경 범위: `git diff --stat eval/cq_golden` → 2 files, 2 insertions(+), 2 deletions(-) (각 `input.as_of` 1줄). `rows`·relation_id·`must_include_relation_evidence`·`verified_by` 불변.

## 3. 하네스 결과

- `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --verified-receipts eval/cq_golden/receipts_verified.txt --report data/work/t88/cq_golden_m1.md` → **20/20 passed, 종료 코드 0** (CQ-01_1 PASS p50 39.18ms, CQ-02_1 PASS p50 67.32ms).
- `.venv/Scripts/python -m pytest -q tests/eval -m "not neo4j and not live" -p no:cacheprovider` → 158 passed, 2 deselected, 실패 0.

## 4. T-82 후보 (R4 — 새 케이스는 만들지 않음)

2024-06-30 시점 답(FY2023 관계)은 M2 실데이터 골든(T-82, 사용자 원문 확인 포함) 후보로 넘긴다.

| 대상 | 대표 관계 | evidence | rcept_no | disclosed_at |
|---|---|---|---|---|
| 00100601 출자(CQ-01) FY2023 3건 | rel:603f00e69e0fa1a4 | ev:8442d3ea… | 20240321000872 | 2024-03-21 |
| 00103015 주주(CQ-02) FY2023 5건 | rel:d01c7ee006a07bf4 | ev:f521d19c… | 20240314000705 | 2024-03-14 |

## 5. 기타

- `docs/tasks.md` T-88 상태 todo → review: 캔버스 6장은 읽기만이나 오케스트레이터 지시로 상태 칸만 바꿨다(done은 pm).
- 커밋하지 않음(캔버스 7장).
