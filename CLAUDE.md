# 온톨로지 프로젝트 — 에이전트 팀 운영 규칙

메인 세션(오케스트레이터)은 직접 구현하지 않고 아래 에이전트를 순서대로 호출한다. 에이전트 정의는 `.claude/agents/`에 있다.

## 팀 구성
| 에이전트 | 역할 | 모델 |
|---|---|---|
| planner | 기획(PRD, 기능 목록, 마일스톤, Competency Questions) | opus |
| ontology-architect | 온톨로지 스키마 설계·검증 (스키마 단일 소유자) | opus |
| pm | 작업 분배, 완료 판정, 마일스톤 Go/No-Go | opus |
| programmer (n개) | 기능 1개씩 구현 + 단위 테스트 | sonnet (어려운 기능은 opus) |
| qa-tester | 기능 검증, 테스트 보강, 코드 리뷰 | sonnet |
| integrator | 기능 통합, E2E 테스트, 실행 환경 | opus |
| evaluator | 실사용 관점 독립 평가 | opus |
| doc-writer (선택) | README/가이드/CHANGELOG | sonnet |

## 표준 흐름
1. planner → `docs/01_prd.md`, `02_features.md`, `03_milestones.md`
2. **사용자 확인** (범위·기술 스택)
3. ontology-architect → `ontology/`, `docs/04_ontology_spec.md`
4. pm → `docs/tasks.md` 작업 분해·배정 + 착수할 작업마다 `docs/specs/T-xx.md` 캔버스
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

## 작업 명세 캔버스 (D-101)
- 새로 착수하는 작업은 pm이 `docs/specs/T-xx.md`(양식 `docs/specs/_template.md`)를 만든다: 요구사항·입력 데이터(버전)·출력·소유 파일·읽기만·금지사항·자원·경계 밖 작업·완료 조건.
- 담당자(programmer·integrator·qa-tester·GPT)는 코드·데이터를 만지기 전에 캔버스 11장(착수 전 검수)을 채운다. 빈칸·모순이 있으면 구현하지 않고 질문만 남긴다.
- 에이전트 호출과 GPT 요청 글에는 캔버스 경로를 함께 준다.

## 판단 절차 스킬 (D-101)
- `.claude/skills/`: `qa-verdict`(QA 판정), `done-verdict`(pm done 판정), `daily-close`(일일 보고·인계), `commit-keycheck`(커밋·키 검사).
- 서브에이전트에는 Skill 도구가 없으므로 호출 프롬프트에 해당 `SKILL.md` 경로를 주고 읽게 한다. 커밋은 오케스트레이터가 `commit-keycheck`로 한다.

## 중단·에스컬레이션 (D-101)
- **시작 금지**: 소유 파일에 남의 미커밋 변경이 있거나, 같은 작업이 다른 세션·에이전트·GPT 담당으로 `doing`이거나, 쓸 공유 자원(Neo4j 7687/7688)에 다른 작업의 사용 알림이 열려 있거나, 캔버스가 확정이 아니면 시작하지 않고 보고한다.
- **실행 중 상한**: 같은 실패를 3번 고쳐도 안 되면, 또는 소유 파일 밖 수정·금지사항 위반이 필요하면 멈추고 보고한다.
- **반려 상한**: 같은 작업 QA FAIL 2회 → `blocked`, pm이 재배정·범위 축소·명세 수정 중 결정. 3회째 수정은 사용자 승인 후.
- **교차 검증 상한**: Claude↔GPT 같은 쟁점 왕복 2라운드 → pm 판정(범위·명세 문제는 사용자).
- 범위 변경, 사용자 작업량 증가, DART 한도 초과 가능성, 비밀값 노출 의심은 바로 사용자에게 올린다.
