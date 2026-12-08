# T-63 공정위 기업집단·소속회사 수집

## 1. 구현

`designated_yms`와 `ym_to_date`가 지정년월을 읽고 검증한다. `fetch_groups`와 `fetch_group_members`는 페이지 단위 응답을 집단 엔터티와 소속 관계 후보로 변환한다. `resolve_members`는 마스터 법인등록번호와 기존 해소기를 사용한다. `collect`가 매니페스트와 산출물을 쓴다.

CLI는 `python -m kgraph.ingest.ftc.groups --since-year 2021 --max-calls N --out-dir <경로>`로 실행한다. `--yms`는 지정년월을 제한하고 `--num-of-rows`는 요청 페이지 크기를 설정한다. `--dry-run`은 기존 캐시의 페이지 적중 예상과 가정에 따른 호출 상한을 출력한다.

## 2. 요구사항 검증

| 요구 | 근거 |
|---|---|
| R1–R2 | 지정년월 정렬, 범위 안 연도 단독 값 거부, 날짜 경계 검사 |
| R3–R4 | 집단 ID와 이름 기반 대체 ID, 동일인 누락 및 원문별 UNKNOWN 집계, YAML 값 검증 |
| R5–R6 | 다중 페이지 소속 행, FTC 근거 ID와 인증 정보 없는 요청 위치, 지정월 기준일 |
| R7 | 정확한 법인등록번호 1건 우선, 중복과 미일치는 기존 이름 해소로 처리, FUZZY 점수·상장 수 집계 |
| R8–R9 | 오류 단위 격리, 건수 불일치 리포트, 페이지 총건수 변경 감지, 호출 상한에서 미처리 단위 기록 |
| R10–R11 | CLI 도움말과 오프라인 dry-run, MockTransport 검증 |
| R12 | 아래 캐시 재생 결과 |

## 3. T-62 캐시 재생

| 항목 | 결과 |
|---|---|
| 지정년월 | 202105, 202205, 202305, 202405, 202505, 202605 |
| 월 없는 과거 값 | 10개 제외, `1997` 날짜 변환 거부 |
| 202605 집단 | 102개(상호출자제한 47, 공시대상 55, UNKNOWN 0), 동일인 누락 0 |
| SK K1000050 | 151행, CORP_REG_NO 22, EXACT 118, ALIAS 6, UNR 5, 해소 행 중 상장 22 |
| 에쓰-오일 K2000059 | 2행, CORP_REG_NO 1, EXACT 1, 해소 행 중 상장 1 |
| 호출 | 0회. 캐시 사본 사용, 네트워크 접근 시 즉시 실패하는 transport로 검증 |

## 4. 산출물

| 경로 | 내용 |
|---|---|
| `entities/ftc.jsonl` | 집단과 마스터 밖 소속회사. 같은 집단 ID에는 최신 지정월 속성을 출력 |
| `relations/ftc.jsonl` | `MEMBER_OF_GROUP`, 출발·도착 ID, 지정월 기준일, 신뢰도, 근거 ID |
| `evidence/ftc.jsonl` | `FTC_API`, 서비스명, 정렬된 요청 위치, 행 식별 발췌 |
| `manifests/ftc.jsonl` | 호출 단위의 상태, 결과 코드, 오류 분류, 시도·페이지·행 수, 기대 행 수, KST 시각과 캐시 여부 |
| `summary.json` | 상태별 건수, 월×서비스별 실패 수, 기대 행 수가 다른 집단 |
| `report.json` | 건너뛴 연도 값, 미분류·누락 집단, 해소 방식별 건수와 상장 수 |

매니페스트 예시

```json
{"manifest_version":1,"endpoint":"affiliationCompSttusList","presentn_ym":"202605","group_code":"K1000050","status":"OK","result_code":"00","error_kind":null,"error_message":null,"attempts":0,"pages":2,"total_count":151,"rows":151,"expected_rows":151,"called_at":"2026-12-08T17:00:00+09:00","from_cache":true}
```

집단 목록을 먼저 요청해 소속회사 수집 단위를 확정한다. 호출 상한에 도달하면 현재 단위와 이미 파악된 미처리 단위를 `SKIPPED`로 기록하고 코드 2로 종료한다. API 오류 또는 페이지 총건수 변경은 해당 단위를 `FAILED`로 기록하며 다른 단위는 계속 처리한다. 실패한 단위의 부분 응답은 산출물에서 제외한다.

## 5. T-64 호출 예산

지정년월 6개, 집단 약 100개, 기본 1,000행 페이지에서 집단별 소속회사 1페이지를 가정하면 정상 요청은 약 610~650회다. 캐시를 제외하지 않고 요청당 최대 두 번(네트워크 오류 재시도 포함)으로 잡으면 1,300회다. T-64에서 재시도 및 추가 페이지 예산을 확정한 뒤 `--max-calls`를 현재 KST 일일 누계 + 추가 허용 횟수로 지정한다. 실행 로그의 페이지별 `attempts` 합과 사용량 증가분을 대조할 수 있다.

## 6. 검증 명령

FTC 집중 테스트와 기존 클라이언트 회귀는 `pytest -q tests/ingest/test_ftc_groups.py tests/ingest/test_ftc_client.py tests/ingest/test_ftc_client_qa.py -p no:cacheprovider`로 실행한다. 전체 회귀는 `pytest -q -m "not neo4j and not live" -p no:cacheprovider`를 사용한다.

FTC 집중 38건 통과(T-63 15건, 기존 클라이언트 23건). 공유 작업 트리의 비DB 회귀는 951 passed, 11 skipped(실API e2e), 274 deselected, 실패 0이었다. 마지막 XML 픽스처 변경은 FTC 집중 테스트에서 재검증했다.

## 7. 호출 및 원본 확인

원본 FTC usage 파일 MD5는 착수·재생 후 모두 `246d4b1c778e6c211e687cab44b0ddbb`다. 원본 캐시 21개 파일 수가 유지됐다. 재생 수치는 `data/work/t63/replay.json`에 있다.

## 8. 인증 정보 확인

요청 위치는 페이지·행 수·년월·집단코드만 정렬해 기록한다. 오류 메시지는 기존 클라이언트에서 마스킹된 값을 쓰고, 드라이런은 API 클라이언트를 만들지 않는다.

