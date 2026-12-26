# T-106 보고서 — SC-05 질의 최적화 (노출·경로 p95 ≤ 2,000 ms, 결과 불변)

- 담당: programmer (Claude, opus) / 캔버스: `docs/specs/T-106.md`(확정, D-377) / 작성 2026-12-25~26
- 결론: **A1·A2 모두 노출 p95 ≤ 2,000·경로 p95 ≤ 2,000 ms**(A1 588.7·37.1 / A2 530.9·35.6 ms). 100개 표본 결과 sha1은 B0와 **100/100 같다**(mismatch 0, 개수 합 2,202·72, truncated 0). 인덱스·스키마·설정 변경 0, 7687 쓰기 0. **review 요청.**

## 1. 착수 환경

- 착수 2026-12-25 17:41 KST, HEAD `b4e3e2b`. 오케스트레이터 네트워크 시험 17:40(socketpair 200회 실패 0, 7687 TCP 20/20, 컨테이너 3개 healthy).
- `git status --short -- src/kgraph/query tests/query data/work/t106` → 출력 없음(착수 시점).
- 7687 기준 수(READ, `profile_slow.py counts`) 17:42 = 캔버스 3장과 전부 같음: Entity 68,940·BusinessGroup 109·Evidence 61,494·FinancialFact 76,018·FACT_OF 76,018·MEMBER_OF_GROUP 18,732·HOLDS_SHARES 260,691(닫힘 203,397)·제약 9·인덱스(LOOKUP 제외) 16. HOLDS_SHARES relation_id 고유 260,691/260,691, 오늘 기준 가시 관계 57,294(= 열린 관계).
- **중단·재개**: 2026-12-25 19:12 사용자 요청으로 중단(비DB 전체 실행 대기 중). 그 사이 PC 재부팅. 2026-12-26 12:27 재개(오케스트레이터 네트워크 시험 12:26 통과). **측정(B0·A1·A2)은 중단 전 12-25 18:53~19:02에 모두 끝났고**, 재개 뒤에는 성능 재측정을 하지 않았다(지시 5). 재개 뒤 한 일: M2 로그 확인, 결과 불변 재검사(DB 접근 없음), 비DB 재실행, 이 보고서.

## 2. 측정 사본 diff (R1)

`diff data/work/t81a/sc05_perf.py data/work/t106/sc05_perf.py` 전문:

```
7c7,8
< Run from repo root: .venv/Scripts/python.exe -I data/work/t81a/sc05_perf.py <repo_root> <before|after>
---
> T-106 copy (R1): output data/work/t106/sc05_{tag}.json, per-call result sha1 first 16 hex (sorted-key JSON of model_dump(mode=json); no 40-hex literals, D-222), tag arg.
> Run from repo root: .venv/Scripts/python.exe -I data/work/t106/sc05_perf.py <repo_root> <tag>
9c10
< import json, math, sys
---
> import hashlib, json, math, sys
59c60,62
<         return {"ms": ms, "n": len(r), "rows": i.get("rows"), "trunc": i.get("truncated")}
---
>         sha1 = hashlib.sha1(json.dumps([x.model_dump(mode="json") for x in r], sort_keys=True,
>                                        ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
>         return {"ms": ms, "n": len(r), "rows": i.get("rows"), "trunc": i.get("truncated"), "sha1": sha1}
77c80
< (root / f"data/work/t81a/sc05_{tag}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
---
> (root / f"data/work/t106/sc05_{tag}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
```

- 차이 = 출력 경로·sha1 기록·태그(docstring)뿐. sha1은 타이머 밖에서 계산. 40자리 리터럴 금지(D-222) 때문에 **sha1 앞 16자리**를 저장했다(64비트, 100개 비교에서 충돌 가능성은 무시할 수준).
- `git diff --quiet -- data/work/t81a` 통과, `sc05_after_clean.json` md5 `7a08cd5c55704fefbb70fe85eff60635` 불변.

## 3. B0 (변경 전 기준선)

