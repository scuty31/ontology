# kgraph

DART 공시 기반 기업 관계 지식 그래프. 기획·설계 문서는 `docs/`, 온톨로지는 `ontology/`에 있다.

> 이 README는 개발 환경 준비만 다룬다(T-01). 실행·API 기동 안내는 T-28에서 보강한다.

## 개발 환경 준비 (Windows, Git Bash 또는 PowerShell)

모든 명령은 **프로젝트 루트**에서 실행한다.

1. Python 3.11 가상환경 만들기 (이미 `.venv`가 있으면 생략)
   ```
   py -3.11 -m venv .venv
   ```
2. 프로젝트 editable 설치 + dev 의존성(pytest) + UTF-8 출력 설정
   ```
   .venv/Scripts/python scripts/bootstrap.py
   ```
   - `pip install -e . --group dev`를 실행하고(pip 25.1 이상 필요),
   - `.venv` site-packages에 `kgraph_utf8.pth`를 써서 이 `.venv`의 python이 항상 UTF-8로 출력하게 한다
     (Windows에서 파이프·리다이렉트 출력의 한글이 cp949로 깨지는 문제 해결).
3. 비밀값: `.env.example`을 참고해 `.env`를 직접 만든다. `.env`는 git에서 제외되며 에이전트는 열지 않는다.

## 자주 쓰는 명령

| 목적 | 명령 |
|---|---|
| 전체 단위 테스트 (live 제외) | `.venv/Scripts/python -m pytest` |
| 실제 DART API 호출 테스트만 | `.venv/Scripts/python -m pytest -m live` |
| 온톨로지 검증 | `.venv/Scripts/python ontology/tools/validate.py` |
| 평가 도구 (F-28 구현 후) | `.venv/Scripts/python -m eval.cq_golden.run --milestone M1` |

- 테스트 마커: `neo4j`(테스트용 Neo4j 필요, 미기동 시 skip), `live`(실제 DART 호출, 기본 제외).
- 수집된 테스트가 0건이면 pytest 종료 코드 5 대신 0으로 끝난다(`tests/conftest.py`).

### 한글이 깨질 때

`scripts/bootstrap.py`의 UTF-8 훅을 설치하지 않았거나 다른 python을 쓰는 경우, 래퍼로 실행한다.

- Git Bash: `scripts/py -m pytest` (내부에서 `PYTHONUTF8=1 PYTHONIOENCODING=utf-8` 설정)
- cmd/PowerShell: `scripts\py.cmd -m pytest`
- 또는 직접: `PYTHONUTF8=1 PYTHONIOENCODING=utf-8 .venv/Scripts/python ...` (Git Bash)

PowerShell에서 python 출력을 `Select-Object` 등 cmdlet으로 **파이프**하면 PowerShell이 cp949로 해석해 깨진다(python 쪽 문제 아님). 그때는 먼저 실행:
`[Console]::OutputEncoding = [Text.UTF8Encoding]::new()`

파일 입출력 코드는 훅과 무관하게 항상 `encoding="utf-8"`을 명시한다.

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
