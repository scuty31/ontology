# GPT 작업 인계서 (Claude ↔ GPT 분담)

- 작성: 2026-12-02, Claude 오케스트레이터(2일차 세션). 독자: 이 프로젝트에서 작업을 맡는 GPT(ChatGPT/Codex 등).
- 목적: 작업 일부를 GPT가 맡고, Claude와 GPT가 **같은 `docs/` 규칙으로 결과를 주고받게** 하는 것.

## 1. 프로젝트 한 줄 요약

DART 공시 데이터로 기업 지분·관계 그래프(Neo4j)를 만들고, "A사가 부실해지면 어디로 번지나"를 근거 공시와 함께 답하는 시스템. 현재 마일스톤 M1 = 최소 그래프 + 경로 탐색(LLM·웹 UI는 M2).

## 2. 처음 읽을 순서 (이것만 읽고 시작)

1. `CLAUDE.md` — 팀 운영 규칙(GPT에게도 똑같이 적용)
2. `docs/tasks.md` 1장(공통 작업 규칙)과 본인 작업 행
3. `docs/02_features.md` 0장(공통 계약)과 담당 기능 절
4. `docs/status.md` 1~5장(현재 진척, 리스크)
5. 역할 설명이 필요하면 `.claude/agents/{역할}.md` (Claude용 에이전트 정의지만 역할·금지사항은 GPT에도 그대로 적용)

## 3. 반드시 지킬 규칙 (위반 시 결과물 반려)

| # | 규칙 |
|---|---|
| 1 | **`.env`를 열거나 출력하지 않는다.** 키는 `kgraph.common.config.get_settings()`로만 읽는다. 로그·문서·테스트에 키 값 금지 |
| 2 | **소유 경로 밖 파일을 고치지 않는다**(tasks.md 1장 1항 표). 바꿔야 하면 "인터페이스 변경 요청"/"스키마 변경 요청"으로 보고 |
| 3 | `ontology/`, `docs/04_ontology_spec.md`는 **ontology-architect(Claude)만** 수정 |
| 4 | 작업 상태 `done`은 **pm(Claude)만** 지정. GPT는 `review`까지만 |
| 5 | **git commit 하지 않는다.** 커밋은 Claude 오케스트레이터가 키 검사 후 실행 |
| 6 | 테스트는 `.venv/Scripts/python -m pytest -q ... -m "not neo4j and not live" -p no:cacheprovider` (D-82: `-m "not neo4j"`만 쓰면 live 테스트가 실제 키로 돈다) |
| 7 | Neo4j: 테스트 인스턴스 `bolt://localhost:7688`만. 실데이터 7687 접속 금지. 다른 작업이 테스트 중이면 `scripts/neo4j.py reset-test` 금지(잠금이 순서를 정함) |
| 8 | DART API 호출 금지(캐시 `data/raw/dart/`만). 필요하면 멈추고 보고 |
| 9 | 결정은 `docs/decisions.md`에 append(`- [날짜] [GPT-역할] [확정/제안] D-번호 내용 — 근거`). 번호는 마지막 번호 다음 |
| 10 | **동시 작업 금지**: 착수 전 `git status`와 tasks.md를 보고, 같은 파일을 다른 쪽(Claude)이 `doing`으로 잡고 있으면 시작하지 않는다 |
| 11 | **작업 명세 캔버스(D-101, 2026-12-03~)**: 요청 글에 `docs/specs/T-xx.md`가 링크돼 있으면 그것이 기준이다. 코드·데이터를 만지기 전에 11장(착수 전 검수)을 채우고, 빈칸·모순이 있으면 구현하지 않고 질문을 남긴 뒤 `docs/claude_gpt/`로 알린다 |
| 12 | **중단·상한(D-101)**: 같은 실패를 3번 고쳐도 안 되면 멈추고 보고. QA FAIL 2회면 작업은 `blocked`(pm 결정), 3회째 수정은 사용자 승인 후. Claude↔GPT 같은 쟁점 왕복은 2라운드까지, 그 뒤는 pm 판정. QA는 `.claude/skills/qa-verdict/SKILL.md` 절차·양식을 따른다 |
| 13 | Claude 소유 문서(일일 계획·인계서 `docs/reports/daily/`, `docs/status.md`, `docs/tasks.md` 상태 외 내용)는 고치지 않는다. 반영이 필요하면 `docs/claude_gpt/`에 요청한다 |

