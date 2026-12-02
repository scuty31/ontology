# T-30 보고서 — F-08 실데이터 해소 실행·튜닝, SC-03 검수 시트

- 작성: programmer(opus), 2026-12-02 (2일차 세션). 상태 `review`
- 기준 코드: 1b46c24(T-20a) + 이 작업의 변경(3장). DART 호출 0(`data/cache/dart_usage.json` 2026-12-02 = 11,941, 실행 전후 같음), Neo4j 사용 안 함
- 입력(읽기만): `data/normalized/raw_relations/ownership_2025.jsonl` 48,857행(md5 aa79a718…), `ownership_2022.jsonl` 50,447행(md5 9cb36f38…), `entities/dart_master.jsonl` 4,023, corpCode ZIP `bf21a9e8….zip`(이름표 120,112)

## 1. 실행 명령

```
# 정식(기본값: 이름표 켬, share_class_from_name 켬, fuzzy pool master, PER 분리 켬)
.venv/Scripts/python -m kgraph.resolve --in data/normalized/raw_relations --out data/normalized
# 참고 수치(master만) — 별도 경로
.venv/Scripts/python -m kgraph.resolve --in data/normalized/raw_relations --out data/work/t30_no_directory --no-directory
# 진단(합산 없음) — 종료 코드 2 예상
.venv/Scripts/python -m kgraph.resolve --in data/normalized/raw_relations --out data/work/t30_dup_error --dup-rule error
# 연도별 수치(스크래치, 파일 1개씩): --in .../ownership_{2025,2022}.jsonl [--no-directory]
# SC-03 시트
.venv/Scripts/python -m kgraph.resolve.sc03 make --report data/normalized/resolve_report.csv --out eval/sc03
```

해소기 버전: **`0.2.1+ov.cd872d26+fz.master0.9/0.05`**

정식 산출물(`data/normalized/`): `relations/ownership_{2025,2022}.jsonl`, `evidence/ownership_{2025,2022}.jsonl`, `entities/unresolved.jsonl`(UNR+PER 45,409), `entities/dart_directory.jsonl`(8,015), `resolve_report.csv`(77,744행, candidate_source 열), `resolve_summary.{json,md}`, `resolve_merged.csv`, `resolve_self_loops.csv`, `resolve_exact_duplicates.csv`, `resolve_person_groups.csv`.

## 2. 수치

### 2.1 관계·중복

| 항목 | 정식(이름표 포함) | --no-directory |
|---|---:|---:|
| RawRelation 입력 | 99,304 | 99,304 |
| 출력 Relation (FY2025 / FY2022) | 98,911 (48,669 / 50,242) | 98,934 (48,673 / 50,261) |
| **합산 후 relation_id 중복**(연도별 파일 각각 + 파일 간) | **0** | **0** |
| 합산 그룹 / 합친 원천 행 | 190 / 388 | 169 / 344 |
| 지분율 이상치 | 13 (otr max 12, hyslr cap 1) | 13 |
| 완전 중복으로 버린 행 | 10 (FY2025 4, FY2022 6) | 10 |
| 자기 루프 제거 | 185 (FY2025 98, FY2022 87) | 185 |
| 신규 UNR·PER / 이름표 엔터티 | 45,409 / 8,015 | 53,729 / 0 |

- `--dup-rule error`: 첫 파일 ownership_2022에서 **중복 relation_id 107개·219행**으로 종료 코드 2(의도된 진단). 행 목록 `data/work/t30_dup_error/resolve_duplicates.csv`.
- 자기 루프 185건 중 161+4건은 최대주주현황의 자기주식 행(보유자 = 제출회사)이다. 나머지 타법인출자 행은 4장 한계 2를 보라.

### 2.2 해소율 (끝점 가중, 분모 = PERSON 제외) — SC-03 주 수치 = 이름표 포함

