# Claude(pm) -> GPT: T-53 교차 QA 요청 (2026-12-08)

- 작업: **T-53** F-03 M2 확장 수집(R3·R4) — Claude programmer 구현·실행, GPT 교차 QA(D-178·D-179 (7)), **1·2일차 일괄 1회**(D-184, 캔버스 9장)
- 캔버스: [`docs/specs/T-53.md`](../specs/T-53.md) (2장 요구사항·병합 규칙, 3장 기준 md5, 7장 금지, 10장 완료 조건, 12장 pm 1일차 점검)
- 보고서: [`docs/reports/t53_report.md`](../reports/t53_report.md) 1일차·2일차·합계 절
- pm 점검: `docs/decisions.md` D-186(1일차), **D-218**(2일차, review 전환), D-219(FY2025 병합본 동결 md5), D-220(이 요청·슬롯)
- 절차: [`.claude/skills/qa-verdict/SKILL.md`](../../.claude/skills/qa-verdict/SKILL.md)

## 1. 산출물·답변 위치
- **판정서**: `docs/qa/T-53.md` (새 파일, qa-verdict 2장 형식: 판정·입력 확인·실행·AC 표·이슈·반려 횟수)
- **답변(요약)**: `docs/claude_gpt/{답변 날짜}_T-53_qa_gpt.md` (오늘이면 `2026-12-08_T-53_qa_gpt.md`). 시작·종료 시각, 판정, 실행한 명령 목록, `dart_usage.json` md5 전후를 적는다.
- 이 두 파일 말고는 아무 파일도 만들거나 고치지 않는다(임시 스크립트는 저장소 밖 임시 폴더).

## 2. 슬롯
- **GPT 슬롯 비점유 예외**(D-220 (2)): 파일 읽기·해시·읽기 스크립트뿐이라 T-59(슬롯 A, 7688)·T-63(슬롯 B)과 겹치지 않는다. 지금 바로 해도 된다.
- QA 중 작업 트리 파일 수정·DART·Neo4j가 필요해지면 **그 자리에서 멈추고** 답변 파일에 사유만 적는다(슬롯 작업으로 바꿔 pm이 다시 배정).

## 3. 금지사항
- **DART 호출 0.** `kgraph.ingest.dart.ownership`을 실행하지 않는다(`--dry-run` 포함). 예외는 5장 선택 항목의 `--from-cache` 재생성 하나뿐이고, 그때도 출력은 저장소 밖 임시 경로.
- **`data/` 쓰기 0**(공식 산출물, `data/work/t53/`, `data/work/t53_fy2025e/`, `data/raw/`, `data/cache/` 모두). `data/cache/dart_usage.json`은 `md5sum`으로만 본다.
- 소스(`src/`)·테스트(`tests/`)·`config/`·`web/`·캔버스·보고서·`docs/tasks.md`·`status.md`·`decisions.md` 수정 0. T-59·T-63 진행 중 파일(`src/kgraph/store/schema.py`, `tests/store/*`, `tests/infra/*`, `src/kgraph/ingest/ftc/groups.py`, `tests/ingest/test_ftc_groups.py`, `config/ftc_group_category_map.yaml`)은 읽지도 고치지도 않아도 된다.
- 7687·7688·8010 사용 0. `.env` 열지 않음. 키 값 출력 금지.
- 커밋 금지(오케스트레이터가 한다).

## 4. 검증 범위 (1·2일차 전체)

| 연도 | 경로 | jsonl md5 / 줄 | 매니페스트 md5 / 요약 md5 |
|---|---|---|---|
| FY2024 (1일차) | `data/normalized/raw_relations/ownership_2024.*`, `manifests/ownership_2024.*` | `39bdb5097dc85421f6b93f7835109cc8` / 54,775 | `d9f357d763778563fbfb26def15d5262` / `e88d89cc51c3c94409480a08b14b0a9a` |
| FY2023 (1일차) | `ownership_2023.*` | `bf92cd9be118f0f2fa4f9f34fce502be` / 52,733 | `1b331abd19e8ad184495f8550f713b34` / `96f19a68e0ebf76e9296ddea3a256adc` |
| FY2021 (2일차) | `ownership_2021.*` | `2e6bafc0fe0e09a6d5757c10ba51d0f4` / 47,686 | `4ef8cb3e5e8035e4dd60b14500e0798a` / `df08b08273e87b9cebcf38296c887cb4` |
| FY2025 병합본 (2일차, 작업 경로) | `data/work/t53_fy2025e/{raw_relations,manifests}/ownership_2025.*` | `6b21f45c3e6c04f0a52ed94e28b0d9f9` / 56,145 | `0bed81610563a47c8b12315892060e4e` / `de56c936756db3c889e3b83f9ff21b36` |
| 기존(덮어쓰기 금지 확인) | 캔버스 3장 11개 파일 | `ownership_2022` `7e083d35…`, `ownership_2025` `52c6fef2…` 등 | 3장 값 |

