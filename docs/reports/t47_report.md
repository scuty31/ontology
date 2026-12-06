# T-47 보고서 — README 실데이터 API 실행 절(C-2) + 데이터 범위·시점 절(C-3 README 몫)

- 담당: integrator(Claude, opus) / 일자: 2026-12-06 / 기준: `docs/specs/T-47.md`(확정, D-156·D-158·D-159)
- 상태: review 요청(tasks.md는 pm 문서라 수정하지 않음, 캔버스 7장)
- 변경 파일: `README.md`(추가 161줄, 삭제 0줄), `docs/reports/t47_report.md`(이 파일), `docs/claude_gpt/2026-12-06_T-47_integrator_claude.md`(알림), `docs/specs/T-47.md` 11장 기입
- DART 호출 0. 7687 쓰기 0. 7688 미사용. 코드·테스트 변경 0. `.env` 열지 않음. 커밋 없음.

## 1. 추가한 절 요약

README의 기존 "Neo4j 테스트" 절 뒤, "디렉터리" 절 앞에 새 최상위 절 2개를 넣었다. 기존 문장은 고치지 않았다(`git diff --stat -- README.md` → `161 insertions(+)`, 삭제 줄 0).

| 절 | README 줄 | 캔버스 요구 |
|---|---|---|
| `## 실데이터 API 실행 (포트 8010)` 도입 문단(8000·8001과 구분) | 111~113행 | R4 |
| `### 전제: 실데이터는 저장소에 없다` (a)/(b) | 115~120행 | R1 |
| `### 현재 적재본` 표 + 읽기 Cypher 1줄 | 122~139행 | R8 |
| `### 1. .env 변수 (이름만)` | 141~151행 | R3 |
| `### 2. 기동 전 확인` (`docker port`, 재기동, reset-data 경고) | 153~167행 | R2 |
| `### 3. API 기동 (8010)` | 169~183행 | R4 |
| `### 4. 데모 1~6` + 데모 3 기대 결과 | 185~218행 | R5 |
| `### 재기동 주의` | 220~224행 | R2 |
| `### 처음부터 수집·적재 (경우 b)` 표 | 226~241행 | R6·R7 |
| `## 데이터 범위·시점` (적재 범위, `as_of` 규칙, 알려진 한계 1~3) | 243~270행 | R9~R12 |

C-3 절은 `docs/reports/05_m2_prep_report.md` 4.3절 원안을 기준으로 했고 바꾼 점은 둘이다. (1) "2023-03-01 이전에 접수된 관계는 705개" 줄을 삭제했다(D-158 (4)). (2) 한계 3 "결과 상한"에 `X-KGraph-Result-Limit`·`X-KGraph-Truncated` 설명과 "모두 false" 문장을 넣었다(R12). 원안의 "(C-1 반영 후)" 꼬리표는 T-47 done이 T-46 done 뒤라 뺐다.

## 2. 근거 대조표 (README 명령·수치 ↔ 근거)

### 2.1 R6 적재 순서 명령

