<<<<<<< HEAD
# kgraph

DART 공시 기반 기업 관계 지식 그래프. 기획·설계 문서는 `docs/`, 온톨로지는 `ontology/`에 있다.

## 픽스처 API 데모

Docker Desktop을 실행한 뒤 프로젝트 루트에서 다음 명령을 실행한다. Python 3.11이 필요하다.

```powershell
py -3.11 scripts/demo.py
```

별도 Compose 데모 그래프에 `mini_graph`를 적재하고 헬스 체크가 통과할 때까지 기다린다. 데모는 저장소의 환경 설정 없이 실행할 수 있다. 데모 Neo4j 포트는 Docker 네트워크 내부에 있고 API만 로컬에 열린다.

```powershell
curl.exe http://127.0.0.1:8000/api/v1/health
curl.exe http://127.0.0.1:8000/api/v1/entities/99990002
curl.exe "http://127.0.0.1:8000/api/v1/paths?src=99990005&dst=99990001&as_of=2026-12-01"
```

OpenAPI는 [로컬 API 문서](http://127.0.0.1:8000/docs)에서 본다. 데모 종료는 `py -3.11 scripts/demo.py stop`이다.
8000 포트를 사용 중이면 PowerShell에서 `$env:KGRAPH_API_PORT = "8001"`을 설정한 뒤 데모를 실행한다. 위 요청에도 같은 포트를 쓴다.

## 개발 환경 준비 (Windows, Git Bash 또는 PowerShell)

모든 명령은 **프로젝트 루트**에서 실행한다.

1. Python 3.11 가상환경 만들기 (이미 `.venv`가 있으면 생략)
   ```
   py -3.11 -m venv .venv
   ```
2. 프로젝트 editable 설치 + dev 의존성(pytest) + UTF-8 출력 설정
   ```
   .venv/Scripts/python -m pip install -U pip
   .venv/Scripts/python scripts/bootstrap.py
   ```
   - `pip install -e . --group dev`를 실행하고(pip 25.1 이상 필요),
   - `.venv` site-packages에 `kgraph_utf8.pth`를 써서 이 `.venv`의 python이 항상 UTF-8로 출력하게 한다
     (Windows에서 파이프·리다이렉트 출력의 한글이 cp949로 깨지는 문제 해결).
3. 비밀값: `.env.example`을 참고해 `.env`를 직접 만든다. `.env`는 git에서 제외되며 에이전트는 열지 않는다.

## 자주 쓰는 명령

| 목적 | 명령 |
|---|---|
| 단위 테스트 | `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` |
| 실제 DART API 호출 테스트만 | `.venv/Scripts/python -m pytest -m live` |
| Neo4j 테스트만 (테스트 인스턴스 기동 후) | `.venv/Scripts/python -m pytest -m neo4j` |
| 온톨로지 검증 | `.venv/Scripts/python ontology/tools/validate.py` |
| 픽스처 CQ (픽스처 전용 그래프 접속 설정 필요) | `.venv/Scripts/python -m eval.cq_golden.run --milestone M1 --fixtures` |

- 테스트 마커: `neo4j`(테스트용 Neo4j 필요, 미기동 시 skip — 아래 "Neo4j 실행"), `live`(실제 DART 호출, 기본 제외).
- 수집된 테스트가 0건이면 pytest 종료 코드 5 대신 0으로 끝난다(`tests/conftest.py`).

### 한글이 깨질 때

`scripts/bootstrap.py`의 UTF-8 훅을 설치하지 않았거나 다른 python을 쓰는 경우, 래퍼로 실행한다.

- Git Bash: `scripts/py -m pytest` (내부에서 `PYTHONUTF8=1 PYTHONIOENCODING=utf-8` 설정)
- cmd/PowerShell: `scripts\py.cmd -m pytest`
- 또는 직접: `PYTHONUTF8=1 PYTHONIOENCODING=utf-8 .venv/Scripts/python ...` (Git Bash)

PowerShell에서 python 출력을 `Select-Object` 등 cmdlet으로 **파이프**하면 PowerShell이 cp949로 해석해 깨진다(python 쪽 문제 아님). 그때는 먼저 실행:
`[Console]::OutputEncoding = [Text.UTF8Encoding]::new()`

파일 입출력 코드는 훅과 무관하게 항상 `encoding="utf-8"`을 명시한다.

## Neo4j 실행 (T-05)

Docker Desktop이 필요하다(메모리 8GB 할당 기준). 이미지 `neo4j:5.26.34-community`(5.26 LTS)는 `docker-compose.yml`에 고정되어 있다.

| 인스턴스 | 용도 | 접속 | 브라우저 | 비밀번호 |
|---|---|---|---|---|
| `neo4j` (data) | 실데이터 | `bolt://localhost:7687` | http://localhost:7474 | `.env`의 `NEO4J_PASSWORD` (필수, 8자 이상) |
| `neo4j-test` (test) | pytest 전용 | `bolt://localhost:7688` | http://localhost:7475 | `NEO4J_TEST_PASSWORD`, 기본 `kgraph-test-pw` |

포트는 127.0.0.1에만 열린다. 메모리 상한: data 4GB(heap 최대 2G + pagecache 1G), test 2GB(heap 최대 1G + pagecache 256M).

1. `.env`에 다음 3줄을 넣는다(값은 직접 정한다. 실데이터 인스턴스 첫 기동 전에 넣어야 한다):
   ```
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=<8자 이상 임의 문자열>
   ```
   `docker compose`는 프로젝트 루트 `.env`의 `NEO4J_PASSWORD`를 읽고, 앱(`kgraph.common.config.get_settings()`)도 같은 세 변수를 읽는다.
2. 기동·중지·상태 (Git Bash / PowerShell / cmd 공통):

   | 목적 | 명령 |
   |---|---|
   | 테스트 인스턴스 기동(+healthy 대기) | `.venv/Scripts/python scripts/neo4j.py up test` |
   | 실데이터 인스턴스 기동 | `.venv/Scripts/python scripts/neo4j.py up data` |
   | 둘 다 기동 | `.venv/Scripts/python scripts/neo4j.py up all` |
   | 상태·메모리 사용량 | `.venv/Scripts/python scripts/neo4j.py status` |
   | 중지(데이터 볼륨 유지) | `.venv/Scripts/python scripts/neo4j.py down` (또는 `down test` / `down data`) |
   | 테스트 DB 완전 초기화 | `.venv/Scripts/python scripts/neo4j.py reset-test` |
   | 로그 | `.venv/Scripts/python scripts/neo4j.py logs data -n 100` |

   PowerShell·cmd에서는 `.venv\Scripts\python scripts\neo4j.py ...`도 같다.
3. 비밀번호는 **데이터 볼륨이 비어 있을 때(첫 기동)만** 적용된다. 첫 기동 뒤 `.env` 값을 바꾸면 접속이 실패한다. 바꾸려면 브라우저에서 `ALTER CURRENT USER SET PASSWORD FROM '<old>' TO '<new>'`를 실행하거나, 실데이터가 없을 때 `scripts/neo4j.py down data` 후 `docker volume rm kgraph_neo4j_data kgraph_neo4j_logs`로 초기화한다.

### Neo4j 테스트

- `neo4j` 마커 테스트는 **테스트 인스턴스(7688)만** 쓴다. 미기동이면 skip된다.
- 판정 실행(qa·pm, skip 0건 필수): `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest` — 미기동이면 skip 대신 오류(종료 코드 4).
  PowerShell: `$env:KGRAPH_REQUIRE_NEO4J=1; .venv/Scripts/python -m pytest`
- 테스트 인스턴스 접속 정보 바꾸기: `NEO4J_TEST_URI`, `NEO4J_TEST_USER`, `NEO4J_TEST_PASSWORD` (7687은 거부됨).
- neo4j 테스트를 포함한 pytest 세션 둘이 동시에 실행되면 뒤의 세션이 앞 세션이 끝날 때까지 기다린다(`.pytest_cache/kgraph-neo4j-test.lock`).
- 픽스처(`tests/conftest.py`): `neo4j_driver`(세션), `neo4j_db`(데이터 비움, 제약·인덱스 유지), `neo4j_empty_db`(제약·인덱스까지 비움), `neo4j_settings`, `neo4j_clear`.
- 모든 테스트는 프로젝트 `.env`와 `DART_API_KEY`·`ANTHROPIC_API_KEY`·`NEO4J_*` 환경변수를 읽지 않도록 격리된다(`live` 마커만 예외).

## 디렉터리

```
src/kgraph/   본체 패키지 (common, ingest/dart, ingest/ftc, resolve, store, query, analysis, extract, agent, monitor, api)
eval/         평가 도구 (python -m eval.<모듈>)
tests/        pytest (testpaths)
ontology/     온톨로지 스키마·SHACL·CQ (ontology-architect 소유)
scripts/      실행 보조 스크립트
config/       설정 yaml (비밀값 제외)
data/         수집·정규화 산출물 (git 제외)
```
=======
# ontology
>>>>>>> 24bbfca45365e86aa19aa012f7ccd55036ffda0c
