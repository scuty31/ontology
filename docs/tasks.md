# 작업 보드 (tasks)

- 작성: pm, 2026-12-01 / 기준 문서: `docs/02_features.md` v0.2, `docs/03_milestones.md` v0.1.1, `docs/04_ontology_spec.md`·`ontology/` v0.1.0
- 현재 마일스톤: **M1** (최소 그래프 + 경로 탐색, LLM·UI 없음)
- 상태 값: `todo` / `doing` / `review` / `done` / `blocked`. `done`은 pm만 지정한다(CLAUDE.md).
- 담당 `사용자`인 행은 사람이 해야 하는 작업이다. 에이전트가 대신하지 않는다.

---

## 1. 공통 작업 규칙 (programmer·qa-tester·integrator 공통)

기획 문서에 없는 실행 관례만 최소한으로 정한다. 기능 요구사항은 `docs/02_features.md`가 유일한 기준이다.

1. **디렉터리**: `docs/02_features.md` 0.2절 구조를 따른다. 기능별 소유 경로(이 경로 밖은 읽기만):

   | 기능 | 소유 경로 |
   |---|---|
   | F-00 | `src/kgraph/common/`, `tests/common/`, `tests/fixtures/mini_graph/`, `.env.example` |
   | F-01 | `src/kgraph/ingest/dart/client.py`(+ 예외 모듈), `tests/ingest/test_client*.py`, `tests/fixtures/dart/_client/` |
   | F-02 | `src/kgraph/ingest/dart/corp_master.py`, `tests/ingest/test_corp_master*.py`, `tests/fixtures/dart/company/`, `tests/fixtures/dart/corpCode/` |
   | F-03 | `src/kgraph/ingest/dart/ownership.py`(RawRelation·EntityRef 포함), `config/share_class_map.yaml`, `config/holder_role_map.yaml`, `tests/ingest/test_ownership*.py`, `tests/fixtures/dart/otrCprInvstmntSttus/`, `tests/fixtures/dart/hyslrSttus/` |
   | F-08 | `src/kgraph/resolve/`, `config/alias_overrides.csv`, `tests/resolve/`, SC-03 검수 시트(경로는 F-08이 정하고 보고. 제안 `eval/sc03/`) |
   | F-09 | `src/kgraph/store/`, `config/hub_nodes.yaml`(형식·빈 목록만 생성), `tests/store/` |
   | F-11 | `src/kgraph/query/service.py`, `tests/query/test_service*.py` |
   | F-12 | `src/kgraph/query/paths.py`, `tests/query/test_paths*.py` |
   | F-22 | `src/kgraph/api/`, `tests/api/` |
   | F-28 | `eval/cq_golden/`, `eval/reports/`, `tests/eval/` |
   | F-32 (integrator) | `pyproject.toml`, `docker-compose.yml`, `scripts/`, `tests/conftest.py`, `tests/infra/`, `tests/e2e/`, `README.md`, `.gitignore`, `.gitattributes` |
   | ontology-architect | `ontology/`, `docs/04_ontology_spec.md` |

2. **실행 환경**: 프로젝트 `.venv`(Python 3.11)만 쓴다. 모든 명령은 프로젝트 루트에서 실행한다.
   - 한글 출력: T-01이 `.venv`에 UTF-8 `.pth` 훅을 설치했으므로 `.venv/Scripts/python`을 환경변수 없이 그대로 사용한다. `.venv`를 새로 만들면 `scripts/bootstrap.py`를 다시 실행한다(래퍼 `scripts/py`·`scripts/py.cmd`도 사용 가능).
   - pytest는 `--import-mode=importlib`이므로 테스트 모듈끼리 import하지 않는다(공용 코드는 `conftest.py` 픽스처나 `src/`에 둔다).
   - pytest는 `--strict-markers`이므로 새 마커가 필요하면 integrator에게 `pyproject.toml` 등록을 요청한다.
   - 의존성을 추가한 뒤에는 `.venv/Scripts/python -m pip install -e . --group dev`로 재설치한다.
   - 파일 입출력은 항상 `encoding="utf-8"` 명시. 사람이 엑셀로 여는 CSV(SC-03 검수 시트 등)만 `utf-8-sig`.
3. **테스트 명령**: `.venv/Scripts/python -m pytest` (전체). 마커:
   - `neo4j`: 테스트용 Neo4j 인스턴스 필요. 미기동 시 skip. **qa-tester와 pm 판정 실행은 Neo4j 기동 상태에서 하며 skip 0건이어야 한다.**
   - `live`: 실제 DART API 호출. 기본 실행에서 제외(`-m live`로만 실행). 실데이터 실행 작업(T-07 수동 AC, T-11, T-16, T-18)에서만 쓴다.
   - qa-tester가 추가하는 테스트는 `tests/<영역>/test_<모듈>_qa.py`에 둔다(programmer 파일과 충돌 방지).