- HEAD `b4e3e2b` 코드로 측정: `git archive b4e3e2b src config`를 스크래치 폴더에 풀고 `PYTHONPATH=<그 폴더>/src .venv/Scripts/python data/work/t106/sc05_perf.py . b0`(PYTHONPATH를 쓰려고 `-I` 없이 실행). 실행 전 `kgraph.query.paths.__file__`이 그 폴더를 가리키고 md5 앞 12자리가 `git show b4e3e2b:src/kgraph/query/paths.py`와 같음(`6b0136a6d992`), 허브 58개 로드를 확인했다.
- 2026-12-25 18:53:53~18:59:17, exit 0, 소켓 오류 0. 결과는 5장 표. 7.1과 비교: 노출 p95 2,324.5(7.1 2,144.7), 경로 p95 6,666.3(7.1 5,958.9) — 둘 다 2초 초과, 측정 잡음 범위 안에서 재현.

## 4. 원인 확인 (R5, PROFILE)

7687 READ 세션, `profile_slow.py profile old|new`(각 1회, `FORBIDDEN` 차단). 원자료 `data/work/t106/profile_old.json`·`profile_new.json`.

| 표본 | 변경 전 db hits | 변경 전 결과 행 | 주 연산자(전) | 변경 후 db hits | 변경 후 레코드 |
|---|---:|---:|---|---:|---:|
| 노출 3 | 2,319,389 | 9,545 | VarLengthExpand(All) 1,770,299 hits·99,228행 | 277,356 | 1 |
| 노출 12 | 2,352,813 | 9,634 | VarLengthExpand(All) 1,776,669·101,680행 | 195,539 | 1 |
| 노출 6 | 796,561 | 3,618 | VarLengthExpand(All) 598,246·33,033행 | 149,307 | 1 |
| 경로 0 | 38,176,714 | 2,351 | VarLengthExpand(Into) 38,025,310 | 120,370 | 1 |
| 경로 23 | 16,187,057 | 2 | VarLengthExpand(Into) 16,186,712 | 6,277 | 1 |
| 경로 44 | 16,187,154 | 1 | VarLengthExpand(Into) 16,186,712 | 12,160 | 1 |

추가 확인(조회, 12-25 17:50~18:05):
- 노출 3 구 질의 시간 분해: `RETURN count(*)`만 0.2~1.6 s, `path_ids`·관계 id만 반환 2.3 s, 원래 반환(엣지마다 `properties(r)`) 7.6~8.5 s + `r.data()` 1.6~2.0 s. 노출 3의 9,545행은 노드열 5,037개·서로 다른 관계 2,654개에 불과하다(평행 관계 조합만큼 행이 반복).
- 노출 3 Python 쪽(구 코드): `_group_by_nodes`가 `_edge`를 27,576번 호출(cProfile 1.47 s).
- 레코드 수 비용: 같은 내용을 노드열당 1레코드(5,037건)로 받으면 1.2~1.4 s, 레코드 1건에 모으면 0.4~0.7 s — 이 드라이버(neo4j 6.4.1, 순수 Python)는 레코드당 고정 비용이 크다.

원인 후보 판정:
- **③ 맞음(노출의 주원인)**: 관계 단위 행 폭증 + 행마다 엣지 속성 전체 전송·해석이 노출 시간의 대부분. DB 탐색 자체는 1초 미만.
- **① 부분적으로 맞음·형태는 다름**: FACT_OF·MEMBER_OF_GROUP는 유형 필터로 이미 빠진다(기본 유형에 없음). 실제 문제는 **노드 조건(개인·허브 중간 제외)이 경로 전개 뒤에 걸려**, 허브·개인을 지나는 경로까지 4홉 전부 펼친 것(경로 표본: VarLengthExpand(Into) 1,600만~3,800만 db hits, 결과 1~2건인데도). 이것이 경로의 주원인.
- **② 부분적**: 가시성 술어는 구 계획에서도 전개 안에 들어가 있었다(닫힌 관계에서 더 펼치지 않음). 다만 닫힌 관계도 속성을 읽어야 거를 수 있어 db hits를 늘린다. 결과 의미(as_of 없으면 오늘 기준)는 바꾸지 않았다.
- **④ 해당 없음**: 인덱스·pagecache 변경 없이 목표 달성.

## 5. 변경 내용과 A1·A2

