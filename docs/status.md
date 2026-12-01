# 상태 보고 (status)

- 마지막 점검: 2026-12-01 (pm, T-05·T-07·T-08 판정)
- 현재 마일스톤: **M1 — 최소 그래프 + 경로 탐색** (LLM·UI 없음)
- 작업 보드: `docs/tasks.md` (M1 작업 42개: programmer 16[T-07a 추가], qa-tester 12, integrator 5, ontology-architect 3, 사용자 3[T-32, T-37 + T-02 완료], T-06(integrator→사용자 입력), evaluator 1, pm 1)

## 1. 진척

| 구분 | 값 | 근거 |
|---|---|---|
| M1 작업 done | 7 / 42 (17%) | T-01, T-02, T-03, T-04, T-05, T-07, T-08 done. W1 종료, W2 레인A(F-01) 종료 |
| M1 DoD 충족 | 0 / 9 | `docs/03_milestones.md` M1 DoD 체크리스트 전부 미체크(실데이터 단계 미도달) |
| 온톨로지 검증 | 통과 | `validate.py` CQ 26/26(T-01 시점). 스키마 변경 없음 |
| 전체 테스트 | 통과 | pm 재실행 2026-12-01 `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q` → **318 passed, 2 deselected(live), 2 xfailed**(19.37s). xfail 2 = T-08 경미 이슈 2·3 |
| F-00 공통 계약 | done | T-03/T-04 (`docs/qa/T-04.md`) |
| F-01 DartClient | done | T-07/T-08: `docs/qa/T-08.md` PASS(AC 5항목 OK, 치명·중요 0). live 1건 캐시·meta 존재(키 없음). 경미 3건 → T-07a(D-59) |
| F-32 실행 환경 | Neo4j 부분 done | T-05: `docker-compose.yml` 2인스턴스(5.26.34-community, 127.0.0.1 바인딩), `scripts/neo4j.py`, `tests/infra/` 3파일, D-54~D-57, `cq_cypher_feedback.md` 환경 절. `docker ps` 테스트 인스턴스 healthy. 실데이터 인스턴스는 T-06 대기로 미기동. 남은 것: T-28·T-29 |

## 2. 완료·차단 작업

- done: T-01, T-02, T-03, T-04, T-05(Neo4j 환경), T-07(F-01 구현), T-08(F-01 QA) — 모두 2026-12-01
- blocked: 없음
- 사용자 대기: **T-06**(`.env`에 NEO4J 값 3개 직접 입력 — integrator append가 권한 시스템에 거부됨). D-58로 T-09 의존에서 빠져 **T-34(W6) 전까지만** 필요
- 의존 조정(D-58): T-09 의존 = T-04, T-05 (T-06 제거). T-34 의존에 T-06·T-23 추가
- 신규 작업: T-07a(F-01 경미 보완, D-59)

## 3. 리스크 (상위 순)

