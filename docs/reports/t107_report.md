# T-107 programmer 보고 — 적재 범위 표기 정정 (2026-12-26)

캔버스 `docs/specs/T-107.md` R1~R4를 2장 전문대로 반영했다. 상태는 `review`이며 QA(qa-tester)를 요청한다.

## 변경 파일
- `web/src/App.tsx`(R1), `web/src/App.test.tsx`(R4), `README.md` 알려진 한계 1·2번(R2)
- `src/kgraph/api/main.py` `AsOfQuery` 설명(R3), `tests/api/test_api_c1.py`(R4)
- `web/openapi.json`, `web/src/api/schema.d.ts`(`gen:api` 결과, 손 편집 없음)

## 명령과 결과
착수 검수: `md5sum`으로 3장 8개 파일 일치. `gen:api` 1회(14:56:46 시작, 종료 코드 0) 뒤 아래 셋을 동시에 실행했다(14:56:53~14:57:09).

| 명령 | 결과 |
|---|---|
| `.venv/Scripts/python -m pytest -q tests/api -m "not neo4j and not live" -p no:cacheprovider` | 54 passed, 4 deselected, 종료 코드 0 |
| `npm --prefix web test` | 2 files, 17 passed, 종료 코드 0 |
| `npm --prefix web run build` | 종료 코드 0(500 kB 초과 청크 경고 있음) |

## 생성 파일
| 파일 | numstat | md5 |
|---|---|---|
| `web/openapi.json` | 6/6 | `d07a79a6a561aaeefccdcba084d3ce51` |
| `web/src/api/schema.d.ts` | 3/3 | `c202e2fd27a1262fec2608f49be0b529` |

바뀐 줄은 모두 `as_of` 설명 줄이다.

## 그 밖의 md5 (변경 후)
- `src/kgraph/api/main.py` `b735e4ac2eb8255a3f131402809e3a3a`
- `tests/api/test_api_c1.py` `88ba290634d49ccd29945b83789a5939`
- `web/src/App.tsx` `53e27e96b315cfaa1b08d50693562462`
- `web/src/App.test.tsx` `aa5574a23dddb265b77b6bb54cb733ab`
- `README.md` `ebf929064420e7c1c22d9868f43cb934`

## 돌리지 않은 것
비DB 전체, e2e, 화면 확인(10.2, QA 담당). 8010·7687·7688 사용 0.

## review 요청
qa-tester가 캔버스 10.2 기준으로 판정해 주기 바란다.
