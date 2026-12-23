# T-79 보고서

상태: 단계 0만 review(2026-12-22, 17일차). 유료 호출·비용 승인 이후 단계(1~8장)는 아직 시작하지 않았다.

## 단계 0 — 모델 설정 채우기(유료 호출 없음)

### 변경
- `config/llm_pricing.yaml`: Haiku 5.5 항목의 `model_id: claude-haiku-5-5`, `max_output_tokens: 128000`, `context_tokens: 1000000`, `source`(공식 참조 한 줄), `checked_at: "2026-12-22"`. Sonnet·Opus와 단가·`price_tier_max_input_tokens`·`batch_discount`는 그대로.
- `tests/extract/test_llm.py::test_t9_unconfigured_model_rejected`: 첫 단언을 "Haiku 5.5는 세 값이 채워져 있고 나머지(Sonnet·Opus)는 null"로 교체. 미설정 모델 거부(`pytest.raises`) 단언은 그대로.
- `data/work/t79/gold_rcept_list.txt`: `eval/extraction_gold/index.jsonl` 50문서 접수번호(오름차순).
- 캔버스 11장 기입, `docs/tasks.md` T-79 상태 표기.

### dry-run 대조(호출 0, 원장·`data/raw/llm` 미생성)
사전 확인: `run.py`의 dry-run은 `get_settings(env_file=None)`을 쓰고 `LlmExtractor.estimate`는 로컬 계산(`pricing.estimate_input`)뿐이다. `client`는 지연 생성이며 dry-run 경로에서 접근하지 않는다.

명령: `.venv/Scripts/python.exe -m kgraph.extract.run --rcept-list data/work/t79/gold_rcept_list.txt --model claude-haiku-5-5 --prompt-version v2 --dry-run`

| 항목 | D-354 pm 값 | 이번 실행 |
|---|---|---|
| 문서 / 청크 | 50 / 405 | 50 / 405 |
| 입력 추정 토큰 | 5,263,963 | 5,263,963 |
| 출력 상한 토큰 | 1,687,552 | 1,687,552 |
| 실패 | 0 | 0 |
| 동기 상단·중앙 | $1.37·$0.95 | $1.3701723·$0.9482843 |
| Batch 상단·중앙 | $0.69·$0.47 | $0.68508615·$0.47414215 |

차이 없음. pm은 임시 가격 파일에 자리표시 `model_id`만 넣어 같은 코드로 돌렸고, 이번에는 실제 값이다. 추정이 글자 수 × 1.5와 설정의 출력 한도(4096·8192, `max_output_tokens` 128000보다 작음)에만 의존하므로 같을 수밖에 없다. 토크나이저 차이(R15)는 유료 실행 뒤 원장으로 비교한다.

### 테스트
- `.venv/Scripts/python.exe -m pytest -q tests/extract tests/eval -m "not neo4j and not live" -p no:cacheprovider` → **554 passed, 2 deselected, 실패 0**(27초).
- 비DB 전체는 돌리지 않았다. 캔버스 2.4는 단계 0 확인을 `tests/extract tests/eval`로 정했고, 비DB 전체는 10장의 최종 완료 조건이다. 최종 review 때 실행한다.

### 한계·요청
- 인터페이스·스키마 변경 요청 없음. `src/` 수정 없음. 커밋 없음.
- 공식 가격 페이지 확인은 첫 유료 호출 전에 사용자가 한다(캔버스 0장 3).

## 기준 실행

- 11장 기준 실행 칸 기입, 사용 알림 열기, dry-run 재확인(405청크·입력 5,263,963 동일) 완료.
- Batch 제출(`--mode batch --budget-usd 10`): **종료 코드 1, `BATCH_SUBMISSION_ERROR`**, 호출 1, 비용 $0, 원장 미생성. 4xx가 아닌 오류라서 예약 파일 `data/raw/llm/batches/pending-d88d07e198eb4a95bc5fe96c7667c350.json`이 남았다. 실행기 규칙상 요청이 서버에 닿았을 수 있어 재제출하지 않았다. 오류 종류(네트워크·5xx 등)는 실행기가 출력하지 않아 알 수 없다. 멈추고 pm 판단을 기다린다.

### 재개 시도(D-357 후)
- 서버 배치 목록 조회: 0개(이번 실행의 배치 없음). API 목록 조회 자체는 성공.
- 네트워크 시험: api.anthropic.com TCP 연결 성공, **socketpair 200회 중 200회 실패**(`OSError 10014`, WinError 10014 재발). 규칙상 제출하지 않고 멈춤. 환경 실패 2회째로 센다.
- 예약 파일 `pending-d88d07e1….json`은 제출을 하지 않았으므로 옮기지 않고 그대로 둠. 지출 누계 $0.