4. **Neo4j 인스턴스 분리**: 실데이터용과 테스트용 인스턴스를 분리한다(T-05). 테스트는 테스트 인스턴스만 쓴다. 테스트용 인스턴스는 DB를 비우고 픽스처를 적재하므로, **`neo4j` 마커 테스트를 두 에이전트가 동시에 실행하지 않는다**(오케스트레이터가 같은 웨이브의 Neo4j 사용 작업 T-09/T-10/T-14/T-15/T-21/T-22/T-24/T-25의 테스트 실행 시점을 겹치지 않게 조정).
5. **비밀값**: `.env`는 어떤 에이전트도 열거나 출력하지 않는다. 키는 `kgraph.common.config.get_settings()`로만 읽는다. 로그·예외·캐시 메타·테스트 픽스처·문서에 키 값 금지. `crtfc_key`는 마스킹.
6. **의존성**: `pyproject.toml` 소유자는 integrator. programmer가 새 패키지가 필요하면 `.venv`에 설치하고 `pyproject.toml`의 `dependencies`(또는 dev 그룹)에 한 줄만 추가한 뒤 보고서에 "의존성 추가: 패키지==버전, 이유"로 적는다. 그 밖의 pyproject 수정은 integrator에게 요청.
7. **데이터**: 실데이터 산출물은 `data/`(git 제외) 아래 02_features에 정해진 경로에 쓴다. DART 원본은 `data/raw/dart/` 캐시를 재사용해 재실행 시 API를 다시 부르지 않는다. 일일 한도(설정 19,000건) 사용량은 실행 보고에 적는다.
8. **변경 요청**: 인터페이스 변경은 "인터페이스 변경 요청"(→ planner), 스키마·`ontology/` 변경은 "스키마 변경 요청"(→ ontology-architect)으로 보고하고 이 표의 비고에 한 줄 남긴다. 직접 고치지 않는다.
9. **Cypher 실행 피드백**: `ontology/cq_queries/*.cypher`를 실행해 본 결과(통과/수정한 부분/오류 메시지)는 `docs/reports/cq_cypher_feedback.md`에 CQ별로 append한다(F-11·F-12·F-28 담당과 integrator). architect가 읽고 `ontology/`에 반영한다.
10. **상태 전이와 증거**: programmer는 완료 시 자기 행을 `review`로, qa-tester는 검증 결과를 `docs/qa/{작업ID}.md`(PASS/FAIL, 실행 명령, 실제 출력 요약, 이슈)에 쓰고 비고에 PASS/FAIL을 적는다. pm은 AC·QA 보고·실제 테스트 재실행으로 `done`을 지정한다. FAIL이면 구현 행을 `doing`으로 되돌린다.
11. **의존 해석**: 의존 열의 작업이 `done`이어야 착수한다. 단 "(review 가능)" 표시는 선행 작업이 `review`이면 착수 가능.
12. **git** (사용자 확인 필요, T-02): 제안 — T-01에서 `git init`, API 키 grep 검사 후 문서·온톨로지 초기 커밋. 이후 pm이 `done`을 지정할 때마다 해당 작업 단위로 커밋. 사용자가 승인하기 전에는 init·commit을 하지 않는다.

---

## 2. 작업 표 (M1)

모델 권장: programmer·qa-tester 기본 sonnet, 난이도 상(F-08)은 opus. integrator·evaluator·pm은 에이전트 정의상 opus, ontology-architect는 정의상 fable.