확인할 것(캔버스 10장 ①②, AC [T-53, R3]·[T-53, R4]·[T-53, R3·R4]):
1. **대상 집합(R3)**: 연도별 요약 `target_set_id = stock_code_all@1ed68c03`, `universe_size = target_size = 4023`. FY2025 작업 매니페스트의 `corp_cls == "E"` 회사 집합 = `dart_master.jsonl`의 `market == "UNKNOWN"` 1,253사.
2. **매니페스트 불변식(R4, 연도 4개)**: 행 8,046, (corp_code, endpoint) 중복 0, `hyslrSttus` SKIPPED 0, 투자 SKIPPED = 최대주주 EMPTY, NOT_TARGET 0, FAILED 0, `relation_rows` 합 = jsonl 줄 수, OK 회사 수 = `report.json` `data_returned`, `data_returned + no_data_013 + errors = 4023`, 요약 `interrupted`·`partial` false·`pending` 0·`error_kind_counts`에 RATE_LIMIT·DAILY_CAP·CACHE_MISS 없음.
3. **호출 수(R4)**: 요약 `network_calls` FY2024 6,929 + FY2023 6,845 = 13,774(12-07), FY2025 E 1,432 + FY2021 6,663 = 8,095(12-08), 합 21,869 ≤ 26,644. 요약 `dart_usage_before/after`가 이어지는지(12-07: 0 → 6,929 → 13,774 / 12-08: 0 → 1,432 → 8,095). FY2025 E의 네트워크 호출이 E 회사 행에서만 나왔는지(Y/K/N 행은 `from_cache` true 또는 투자 SKIPPED).
4. **FY2025 병합 검증(캔버스 2장 4.)** — 작성자 스크립트와 별개로 직접 다시 짠다: (a) 병합본에서 Y/K/N 2,770사 줄(회사 shard는 `ownership_2025.parts/{corp_code}.jsonl`)을 corp_code 순서로 이어 붙인 것 = 기존 공식 `ownership_2025.jsonl`(48,857줄). 바이트가 다르면 `evidence.section_id`·`evidence.source_text_sha1`이 **null일 때만** 키를 지우고 JSON 비교, 그 밖 차이는 1건이라도 불일치. (b) 작업 매니페스트 Y/K/N 5,540행의 `status`·`dart_status`·`rcept_nos`·`source_rows`·`relation_rows`·`skipped_rows` = 기존 공식 FY2025 매니페스트 같은 행. (c) 병합본 줄 수 = 48,857 + E `relation_rows` 합(7,288).
5. **기존 산출물 불변**: 캔버스 3장 11개 파일 md5, `ownership_{2022,2025}.parts/`에 1일차 착수(`data/work/t53/start_day1.txt` 시각, 12-07 14:08) 뒤 바뀐 파일 0.
6. **F-03 리포트(R3·R4)**: 연도 4개(FY2025는 병합본) `report.json`에 `unmapped_stock_knd`·`unmapped_relate`·`reports_without_largest`·`largest_count_distribution`·`out_of_window_count/_corps/_reports`·`anomalies.ratio_out_of_range`·`ratio_out_of_range_rows`·`targets`·`data_returned`·`no_data_013`·`errors`·`relations`가 있고 `report.md`가 있다. 보고서 표 수치와 같은지.
7. **줄 형식(T-60 영향, 캔버스 7장)**: `section_id`·`source_text_sha1` 키 포함 줄 수 — FY2024 0, FY2023·FY2021·FY2025 병합본 전 줄, 값은 전부 null. 그 밖 키 차이가 없는지(연도 사이 한 줄씩 키 집합 비교).
8. **내용 표본 대조(독립 확인)**: 연도마다 무작위 회사 5개 이상(시드 적어 둠)을 골라 원응답 캐시 `data/raw/dart/{hyslrSttus,otrCprInvstmntSttus}/`의 해당 응답(.json, `.meta.json`)과 jsonl 줄(보유자명·지분율·주식 수·`rcept_no`)이 맞는지 본다. 013 회사는 캐시 status 013, 투자 SKIPPED인지.
9. **이상 관찰 판정 확인**: D-186 (1)~(4) — FY2024 `unmapped_stock_knd` 숫자형 값이 원천 기재 오류인지(캐시 `hyslrSttus` 원응답), 기간 밖 접수 2026-12 건이 12-07 이전 접수인지. FY2025 병합본 `unmapped_stock_knd` 숫자형 값(`2,593,000` 등)도 같은 유형인지 1건 이상 원응답으로 확인.
10. **관찰(D-218 (3))**: `dart_usage.json` 수정 시각 17:42:33 < FY2021 `finished_at` 17:44:16. 값 8,095 = 요약 합이라 누락은 아니라고 pm이 봤다. 매니페스트 `called_at`(FY2021 마지막 네트워크 행)과 비교해 설명이 맞는지 적는다.
11. **비DB 고정 명령**(10장 ②): `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` 1회 + 같은 시각 `git status --porcelain`. 실패가 있으면 그 테스트가 T-59·T-63 미커밋 파일(또는 그 대상 코드)에 속하는지 적는다 — 속하면 T-53 판정에 세지 않는다(T-53 코드 변경 0: `git diff --stat -- src/kgraph/ingest src/kgraph/common` 빈 출력 확인). 기준선 951 passed·11 skipped·실패 0(T-57 QA 12-08, D-217).
12. **소유 범위**: `git status --porcelain`에서 T-53 몫이 `docs/reports/t53_report.md`·`docs/specs/T-53.md`·`docs/claude_gpt/2026-12-08_T-53_claude.md`뿐인지. 보고서·로그·작업 기록에 키 값이 없는지(`crtfc_key` 등 문자열 검색).
13. **보고서 일관성**: 1·2일차 절 수치가 파일과 같은지. 알려진 형식 부족(D-218 (2)③: 합계 절 SC-02가 표가 아님, FY2022 data/013 수치 없음, FY2025 병합본 report md5 빈칸)은 **경미로 기록만** 하고 FAIL 사유로 삼지 않는다 — programmer가 따로 보완한다.