| 범위 | 실행 | EXACT | ALIAS | FUZZY | UNR | 해소율 | MASTER | DIRECTORY |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 타법인출자 피출자(dst) 전체 | **정식** | 20,134 | 1,363 | 5 | 40,591 | **34.63%** | 8.75% | 25.87% |
| | no-dir | 4,642 | 882 | 7 | 56,562 | 8.91% | 8.91% | - |
| 최대주주 주주(src, 법인) | 정식 | 4,533 | 175 | 0 | 1,909 | 71.15% | 33.29% | 37.86% |
| | no-dir | 2,034 | 194 | 7 | 4,382 | 33.78% | 33.78% | - |
| 원문명 전체(CORP_CODE 제외) | 정식 | 24,667 | 1,538 | 5 | 42,500 | 38.15% | 11.12% | 27.02% |
| | no-dir | 6,676 | 1,076 | 14 | 60,944 | 11.30% | 11.30% | - |

이름 단위(고유 제출회사·원문명): 피출자 33.49%(정식) / 8.91%(no-dir). PERSON 끝점 30,584.

연도별(파일 단독 실행):

| 연도 | 피출자 끝점 | 피출자 해소율 정식 (MASTER / DIRECTORY) | no-dir | 최대주주 법인 정식 / no-dir | 원문명 전체 정식 / no-dir |
|---|---:|---:|---:|---:|---:|
| FY2025 | 29,942 | 34.77% (9.31 / 25.46) | 9.43% | 72.22% / 34.68% | 38.55% / 11.98% |
| FY2022 | 32,151 | 34.50% (8.24 / 26.25) | 8.42% | 70.05% / 32.84% | 37.77% / 10.66% |

- T-16 표본(43.65%)보다 낮다. 표본은 대형 그룹사 비중이 높았고, 전체에는 투자조합·펀드·공제조합·해외 법인(foreign 7,984 + latin_only 2,401 이름)처럼 DART 고유번호가 없는 피출자가 많다. UNR 상위 이름은 공제조합(전문건설·전기공사·소프트웨어 등 60여 사가 공통 출자)이다.
- FUZZY 5건 모두 master(D-76).
- 피출자 detail 상위: no_match 20.6천, foreign 8.0천, latin_only 2.4천, ambiguous 830(동명 후보 여러 개, 상장 1개 규칙으로도 못 고른 것), tiebreak_listed 462, paren_dropped 344.

### 2.3 재확인 (pm 지시 ⑧)

- **`same_person_indistinct`: FY2025 1 · FY2022 5 = architect 수치(1·5)와 일치.** 목록: 김종하(00152880), 황해령(00549925, 3행 COMMON/OTHER/OTHER), 김정은(00807555), **박상준(01199727, 원문 "박상준(72년생)"/"박상준(60년생)")**, 이미란(01335851), 이옥경(01649204, FY2025). 박상준은 원문 괄호의 출생연도로 보아 **서로 다른 2명이 1명으로 합쳐진 것**이다(5장 요청 1). split 5(FY2025 3·FY2022 2), same_person 365.
- **완전 중복 제거 10행 중 값이 있는 행은 1행**: 강윤근 → 코나솔(hyslr, 20230321001547, 24.6% / 1,432,668주). 나머지 9행은 지분율·주식수·장부가가 0 또는 None(NH투자증권→루닛 보통주, SYTS 2, 신한은행 2, 대신증권 0/0/0 3, HLB→HLB뉴로토브). T-20a 한계 1의 예상과 같다 — T-35(b) 다이제스트 재검토 근거.
- **지분율 이상치 13건**(`resolve_merged.csv` kind≠merge): otr 합>100 → 최댓값 12건 — 00101628→01165632 [32,90]→90, 00113058→00135917 [51,100]·[51.36,100]→100, 00171265→00154842(파라다이스호텔부산) [69.52,100]→100 ×2, 00362858→01167630(북팔) [93.92,71.43]→93.92, 00365989→01489949 [32,100]·[74,100]→100, 00123772→01642335 [14.2,95]→95, 00127158→00808068 [100,37.2]→100, 00525642→01245062 [9.22,100]→100, 01513699→UNR:7dd8d0052bad [83.91,64.07]→83.91; hyslr 100 상한 1건 — 00382199→00138321 [100,100]→100.

## 3. 변경 내용

