# T-52 보고 — F-03 M2 확장: 수집 매니페스트 + FY2022·FY2025 캐시 재생성 + 열린 FY2022 관계 원인 분류 (programmer, 2026-12-06)

- 캔버스: `docs/specs/T-52.md`. 커밋 없음. DART 호출 0, Neo4j 0, `.env` 미열람.
- 11장(착수 전 검수): 1~10장 빈칸·"미정" 없음 / 입력 md5·줄 수가 3장과 동일(master `1ed68c03…` 4,023줄, raw_relations 7e083d35…/52c6fef2…, relations 6ab2a3f3…/ff695558…, 줄 수 50,447·48,857·50,243·48,669 확인) / `git status`에 소유 파일의 남의 미커밋 변경 없음(T-52 캔버스만 untracked) / 공유 자원 사용 알림 없음 → 질문 없음, 착수.
  (캔버스 11장 체크박스 자체는 수정하지 않았다: 5장 소유 범위에는 포함되나 결과를 이 보고서에 적음.)

## 1. 변경 파일
- `src/kgraph/ingest/dart/manifest.py` (새): `ManifestRow`, `build_manifest`, `write_manifest`, `classify_open_relations`, `render_classification_md`, CLI `classify`
- `src/kgraph/ingest/dart/ownership.py`: 회사 meta에 `endpoints`(엔드포인트별 매니페스트 값) 추가, `_interrupt.json`, `CacheOnlyClient.last_call`, `cache_json_path`, `plan_collection`, CLI `--daily-cap`·`--dry-run`·`--manifest-dir`·매니페스트 기록. meta의 `error` 필드에서 `crtfc_key=` 값 마스킹
- `src/kgraph/ingest/dart/client.py`: 정보 노출만 — `CallInfo`(frozen dataclass), `DartClient.last_call`. 재시도·백오프·캐시 경로·기록 조건·한도·예외·usage 형식 불변(`_store`가 requested_at을 반환하도록만 바뀜)
- 테스트(새): `tests/ingest/test_manifest.py`(18), `tests/ingest/test_ownership_t52.py`(2)
- 산출물: `data/normalized/manifests/` (매니페스트 2×2, 분류 json·md), `data/work/t52_regen/` (재생성본·로그·pytest 출력)

## 2. 실행 명령
```
python -m kgraph.ingest.dart.ownership --year 2025 --markets KOSPI,KOSDAQ,KONEX --from-cache --out-dir data/work/t52_regen/raw_relations
python -m kgraph.ingest.dart.ownership --year 2022 --from-cache --out-dir data/work/t52_regen/raw_relations
python -m kgraph.ingest.dart.manifest classify --base-year 2022 \
  --manifests 2022=data/normalized/manifests/ownership_2022.manifest.jsonl 2025=data/normalized/manifests/ownership_2025.manifest.jsonl \
  --relations data/normalized/relations/ownership_2022.jsonl data/normalized/relations/ownership_2025.jsonl \
  --evidence data/normalized/evidence/ownership_2022.jsonl data/normalized/evidence/ownership_2025.jsonl \
  --out data/normalized/manifests/open_relations_fy2022.json
python -m kgraph.ingest.dart.ownership --year 2022 --dry-run --restart     # 네트워크 0
```
(`--manifest-dir` 기본값 `data/normalized/manifests`. 분류 CLI 인자: `--base-year --manifests YEAR=PATH... --relations --evidence --out`.)

## 3. DART 0 — dart_usage.json 전후
`{"date": "2026-12-02", "count": 11941}` → 동일. 파일 md5 전후 모두 `5855eeea90b2d544461aa3be2f9c30da`. 요약 json의 `dart_usage_before/after`도 같고 `network_calls=0`, 모든 행 `attempts=0`. 캐시 없음(CACHE_MISS) 0건.

## 4. md5 대조 (재생성 vs 현재, 덮어쓰기 없음)
| 파일 | 재생성 md5 | 기대 | 줄 수 | 결과 |
|---|---|---|---:|---|
| ownership_2022.jsonl | 7e083d357b00574178d8e42f8ca7060e | 7e083d35… | 50,447 | 일치 |
| ownership_2025.jsonl | 52c6fef2e5041cc8e285cf534eaa5035 | 52c6fef2… | 48,857 | 일치 |

기존 `report.json`과도 비교: 두 연도 모두 `output` 경로(재생성 위치) 한 키만 다르고 나머지 동일.

## 5. 매니페스트 행 수·상태별 집계·불변식
| 연도 | target_set_id | 행 | hyslr OK/EMPTY/NOT_TARGET/SKIPPED/FAILED | otr OK/EMPTY/NOT_TARGET/SKIPPED/FAILED |
|---|---|---:|---|---|
| FY2022 | stock_code_all@1ed68c03 | 8,046 | 2,732/1,291/0/0/0 | 2,732/0/0/1,291/0 |
| FY2025 | markets_YKN@1ed68c03 | 8,046 | 2,710/60/1,253/0/0 | 2,710/0/1,253/60/0 |

| 불변식 | FY2022 | FY2025 |
|---|---|---|
| 행 수 = 4,023×2 | 8,046 | 8,046 |
| (corp_code, endpoint) 중복 | 0 | 0 |
| hyslr SKIPPED | 0 | 0 |
| 투자 SKIPPED = 대상 중 hyslr EMPTY | 1,291 = 1,291 | 60 = 60 |
| NOT_TARGET = (|U|−|T|)×2 | 0 | 2,506 |
| relation_rows 합 = jsonl 줄 수 | 50,447 | 48,857 |
| OK 회사 수 = report `data_returned` | 2,732 | 2,710 |
| 회사 단위 집계(대상·데이터·013·오류) | 4,023·2,732·1,291·0 | 2,770·2,710·60·0 |

