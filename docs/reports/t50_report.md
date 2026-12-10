# T-50 SC-03 새 표본 채점

## 1. 공식 채점

고정 해소기 `0.2.3+ov.1368ddae+fz.master0.9/0.05`로 검수된 새 표본을 한 번 채점했다. **192/200 = 0.9600(96.00%), SC-03 95% 기준 충족.** 전체 200행에서 미검수 0, 판단 제외 0, 오답 8이다. Wilson 하한은 보조 수치다.

```text
.venv/Scripts/python -m kgraph.resolve.sc03 score --sheet eval/sc03/sc03_sheet_20261206_m2.csv
accuracy=0.96 judged=200 pass=True -> eval\sc03\sc03_sheet_20261206_m2_result.md
종료 코드 0
```

[공식 결과 Markdown](../../eval/sc03/sc03_sheet_20261206_m2_result.md) · [공식 결과 JSON](../../eval/sc03/sc03_sheet_20261206_m2_result.json)

## 2. 보조 수치

| 수치 | 점추정 | Wilson 95% 경계 |
|---|---:|---:|
| 전체 정확도 | 192/200 = 0.9600 | 하한 0.9231 |
| 해소 행 정밀도(EXACT·ALIAS·FUZZY) | 67/67 = 1.0000 | 하한 0.9458 |
| UNRESOLVED 놓침률 | 8/133 = 0.0602 | 상한 0.1142 |
| 표본 해소율 | 67/200 = 0.3350 | — |
| 모집단 해소율 | 15,870/47,461 = 0.3344 | — |

| 방법 | O | X |
|---|---:|---:|
| EXACT | 61 | 0 |
| ALIAS | 6 | 0 |
| FUZZY | 0 | 0 |
| UNRESOLVED | 125 | 8 |

| 후보 출처 | O | X |
|---|---:|---:|
| MASTER | 18 | 0 |
| DIRECTORY | 49 | 0 |
| 빈칸 | 125 | 8 |

## 3. 오답 행 관찰

8건 모두 해소 결과가 UNRESOLVED라 결과 entity ID와 이름은 비어 있다. 판정과 정답 번호는 사용자 시트의 값이다. 번호에 대응하는 표시명은 로컬 DART 이름표에서 읽었다.

| 행 | name_raw | name_clean | 해소 상세 | 사용자 기록 번호 및 로컬 표시명 | 관찰 유형 |
|---:|---|---|---|---|---|
| 11 | 소바젠 RCPS | 소바젠 RCPS | no_match | 01602452 소바젠 | RCPS 접미어 잔존 |
| 46 | NH Investment & Securities (H.K)Ltd. | NH Investment & Securities (H.K) Ltd | foreign | 00601809 WOORIINVESTMENT&SECURITIES(H.K.)LTD. | 외국 법인 표기 및 등록 상호 차이 |
| 49 | ㈜편안세상텔레콤 *1) (비상장) | (주)편안세상텔레콤 *1) | no_match | 01653951 편안세상텔레콤 | 각주 표기 잔존 |
| 92 | (주)우주에너테크(*) | (주)우주에너테크 | no_match | 정답 미상 | 원문의 괄호 주석은 제거됐고 정답 번호는 미기입 |
| 95 | TMVW MANUFACTURING CO., LTD. | TMVW MANUFACTURING CO., LTD. | foreign | 01654190 티피 | 영문 원문과 기록 번호의 표시명 차이 |
| 115 | ㈜케이박스 | (주)케이박스 | ambiguous | 01391699 케이박스 | 이름 후보 모호성 |
| 119 | 에이치에너지(주) | 에이치에너지(주) | ambiguous | 01718373 에이치에너지 | 이름 후보 모호성 |
| 189 | 링크플로우RCPS | 링크플로우RCPS | no_match | 01519611 링크플로우 | 붙여 쓴 RCPS 접미어 잔존 |

정답 번호가 기록된 X는 7건, 번호가 비어 있는 X는 1건(92행)이다. 46·95행의 표시명 차이에는 공시 당시 상호와 법인 동일성 확인이 필요하다.

## 4. 보정 후보

| 후보 | 관찰 행 | 보정 작업의 검증 |
|---|---|---|
| 증권 종류 및 각주 표기 정규화 | 11·49·189 | RCPS의 분리·붙임 및 각주 사례를 대조하고 정상 상호를 과도하게 자르지 않는지 확인 |
| 해외·영문 상호 및 법인 동일성 | 46·95 | 당시 상호와 공시 문맥을 확인한 뒤 근거가 있는 별칭 후보만 검토 |
| 동명 후보의 구분 | 115·119 | 법인 형태·공시 문맥을 이용해 후보를 가르는지, 오해소가 늘지 않는지 검증 |
| 정답 미상 근거 보강 | 92 | 법인 고유번호 및 출처 확인 뒤 정규화·별칭 후보 검토 |