### 3.1 `config/alias_overrides.csv` 보정 31행 추가(모두 전역, 각 행 note에 근거) — 구상호·약칭 23(종목코드 근거 21 + 이름표 유일 후보 2: 현대오일뱅크·JTBC), 해외 종속법인 UNRESOLVED 7, UNR 철자 변형 1

근거 기준: 종목코드가 같은 master 엔터티의 현재 이름(구상호), 또는 이름표의 유일 후보, 또는 원문 괄호의 해외 표기.

| 원문 키 | → | 근거 |
|---|---|---|
| 쌍용자동차 | 00138242 케이지모빌리티 | 종목코드 003620. FY2022 23개 제출회사 |
| KT | 00190321 (주)케이티 | 030200. 영문 전용이라 규칙상 미해소였음 |
| DGB금융지주 | 00878915 아이엠금융지주 | 139130 |
| 한국조선해양 | 00164830 | 009540 |
| HDC현대산업개발 | 01310269 아이파크현대산업개발 | 294870 |
| 현대오일뱅크 | 00105174 에이치디현대오일뱅크(이름표) | 이름표 유일 후보 |
| 한국전력 | 00159193 한국전력공사 | 015760 |
| 포스코케미칼 | 00155276 포스코퓨처엠 | 003670 |
| 현대차 | 00164742 현대자동차 | 005380 |
| 엔씨소프트 | 00261443 (주)엔씨 | 036570 |
| 현대미포조선 | 00164609 에이치디현대미포 | 010620 |
| 다올인베스트먼트 | 00682992 우리벤처파트너스 | 298870 |
| 나이스홀딩스 | 00158316 NICE홀딩스 | 034310 |
| APS홀딩스 | 00296078 에이피에스 | 054620 |
| 티웨이항공 | 00671376 트리니티항공 | 091810 |
| 효성첨단소재 | 01316254 에이치에스효성첨단소재 | 298050 |
| 삼성엔지니어링 | 00126308 삼성이앤에이 | 028050 |
| 대우조선해양 | 00111704 한화오션 | 042660 |
| 일진머티리얼즈 | 00113997 롯데에너지머티리얼즈 | 020150 |
| 한글과컴퓨터 | 00204262 (주)한컴 | 030520 |
| 지니뮤직 | 00223762 케이티지니뮤직 | 043610 |
| 신한금융지주 | 00382199 신한금융지주회사 | 055550(FUZZY 0.75 미달) |
| JTBC | 00922702 제이티비씨(이름표) | 이름표 유일 후보 |
| 강남제비스코(곤산), STX(대련)엔진, 에스디생명공학(일본법인), 세운메디칼유한책임회사(SEWOON MEDICAL VINA CO.,LTD.) | UNRESOLVED | 해외 종속법인. 괄호 뗀 이름으로 제출회사 자신에 해소돼 자기 루프로 버려지던 행 |
| OJC/USC/UHC(해외,종속회사) | UNRESOLVED | 원문에 해외 명시. 이름표의 국내 동명사로 오해소되던 행 |
| 한국비지니스금융대부 | UNR:a19a7a1576e7 | 철자 변형을 정리명 UNR(한국비즈니스금융대부)로 합침 |

효과(보정 전 → 후, 정식): 피출자 ALIAS 끝점 1,242 → 1,363, 해소율 34.43% → 34.63%, 자기 루프 189 → 185(해외 종속법인 6건 복구, 구상호 보정으로 생긴 자기주식 자기 루프 2건 — 현대미포조선·티웨이항공 — 추가).

### 3.2 코드(F-08 소유 경로만)

- `src/kgraph/resolve/resolver.py`: `RESOLVER_VERSION` 0.2.0 → **0.2.1**. `Resolver(..., unknown_override="error"|"skip")` 추가(기본 error). skip이면 후보 풀에 없는 ID를 가리키는 보정 행을 건너뛰고 `skipped_overrides`에 남긴다. 이유: 이름표 ID 보정 행(현대오일뱅크, JTBC)이 있으면 `--no-directory` 실행이 "알 수 없는 entity_id"로 실패했다. **기본 모드 해소 결과는 바뀌지 않는다.**
- `src/kgraph/resolve/__main__.py`: `--no-directory`일 때 skip, 경고 로그, 메타에 `no_directory`·`skipped_overrides` 기록.
- `tests/resolve/test_t30.py`(새 파일, 5개): 실제 보정 파일 형식(열 수, ID 형식, note 10자 이상, 키 중복 없음), 구상호 보정(형태·각주 변형 포함), 해외 종속법인 차단으로 자기 루프가 생기지 않음, UNR 철자 변형 합침, unknown_override error/skip, CLI `--no-directory` + 이름표 ID 보정 행.

