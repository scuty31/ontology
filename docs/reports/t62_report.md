# T-62 보고서 — F-00 `data_api_key` + F-07 1단계(공정위 기업집단포털 API 탐색)

작성: programmer(Claude sonnet), 2026-12-07. 상태 요청: `review`.

## 1. 실행 기록
- 인증: **4개 API 모두 인증 성공**(키 인식 `SET`). 인증 오류 0건(탐색 중). 
- 오늘 data.go.kr 호출 수(`data/raw/ftc/ftc_usage.json`): **12회**(상한 40). 시작 0.

| # | API | 호출 | 비고 |
|---|---|---|---|
| 1 | 15091910 publicYmList | 1 | numOfRows=100, 44건 전부 1페이지 |
| 2 | 15091886 appnGroupSttusList | 2(+1) | 202605 102개 집단 2페이지, 1997 25개 1페이지 |
| 3 | 15091894 affiliationCompSttusList | 4 | SK(151사, 2페이지)·에쓰-오일(2사, 1페이지)·집단코드 없이 1페이지(numOfRows=10)·numOfRows=1000 한도 확인 1회 |
| 4 | 15093659 tyAssetsRentDelngDtlsList | 1 | 202605 기간 |
| 5 | 오류 응답 형식 확인 | 2 | 가짜 키 1(게이트웨이 오류 형식)·`presentnYear` 누락 1(기관 오류 형식). 둘 다 `ftc_usage.json`에 포함 |

합계 12. 탐색 실행 로그: `data/work/t62/probe_summary.json`(탐색 CLI 1회, usage 1→9, 이후 오류 형식 2회·numOfRows 확인 1회 추가 = 12). 개발계정 일 트래픽 한도: 각 상세 페이지에 **10,000**(운영계정은 활용사례 등록 시 증설 신청) 표기.
- 키 이름·필드: `DATA_API_KEY` / `data_api_key`(config.py 1줄).

## 2. 엔드포인트·파라미터 (출처: data.go.kr 각 API 상세 페이지 공개 활용명세, 2026-12-07 조회)
공통: `https://apis.data.go.kr/1130000/{서비스}/{오퍼레이션}` GET, 인증 파라미터 `ServiceKey`(15093659 명세는 `serviceKey` 표기 — 어느 쪽이든 동작 확인은 `ServiceKey`로만 함), 응답 XML(실측 기본값. JSON 파라미터는 명세에 없음).

| ID | 요청주소 | 파라미터 |
|---|---|---|
| 15091910 | `.../publicYmList/publicYmListApi` | pageNo·numOfRows 필수, `jobSeCode`(0001 지정/0003 지주)·`presentnYear` 선택 |
| 15091886 | `.../appnGroupSttusList/appnGroupSttusListApi` | pageNo·numOfRows·**`presentnYear`(6자리, 필수)** |
| 15091894 | `.../affiliationCompSttusList/affiliationCompSttusListApi` (명세 swagger 경로, `.do` 없이 동작) | pageNo·numOfRows·`presentnYear` 필수, `unityGrupCode`·`jurirno`·`bizrno` 선택 |
| 15093659 | `.../tyAssetsRentDelngDtlsList/tyAssetsRentDelngDtlsListApi` | pageNo·numOfRows 필수, `pdBeginPresentnYm`·`pdEndPresentnYm`·`unityGrupCode`·`bizrno`·`jurirno` 선택 |

실측 사항: `numOfRows=1000` 정상 처리(1000건 반환, 상한은 미확인). 오류 응답 두 종류:
- 게이트웨이(HTTP 403): `<OpenAPI_ServiceResponse><cmmMsgHeader><errMsg>SERVICE_KEY_IS_NOT_REGISTERED_ERROR</errMsg><returnAuthMsg>한글설명</returnAuthMsg><returnReasonCode>30</returnReasonCode>` (코드명은 `errMsg`, 한글 설명이 `returnAuthMsg`)
- 기관(HTTP 200): `<{서비스}><resultCode>97</resultCode><resultMsg>presentnYear ::: null :::not current!!</resultMsg>` (필수 파라미터 누락). 정상은 `resultCode`=`00`, `resultMsg`=`SUCCESS`.
응답 구조: 루트 아래 `numOfRows·pageNo·resultCode·resultMsg·totalCount`와 항목 요소 반복(평면, `items` 래퍼 없음).

