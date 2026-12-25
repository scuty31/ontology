# T-105 보고서 — 단계 1 (R1~R11)

작성 2026-12-25, programmer(Claude sonnet). 단계 2(R12) 실행 완료(5장). 단계 1·2 모두 끝나 `review` 요청(tasks.md는 pm이 변경).

## 1 착수 환경
- 캔버스 11장 기입 완료(질문 없음). HEAD e436d58. 3장 md5 7개(main.py·openapi.json·schema.d.ts·App.tsx·App.test.tsx·client.ts·style.css) 전부 일치.
- 소유 파일 미커밋 변경 없음(`git status --porcelain -- src/kgraph/api tests/api web/src web/openapi.json` 출력 없음). 열린 7688 알림 없음.
- 오케스트레이터 네트워크 시험 2026-12-25 14:06: socketpair 200회 실패 0, 7687·7688 TCP 20/20. 소켓 오류는 이번 실행 중 한 번도 없었음.
- node v26.6.0, npm 11.18.0, openapi-typescript 7.10.1.

## 2 R1~R12 대응
| R | 구현 | 상태 |
|---|---|---|
| R1·R2·R3 | `src/kgraph/api/main.py` `financials` 라우트(`years` 반복·1990~2100·최대 10, `as_of` `iso_date`, 재무 전용 설명 `FINANCIALS_DESCRIPTION`·`FinYears`·`FinAsOfQuery`) | 완료 |
| R4 | `npm run gen:api` 1회 | 완료(4장) |
| R5 | `client.ts` `FinancialFact` 타입·`financials(id, years, date)` | 완료 |
| R6·R7 | `web/src/financial/FinancialTable.tsx`(새), `App.tsx` 재무 칸, `style.css` 3줄 | 완료 |
| R8 | `App.test.tsx` "준비 중" 단언 교체 + 새 describe 6개 | 완료 |
| R9 | `tests/api/test_api_financials.py` | 완료 |
| R10 | 같은 파일 `test_fixture_financials_api`(neo4j, 7688) | 통과 |
| R11 | `tests/api/test_api.py` `models`에 1줄 추가 | 완료 |
| R12 | 5장 | 완료(UI 손 확인 일부 남음) |

## 3 테스트
| 명령 | 결과 |
|---|---|
| `pytest -q tests/api -m "not neo4j and not live"` | 42 passed, 4 deselected. `SOCKETPAIR_RETRIES` 0회·최대 연속 0회 |
| `pytest -q tests/api/test_api_financials.py -m neo4j` (7688) | 1 passed (17.76s) |
| `pytest -q -m "not neo4j and not live"` 전체 | **1844 passed**, 20 skipped, 1 xfailed, 실패 0 (기준 1833 + 새 API 테스트 11) |
| `web/ npm test` | 2 파일 17 passed (App.test 기존 5 중 1 교체 + 새 6, 나머지 불변) |
| `web/ npm run build` | 성공(tsc + vite build). `npm ci`는 node_modules를 지우므로 실행하지 않음(의존성 변경 없음) |

새 API 테스트 11개: 정상 인자 전달·기본 None·빈 목록 200·404(미호출)·422 5종(abc·1800·2101·11개·as_of 형식)·10개 허용·OpenAPI(스키마·404/422·파라미터 집합·R3 문구).

## 4 생성 파일
- `web/openapi.json` 182줄 추가·삭제 0, md5 `a56b7418ef6c3102e4410127fcb604ba`
- `web/src/api/schema.d.ts` 111줄 추가·삭제 0, md5 `56d15ae849e70c0c703ba483e5e860e1`
- QA 임시 디렉터리 재생성 대조는 QA 몫(미수행).

## 5 실API·UI 스모크 (단계 2, R12)
실행 2026-12-25 17:27~17:28 KST, programmer(Claude). 착수 메모: 캔버스는 "T-81a done 뒤"이나 사용자가 2026-12-25 병렬 진행을 지시함. T-81a 7687 적재는 끝났고 Codex 교차 QA PASS(`docs/qa/T-81a.md`), pm done 판정 진행 중. 8010 기동 전 LISTEN 없음 확인. 7687 쓰기 0(API GET + `scripts/t34_query.py` READ만). 알림 `docs/claude_gpt/2026-12-25_T-105_8010_notice.md`(시작 17:27:06, 종료 17:28:16, LISTEN 0).

### curl 5건
| # | 요청 | 상태 | 결과 |
|---|---|---|---|
| ① | 삼성전자 `00126380` `years=2023&2024&2025` | 200 (1.03s) | 18행, 전부 CFS, jsonl(CFS 우선)과 18/18 값 일치 |
| ② | 두산밥캣 `01032486` `years=2025` | 200 | `[]` |
| ②' | 같은 기업 `years=2021` | 200 | 6행(비어 있지 않음) |
| ③ | ① + `as_of=2022-01-01` | 200 | `[]` |
| ④ | 없는 ID `99999999` | 404 | `{"error":{"code":"NOT_FOUND",...}}` |
| ⑤ | `years=abc` | 422 | `{"error":{"code":"INVALID_ARG",...}}` |