### 18일차 재개(2026-12-23) — 기준 실행 완료, v3 전 멈춤점
- 사전: 오케스트레이터 네트워크 시험 3회 통과. 서버 배치 목록 0개 확인 → 예약 파일을 `data/work/t79/void/`로 이동 → socketpair 200회 실패 0 → dry-run 405청크·입력 5,263,963(동일).
- Batch 제출: 종료 코드 0, `batch_id` **msgbatch_012v4zU8P8WwMA5TvoubTDKJ**, submitted 405. 첫 수거는 종료 코드 0이지만 `ended` 아님(처리 중, 원장 0). 약 8분 뒤 재수거: `ended`, succeeded 405·errored 0·expired 0, 종료 코드 0. (수거 첫 시도에서 `--rcept-list`를 같이 줘 argparse 오류 종료 코드 2가 한 번 났다. 실행기 정지가 아니라 명령 오타이며 호출·비용 없음.)
- 실패 청크 동기 재시도: Batch 실패 5청크(TRUNCATED 4·SCHEMA_ERROR 1). SCHEMA_ERROR 청크는 R16에 따라 다시 보내지 않으려고 그 청크의 문서(20250318000687)를 목록에서 뺀 3문서(`data/work/t79/retry_docs.txt`)만 동기 실행(`--budget-usd 9.82`): 종료 코드 0, 호출 5(TRUNCATED 3청크 +큰 max_tokens 재시도 2회째 포함), 4청크 중 3개 성공, 1개(`20260318001574_XI.2_000_9f47273c`) 재시도 뒤에도 TRUNCATED.
- **최종 상태 405청크 중 OK 403·FAILED 2**(TRUNCATED 1, SCHEMA_ERROR 1).

### 멈춤점 보고 (a)~(e)
- **(a) R15**: 원장 실측 입력 Batch 3,024,908 + 동기 68,799 = 3,093,707 / dry-run 추정 5,263,963 = **0.588**(Batch만 0.575). 1.3 초과 아님(추정이 오히려 크게 높음). 출력 실측 109,887+13,435=123,322 / 상한 1,687,552 = 7.3%(중앙 가정 843,776의 14.6%).
- **(b) R16 SCHEMA_ERROR**: 1건, 청크 `20250318000687_III.3_000_266459a2`(4청크 상한 이하, 재전송 안 함). 거절(refusal)과 구분 불가.
- **(c) 실패 사유별**: Batch 직후 TRUNCATED 4·SCHEMA_ERROR 1. 동기 재시도 뒤 TRUNCATED 1(`20260318001574_XI.2_000_9f47273c`)·SCHEMA_ERROR 1. 12,000자 초과 청크 실패 수는 최종 평가 때 집계. 제출 청크 대비 스키마 실패율 1/405 = 0.25%, 잘림 1/405 = 0.25%(이는 v2 기준 1회 값이며 최종 프롬프트 값은 아님).
- **(d) 원장 재계산**: BATCH_RESULT 405행(입력 3,024,908·출력 109,887) → (입력×$0.10+출력×$0.50)/1e6×0.5 = **$0.17871715**; 동기 CALL 5행(입력 68,799·출력 13,435) → **$0.0135974**. 합계 **$0.19231455** = 원장 `usd` 합 = 실행기 `cumulative_usd`(일치). 승인 $10 대비 1.9%. 콘솔 사용액 대조(사후 검증 2단계)는 사용자 몫.
- **(e) 개발용 30문서 1차 점수**(`eval/reports/extraction_eval_t79_v2_dev.{json,md}`·`extraction_errors_t79_v2_dev.csv`, 개발용 문서만; 확인용 20문서 평가·오류는 열지 않음, R5). 개발용 218청크, 정답 820행(GUARANTEES 283·CREDIT_ENHANCEMENT 114·SUPPLIES_TO 423):

| 유형 | 예측 | TP | P | R |
|---|---:|---:|---|---|
| GUARANTEES(SC-07) | 0 | 0 | 해당 없음(예측 0) | 0.0000 (0/283) |
| SUPPLIES_TO(SC-08) | 6 | 0 | 0.0000 | 0.0000 (0/423) |
| CREDIT_ENHANCEMENT(참고) | 0 | 0 | 해당 없음 | 0.0000 (0/114) |

  SC-09: 6건 검사, PASS 6·FAIL 0·UNVERIFIABLE 0(예측이 6건뿐이라 의미가 작다). 원인 진단(개발용 문서만): 모델이 청크 218개 중 75개에서 후보 136건(SUPPLIES_TO 52·GUARANTEES 49·CREDIT_ENHANCEMENT 35)을 냈으나 후처리에서 **LOW_CONFIDENCE 98**(`min_confidence` 0.6 미만; 모델 신뢰도는 0.6 41·0.8 19·0.5 18·0.3 18 등으로 낮게 분포), UNKNOWN_UNIT 22, SELF_RELATION 5, NO_EVIDENCE_MATCH 4, SCHEMA_ERROR 1이 폐기돼 6건만 남았다. 후보 자체도 정답 820행의 약 17%에 그친다(추출 누락 + 신뢰도 정책 두 요인). 정책·정답 기준은 바꾸지 않았다. **v3 만들지 않음, pm 판단 필요**(SC-07·08은 개발용 기준 미달이 확실하나 R7 최종 판정은 50문서 최종 프롬프트에서).