| README 줄 | README 내용 | 근거 | 판정 |
|---|---|---|---|
| 232 | `python -m kgraph.ingest.dart.corp_master --listed-only` | `src/kgraph/ingest/dart/corp_master.py` 208~210행(prog·`--listed-only`), `docs/02_features.md` 437행 CLI, `docs/tasks.md` T-11 "CLI `--listed-only`", 산출 4,023 = 종목코드 보유 법인 | 일치. 단 **실행 명령 원문 기록은 없음** → README 238행에 "산출물과 기능 명세의 CLI로 맞춘 인자"라고 명시 |
| 233 | `python -m kgraph.ingest.dart.ownership --year 2025 --markets KOSPI,KOSDAQ,KONEX` | `docs/reports/t18_f03_full_collection.md` 78행(`--year {2025 --markets KOSPI,KOSDAQ,KONEX \| 2022}`), `docs/reports/t43_report.md` 19행, D-64 범위(FY2025 = Y/K/N 2,770사) | 일치(보고서는 `--from-cache` 재생성 명령. 원수집은 `--from-cache` 없이 같은 인자) |
| 234 | `python -m kgraph.ingest.dart.ownership --year 2022` | 같은 78행, `t43_report.md` 20행, D-64(FY2022 = 전체 4,023사) | 일치 |
| 235 | `python -m kgraph.resolve --in data/normalized/raw_relations --out data/normalized` | `docs/reports/t30_report.md` 11행(같은 명령), `docs/reports/t33_report.md` 36행(0.2.3·별칭 1368ddae 재해소는 같은 `--in`, 출력 `data/work/t33/after` 뒤 적용) | 일치 |
| 236 | `python -m kgraph.store.load --all` | `docs/reports/t45_report.md` 10행, `docs/reports/t34_report.md` 455행, `src/kgraph/store/load.py` 63~64행 | 일치 |
| 239 | `--from-cache`로 2·3단계 DART 0회 | `src/kgraph/ingest/dart/ownership.py` 755행 help, `t18a_report.md` 14·58행, `t43_report.md` 19~20행 | 일치 |
| 174 | `python -m uvicorn kgraph.api.main:app --host 127.0.0.1 --port 8010` | `docs/reports/t39_report.md` 13행, 캔버스 R4, 이번 실행(4장) | 일치·실행 확인 |
| 157·161 | `docker port kgraph-neo4j 7687` → `127.0.0.1:7687` | D-145·D-146, `docker-compose.yml` 29·32행, 이번 실행 | 일치·실행 확인 |
| 165~166 | `docker restart kgraph-neo4j` / `scripts/neo4j.py down data` → `up data` | D-145 권고 명령, `scripts/neo4j.py` 179~183행(`up`·`down` 하위 명령) | 일치(재기동은 실행하지 않음 — 금지) |
| 167·223 | `reset-data`는 볼륨 삭제 | `scripts/neo4j.py` 187행 help "실데이터 7687 볼륨 초기화 후 재기동", `t45_report.md` 9행 | 일치 |
| 136 | `scripts/t34_query.py "MATCH ()-[r:HOLDS_SHARES]->() RETURN count(r) AS n"` | `scripts/t34_query.py` 1~7행(READ 세션·7687 외 거부), 이번 실행 결과 98,912 | 일치·실행 확인 |
| R3 표 | `NEO4J_URI`·`NEO4J_USER`·`NEO4J_PASSWORD`·`DART_API_KEY`·`DATA_DIR` | `src/kgraph/common/config.py` 32~37행 주석(env 이름), `src/kgraph/api/main.py` 82행 `require("neo4j_uri","neo4j_user","neo4j_password")` | 일치(값 없음. `ANTHROPIC_API_KEY`는 이 절차에 불필요해 뺐다) |

### 2.2 R7 DART 호출량

| README 줄 | README 수치 | 근거 | 구분 |
|---|---|---|---|
| 228 | 일일 한도 19,000(설정) | `corp_master.py` 210행 `--daily-limit` 기본 19000, `docs/status.md` 45행 | 설정값 |
| 228 | 마지막 기록 2026-12-02 = 11,941 | `docs/status.md` 45행, `t18_f03_full_collection.md` 5행, `t30_report.md` 4행 | 실측(기록) |
| 232 | F-02 4,024회 | `docs/tasks.md` T-11 pm done 비고 "DART 사용 4,024건(… 4,023 전원 개황 호출 + corpCode ZIP 1)" | 실측 |
| 233 | F-03 합계 약 12,500(최악 13,586) | `docs/tasks.md` T-18 비고(D-64) | **추정** |
| 234 | F-03 실측 2026-12-02 기록 11,941 | `docs/tasks.md` T-18 "DART 11,941건", `t18_f03_full_collection.md` 5행 | 실측. 단 그날 기록에 F-03 외 호출(T-16 표본 등)이 섞였는지는 **미확인** |
| 235·236 | F-08·F-09 0회 | `t30_report.md` 4행, `t45_report.md` 18행, `t44_report.md` 4행 | 실측 |
| 236 | 적재 약 1분 | `t44_report.md` 3장 59.9초, `t34_report.md` 455행 35초 | 실측 |
| 239 | 1단계 캐시 재사용 시 호출 수 | 근거 없음 | **미확인**으로 README에 표기 |
| 240 | 하루 합계 약 16,500~17,600 | 4,024 + 12,500 / 4,024 + 13,586 계산 | **추정**(README에 "추정 합계") |

### 2.3 R8·R9·R11 수치

| README 수치 | 근거 | 이번 7687 읽기 |
|---|---|---|
| Entity 57,445 · Evidence 14,150 · HOLDS_SHARES 98,912 · Hub 58 | `t45_report.md` 10행, D-146 | 57,445 · 14,150 · 98,912 · 58 일치 |
| FY2022 50,243 · FY2025 48,669 | `t45_report.md` 14행 | `/meta/coverage` `by_year` 2022 50,243 · 2025 48,669 일치 |
| 해소기 0.2.3, 별칭 1368ddae | `t33_report.md` 36행, `docs/qa/T-33.md` 7행 | (문서 대조만) |
| 재적재일 2026-12-04 | `t45_report.md` 3행 | - |
| 최소 `disclosed_at` 2022-04-26 | D-150·D-158 (1) | `min(r.disclosed_at)` = 2022-04-26 일치 |
| 열린 FY2022 문구 | D-158 (2) 원문 | 문구 그대로 복사(266행) |

### 2.4 R5 데모 3 기대 결과 · R12 헤더 이름

