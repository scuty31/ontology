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
- 실데이터 골든 평가(`eval.cq_golden.run`에서 `--fixtures` 없이 실행)는 `real_service()`가 7687이 아닌 URI를 거부하고 READ 세션만 연다.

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

## 실데이터 API 실행 (포트 8010)

위 "픽스처 API 데모"(포트 8000·8001, 가짜 `mini_graph`)와 다르다. 이 절은 실데이터 Neo4j(`kgraph-neo4j`, 7687)에 API를 붙여 데모 1~6을 실행한다. 실데이터 API는 **8010** 포트를 쓴다. 8000·8001은 픽스처 데모용이니 쓰지 않는다.

### 전제: 실데이터는 저장소에 없다

`data/`는 git에서 제외된다. 그래서 새로 클론한 저장소에는 실데이터가 없다. 두 경우로 나눈다.

- **(a) 이미 적재된 `kgraph-neo4j` 볼륨을 쓰는 경우**: 이 PC에 실데이터 볼륨(`kgraph_neo4j_data`)이 있다. 아래 1~4단계만 하면 데모 1~6을 재현할 수 있다. 수집·적재는 하지 않는다.
- **(b) 처음부터 수집·적재하는 경우**: 볼륨이 없거나 비어 있다. DART API를 호출해야 한다. 아래 "처음부터 수집·적재" 절을 본다. **실행 전에 사용자 확인이 필요하다.**

### 현재 적재본 (2026-12-25 T-81a M2 정형 적재 기준 — T-54 지분 적재본 + 공정위 집단·소속 + 재무)

| 항목 | 값 |
|---|---|
| Entity | 68,940 (T-54 66,272 + 공정위 새 엔터티 2,668) |
| `:BusinessGroup` | 109 (공정위 기업집단) |
| Evidence | 61,494 (지분·기업 29,975 + 공정위 18,732 + 재무 12,787) |
| HOLDS_SHARES | 260,691 (FY2021 47,475 · FY2022 50,243 · FY2023 52,515 · FY2024 54,551 · FY2025 55,907) |
| MEMBER_OF_GROUP | 18,732 (지정년월 2021-05~2026-05, 2026-05 지정분 3,539만 열림) |
| FinancialFact | 76,018 (FY2021 13,585 · FY2022 14,028 · FY2023 15,683 · FY2024 16,270 · FY2025 16,452, `FACT_OF` 같은 수) |
| `:Hub` | 58 |
| 해소기 버전 | 0.2.3 |
| 별칭 지문 | 1368ddae |