후속 보정은 별도 작업이다. 이 8건을 보정 설계에 사용한 뒤 같은 표본으로 측정하는 값은 독립 추정이 아니므로 새 표본으로 검증한다.

## 5. 입력 경위와 해석 한계

- 검수자는 사용자 본인이다. 보조 도구 `scripts/sc03_corp_lookup.py`로 로컬 corpCode 이름을 검색했다. 도구는 판정하지 않는다.
- 사용자 편집이 한 칸 밀려 오케스트레이터가 사용자 승인 하에 59행을 원래 칸으로 옮겼다. 값은 바뀌지 않았다.
- (a) EXACT·ALIAS 빈칸 50행을 O로 대리 입력했다. 사용자 진술은 “눈으로 전부 확인했고 특이사항 행은 직접 수정, 나머지는 같은 회사”다. 개별 행 목록은 보존되지 않았다. 대상 범위는 EXACT·ALIAS 67행 중 90행을 제외한 66행이다.
- (b) UNRESOLVED 중 X와 출자사(`filer_id`) 번호가 잘못 기입된 32행을 사용자 지시로 O로 대리 입력했다. 사용자는 출자사와 출자받은 회사가 다름을 이해한 뒤 “해외 법인은 DART에 없다”고 판단했다. 행은 18·25·29·37·47·55·57·58·66·72·76·78·87·98·104·113·117·121·134·138·143·151·158·163·164·167·169·173·174·180·185·186이다.
- (c) UNRESOLVED 빈칸 81행을 사용자 지시로 O로 대리 입력했다. 첫 진술은 “남은 것들은 다 DART에 없다”였다. D-261 추가 진술은 “다 내가 확인했어. 근데 바꾸기 번거로우니까 일괄 처리해줘.”다. 사용자 개별 확인·오케스트레이터 입력 대리이며 **사용자 진술 기반, 별도 재확인 없음**이다. 행은 6·12·16·19·21·22·23·24·28·30·31·32·33·34·35·39·40·43·44·56·61·62·63·64·73·77·79·80·81·82·83·86·88·89·91·93·94·96·97·100·108·109·112·114·116·118·122·124·126·127·128·129·132·137·141·145·146·148·150·152·153·154·159·160·161·166·168·170·172·176·177·181·182·183·184·188·190·191·193·194·196이다.
- 사용자는 나머지 EXACT·ALIAS O 17행(90행 포함), UNRESOLVED O 12행과 X 8행을 직접 입력했다. 22:53~22:56 저장 시 90행(EXACT)은 X와 해소 번호 간 모순을 O·번호 비움으로, 54행(ALIAS)은 O를 유지하며 해소 결과와 같은 번호를 비우는 방식으로 직접 수정했다. 두 수정은 대리 처리 필터 대상이 아니다.
- 오케스트레이터는 개별 판정을 하지 않았다. (b)·(c) 행 목록은 pm이 중간 백업과 대조해 얻었다. D-261 확인 뒤 시트는 변경되지 않았다.

| 입력 경로 | 행 | O | X | 정확도 | UNRESOLVED 놓침률 |
|---|---:|---:|---:|---:|---:|
| 사용자 직접 입력 | 37 | 29 | 8 | 0.7838 | 8/20 = 0.4000 |
| 대리 (a) EXACT·ALIAS | 50 | 50 | 0 | 1.0000 | 해당 없음 |
| 대리 (b) UNRESOLVED 정정 | 32 | 32 | 0 | 1.0000 | 0.0000 |
| 대리 (c) UNRESOLVED 빈칸 | 81 | 81 | 0 | 1.0000 | 0.0000 |
| 대리 합계 | 163 | 163 | 0 | 1.0000 | 0/113 = 0.0000 |

사용자 직접 입력과 대리 입력은 무작위 교환 가능한 하위 표본이 아니다. 입력 경로별 판정 분포가 달라 놓침률은 과소 추정될 수 있다.

| 민감도 시나리오 | 정확도 |
|---|---:|
| 대리 O 2건이 X로 바뀐다는 가정 | 190/200 = 0.9500 |
| 대리 O 3건이 X로 바뀐다는 가정 | 189/200 = 0.9450 |
| (c) 81행에 직접 입력 UNRESOLVED의 X 비율 0.4000을 적용한다는 가정 | (192 − 32.4000)/200 = 0.7980 |

기준 미달이 되는 최소 변화는 3건이다. 마지막 행은 기대 오답 수를 사용한 가정상의 참고값이다. 공식값 0.9600과 사용자 판정은 그대로다.