### 변경 (`src/kgraph/query/paths.py`만, `service.py` 변경 0)
1. **압축 질의**(`_exposure_query`·`_paths_query`): 같은 조건을 그대로 쓰되
   - 중간 노드 조건(`NOT t:Person AND NOT t.entity_id IN $hub_ids`, 구 질의 술어와 같은 식)과 가시성을 양화 경로 패턴(QPP) 걸음 안에 넣어 전개 중에 거른다.
   - 노출: 앞부분(0..hops-1 걸음, 끝 m은 중간 노드)을 m별로 모은 뒤 마지막 한 걸음(`y:Listed`/`Entity`, `y <> x`)을 m마다 한 번만 편다.
   - 경로: 길이 ≤ h1(=ceil(hops/2))은 a에서 b까지, 길이 > h1은 a쪽 정확히 h1걸음 + b쪽 1..h2걸음을 가운데 m에서 `USING JOIN ON m`으로 잇는다(나누는 자리가 길이마다 하나라 중복 없음).
   - 노드 중복 금지는 이어 붙인 노드 목록에 구 질의와 같은 식으로 건다.
   - 결과는 관계 단위 행을 `LIMIT $row_cap`으로 자른 뒤 노드열마다 묶어(위치별 서로 다른 관계, 관계 단위 행 수 `n`) **레코드 1건**(groups + 서로 다른 관계 속성 1벌)으로 돌려준다.
   - Neo4j는 `{0,0}` 수량자를 허용하지 않아 hops=1(노출)·hops≤2(경로 짧은 쪽)는 걸음 없는 패턴으로 만든다(`_head`).
2. **행 상한 폴백**: 관계 단위 행 수 합(`n` 합)이 `MAX_PATH_ROWS`를 넘으면 **구 질의(`_legacy_query`, T-106 이전 문자열 그대로)를 다시 실행**해 구 동작(LIMIT·truncated·rows)을 그대로 따른다.
3. `_group_by_nodes`가 묶음 행(slots)과 구 경로 행(edges)을 둘 다 받는다. 묶음 행에서는 같은 질의 안에서 같은 (관계, 방향)의 PathEdge를 한 번만 만든다(`_edge_memo`, `_fetch_rows`마다 비움 — 호출 사이 결과 기억 없음). 구 경로 행 처리는 기존 코드 그대로.
4. `last_query_info`(키·값: hub_ids_excluded, persons_excluded_as_intermediate, as_of, rows = 관계 단위 행 수, truncated, result_candidates, result_limited)·정렬·대표 경로·limit·offset·hops 기본·`DEFAULT_TRAVERSAL_TYPES`·허브 목록·as_of 기본 모두 그대로. `_represent`·`_paths`·`exposure`·`find_paths` 후처리 변경 없음.

### 측정 결과 (ms, 표본별 3회 중앙값, p95 = 48번째)

| 측정 | 시각 | 노출 p50 | 노출 p95 | 노출 max | 노출 >2s | 노출 회차 p95 | 경로 p50 | 경로 p95 | 경로 max | 경로 >2s | 경로 회차 p95 |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 기준선 7.1 | 12-25 16:45~16:50 | 71.9 | 2,144.7 | 6,998.0 | 4 | 1,715.7~3,866.5 | 135.5 | 5,958.9 | 19,551.3 | 5 | 4,956.5~8,249.0 |
| B0 | 12-25 18:53:53~18:59:17 | 63.7 | 2,324.5 | 5,385.4 | 4 | 3,471.0 / 2,324.5 / 2,416.0 | 130.2 | 6,666.3 | 16,715.1 | 5 | 5,136.9 / 6,784.5 / 6,666.3 |
| **A1** | 12-25 19:00:23~19:01:04 | 26.1 | **588.7** | 1,359.4 | 0 | 588.7 / 722.3 / 487.2 | 8.0 | **37.1** | 265.0 | 0 | 29.0 / 41.2 / 46.7 |
| **A2** | 12-25 19:01:21~19:02:04 | 21.9 | **530.9** | 1,107.8 | 0 | 647.3 / 601.1 / 845.8 | 8.9 | **35.6** | 316.6 | 0 | 38.5 / 76.3 / 28.1 |

느린 표본 6개(표본별 중앙값, ms):

| 표본 | 7.1 | B0 | A1 | A2 |
|---|---:|---:|---:|---:|
| 노출 3 | 6,998.0 | 4,749.2 | 1,359.4 | 1,107.8 |
| 노출 12 | 6,756.1 | 5,385.4 | 912.5 | 898.2 |
| 노출 6 | 2,144.7 | 2,007.8 | 471.2 | 481.6 |
| 경로 0 | 19,551.3 | 16,715.1 | 265.0 | 316.6 |
| 경로 23 | 6,212.8 | 6,989.4 | 12.1 | 8.7 |
| 경로 44 | 5,958.9 | 6,666.3 | 17.4 | 15.8 |