### 2.2 평가 함정 4개 확인(개발용 30문서 평가 기준)
1. 예측 수: 전체 6, SC-07(GUARANTEES) 0·SC-08(SUPPLIES_TO) 6, SC-09 검사 근거 6(0 아님이라 "판정 불가"는 아님. 단 예측이 극소수임).
2. 정답 수: 정답셋 전체 50문서 1,631행(SUPPLIES_TO 670·GUARANTEES 586·CREDIT_ENHANCEMENT 375)이 검수 결과와 같음, `--allow-draft` 미사용.
3. 비율 필드 `sales_ratio` 건: 일치율 표가 TP 0이라 해당 없음.
4. `GOLD_DROPPED` 0(개발용 평가 JSON `gold_dropped` 빈 목록).
- 참고: 평가기는 개발용 30문서 정답만 넣으면 SC-07·08을 "판정 불가: 정답셋 30건"으로 표기한다(50문서 기준 판정이라서). 위 P/R은 유형별 수치에서 직접 옮겼다.

### R2 후처리 실행기
`src/kgraph/extract/pipeline.py`(`python -m kgraph.extract.pipeline --rcept-list … --model … --prompt-version … --out-dir … --tag …`)를 새로 만들었다. 캐시만 읽고 호출 없음. 캐시에 없는 청크는 `NOT_CACHED`로 `EXTRACTION_FAILED` 폐기. 테스트 `tests/extract/test_pipeline.py` 2개 통과(같은 입력 2회 바이트 동일, 캐시 없음 처리). 출력: `data/work/t79/out_dev/`(개발용), `data/work/t79/out_all/`(50문서, 평가 안 함). 개발용·확인용 목록 `data/work/t79/{dev,confirm}_rcept_list.txt`, 개발용 정답 복사본 `data/work/t79/gold_dev/`.

### 테스트(기준 실행 뒤 회귀 수정, D-360·D-362)
기준 실행 뒤 생긴 회귀 2건을 D-360으로 수정했다(테스트만, 실행기·`src` 변경 없음). 1차 구현의 `test_no_default_artifacts_created`가 공허해(함수 안에서 읽은 값을 바로 비교) D-362로 다시 고쳤다.
- `test_pipeline.py::test_same_input_gives_identical_bytes`: 임시 모의 캐시(`tmp_path`)를 `cache_root`로 쓴다. 첫 청크에 관계 1건(GUARANTEES, 상장사 이름 두 개 해소, confidence 0.9, 증거문은 그 청크 원문 부분 문자열, 정답셋 쌍·문장 미사용 — 회사명 `삼성전자㈜`는 정답셋 다른 문서·다른 쌍에 있음, pm D-363 정정)을 넣고 `relations/llm_t.jsonl` 1행 이상과 2회 바이트 동일을 단언한다.
- `test_llm_qa.py::test_no_default_artifacts_created`: 모듈 수집 시점에 기본 원장·캐시 경로의 상태(없음 None, 있으면 mtime_ns·크기)를 상수로 저장하고, 테스트가 현재 상태와 비교한다. 검사 범위는 "수집 시점 이후 이 세션에서 이 테스트보다 앞서 돈 테스트"가 기본 경로를 만들거나 바꾼 경우다(이 테스트 뒤에 도는 테스트는 보지 못한다). 도우미 검출 자가 시험 `test_artifact_state_detects_creation_and_change`(`tmp_path`만) 추가. 도우미를 `None` 고정으로 바꾸면 자가 시험이 실패하는 것을 확인했다. 실제 원장·캐시는 stat 외 읽기 없음.
- 결과: 두 파일 15 passed. 비DB 전체(deselect 없음, 재수정 뒤 다시 측정, 작업 트리에 다른 작업 미커밋 변경이 섞여 있음) **1833 passed, 11 skipped, 1 xfailed, 실패 0**. 이전 1,805 passed는 T-97 미커밋 src가 섞인 작업 트리 값이라 폐기한다.
