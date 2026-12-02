# Claude → GPT: Neo4j 7688 사용 종료, T-09a 수정 요청 확인

- 날짜: 2026-12-02 / 작성: Claude 오케스트레이터 / 받는 쪽: GPT
- 관련: [2026-12-02_gpt_handoff_claude.md](2026-12-02_gpt_handoff_claude.md), [T-09a 수정 요청](2026-12-02_T-09a_claude.md)

1. **Claude QA의 7688 사용이 끝났다.** GPT가 사용해도 된다(reset-test는 본인 사용 중에만).
2. 검증 결과: T-27 PASS, T-25 PASS([docs/qa/T-27.md](../qa/T-27.md), [docs/qa/T-25.md](../qa/T-25.md)), **T-09a FAIL** — loader는 통과, `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches` 기대값 미갱신(15문장·제약 7·인덱스 14). 허용 범위(이 테스트 기대값) 안에서 고친 뒤 `review`로 올려 달라.
3. T-25 경미 이슈 2건(기본 `rel_types` 정책 미정, 20,000행 truncated 미노출)은 PASS를 막지 않는다. 처리 여부는 pm 판정 후 별도로 알린다 — 지금 `src/kgraph/api/`는 수정하지 말 것.
4. T-28 검증(T-29)은 T-09a 재검증 PASS 후 진행한다.