R4 충족: A1·A2 둘 다 노출·경로 p95 ≤ 2,000 ms(3번째 측정 없음).

## 6. 결과 불변 (R3)

```
.venv/Scripts/python -I data/work/t106/compare_results.py data/work/t106/sc05_b0.json data/work/t106/sc05_a1.json data/work/t106/sc05_a2.json
exposure: sha1/truncated/rows identical 50/50 across 3 file(s) x 4 calls; result sum 2202 (baseline 2202); truncated 0
paths: sha1/truncated/rows identical 50/50 across 3 file(s) x 4 calls; result sum 72 (baseline 72); truncated 0
mismatch 0
```
- 100개 표본 × (B0·A1·A2) × (워밍업 + 3회) = 1,200회 호출 전부 반환 목록 전체(순서 포함, `model_dump(mode="json")` 키 정렬 JSON)의 sha1, `truncated`, `rows`(관계 단위 행 수)가 B0 워밍업과 같다. 1회차 결과 개수는 `sc05_after_clean.json`의 `results_n_round1`과 표본별로 같다(합 2,202·72). 12-26 재개 뒤 같은 명령을 다시 돌려 같은 출력(exit 0)을 확인했다.
- 개발 중 조회로 느린 표본 6개 + 2개를 구·신 코드로 나란히 돌려 결과 sha1과 `last_query_info`(as_of 제외 전체)가 같음도 확인했다.

## 7. 테스트·회귀 (R6~R8)

| 항목 | 명령 | 결과 |
|---|---|---|
| R6 동등성(새 파일) | `pytest tests/query/test_paths_t106.py`(7688 포함) | 85건(neo4j 77 + 비DB 8). 첫 7688 실행 7 failed(hops=1·2 `{0,0}` 결함, 7장 끝) → 수정 뒤 경계 사례 19건 passed, 아래 tests/query 전체 실행에서 85건 모두 passed |
| R7 tests/query 전체(7688) | `.venv/Scripts/python -m pytest -q tests/query -p no:cacheprovider -rfs` (12-25 18:25~18:53) | **385 passed, skip 0**(로그 `data/work/t106/pytest_query_7688.log`) |
| R7 기존 테스트 불변 | `git diff --stat -- tests/query tests/api tests/e2e tests/eval tests/fixtures tests/infra` | 출력 0(새 파일 `test_paths_t106.py`만 untracked) |
| R8 M1 골든(7687 READ) | `python -m eval.cq_golden.run --milestone M1 ... --report data/work/t106/cq_golden_m1.md` (12-25 18:23) | **20/20**, exit 0 |
| R8 e2e(8010) | `KGRAPH_E2E=1 pytest -q tests/e2e -p no:cacheprovider -rs` (12-25 19:05) | **20 passed, skip 0** |
| R8 비DB | `pytest -q -m "not neo4j and not live" -p no:cacheprovider` | 12-25: 1872 passed·20 skipped·1 xfailed·**실패 0** / 12-26 재실행: 1872 passed·20 skipped·1 xfailed·**실패 0** |

R6 내용: `LegacyPathFinder`(T-106 이전 `_fetch_rows`·`_group_by_nodes` 사본)와 새 `PathFinder`를 mini_graph에서 같은 입력으로 돌려 반환값 전체·`last_query_info`를 비교. 입력 조합 = 기본 인자(as_of 없음), as_of LATEST/OLD, rel_types(HOLDS_SHARES / +MEMBER_OF_GROUP 명시 / 전 유형 hops 6), min_confidence 0.9, min_share_ratio 10, limit·offset 경계(1·1, 최대 limit·offset 20,000), 허브 제외 3종, 개인 제외 끔, listed_only 끔, sides, max_hops 1·2·3·5·6. 노출은 12개 노드 + 없는 ID, 경로는 12개 노드 순서쌍 132개. 그 밖에 행 상한 폴백(cap 1·2·5에서 truncated 발생 확인), 관계 단위 행 수 = 구 질의 행 수(평행 관계로 묶음 행 < 관계 행인 사례 존재 확인), 4홉 이상 경로가 실제로 비교됐는지, 비DB 가짜 세션으로 레코드 해석·폴백 호출 순서·질의마다 변환표 초기화·질의 문자열 구조(`{0,0}` 없음 포함).