## 3. 오퍼레이션별 응답 필드 (실측, 채움률 = 비어 있지 않은 건수/전체)
- **publicYmList**: `othbcYm`·`jobSeCode` (44/44).
- **appnGroupSttusList**(항목 `appnGroupSttus`): `unityGrupNm`·`unityGrupCode`(예 K1000032)·`smerNm`(동일인)·`repreCmpny`·`sumCmpnyCo`·`invstmntLmtt`(집단 구분)·`entrprsCl`. 202605: 102/102 전부 채움. **1997: `smerNm` 0/25, `repreCmpny` 16/25**(과거 년월은 동일인이 비어 있음).
- **affiliationCompSttusList**(항목 `affiliationCompSttus`): `entrprsNm`·`jurirno`·`bizrno`·`rprsntvNm`·`fondDe`·`grinil`·`indutyNm`·`indutyCode`·`ordtmEmplyCo`; 집단코드 없이 부르면 `unityGrupNm` 추가(집단 **코드**는 없음). SK 151/151·에쓰-오일 2/2·무집단 10/10 전 필드 채움.
- **tyAssetsRentDelngDtlsList**(15093659): `unityGrupNm`·`entrprsNm`·`jurirno`·`psitnCmpnyChangeSeCode`(0001 편입/0002 제외/0003 유예)·`exclDe`·`exclPrvonshCode`·`exclTrgetJobCode`(편입·유예 시 `incrprDe`·`incrprPrvonshCode`·`postpne*` 필드는 명세상 존재). 202605 기간 50건(처음 10건 확인, 모두 제외 0002).

## 4. 법인등록번호·사업자등록번호·R9 대조
- **소속회사 응답에 법인등록번호 있음**: 필드명 **`jurirno`**(13자리 숫자, 하이픈 없음), 사업자등록번호 **`bizrno`**(10자리). 채움률 **100%**(SK 151/151, 에쓰-오일 2/2, 무집단 10/10, numOfRows=1000 응답 1000/1000). (명세 swagger는 "요청시 법인등록번호가 없을 때만 제공"으로 적혀 있으나 실측은 집단코드 지정 여부와 무관하게 항상 채워짐.) 집단 목록 응답(`appnGroupSttus`)에는 법인등록번호가 없고 대표회사명(`repreCmpny`)만 있다.
- **R9 대조**(`dart_master.jsonl` `corp_reg_no` 3,984건과 정확 일치, master 4,023건은 전부 `stock_code` 보유 = 상장사만):

| 집단 | 소속회사 수 | jurirno 있음 | master 일치 | 그중 상장 | 이름 정확 일치 |
|---|---|---|---|---|---|
| 에스케이 | 151 | 151 | 22 | 22 | 14 |
| 에쓰-오일 | 2 | 2 | 1 | 1 | 0 |
| (참고) 202605 무집단 첫 1000행 | 1000 | 1000 | 91 | 91 | - |

  일치율이 낮아 보이는 것은 master가 **상장사만**이라서다(비상장 계열사는 대상 밖). 일치한 행은 모두 상장. 법인등록번호 일치(22)가 이름 일치(14)보다 8건 많아 법인등록번호로 해소하는 편이 상장사 포착률이 높다. "FTC 소속회사 중 상장사 비율" 자체는 FTC 응답에 상장 여부가 없어 미확인(분모 미상). 에쓰-오일 1건 불일치는 비상장 계열사(master 밖)로 추정, 개별 확인은 안 함.

## 5. 판정 입력 (R10)
- ① 키 인증: **4개 API 모두 성공**(오류 코드 없음).
- ② 소속회사 응답에 법인등록번호 있음, 채움률 100%(실측 1,163건 중 1,163건 — SK 151+에쓰-오일 2+무집단 10+1000행).
- ③ R9 일치: SK 22/151(상장 22), 에쓰-오일 1/2, 1000행 표본 91/1000, 일치한 행은 전부 상장.
- 담당자 의견: **Q7 (a) 유지**. 이유: 법인등록번호가 응답에 안정적으로 들어 있어 정확 일치 해소가 가능하고, master와 일치한 행이 모두 상장사이며 이름 일치보다 포착이 많다. 호출량도 작다(아래 6장 약 150회). 남는 위험: 집단 구분이 2값뿐이고 과거 년월은 동일인이 비어 있음(아래), master가 상장사만이라 비상장 계열사는 UNRESOLVED로 남는 것이 정상.