| 작업ID | 기능ID | 작업 내용 | 담당 에이전트 | 모델 권장 | 상태 | 의존 | 산출물 | 비고 |
|---|---|---|---|---|---|---|---|---|
| T-01 | F-32 | **부트스트랩**: `pyproject.toml`(src 레이아웃, Python 3.11, 기본 의존성 pydantic v2·pydantic-settings·pyyaml, dev: pytest), `eval/` 패키지 import 가능 설정(`python -m eval.cq_golden.run`), pytest 설정(testpaths, `neo4j`/`live` 마커, 기본 `-m "not live"`), `.venv`에 editable 설치, `src/kgraph/` 하위 패키지 골격(빈 `__init__.py`), `.gitignore` 보강(`data/` 전체), **UTF-8 실행 환경**(PYTHONUTF8=1·PYTHONIOENCODING=utf-8을 적용하는 방법 — 예: `scripts/` 실행 래퍼·문서 — 과 pytest 출력 한글 확인) | integrator | opus | done | T-02(git 부분만) | `pyproject.toml`, `.gitignore`, `scripts/*`, `src/kgraph/**/__init__.py` | F-32 AC 중 "`.env`·`data/` gitignore"·"pytest 한 명령" 선반영. 완료 확인: `pytest` 0건 정상 종료, 한글 출력 정상. git은 T-02 승인 시에만. **pm done 2026-12-01**: pytest exit 0(0건, conftest 5→0), `import kgraph` 0.1.0·한글 정상(환경변수 없이), `import eval` 정상, validate.py CQ 26/26, `.gitignore`에 `.env`·`data/`. git init은 T-02 승인 후 별도 |
| T-02 | - | **git 초기화·커밋 정책 승인** (1장 12항 제안 승인/수정) | 사용자 | - | done | - | 승인 여부 회신 | 2026-12-01 사용자 승인(D-50), 초기 커밋 5f1113d. 사용자 확인 필요였음. 승인 전에도 T-01은 git 없이 진행 가능 |
| T-03 | F-00 | 공통 계약 구현: `models.py`(0.4절 전체), `config.py`(Settings·get_settings), `ids.py`(make_id·make_relation_id·make_anonymous_id·normalize_corp_name), `io.py`(write/read_jsonl), 픽스처 `tests/fixtures/mini_graph/*.jsonl`(examples.ttl 지분 구조 6개 케이스 + M2 RelType·Event·FinancialFact 가상 데이터, valid_to 없음), `.env.example`(DART_API_KEY, ANTHROPIC_API_KEY, NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD 이름만) + AC별 단위 테스트 | programmer | sonnet | done | T-01 | `src/kgraph/common/*`, `tests/common/*`, `tests/fixtures/mini_graph/*` | 02_features v0.2 기준(CR-01~09 반영본). 픽스처 기대값은 `ontology/cq_queries/*.expected.json`·examples.ttl `kg:validTo`와 대응되게 entity_id·relation 매핑표를 픽스처 README에 남길 것(F-09/F-11/F-12 테스트가 재사용). **pm done 2026-12-01**: 1차 QA FAIL(검증 오류 메시지 비밀값 노출) 후 재작업 1회 — config.py `hide_input_in_errors=True`(29행)·D-45 Optional+`Settings.require()`(39행). 픽스처 5종+README·`.env.example` 존재. 오케스트레이터 재실행 `pytest -q tests/common` 255 passed, pm 재실행 동일 255 passed(1.94s). 수용 결정 D-46~D-49 |
| T-04 | F-00 | F-00 검증: AC 7개, 픽스처 SHACL 관점 점검(근거·filer_id·share_class 누락 0), relation_id 중복 0, normalize 경계값, Settings repr 키 비노출 | qa-tester | sonnet | done | T-03 | `docs/qa/T-04.md`, `tests/common/test_*_qa.py` | **QA PASS (2차 재검증, D-45 반영)**: 전체 pytest 255 passed. 1차 FAIL(예외 메시지 키 노출)은 hide_input_in_errors로 해소. 경미: 루트 tests/conftest.py에 .env 격리 fixture 필요(integrator). 상세 `docs/qa/T-04.md`. **pm done 2026-12-01**: QA 2차 PASS, AC 8항목 충족(1차 '부분 충족' Settings 항목은 I-1 해소로 충족), 치명·중요 0, pm 재실행 tests/common 255 passed. 잔여 경미 I-3(루트 `tests/conftest.py` .env 격리 fixture)은 **T-05(integrator)에 전달 완료** — T-07 테스트가 `get_settings()`를 부르기 전 반영 필요. I-2→D-49, I-4→D-47 수용 |
| T-05 | F-32 | **Neo4j 실행 환경**: `docker-compose.yml`에 Neo4j(버전·에디션 결정, 5.26 LTS 이상 또는 2025.x 권장 — `neo4j_mapping.md` 4장) **실데이터용·테스트용 2개 인스턴스**(포트 분리, Docker 8GB 안에서 힙·페이지캐시 상한 지정), healthcheck, 기동/중지 스크립트, 테스트 인스턴스 접속을 `tests/conftest.py`에서 주입(테스트 전용 환경변수), `neo4j` 마커 스모크 테스트. **확인·기록**: APOC 사용 여부, fulltext `cjk` 분석기 가용, 관계 속성 유니크 제약 지원, QPP 지원 → `docs/decisions.md` append + `docs/reports/cq_cypher_feedback.md` "환경" 절 | integrator | opus | done | T-01 | `docker-compose.yml`, `scripts/*`, `tests/conftest.py`, `tests/infra/*` | T-03과 병렬(소유 파일 겹침 없음). 완료 시 사용자에게 `.env` 추가 항목 안내(T-06). **pm done 2026-12-01**: `docker-compose.yml` 2인스턴스(neo4j:5.26.34-community, 7687/7688·7474/7475 모두 127.0.0.1 바인딩, mem_limit 4g+2g, healthcheck), `scripts/neo4j.py`, `tests/infra/` 3파일(smoke·capabilities·env_isolation), README "Neo4j 실행" 절 존재 확인. 확인·기록 4항목(cjk 가용, APOC 미사용, 관계 유니크 제약 지원, QPP 지원) = D-54~D-57 + `docs/reports/cq_cypher_feedback.md` "환경" 절. `docker ps`: kgraph-neo4j-test healthy. pm 재실행 `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q` → **318 passed, 2 deselected, 2 xfailed**(19.37s, skip 0). T-04 I-3(.env 격리 fixture) 해소 = D-57(1). 이전 tests/infra 실패는 동시 실행 원인 → 잠금 D-57(3)로 재발 방지. 실데이터 인스턴스는 T-06(비밀번호) 대기로 미기동 — T-05 AC 범위 밖(기동 절차·검사는 `scripts/neo4j.py`에 있음) |
| T-06 | - | **`.env`에 NEO4J_URI / NEO4J_USER / NEO4J_PASSWORD 값 입력** (T-05가 안내하는 변수·접속 주소대로) | integrator (D-52: 사용자 승인으로 비밀번호 생성 후 .env에 append만) | - | todo | T-05 | `.env`(사용자만 편집) | 에이전트는 `.env`를 읽지 않으므로 사용자 작업. ~~T-09 착수 전 필요~~ → D-58로 **T-34(실데이터 적재, W6) 착수 전 필요**로 변경. 2026-12-01: integrator의 `.env` append가 권한 시스템에 거부됨 → **사용자가 직접 입력**(`NEO4J_URI=bolt://localhost:7687`, `NEO4J_USER=neo4j`, `NEO4J_PASSWORD=<8자 이상>`; README "Neo4j 실행" 절). 입력 후 `scripts/neo4j.py up data`로 실데이터 인스턴스 기동 확인(integrator, 값 미출력) |
| T-07 | F-01 | DartClient 구현: get_json/get_binary/usage_today, 상태코드 분기(000/013/020/010~012/기타), 5xx·타임아웃 지수 백오프 3회, 원본 캐시(`data/raw/dart/{endpoint}/{sha1}.json|.zip` + 메타), 일일 사용량 파일, `crtfc_key` 마스킹 + 테스트. 수동 AC: `-m live`로 `company.json` 1건 실호출 결과 기록 | programmer | sonnet | done | T-04 | `src/kgraph/ingest/dart/client.py` 등, `tests/ingest/test_client*.py` | HTTP 라이브러리 선택은 담당 재량(의존성 추가 규칙 6항). **pm done 2026-12-01**: T-08 QA PASS(`docs/qa/T-08.md`) — AC 5항목(상태코드 분기, 백오프 3회, 캐시 적중 네트워크 0회, 키 미포함 rglob·로그·예외, live 1건) 전부 OK, 치명·중요 0. 수동 live AC 증거: `data/raw/dart/company/88a0b7fd….json` + `.meta.json`(params만, 키 없음) 존재 확인. pm 전체 재실행 318 passed/2 xfailed. 경미 3건은 T-08 비고의 후속 계획 참조 |
| T-08 | F-01 | F-01 검증: 분기별 모킹, 재시도 횟수, 캐시 적중 시 네트워크 0회, 로그·캐시 메타·예외에 키 미포함(grep 포함), 한도 도달 동작 | qa-tester | sonnet | done | T-07 | `docs/qa/T-08.md` | QA PASS (303 passed, 2 xfailed; 경미 이슈 3건, docs/qa/T-08.md). **pm done 2026-12-01**: 판정서에 실행 명령·결과·AC표·이슈표 있음, QA 추가 테스트 `tests/ingest/test_client_qa.py` 존재, pm 재실행 xfail 2건 = 경미 이슈 2·3과 일치. **경미 이슈 후속 계획**: (1) 로그 필터 중복 누적·(3) 사용량 파일 타입 손상 예외 → **T-07a**(F-01 소유자, W3 T-11 실행 전 처리 권고: T-11이 클라이언트를 수천 회 쓰므로 (1)이 실제로 발생할 수 있음, (3)은 재실행 시 한도 집계 파일 손상 대비), 완료 시 xfail 2건이 pass로 바뀌어야 함(xfail strict 아니면 XPASS 확인). (2) URL 인코딩 키 마스킹 → 실제 DART 키는 40자 hex라 발생 불가, **T-07a에 함께 넣되 미처리 시 수용**(정규식 `crtfc_key=[^&\s"]*` 한 줄 수준) |
| T-07a | F-01 | F-01 경미 보완(T-08 이슈 1~3): 로그 마스킹 필터 키별 1회만 등록, `crtfc_key=` 쿼리값 정규식 마스킹(인코딩 무관), 사용량 파일 타입 손상 시 0 취급 + `test_client_qa.py` xfail 2건 해제 | programmer | sonnet | todo | T-08 | `src/kgraph/ingest/dart/client.py`, `tests/ingest/test_client*.py`(QA 파일 xfail 해제는 qa-tester 확인 후) | 작은 작업(예상 수십 분). T-11 착수 전 또는 병행(T-11은 client를 호출만 하므로 파일 겹침 없음). 완료 판정은 qa-tester 재실행 1회(별도 QA 행 없이 T-07a 비고에 PASS 기록) |
| T-09 | F-09 | GraphLoader 구현: ensure_schema(`neo4j_mapping.md` 4장 DDL, cjk 미지원 시 문서 대체안), load_entities/evidence/relations(evidence·끝점 없으면 rejected), 레이블 규칙(`:Listed` 등), search_text·ksic_div2 파생, 속성 변환(DATE, shares→share_count), **compute_valid_to**(0.5절·mapping 6장), coverage(), `:Hub` 부여 단계, CLI `python -m kgraph.store.load --all`, `config/hub_nodes.yaml` 형식(빈 목록) | programmer | sonnet | todo | T-04, T-05 (D-58: T-06 의존 제거) | `src/kgraph/store/*`, `tests/store/*`, `config/hub_nodes.yaml` | APOC 여부는 T-05 결정 따름. AC "실데이터 적재 10분 이내"는 T-34에서 측정(이월). **착수 가능(2026-12-01)**: 개발·테스트는 테스트 인스턴스(`bolt://localhost:7688`, `neo4j` 마커 픽스처)만 사용, 실데이터 인스턴스 접속·적재 금지(실데이터 적재는 T-34). **T-05 결과 반영 필수**: (a) **APOC 금지**(D-55) — 4장 적재 패턴의 `apoc.create.addLabels`는 kind별 `SET n:Organization` 등 질의로 대체; (b) **Enterprise 전용 제약 금지** — `NODE KEY`·`RELATIONSHIP KEY`·`IS NOT NULL`·`IS :: 타입` 제약은 Community에서 `ConstraintCreationFailed`, 필수 속성·타입은 Python에서 검사; (c) `ensure_schema`는 4장 DDL 그대로(D-56은 T-23 결정 전까지 미적용). 단 DDL을 한 곳(상수/파일)에 모아 T-23에서 관계 유니크 제약 전환 시 교체 쉽게 할 것, 적재 배치 사이 `CALL db.resampleOutdatedIndexes()` 호출 여부는 담당 재량(D-56 대안); (d) 테스트 실행은 1장 4항·D-57(3) 잠금, 판정 실행은 `KGRAPH_REQUIRE_NEO4J=1` |
| T-10 | F-09 | F-09 검증: 멱등 2회 적재, 거부 집계, ensure_schema 2회, valid_to = examples.ttl `kg:validTo` 전부 일치, 013 다음 보고서 미종료, 연도 분할 적재 = 일괄 적재, 타입 검사 질의(DATE·INTEGER, `shares`/`is_related_party` 부재), `:Listed` 일관성 | qa-tester | sonnet | todo | T-09 | `docs/qa/T-10.md` | Neo4j 사용(규칙 4항) |
| T-11 | F-02 | 기업 마스터 구현 + **실데이터 실행**: fetch_corp_codes/fetch_company_profiles/build_entities, corp_cls→market 매핑, 상장사만 개황 호출, evidence(api_endpoint="company", filer_id), CLI `--listed-only`. 실행 후 상장사 수·생성 Entity 수(SC-01 근거) 보고 | programmer | sonnet | todo | T-08 | `src/kgraph/ingest/dart/corp_master.py`, `data/normalized/entities/dart_master.jsonl`, `data/normalized/evidence/dart_master.jsonl` | DART 호출 약 2.7천 건 예상(상장사 수 기준). 사용량 보고 |
| T-12 | F-02 | F-02 검증: 종목코드 보유 corp_code 전원 Entity화 수치 대조, evidence 필드, 재실행 결정론(파일 해시 비교), 캐시 재사용 | qa-tester | sonnet | todo | T-11 | `docs/qa/T-12.md` | |
| T-13 | F-03 | 지분 수집 **코드**: RawRelation·EntityRef 모델(**가장 먼저 작성 — T-20이 사용**), fetch_investments/fetch_major_shareholders, to_raw_relations(숫자·결측·합계 행, disclosed_at=rcept_no 앞 8자리, Evidence (보고서,API) 단위·filer_id 규칙, 최대주주현황 share_class/holder_role/holder_relation_raw, 보통·우선 2행 유지), 진행 상태 파일(재개), `stock_knd`·`relate` 빈도표 리포트 도구, 응답 샘플 픽스처 테스트 | programmer | sonnet | todo | T-08 | `src/kgraph/ingest/dart/ownership.py`, `tests/ingest/test_ownership*.py`, 매핑 yaml 초안 | T-11과 병렬(실데이터 실행은 T-16·T-18) |
| T-14 | F-11 | GraphService 구현: search_entities(이름·별칭·종목코드), get_entity, get_relations(가시성 + 스냅샷 선택 share_class 키·relation_id 동률, 저장명 share_count→shares 복원), get_evidence, subgraph, get_financials/get_events(M1은 빈 결과 허용 시 테스트로 명시), as_of None→date.today() DATE 파라미터. **CQ-01/02/06/07/08/09 Cypher를 테스트 인스턴스 픽스처에서 실행**해 expected.json과 대조 | programmer | sonnet | todo | T-10 | `src/kgraph/query/service.py`, `tests/query/test_service*.py`, `docs/reports/cq_cypher_feedback.md`(append) | Cypher 수정분은 피드백 파일에 기록(규칙 9항). AC "CQ 골든 답 가능"은 T-38에서 실데이터로 확인(이월) |
| T-15 | F-11 | F-11 검증: as_of 규칙, 보통·우선 2행, 평행 출처 2행, 처분 지분 최신 0행, 스냅샷 동률, 종목코드·부분일치 검색, CQ-02 보통주 합계, CQ 6개 결과 대조 | qa-tester | sonnet | todo | T-14 | `docs/qa/T-15.md` | Neo4j 사용 |
| T-16 | F-03 | **실데이터 표본 수집**: 상장사 표본(예: 시장·규모 층화 100개) x FY2025·FY2022 두 API 수집 → `stock_knd`·`relate` 빈도표, **U-06**(한 보고서 내 같은 피출자 다중 행 여부·건수), **U-07**(장부가액 단위 사례) 확인 자료 | programmer | sonnet | todo | T-12, T-13 | `data/normalized/raw_relations/` 표본, 빈도표·U-06/U-07 자료(`docs/reports/f03_sample_findings.md`) | 호출 약 400건. architect 검토 입력물 |
| T-17 | F-03 | **architect 검토: U-01, U-02, U-06, U-07 결정** — holder_role 판정 규칙, share_class 매핑 표 확정, U-06이 "있음"이면 처리안(합산 또는 행 번호 해시 등)을 planner와 결정하고 영향 기능(F-00 ids, F-08) 명시, 장부가액 단위 처리 | ontology-architect | fable(정의 고정) | todo | T-16 | `docs/decisions.md` append, 필요 시 `docs/04_ontology_spec.md`·`ontology/` 갱신, 매핑 yaml 확정 지시 | **F-03 완료 전 필수**. U-06 처리안이 relation_id 공식을 바꾸면 planner가 02_features 개정 → T-03(F-00) 재작업 행 추가 |
| T-18 | F-03 | **전체 실데이터 수집**: 상장사 전체 x FY2025·FY2022(D-19), T-17 결정 반영(매핑 yaml 확정), 실행 리포트(대상·데이터 반환·013·오류 회사 수 = SC-02 근거), 매핑 미적용 값 목록 | programmer | sonnet | todo | T-17 | `data/normalized/raw_relations/ownership_{2025,2022}.jsonl`, 실행 리포트 | 호출 약 1.1만 건 예상 → T-11·T-16과 같은 날이면 일일 한도(19,000) 근접. 재개 기능으로 날짜 분할 허용 |
| T-19 | F-03 | F-03 검증: 파싱 테스트, 전 RawRelation evidence(rcept_no·filer_id), 최대주주현황 share_class·holder_role 보유율 100%, 보통·우선 2행, 빈도표·실행 리포트 존재, 중단 후 재개 테스트 | qa-tester | sonnet | todo | T-18 | `docs/qa/T-19.md` | |
| T-20 | F-08 | 엔터티 해소 **구현**: Resolver(규칙 1~5 우선순위, PERSON→PER:, 해외 법인명→UNR: + `foreign_like` 열), Resolution, resolve_relations(make_relation_id 사용, valid_to 미기입, relation_id 중복 시 오류 중단·행 리포트, FUZZY confidence 규칙·D-31), `config/alias_overrides.csv`, `resolve_report.csv`, 해소율 리포트, **200건 무작위 검수 시트 생성 스크립트 + 검수 결과 → 정확도 계산 스크립트** + 단위 테스트(정규화·별칭·동명이인) | programmer | **opus** | todo | T-12, T-13(review 가능) | `src/kgraph/resolve/*`, `tests/resolve/*`, `config/alias_overrides.csv` | 난이도 상. 실데이터 F-02 엔터티와 T-16 표본으로 개발·튜닝 가능 |
| T-21 | F-12 | PathFinder 구현: find_paths/exposure, Cypher는 경로 단위 행만(가시성 전 관계 적용, 개인·허브 중간 제외, 노드 중복 금지), Python 집계(최소 홉·대표 경로 3개·side·평행 관계 대표 엣지), max_hops 정수·상한 6 검사 후 문자열 삽입. **CQ-03/04/05 Cypher를 픽스처에서 실행**해 expected.json(최신·2023-12-27)과 대조 | programmer | sonnet | todo | T-15 | `src/kgraph/query/paths.py`, `tests/query/test_paths*.py`, `docs/reports/cq_cypher_feedback.md`(append) | AC SC-05(p95 2초)는 T-38에서 측정(이월). 성능 부족 시 QPP 전환 |
| T-22 | F-12 | F-12 검증: 3홉 경로·없는 경로 빈 리스트, CQ-03/04/05 두 시점 노드열·side 일치, max_hops 7 → ValueError, 모든 edge evidence_ids 존재(SC-06), 허브·개인 제외 | qa-tester | sonnet | todo | T-21 | `docs/qa/T-22.md` | Neo4j 사용 |
| T-23 | F-11, F-12 | **architect: Cypher CQ 실행 피드백 반영(픽스처 기준)** — `docs/reports/cq_cypher_feedback.md`와 T-05 환경 확인 결과(cjk·APOC·유니크 제약·QPP)를 `ontology/cq_queries/*.cypher`, `ontology/neo4j_mapping.md`, `docs/04_ontology_spec.md` 9·11장에 반영, 스키마 버전 판단 | ontology-architect | fable(정의 고정) | todo | T-15, T-22 | `ontology/*` 갱신, `docs/04_ontology_spec.md` 변경 이력 | 스키마 변경이 생기면 영향 기능 목록을 decisions.md에 append. **T-05(integrator) 요청 반영 항목(2026-12-01)**: (1) **D-56 결정** — `neo4j_mapping.md` 4장의 `holds_shares_relation_id` 일반 인덱스를 관계 유니크 제약(`holds_shares_relation_id_unique`, M2 유형도 동일)으로 전환할지. 전환 시 기존 DB는 **일반 인덱스 DROP 후 제약 생성** 필요(같은 스키마 인덱스가 있으면 `IF NOT EXISTS`여도 `IndexAlreadyExists` 실패) → F-09 `ensure_schema` 마이그레이션 단계와 `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches` 기대 목록 갱신(integrator)을 영향 목록에 적을 것; (2) **APOC 대체** — 4장 "적재 패턴"의 `apoc.create.addLabels`를 kind별 `SET n:Label` 질의로 문서 수정(D-55); (3) Enterprise 전용 제약(키·존재·타입) 미사용 명시; (4) cjk 2-gram 짧은 질의 점수 정렬 주의, CQ-06 미존재 유형 경고(01N51/01N52) 처리 방침. **T-34(실데이터 첫 적재) 전에 (1) 결정 필요** — 빈 DB 일반 인덱스는 첫 적재 MERGE가 O(n²) 위험(D-56 실측 dbHits 20,002) |
| T-24 | F-22 | REST API M1 엔드포인트 8개(`/entities`, `/entities/{id}`, `/relations`, `/paths`, `/exposure`, `/evidence/{id}`, `/meta/coverage`, `/health`), 오류 형식, ISO 날짜, OpenAPI = 0.4절 모델, 픽스처 그래프 기반 API 테스트(정상·404·잘못된 인자) | programmer | sonnet | todo | T-22 | `src/kgraph/api/*`, `tests/api/*` | FastAPI(D-18). `/meta/coverage`는 F-09 `coverage()` 사용 |
| T-25 | F-22 | F-22 검증: 엔드포인트별 정상·404·INVALID_ARG, OpenAPI 스키마 대조, 응답 전수 비밀값 grep, as_of 파라미터 전달 | qa-tester | sonnet | todo | T-24 | `docs/qa/T-25.md` | Neo4j 사용 |
| T-26 | F-28 | CQ 골든 질의 **하네스**: `eval/cq_golden/{CQ-ID}_{n}.yaml` 포맷 로더, `python -m eval.cq_golden.run --milestone M1` → `eval/reports/cq_{date}.md`(통과/실패, p50/p95), 성능 측정(질의 50회), SC-06 자동 검사(반환 엣지 evidence 존재 + 접수번호 형식·실재 확인 방법), 픽스처용 골든(expected.json 기반)으로 동작 확인 | programmer | sonnet | todo | T-22 | `eval/cq_golden/*`, `tests/eval/*` | 실데이터 골든은 T-36 |
| T-27 | F-28 | F-28 하네스 검증: 픽스처 골든 전부 통과, 일부러 틀린 골든 실패 검출, 지연 통계 계산 검증, SC-06 검사가 evidence 없는 엣지를 잡는지 | qa-tester | sonnet | todo | T-26 | `docs/qa/T-27.md` | |
| T-28 | F-32 | **실행 환경 마무리**: docker-compose에 API 서비스 추가, 원커맨드 실행 스크립트(픽스처 적재 → API 기동), `README.md`(설치·`.env` 준비·기동·테스트·데모 curl), 의존성 버전 고정 | integrator | opus | todo | T-24(review 가능) | `docker-compose.yml`, `scripts/*`, `README.md`, `pyproject.toml` | 웹(F-23~)은 M2 |
| T-29 | F-32 | F-32 검증: 새 디렉터리 복제본에서 README만 보고 픽스처 API 기동 15분 이내(소요 시간 기록), `.env`·`data/` gitignore, `pytest` 한 명령 전체 통과, 코드·로그·문서 API 키 grep 0건 | qa-tester | sonnet | todo | T-28, T-25 | `docs/qa/T-29.md` | M1 DoD "새 환경 기동" 근거 |
| T-30 | F-08 | **실데이터 해소 실행·튜닝**: T-18 산출물 전체 해소, 별칭·오버라이드 보정, 해소율(방법별) 리포트, relation_id 중복 0 확인, **SC-03 검수 시트 200건 생성**(utf-8-sig CSV, 원문명·해소 결과·방법·점수·후보·DART 링크 열, 정답 입력 열) | programmer | **opus** | todo | T-19, T-20 | `data/normalized/relations/*.jsonl`, `entities/unresolved.jsonl`, `resolve_report.csv`, 검수 시트 | 시트는 이 시점 해소기 버전으로 고정(버전·생성일 시트에 기록) |
| T-31 | F-08 | F-08 검증: 규칙 우선순위·동명이인·해외명·PERSON 케이스, FUZZY confidence(둘 다 FUZZY면 작은 값), 중복 시 중단 동작, 시트 생성·정확도 계산 스크립트(가짜 검수 결과로) 검증, 실데이터 리포트 수치 재현 | qa-tester | opus | todo | T-30 | `docs/qa/T-31.md` | M1 최대 품질 리스크라 opus 권장 |
| T-32 | F-08 | **SC-03 엔터티 해소 200건 검수** — 검수 시트의 각 행에서 해소 결과가 맞는지 DART 등으로 확인해 정답 열 입력 | **사용자** | - | todo | T-31 | 입력 완료된 검수 시트 | **시트 준비 시점: T-31(F-08 QA) PASS 직후 = 웨이브 6 중반.** 예상 소요 3~4시간(건당 약 1분 가정, 추정) |
| T-33 | F-08 | 검수 결과로 정확도 계산(SC-03 판정, 해소율 함께 보고). 95% 미만이면 오류 유형 분석 → 규칙·별칭 보정 → 재해소 → 변경된 행만 사용자 재검수 요청 | programmer | **opus** | todo | T-32 | 정확도 리포트, 보정된 `relations/*.jsonl` | 보정 시 T-34 실데이터 재적재(실데이터 DB 초기화 후 전체 적재) 필요 — relation_id가 바뀌면 MERGE로 옛 관계가 지워지지 않음 |
| T-34 | F-09 등 | **실데이터 통합 적재**(integrator): F-02 엔터티·근거 + F-08 관계·미해소 엔터티 → 실데이터 Neo4j 전체 적재, compute_valid_to, 허브 노드 목록 확정(관계 수 상위 기준, decisions.md 기록), coverage(SC-01, SC-02 수치), 적재 시간(F-09 AC 10분), **U-04** 정정보고서 존재 여부 조사 | integrator | opus | todo | T-10, T-12, T-31, T-06, T-23 | 적재 로그, coverage 결과, U-04 조사 자료(`docs/reports/` append) | T-33에서 보정되면 재적재 |
| T-35 | F-09, F-11, F-12 | **architect: U-04 결정 + 실데이터 Cypher 피드백 반영** — 정정보고서 행 종료 규칙, 실데이터에서 드러난 질의·성능 문제 반영 | ontology-architect | fable(정의 고정) | todo | T-34 | decisions.md, `ontology/*` 갱신 | U-04 결과가 valid_to 규칙을 바꾸면 F-09 재작업 행 추가 |
| T-36 | F-28 | **실데이터 골든 질의 초안** CQ-01~09 20개 이상(입력·기대 결과·근거 접수번호, 실데이터 Neo4j와 DART 원본 캐시 근거) — `verified_by`는 비워 두고 확인용 목록 작성 | programmer | sonnet | todo | T-27, T-34 | `eval/cq_golden/CQ-*_*.yaml` 초안, 확인 목록 | |
| T-37 | F-28 | **골든 질의 사람 확인** — 각 골든의 기대 결과를 DART 원문에서 확인하고 `verified_by` 기입 | **사용자** | - | todo | T-36 | 확인 완료 골든 | **사용자 확인 필요**: 02_features F-28은 "사람이 DART에서 확인"으로 규정. 사용자가 직접(예상 1~2시간, 추정) 할지, 범위 변경(에이전트 확인 허용)을 planner에 요청할지 결정 |
| T-38 | F-28 | **실데이터 회귀·성능 실행 검증**: `--milestone M1` 실행, SC-04(20개 중 19개), SC-05(3홉 노출·4홉 경로 p95 2초, 50회), SC-06(100%) 판정 리포트, 실패 항목 원인 분류(데이터/질의/골든) | qa-tester | sonnet | todo | T-37, T-35 | `eval/reports/cq_{date}.md`, `docs/qa/T-38.md` | F-11 "CQ 골든", F-12 "SC-05" 이월 AC 판정 |
| T-39 | M1 | **M1 E2E·DoD 증거 수집**: `tests/e2e/`에 데모 시나리오 1~6(curl/OpenAPI) 실데이터 실행, DoD 체크리스트 항목별 증거(SC-01~06, 전 기능 QA PASS, 새 환경 기동, 키 grep) 정리 | integrator | opus | todo | T-29, T-33, T-38 | `tests/e2e/*`, E2E 결과 | 데모 5번에 valid_to 한계(03_milestones) 설명 포함 |
| T-40 | M1 | M1 독립 평가 | evaluator | opus | todo | T-39 | `docs/eval/eval_M1.md` | |
| T-41 | M1 | M1 Go / 조건부 Go / No-Go 판정 | pm | opus | todo | T-40 | `docs/status.md`, `docs/decisions.md` | |

