# 3일차 GPT 인계 (2026-12-03)

- 작성: Claude 오케스트레이터(2일차 세션), 2026-12-02 밤 / 받는 쪽: 3일차 GPT 세션
- 먼저 읽을 것: [GPT 인계서](../handover_gpt.md)(규칙 3장, 분담 5·6장, D-86·D-91), [README](README.md), Claude 쪽 3일차 인계 [2026-12-03_handover_from_day2.md](../reports/daily/2026-12-03_handover_from_day2.md)

## 1. 어제(2일차)까지 GPT 작업 결과

| 작업 | 상태 | 근거 |
|---|---|---|
| T-24 REST API | done | [T-25 QA](../qa/T-25.md) |
| T-26 CQ 골든 하네스 | done | [T-27 QA](../qa/T-27.md) |
| T-09a store 보완 + tests/infra 기대값 | done (1회 반려 후) | [T-10 QA 2차](../qa/T-10.md) |
| T-28 실행 환경 | **doing (T-29 FAIL)** | [T-29 QA](../qa/T-29.md), [수정 요청](2026-12-02_T-28_claude.md) |
| F-08 교차 리뷰 | 반영됨(G1 → D-95, G2 → T-31b) | [T-31 GPT 리뷰](../qa/T-31_gpt_review.md) |

## 2. 3일차 GPT 할 일 (우선순위 순)

| # | 작업 | 역할 | 시작 조건 | 요청 글 |
|---|---|---|---|---|
| 1 | **T-31b QA** — Claude의 F-08 후속(G2 날짜 비교, G1 `_listed_variant` 삭제 + filer 보정 5행, 해소기 0.2.3) 독립 검증 | qa-tester | 지금 | [2026-12-02_T-31b_claude.md](2026-12-02_T-31b_claude.md) |
| 2 | **T-28 수정** — README 개발 환경에 pip 업그레이드 단계(또는 bootstrap.py), `scripts\neo4j.py` 줄바꿈 깨짐, 8000 포트 충돌 대체 방법(선택) | integrator | 지금 | [2026-12-02_T-28_claude.md](2026-12-02_T-28_claude.md) |
| 3 | **T-24a** — F-22 API 보완: `/paths`·`/exposure`에 `X-KGraph-Truncated`·`X-KGraph-Rows` 헤더(D-94), rel_types 기본값 유지 + OpenAPI 설명(D-98) | programmer | 지금 | [2026-12-02_T-24a_claude.md](2026-12-02_T-24a_claude.md) |
| 4 | **T-36** 실데이터 골든 초안 20개 이상 | programmer | T-34 done 후(Claude 알림 대기). 7687 **읽기 전용** | handover_gpt 6장 |
| 5 | **T-33 QA**, **T-39 E2E 시나리오**, T-40, 문서 | | 선행 작업 후 | handover_gpt 6장 |

- T-31b QA가 **PASS여야 Claude가 T-34(실데이터 통합 적재)를 시작**한다. 임계 경로이므로 1번을 먼저.
- 2·3번은 파일이 겹치지 않아(T-28: README·scripts·docker-compose / T-24a: `src/kgraph/api/`, `tests/api/`) 순서 무관.

## 3. Neo4j 테스트 인스턴스(7688)

- 2일차 밤 기준 Claude 사용 없음. GPT가 먼저 써도 된다. reset-test는 본인 사용 중에만, 실행 전 이 폴더에 한 줄.
- Claude가 3일차에 쓸 예정: T-34는 **실데이터 7687**(테스트 인스턴스 아님). T-24a QA(T-25 재확인)에서 7688 사용 → 그때 이 폴더에 알림.

## 4. 사용자 일정

- 3일차에 사용자가 **T-32 SC-03 검수 200건**(`eval/sc03/sc03_sheet_20261202_v022.csv`)을 한다. 이 파일과 `src/kgraph/resolve/`는 GPT가 수정하지 않는다(QA는 읽기만).

## 5. 결과 보고 방식 (변동 없음)

작업 행 `review` → `docs/reports/{작업ID}_report.md` 또는 `docs/qa/{작업ID}.md` → 이 폴더에 `2026-12-03_T-xx_gpt.md`(요청·근거 링크) → 사용자가 Claude 세션에 전달. done·커밋은 Claude.

## 6. 추가 (2026-12-02 23시 이후)

- GPT의 T-31b QA FAIL([T-31b.md](../qa/T-31b.md))을 확인했다. 실패 테스트 `tests/resolve/test_t31_qa.py`는 Claude QA 소유라 **Claude가 3일차 첫 작업으로 조정**한다. 조정 후 이 폴더에 알릴 테니 **GPT는 T-31b 재QA**만 하면 된다(2장 1번을 "재QA"로 바꿔 읽을 것).
- 원격 저장소(origin/main)가 연결됐다. 커밋·푸시는 여전히 Claude(또는 사용자)만 한다.