## 6. T-63 명세 입력 (R11)
- **집단 구분 필드**: `invstmntLmtt`(응답 필드). 실측 값과 건수: 202605 → `상호출자제한집단` 47, `공시대상기업집단` 55(합 102). 1997 → `출자총액제한집단` 13, `상호출자제한집단` 12. 명세 설명에 3값(상호출자제한집단·공시대상기업집단·출자총액제한집단). `entrprsCl`은 두 년월 모두 `일반` 100%(명세상 일반/공기업).
- **GroupCategory 매핑 초안**(04 스펙 16장 값: CROSS_SHAREHOLDING_RESTRICTED·DISCLOSURE_SUBJECT·NOT_DESIGNATED·UNKNOWN): `상호출자제한집단`→CROSS_SHAREHOLDING_RESTRICTED, `공시대상기업집단`→DISCLOSURE_SUBJECT, **`출자총액제한집단`→UNKNOWN(스펙에 대응 값 없음; 과거 제도 값. 스키마 변경 필요 여부는 pm 판단)**, 그 외·빈 값→UNKNOWN. NOT_DESIGNATED는 FTC 응답에 나오지 않음(지정 집단만 반환되는 API) — 사업보고서 쪽 집단 몫.
- **집단코드 필드**: 집단 목록 `unityGrupCode`(예 K1000032, 8자). 소속회사 응답에는 집단코드가 **없고**(무집단 호출 시 `unityGrupNm`만) 집단명만 있다 → 집단별 호출(`unityGrupCode` 지정)로 받아야 코드와 묶인다.
- **동일인 필드**: `smerNm`(예상대로). 단 과거 년월(1997)은 0/25가 빈 값 — 최신 년월 위주면 문제 없음.
- **지정년월 형식**: `presentnYear`/`othbcYm` 6자리 `YYYYMM`(최신 지정 `202605`, 지정 `jobSeCode=0001`). **년월 형식 불규칙**: 4자리 연도(`1997`·`2000`~`2008`), `200904`~`201709`는 YYYYMM. 목록은 지정 29개(1997~202605)·지주 15개(0003). 지주(0003)는 이 작업 대상 아님.
- **페이지 처리 규칙**: `pageNo` 1부터, `numOfRows` 최대치 미확인이나 1000 정상. 종료 조건 `pageNo*numOfRows >= totalCount`. 정상 응답 `resultCode=00`.
- **15093659 필드 요약**: 3장 참고. 법인등록번호(`jurirno`) 포함, 기간(`pdBegin/pdEndPresentnYm`)·집단·법인등록번호로 필터, 편입/제외/유예 구분 코드 `psitnCmpnyChangeSeCode`.
- **전체 수집 예상 호출 수**: 방법 A(집단별) = 지정년월 29 × (집단 1~2 + 집단 수 25~102 + 대형집단 추가 페이지) ≈ 최신 년월만 약 105회, 전 년월 약 1,500~2,000회. 방법 B(집단코드 없이 `numOfRows=1000`) = 202605 기준 3,539건 → 4회/년월, 집단 목록 1~2회와 합쳐 **약 6회/년월 × 29 = 약 175회**(과거 년월은 더 적음). B는 소속회사에 집단코드가 없으므로 집단명(`unityGrupNm`)으로 집단 목록과 조인해야 한다(집단명 중복 위험은 T-63에서 확인). 개발계정 한도 10,000회/일이므로 둘 다 한도 안.