---

## 3. 실행 순서 (웨이브)

"시작 조건"이 충족되면 해당 웨이브 안의 작업을 동시에 실행한다. 웨이브 안의 화살표(→)는 같은 레인 안의 순차 실행이다.

| 웨이브 | 시작 조건 | 동시 실행 묶음(레인) | 병렬 인원 |
|---|---|---|---|
| **W0** | 지금 | T-01(integrator) · T-02(사용자, 언제든) | 1 |
| **W1** | T-01 pm 확인(pytest 0건 정상 종료, 한글 출력 정상) | 레인A: T-03 → T-04 (F-00) / 레인B: T-05 → T-06(사용자) (Neo4j) | 2 |
| **W2** | F-00 done(T-04 PASS). T-09는 추가로 T-05 done (D-58: T-06은 T-34 전까지로 이동) | 레인A: T-07 → T-08 (F-01) / 레인B: T-09 → T-10 (F-09) | 2 |
| **W3** | 레인A·B: F-01 done(T-08). 레인C: F-09 done(T-10) | A: T-07a → T-11 → T-12 (F-01 경미 보완 → F-02 + 실행; T-07a는 작아 T-11 코드 작성과 병행 가능, T-11 **실데이터 실행** 전 완료 권고) / B: T-13 (F-03 코드) / C: T-14 → T-15 (F-11) | 3 |
| **W4** | 레인A·B: F-02 done(T-12) + T-13 review. 레인C: F-11 done(T-15) | A: T-16 → T-17(architect) → T-18 → T-19 (F-03 표본→결정→전체) / B: T-20 (F-08 구현, opus) / C: T-21 → T-22 (F-12) | 3 |
| **W5** | F-12 done(T-22) | T-23(architect, Cypher 피드백) / T-24 → T-25 (F-22) / T-26 → T-27 (F-28 하네스) / T-28(T-24 review 후) → T-29 (F-32 마무리) | 3~4 |
| **W6** | F-03 done(T-19) + T-20 review | A: T-30 → T-31 → **T-32(사용자 검수)** → T-33 (F-08 실데이터·SC-03) / B: T-34(T-31 PASS 후, integrator) → T-35(architect U-04) | 2 |
| **W7** | T-34 done + T-27 done | T-36 → **T-37(사용자 골든 확인)** → T-38 (F-28 실데이터) | 1 |
| **W8** | T-29, T-33, T-38 done | T-39 → T-40 → T-41 | 1 |

판단 메모
- **W0을 F-00과 병렬로 하지 않은 이유**: F-00의 테스트 실행에 `pyproject.toml`·pytest 설정·UTF-8 환경이 먼저 있어야 하고, 둘이 동시에 pyproject를 만들면 충돌한다. T-01은 골격만이라 짧다. 대신 F-32의 Neo4j 부분(T-05)은 소유 파일이 겹치지 않아 F-00과 병렬(W1).
- **임계 경로**: T-01 → T-03 → T-07 → T-11 → T-16 → T-17 → T-18 → T-30 → T-31 → T-32(사용자) → T-33 → T-39. 그래프 쪽 레인(F-09 → F-11 → F-12 → F-22/F-28)은 픽스처로 진행되므로 이 경로보다 먼저 끝난다.
- W4·W6은 레인 간 시작 조건이 다르므로, 레인별로 조건이 되는 대로 시작한다(웨이브 전체를 기다리지 않음).