- 데모 URL 6개는 `docs/reports/t39_demo.md` 표와 글자 단위로 같다. 기대 결과(첫 세 상장사·`ev:2ef68460f76c54b6`)는 t39_demo 3장과 이번 실행 결과(4장)로 확인했다.
- 헤더 이름 `X-KGraph-Result-Limited`·`X-KGraph-Result-Limit`·`X-KGraph-Truncated`는 `docs/specs/T-46.md` R4·R7과 같다. **14:10 KST 실행 시점 API에는 새 헤더 2개가 아직 없었다**(T-46 미구현, 응답 헤더는 `x-kgraph-truncated: false`, `x-kgraph-rows: 1505`). README는 T-46 반영 뒤 상태를 설명하므로 T-47 done은 T-46 done 뒤라는 캔버스 9장 순서가 필요하다. 데모 3 기대 결과에는 `Result-Limited` 값을 적지 않았다(D-157 (4) 고정 기대값 금지와 같은 취지).

## 3. 금지 표현·키 grep (캔버스 10장 4·5·6)

`git diff -U0 -- README.md`의 추가 줄 대상:

| 패턴 | 결과 |
|---|---|
| `2023-03\|데이터 시작\|705\|추가 34\|제외 34\|공통 66` (+ `영구히`) | **0줄** |
| `2022-04-26` | 1줄 |
| `FY2022` / `FY2025` | 5줄 / 6줄 |
| `GPT 1라운드 오프라인 집계` | 1줄 |
| `7,534개·397사` | 1줄 |
| `352사·7,370개` | 1줄 (397사 누락 축약형 없음) |
| `X-KGraph-Result-Limited` | 2줄 |
| 키 형식(`password=`·`api_key=`·`sk-`·32자 이상 영숫자) | 0줄 |
| 삭제 줄(`^-` 단, `---` 제외) | 0줄 |

데모 3 URL의 `as_of=2023-12-27`은 `2023-03` 패턴에 걸리지 않는다. 데모 4 설명의 접수번호는 `20230317000233` 그대로이며 `2023-03` 문자열(하이픈 형식)은 없다.

## 4. 7687·8010 사용 기록

알림 파일 `docs/claude_gpt/2026-12-06_T-47_integrator_claude.md`.

| 구간 | 내용 |
|---|---|
| 13:41 KST 시작 | 7687 READ 집계(Entity·Evidence·HOLDS_SHARES·Hub·min disclosed_at), 8010 기동·`/health` ok. 이후 세션이 중단됨 |
| 14:09 KST 중단 | 오케스트레이터가 남은 uvicorn 종료·중단 줄 기록 |
| 14:10 KST 재개 시작 | `docker port kgraph-neo4j 7687` → `127.0.0.1:7687`, 8010 LISTEN 없음 확인 후 기동 |
| 데모 1~6 각 1회 | 모두 HTTP 200. 시간 1.68·0.25·2.25·0.03·2.11·0.72초(기록만) |
| 14:10 KST 종료 | API 종료, 8010 LISTEN 없음 확인, 종료 줄 기록. 쓰기 0, DART 0 |

이번 실행 관찰값(데모 3): 본문 배열 100개, 경로 합계 238개, 첫 세 상장사 한일시멘트(주)·한일홀딩스(주)·(주)삼양사, 각 `paths[0]` 엣지 `evidence_ids` = `["ev:2ef68460f76c54b6"]` → `t39_demo.md` 3장과 같음. 데모 5 본문 100개. 데모 6 `00351427 → 00104856` 경로 1개. 데모 1 `relations.total` 98,912, `valid_to` open 56,095 / closed 42,817.

## 5. 경계 밖 · 남은 일

- T-46(GPT): 새 헤더 구현 전에는 README 한계 3의 헤더가 실제 응답에 없다. T-46 done 뒤 qa-tester 재현에서 `curl -s -D -`로 헤더 존재를 함께 확인하면 된다.
- 코드와 README 명령의 불일치는 발견하지 못했다(수정 요청 없음).
- 미확인 2건(README에 표기): F-02 실행 인자 원문 기록 없음, F-02 캐시 재사용 시 호출 수.

## 6. QA 재현 절차 (캔버스 10장 3, 작성자와 다른 새 세션)

1. `docs/claude_gpt/`에 7687·8010 열린 알림이 없는지 확인하고 `2026-12-06_T-47qa_claude.md`에 시작 줄.
2. README "실데이터 API 실행" 절만 보고 2단계(`docker ps`·`docker port kgraph-neo4j 7687`) → 3단계(uvicorn 8010, `/health`) → 4단계 데모 3 curl.
3. 판정: HTTP 200, 본문 100개, 첫 결과들의 `paths[0]` 엣지 근거에 `ev:2ef68460f76c54b6`. 그 뒤 `docs/reports/t39_demo.md` 3장 첫 세 상장사와 대조.
4. API `Ctrl+C` 종료, 알림 종료 줄.
5. C-3 diff 확인: 3장 grep 명령 재실행.