**결함 1건(수정 완료)**: 첫 구현은 hops=1 노출·hops≤2 경로에서 `{0,0}` 수량자를 만들어 `CypherSyntaxError`가 났다. 7688 첫 실행(7 failed)과 T-82a 교차 QA의 M1 골든 실행(12-25 18:05, CQ-03·CQ-05)에서 드러났다. `_head`로 걸음 없는 패턴을 쓰도록 고쳤고, 그 뒤 위 7688·M1 20/20·M2 27/27이 모두 통과했다. 이 시간 동안 작업 트리의 미완성 코드가 T-82a QA 실행에 영향을 줬다(T-82a는 그 뒤 done, D-380).

## 8. 측정 조건

- 각 측정 직전 `docs/claude_gpt/`의 오늘 날짜 알림·회신 파일 전부에서 `- 시작`/`- 종료` 줄 수를 세어 열린 7687·8010 항목이 없음을 확인(B0 18:53:49, A1 19:00:19, A2 19:01:17). 측정 뒤에도 새 시작 줄 없음 → 세 측정 모두 유효.
- python 프로세스: 측정 직전 `tasklist`에 python 0(B0 전 확인은 18:53:50, `node_repl.exe` 2개만). 다른 측정·테스트·npm 없음. 7688 `tests/query`는 18:53에 끝났다.
- `docker stats --no-stream`(원자료 `data/work/t106/{b0,a1,a2}_env_{before,after}.txt`):

| 시점 | kgraph-neo4j | kgraph-neo4j-demo-1 | kgraph-neo4j-test |
|---|---|---|---|
| B0 전 18:53:50 | 1.06% · 2.27GiB | 73.48% · 850MiB | 1.33% |
| B0 후 18:59:18 | 254.22% · 2.44GiB | 3.43% | 0.88% |
| A1 전 19:00:19 | 0.75% · 2.27GiB | 0.67% | 0.82% |
| A1 후 19:01:05 | 1.13% | 0.66% | 182.56% |
| A2 전 19:01:18 | 0.91% | 4.17% | 145.98% |
| A2 후 19:02:04 | 263.67% · 2.44GiB | 222.81% · 981MiB | 1.07% |

- 관찰(판정에는 쓰지 않음): ① `kgraph-neo4j-demo-1`(1GiB 한도에 82~96% 사용)이 아무 접속 없이도 수시로 100~230% CPU를 쓴다(12-25 17:4x에도 관찰) — 측정 잡음 요인 후보, 컨테이너 조작은 이 작업 밖이라 손대지 않음. ② A1 직후~A2 직전 7688 컨테이너가 145~183% CPU(알림 없는 다른 7688 사용으로 보임, 7687·8010 규칙 대상은 아님). ③ 측정 끝 직후 7687 컨테이너 CPU 250%대는 세션 종료 직후 값으로 보인다(측정 시각 밖). B0는 이런 잡음이 있어도 7.1과 비슷했고, A1·A2는 p95가 기준의 1/3 아래라 잡음에 민감하지 않다.

## 9. 한계

- 고차수 단건(표본 밖)은 M1 알려진 한계(D-133·D-149 (4)) 그대로. 관계 단위 행이 20,000을 넘는 질의는 구 질의로 다시 받으므로 그 경우는 이전보다 압축 질의 1회만큼 느리다(압축 질의도 `LIMIT $row_cap`에서 멈춰 상한 있음).
  - **[pm 정정 2026-12-26, D-381]** 바로 위 괄호 문장은 노출에는 맞지 않는다. 노출 압축 질의는 `collect(h) AS heads`가 `LIMIT $row_cap`보다 앞에 있어 앞부분 경로를 모두 모은 뒤에야 행을 자른다. 그래서 상한을 넘는 노출의 추가 시간은 `LIMIT`으로 묶이지 않는다. QA 관측(7688 테스트와 겹친 조회라 시간은 참고값): 4홉 +5~33%(예: `00117744` 28.57 → 38.00초), 5홉 `00126380` 46.06 → 73.55초, 6홉 +9%. 결과와 `truncated`는 이전과 같다. 기본 3홉 SC-05 표본은 `truncated` 0이다. 알려진 한계로 둔다(`docs/qa/T-106.md` 이슈 1).