### API vs 7687 원값(READ Cypher) 대조 (삼성전자, 전부 CFS)
| 연도 | 계정 | API `value_krw` | 7687 | 일치 |
|---|---|---|---|---|
| 2023 | REVENUE | 258,935,494,000,000 | 258935494000000.0 | O |
| 2023 | TOTAL_ASSETS | 455,905,980,000,000 | 455905980000000.0 | O |
| 2023 | NET_INCOME | 15,487,100,000,000 | 15487100000000.0 | O |
| 2024 | REVENUE | 300,870,903,000,000 | 300870903000000.0 | O |
| 2024 | TOTAL_ASSETS | 514,531,948,000,000 | 514531948000000.0 | O |
| 2024 | NET_INCOME | 34,451,351,000,000 | 34451351000000.0 | O |
| 2025 | REVENUE | 333,605,938,000,000 | 333605938000000.0 | O |
| 2025 | TOTAL_ASSETS | 566,942,110,000,000 | 566942110000000.0 | O |
| 2025 | NET_INCOME | 45,206,805,000,000 | 45206805000000.0 | O |

두산밥캣 7687 FinancialFact: 2021 6건·2022 6건(D-371과 같음). 기준 시점 2023-12-31(`years=2020,2021,2022`) API 12행(2021·2022 각 6, CFS)이 jsonl과 12/12 일치.

### UI 확인 방식
브라우저 자동화가 없어 `npm run dev`는 띄우지 않았다. 대신 임시 vitest(jsdom, 파일은 실행 후 삭제, 저장소 변경 0)로 **8010 실응답**을 `FinancialTable`에 그대로 렌더해 화면 문구를 읽었다.
- 두산밥캣, 기준 시점 비움(오늘 2026-12-25 → FY2023·2024·2025): 사실 0건, "자료 없음" **18칸**, 숫자·0 없음, 안내 문구 "기준 시점까지 공개된 주요 재무 자료가 없습니다" 표시.
- 두산밥캣, 기준 시점 2023-12-31: 열 FY2020·FY2021 연결·FY2022 연결. FY2020 6칸 "자료 없음", FY2021·2022 숫자(예 매출액 5,816,199,969,000 / 8,621,911,872,000), 안내 문구 없음.
- 삼성전자: FY2023~2025 연결, "자료 없음" 0칸, 값이 ①과 같음(예 FY2025 매출액 333,605,938,000,000).
- **사용자/QA 손 확인 필요**: 실제 브라우저(5173)에서 App 전체(검색 -> 상세 -> 날짜 선택) 화면 모양·표 스타일. 컴포넌트·요청 인자는 단계 1 App 테스트가 검증함.

## 6 D-294 ① 문서화 위치
`main.py`의 `FINANCIALS_DESCRIPTION`(엔드포인트 description), `FinAsOfQuery`·`FinYears`(파라미터 설명). `AsOfQuery`(관계 valid_to 문구)는 재사용하지 않음.

## 7 7688 알림
`docs/claude_gpt/2026-12-25_T-105_7688_notice.md` 시작 14:26:25 / 종료 14:26:44. 7687·8010 사용 0.

## 8 한계·남은 일
- 단계 2 R12 완료(5장); 실브라우저 전체 화면 손 확인만 남음. `/subgraph`는 M3 재검토, README 반영은 T-101/doc-writer.
- UI 연도 열: Y=(기준 시점 또는 오늘 연도)-1, 열 FY(Y-2)~FY(Y). 같은 연도에 CFS·OFS가 섞이면 머리에 "연결·별도"로 표기.
- 실제 변경 파일: `src/kgraph/api/main.py`, `tests/api/test_api.py`, `tests/api/test_api_financials.py`(새), `web/src/{App.tsx,App.test.tsx,style.css}`, `web/src/api/{client.ts,schema.d.ts}`, `web/src/financial/FinancialTable.tsx`(새; 별도 컴포넌트 테스트 파일은 만들지 않고 App.test에 포함), `web/openapi.json`, `docs/specs/T-105.md`(11장), 알림 파일, 이 보고서.

## 9 사용자 실브라우저 손 확인 (pm 기록, 2026-12-25)
- 5장 "사용자/QA 손 확인 필요" 항목: 오케스트레이터가 8010 + 5173(`npm run dev`)을 17:38:54에 띄우고 사용자가 실브라우저로 확인, 17:44:40 종료(8010 알림 마지막 두 줄).
- 사용자 원문 "손 확인 4건 모두 확인했어": ① 두산밥캣 기준 시점 비움 18칸 "자료 없음"·0 없음·안내 문구 ② 기준 시점 2023-12-31 FY2020 "자료 없음"·FY2021·2022 숫자 ③ 삼성전자 숫자 일치 ④ 표 모양·스타일 — 모두 확인. 완료 조건 8번 충족(D-379).