확인용 읽기 Cypher(브라우저 http://localhost:7474 또는 아래 스크립트):

```
.venv/Scripts/python scripts/t34_query.py "MATCH ()-[r:HOLDS_SHARES]->() RETURN count(r) AS n"
```

`{"n": 260691}`가 나오면 위 적재본과 같다. 이 스크립트는 READ 세션만 열고 7687이 아닌 URI는 거부한다.

### 1. `.env` 변수 (이름만)

앱(`kgraph.common.config`)이 읽는 변수다. 값은 직접 정하고 README·커밋에 적지 않는다.

| 변수 | 필요한 경우 |
|---|---|
| `NEO4J_URI` | API·적재·확인 스크립트 (실데이터는 7687) |
| `NEO4J_USER` | 위와 같음 |
| `NEO4J_PASSWORD` | 위와 같음. `docker compose`도 이 값을 읽는다(위 "Neo4j 실행" 1항) |
| `DART_API_KEY` | (b) 수집할 때만 |
| `DATA_DIR` | 선택. 기본 `data` |

### 2. 기동 전 확인: 컨테이너와 7687 포트

```
docker ps --filter name=kgraph-neo4j
docker port kgraph-neo4j 7687
```

- `kgraph-neo4j`가 `Up ... (healthy)`이어야 한다. 꺼져 있으면 `.venv/Scripts/python scripts/neo4j.py up data`로 켠다.
- `docker port kgraph-neo4j 7687`의 출력은 **`127.0.0.1:7687`**이어야 한다.
- **출력이 비어 있으면** 컨테이너는 healthy인데 호스트 포트가 게시되지 않은 상태다(Docker 재시작 뒤 발생한 사례가 있다). 볼륨을 유지한 채 재기동한다.
  ```
  docker restart kgraph-neo4j
  ```
  또는 `.venv/Scripts/python scripts/neo4j.py down data` 후 `.venv/Scripts/python scripts/neo4j.py up data`. 재기동 뒤 `docker port kgraph-neo4j 7687`을 다시 확인한다.
- **경고: `scripts/neo4j.py reset-data`는 실데이터 볼륨을 지우고 다시 만든다.** 포트 문제를 고치는 명령이 아니다. 쓰지 않는다.

### 3. API 기동 (8010)

프로젝트 루트에서 실행한다. `.env`의 `NEO4J_*`를 읽어 7687에 접속한다.

```
.venv/Scripts/python -m uvicorn kgraph.api.main:app --host 127.0.0.1 --port 8010
```

다른 터미널에서 확인한다.

```
curl -s http://127.0.0.1:8010/api/v1/health
```

`{"status":"ok","graph":"ok"}`가 나오면 된다. 종료는 API를 띄운 터미널에서 `Ctrl+C`다. OpenAPI 문서는 http://127.0.0.1:8010/docs 에 있다.

### 4. 데모 1~6

- 모두 GET이다. 응답 헤더까지 보려면 `curl -s -D - "<URL>"`을 쓴다.
- PowerShell에서는 `curl`이 `Invoke-WebRequest` 별칭이므로 **`curl.exe`**를 쓴다. URL은 큰따옴표로 감싼다(`&` 때문).
- 한글 검색어는 퍼센트 인코딩한다(`태영건설` = `%ED%83%9C%EC%98%81%EA%B1%B4%EC%84%A4`).

```
# 데모 1. 커버리지 (집계 객체 1건. 첫 요청은 수 초 걸릴 수 있다)
curl -s "http://127.0.0.1:8010/api/v1/meta/coverage"

# 데모 2. 기업 검색: 태영건설 -> entity_id 00153861
curl -s "http://127.0.0.1:8010/api/v1/entities?q=%ED%83%9C%EC%98%81%EA%B1%B4%EC%84%A4"

# 데모 3. 2023-12-27 기준 태영건설 노출 (3홉)
curl -s -D - "http://127.0.0.1:8010/api/v1/entities/00153861/exposure?max_hops=3&as_of=2023-12-27"

# 데모 4. 공시 근거 (ev: 의 콜론은 %3A)
curl -s "http://127.0.0.1:8010/api/v1/evidence/ev%3A2ef68460f76c54b6"

# 데모 5. 최신(as_of 생략 = 오늘) 기준 태영건설 노출
curl -s -D - "http://127.0.0.1:8010/api/v1/entities/00153861/exposure?max_hops=3"

# 데모 6. 상장사 간 지분 경로: (주)와이즈넛 -> 삼성증권(주)
curl -s -D - "http://127.0.0.1:8010/api/v1/paths?src=00351427&dst=00104856&max_hops=4"

# 재무 3개년: 에코프로비엠 (자료가 없는 연도는 0이 아니라 빈 목록)
curl -s "http://127.0.0.1:8010/api/v1/entities/01160363/financials?years=2023&years=2024&years=2025"
```

**데모 3 기대 결과** (위 적재본 기준):

- HTTP 200, 본문은 JSON 배열이고 원소(상장사) **100개**.
- 응답 순서상 첫 세 상장사는 한일시멘트(주)(`01319808`), 한일홀딩스(주)(`00162993`), (주)삼양사(`00896285`)다. 각각의 첫 대표 경로(`paths[0]`)는 `00153861 → 대상` 1홉이고, 그 엣지의 `evidence_ids`는 **`ev:2ef68460f76c54b6`**이다.
- 태영건설은 연결이 많은 기업이라 응답에 **수 초**가 걸릴 수 있다(관측 1.3~4.2초 — 2026-12-10 재적재 뒤 3회 4.2·1.6·1.3초, 첫 요청이 가장 느림).
- 100개는 노출의 기본 반환 상한이다. 결과가 상한에서 잘렸는지는 아래 "데이터 범위·시점"의 "결과 상한"을 본다.

데모 4는 근거 1건(접수번호 `20230317000233`, `사업보고서 (2022.12)`, DART 뷰어 URL 포함), 데모 6은 1홉 경로 1개를 돌려준다.

### 5. 웹 화면 실행 (포트 5173)

브라우저에서 기업을 검색하고 상세·관계 표·그래프·재무·근거를 본다. 화면은 위 3단계의 API(8010)에서 자료를 받으므로 **API를 먼저 켜 둔다**.

- **전제**: Node.js와 npm. Node v26.6.0, npm 11.18.0에서 확인했다. `node -v`와 `npm -v`로 버전을 본다.
- **처음 한 번 설치**(인터넷 필요). 프로젝트 루트에서 실행한다.
  ```
  npm --prefix web ci
  ```
- **실행**: API를 띄운 터미널은 그대로 두고, 다른 터미널의 프로젝트 루트에서 실행한다.
  ```
  npm --prefix web run dev
  ```

터미널에 나온 주소(기본 http://localhost:5173)를 브라우저로 연다. `에코프로비엠`을 검색해 고르면 관계 표와 재무 3개년이 나온다.

- **주소가 5173이 아니면** 다른 프로그램이 5173을 쓰고 있는 것이다. API는 5173에서 온 요청만 허용하므로 화면이 자료를 받지 못한다. 그 프로그램을 끄고 다시 실행한다.
- **"서버에 연결할 수 없습니다"가 나오면** API가 꺼져 있는지 본다(3단계의 `/health`).
- 종료는 각 터미널에서 `Ctrl+C`다. 화면 개발용 명령은 `web/README.md`에 있다.

### 재기동 주의

- Docker Desktop이나 PC를 재시작한 뒤에는 API를 띄우기 전에 **항상 2단계(`docker port kgraph-neo4j 7687`)를 다시 확인**한다. 포트가 비어 있으면 API의 `/health`가 연결 오류로 실패한다.
- 재기동은 볼륨을 유지하는 `docker restart` 또는 `scripts/neo4j.py down data` → `up data`만 쓴다. `reset-data`는 쓰지 않는다.
- API를 다 썼으면 `Ctrl+C`로 종료해 8010 포트를 비운다.

### 처음부터 수집·적재 (경우 b)

**DART API를 호출하므로 실행 전에 사용자 확인을 받는다.** 일일 호출 한도는 설정값 19,000이다(`corp_master`의 `--daily-limit` 기본값). 사용량은 `data/cache/dart_usage.json`에 날짜별로 기록된다(마지막 기록 2026-12-02 = 11,941회). 한도에 걸리면 멈추며, 다시 실행하면 진행 상태 파일로 이어받는다.

| 순서 | 기능 | 명령 | DART 호출량 | 근거 |
|---|---|---|---|---|
| 1 | F-02 기업 마스터 | `.venv/Scripts/python -m kgraph.ingest.dart.corp_master --listed-only` | 4,024회(실측: 종목코드 보유 4,023사 개황 + corpCode ZIP 1) | `docs/tasks.md` T-11, `docs/qa/T-12.md` |
| 2 | F-03 지분 수집·정규화 FY2025 | `.venv/Scripts/python -m kgraph.ingest.dart.ownership --year 2025 --markets KOSPI,KOSDAQ,KONEX` | 수집 전 추정: 2·3단계 합계 약 12,500회(최악 13,586) | D-64, `docs/reports/t18_f03_full_collection.md` |
| 3 | F-03 지분 수집·정규화 FY2022 | `.venv/Scripts/python -m kgraph.ingest.dart.ownership --year 2022` | 2026-12-02 하루 누적 11,941회(`dart_usage.json`, 단계별 분리 미확인) | `docs/reports/t18_f03_full_collection.md`, `docs/reports/t18a_report.md` |
| 3-1 | F-03 확장 수집 FY2024 | `.venv/Scripts/python -m kgraph.ingest.dart.ownership --year 2024 --daily-cap 16092` | 실측 6,929회(`network_calls`) | `docs/reports/t53_report.md` |
| 3-2 | F-03 확장 수집 FY2023 | `.venv/Scripts/python -m kgraph.ingest.dart.ownership --year 2023 --daily-cap 16092` | 실측 6,845회(`network_calls`) | `docs/reports/t53_report.md` |
| 3-3 | F-03 확장 수집 FY2021 | `.venv/Scripts/python -m kgraph.ingest.dart.ownership --year 2021 --daily-cap 10552` | 실측 6,663회(`network_calls`) | `docs/reports/t53_report.md` |
| 4 | F-08 엔터티 해소 | `.venv/Scripts/python -m kgraph.resolve --in data/normalized/raw_relations/ownership_2022.jsonl --in data/normalized/raw_relations/ownership_2025.jsonl --in data/normalized/raw_relations/ownership_2021.jsonl --in data/normalized/raw_relations/ownership_2023.jsonl --in data/normalized/raw_relations/ownership_2024.jsonl --out data/normalized` | 0회 | `docs/reports/t30_report.md`, `docs/reports/t33_report.md`, `docs/reports/t54_report.md` (D-271. 같은 ID의 엔터티는 처음 본 표시 이름을 유지하므로 입력 순서를 고정한다.) |
| 5 | F-09 적재 (M2: 두 번, 순서 고정) | ① 공정위 집단·소속: `.venv/Scripts/python -m kgraph.store.load --all --input-dir data/normalized/ftc --ftc-manifest data/normalized/ftc/manifests/ftc.jsonl` → ② 정형 전체(지분·재무): `.venv/Scripts/python -m kgraph.store.load --all --ftc-manifest data/normalized/ftc/manifests/ftc.jsonl` | 0회 (① 약 1분, ② 약 79분 — 재무 사실 적재가 대부분) | `docs/reports/t81a_report.md` 4장(D-369 (1): ②가 지분 엔터티 표시 이름을 T-54 값으로 유지하고 `valid_to`를 마지막으로 계산하므로 ① 다음에 ②), `docs/reports/t45_report.md` |

- 1단계 `--listed-only`는 실행 기록에 명령 원문이 없어, 산출물(종목코드 보유 법인 4,023개 Entity)과 기능 명세의 CLI로 맞춘 인자다.
- 원응답 캐시(`data/raw/dart/`)가 있으면 2·3단계에 `--from-cache`를 붙여 **DART 호출 0회**로 산출물을 다시 만들 수 있다(`docs/reports/t18a_report.md`, `docs/reports/t43_report.md`). 1단계의 캐시 재사용 시 호출 수는 확인하지 않았다.
- 1~3단계를 하루에 모두 하면 추정 합계(약 16,500~17,600회)가 한도 19,000에 가깝다. 그날 이미 쓴 호출이 있으면 날짜를 나눈다.
- 5단계는 빈 볼륨에 적재하는 것을 전제로 한다. 이미 데이터가 있는 볼륨을 초기화하는 일은 데이터 삭제이므로 이 README의 절차에 넣지 않는다(사용자 결정).

## 데이터 범위·시점

### 적재 범위 (현재 적재본, 2026-12-25 T-81a)

- 출처: DART 정기보고서 주요정보 API 중 타법인출자현황·최대주주현황(사업보고서).
- 적재 사업연도: **FY2021~FY2025** 다섯 해(FY2025는 KONEX 외 기타법인(E) 보충 포함).
- 관계(HOLDS_SHARES) 260,691개. 관계의 최소 접수일(`disclosed_at`)은 **2021-05-10**이다.
  기준 시점이 이를수록 그때까지 접수된 근거가 적어 결과가 적거나 빌 수 있다.
- 공정위 기업집단·소속회사(공정위 API): 지정년월 **2021-05~2026-05**, 집단 109개·소속 관계(MEMBER_OF_GROUP) 18,732개. 소속은 다음 지정년월 1일에 닫히고(`valid_to`), 2026-05 지정분은 열려 있다. 기본 노출·경로 탐색에는 소속 관계가 들어가지 않는다.
- 재무 주요계정(DART 단일회사 주요계정): **FY2021~FY2025**, 사실 76,018개.
- 재무 한계: 정정 공시 회사는 접수일이 정정일이라 **과거 시점(`as_of`)으로 보면 재무가 비어 보일 수 있다**. 그 회사·연도의 값이 없으면 0이 아니라 **"자료 없음"**(빈 목록)이다.

### `as_of`(기준 시점) 규칙

- 관계는 `disclosed_at ≤ as_of`이고 `valid_to`가 없거나 `valid_to > as_of`일 때 보인다. `as_of`를 생략하면 오늘 날짜다.
- `valid_to` = 같은 제출회사·같은 API·같은 관계 유형으로 낸 **다음 정기보고서의 접수일**.
  다음 보고서에 같은 관계가 다시 나오든(갱신) 안 나오든(처분) 같은 규칙으로 닫힌다.
  다음 보고서가 "데이터 없음"(DART 013)이면 닫지 않는다(미제출과 0건을 구분할 수 없음).
- 접수일 기준이므로 미래 정보가 섞이지 않는다. 다음 보고서가 접수되기 전 시점에는 이전 관계가 계속 보인다.
- 기업 속성(상장 여부·시장 구분 등)은 시점과 무관한 최신값이다.
- 응답 엣지의 `props.basis_date`(예: 2022-12-31)로 어느 보고 기준일의 근거인지 확인할 수 있다.

### 알려진 한계

1. **연중 지분 변동은 늦게 반영된다**: 지분 관계는 사업보고서(FY2021~FY2025)에서만 만든다. 그래서 보고서 사이에 처분한 지분은 다음 사업보고서가 접수되기 전 시점에는 계속 보이고, 새로 취득한 지분은 그때까지 보이지 않는다. FY2020 이전 보고서는 적재하지 않았다.
2. **닫히지 않은 과거 지분 관계**: FY2021~FY2024 지분 관계 중 1,498개(제출회사 314곳)는 같은 회사가 같은 API로 낸 이후 사업연도 자료가 적재본에 없어 `valid_to`가 없다. 이미 처분한 지분이라도 최신 질의에 계속 나올 수 있다.
   사업연도별로는 FY2021 359개 · FY2022 252개 · FY2023 384개 · FY2024 503개다(2026-12-26 측정). 이 중 1,131개는 FY2025 지분 자료가 전혀 없는 회사 224곳의 것이다.
   FY2025 관계 55,796개도 열려 있지만, 가장 최근 사업연도라서 정상이다.
   닫히지 않은 원인(상장폐지·보고서 미제출·보고할 지분 없음 등)은 현 적재본 기준으로 분류하지 않았다. 어느 시점의 근거인지는 `props.basis_date`로 확인한다.
3. **결과 상한**: 노출(`/entities/{id}/exposure`)은 **기본 100개** 기업(`limit`으로 최대 500), 경로(`/paths`)는 **기본 10개**(`limit`으로 최대 50)를 돌려준다. 나머지는 `offset`으로 이어서 조회한다. 상한 도달 여부는 응답 헤더 `X-KGraph-Result-Limited`(true면 상한을 넘는 결과가 있어 상한까지만 반환)로, 적용한 상한 값은 `X-KGraph-Result-Limit`로 확인한다.
   결과가 완전하려면 `offset`이 0이고 `X-KGraph-Result-Limited`와 `X-KGraph-Truncated`(탐색 행 안전 상한 도달 여부)가 **모두 false**여야 한다.
   두 시점의 노출 결과를 비교할 때 상한에 걸린 목록끼리의 차이는 시점 효과의 크기가 아니다.
4. **노출 거르기와 대표 관계**: `sides`나 `min_share_ratio`를 주면 조건을 만족하는 경로가 있는 기업을 모두 찾는다. 위 두 헤더가 모두 false이고 `offset`이 0이면 적재 범위와 요청 범위 안에서 빠진 기업이 없다. 두 조건을 함께 주면 같은 경로가 둘 다 만족해야 한다. `hops`와 `side`는 거른 뒤의 값이다.

   두 회사 사이에 관계가 여러 개면 노출은 그중 하나만 보여 주고, 가장 큰 지분이라는 보장은 없다. 예를 들어 2023-12-27 기준 한진칼을 거르지 않고 조회하면 대한항공이 우선주 0.86%로 보인다(보통주는 26.13%). 두 회사 사이의 지분을 하나씩 보려면 `/entities/{id}/relations?rel_types=HOLDS_SHARES`를 쓴다. 지분이 200건을 넘는 기업은 목록이 잘리므로 `direction`(`IN`·`OUT`)으로 나눠 조회한다(5번).
5. **관계 목록은 200건까지**: `/entities/{id}/relations`와 웹의 관계 표·그래프는 한 기업의 관계를 최대 200건만 보여 준다. 조건에 맞는 전체 건수는 응답 헤더 `X-KGraph-Result-Total`에, 200건에서 잘렸는지는 `X-KGraph-Result-Limited`에 나온다. `X-KGraph-Truncated`가 true이면 전체 건수는 하한이다. 웹 화면은 전체 건수와 받은 건수를 함께 보여 준다.
   관계 유형 이름순으로 채우기 때문에 지분이 많은 기업은 뒤 순서인 소속 집단이 목록에서 빠진다. 예를 들어 삼성전자(`00126380`)는 전체 220건 중 받은 200건이 모두 지분 관계다(2027-01-02 확인). 웹 화면은 소속 집단을 따로 조회해 보여 준다.
   API에서는 `rel_types`(예: `rel_types=MEMBER_OF_GROUP`)와 `direction`(`IN`·`OUT`)으로 나눠 조회한다. 나눈 결과도 `X-KGraph-Result-Limited`가 true이면 잘린 것이다.
6. **외화로 공시한 회사의 재무**: 재무는 원화로 공시한 값만 싣고, 외화 값은 환산하지 않고 뺀다. 외화로 공시한 연도는 API에서 값이 없고 응답 헤더 `X-KGraph-Missing`에 `FOREIGN_CURRENCY`로 나온다. 화면에는 "외화 공시"로 나온다. **공시가 없다는 뜻이 아니다.** 이 이유는 재무 수집 기록(`data/normalized/manifests/financials_{연도}.manifest.jsonl`)에서 API를 켤 때 읽는다. 기록이 없으면 "자료 없음"으로 나온다.
   FY2021~FY2025 중 한 해라도 여기에 해당하는 회사는 25곳이다(2026-12-14 수집 기준). 24곳은 다섯 해 모두 재무가 없다(이 중 2곳은 일부 연도에 DART 조회 결과 자체가 없었다). 두산밥캣(`01032486`)은 FY2021·FY2022 재무가 있고 FY2023~FY2025가 없다.

## 디렉터리

```
src/kgraph/   본체 패키지 (common, ingest/dart, ingest/ftc, resolve, store, query, analysis, extract, agent, monitor, api)
web/          웹 화면 (React + Vite, 실행은 위 "웹 화면 실행")
eval/         평가 도구 (python -m eval.<모듈>)
tests/        pytest (testpaths)
ontology/     온톨로지 스키마·SHACL·CQ (ontology-architect 소유)
scripts/      실행 보조 스크립트
config/       설정 yaml (비밀값 제외)
data/         수집·정규화 산출물 (git 제외)
```