전부 일치, 차이 없음. FAILED 0. `called_at`은 캐시 meta의 UTC 요청 시각을 KST(+09:00)로 변환, `from_cache` true 행 FY2022 6,755·FY2025 5,480(SKIPPED·NOT_TARGET 제외).

## 6. 열린 FY2022 관계 원인 분류 (비교 = FY2025 매니페스트)
열린 관계 7,534개, 397사(otr 6,485 / hyslr 1,049). 분류 단위 = (회사, 엔드포인트).
| 분류 | (회사,엔드포인트) | 열린 관계 | 회사 |
|---|---:|---:|---:|
| A 미대상(NOT_TARGET) | 560 | 7,360 | 351 |
| B 빈 결과(EMPTY·SKIPPED) | 2 | 10 | 1 |
| C 실패 | 0 | 0 | 0 |
| D 정상 무행(OK, relation_rows=0) | 45 | 164 | 45 |
| E 근거 있는데 열림 | 0 | 0 | 0 |
| F 매니페스트 행 없음 | 0 | 0 | 0 |

엔드포인트 교차: A = hyslr 351/1,041 + otr 209/6,319, B = hyslr 1/8 + otr 1/2, D = otr 45/164. 해석: 열린 관계의 97.7%(7,360)가 FY2025 수집 대상 밖(현재 corp_cls E) 회사이고, 나머지는 013(1사 10개)과 "제출했으나 투자 표가 `-`·합계뿐"(45사 164개). E 0건이라 수집 뒤 단계에서 FY2025 관계가 빠진 사례는 없다.

"FY2025 근거가 전혀 없는 회사" 352사·7,370개: hyslr=NOT_TARGET/otr=NOT_TARGET 351사 7,360개, hyslr=EMPTY/otr=SKIPPED 1사 10개. 회사 단위 목록 607행은 `open_relations_fy2022.json`의 `companies`.

### GPT 집계(D-150 (2)) 대조
| 항목 | 이 리포트 | GPT | |
|---|---:|---:|---|
| 열린 FY2022 관계 | 7,534 | 7,534 | 일치 |
| 회사 | 397 | 397 | 일치 |
| FY2025 근거 없는 회사 | 352 | 352 | 일치 |
| 그 열린 관계 | 7,370 | 7,370 | 일치 |
| 엔드포인트별(전체 otr/hyslr) | 6,485/1,049 | 6,485/1,049 | 일치 |
| 엔드포인트별(근거 없음 otr/hyslr) | 6,321/1,049 | 6,321/1,049 | 일치 |
전부 일치(정의를 GPT에 맞춰 바꾸지 않음: 범위 키 (filer, endpoint, rel_type), 순서 (basis_date, rcept_no), 연도 = primary evidence bsns_year).

## 7. 테스트
- `tests/ingest` 고정 명령: `251 passed, 1 deselected in 463.17s` (기준선 231 + 새 20, 기존 테스트 무수정).
- 새 테스트 단언: 5개 상태, `000`+빈 list→EMPTY(dart_status "000"), rcept_no 2개 정렬, `relation_rows=0`인 OK(skipped_rows), SKIPPED(hyslr_013), FAILED 6종 error_kind(RATE_LIMIT·DAILY_CAP·AUTH·API·NETWORK·CACHE_MISS), 재개 시 FAILED 갱신·attempts 누적(4→6), error_message·meta에 키 값 없음(이 테스트로 meta `error` 필드 키 노출을 발견해 마스킹 수정), 실제 DartClient(모의 transport) `last_call` 6종, 요약·정렬, 분류 A~F·다음 연도 없음 오류, `--daily-cap`(상한 도달 → DAILY_CAP 미처리 행·진행 보존 → 재실행 완주, 요청 수 3+3=6), `--dry-run`(client 생성·http send 시 실패하도록 패치, 파일 변경 0).
- 전체 고정 명령(D-82): `799 passed, 9 skipped, 249 deselected, 1 warning in 231.28s` (실패 0, 기준 779 passed 9 skipped + 새 20).

## 8. 알려진 한계·확인 사항
- 상한·020·인증으로 중단된 회사의 부분 응답은 meta가 없어 그 회사 두 행이 `attempts=0`의 FAILED(원인=중단 원인)다. 이미 받은 hyslr 응답 시도 수는 행에 반영되지 않는다(캐시에는 남아 다음 실행이 캐시 적중). 명세(미처리 행 attempts=0)와 일치.
- 중단 원인은 `{parts}/_interrupt.json`에 기록(회사 meta 아님, 시작 시 삭제). 이 파일이 없는데 meta도 없는 회사는 `error_kind="API"`로 쓴다.
- `--corp` 실행은 같은 경로에 `partial=true` 매니페스트를 쓴다(명세 그대로). 공식 매니페스트를 덮을 수 있으니 `--manifest-dir`로 분리해 쓸 것.
- T-52 이전 meta(endpoints 없음)는 sh_rows/inv_rows로 최대한 복원(dart_status·호출 정보 없음). 현재 산출물은 재생성본으로 새 형식이다.
- 인터페이스 변경 요청·스키마 변경 요청 없음. `last_call`에 `CallInfo` 4필드(요청 목록 그대로) 사용.
- 테스트 속도: 같은 시각 다른 작업이 CPU를 쓴 탓인지 `tests/ingest`가 기준선(148초)보다 느림(463초).

## 9. QA 재현 명령
위 2장 명령 + `md5sum data/work/t52_regen/raw_relations/ownership_202[25].jsonl`, `md5sum data/cache/dart_usage.json`(5855eeea…), `.venv/Scripts/python -m pytest -q tests/ingest/test_manifest.py tests/ingest/test_ownership_t52.py -p no:cacheprovider`(20 passed).
