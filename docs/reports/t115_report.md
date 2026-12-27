# T-115 FY2022 사업보고서 원문 수집 보고 (2026-12-27, programmer)

## 결과
- 원문 447건(유니버스 446 + 위니아 1)을 모두 OK로 처리했다. 새로 저장한 JSON 445건, 기존 파일을 그대로 둔 것 2건(`20230320000720`, `20230831001617`).
- DART 호출 446회(목록 1, 원문 445). 상한 470. 재시도·오류 0(로그의 호출마다 시도 1회, 콘솔에 WARNING·ERROR 0).
- 수집 시간 15:40:11~15:48:35 KST.

## 완료 조건
| 항목 | 결과 |
|---|---|
| P1 | 통과. `--dry-run` 호출 0, 선택 446, 받을 원문 444, sha16 `acd7d72458377206` |
| P2 | 통과. `tests/ingest/test_event_docs.py` 22 passed |
| P3 | 통과. 551 passed, 1 deselected, 1 xfailed(기존 T-56 항목), 실패 0 |
| P4 | 통과. 1,368행. 유니버스 OK 1,305·NOT_FOUND 60·FAILED 0·SKIPPED 0. 위니아 3행 OK |
| P5 | 통과. OK 1,308행 중 `rcept_dt > cutoff` 0, JSON 없음 0 |
| P6 | 통과. 대목차 MATCH 447, MISMATCH 0, 폴백 0 |
| P7 | 통과. 로그 호출 합 446 = `dart_usage.json` 증가분(0 → 446) |
| P8 | 통과. 기존 1,359개 문서의 크기·수정 시각 변화 0, `documents_m2.*` 4개 md5 동일 |
| P9 | 통과. 점검 파일 5,005개에서 키 값 0건, `crtfc_key=` 포함 0건(`.py`·`.md`는 주소 문자열 검사에서 제외) |

## 상태별 수
| 구분 | OK | NOT_FOUND | FAILED | SKIPPED |
|---|---:|---:|---:|---:|
| 유니버스 selection | 1,305 | 60 | 0 | 0 |
| 위니아 selection | 3 | 0 | 0 | 0 |
| 문서(매니페스트) | 447 | 0 | 0 | 0 |

- 위니아: 세 사건 모두 `20230413002259`(`rcept_dt` 2023-04-13).
- 문서의 stratum: group 353, construction 64, battery 29, backtest 1. 정정본 83건.
- 판이 갈리는 회사: 위니아 시점과 태영 시점 4곳(범양건영, SK네트웍스, 에코앤드림, 더블유씨피), 태영 시점과 삼부 시점 7곳(에스엠국일, 동원개발, 삼부토건, 현대자동차, 상지건설, 카카오, 엄지하우스). 캔버스 2.2의 수·회사와 같다.
- MISMATCH 목록: 없음. 폴백 목록: 없음.

## 확인하지 못한 것·한계
- 문서 내용의 정확성은 대목차 대조까지만 확인했다. 원문 ZIP과 JSON의 표본 대조는 QA 몫(Q3)이다.
- P9의 원문 ZIP은 압축을 풀지 않고 바이트를 검사했다.
- 매니페스트의 `list_pages`(1)와 `list_from_cache`(유니버스 true, 위니아 false)는 실측하지 않고 고정해 적었다(캔버스 2.2: 유니버스 목록은 모두 1쪽, 위니아 목록 호출 1회).
- 추출 확인용 20문서의 내용은 열지 않았다.

## 재현
```
.venv/Scripts/python -m kgraph.ingest.dart.event_docs --dry-run
.venv/Scripts/python -m pytest -q tests/ingest/test_event_docs.py -p no:cacheprovider
.venv/Scripts/python -m pytest -q tests/ingest -m "not neo4j and not live" -p no:cacheprovider
.venv/Scripts/python data/work/t115/verify.py
```
수집 뒤 `--dry-run`은 받을 원문 0, 예상 호출 0, 누계 446을 낸다. 실제 실행 명령은 `.venv/Scripts/python -m kgraph.ingest.dart.event_docs`이며 QA는 실행하지 않는다.