테스트(실제 출력):
```
.venv/Scripts/python -m pytest -q tests/resolve tests/common -m "not neo4j and not live" -p no:cacheprovider
399 passed in 4.89s
```
(T-20a 394 → 399, 기존 테스트 수정 없음)

## 4. SC-03 검수 시트

- 경로: `eval/sc03/sc03_sheet_20261202.csv`(utf-8-sig, 200행) + `eval/sc03/sc03_sheet_20261202.meta.json`. `eval/`는 gitignore 대상이 아니다
- 해소기 버전 `0.2.1+ov.cd872d26+fz.master0.9/0.05`, 생성 `2026-12-02T12:29:38+00:00`, 시드 20261202
- 모집단 = 타법인출자 피출자 고유 (제출회사, 원문명) 47,836. 출처: DIRECTORY 11,826 / MASTER 4,191 / 빈칸 31,819. 표본: 49 / 18 / 133. **DIRECTORY 비율 모집단 0.2472, 시트 0.2450(차이 0.2%p, 기준 ±5%p)**. 표본의 방법: EXACT 65, ALIAS 2, UNRESOLVED 133
- 열: 원문명·정리명·해소 결과(ID·이름·시장)·방법·detail·점수·후보·candidate_source·foreign_like·관계 수·DART 링크·verdict/correct_entity_id/reviewer_note(입력 열)·해소기 버전·생성일·두 비율
- **D-40과 pm 지시 ⑦의 시점 차이**: D-40은 T-31 PASS 후 생성, ⑦은 T-30에서 생성하라고 한다. ⑦을 따라 생성했다. 시트는 결정론적(같은 리포트 + 시드 → 같은 시트)이라, T-31에서 해소기가 바뀌지 않으면 이 시트가 그대로 최종본이다. **사용자 배포(T-32)는 T-31 PASS 뒤에 할 것.** T-31에서 해소기나 보정 파일이 바뀌면 정식 해소를 다시 실행하고 새 `--stem`으로 시트를 다시 만든다(`write_sheet`는 기존 파일을 덮어쓰지 않는다).

## 5. 요청·한계

요청
1. **architect(규칙 2.6-3)**: 동명이인 분리키에 원문 괄호의 출생연도 표기("(72년생)")를 넣을지 결정해 달라. 지금 `person_name(core)`가 설명 괄호를 떼서 박상준 2명이 1명으로 합쳐진다(1그룹). 보정 파일로도 막을 수 있지만 PER ID 공식에 관한 것이라 임의로 하지 않았다.
2. 스키마 변경 요청 없음. 인터페이스는 추가만 했다(`Resolver.unknown_override`·`skipped_overrides`, 메타 키 2개).

한계
1. **이름 이력 없음(D-76 조건 6)**: 이름표·master가 현재 이름 기준이다. 구상호는 위 보정으로 큰 것만 메웠고, 나머지는 UNR로 남는다. 반대 방향 오매칭 실례: 00116824(종목코드 000640, 현재 이름 "동아제약(주)")의 FY2022/FY2025 자기 출자 행 "동아제약"이 자기 루프로 버려졌다. 다른 제출회사의 FY2022 "동아제약"도 이 상장사로 해소됐을 수 있다. "컬러레이홀딩스"·"(주)에이치에스애드(비상장)"·"네오이뮨텍 유한회사"(제출회사 자신으로 해소된 자기 루프)도 같은 유형으로 보인다. 오프라인으로는 확인할 수 없어 T-32 검수에 맡긴다.
2. ambiguous 830 피출자 이름(예: 현대엔지니어링 후보 3개, 경남기업 2개)은 오프라인 근거(종목코드 등)가 없어 보정하지 않았다.
3. UNR ID로 가는 보정(한국비지니스금융대부)은 리포트에서 method=ALIAS, candidate_source 빈칸이라 해소율 집계의 "OTHER"에 3끝점(0.0%)으로 잡힌다. 실제로는 미해소다. 영향 0.01%p 미만.
4. corpCode 이름표는 법인 형태(유한회사·합자회사·재단법인)를 떼고 저장되어 있어, 형태 불일치로 오매칭을 거를 수 없다(예: "네오이뮨텍 유한회사").