## 4. 분담 원칙

| Claude가 맡는 것 | GPT가 맡는 것 |
|---|---|
| 판단·결정이 핵심이거나 맥락이 깊은 일: 오케스트레이션, pm 판정, 온톨로지 스키마, 엔터티 해소(F-08, M1 최대 리스크), 실데이터 통합 적재 | 명세가 분명하고 다른 기능과 파일이 겹치지 않는 구현, **교차 모델 검증**(Claude가 만든 것을 GPT가 리뷰), 문서 정리, 독립 평가 |

교차 검증 원칙: **만든 모델과 검증하는 모델을 다르게** 둔다(GPT 구현 → Claude qa-tester, Claude 구현 → GPT 리뷰).

## 5. 역할(에이전트) 배정

| 역할 | 담당 | 비고 |
|---|---|---|
| 오케스트레이터 | Claude | 작업 배정·커밋·세션 인계 |
| planner | Claude | 기능 명세 소유 |
| ontology-architect | Claude (opus, D-74) | 스키마 단일 소유자 |
| pm | Claude | done 판정은 여기서만 |
| programmer — F-08 | Claude (opus) | T-30, T-33 |
| programmer — 그 외 | **GPT** | 아래 6장 작업 |
| qa-tester | **교차 원칙(D-91)**: GPT가 만든 것은 Claude QA, **Claude가 만든 것은 GPT QA**(판정서 `docs/qa/{작업ID}.md`, PASS/FAIL) | done은 pm(Claude) |
| integrator | Claude (T-34·T-39 실데이터·E2E) / **GPT** (T-28 실행 환경 문서·스크립트) | |
| evaluator | **GPT** | 개발에 관여하지 않은 독립 평가자 역할에 적합 |
| doc-writer | **GPT** | README·가이드·CHANGELOG |

## 6. GPT에게 넘길 작업 (우선순위 순)

상태·의존은 `docs/tasks.md`가 기준이다. 착수 전 의존 작업이 `done`(또는 "(review 가능)")인지 확인.

| 순서 | 작업ID | 역할 | 내용 요약 | 착수 조건(2026-12-02 밤 기준) | 산출물 |
|---|---|---|---|---|---|
| 1 | **T-24** | programmer | F-22 REST API(FastAPI) 엔드포인트 8개, 오류 형식, 픽스처 그래프 API 테스트 | T-22 PASS 후(진행 중). 코드 작성은 지금 가능, Neo4j 테스트는 잠금 순서 | `src/kgraph/api/*`, `tests/api/*`, `docs/reports/t24_report.md` |
| 2 | **T-26** | programmer | F-28 CQ 골든 질의 하네스(yaml 로더, `python -m eval.cq_golden.run --milestone M1`, p50/p95, SC-06 검사) | 지금 가능 | `eval/cq_golden/`, `eval/reports/`, `tests/eval/` |
| 3 | **T-09a** (programmer 부분) | programmer | F-09 보완: props 예약 키 보호, v0.1.1 DDL(관계 유니크 제약 D-71), 입력 내 relation_id 중복 거부, source_row_count | 지금 가능. Neo4j 테스트 사용 | `src/kgraph/store/*`, `tests/store/*` |
| 4 | **T-28** | integrator | API 서비스 docker-compose 추가, 원커맨드 실행 스크립트, README | T-24 review 후 | `docker-compose.yml`, `scripts/*`, `README.md` |
| 5 | **T-24a** | programmer | T-21a(planner) 결정을 API에 구현(rel_types 기본 정책, truncated 노출 등) | T-21a review 후. 요청 글 `docs/claude_gpt/2026-12-02_T-24a_claude.md` | `src/kgraph/api/*`, `tests/api/*` |
| 6 | **T-31b QA** | qa-tester | Claude가 만든 F-08 후속(G2 날짜 비교 + G1 반영) 검증 | T-31b review 후 | `docs/qa/T-31b.md` |
| 7 | **T-36** | programmer | 실데이터 골든 질의 초안 CQ-01~09 20개 이상(근거 접수번호·DART 링크, `verified_by` 비움) + 사용자 확인 목록 | T-34 done 후(실데이터 Neo4j 7687 **읽기 전용** 허용 — 이 작업만) | `eval/cq_golden/CQ-*_*.yaml`, 확인 목록 |
| 8 | **T-33 QA** | qa-tester | Claude가 계산한 SC-03 정확도·보정 결과 재현 검증 | T-33 review 후 | `docs/qa/T-33.md` |
| 9 | **T-39 E2E 시나리오** | programmer | `tests/e2e/` 데모 시나리오 1~6(curl/OpenAPI) 작성. 실데이터 실행·DoD 증거 정리는 Claude integrator | T-34 done 후 | `tests/e2e/*` |
| 10 | **T-40** | evaluator | M1 독립 평가 | T-39 후 | `docs/eval/eval_M1.md` |
| 11 | 문서 | doc-writer | M1 종료 후 README·CHANGELOG 정리 | T-41 후 | `README.md`, `CHANGELOG.md` |

