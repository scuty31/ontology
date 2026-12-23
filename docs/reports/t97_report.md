# T-97 구현 보고서 (2026-12-23)

## 1. 변경 요약

- R1~R5: `LlmExtractor`에 선택적 `filings`와 `request_context`를 추가했다. 켬(`ctx1`)이면 매니페스트의 보고 회사·보고서·월말 결산일과 청크의 섹션을 사용자 메시지 앞에 붙인다. 끔의 기존 메시지 및 토큰 추정은 유지된다. 누락·잘못된 결산 기간은 클라이언트 호출 전 검사하며 CLI는 접수번호 수를 표시한다.
- R6~R7: 캐시 및 Batch 메타데이터에 `request_context`를 기록하며 필드 없는 기존 파일은 끔으로 해석한다. 설정 불일치 캐시를 무시하고 Batch 수거를 거부한다. 캐시 경로는 유지한다.
- R8~R9: 추출 CLI에 `--request-context`, `--manifest` 추가. 매니페스트 함수는 `run.py`로 옮겼고 `pipeline.py`는 해당 함수 import와 플래그 전달 범위에서 수정했다. Batch 수거는 새 요청을 조립할 청크가 없으므로 켬 여부만 빈 매핑으로 표현하고 기존 메타데이터와 대조한다.
- R10: 데이터 출처는 `FilingMeta`, `Chunk`다. `git grep -n "eval" -- src/kgraph/extract/` 결과는 기존 pipeline docstring 1줄이며 새 eval import 0.
- R11: 아래 실측은 읽기 전용 원문·매니페스트와 접수번호 목록만 사용했다. Anthropic, DART, Neo4j 호출 0. 실제 원장·캐시의 내용 열람 및 쓰기 0. 임시 원장 경로만 사용했다.

## 2. 실제 청크 머리말 예시

```text
보고 회사: BGF에코머티리얼즈
보고서: 사업보고서 (2023.12)
결산일: 2023-12-31
섹션: II.3 3. 원재료 및 생산설비
chunk_id: 20240313001258_II.3_000_5e1ac898

```

빈 줄 뒤에 원래 청크 본문이 이어진다. 새 머리말 길이는 첫 네 줄의 마지막 개행까지이며 기존 chunk_id 줄은 증가분에서 제외한다.

## 3. R11 머리말 길이 측정 및 dry-run

| 항목 | 결과 |
|---|---:|
| 문서 | 50 |
| OK 매니페스트 일치 문서 | 50 |
| 청크 | 405 |
| 머리말 최소 / 평균 / 최대 (자) | 68 / 76.4617 / 89 |
| 전체 머리말 합계 (자) | 30,967 |
| 계수 1.5 단순 곱 | 46,450.5 |
| 계수 1.5 청크별 ceil 차이 합 | 46,450 |
| 실측식 0.891 기준 예상 입력 토큰 증가 | 27,591.597 |
| 예상 Batch 입력비 증가(실측식) | $0.00137958 |

PM 사전 추정 머리말 80~140자보다 실제 범위 하단이 작다. 원래 `chunk_id` 줄이 이미 존재하므로 측정에는 새 4줄만 포함했다. 사전 추정 범위의 2배를 넘는 값은 없다.

| dry-run | 청크 | 입력 토큰 | 출력 상한 | 실패 | Batch 상단 USD |
|---|---:|---:|---:|---:|---:|
| 끔 | 405 | 5,263,963 | 1,687,552 | 0 | 0.68508615 |
| 켬 | 405 | 5,310,413 | 1,687,552 | 0 | 0.68740865 |
| 차이 | 0 | 46,450 | 0 | 0 | 0.00232250 |

끔 기준값과 정확히 일치. 켬 증가분과 R11 청크별 ceil 차이 합 일치. 임시 원장 파일 미생성 확인(`Test-Path` False).

재현 명령(PowerShell):

```powershell
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ('t97-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
$ledger = Join-Path $tmp 'ledger.jsonl'
.venv/Scripts/python.exe -m kgraph.extract.run --rcept-list data/work/t79/gold_rcept_list.txt --model claude-haiku-5-5 --prompt-version v2 --dry-run --ledger $ledger
.venv/Scripts/python.exe -m kgraph.extract.run --rcept-list data/work/t79/gold_rcept_list.txt --model claude-haiku-5-5 --prompt-version v2 --dry-run --ledger $ledger --request-context
Test-Path -LiteralPath $ledger
```

실측 스크립트(표준 입력, 저장소에 별도 파일 없음):

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from statistics import mean
from kgraph.common.config import Settings
from kgraph.extract.budget import Ledger
from kgraph.extract.llm import LlmExtractor
from kgraph.extract.run import load_chunks, load_filings

chunks, docs = load_chunks(Path('data/work/t79/gold_rcept_list.txt'), Path('data/normalized/docs'))
filings = load_filings(Path('data/normalized/manifests/documents_m2.manifest.jsonl'), {c.rcept_no for c in chunks})
with TemporaryDirectory(prefix='t97-measure-') as tmp:
    params = dict(settings=Settings(_env_file=None), model='claude-haiku-5-5', prompt_version='v2',
                  ledger=Ledger(Path(tmp)/'ledger.jsonl'), cache_root=Path(tmp)/'cache', client=object())
    off = LlmExtractor(**params)
    on = LlmExtractor(**params, filings=filings)
    lengths = [len(on.context_header(c)) for c in chunks]
    increase = sum(on.estimate(c)[0]-off.estimate(c)[0] for c in chunks)
    print(docs, len(chunks), len(filings), min(lengths), mean(lengths), max(lengths), sum(lengths), increase, sum(lengths)*0.891)
    print(on.context_header(chunks[0]) + 'chunk_id: ' + chunks[0].chunk_id)
```

## 4. 검수 및 테스트

착수 전 해시 일치: manifest `a1aaaa0b`, M2 목록 `9b5b64cd`, T-79 목록 `6b2a2d72`. 청크 규칙 기본값 v2. D-360으로 테스트 충돌 관련 질의 해소. 기존 테스트 소스는 Codex가 변경하지 않았다. 시작 시 Claude의 동시 작업 변경(`docs/04_ontology_spec.md`, `docs/specs/T-98.md`, `tests/extract/test_llm_qa.py`, `tests/extract/test_pipeline.py` 등)을 확인했으며 유지했다.

테스트 명령:

```powershell
.venv/Scripts/python.exe -m pytest -q tests/extract -p no:cacheprovider --deselect tests/extract/test_pipeline.py::test_same_input_gives_identical_bytes --deselect tests/extract/test_llm_qa.py::test_no_default_artifacts_created
.venv/Scripts/python.exe -m pytest -q -m 'not neo4j and not live' -p no:cacheprovider --deselect tests/extract/test_pipeline.py::test_same_input_gives_identical_bytes --deselect tests/extract/test_llm_qa.py::test_no_default_artifacts_created
```

테스트 결과: 새 테스트 단독 12 passed (173.56초), 추출 테스트 350 passed / 2 deselected (208.43초). 비DB 전체 1815 passed / 11 skipped / 332 deselected(마커 제외 330 + 지정 2) / 1 xfailed / 1 warning (394.31초), 실패 0. API socketpair 재시도 0회. 기존 xfail은 T-56 괄호 음수 변환, warning은 pytest XSD namespace 사용자 경고다.