## 6. T-31 QA가 확인할 점

- 1장 명령으로 2.1·2.2 수치 재현(정식 98,911관계, 피출자 34.63%, no-dir 8.91%, 중복 0, `--dup-rule error` 107 ids/219행·종료 코드 2), 연도별 indistinct 1·5
- `relations/*.jsonl` relation_id 유일, `dart_directory.jsonl`에 master ID 0, FUZZY entity_id 전부 master
- 보정 31행의 근거(종목코드 일치)를 표본으로 확인, 해외 종속법인 7행이 UNR로 남는지
- `--no-directory`에서 보정 2행 건너뜀 경고와 메타 `skipped_overrides`
- SC-03 시트: 200행, 두 비율, 버전·생성일, 같은 리포트·시드로 다시 만들면 같은 시트인지(`--stem` 다르게), 가짜 verdict로 `sc03 score` 동작
- 박상준(01199727) 합산 건 판단(5장 요청 1)

## 7. 변경·생성 파일

- 수정: `config/alias_overrides.csv`(+31행), `src/kgraph/resolve/resolver.py`, `src/kgraph/resolve/__main__.py`, `docs/tasks.md`(T-30 행)
- 생성: `tests/resolve/test_t30.py`, `docs/reports/t30_report.md`, `eval/sc03/sc03_sheet_20261202.csv`·`.meta.json`
- 데이터(gitignore): `data/normalized/{relations,evidence}/ownership_{2025,2022}.jsonl`, `data/normalized/entities/{unresolved,dart_directory}.jsonl`, `data/normalized/resolve_*`, `data/work/t30_no_directory/`, `data/work/t30_dup_error/`(+ `.log`)

## 8. D-87 반영 (T-31 PASS 후속, 2026-12-02)

- 근거: `docs/decisions.md` D-87, `ontology/neo4j_mapping.md` 2.6-3(v0.1.2 보완). 해소기 **0.2.1 → 0.2.2**(`0.2.2+ov.cd872d26+fz.master0.9/0.05`), 보정 파일 변경 없음
- 코드:
  - `names.py`: `CleanName.births`·`birth_tag`를 추가했다. 괄호 내용(공백 제거)이 `(?:19|20)\d{2}([.-/]\d{1,2}){0,2}(년생|년|생)?` 또는 `\d{2}(년생|년|생)` 꼴일 때만 담는다. main·core는 그대로다.
  - `relations.py` `split_same_name_persons`: 비교 조합의 각주 자리에 `|출생`을 덧붙인다(출생 표기가 있을 때만). 이름키는 `정리명#relate|각주|출생`이다. 출생 표기가 없으면 `|`를 붙이지 않아 기존 분리 PER ID 5개가 그대로다. 기본 이름키와 `make_person_id`는 바꾸지 않았다.
  - `resolver.py`: 버전 문자열만 바꿨다. 분리는 `relations.py`에 있다.
- 테스트(`tests/resolve/test_t30.py` +7): 출생 표기 추출 11가지(72년생·1972년생·1972.03·1972·60년 = 추출 / 한자·로마자·본명·(등기)·(36)·(前 대표) = 빈칸), 01199727 박상준 72년생/60년생이 2명으로 나뉨(이름키 `박상준#특수관계인||72년생`), 한자·로마자·본명·(등기) 4종은 분리 안 됨 + 기본 이름키, 출생 표기 없는 기존 분리 ID 불변.
  `.venv/Scripts/python -m pytest -q tests/resolve tests/common -m "not neo4j and not live" -p no:cacheprovider` → **435 passed**(resolve 180 + common 255. resolve 수에는 T-31 QA가 추가한 테스트가 포함됨)