## 7. 테스트 결과
- `.venv/Scripts/python -m pytest -q tests/common/test_config.py tests/common/test_config_qa.py tests/common/test_config_m2.py tests/ingest/test_ftc_client.py -p no:cacheprovider` → **63 passed, 1 failed**. 실패: `tests/common/test_config_qa.py::test_env_example_has_names_only`(기대 이름 집합에 `DATA_API_KEY`가 없음). 원인은 이 작업 코드가 아니라 오케스트레이터가 `.env.example`에 `DATA_API_KEY=`를 추가한 것(캔버스 9장) — 기존 테스트 기대값 갱신이 필요하며 캔버스 6장이 기존 테스트 수정을 금지해 **고치지 않고 보고**. 이 테스트 외 기존 config 테스트는 전부 통과.
- 새 테스트만: `pytest -q tests/ingest/test_ftc_client.py tests/common/test_config_m2.py -p no:cacheprovider` → **14 passed**(config 5 + 클라이언트 9: 키 필수, 정상·오류 XML 해석, 캐시 재사용·usage, max_calls 호출 전 중단, 오류 미캐시·마스킹·로그 비노출, 네트워크 1회 재시도, 재시도 실패 예외 비노출, 저장 파일 키 0건).
- 전체 비DB 회귀는 실행하지 않음(T-60 미커밋 변경이 작업 트리에 섞여 있고 캔버스 7장이 T-60 review 이후로 제한).

## 8. 키 비노출 확인
- 방법: 파이썬 안에서 `get_settings().data_api_key.get_secret_value()`(및 URL 인코딩 2종)를 대상 파일 내용과 `in` 비교해 건수만 출력(값 미출력).
- 결과: `data/raw/ftc`(19 파일) 0건, `data/work/t62`(1) 0건, `tests/fixtures/ftc`(5) 0건, `src/kgraph/ingest/ftc`(6) 0건, 두 테스트 파일 0건, `docs/specs/T-62.md` 0건. 이 보고서는 키 값을 쓰지 않음. `.env`는 열지 않음. 캐시 meta에는 파라미터에서 인증 키를 제외해 기록.
- 주의: 요청 URL에 키가 들어가므로(`ServiceKey=`) httpx·httpcore 로거를 WARNING 이상으로 올려 URL 로그를 막았다(`FtcClient` 생성 시). 예외·`repr`에는 URL을 담지 않는다.

## 인터페이스·구현 메모
- `FtcClient(settings, *, cache_dir, usage_path, http, max_calls=None, base_url=...)`: 캔버스 R3 시그니처에 `max_calls`·`base_url` 키워드 추가(R6 요구). `get(api, operation, params) -> bytes`는 `api`=서비스명, `operation`=오퍼레이션 경로(예 `appnGroupSttusListApi`). 캐시 폴더는 `operation` 이름.
- `parse_response(xml)`·`parse_error(xml)` 공개 헬퍼 추가. 오류 `FtcApiError.result_code`는 게이트웨이 오류면 `errMsg` 영문 코드명, 기관 오류면 `resultCode` 숫자.
- 오류 응답은 캐시하지 않는다(승인 지연 후 재시도 가능하게).
- 인증 키가 `%` 포함이면(인코딩 키) 그대로, 아니면 URL 인코딩해 보낸다. 현재 키는 인코딩 변환 없이 정상 동작.

## 변경·요청 사항
- 변경 파일: `src/kgraph/common/config.py`(1줄), `src/kgraph/ingest/ftc/client.py`·`probe.py`(신규), `tests/common/test_config_m2.py`·`tests/ingest/test_ftc_client.py`·`tests/fixtures/ftc/*.xml`(신규), 이 보고서, `docs/specs/T-62.md` 11장 체크.
- **요청**: ① `tests/common/test_config_qa.py::test_env_example_has_names_only` 기대 집합에 `DATA_API_KEY` 추가(소유자 지정 필요). ② 스키마 변경 검토 요청: `출자총액제한집단`(1997 등 과거 지정) 값이 GroupCategory에 없음 — UNKNOWN으로 두면 무방하나 pm 판단. ③ planner: 02_features 키 이름 문구 갱신(캔버스 9장 그대로).
- 알려진 한계: `numOfRows` 최대치·중간 년월(2000~2008 등)의 응답 형식·15093659 편입/유예 행 필드는 미확인. 지정 집단 이른 년월은 1997만 확인.