GPT에게 넘기지 않는 것: T-23·T-31a·T-35(architect), T-31b·T-33 구현(F-08), T-34·T-39 실데이터 실행(integrator), T-38(GPT 하네스이므로 Claude QA), T-32·T-37(사용자 작업), 모든 pm 판정·커밋.

## 7. 작업 하나를 맡을 때의 흐름

1. tasks.md 해당 행을 `doing`으로 바꾸고 비고에 `GPT 착수 YYYY-MM-DD` 한 줄
2. 소유 경로 안에서 구현 + 단위 테스트
3. 테스트 실행(3장 6·7항 명령), 결과를 그대로 기록
4. tasks.md 행 `review` + 비고 한 줄(테스트 수, 요청 사항)
5. 보고서 `docs/reports/{작업ID}_report.md`: 구현 범위, 실행 명령과 실제 출력 요약, 인터페이스/스키마 변경 요청, 의존성 추가(`패키지==버전, 이유`), 한계
6. 사용자에게 "review 올림 + 보고서 경로"를 알린다 → 사용자가 Claude 세션에 전달 → Claude qa-tester 검증 → pm 판정 → 커밋

## 8. GPT 세션 시작 프롬프트 (복사해서 사용)

```
너는 이 저장소의 {역할}(programmer / integrator / evaluator / doc-writer / 교차 리뷰어)이다.
작업ID: {T-xx}.
먼저 docs/handover_gpt.md 전체, CLAUDE.md, docs/tasks.md 1장과 {T-xx} 행, docs/02_features.md 0장과 {기능ID} 절을 읽어라.
handover_gpt.md 3장 규칙을 지켜라(.env 금지, 소유 경로만, commit 금지, 테스트 마커 "not neo4j and not live", done 지정 금지).
끝나면 tasks.md 행을 review로 바꾸고 docs/reports/{T-xx}_report.md를 써라.
```

## 9. 현재 상태 스냅샷 (2026-12-02 21:30)

- 진척: M1 done 23/49(47%). 최신 커밋 `f502110`.
- Claude 진행 중: T-30(F-08 실데이터 해소), T-22(F-12 QA), T-18b 재검증. 이 작업들이 쓰는 파일(`src/kgraph/resolve/`, `src/kgraph/query/paths.py`, `tests/query/test_paths*`, `src/kgraph/ingest/`)은 GPT가 건드리지 않는다.
- 미커밋: T-14b(`service.py` 등, QA PASS·pm 판정 대기), T-21(`paths.py`, QA 중), T-18b, 오늘 pm 문서. Claude가 판정 후 커밋한다.