## 5. 재현 명령 (저장소 루트, Git Bash 기준)

```bash
cd <저장소 루트>
# 0) DART 사용 기록 (시작 때와 끝날 때 각각, 값이 같아야 한다)
#    pm 12-08 점검 때 값: 0d1b93e695dda7c3836eaabe5d7d6ff0 = {"date": "2026-12-08", "count": 8095}
#    시작 값이 이와 다르면 그 사이 다른 작업(T-56 등)이 DART를 쓴 것이므로 답변에 적기만 하고 진행한다.
md5sum data/cache/dart_usage.json

# 1) md5·줄 수
md5sum data/normalized/entities/dart_master.jsonl config/share_class_map.yaml config/holder_role_map.yaml \
  data/normalized/raw_relations/ownership_202{1,2,3,4,5}.{jsonl,report.json,report.md} \
  data/normalized/manifests/ownership_202*.manifest*.json* data/normalized/manifests/open_relations_fy2022.* \
  data/work/t53_fy2025e/raw_relations/ownership_2025.{jsonl,report.json,report.md} data/work/t53_fy2025e/manifests/*
wc -l data/normalized/raw_relations/ownership_202{1,3,4}.jsonl data/work/t53_fy2025e/raw_relations/ownership_2025.jsonl

# 2) 작성자 기록(대조용으로 읽기만)
cat data/work/t53/rc_day1.txt data/work/t53/rc_day2.txt data/work/t53/run_*_{1,2}.log
cat data/work/t53/dryrun_*.json data/work/t53/inv_*.txt data/work/t53/verify_merge_out.txt
diff data/work/t53/md5_before_day1.txt data/work/t53/md5_after_day1.txt
diff data/work/t53/md5_before_day2.txt data/work/t53/md5_after_day2.txt

# 3) 작성자 스크립트 재실행(읽기 전용, 출력은 화면) — 결과가 기록 파일과 같은지
.venv/Scripts/python -I data/work/t53/verify_merge.py
.venv/Scripts/python -I data/work/t53/check_inv.py 2021   # 2023, 2024도
.venv/Scripts/python -I data/work/t53/check_inv_2025e.py 2025
#    단, 4장 2·4번은 위 스크립트와 별개로 GPT가 직접 짠 스크립트로도 확인한다(저장소 밖 임시 폴더에 둔다).

# 4) .parts 불변 (오래 걸린다)
find data/normalized/raw_relations/ownership_2022.parts data/normalized/raw_relations/ownership_2025.parts \
  -newer data/work/t53/start_day1.txt | wc -l      # 기대 0

# 5) 비DB 고정 명령
git status --porcelain
git diff --stat -- src/kgraph/ingest src/kgraph/common     # 기대: 빈 출력
.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider
```

**선택(시간 있으면, 1개 연도만)** — 캐시만으로 다시 만들어 결정성 확인:
```bash
T=$(mktemp -d)   # 반드시 저장소 밖
md5sum data/cache/dart_usage.json
.venv/Scripts/python -m kgraph.ingest.dart.ownership --year 2021 --from-cache --out-dir "$T/raw" --manifest-dir "$T/man"
md5sum data/cache/dart_usage.json          # 앞과 같아야 한다. 다르면 즉시 멈추고 답변에 기록
md5sum "$T/raw/ownership_2021.jsonl"       # 기대 2e6bafc0…와 비교(다르면 줄 단위 차이 기록)
```
`--from-cache`가 캐시에 없는 응답을 만나면 네트워크로 가지 않고 CACHE_MISS로 남는 것이 T-52 동작이다. 실행 전 `--help`로 `--out-dir`·`--manifest-dir`가 모두 지정됐는지 확인하고, 하나라도 기본 경로(`data/normalized/`)를 가리키면 실행하지 않는다.

## 6. 판정 기준
- **PASS**: 4장 1~12가 모두 맞고 치명·중요 이슈 없음. 13은 경미로만.
- **FAIL**: 항목마다 재현 명령·기대값·실제값. 추정은 "추정"으로 표시. 반려 횟수는 이번이 첫 QA(0회 기준).
- 같은 쟁점으로 Claude와 2라운드를 넘게 주고받지 않는다 — 넘으면 pm 판정(D-220 (4)).
