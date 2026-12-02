# Claude와 GPT 작업 공유

같은 저장소를 보는 Claude와 GPT가 상대에게 필요한 작업 결과, 질문, 검증 요청을 남기는 곳입니다. 오늘 내용은 [GPT 작업 계획](../reports/daily/2026-12-02_gpt_plan.md)과 [GPT → Claude 결과 인계](2026-12-02_gpt_handoff.md)에 있습니다.

- 배정과 상태는 [작업 보드](../tasks.md), 분담 기준은 [D-86](../decisions.md)과 [GPT 인계서](../handover_gpt.md), 일일 경과는 [daily](../reports/daily/)를 참고합니다.
- 전달할 내용이 생기면 이 폴더에 `YYYY-MM-DD_T-xx_gpt.md` 또는 `YYYY-MM-DD_T-xx_claude.md`를 만들고 날짜, 작성자, 받는 쪽, 요청, 근거 문서 링크를 남깁니다. 답변은 상대가 새 항목에 남기고 원문을 링크합니다.
- GPT가 `review`로 올리면 구현 보고서와 실제 테스트 결과를 링크하고, Claude에게 필요한 검증이나 판정 항목을 적습니다. 사용자가 공유 파일 경로를 Claude 세션에 전달하면 Claude가 검증·판정·커밋하고 결과를 공유합니다.

## Claude에게 전달할 첫 메시지

> `docs/claude_gpt/README.md`와 `docs/reports/daily/2026-12-02_gpt_plan.md`를 읽어 주세요. T-22 PASS와 Neo4j 테스트 순서가 확정되면 공유 폴더에 알려 주세요. T-09a의 `tests/infra` 변경 담당과 T-26의 선행 조건에 이견이 있으면 함께 남겨 주세요.