- 압축 질의와 이어지는 `_entities` 질의는 다른 트랜잭션이다(구 코드와 같음). 묶음 안 관계 식별은 같은 질의 안의 `elementId`만 쓴다.
- 같은 위치에 relation_id가 같은 서로 다른 관계가 있으면(유형이 다른 경우만 이론상 가능 — 유형별 고유 제약) 어느 쪽이 남는지가 구 코드와 다를 수 있다. 현재 데이터는 relation_id 260,691/260,691 고유, 관계 유형 HOLDS_SHARES 하나라 해당 없음.
- `_group_by_nodes`는 `slots` 키로 묶음 행과 구 경로 행을 구분한다. 기존 `test_paths_c1.py`(가짜 `_run`이 경로 행을 돌려줌)는 이 구분 덕에 고치지 않고 통과한다.
- B0는 `-I` 없이 `PYTHONPATH`로 HEAD 코드를 불러 측정했다(A1·A2는 `-I`). 측정 방식(표본·워밍업·3회·중앙값·p95)은 같다.
- 측정 뒤 `paths.py`에 한 변경은 모듈 docstring 2줄 추가와 줄바꿈 정규화(CRLF → LF, HEAD와 같은 LF)뿐이다(질의·로직 변경 없음, 비DB 재실행으로 확인).

## 10. 자원 사용 기록

- 7687(`docs/claude_gpt/2026-12-25_T-106_7687_notice.md`, READ만): 조회 17:41:50~18:20:31(기준 수·PROFILE·비교 조회. 조회는 18:10께 끝났는데 종료 줄을 늦게 썼다 — 오케스트레이터 지적), 조회 18:23:48~18:24:18(M1 골든), **측정 B0 18:53:49~19:00:17, A1 19:00:19~19:01:17, A2 19:01:17~19:02:13**, 조회 PROFILE·기준 수 재측정(종료 시 HOLDS_SHARES 260,691·Entity 68,940·제약 9·인덱스 16 불변), 조회 M2 골든(19:11). 시작·종료 짝 맞음.
- 7688(`2026-12-25_T-106_7688_notice.md`): 18:08:58~18:53:28. 시작 전 T-82a QA 7688(18:08:40 종료) 확인.
- 8010(`2026-12-25_T-106_8010_notice.md`): e2e용 기동 → 20 passed → 직접 띄운 PID만 종료, LISTEN 0.
- 12-26 재개 뒤 7687·7688·8010 사용 0(M2는 로그로 확인, 결과 불변 검사는 파일만 읽음).
- DART·data.go.kr·Anthropic 호출 0. 7687 쓰기 0, 인덱스·제약·설정·컨테이너 조작 0.

## 11. T-82a 영향

- T-82a는 12-26 현재 done(`fe3f9c2`, D-380, M2 27/27·M1 20/20). T-106 작업 트리 코드로 `--milestone M2` 1회(12-25 19:11, 7687 READ):
  `.venv/Scripts/python -m eval.cq_golden.run --milestone M2 --verified-receipts eval/cq_golden/receipts_verified.txt --verified-receipts eval/cq_golden/receipts_verified_m2.txt --report data/work/t106/cq_golden_m2.md` → **27/27 passed, 100.00%, exit 0**(리포트 PASS 27·FAIL 0). T-82a 보고 값(27/27)과 같다.
- M1 골든 20/20(7장). T-106은 `eval/**`를 고치지 않았다. `get_relations`·`get_financials` 등 service.py 함수 변경 0.
- 12-26 비DB 재실행(재부팅 뒤, 최종 코드): **1872 passed, 20 skipped, 1 xfailed, 실패 0**(로그 `data/work/t106/pytest_nondb.log`).

## 12. review 요청

완료 조건 1~9 충족(10 = qa-tester 몫). qa-tester 교차 QA(캔버스 9장: 사본 diff·독립 측정 1회·p95 재계산·우회 없음·R6 변이 확인·금지 위반 없음)를 요청한다. tasks.md 상태 변경은 pm 몫으로 두었다.