- 실데이터 재생성(같은 기본 옵션, DART 0 — 사용량 11,941 불변):
  - **FY2022(파일 단독 기준) same_person_indistinct 5 → 4, split 2 → 3.** FY2025는 1 / 3으로 그대로다. 전체 기준으로는 indistinct 6 → 5, split 5 → 6. 01199727 그룹 combos는 `관계회사임원||72년생`·`관계회사임원||60년생`이고 PER:60e017b964b0·PER:be7b7c621f11이 됐다.
  - 차이(md5 전후 비교):

    | 산출물 | 전 → 후 |
    |---|---|
    | `relations/ownership_2022.jsonl` | 50,242 → 50,243. 없어진 1행 = 합산 관계 rel:7bff4a3dbe267dd2(PER:296296e2c1a1, 0.26, source_row_count 2). 새로 생긴 2행 = rel:9f8f8cee8e6d04fb(0.2)·rel:f91feeb601d4720a(0.06) |
    | `entities/unresolved.jsonl` | 45,409 → 45,411. PER 2개 추가. 기존 PER:296296e2c1a1은 남고 그 줄 내용만 바뀜 |
    | `resolve_report.csv` | 77,744행 그대로. 해소기 버전 열을 빼면 차이 4행(박상준 2행의 entity_id·detail=person_split) |
    | `resolve_merged.csv` | 합산 그룹 190 → 189, 합친 원천 행 388 → 386 |
    | `resolve_person_groups.csv` | 해당 그룹의 decision이 split으로 바뀜 |
    | meta | relations 98,911 → 98,912 |
    | 그 밖 | **md5 동일**: `relations/ownership_2025.jsonl`, `evidence/*`, `dart_directory.jsonl`(8,015), `resolve_self_loops.csv`, `resolve_exact_duplicates.csv`. 해소율 수치(2장)도 변화 없다 — PERSON은 분모 밖이다 |

  - 참고 `--no-directory`도 0.2.2로 다시 실행했다(`data/work/t30_no_directory/`, 98,934 → 98,935관계).
- **SC-03 시트: 그대로 둔다.** 0.2.2 리포트로 같은 시드의 시트를 스크래치에 다시 만들어 비교했다. 해소기 버전·생성일 열을 빼면 **200행이 완전히 같다**. 모집단(타법인출자 피출자)은 바뀐 최대주주 개인 행과 겹치지 않는다. 그래서 `eval/sc03/sc03_sheet_20261202.csv`(버전 열 0.2.1)를 유지한다. 0.2.1과 0.2.2의 차이는 최대주주현황 PER 분리 1그룹뿐이라 검수 대상 행에는 영향이 없다.
- 정정: 3.1 보정 건수 표기를 "구상호·약칭 23 = 종목코드 근거 21 + 이름표 유일 후보 2"로 고쳤다(T-31 지적).

## 9. T-30a — SC-03 시트 0.2.2 재생성 (D-88, 2026-12-02)

- 명령: `.venv/Scripts/python -m kgraph.resolve.sc03 make --report data/normalized/resolve_report.csv --out eval/sc03 --stem sc03_sheet_20261202_v022`(n 200, 시드 20261202). 결과: `eval/sc03/sc03_sheet_20261202_v022.csv`(utf-8-sig BOM 확인)·`.meta.json`. 200행, 모집단 47,836, resolver_version `0.2.2+ov.cd872d26+fz.master0.9/0.05`, 생성 2026-12-02T13:07:29+00:00, DIRECTORY 비율 모집단 0.2472 / 시트 0.2450(차이 0.2%p, 기준 ±5%p 안).
- 동일성: 두 시트를 csv.DictReader로 읽고 `resolver_version`·`generated_at` 열을 뺀 행 목록을 비교 → **200행 완전 동일**.
- 0.2.1 시트 `sc03_sheet_20261202.csv`는 지우지 않았다. 그 meta.json에 `superseded_by` 키를 추가했다. **T-32 검수는 v022 시트로 한다.**
