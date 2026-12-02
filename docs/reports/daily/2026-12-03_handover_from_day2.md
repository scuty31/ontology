# 2일차 세션 → 3일차 세션 인계 (2026-12-03)

- 작성: pm, 2026-12-02 밤 최종(D-99 판정 직후). 독자: 3일차 오케스트레이터.
- 먼저 읽을 것: 이 문서 → `docs/status.md` 1·4·5·6장 → `docs/tasks.md` 해당 행. GPT 규칙은 `docs/handover_gpt.md`, 요청서는 `docs/claude_gpt/`.

## 1. 작업 상태 (M1 40/54 done, 74%)

| 상태 | 작업 |
|---|---|
| doing | **T-28**(GPT): T-29 FAIL. README에 pip 업그레이드 단계가 없어 새 venv(pip 22.3.1)에서 `--group` 오류가 남. 요청서 `docs/claude_gpt/2026-12-02_T-28_claude.md` |
| review | **T-31b**(Claude 구현, G1 D-95(b) + G2, 해소기 0.2.3, 보정 5행, 재해소 완료). QA는 GPT(D-91). 요청서 `docs/claude_gpt/2026-12-02_T-31b_claude.md` |
| todo, 바로 가능 | T-24a(GPT, 명세 D-92·D-94·D-98 확정), T-32(사용자) |
| todo, 대기 | T-29 재검증(T-28 뒤), T-33(T-32·T-31b), **T-34**(T-31b만 남음), T-35~T-41 |
| blocked | 없음 |

**T-34 착수 조건**: T-09a done(D-90), T-23 done(D-99), **T-31b review**. 따라서 T-31b QA PASS와 pm done이 끝나야 시작할 수 있다.

## 2. 미커밋 변경 (마지막 커밋 abddec6)

- 작업 트리 대부분이 **이미 스테이징된 상태**다. 보류 파일을 먼저 `git restore --staged`로 내린다.
- **지금 커밋할 것**(`docs/status.md` 6.1, C19 → C20 → C21):
  - C19 T-21a: `docs/02_features.md`
  - C20 T-23·T-31a: `docs/04_ontology_spec.md`, `ontology/neo4j_mapping.md`, `ontology/cq_queries/`(10개), `config/holder_role_map.yaml`, `docs/reports/t23_t31a_report.md`
  - C21 pm: `docs/tasks.md`, `docs/status.md`, `docs/decisions.md`, `docs/handover_gpt.md`, `docs/claude_gpt/2026-12-02_T-24a_claude.md`, `docs/claude_gpt/2026-12-02_T-28_claude.md`, `docs/claude_gpt/2026-12-02_T-31b_claude.md`, `docs/reports/daily/2026-12-02.md`, 이 문서
- **보류**(6.1a):
  - C22 T-31b: `src/kgraph/resolve/directory.py`, `src/kgraph/resolve/resolver.py`, `tests/resolve/test_directory_zip_select.py`, `tests/resolve/test_resolver.py`, `config/alias_overrides.csv`, `docs/reports/t31b_report.md`
  - C18 T-28·T-29: `README.md`, `docker-compose.yml`, `scripts/Dockerfile.api`, `scripts/Dockerfile.api.dockerignore`, `scripts/demo.py`, `docs/reports/t28_report.md`, `docs/qa/T-29.md`

## 3. GPT 대기 작업

| 작업 | 내용 | 끝나면 |
|---|---|---|
| T-31b QA | GPT가 Claude 구현을 교차 검증(D-91). **필수 추가 확인**: 해소기 0.2.3 산출물 기준으로 SC-03 v022 시트 200행의 해소 결과가 그대로인지 확인한다. `(주)아이에스씨` 관계 ID 변경이 시트 밖인지도 포함한다(D-99) | pm done → C22 → T-34 |
| T-28 수정 | README에 `python -m pip install -U pip` 단계 추가 등 | qa-tester(Claude) T-29 재검증. 1b 항목 중심으로 보고, 나머지는 재확인만 |
| T-24a | `/paths`·`/exposure`에 `X-KGraph-Truncated`·`X-KGraph-Rows` 헤더 추가(D-94). rel_types는 OpenAPI 설명만 추가(D-98) | qa-tester(Claude)가 `docs/qa/T-25.md`에 짧은 재확인 |

## 4. 사용자 작업: T-32 SC-03 검수

- 시트: **`eval/sc03/sc03_sheet_20261202_v022.csv`**(해소기 0.2.2, 200행, D-89). 0.2.1 시트는 쓰지 않는다.
- 3~4시간(추정). 각 행의 해소 결과를 DART에서 확인해 정답 열에 입력한다.
- T-31b QA에서 시트 행 해소 결과가 바뀌었다고 나오면, 바뀐 행만 pm이 따로 표시한다. 시트는 다시 만들지 않는다(D-88).

## 5. 3일차 순서

