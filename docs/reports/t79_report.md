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