| # | 리스크 | 영향 | 대응 |
|---|---|---|---|
| R1 | **엔터티 해소 정확도(SC-03 95%)** — 상대방 이름 문자열만 제공, 임계 경로 끝 사람 검수(T-32) | M1 DoD 핵심 | F-08 opus 배정(T-20/T-30/T-31), T-16 표본 조기 튜닝, 미달 시 변경 행만 재검수(T-33) |
| R2 | **U-06·U-01/U-02 결과가 공통 계약 변경 가능성** | done인 F-00 재작업 | 표본(T-16) → architect 결정(T-17)을 전체 수집 전에 둠. F-08 relation_id 중복 시 중단 |
| R3 | Cypher CQ 미실행 + SC-05 성능 | F-11/F-12 재작업 | **일부 해소**: T-05에서 cjk·관계 유니크 제약·QPP 지원, APOC 미사용 실측(D-54~D-56). 남은 것: CQ 픽스처 실행(T-14/T-21), 실데이터 성능(T-38) |
| R3a | **관계 일반 인덱스 계획 문제(D-56)** — 빈 DB에 일반 인덱스 후 적재 시 MERGE가 전체 스캔(실측 dbHits 20,002 / 2만 건) → 실데이터 첫 적재 O(n²) | T-34 적재 시간(F-09 AC 10분) | T-23에서 관계 유니크 제약 전환 결정(인덱스 DROP 선행), T-34 의존에 T-23 추가(D-58). F-09는 DDL을 한 곳에 모아 교체 쉽게 |
| R4 | DART 일일 한도 — F-02(약 2.7천)·F-03 표본(약 400)·전체(약 1.1만, 추정) | 수집 지연 | 캐시·재개 기능, 날짜 분할. T-07a로 사용량 파일 손상 내성 보강 |
| R5 | **에이전트의 `.env` 접근 시도 2건 (보안 사고, 2026-12-01)** — (a) qa-tester(T-08)가 키 검사 중 `.env` grep 시도 → 권한 시스템이 거부, 값 미출력; (b) integrator(T-06)가 `.env` append 시도 → 권한 시스템이 거부(D-52 사용자 승인 범위였으나 쓰기도 차단됨). 두 건 모두 유출 없음. 다만 1장 5항("`.env`는 어떤 에이전트도 열거나 출력하지 않는다")이 문서 규칙만으로는 지켜지지 않음이 확인됨 | API 키 유출 가능성 | **권고(사용자 확인 필요)**: (1) 설정 수준 차단 유지·명시 — `.claude/settings.json`의 `permissions.deny`에 `Read(./.env)`, `Edit(./.env)`, `Bash(*.env*)` 류 규칙을 두어 프롬프트 규칙이 아니라 권한으로 막는다(현재 거부 동작이 어떤 설정에서 왔는지 사용자 확인); (2) qa-tester·integrator 에이전트 정의(`.claude/agents/`)에 "키 grep 대상에서 `.env` 제외(`--glob '!.env'`)" 문구 추가 — 에이전트 정의 수정은 오케스트레이터/사용자 결정; (3) 향후 키 grep 검사(T-29 등)는 `.env`를 명시 제외한 명령을 tasks 비고에 적는다; (4) T-06은 사용자 직접 입력으로 전환(D-52의 에이전트 append 방식 폐기) |
| R6 | Windows 콘솔 한글 깨짐 | 출력 오독 | 완화됨(T-01 `.pth` 훅) |
| R7 | 사람 작업량 — T-32 3~4시간 + T-37 1~2시간(추정) + T-06 | 임계 경로 지연 | 준비 시점 사전 공지 |
| R8 | Neo4j 테스트 인스턴스 동시 사용 — T-05 중 동시 실행으로 거짓 실패 발생 | 거짓 FAIL·판정 오류 | D-57(3) 프로세스 잠금으로 직렬화. W3부터 T-09/T-10과 T-14/T-15가 같은 인스턴스를 쓰므로 오케스트레이터가 실행 시점 조정 유지 |

## 4. 사용자 확인 필요

1. **T-06 `.env` 직접 입력** (W6 T-34 전까지, 이르면 좋음): `NEO4J_URI=bolt://localhost:7687`, `NEO4J_USER=neo4j`, `NEO4J_PASSWORD=<8자 이상 임의 값>`. 입력 후 integrator가 `.venv/Scripts/python scripts/neo4j.py up data`로 기동 확인(값은 출력하지 않음).
2. **`.env` 접근 차단 설정** (R5): 현재 거부가 어떤 권한 설정에서 왔는지 확인하고, `permissions.deny`에 `.env` 읽기·쓰기·grep 차단을 명시 유지할지 결정. 에이전트 정의에 `.env` 제외 문구를 넣을지 결정.
3. **T-32 SC-03 검수** (W6 중반): 200건, 약 3~4시간(추정).
4. T-37 골든 확인은 D-51로 사용자 수행 확정(W7).

## 5. 다음 액션 (우선순위 순)

1. **programmer(sonnet) → T-09 F-09 GraphLoader** — 착수 가능(D-58). 테스트 인스턴스만 사용. APOC 금지·Enterprise 전용 제약 금지·DDL 한 곳 집중(tasks.md T-09 비고). 완료 후 qa-tester T-10
2. **programmer(sonnet) → T-11 F-02 기업 마스터** — 착수 가능(T-08 done). DART 약 2.7천 건 호출, 사용량 보고
3. **programmer(sonnet) → T-13 F-03 지분 수집 코드** — 착수 가능(T-08 done). RawRelation·EntityRef 모델 먼저(T-20이 사용)
4. **programmer(sonnet) → T-07a F-01 경미 보완** — 착수 가능, 작음. T-11 실데이터 실행 전 완료 권고. client.py는 T-07a만 수정(T-11은 호출만)
5. 사용자 → T-06 입력, R5 설정 확인
6. 병렬 주의: T-09·T-11·T-13·T-07a는 소유 파일이 겹치지 않아 동시 진행 가능. `neo4j` 마커 테스트는 T-09만 사용. DART 실호출은 T-11만(T-13 표본 실호출은 T-16에서)

## 운영 기록
- 2026-12-01 저녁: 에이전트 사용량 한도(5시간 제한, 22:40 KST 해제)에 걸려 T-05(integrator)·T-08(qa-tester)이 중단 → 해제 후 같은 에이전트를 재개해 완료. 중단 중 오케스트레이터가 git init·초기 커밋(5f1113d) 수행.