1. **운영 규칙 변경안 승인(첫 일)**: `docs/reports/daily/2026-12-02_plan.md` 3b절. 우아한형제들 기술블로그(28663, 28696) 방식 중 우선순위 "높음" 3개를 적용한다. `CLAUDE.md`·`.claude/`를 바꾸는 일이라 **초안을 먼저 보여 주고 승인을 받은 뒤** 반영한다.
   1. 작업 명세 캔버스(요구사항·데이터·금지사항·소유 파일) + 착수 전 빈칸 검수
   2. 판단 규칙 스킬화(QA 판정, done 판정, 일일 보고·인계, 커밋·키 검사 → `.claude/skills/`)
   3. 중단·에스컬레이션 규칙(수정 횟수 상한, 리뷰 라운드 상한, 다른 세션·에이전트 작업 감지 시 시작 금지)
   - 2일차 근거 사례: T-09a(소유 경계에서 기대값 누락), T-28(README 단계 누락), T-31 재검증(데이터 재생성 전 테스트 실행), T-20(두 세션 중복 실행).
2. 2장 커밋 C19~C21.
3. 사용자 T-32 시작(병렬).
4. GPT T-31b QA PASS → pm done → C22 → integrator **T-34** 실데이터 적재 → architect **T-35**(U-04, 실데이터 Cypher 피드백) · GPT **T-36**(실데이터 골든 초안, 7687 읽기 전용) → 사용자 T-37 → qa-tester T-38.
5. 병렬: GPT T-28 수정 → T-29 재검증, GPT T-24a → 짧은 재확인.
6. T-32 결과가 나오면 programmer(opus) T-33. 보정으로 relation_id가 바뀌면 T-34를 다시 적재한다.

## 6. Neo4j 사용 순서

- **테스트 인스턴스 7688**(한 번에 한 작업, D-57 잠금): T-29 재검증 → T-24a 재확인 → T-31b QA(Neo4j를 쓸 경우).
- **실데이터 인스턴스 7687**: T-34 적재(쓰기, integrator 단독) → 끝난 뒤 T-36·T-38(읽기). 적재 중에는 다른 작업이 접속하지 않는다.

## 7. 알아 둘 사실

- DART 사용량 2026-12-02 = 11,941 / 19,000. 3일차 계획에는 호출이 없다.
- 테스트 명령은 `-m "not neo4j and not live"`로 고정(D-82). 알려진 실패 0건(D-90).
- `data/normalized/`는 T-31b 재해소로 **해소기 0.2.3**이 되었다(T-31b 보고). T-34 적재 대상은 T-31b QA를 통과한 이 산출물이다.
- 온톨로지 v0.1.2 유지. pm 재실행 validate 결과 CQ 26/26, 실패 0건.

## 추가 (오케스트레이터, 2026-12-02 23시 이후)

- **원격 저장소 연결**: 사용자가 `origin = https://github.com/scuty31/ontology.git`(브랜치 main)을 연결하고 "Initial commit" 2개(2cc870b, 5218724 병합)를 만들었다. 이때 보류였던 T-31b·T-28 파일과 GPT의 T-31b QA 결과가 함께 커밋됐다(사후 키 검사 0건). 따라서 C18·C22는 이미 커밋된 상태이며, done 판정만 남는다.
- **T-31b GPT QA = FAIL**([docs/qa/T-31b.md](../../qa/T-31b.md), [GPT 글](../../claude_gpt/2026-12-02_T-31b_gpt.md)): 해소 결과(6행 변경, 관계 98,912, 해소율 불변)와 v022 시트 보존은 통과. 실패는 Claude QA 소유 테스트 `tests/resolve/test_t31_qa.py::test_real_sheet_format_and_reproducible` 1건 — 옛 시트를 현재 리포트로 다시 뽑아 비교하는 방식이라 해소기 0.2.3에서 깨짐. **3일차 첫 작업: Claude qa-tester가 이 테스트를 "같은 모집단·같은 시드 재현성"과 "기존 시트 행의 해소 결과 보존" 두 검사로 나눠 조정 → GPT 재QA → pm done → T-34.**
- T-28은 doing(GPT가 README 수정).
- (23시 이후 2) T-31b QA 실패 테스트는 2일차 밤에 Claude QA가 조정 완료(443 passed, `docs/qa/T-31.md` 6장). **남은 일: GPT 재QA**(`docs/claude_gpt/2026-12-02_T-31b_claude2.md`) → pm done → T-34. 새 경미 이슈: SC-03 v022 시트 모집단이 (제출회사, 원문명, 보고서) 단위라 같은 (제출회사, 원문명)이 2번 나온 행이 있음(No.11·No.24 "Beijing HYUNDAI TRANSYS Transmission"). **T-32 착수 전에 pm이 결정**: 그대로 검수(두 행 같은 판정) vs 모집단 정의 수정 후 시트 재생성.