## 6. M1 대비

| 측정 | 해소기 | 표본 정확도 | 표본 해소율 |
|---|---|---:|---:|
| M1 원측정(D-151) | 0.2.2 | 188/200 = 0.9400 | 79/200 = 0.3950 |
| M2 새 표본 | 0.2.3 | 192/200 = 0.9600 | 67/200 = 0.3350 |

표본과 해소기 버전이 다르므로 이 차이를 해소기 개선 효과로 해석할 수 없다.

## 7. 검증 및 재현

- 해소기 테스트 `pytest -q tests/resolve -m "not neo4j and not live" -p no:cacheprovider` → 198 passed·실패 0.
- 비밀값 검사 `pytest -q tests/common/test_config_qa.py -m "not neo4j and not live" -p no:cacheprovider` → 56 passed·실패 0.
- 10일차 인계 기준선 재확인 `pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 1,210 passed·11 skipped·280 deselected·실패 0. 작업 트리에 QA 대기 중인 T-66·T-73 변경 포함.
- 시트 전후 MD5 `d9f6d8d9…`, 커밋의 LF 정규화본 `d7458c44…`. 메타 `81f188f1…`.
- 보조 계산 명령은 다음 코드를 프로젝트 Python의 표준입력에 한 번 전달했다. 주요 출력은 2·5절에 있다.

```python
import csv, json, hashlib, subprocess
from collections import Counter
from pathlib import Path
from kgraph.resolve.sc03 import wilson_lower
sheet = Path("eval/sc03/sc03_sheet_20261206_m2.csv")
with sheet.open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
meta = json.loads(sheet.with_suffix(".meta.json").read_text(encoding="utf-8"))
canvas = Path("docs/specs/T-50.md").read_text(encoding="utf-8")
proxy = {key: set(next(s for s in canvas.splitlines() if s.strip().startswith(f"- ({key}) ")).rsplit(": ",1)[1].rstrip(".").split(chr(183))) for key in "bc"}
def ox(items):
    c = Counter(r["verdict"] for r in items)
    return c["O"], c["X"]
for field in ("method", "candidate_source"):
    for label in sorted({r[field] for r in rows}):
        print(field, repr(label), ox(r for r in rows if r[field] == label))
for key, ids in proxy.items():
    print(key, len(ids), ox(r for r in rows if r["sheet_no"] in ids))
m = {"EXACT", "ALIAS", "FUZZY"}
u = [r for r in rows if r["method"] == "UNRESOLVED"]
o,x = ox(rows)
ro,rx = ox(r for r in rows if r["method"] in m)
uo,ux = ox(u)
do,dx = ox(r for r in u if r["sheet_no"] not in proxy["b"] | proxy["c"])
p = sum(meta["population_methods"][k] for k in m)
print(f"Wilson overall {wilson_lower(o,o+x):.4f}; resolved {ro/(ro+rx):.4f} lower {wilson_lower(ro,ro+rx):.4f}")
print(f"UNRESOLVED {ux/(uo+ux):.4f} upper {1-wilson_lower(uo,uo+ux):.4f}")
print(f"resolution {p}/{meta['population_size']}={p/meta['population_size']:.4f}; sheet {ro+rx}/{len(rows)}={(ro+rx)/len(rows):.4f}")
direct_o = ro-50+do
print(f"direct {direct_o} O {dx} X accuracy {direct_o/(direct_o+dx):.4f}; direct UNR {do} O {dx} X miss {dx/(do+dx):.4f}")
k = next(k for k in range(o+1) if 100*(o-k)<95*(o+x))
expected = len(proxy["c"])*dx/(do+dx)
print(f"minimum k {k}; conditional expected errors {expected:.4f}; accuracy {(o-expected)/(o+x):.4f}")
wrong = [r for r in rows if r["verdict"] == "X"]
ids = {r["correct_entity_id"] for r in wrong}
with Path("data/normalized/entities/dart_directory.jsonl").open(encoding="utf-8") as stream:
    names = {e["entity_id"]: e["name_ko"] for e in map(json.loads, stream) if e["entity_id"] in ids}
for r in wrong:
    print(json.dumps([r[k] for k in ("sheet_no","name_raw","name_clean","method","detail","correct_entity_id")]+[names.get(r["correct_entity_id"],"")],ensure_ascii=False))
for path in (sheet, sheet.with_suffix(".meta.json")):
    print(path.name, hashlib.md5(path.read_bytes()).hexdigest()[:8])
print("git sheet", hashlib.md5(subprocess.check_output(["git","show",f"283d545:{sheet.as_posix()}"])).hexdigest()[:8])
```
