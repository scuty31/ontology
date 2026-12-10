# T-87 README 재해소 명령 검증 — 2026-12-10 KST

## 1. 변경 내용

README의 ‘처음부터 수집·적재’ 표 4단계에서 `--in data/normalized/raw_relations`로 폴더를 지정하던 부분을 연도별 파일 5개로 바꿨다. 순서는 D-271의 **2022 → 2025 → 2021 → 2023 → 2024**다. 해소기는 같은 ID에서 처음 만난 엔터티의 표시 이름을 유지하므로 입력 순서가 산출물에 영향을 준다. 기존 보고서 두 개에 T-54 보고서를 추가했다. README diff는 1줄 삭제·1줄 추가다. [README](../../README.md) · [T-54 보고서](t54_report.md)

## 2. 실행 과정

T-54 커밋 `fd9a008`의 README와 입력 버전을 확인했다. FY2025 원본은 56,145행(MD5 `6b21f45c…`), 마스터는 `1ed68c03…`, 별칭은 `16b21d8c…`, 해소기는 0.2.3이다. 실행 전 승격본 12개가 T-54 스테이징 목록과 일치하는지 확인했다.

아래 명령은 README와 입력 순서가 같고 출력만 작업 폴더로 지정했다. 작업 폴더의 존재하지 않는 환경 파일 경로를 사용해 프로젝트 환경 파일을 읽지 않게 했다. 데이터와 설정은 로컬 기본 경로를 사용했다.

```powershell
.venv/Scripts/python.exe -m kgraph.resolve --in data/normalized/raw_relations/ownership_2022.jsonl --in data/normalized/raw_relations/ownership_2025.jsonl --in data/normalized/raw_relations/ownership_2021.jsonl --in data/normalized/raw_relations/ownership_2023.jsonl --in data/normalized/raw_relations/ownership_2024.jsonl --out data/work/t87/normalized
```

20:15:55~20:18:02 KST, 126.16초, 종료 코드 0. 관계 260,691건, 해소 산출 엔터티 62,249건, 보고 행 102,621건을 생성했다. Neo4j·8010·외부 API 사용은 0회다.

## 3. 파일 대조

전체 MD5로 세 시점의 값(실행 전 승격본, 실행 후 승격본, 재현본)을 대조했다. 표는 앞 8자리만 표시한다.

| 파일 | 승격본 | 재현본 | 결과 |
|---|---|---|---|
| relations/ownership_2021.jsonl | `4eef16d2…` | `4eef16d2…` | 일치 |
| relations/ownership_2022.jsonl | `6ab2a3f3…` | `6ab2a3f3…` | 일치 |
| relations/ownership_2023.jsonl | `676e00d6…` | `676e00d6…` | 일치 |
| relations/ownership_2024.jsonl | `1a6f167f…` | `1a6f167f…` | 일치 |
| relations/ownership_2025.jsonl | `f0cc9be6…` | `f0cc9be6…` | 일치 |
| evidence/ownership_2021.jsonl | `ac3e8b2b…` | `ac3e8b2b…` | 일치 |
| evidence/ownership_2022.jsonl | `84d4550f…` | `84d4550f…` | 일치 |
| evidence/ownership_2023.jsonl | `6d84de06…` | `6d84de06…` | 일치 |
| evidence/ownership_2024.jsonl | `b56e4c08…` | `b56e4c08…` | 일치 |
| evidence/ownership_2025.jsonl | `65013826…` | `65013826…` | 일치 |
| entities/unresolved.jsonl | `93a4d948…` | `93a4d948…` | 일치 |
| entities/dart_directory.jsonl | `cf1d740e…` | `cf1d740e…` | 일치 |

`resolve_*` 진단 리포트는 생성 시각 등 실행별 메타데이터가 들어가는 출력으로 R2 비교 범위에서 제외했다. 승격본 12개는 모두 실행 전후 MD5가 같았다.

## 4. 검증 결과와 인계

- 비DB 전체 회귀 1,368 passed·11 skipped·307 deselected·실패 0. 8010 실데이터 API 의존 테스트를 건너뛰었다.
- README 수정 후 설정 검증 56 passed·실패 0. `git diff --check` 통과.
- README 변경 1줄과 재현본 12개 대조를 리뷰로 제출했다. [리뷰 제출](../claude_gpt/2026-12-11_T-87_gpt.md)
