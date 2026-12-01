# 온톨로지 프로젝트 — 에이전트 팀 운영 규칙

메인 세션(오케스트레이터)은 직접 구현하지 않고 아래 에이전트를 순서대로 호출한다. 에이전트 정의는 `.claude/agents/`에 있다.

## 팀 구성
| 에이전트 | 역할 | 모델 |
|---|---|---|
| planner | 기획(PRD, 기능 목록, 마일스톤, Competency Questions) | opus |
| ontology-architect | 온톨로지 스키마 설계·검증 (스키마 단일 소유자) | fable |
| pm | 작업 분배, 완료 판정, 마일스톤 Go/No-Go | opus |
| programmer (n개) | 기능 1개씩 구현 + 단위 테스트 | sonnet (어려운 기능은 opus) |
| qa-tester | 기능 검증, 테스트 보강, 코드 리뷰 | sonnet |
| integrator | 기능 통합, E2E 테스트, 실행 환경 | opus |
| evaluator | 실사용 관점 독립 평가 | opus |
| doc-writer (선택) | README/가이드/CHANGELOG | haiku |

## 표준 흐름
1. planner → `docs/01_prd.md`, `02_features.md`, `03_milestones.md`
2. **사용자 확인** (범위·기술 스택)
3. ontology-architect → `ontology/`, `docs/04_ontology_spec.md`
4. pm → `docs/tasks.md` 작업 분해·배정
5. programmer × n (독립 작업은 병렬) → 각 작업 `review`
6. qa-tester → PASS/FAIL (FAIL이면 5로 되돌림)
7. pm → 작업 `done` 판정
8. integrator → 통합 + E2E
9. evaluator → `docs/eval/eval_M{n}.md`
10. pm → 마일스톤 Go/No-Go, 다음 마일스톤 또는 planner에게 재기획 요청
11. (선택) doc-writer

## 공통 규칙
- 에이전트 간 정보 전달은 대화가 아닌 `docs/` 파일로 한다. 호출 시 작업ID·참조 문서 경로를 명시한다.
- 온톨로지 스키마는 ontology-architect만 수정한다.
- 작업 상태 `done`은 pm만 지정한다.
- 결정 사항은 `docs/decisions.md`에 append.
