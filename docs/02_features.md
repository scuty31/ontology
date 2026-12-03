# 02. 기능 목록 (Features)

- 문서 버전: **v0.2.5** (2026-12-03, planner — v0.2: 온톨로지 v0.1.0 변경 요청 CR-01~CR-09 반영 / v0.2.1: F-00 구현(T-03) 중 인터페이스 확인 요청 반영 / v0.2.2: 온톨로지 v0.1.1(T-17, D-66~D-71, CR-10) 반영 / v0.2.3: 온톨로지 v0.1.2(T-17 추가, D-75~D-80, CR-11) 반영(T-17b) / v0.2.4: F-12·F-22 명세 보완(T-21a, D-92~D-94) / v0.2.5: 스키마 v0.1.3(D-109)·F-03 지표(D-108) 반영(T-17d). 변경 내역은 아래 "변경 이력")
- 참조: `docs/01_prd.md` (시나리오, 성공 기준 SC-xx, Competency Questions CQ-xx), `docs/04_ontology_spec.md`(온톨로지 명세), `ontology/neo4j_mapping.md`(저장 매핑 — F-09/F-10/F-11/F-12 구현 기준)
- 기술 스택은 **[제안]** 상태다(PRD Q1~Q3). 아래 시그니처는 제안 스택(Python 3.11 + FastAPI + Neo4j + React/TS)을 전제로 작성했으며, 스택이 바뀌면 planner가 이 문서를 개정한다.
- 관계 유형 코드(`HOLDS_SHARES` 등)는 **기능 간 교환용 논리 코드**다. 온톨로지 클래스/프로퍼티 IRI와의 매핑은 ontology-architect가 `docs/04_ontology_spec.md`에서 정의하며, 프로그래머는 그 매핑을 따른다.

### 변경 이력

| 버전 | 날짜 | 변경 | 반영 위치 |
|---|---|---|---|
| v0.1 | 2026-12-01 | 최초 작성 | - |
| v0.2 | 2026-12-01 | CR-01: HOLDS_SHARES props에 `share_class`, `holder_role`, `holder_relation_raw` 추가, `is_related_party` 삭제(대체) | 0.4 `ShareClass`/`HolderRole`/`Relation.props` 주석, F-03, F-09, F-11 |
| | | CR-02 (버그 수정): `relation_id` 해시 입력에 `share_class` 추가 | 0.4 `Relation.relation_id`, F-00 `make_relation_id`·완료 조건, F-03, F-08 |
| | | CR-03: `valid_to`는 F-09 적재기가 계산 (같은 (제출인, API, rel_type)의 다음 기준일 보고서 접수일) | 0.5, F-09 인터페이스·완료 조건, F-11, F-12, F-30 |
| | | CR-04: 스냅샷 선택 키에 `share_class` 추가, 최종 동률 기준 `relation_id` 오름차순 | 0.5, F-11, F-12 |
| | | CR-05: `Evidence.filer_id` 추가 | 0.4 `Evidence`, F-02, F-03, F-04, F-05, F-06, F-09 |
| | | CR-06: 익명 거래처 ID 형식 `ANO:` | 0.4 `Entity.entity_id`, F-00 `make_anonymous_id`, F-16 |
| | | CR-07: 저장 시 `shares` → `share_count` | 0.4 `Relation.props` 주석, F-09 |
| | | CR-08: 정형 API confidence 주석 정정(FUZZY 해소면 1.0 미만) | 0.4 `Relation.confidence`, F-08 |
| | | CR-09: Event/FinancialFact ID 형식은 M2/M3 착수 시 결정 | 0.4 `Event`/`FinancialFact` 주석, F-04, F-06, F-10, 3장 미결정 |
| | | `neo4j_mapping.md` 참조(레이블 규칙, DDL, `$as_of`는 항상 date, 경로 단위 행 반환 후 Python 집계) | 0.5, F-09, F-11, F-12 |
| | | F-00 픽스처를 `ontology/examples.ttl` 구조 기반으로 명시 | F-00 |
| | | 해외 법인 표시 필드 부재 → M2 검토 | F-08, 3장 미결정 |
| | | 미결정 사항 절 신설 | 3장 |
| v0.2.1 | 2026-12-01 | `Settings`의 `dart_api_key`·`neo4j_*`를 Optional(기본 None)로 변경, 값 검사는 사용하는 기능의 생성 시점(`Settings.require()`)으로 이동 (D-45) | F-00 인터페이스·완료 조건, 0.3-1 |
| | | `ids.py`에 `make_evidence_id`/`make_unresolved_id`/`make_person_id`/`make_path_id` 추가 — 0.4 해시 규칙의 유일한 구현 (D-46) | 0.4 주석, F-00 인터페이스 |
| | | `normalize_corp_name` 규칙 확정(영문 casefold, (유)/유한회사/(재) 미제거), F-08 확장은 별도 함수 (D-47) | F-00 인터페이스, F-08 |
| | | `Evidence` 필드 필수/기본값·`snippet` 500자 제한 확인 (D-48) | 0.4 `Evidence` 주석 |
| | | 픽스처의 relation_id/evidence_id는 examples.ttl 값 그대로 사용 — 해시 규칙 예외 (D-49) | F-00 픽스처 |
| v0.2.2 | 2026-12-02 | U-01·U-02·U-06·U-07 해소 표시(D-66~D-69), U-04 메모(D-70) | 3장 |
| | | CR-10: HOLDS_SHARES props `source_row_count` 추가(합산 관계만, ≥2), `book_value_krw` 원 단위 확정(D-69). `make_relation_id` 공식 불변(D-68) | 0.4 `Relation.props` 주석 |
| | | F-08 같은 relation_id 입력 행 합산(`neo4j_mapping.md` 2.5), 중복 0건 검사는 합산 후, 자기 루프 제거·리포트 | F-08 |
| | | F-03 실행 리포트 3항목(매핑 미적용 값, LARGEST 0명 보고서, 정기 기간 밖 접수 보고서) (D-67, D-70) | F-03 완료 조건 |
| | | F-09 v0.1.1 DDL(관계 유니크 제약, D-71), 입력 내 relation_id 중복 거부, `source_row_count` 저장, 제약 위반 노출, props 예약 키 덮어쓰기 금지(T-09a, D-65) | F-09 |
| | | F-02 `--listed-only` 의미, 종목코드 형식 `[0-9A-Z]{6}`(영숫자), SC-01 분모(D-61) | 0.4 `Entity.stock_code`, F-02 |
| | | T-14 요청 수용(D-73): `GraphService.get_relation`·`get_industry_peers` 추가, PathEdge 시점 값은 props 유지 확정, 검색 후보 상한 1,000, min_confidence는 스냅샷 선택 후 적용 | F-11 |
| v0.2.3 | 2026-12-02 | 온톨로지 v0.1.2 반영(T-17b, D-84): share_class는 타법인출자 행도 피출자명에 종류 표기가 있으면 채움(CR-01 좁힘, D-75) / 스냅샷 키에 출처 구분 `holder_role IS NOT NULL`(CR-11) / UNR·PER ID의 이름 인자 = F-08 정리명, 한 보고서 안 동명이인 개인 분리키(D-77·D-78, ID 공식 불변) / F-08 corpCode 이름표 후보(EXACT·ALIAS만, FUZZY는 master만)·`entities/dart_directory.jsonl`·`Resolution.candidate_source`·SC-03 주 수치(D-76), 합산 보완 2건(D-79) / F-09 입력 파일·coverage 이름표 줄 / F-03 전처리(ditto·column_shift·LARGEST fallback)·`largest_inferred_reports`(D-80). F-00 코드 변경 없음 | 0.4 `Entity.entity_id`·`Relation.props` 주석, 0.5, F-03, F-08, F-09, F-11, F-12, PRD SC-03 |
| v0.2.4 | 2026-12-02 | T-21a(D-92~D-94): F-12 인터페이스 추가 4건 명시(`exclude_persons`, 생성자 `hub_ids`/`hub_file`, `last_query_info`, 대표 엣지 props `alt_relation_ids`/`alt_evidence_ids`) — 현 구현 그대로, 호환 / side = 최소 홉 경로 기준 명문화 / `rel_types=None` = 전 유형, 평행 시 confidence 최대가 대표(현 구현 유지, M2 재검토 — 사용자 확인 필요) / F-22 `/paths`·`/exposure` 응답 헤더 `X-KGraph-Truncated`·`X-KGraph-Rows`(본문 모델 불변), rel_types 기본 정책 OpenAPI 문서화. 0.4 모델·F-12 코드 변경 없음 | F-12, F-22 |
| v0.2.5 | 2026-12-03 | T-17d(D-108·D-109, 스키마 v0.1.3): U-04 해소 표시(같은 기준일 더 늦은 접수본도 다음 보고서, 정정 판별 불필요, 기간 밖 disclosed_at 유지 — 매핑 6.1) / valid_to 설명을 매핑 6장 v0.1.3 참조로 갱신(다음 보고서 = (basis_date, rcept_no) 순서 바로 다음, `valid_to = max(N.rcept_dt, disclosed_at)`) / F-03 완료 조건 2개: R-1 범위 밖 지분율 None + `ratio_out_of_range_rows`, D-108 `corps_with_actual_investment_rows`(SC-02 분모)·기존 `corps_with_investment_rows` 의미 명시(구현 T-43). 0.4 모델 변경 없음 | 0.5, F-03, F-09, 3장 |

---

## 0. 전체 구조

### 0.1 데이터 흐름

```
[DART OpenAPI] --F-01--> raw JSON/ZIP (data/raw/)
   F-02 기업마스터 / F-03 지분 / F-04 재무 / F-05 원문 / F-06 이벤트 / F-07 계열
        |  (정규화 JSONL: data/normalized/)
        v
   F-08 엔터티 해소 ----> F-09 그래프 적재 (Neo4j) ----> F-10 RDF 내보내기(FIBO 정렬, SHACL)
        ^                         |
   F-14 섹션 → F-15 LLM 추출 → F-16 후처리 (정규화 JSONL로 합류)
                                  v
   F-11 그래프 질의 / F-12 경로·노출 / F-13 파급 분석
                                  v
   F-17 에이전트 도구 → F-18 오케스트레이터 ↔ F-19 근거 검증 / F-20 브리프 / F-21 감시
                                  v
   F-22 REST API  →  F-23~F-27 웹 UI
   평가: F-28 CQ 회귀·성능 / F-29 추출 정답셋 / F-30 백테스트 / F-31 에이전트 평가
   실행 환경: F-32
```

### 0.2 디렉터리 구조 [제안]

```
src/kgraph/
  common/      F-00 (models.py, config.py, ids.py)
  ingest/dart/ F-01~F-06
  ingest/ftc/  F-07
  resolve/     F-08
  store/       F-09, F-10
  query/       F-11, F-12
  analysis/    F-13
  extract/     F-14, F-15, F-16
  agent/       F-17, F-18, F-19, F-20
  monitor/     F-21
  api/         F-22
web/           F-23~F-27
eval/          F-28~F-31
config/        *.yaml (비밀값 제외)
data/raw/, data/normalized/, data/cache/   (git 제외)
tests/fixtures/mini_graph/                 F-00이 제공하는 공용 테스트 데이터
```

### 0.3 공통 규칙

1. **비밀값**: DART 키는 환경변수 `DART_API_KEY`, Claude 키는 `ANTHROPIC_API_KEY`에서만 읽는다(`F-00 Settings`). 코드·로그·문서·테스트 픽스처에 키 값 금지. 로그에 요청 URL을 남길 때 `crtfc_key` 파라미터는 마스킹. [v0.2.1, D-45] 설정 로딩은 값 누락을 허용하고, 키·접속 정보가 필요한 기능이 객체 생성 시점에 `Settings.require()`로 검사한다(필요 없는 값 때문에 다른 기능이 막히지 않게).
2. **근거 필수**: 그래프에 들어가는 모든 Relation, Event, FinancialFact는 `evidence_ids`가 1개 이상이어야 한다. 근거 없는 레코드는 적재 거부(F-09).
3. **시점(point-in-time)**: 모든 관계는 `basis_date`(보고 기준일)와 `disclosed_at`(근거 공시 접수일)을 가진다. 모든 질의 함수는 `as_of: date | None` 인자를 받는다. 의미는 0.5절.
4. **기능 간 교환 포맷**: 수집·추출 단계의 산출물은 `data/normalized/{kind}/{source}_{key}.jsonl`(한 줄에 F-00 모델 1개, UTF-8)로 남긴다. 이 파일이 수집 기능과 적재 기능 사이의 계약이다.
5. **결정론**: LLM을 쓰지 않는 기능(F-01~F-13)은 같은 입력에 같은 출력. ID는 내용 해시로 생성(F-00 `ids.py`).

### 0.4 공통 데이터 모델 (F-00이 `src/kgraph/common/models.py`에 pydantic v2로 구현)

```python
from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field

EntityKind = Literal["ORG", "PERSON", "GROUP", "ANONYMOUS"]   # GROUP=기업집단, ANONYMOUS=익명 거래처("A사")
Market = Literal["KOSPI", "KOSDAQ", "KONEX", "UNLISTED", "UNKNOWN"]

class Entity(BaseModel):
    entity_id: str              # 법인: DART corp_code(8자리). 미해소 법인: "UNR:"+sha1(정규화명)[:12]
                                # 개인: "PER:"+sha1(소속법인 corp_code+이름)[:12], 기업집단: "GRP:"+공정위 집단코드
                                # 익명 거래처(M2): "ANO:"+sha1(보고회사 corp_code+원문명)[:12]  (보고 회사별 고유, D-14) [v0.2, CR-06]
                                # [v0.2.1, D-46] 이 절의 모든 해시 ID(UNR/PER/ANO/ev/rel/path)는 F-00 ids.py 함수로만 만든다.
                                #   직접 sha1 조립 금지. 정규화명 = ids.normalize_corp_name(). 예외: F-00 픽스처(D-49)
                                # [v0.2.3, D-77·D-78] UNR:/PER: 함수에 넘기는 **이름 인자** 규칙(공식은 불변, F-00 재작업 없음,
                                #   `neo4j_mapping.md` 2.6). 이름 정리는 `kgraph.resolve.names.clean_name` 하나만 쓴다:
                                #   - UNR: make_unresolved_id(clean_name(원문).main) — 각주·상태·주식 종류 꼬리표를 지운 정리명.
                                #     같은 법인의 각주 변형("X(주) (주1)"/"(주2)")이 한 노드가 된다. 원문은 resolve_report.csv에 남김
                                #   - PER: make_person_id(제출회사 corp_code, 이름키). 이름키 기본 = 정리명. 단 한 보고서(같은 evidence)
                                #     안에서 같은 정리명 개인 행들의 (relate 비교 키, 각주 꼬리표) 조합이 2가지 이상이면
                                #     행마다 이름키 = "정리명#relate키|각주"(각주 없으면 "|" 뒤 빈 문자열)로 나눈다. 조합이 1가지면 1명.
                                #     각주 꼬리표에는 각주 표기만 넣는다(주식 종류·상태 표기 제외). name_ko는 구분자 없는 정리명
                                #   - clean_name 규칙을 바꾸면 UNR:/PER: ID가 바뀐다 → 바꾸기 전 architect 통지, 실데이터 초기화·재적재
    kind: EntityKind
    name_ko: str
    name_en: str | None = None
    aliases: list[str] = []     # 구 상호, 약칭
    stock_code: str | None = None   # 6자리 영숫자 [0-9A-Z]{6} (영문 포함 코드 존재 — 숫자 전용 검사 금지) [v0.2.2]
    market: Market = "UNKNOWN"
    induty_code: str | None = None  # KSIC
    corp_reg_no: str | None = None  # 법인등록번호
    biz_reg_no: str | None = None
    is_resolved: bool = True    # 엔터티 해소 성공 여부
    evidence_ids: list[str] = []

SourceType = Literal["DART_API", "DART_DOC", "FTC_API", "DERIVED", "USER"]

class Evidence(BaseModel):
    evidence_id: str            # "ev:"+sha1(source_type|rcept_no|api_endpoint|doc_locator|snippet)[:16]
    source_type: SourceType
    rcept_no: str | None        # DART 접수번호(14자리)
    report_name: str | None     # 예: "사업보고서 (2023.12)"
    rcept_dt: date | None       # 접수일
    bsns_year: int | None
    api_endpoint: str | None    # 예: "otrCprInvstmntSttus"
    doc_locator: str | None     # 예: "XI.3.우발부채/table=2/row=5" 또는 "II.4.매출/para=12"
    snippet: str | None         # 원문 발췌(최대 500자). LLM 추출 관계는 필수
                                # [v0.2.1, D-48] rcept_no~url은 "필수 키, 값은 None 허용"(기본값 없음 — 생성 측이 빠뜨림 없이
                                # 명시적으로 None을 쓰게 함). filer_id만 기본 None(v0.2 추가 필드 하위호환).
                                # snippet은 Field(max_length=500): 500자 초과는 검증 오류이므로 생성 기능(F-05/F-15/F-16)이 잘라서 넣는다.
    url: str | None             # https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rcept_no}
    filer_id: str | None = None # [v0.2, CR-05] 공시 제출 회사의 entity_id(corp_code). DART_API/DART_DOC 근거는 필수
                                # (관계가 인용하는 근거에 없으면 SHACL 위반). valid_to 계산 범위 키(0.5절), CQ-06 "누가 낸 공시인가"
                                # 기업개황(company.json) 근거는 해당 회사 corp_code를 넣는다.
                                # evidence_id 해시 입력에는 넣지 않는다(같은 rcept_no면 제출인도 같으므로).

RelType = Literal[
    "HOLDS_SHARES",        # src가 dst의 지분 보유 (타법인출자, 최대주주)
    "MEMBER_OF_GROUP",     # src 법인이 기업집단 dst(GROUP) 소속
    "GUARANTEES",          # src(보증인)가 dst(피보증인)의 채무 보증
    "CREDIT_ENHANCEMENT",  # src가 dst(PF 시행사/SPC 등)에 신용보강(채무인수·자금보충·책임준공 등)
    "SUPPLIES_TO",         # src가 dst에 재화/용역 공급 (dst는 src의 매출처)
]
Method = Literal["STRUCTURED_API", "LLM", "RULE"]
ShareClass = Literal["COMMON", "PREFERRED", "OTHER"]          # [v0.2, CR-01] 최대주주현황 stock_knd 정규화
HolderRole = Literal["LARGEST_SHAREHOLDER", "RELATED_PARTY"]   # [v0.2, CR-01] 최대주주현황 행에서만

class Relation(BaseModel):
    relation_id: str            # [v0.2, CR-02] "rel:"+sha1(rel_type|src|dst|basis_date|share_class|primary evidence_id)[:16]
                                #   share_class는 props["share_class"], 없으면 빈 문자열 "". primary evidence_id = evidence_ids[0]
                                #   반드시 F-00 ids.make_relation_id()로 만든다(직접 조립 금지).
                                #   (v0.1 공식은 같은 주주의 보통주·우선주 행이 같은 보고서 근거를 공유해 ID가 충돌, 한 행이 덮어써졌음)
    rel_type: RelType
    src_id: str
    dst_id: str
    props: dict[str, float | int | str | None] = {}
        # HOLDS_SHARES [v0.2, CR-01]:
        #   share_ratio(%, 0~100), shares(int, 보유 주식수), acquisition_purpose(str)
        #   book_value_krw(int, 원) — [v0.2.2, D-69] 원 단위 확정, 환산 없음. 음수 공시값 실재(SHACL 경고, 위반 아님)
        #   source_row_count: int | None — [v0.2.2, CR-10, D-68] F-08이 같은 relation_id 입력 행 n개(≥2)를 합산했을 때만 n.
        #     1행 관계는 키 없음(None). Neo4j `source_row_count`, RDF `kg:sourceRowCount`. relation_id 공식은 불변
        #   share_class: ShareClass | None   — 최대주주현황 행은 필수(stock_knd, F-03).
        #     [v0.2.3, D-75] 타법인출자현황 행은 **피출자명에 주식 종류 표기가 있을 때만** F-08이 이름에서 떼어 채운다
        #     ("X(보통주)", "X - 우선주", "X 보통주", "(1종종류주)", "(RCPS)", "(우1,2)", 상장 우선주 종목명 "삼성전자우" 등,
        #     분류 `neo4j_mapping.md` 2.6-1). 표기가 없으면 None. (v0.2 CR-01의 "투자 행은 항상 None"을 좁힌 것)
        #     relation_id 입력이므로 같은 피출자의 보통·우선 행은 서로 다른 관계가 된다(합산되지 않음)
        #   holder_role: HolderRole | None   — 최대주주현황 행만 채움. 최대주주 본인=LARGEST_SHAREHOLDER, 그 외=RELATED_PARTY
        #   holder_relation_raw: str | None  — 최대주주현황 `relate` 원문(예: "본인", "특수관계인")
        #   (v0.1의 is_related_party는 삭제. holder_role == "RELATED_PARTY"로 대체)
        #   저장 이름: JSONL 키는 `shares` 그대로, Neo4j·RDF에는 `share_count`/`kg:shareCount`로 저장(F-09가 변환) [CR-07]
        # GUARANTEES/CREDIT_ENHANCEMENT: amount_krw, currency, amount_orig, creditor_name, start_date, end_date, enhancement_type
        # SUPPLIES_TO: sales_ratio(%), product, amount_krw
    basis_date: date            # 보고 기준일 (예: 2023-12-31)
    disclosed_at: date          # 근거 공시 접수일
    valid_to: date | None = None    # [v0.2, CR-03] 수집·추출·해소 단계(F-03/F-08/F-16)는 항상 None으로 쓴다.
                                    # F-09 적재기가 0.5절 규칙으로 계산해 그래프에만 저장한다.
    method: Method
    confidence: float = Field(ge=0, le=1)
        # [v0.2, CR-08] STRUCTURED_API 기본 1.0. 단 끝점 엔터티 해소가 FUZZY면 해소 점수(1.0 미만, F-08).
        # LLM: LLM confidence x 해소 점수(F-16)
    evidence_ids: list[str] = Field(min_length=1)

EventType = Literal[
    "DEFAULT", "BUSINESS_SUSPENSION", "REHABILITATION_FILING", "DISSOLUTION",
    "CREDITOR_MGMT_START", "CREDITOR_MGMT_END", "LITIGATION",
    "GUARANTEE_DECISION", "USER_HYPOTHETICAL",
]

class Event(BaseModel):
    event_id: str               # [v0.2, CR-09] ID 형식 미정 — M3 착수 시(F-06 전) planner+architect가 정한다(RDF IRI 생성 규칙에 필요)
    event_type: EventType
    entity_id: str
    event_date: date
    disclosed_at: date | None
    summary: str | None = None
    evidence_ids: list[str] = []    # USER_HYPOTHETICAL만 빈 리스트 허용

FinAccount = Literal["REVENUE", "OPERATING_INCOME", "NET_INCOME", "TOTAL_ASSETS", "TOTAL_LIABILITIES", "TOTAL_EQUITY"]

class FinancialFact(BaseModel):
    # [v0.2, CR-09] ID 필드·형식 미정 — M2 착수 시(F-04 전) 정한다. M1에서는 생성·적재하지 않는다.
    entity_id: str
    fiscal_year: int
    account: FinAccount
    value_krw: float
    fs_div: Literal["CFS", "OFS"]   # 연결/별도
    disclosed_at: date
    evidence_ids: list[str] = Field(min_length=1)

# ---- 질의 결과 모델 (F-11~F-13, F-17, F-22 공용) ----
class PathEdge(BaseModel):
    relation_id: str
    rel_type: RelType
    src_id: str
    dst_id: str
    traversed: Literal["FORWARD", "BACKWARD"]   # 탐색 방향이 관계 방향과 같은지
    props: dict
    confidence: float
    method: Method
    evidence_ids: list[str]

class Path(BaseModel):
    path_id: str                # "path:"+sha1(relation_id들)[:16]  (= ids.make_path_id(경로 순서대로의 relation_id 목록), D-46)
    node_ids: list[str]
    edges: list[PathEdge]
    hops: int
    score: float | None = None

class ExposureItem(BaseModel):
    entity: Entity
    hops: int
    paths: list[Path]           # 최대 3개, 짧고 신뢰도 높은 순
    side: Literal["UPSTREAM", "DOWNSTREAM", "MIXED"]   # UPSTREAM: 기준 기업에 (간접)출자/보증한 쪽

class ImpactItem(BaseModel):
    entity: Entity
    direction: Literal["NEGATIVE", "POSITIVE_HYPOTHESIS", "UNCERTAIN"]
    score: float                # 0~1
    hops: int
    best_path: Path | None
    contributions: list[dict]   # [{rel_type, amount_krw|None, ratio_to_equity|None, path_id}]
    rationale: list[str]        # 템플릿 생성 문장 (LLM 아님)

class ImpactResult(BaseModel):
    event: Event
    as_of: date
    params: dict
    items: list[ImpactItem]
    limitations: list[str]
    computed_at: datetime
```

### 0.5 `as_of` 의미 (모든 질의 기능 공통)

- **가시성**: 관계 r은 `r.disclosed_at <= as_of` 이고 `(r.valid_to is None or r.valid_to > as_of)` 일 때 "보인다".
- **스냅샷 선택** [v0.2, CR-04 / v0.2.3, CR-11]: 같은 `(rel_type, src_id, dst_id, share_class, 출처 구분)`(share_class 없으면 `"UNSPECIFIED"`로 묶음)에 보이는 관계가 여러 개면 1개만 쓴다. 정렬: `basis_date` 내림차순 → `disclosed_at` 내림차순 → `confidence` 내림차순 → `relation_id` 오름차순(결정론, 0.3-5)의 첫 건. Cypher 패턴은 `neo4j_mapping.md` 5.2.
  - **출처 구분**(v0.2.3, CR-11, D-75) = `r.holder_role IS NOT NULL` — 최대주주현황 행이면 true, 타법인출자현황 행이면 false. 새 속성 없이 기존 속성으로 판정한다. 이유: 타법인출자 행도 이름 유래 share_class(예: COMMON)를 가질 수 있게 되어, 출처를 키에 넣지 않으면 같은 쌍의 상대 회사 최대주주현황 COMMON 행과 한 그룹이 되어 한쪽 주장이 숨는다. v0.2.2까지의 결과는 바뀌지 않는다(두 출처는 원래 UNSPECIFIED/COMMON으로 갈렸음).
  - 보통주·우선주는 별도 스냅샷으로 각각 남는다(합치지 않는다).
  - 출처가 다른 같은 사실(예: A의 타법인출자현황 행 = share_class 없음 또는 이름 유래 COMMON, B의 최대주주현황 행 = COMMON)은 출처 구분이 달라 2행이 된다. 숨기지 않고 둘 다 반환하며, 합쳐 보여줄지는 표현 단계(F-11 호출자/UI)의 문제다(`04_ontology_spec.md` 6.3).
  - 스냅샷 키를 쓰는 모든 구현(F-11 `_SNAPSHOT`, F-12 대표 경로 선택, CQ-01·CQ-08 cypher·rq)은 같은 5개 키를 쓴다.
- **`valid_to` 계산** [v0.2, CR-03]: 수집·추출 단계는 `valid_to`를 채우지 않고, **F-09 적재기**가 계산한다. 규칙(`neo4j_mapping.md` 6장):
  - 범위 키 `(filer_id, api_endpoint, rel_type)` — 같은 회사가 같은 API로 낸 정기보고서의 연속 스냅샷.
  - [v0.2.5, D-109, 매핑 v0.1.3] **다음 보고서 N** = 같은 범위 키에서 **(basis_date, rcept_no) 순서로 바로 다음 보고서**(데이터 1행 이상, **같은 기준일의 더 늦은 접수본 포함** — U-04), `r.valid_to = max(N.rcept_dt, r.disclosed_at)`. 세부(하한·보고서 판정·단위 테스트 기준)는 `neo4j_mapping.md` 6장·6.1이 원본이다. N에 같은 (src, dst, share_class) 행이 다시 있든(대체) 없든(처분·해소) 같은 규칙.
  - (v0.2.4까지의 문구 "basis_date가 더 늦은 보고서 중 가장 이른 접수일"은 위 규칙으로 대체됨 — 기준일이 다른 경우의 결과는 같다)
  - N이 013(데이터 없음)이면 닫지 않는다(미제출과 0건을 구분할 수 없음).
  - 공시 접수일 기준이므로 백테스트 누수가 없다(N 접수 전 as_of에는 r이 여전히 보인다).
  - 한계: 적재되지 않은 중간 연도(M1은 FY2022와 최신만, D-19)는 알 수 없으므로 r은 "알려진 다음 보고서"까지 열려 있다. M2에서 FY2021~최신 전체 적재로 해소.
  - LLM·규칙 관계의 `valid_to`는 M2에서 정한다(기본안: 같은 규칙, 범위 키 = (filer_id, 문서 섹션 유형, rel_type)).
- `as_of=None`이면 오늘 날짜. **F-11이 None을 오늘 날짜로 바꿔 질의에 넘기며, Cypher 파라미터 `$as_of`는 항상 DATE 타입**이다(문자열·null 금지, `neo4j_mapping.md` 5.1).
- 경로 질의에서는 경로의 모든 관계에 가시성 조건을 건다. 기업 단위 집계(최소 홉, 대표 경로, side)는 Cypher가 아니라 Python(F-12)에서 한다(5.3절 및 F-12 참조).
- 엔터티 속성(상장 여부 등)은 M1에서는 시점 무관(최신값). 상장폐지 이력 반영은 범위 밖(백테스트 리포트에 한계로 명시).

---

## 1. 기능 요약표

| ID | 이름 | 영역 | 마일스톤 | 우선순위 | 의존 | 난이도(담당 제안) |
|---|---|---|---|---|---|---|
| F-00 | 공통 데이터 계약·설정·테스트 픽스처 | 공통 | M1 | Must | - | 중 (programmer) |
| F-01 | DART API 클라이언트 | 수집 | M1 | Must | F-00 | 중 |
| F-02 | 기업 마스터 수집 | 수집 | M1 | Must | F-01 | 하 |
| F-03 | 지분 데이터 수집(타법인출자·최대주주) | 수집 | M1 | Must | F-01, F-02 | 중 |
| F-04 | 재무 주요계정 수집 | 수집 | M2 | Must | F-01 | 하 |
| F-05 | 공시 원문 수집·섹션 파서 | 수집 | M2 | Must | F-01 | 상 (opus) |
| F-06 | 주요사항보고서 이벤트 수집 | 수집 | M3 | Must | F-01 | 하 |
| F-07 | 기업집단 계열 수집 | 수집 | M2 | Should | F-00 | 하 |
| F-08 | 엔터티 해소 | 정규화 | M1 | Must | F-02 | 상 (opus) |
| F-09 | 그래프 적재기 | 저장 | M1 | Must | F-00 | 중 |
| F-10 | RDF 내보내기(FIBO 정렬) + SHACL 검증 | 저장 | M2 | Should | F-09, 온톨로지 | 중 |
| F-11 | 그래프 질의 서비스 | 질의 | M1 | Must | F-09 | 중 |
| F-12 | 경로·노출 탐색 | 질의 | M1 | Must | F-11 | 중 |
| F-13 | 파급 분석 엔진 | 분석 | M3 | Must | F-12, F-04 | 상 (opus) |
| F-14 | 추출 대상 섹션 선별·청크 | 추출 | M2 | Must | F-05 | 중 |
| F-15 | LLM 관계 추출기 | 추출 | M2 | Must | F-14 | 상 (opus) |
| F-16 | 추출 후처리·적재 정책 | 추출 | M2 | Must | F-15, F-08 | 중 |
| F-17 | 에이전트 도구 레이어 | 에이전트 | M3 | Must | F-11~F-13 | 중 |
| F-18 | 에이전트 오케스트레이터 | 에이전트 | M3 | Must | F-17, F-19 | 상 (opus) |
| F-19 | 근거 검증기 | 에이전트 | M3 | Must | F-00 | 중 |
| F-20 | 리서치 브리프 생성 | 에이전트 | M4 | Should | F-18, F-04 | 중 |
| F-21 | 공시 감시·알림 | 감시 | M4 | Must | F-01, F-06, F-12 | 중 |
| F-22 | 백엔드 REST API | API | M1~M4 | Must | 각 기능 | 중 |
| F-23 | 웹 UI 골격·기업 검색·상세 | UI | M2 | Must | F-22 | 중 |
| F-24 | 웹 UI 그래프 뷰·근거 패널 | UI | M2 | Must | F-23 | 중 |
| F-25 | 웹 UI 파급 분석 화면 | UI | M3 | Must | F-24, F-13 | 중 |
| F-26 | 웹 UI 에이전트 채팅 | UI | M3 | Must | F-24, F-18 | 중 |
| F-27 | 웹 UI 감시 대시보드 | UI | M4 | Should | F-24, F-21 | 하 |
| F-28 | CQ 골든 질의·회귀·성능 테스트 | 평가 | M1~ | Must | F-11, F-12 | 중 |
| F-29 | 추출 정답셋·평가 | 평가 | M2 | Must | F-14 | 중 (사람 검수 필요) |
| F-30 | 백테스트 프레임워크 | 평가 | M3 | Must | F-13 | 상 (opus) |
| F-31 | 에이전트 평가셋 | 평가 | M3 | Must | F-18 | 중 (사람 채점 필요) |
| F-32 | 실행 환경(docker-compose, 설정) | 인프라 | M1 | Must | - | 중 (integrator) |

---

## 2. 기능 상세

### F-00 공통 데이터 계약·설정·테스트 픽스처 (M1, Must)

- **설명**: 0.4절 모델, ID 생성, 설정 로딩, 공용 테스트 그래프를 제공한다. 모든 기능이 이것에 의존하므로 가장 먼저 완료한다.
- **출력/인터페이스**:
  ```python
  # common/config.py
  class Settings(BaseSettings):        # pydantic-settings, .env 자동 로드
      # [v0.2.1, D-45] 외부 접속 값은 전부 Optional. 로딩 단계에서는 누락을 허용하고, 사용하는 기능이 생성 시점에 검사한다.
      dart_api_key: SecretStr | None = None        # env DART_API_KEY
      anthropic_api_key: SecretStr | None = None   # env ANTHROPIC_API_KEY
      neo4j_uri: str | None = None                 # env NEO4J_URI
      neo4j_user: str | None = None                # env NEO4J_USER
      neo4j_password: SecretStr | None = None      # env NEO4J_PASSWORD
      data_dir: Path = Path("data")
      def require(self, *fields: str) -> None
          # 지정 필드 중 None(또는 빈 문자열)이 하나라도 있으면 MissingSettingError.
          # 메시지에 누락된 환경변수 이름(예: "NEO4J_URI, NEO4J_PASSWORD")만 넣고 값은 절대 넣지 않는다.
  class MissingSettingError(RuntimeError)
  def get_settings(env_file=<기본 .env / env KGRAPH_ENV_FILE>) -> Settings   # 캐시. env_file=None이면 .env 미사용(테스트용)
  # 호출 규칙 [v0.2.1, D-45]: DART 사용 기능(F-01 DartClient)은 생성자에서 settings.require("dart_api_key"),
  #   Neo4j 사용 기능(F-09 GraphLoader, F-11 GraphService, F-12, F-28 neo4j 테스트 등)은 생성자에서
  #   settings.require("neo4j_uri", "neo4j_user", "neo4j_password"), LLM 기능(F-15, F-18)은 require("anthropic_api_key").
  #   모듈 import 시점이 아니라 객체 생성 시점에 검사한다.
  # common/ids.py  [v0.2.1, D-46] 0.4절 해시 ID 규칙의 유일한 구현. 다른 모듈은 sha1을 직접 조립하지 않는다.
  def make_id(prefix: str, *parts: str) -> str      # prefix + ":" + sha1("|".join(parts))[:16]
  def make_relation_id(rel_type: str, src_id: str, dst_id: str, basis_date: date,
                       share_class: str | None, primary_evidence_id: str) -> str
      # [v0.2, CR-02] make_id("rel", rel_type, src_id, dst_id, basis_date.isoformat(), share_class or "", primary_evidence_id)
  def make_anonymous_id(reporter_corp_code: str, name_raw: str) -> str
      # [v0.2, CR-06] "ANO:" + sha1(reporter_corp_code + name_raw)[:12]  (UNR:/PER:와 같은 12자리 규칙)
  def make_evidence_id(source_type: str, rcept_no: str | None, api_endpoint: str | None,
                       doc_locator: str | None, snippet: str | None) -> str
      # [v0.2.1] make_id("ev", source_type, rcept_no or "", api_endpoint or "", doc_locator or "", snippet or "")  (filer_id 미포함)
  def make_unresolved_id(name_raw: str) -> str      # [v0.2.1] "UNR:" + sha1(normalize_corp_name(name_raw))[:12]
  def make_person_id(reporter_corp_code: str, name: str) -> str   # [v0.2.1] "PER:" + sha1(reporter_corp_code + name)[:12]
  def make_path_id(relation_ids: list[str]) -> str  # [v0.2.1] make_id("path", *relation_ids) — 경로 순서 그대로(정렬하지 않음)
  def normalize_corp_name(name: str) -> str
      # [v0.2.1, D-47] 매칭 키 겸 UNR: 해시 입력. 규칙(이것만): NFKC(전각→반각, ㈜→(주)) → 모든 공백 제거
      #   → (주)/[주]/주식회사 제거 → casefold(영문 소문자). (유)/유한회사/(재)/재단법인 등 다른 법인 형태는 제거하지 않는다.
      #   이 함수를 바꾸면 UNR: ID가 바뀌어 전체 재적재가 필요하다(D-40). F-08의 추가 정규화는 F-08 자체 함수로(F-08 절).
  # common/io.py
  def write_jsonl(path: Path, records: Iterable[BaseModel]) -> int
  def read_jsonl(path: Path, model: type[T]) -> Iterator[T]
  ```
  - `tests/fixtures/mini_graph/{entities,relations,evidence,events,financials}.jsonl`: 가상 기업 15~20개, 모든 RelType, 3홉 경로, 시점이 다른 동일 관계(as_of 검증용) 포함. **실제 기업명 사용 금지**(가상명).
  - [v0.2] 픽스처의 HOLDS_SHARES 부분은 **`ontology/examples.ttl`의 지분 구조를 그대로 JSONL로 옮긴다**(이미 가상명·가상 corp_code `9999xxxx`·가상 접수번호이며, `ontology/cq_queries/*.expected.json`이 이 구조 기준이라 F-28/F-10 대조에 재사용 가능). 반드시 포함할 케이스:
    1. **시점이 다른 스냅샷**: 같은 (src, dst)의 FY2022(2023-03 접수)와 FY2025(2026-03 접수) 관계 — as_of 2023-12-27과 최신에서 결과가 달라야 함
    2. **평행 출처**: 같은 사실을 출자 회사의 타법인출자현황(share_class 없음)과 피출자 회사의 최대주주현황(COMMON)이 각각 보고(예: 라온홀딩스→가온전자)
    3. **처분 지분**: FY2022에만 있고 FY2025 보고서에 없는 출자(예: 나래화학→바다에너지) — F-09가 계산한 valid_to로 최신 as_of에서 사라져야 함
    4. **FUZZY 신뢰도**: 정형 API 관계지만 엔터티 해소가 FUZZY라 confidence 1.0 미만(예: 0.93)
    5. **보통주·우선주 동시 보유**: 같은 주주·같은 보고서의 COMMON/PREFERRED 2행(relation_id가 달라야 함, CR-02 회귀 케이스)
    6. 최대주주 본인(LARGEST_SHAREHOLDER)·특수관계인(RELATED_PARTY) 개인 주주, 미해소(UNR) 해외 법인, 신규 출자(FY2025에만)
  - 픽스처 관계 JSONL에는 `valid_to`를 넣지 않는다(F-09가 계산). examples.ttl의 `kg:validTo` 값은 F-09 테스트의 기대값으로 쓴다.
  - [v0.2.1, D-49] **픽스처 ID는 해시 규칙 예외**: 픽스처의 `relation_id`·`evidence_id`는 `ids.make_*` 해시가 아니라 examples.ttl의 값을 그대로 쓴다(CQ 기대 결과 재사용 목적). 단 픽스처 내 중복 0건·참조 무결성(관계의 evidence_ids가 evidence.jsonl에 존재)은 지킨다. 어떤 기능 코드도 "ID가 해시 형식"이라고 가정해 파싱·재계산하면 안 되며, `ids.py` 단위 테스트의 기대값으로 픽스처 ID를 쓰지 않는다.
  - examples.ttl에 없는 M2 RelType(GUARANTEES 등)·Event·FinancialFact는 가상명으로 추가 작성(examples.ttl M2 골격 예시 참고).
  - `.env.example`: 변수 이름만, 값 없음.
- **완료 조건**:
  - [ ] 모든 모델에 직렬화 왕복(JSON→모델→JSON) 테스트 통과
  - [ ] `Relation(evidence_ids=[])` 생성 시 검증 오류
  - [ ] [v0.2] `make_relation_id`: share_class만 다른 두 입력(COMMON/PREFERRED)이 서로 다른 ID, share_class None과 "" 이 같은 ID
  - [ ] [v0.2] 픽스처가 위 6개 케이스를 모두 포함하고, 픽스처 내 relation_id 중복 0건
  - [ ] [v0.2] 픽스처의 DART 근거 Evidence 전부 `filer_id` 보유
  - [ ] `normalize_corp_name("(주)한국 전자 ")== normalize_corp_name("주식회사 한국전자")` 등 정규화 케이스 20개 이상 테스트
  - [ ] `Settings`의 `repr`/로그에 키 값이 노출되지 않음 테스트
  - [ ] 픽스처가 모든 모델 검증 통과
  - [ ] [v0.2.1, D-45] 환경변수·.env가 전혀 없어도 `get_settings(env_file=None)`이 성공(모든 외부 접속 값 None)
  - [ ] [v0.2.1, D-45] `require("neo4j_uri", "neo4j_password")`가 누락 시 `MissingSettingError`, 메시지에 `NEO4J_URI`·`NEO4J_PASSWORD` 이름 포함, 다른 필드에 넣어 둔 비밀값 문자열은 메시지에 없음. 값이 다 있으면 예외 없음
  - [ ] [v0.2.1, D-46] `make_evidence_id`/`make_unresolved_id`/`make_person_id`/`make_path_id`가 0.4 주석 공식과 같은 값(직접 계산한 sha1과 비교), None 인자는 빈 문자열과 같은 ID, `make_path_id`는 순서가 다르면 다른 ID
  - [ ] [v0.2.1, D-47] `normalize_corp_name`: 영문 대소문자만 다른 이름이 같은 키, "(유)가나"와 "가나"는 다른 키

### F-01 DART API 클라이언트 (M1, Must)

- **설명**: DART OpenAPI 호출 공통 계층. 키 주입, 재시도, 요청 한도 관리, 원본 응답 캐시.
- **입력**: 엔드포인트명, 파라미터 dict
- **출력/인터페이스**:
  ```python
  class DartClient:
      def __init__(self, settings: Settings, cache_dir: Path, daily_limit: int = 19000, min_interval_s: float = 0.1): ...
      def get_json(self, endpoint: str, params: dict, use_cache: bool = True) -> dict
          # 예: endpoint="otrCprInvstmntSttus" → https://opendart.fss.or.kr/api/otrCprInvstmntSttus.json
          # status "000" → dict 반환, "013"(데이터 없음) → {"status":"013","list":[]} 반환(예외 아님)
          # "020"(한도 초과) → DartRateLimitError, "010/011/012" → DartAuthError, 기타 → DartApiError
      def get_binary(self, endpoint: str, params: dict, use_cache: bool = True) -> bytes   # corpCode.xml, document.xml (ZIP)
      def usage_today(self) -> int
  ```
  - 캐시 경로: `data/raw/dart/{endpoint}/{sha1(정렬된 params, 키 제외)}.json|.zip`, 메타(요청 시각, 상태코드) 함께 저장
  - 일일 호출 수를 `data/cache/dart_usage.json`에 기록, `daily_limit` 도달 시 `DartRateLimitError` (DART 공식 한도는 일 약 20,000건, 여유분 확보)
- **완료 조건**:
  - [ ] HTTP 모킹 테스트: 000/013/020/010/5xx 각 분기 동작
  - [ ] 5xx·타임아웃 시 지수 백오프 최대 3회 재시도
  - [ ] 캐시 적중 시 네트워크 호출 0회
  - [ ] 로그·캐시 메타·예외 메시지에 `crtfc_key` 값 미포함 테스트
  - [ ] (수동, 키 필요) 실제 `company.json` 1건 호출 성공 기록

### F-02 기업 마스터 수집 (M1, Must)

- **설명**: `corpCode.xml`(전체 고유번호) + 상장사 `company.json`(기업개황) → `Entity`.
- **인터페이스**:
  ```python
  def fetch_corp_codes(client: DartClient) -> list[dict]        # corp_code, corp_name, stock_code, modify_date
  def fetch_company_profiles(client: DartClient, corp_codes: list[str]) -> Iterator[dict]
  def build_entities(corp_codes: list[dict], profiles: Iterable[dict]) -> Iterator[Entity]
  # CLI: python -m kgraph.ingest.dart.corp_master --listed-only
  #   [v0.2.2] --listed-only = corpCode.xml에서 종목코드(stock_code, [0-9A-Z]{6})를 가진 법인만 Entity화하고 기업개황을 호출.
  #   "현재 상장"이 아니라 "종목코드 보유" 기준이므로 corp_cls E(상장폐지·SPAC·리츠·외국법인 등)도 포함된다(실데이터 4,023 = Y/K/N 2,770 + E 1,253).
  #   종목코드 판정은 영숫자 6자리 정규식으로 한다(숫자 전용 검사 금지).
  ```
  - 출력: `data/normalized/entities/dart_master.jsonl`, `data/normalized/evidence/dart_master.jsonl`
  - market: 기업개황 `corp_cls`(Y=KOSPI, K=KOSDAQ, N=KONEX, E=기타) 매핑
  - 비상장 법인은 corpCode 정보만으로 Entity 생성(개황 호출은 상장사만; 호출 수 절약)
- **완료 조건**:
  - [ ] 종목코드 보유 corp_code 전원이 Entity로 생성 (SC-01 근거 수치 출력 — [v0.2.2, D-61] 분모는 corp_cls ∈ {Y,K,N}, E는 별도 집계)
  - [ ] 각 Entity에 기업개황 evidence 1개(source_type=DART_API, api_endpoint="company", filer_id=해당 corp_code [v0.2, CR-05])
  - [ ] 재실행 시 동일 결과(결정론), 증분 실행 시 이미 받은 개황은 캐시 사용

### F-03 지분 데이터 수집 (M1, Must)

- **설명**: 정기보고서 주요정보 중 **타법인 출자현황**(`otrCprInvstmntSttus`)과 **최대주주 현황**(`hyslrSttus`)을 사업연도별로 수집해 `HOLDS_SHARES` 관계 후보를 만든다. 상대방 식별은 F-08에 맡기고, 여기서는 원문 이름을 보존한다.
- **입력**: 상장사 corp_code 목록, `bsns_year`, `reprt_code`(기본 11011=사업보고서)
- **인터페이스**:
  ```python
  def fetch_investments(client, corp_code: str, bsns_year: int, reprt_code: str = "11011") -> list[dict]
  def fetch_major_shareholders(client, corp_code: str, bsns_year: int, reprt_code: str = "11011") -> list[dict]
  def to_raw_relations(rows: list[dict], kind: Literal["investment", "major_shareholder"],
                       corp_code: str, bsns_year: int) -> Iterator[RawRelation]
  class RawRelation(BaseModel):          # F-08 입력 포맷
      rel_type: RelType
      src_ref: EntityRef
      dst_ref: EntityRef
      props: dict
      basis_date: date
      disclosed_at: date
      evidence: Evidence
  class EntityRef(BaseModel):
      corp_code: str | None              # 이미 알면
      name_raw: str
      kind_hint: EntityKind | None       # 최대주주의 개인/법인 구분 등
  # CLI: python -m kgraph.ingest.dart.ownership --year 2025 [--corp 00000000]
  ```
  - 출력: `data/normalized/raw_relations/ownership_{year}.jsonl`
  - 숫자 문자열("1,234", "-") 정규화, 지분율은 % 실수
  - `disclosed_at`은 응답의 `rcept_no` 앞 8자리(접수일)에서 도출
  - 최대주주현황의 "계" 행, 합계 행은 관계로 만들지 않음
  - [v0.2, CR-05] Evidence는 (보고서, API) 단위 1개(evidence_id 해시에 doc_locator·snippet이 비어 있으므로 같은 보고서 행들이 공유). `filer_id` = 조회한 `corp_code`(제출 회사). 타법인출자현황은 filer = src(출자자), 최대주주현황은 filer = dst(피출자 회사)
  - [v0.2, CR-01] 최대주주현황 행의 props:
    - `share_class`: `stock_knd` 정규화(보통주·의결권 있는 주식 → COMMON, 우선주 → PREFERRED, 그 밖 → OTHER). 매핑 표는 `config/share_class_map.yaml`로 두고 실데이터 표본으로 확정(`04_ontology_spec.md` 11장 미확인 사항)
    - `holder_role`: `relate`가 최대주주 본인을 뜻하면 LARGEST_SHAREHOLDER, 그 외 RELATED_PARTY. 판정 규칙은 실데이터 `relate` 값 분포를 보고 확정해 `config/holder_role_map.yaml`로 둔다
    - `holder_relation_raw`: `relate` 원문 그대로
    - 타법인출자현황 행은 세 키 모두 넣지 않는다(None). [v0.2.3] 피출자명의 종류 표기 → share_class는 F-03이 아니라 F-08이 채운다(D-75)
  - [v0.2] 같은 주주의 보통주·우선주는 별도 RawRelation 2개(합치지 않음)
  - [v0.2.3, D-80] **최대주주현황 원천 행 전처리**(`ontology/neo4j_mapping.md` 2.7, yaml 키 `ditto_marks`·`fallback_first_row_if_none` — yaml은 architect 확정본을 읽기만 한다). 같은 rcept_no 안, API 응답 순서 기준:
    1. ditto 표기(`"`, `〃`, `//` 등 yaml 목록, 공백 제거 후 완전 일치): `nm`이 ditto → 앞 행의 `nm`·`relate`를 물려받음 / `stock_knd`가 ditto → 앞 행 원문 `stock_knd`로 분류 / `relate`만 ditto(nm은 다름) → 물려받지 않고 RELATED_PARTY(앞 행이 "본인"이어도). `holder_relation_raw`는 ditto 원문 그대로. 첫 행이 ditto면 원문대로 분류하고 리포트
    2. 열 어긋남: `nm`(공백 제거)이 주식 종류 단어(`보통주`, `보통주식`, `우선주`, `우선주식`, `종류주식`)와 완전 일치하면 그 행은 관계로 만들지 않고 건너뜀(skip 사유 `column_shift`, 리포트)
    3. LARGEST 0명 보고서 fallback: 매핑 표로 판정한 뒤 보고서에 LARGEST가 0명이면, 첫 행 주주(정규화 이름이 같은 행 전부)의 행별 지분율 최댓값이 보고서 안 최댓값과 같을 때만 그 주주를 LARGEST_SHAREHOLDER로 한다. 아니면 0명 그대로. fallback 행도 같은 값을 쓰고 별도 속성으로 구분하지 않는다(리포트 목록으로 추적)
- **완료 조건**:
  - [ ] 응답 샘플(픽스처) 기반 파싱 테스트: 숫자·결측·합계 행 처리
  - [ ] 모든 RawRelation에 rcept_no·filer_id 포함 evidence
  - [ ] [v0.2] 최대주주현황 RawRelation 전부 share_class·holder_role 보유, 보통주·우선주 동시 보유 행이 2개로 유지되는 테스트
  - [ ] [v0.2] 실데이터 `stock_knd`·`relate` 값 빈도표 리포트(매핑 미적용 값 목록 포함)
  - [ ] [v0.2.2] 실행 리포트에 다음 3항목 포함(나오면 architect에 전달): (1) `share_class_map`·`holder_role_map` **매핑 미적용 값** 목록(D-66, D-67 — architect가 spec 부록 A/B 값만 추가), (2) **LARGEST_SHAREHOLDER 0명 보고서** 목록(보고서당 복수 LARGEST는 정상, D-67), (3) **정기 제출 기간(다음 해 2~4월) 밖 접수 보고서** 수·목록(rcept_no, corp_code, bsns_year, 접수일 — 정정본 추정, D-70·T-35 입력)
  - [ ] [v0.2.3, D-80] 전처리 단위 테스트: ditto 3종(nm ditto → 앞 행 nm·relate 승계, stock_knd ditto → 앞 행 값, relate만 ditto → RELATED_PARTY), 첫 행 ditto, `column_shift` 건너뛰기, LARGEST fallback 적용/미적용(첫 행 ≠ 최대 지분이면 0명 유지), spec 부록 A.2·B.2 추가 값 분류
  - [ ] [v0.2.3, D-80] 실행 리포트에 `largest_inferred_reports`(fallback 적용 보고서 목록: rcept_no, corp_code, 지정된 주주명)와 `reports_without_largest`(fallback 후에도 0명인 보고서)를 **둘 다** 기록, `column_shift` 건너뛴 행 수·보고서 목록 기록
  - [ ] [v0.2.3, D-80] 원응답 캐시로 FY2025·FY2022 산출물 재생성 시 architect 재계산 수치 재현: LARGEST 0명 보고서 FY2025 2·FY2022 4, stock_knd 매핑 미적용 16·1행(다르면 차이 원인을 리포트에 기록). 재생성은 DART 호출 0(실행 전후 사용량 기록)
  - [ ] 실행 리포트: 대상 회사 수, 데이터 반환 회사 수, 013(데이터 없음) 회사 수, 오류 수 (SC-02 근거)
  - [ ] [v0.2.5, D-109 R-1] **범위 밖 지분율**: 원천 지분율이 0~100 밖이면 그 행의 `share_ratio`를 None으로 두고 관계는 그대로 낸다(`neo4j_mapping.md` 2.3 v0.1.3). 실행 리포트에 건수(`anomalies.ratio_out_of_range`)와 행 목록 `ratio_out_of_range_rows`(corp_code, rcept_no, API, 원문 이름, 원문 값)를 기록. 단위 테스트: 범위 밖 값 → None + 목록 1행, 0·100 경계값은 유지 (구현 T-43)
  - [ ] [v0.2.5, D-108] **SC-02 분모 지표**: 실행 리포트에 `corps_with_actual_investment_rows` = 타법인출자현황에서 **실제 투자 행**(피출자 이름이 "-"·합계·빈 값 등이 아닌 행) 1개 이상 제출한 회사 수(PRD SC-02 분모, 판정 규칙은 `scripts/t34_sc02_gap.py`와 같게). 기존 `corps_with_investment_rows`는 이름을 유지하고 의미를 "API 행 1개 이상 회사 수('-'·합계 행 포함)"로 리포트·코드 주석에 명시 (구현 T-43)
  - [ ] 한도 오류 시 중단 지점부터 재개 가능(진행 상태 파일)

### F-04 재무 주요계정 수집 (M2, Must)

- **설명**: 단일회사 주요계정(`fnlttSinglAcnt`) 또는 다중회사 주요계정(`fnlttMultiAcnt`)으로 연간 6개 계정 수집 → `FinancialFact`. 연결(CFS) 우선, 없으면 별도(OFS).
- **인터페이스**:
  ```python
  def fetch_key_accounts(client, corp_codes: list[str], bsns_year: int) -> Iterator[FinancialFact]
  # CLI: python -m kgraph.ingest.dart.financials --year 2025
  ```
  - 계정 매핑 표(`config/account_map.yaml`): 계정명 변형("매출액", "수익(매출액)", "영업수익" 등) → FinAccount
  - [v0.2] 착수 전 FinancialFact ID 형식 확정 필요(CR-09, 3장 U-03). Evidence에 `filer_id` 채움(CR-05)
- **완료 조건**:
  - [ ] 매핑되지 않은 계정명 목록을 리포트로 출력
  - [ ] 상장사 표본 20개 수작업 대조 시 6개 계정 값 100% 일치
  - [ ] 자산 = 부채 + 자본 검증(허용오차 0.1%) 실패 건 리포트

### F-05 공시 원문 수집·섹션 파서 (M2, Must, 난이도 상)

- **설명**: 공시 목록(`list.json`)에서 대상 보고서 접수번호를 찾고 원문(`document.xml`, ZIP)을 받아 목차 기준 섹션 트리로 파싱한다. 표는 행/열 구조를 보존한다.
- **인터페이스**:
  ```python
  def list_filings(client, corp_code: str | None, bgn_de: date, end_de: date,
                   pblntf_ty: str | None = None) -> list[FilingMeta]
  class FilingMeta(BaseModel):
      rcept_no: str; corp_code: str; corp_name: str; report_nm: str; rcept_dt: date; pblntf_ty: str | None
  def fetch_document(client, rcept_no: str) -> bytes
  def parse_document(raw_zip: bytes, rcept_no: str) -> ParsedDoc
  class Section(BaseModel):
      section_id: str           # "XI.3" 등 목차 번호 기반, 없으면 순번
      title: str
      level: int
      text: str                 # 표는 아래 tables로 분리, 본문에는 "[TABLE:n]" 자리표시
      tables: list[list[list[str]]]
      char_offset: int          # 문서 전체 평문 기준 시작 위치
  class ParsedDoc(BaseModel):
      rcept_no: str; report_nm: str; sections: list[Section]; plain_text_sha1: str
  ```
  - 저장: `data/raw/dart/document/{rcept_no}.zip`, `data/normalized/docs/{rcept_no}.json`
  - [v0.2, CR-05] `FilingMeta.corp_code`가 이후 DART_DOC 근거의 `filer_id`가 된다(F-16이 사용)
- **완료 조건**:
  - [ ] 서로 다른 형식의 사업보고서 10건(연도·회사 규모 다양)에서 대목차(I~XII) 인식률 100%
  - [ ] 표 셀 내용이 원문과 일치(표본 5개 표 수작업 대조)
  - [ ] 파싱 실패 시 예외가 아닌 `ParsedDoc(sections=[전체 텍스트 1개])` + 경고 로그

### F-06 주요사항보고서 이벤트 수집 (M3, Must)

- **설명**: DS005 주요사항보고서 API 중 신용 이벤트 계열(부도발생 `dfOcr`, 영업정지 `bsnSp`, 회생절차 개시신청 `ctrcvsBgrq`, 해산사유 발생 `dsRsOcr`, 채권은행 등의 관리절차 개시 `bnkMngtPcbg`, 관리절차 중단 `bnkMngtPcsp`, 소송 등의 제기 `lwstLg`)를 기간별로 수집해 `Event` 생성. 엔드포인트명은 구현 시 공식 개발가이드로 재확인한다.
- **인터페이스**:
  ```python
  EVENT_ENDPOINTS: dict[EventType, str]
  def fetch_events(client, corp_codes: list[str], bgn_de: date, end_de: date,
                   types: list[EventType] | None = None) -> Iterator[Event]
  ```
  - [v0.2] 착수 전 `Event.event_id` 형식 확정 필요(CR-09, 3장 U-03). Evidence에 `filer_id` 채움(CR-05)
- **완료 조건**:
  - [ ] 기간 2022-01-01~2024-12-31에서 태영건설 채권은행 관리절차 개시 이벤트가 수집됨(수동 확인 1건)
  - [ ] 각 Event에 rcept_no evidence
  - [ ] 엔드포인트별 응답 픽스처 파싱 테스트

### F-07 기업집단 계열 수집 (M2, Should)

- **설명**: 공정위 기업집단포털(공공데이터포털 OpenAPI)에서 대규모기업집단과 소속회사 목록을 받아 `GROUP` 엔터티와 `MEMBER_OF_GROUP` 관계 생성. 별도 키가 필요하므로 PRD Q7 결정 후 착수. 키를 못 받으면 대안(사업보고서 "계열회사 현황" 섹션을 F-14/F-15로 추출)으로 전환.
- **인터페이스**:
  ```python
  def fetch_groups(year: int) -> Iterator[Entity]                 # kind="GROUP"
  def fetch_group_members(group_id: str, year: int) -> Iterator[RawRelation]   # dst_ref=GROUP
  ```
- **완료 조건**:
  - [ ] 지정 연도 대규모기업집단 전부와 소속회사 수가 공정위 발표 수치와 일치
  - [ ] 소속회사 → corp_code 해소율 리포트(F-08 사용)

### F-08 엔터티 해소 (M1, Must, 난이도 상)

- **설명**: `RawRelation`의 `EntityRef`(이름 문자열)를 `entity_id`로 바꾼다. 타법인출자현황은 상대 법인명만 주므로 이 기능의 정확도가 그래프 품질을 좌우한다(SC-03).
- **후보 집합** [v0.2.3, D-76]: (a) **master** = F-02 상장사 엔터티(`entities/dart_master.jsonl`), (b) **corpCode 이름표(DIRECTORY)** = DART corpCode 전체 목록(약 12만, 비상장 포함)을 F-02 `build_entities`로 만든 Entity(entity_id = corp_code, market = F-02 규칙대로 UNLISTED). 같은 corp_code면 master가 우선(이름표 이름은 master 엔터티의 추가 이름으로만 쓰임). 이름표 후보는 **EXACT·ALIAS(엄격 키·별칭·변형 키 완전 일치)로만** 매칭하고, **FUZZY는 master 후보에만** 쓴다(`FuzzyParams.pool` 기본 `"master"`; `"all"`로 바꾸려면 T-32 검수에서 DIRECTORY·FUZZY 정확도 근거 필요). 영문 전용 이름은 이름표·변형 키를 쓰지 않는다. 근거: 끝점 해소율 master만 9.2% → 이름표 포함 44.7%(T-20 표본), 이름표가 없으면 같은 비상장사가 표기마다 다른 UNR 노드로 갈라져 CQ-08·경로 질의가 끊긴다. 한계(문서화 필수): 이름표는 **현재 이름** 기준이라 FY2022 원문 이름을 이후 다른 회사가 쓰게 되었으면 오매칭될 수 있다(시점별 이름 이력은 M1 범위 밖).
- **규칙(우선순위 순)**: (1) corp_code 직접 제공 (2) 정규화명 완전 일치가 유일 (3) 별칭/구상호 일치 (4) 유사도(편집거리, master 후보만) 임계값 이상이 유일하고 2위와 격차 충분 (5) 실패 → `UNR:` 미해소 엔터티 생성. [v0.2.3, D-76] (2)·(3)에서 같은 키의 후보가 2개 이상이면 법인 형태가 같은 후보가 1개면 그것 → 상장사가 정확히 1개면 그것 → 아니면 UNR(모호, 리포트에 후보 기록). (4)의 가드(키 길이 ≥ 6, 앞 2글자 일치, 숫자열 일치, 1·2위 격차 ≥ 0.05 — T-20 `FuzzyParams`)는 D-76 조건으로 확정. 개인(kind_hint=PERSON)은 `PER:` 생성, 해소 시도 안 함. 해외 법인명(영문, "Co., Ltd." 등)은 해소를 시도하지 않고 `UNR:` 미해소 엔터티로 만든다. [v0.2] "해외 표시" 필드는 0.4 `Entity`에 없으며 M1 CQ에 필요하지 않아 **M2 검토**로 미룬다(3장 U-05). M1에서는 `resolve_report.csv`에 `foreign_like=Y` 열로만 기록한다. [v0.2.1, D-47] 법인 형태 처리((유)/유한회사/(재)/영문 "Co., Ltd." 등)가 매칭에 필요하면 F-08이 `resolve/` 안의 자체 매칭 키 함수로 확장한다(기본은 `ids.normalize_corp_name` 결과에 추가 규칙 적용). `ids.normalize_corp_name` 자체는 바꾸지 않는다(UNR: ID 안정성). `UNR:` ID는 항상 `ids.make_unresolved_id(...)`로 만든다 — [v0.2.3, D-77] 인자는 원문명이 아니라 `clean_name(원문명).main`(정리명).
- **인터페이스**:
  ```python
  class Resolver:
      def __init__(self, entities: Iterable[Entity], alias_file: Path | None = None, *,
                   directory: Iterable[Entity] | None = None,      # [v0.2.3, D-76] corpCode 이름표 Entity (None이면 master만)
                   fuzzy: FuzzyParams | None = None): ...          # [v0.2.3] pool 기본 "master"
      def resolve(self, ref: EntityRef, context_corp_code: str | None = None) -> Resolution
  class Resolution(BaseModel):
      entity_id: str
      method: Literal["CORP_CODE", "EXACT", "ALIAS", "FUZZY", "UNRESOLVED", "PERSON"]
      score: float
      candidates: list[tuple[str, float]]   # 상위 3개
      # (T-20 구현의 추가 필드 detail·foreign_like·name_clean·kind·share_class_hint는 기본값 있는 확장 필드로 유지)
      candidate_source: Literal["MASTER", "DIRECTORY"] | None = None
          # [v0.2.3, D-76·D-84] 선택된 entity_id의 출처. master에 있으면 MASTER, 이름표에만 있으면 DIRECTORY,
          #   UNRESOLVED·PERSON이면 None. resolve_report.csv·SC-03 검수 시트에 같은 이름의 열로 기록
  def resolve_relations(raw: Iterable[RawRelation], resolver: Resolver, *,
                        log: ResolveLog | None = None, merge: MergeRule | None = DEFAULT_MERGE_RULE,
                        share_class_from_name: bool = True      # [v0.2.3, D-75] 기본 켬(T-30부터). 끄는 옵션은 유지
                        ) -> tuple[list[Relation], list[Entity], list[Evidence]]
  # CLI: python -m kgraph.resolve --in data/normalized/raw_relations --out data/normalized
  #   [v0.2.3] 기본: 이름표 사용, --fuzzy-pool master, 피출자명 종류 → share_class 켬
  #   끄는 옵션: --no-directory(master만 — SC-03 참고 수치용), --no-share-class-from-name
  ```
  - 출력: `relations/*.jsonl`, `evidence/*.jsonl`, 신규 `entities/unresolved.jsonl`(UNR:·PER:), [v0.2.3, D-76] **`entities/dart_directory.jsonl`**(이름표로 해소된 master 밖 법인만, entity_id = corp_code, market = UNLISTED, entity_id 오름차순), `resolve_report.csv`(이름, 결과, 방법, 점수, 후보, [v0.2.3] `candidate_source`), 합산·자기 루프·중복 리포트(`resolve_merged.csv`, `resolve_self_loops.csv`, `resolve_duplicates.csv`), 요약(`resolve_summary.json/.md` — 방법별·출처별 해소율)
  - [v0.2.3, D-75] **피출자명 주식 종류 → share_class**: `share_class`가 없는 행(타법인출자현황)에서 `clean_name`이 떼어 낸 종류 표기를 `props.share_class`로 옮긴다(분류 `neo4j_mapping.md` 2.6-1). 표기 없으면 None. relation_id 입력에 들어가므로 이 옵션을 T-30 이후 바꾸면 실데이터 초기화·재적재
  - [v0.2.3, D-77·D-78] **UNR:/PER: 이름 인자**: 0.4 `Entity.entity_id` 주석 그대로(UNR = 정리명, PER = 정리명 또는 동명이인 분리키). 분리·정리 규칙 적용 **후에** 아래 합산을 한다(`neo4j_mapping.md` 2.6-4)
  - 수작업 보정 파일 `config/alias_overrides.csv`(name_raw → entity_id) 지원
  - [v0.2, CR-02] `Relation.relation_id`는 해소된 src/dst로 `ids.make_relation_id(..., share_class=props.get("share_class"), ...)`를 호출해 만든다. `valid_to`는 채우지 않는다(F-09가 계산)
  - [v0.2.2, D-68] **같은 relation_id 입력 행 합산**: 끝점 해소 후 relation_id 입력 6개(rel_type, src_id, dst_id, basis_date, share_class 또는 "", primary evidence_id)가 같은 행 n개(≥2)를 1건으로 합친다. 필드별 규칙(shares·book_value_krw 합, share_ratio API별 규칙·상한 100, 원문 " / " 연결, holder_role LARGEST 우선, confidence 최솟값, `source_row_count`=n)은 **`ontology/neo4j_mapping.md` 2.5**를 그대로 따른다. `make_relation_id` 공식은 바꾸지 않는다
    - [v0.2.3, D-79] 보완 2건: (a) 타법인출자현황에서 서로 다른 지분율의 합이 100을 넘으면 100으로 자르지 않고 **최댓값**(최대주주현황은 기존대로 100 상한), (b) API 응답의 모든 필드가 같은 원천 행은 **1번만** 센다(합산·`source_row_count`에 넣지 않음, 리포트 기록)
  - [v0.2.2] **자기 루프 제거**: 해소 결과 src_id == dst_id인 관계는 출력에서 빼고 `resolve_report`에 사유와 함께 기록한다
- **완료 조건**:
  - [ ] 정규화·별칭·동명이인 케이스 단위 테스트
  - [ ] FUZZY 결과는 Relation.confidence에 반영(점수 그대로, 1.0 미만). 정형 API 관계라도 끝점 중 하나가 FUZZY면 confidence = FUZZY 점수(둘 다면 작은 값), 그 외 정형 API는 1.0 [v0.2, CR-08 — 0.4 주석과 일치]
  - [ ] [v0.2, v0.2.2] **합산 후** 출력 relations에 relation_id 중복 0건(합산 후에도 중복이면 버그 → 오류로 중단하고 해당 행 리포트)
  - [ ] [v0.2.2, D-68] 합산 단위 테스트: `neo4j_mapping.md` 2.5 표의 필드별 규칙 전부(otr share_ratio 같은 값 반복/다른 값 합, hyslr 합, 100 상한·이상치 리포트, 1행 관계는 `source_row_count` 키 없음)
  - [ ] [v0.2.2] 자기 루프(src_id == dst_id) 0건, 제거 건수·행이 리포트에 기록
  - [ ] 무작위 200건 검수용 시트 생성 스크립트 + 검수 결과 입력 시 정확도 계산 (SC-03)
  - [ ] 해소율(방법별 비율) 리포트
  - [ ] [v0.2.3, D-76] 이름표: 이름표 후보는 EXACT·ALIAS로만 해소되고 FUZZY 결과의 entity_id는 전부 master 소속(`candidate_source` = MASTER)인 테스트, 동명 후보 tie-break(법인 형태 → 상장사 1개 → UNR) 테스트, 영문 전용 이름이 이름표로 해소되지 않는 테스트. `entities/dart_directory.jsonl`에 master ID 0건
  - [ ] [v0.2.3, D-76] 해소율 리포트에 **출처별(MASTER/DIRECTORY) 건수·비율**. SC-03 해소율 주 수치 = 이름표 포함, 참고 수치 = `--no-directory`로 같은 입력을 해소한 결과(두 수치를 함께 보고). SC-03 검수 시트 200건에 `candidate_source` 열이 있고, DIRECTORY 해소분 비율이 전체 해소 결과의 비율과 맞게 들어감(층화 추출 또는 비율 차이 ±5%p 이내 확인 — 시트 머리에 두 비율 기록)
  - [ ] [v0.2.3, D-75] 피출자명 종류: "롯데칠성음료 보통주"/"…우선주" 행이 COMMON·PREFERRED 2관계(합산 안 됨), 종류 표기 없는 타법인출자 행은 share_class 없음
  - [ ] [v0.2.3, D-77·D-78] UNR 각주 변형 2개("X(주) (주1)"/"(주2)")가 같은 UNR: ID. 동명이인: 두산에너빌리티 박상현 2명·카카오 최용석 (주1)/(주2) 2명·코오롱글로벌 김종하 1명(합산, 리포트 "동명 구분 불가")·두산 박상현 1명 종류별 2관계(`neo4j_mapping.md` 2.6-3 표본)
  - [ ] [v0.2.3, D-79] 합산 보완: 파라다이스호텔 부산 69.52/100 → 100, 북팔 93.92/71.43 → 93.92, 완전 중복 행(강윤근) 1회

### F-09 그래프 적재기 (M1, Must)

- **설명**: 정규화 JSONL(Entity, Relation, Evidence, Event, FinancialFact)을 그래프 저장소에 멱등 적재. 저장 스키마(레이블·관계 타입·속성명·타입)는 **`ontology/neo4j_mapping.md`**(1~4장, 6장)를 따른다. 그 문서와 `ontology/kgraph.ttl`이 다르면 TTL이 우선이며 architect에게 알린다.
- **인터페이스**:
  ```python
  class GraphLoader:
      def __init__(self, settings: Settings): ...
      def ensure_schema(self) -> None            # neo4j_mapping.md 4장 DDL 그대로(IF NOT EXISTS, 재실행 안전)
      def load_entities(self, items: Iterable[Entity]) -> LoadStats
      def load_evidence(self, items: Iterable[Evidence]) -> LoadStats
      def load_relations(self, items: Iterable[Relation]) -> LoadStats   # evidence 미존재 시 거부
      def compute_valid_to(self) -> ValidToStats  # [v0.2, CR-03 / v0.2.5, D-109] 0.5절·매핑 6장(v0.1.3) 규칙으로 전체 관계의 valid_to 재계산
      def load_events(self, items: Iterable[Event]) -> LoadStats
      def load_financials(self, items: Iterable[FinancialFact]) -> LoadStats
      def coverage(self) -> dict                 # 엔터티 수(시장별), 관계 수(유형·method별), 연도별 관계 수
  class LoadStats(BaseModel): inserted: int; updated: int; rejected: int; reject_reasons: dict[str, int]
  class ValidToStats(BaseModel): closed: int; opened: int; unchanged: int   # opened = 이전 값이 지워진 수
  # CLI: python -m kgraph.store.load --all   (순서: ensure_schema → entities → evidence → relations → compute_valid_to)
  ```
  - [v0.2.3, D-76] **입력 파일**(`data/normalized/` 아래, M1): 엔터티 `entities/dart_master.jsonl`(F-02) + `entities/dart_directory.jsonl`(F-08, corpCode 이름표로 해소된 master 밖 법인, UNLISTED) + `entities/unresolved.jsonl`(F-08, UNR:·PER:), 근거 `evidence/*.jsonl`, 관계 `relations/*.jsonl`. 엔터티 파일은 관계보다 먼저 전부 적재한다 — `dart_directory.jsonl`이 빠지면 이름표로 해소된 끝점의 관계가 "존재하지 않는 엔터티"로 거부된다. 이름표 엔터티에 master에 없는 종목코드가 있으면(이론상 없음) UNLISTED로 두고 리포트
  - 관계는 relation_id 기준 MERGE (재적재 시 중복 없음). 패턴은 `neo4j_mapping.md` 4장 "적재 패턴"
  - Evidence는 `:Evidence` 노드로 저장하고 관계 속성 `evidence_ids`(LIST<STRING>)로 참조(D-23 확정)
  - [v0.2] **레이블 규칙**(`neo4j_mapping.md` 1.1): 모든 엔터티에 `:Entity`, kind별 `:Organization`/`:Person`(M2 `:BusinessGroup`/`:AnonymousCounterparty`), market ∈ {KOSPI, KOSDAQ, KONEX}인 ORG에 `:Listed` 추가. `config/hub_nodes.yaml` 노드에 `:Hub`(적재 후 별도 단계). 파생 속성 `search_text`(이름·영문명·별칭 결합), `ksic_div2`(`induty_code[:2]`)를 적재기가 계산
  - [v0.2] **속성 변환**: `basis_date`·`disclosed_at`·`valid_to`·`rcept_dt`는 Neo4j DATE(문자열 금지), `valid_to`가 None이면 속성을 만들지 않음. HOLDS_SHARES props의 `shares`는 `share_count`로 이름 변경(CR-07), `share_class`·`holder_role`·`holder_relation_raw`는 그대로(CR-01). Evidence `filer_id` 저장(CR-05)
  - [v0.2, CR-03] **valid_to 계산**: 0.5절 규칙. 범위 키 `(filer_id, api_endpoint, rel_type)`는 관계의 primary evidence에서 얻는다. "데이터 1행 이상 있는 보고서"는 해당 범위 키로 적재된 관계가 1개 이상 있는 보고서(rcept_no)로 판정한다(013 응답은 관계·근거를 만들지 않으므로 자연히 제외). 재적재·연도 추가 시 전체 재계산(멱등). M1은 STRUCTURED_API 관계만 대상. [v0.2.5, D-109] 보고서 순서 (basis_date, rcept_no)·`max(N.rcept_dt, disclosed_at)` 하한은 `neo4j_mapping.md` 6장 v0.1.3을 따른다(구현 T-42)
  - APOC 사용 여부는 integrator(F-32) 결정. 미사용 시 kind별 질의로 레이블 부여 — [v0.2.2] D-55로 미사용 확정, 적재는 `neo4j_mapping.md` 4.2 kind·market별 고정 레이블 질의(D-71)
  - [v0.2.2, D-71] **DDL v0.1.1**: `ensure_schema()`는 `neo4j_mapping.md` 4장 v0.1.1 DDL(첫 문장 `DROP INDEX holds_shares_relation_id IF EXISTS`, `relation_id` 관계 유니크 제약 5종 포함 15문장)을 그대로 실행한다. 기대 제약 7·인덱스 14. Enterprise 전용 제약 금지, 필수 속성은 Python에서 검사(4.1)
  - [v0.2.2, D-68] **입력 내 relation_id 중복 거부**: 한 번의 적재 입력 전체에서 같은 relation_id가 2개 이상이면 덮어쓰지 않고 전부 거부(`rejected`, 사유 `duplicate_relation_id`, 리포트에 ID 목록). 재적재(이전 실행과 같은 ID)는 기존대로 MERGE
  - [v0.2.2, CR-10] `source_row_count`(있을 때만)를 INTEGER 그대로 저장. 없으면 속성을 만들지 않음
  - [v0.2.2, D-71] **제약 위반 노출**: DB 유니크 제약 위반(ConstraintValidationFailed 등)을 삼키지 않는다 — 해당 배치를 실패로 `LoadStats.reject_reasons`에 집계하고 relation_id를 리포트·로그에 남긴다(조용한 누락 금지)
  - [v0.2.2, T-09a, D-65] **예약 키 보호**: `Relation.props`의 키가 관계 식별·메타 속성 이름(`relation_id`, `rel_type`, `src_id`, `dst_id`, `basis_date`, `disclosed_at`, `valid_to`, `method`, `confidence`, `evidence_ids`)과 같으면 그 속성을 덮어쓰지 않는다(해당 관계 거부, 사유 `reserved_prop_key`)
- **완료 조건**:
  - [ ] 픽스처 적재 2회 후 노드·관계 수 동일(멱등)
  - [ ] evidence 없는 관계, 존재하지 않는 엔터티를 가리키는 관계는 rejected로 집계
  - [ ] [v0.2] `ensure_schema()` 2회 실행 오류 없음, 생성된 제약·인덱스 목록이 `neo4j_mapping.md` 4장과 일치(cjk 분석기 미지원 시 문서의 대체안 적용 후 결과 기록)
  - [ ] [v0.2, CR-03] 픽스처 적재 후 `compute_valid_to()` 결과가 `ontology/examples.ttl`의 `kg:validTo` 값과 전부 일치(처분 지분 케이스 포함), 최신 스냅샷(FY2025)의 valid_to는 비어 있음
  - [ ] [v0.2, CR-03] 다음 보고서가 013(데이터 없음)인 경우 valid_to를 채우지 않는 테스트
  - [ ] [v0.2, CR-03] 연도를 나눠 적재(FY2022만 → FY2025 추가)해도 한 번에 적재한 결과와 valid_to가 같음
  - [ ] [v0.2] 저장된 관계에 `shares`/`is_related_party` 속성 없음, `share_count`는 INTEGER, 날짜 속성은 DATE 타입(타입 검사 질의)
  - [ ] [v0.2] 상장 ORG 전부 `:Listed` 레이블 보유, 비상장은 미보유(레이블·market 일관성 검사 질의)
  - [ ] [v0.2.2, D-71] 0.1.0 스키마(일반 인덱스 `holds_shares_relation_id` 존재) DB에서 `ensure_schema()` 실행 시 인덱스 제거·유니크 제약 생성 성공, 2회 실행 안전, 제약 7·인덱스 14가 4장과 일치
  - [ ] [v0.2.2] 한 입력에 같은 relation_id 2건 → 둘 다 덮어쓰지 않고 rejected(`duplicate_relation_id`), DB에 해당 ID 0건
  - [ ] [v0.2.2] `source_row_count` 있는 관계는 INTEGER로 저장, 없는 관계는 속성 없음
  - [ ] [v0.2.2] DB 유니크 제약 위반을 유도한 테스트에서 예외가 삼켜지지 않고 reject_reasons·리포트에 relation_id가 나타남
  - [ ] [v0.2.2, T-09a] props에 `relation_id` 등 예약 키가 있는 관계 → 저장된 식별자 값이 바뀌지 않음(거부 집계)
  - [ ] 전체 실데이터(상장사 + 1개 연도 지분) 적재 10분 이내
  - [ ] `coverage()` 결과가 F-22 `/meta/coverage`로 노출 가능한 형태
  - [ ] [v0.2.3, D-76] `coverage()`에 **이름표 엔터티 수를 별도 줄**(예: 키 `directory_entities` — `dart_directory.jsonl`에서 적재된 엔터티 수. 그래프에 출처 속성이 없으므로 센 방법(적재 시 파일 기준 집계 등)은 구현자가 정하고 리포트에 적는다. 새 노드 속성이 필요하면 architect 요청)로 보고. 시장별 집계에서는 UNLISTED에 포함되며, `:Listed` 레이블 0개. SC-01 수치(상장사 노드)는 이름표 적재 전후 같음
  - [ ] [v0.2.3, D-76] `--all` 적재가 `dart_directory.jsonl`을 포함하고, 이 파일을 뺀 적재에서는 이름표 끝점 관계가 rejected(존재하지 않는 엔터티)로 집계되는 테스트(픽스처 규모)

### F-10 RDF 내보내기(FIBO 정렬) + SHACL 검증 (M2, Should)

- **설명**: 그래프(또는 정규화 JSONL)를 ontology-architect의 온톨로지 IRI로 변환해 Turtle로 내보내고 `ontology/shapes.ttl`로 SHACL 검증. 금융기관 데이터와의 결합 가능성 증명용. IRI·타입·데이터타입 규칙과 "데이터 + kgraph.ttl을 한 그래프로 합쳐 검증" 주의점은 `ontology/neo4j_mapping.md` 7장을 따른다. [v0.2, CR-09] Event·FinancialFact IRI는 해당 ID 형식이 M2/M3에서 확정된 뒤 구현한다.
- **인터페이스**:
  ```python
  def export_rdf(out_path: Path, entity_ids: list[str] | None = None, as_of: date | None = None) -> int  # 트리플 수
  def validate_shacl(ttl_path: Path, shapes_path: Path = Path("ontology/shapes.ttl")) -> ShaclReport
  # CLI: python -m kgraph.store.rdf_export --out data/export/kg.ttl
  ```
- **완료 조건**:
  - [ ] 픽스처 전량 내보내기 → SHACL 위반 0건
  - [ ] 실데이터 상장사 100개 서브셋 내보내기 → 위반 0건 또는 위반 목록 리포트
  - [ ] architect의 CQ SPARQL 질의(M1 CQ)가 내보낸 RDF에서 Neo4j 결과와 같은 답

### F-11 그래프 질의 서비스 (M1, Must)

- **설명**: 기업 검색, 단건 조회, 이웃 관계 조회, 근거 조회. 모든 상위 기능(F-12~F-22)이 이 계층만 통해 저장소에 접근한다.
- **인터페이스**:
  ```python
  class GraphService:
      def search_entities(self, query: str, limit: int = 10, listed_only: bool = False) -> list[Entity]  # 이름·별칭·종목코드
      def get_entity(self, entity_id: str) -> Entity | None
      def get_relations(self, entity_id: str, rel_types: list[RelType] | None = None,
                        direction: Literal["OUT", "IN", "BOTH"] = "BOTH", as_of: date | None = None,
                        min_confidence: float = 0.0, limit: int = 200) -> list[PathEdge]
      def get_evidence(self, evidence_ids: list[str]) -> list[Evidence]
      def get_financials(self, entity_id: str, years: list[int] | None = None) -> list[FinancialFact]
      def get_events(self, entity_id: str | None = None, since: date | None = None,
                     types: list[EventType] | None = None) -> list[Event]
      def subgraph(self, entity_ids: list[str], as_of: date | None = None) -> tuple[list[Entity], list[PathEdge]]
      # [v0.2.2, D-73] T-14 요청 수용 — 추가 공개 메서드 2개
      def get_relation(self, relation_id: str) -> PathEdge | None
          # CQ-06용 단건 조회. as_of 가시성·스냅샷 선택을 적용하지 않는다(ID로 지정한 엣지 그 자체의 근거를 보는 용도).
          # 없으면 None. traversed는 "FORWARD". 근거 상세는 get_evidence(edge.evidence_ids)로.
      def get_industry_peers(self, entity_id: str, limit: int | None = None) -> list[Entity]
          # CQ-09용. 기준 엔터티와 ksic_div2(induty_code[:2])가 같은 :Listed ORG 목록, 기준 엔터티 자신은 제외.
          # 정렬 name_ko → entity_id 오름차순(결정론). limit=None이면 전체. 기준 엔터티가 없거나 induty_code가 없으면 [].
  ```
  - [v0.2.2, D-73] **PathEdge 시점 값**: 0.4 `PathEdge`에 모델 필드를 추가하지 않고(F-00 재작업 회피, M1 최소화) `props`에 넣는 현 구현을 확정한다. 키 이름 고정: `basis_date`, `disclosed_at`(항상 있음), `valid_to`(없으면 None) — 값은 Python `date`(F-22 JSON에서는 ISO 문자열). 이 세 키는 PathEdge 출력 전용이며, `Relation.props` 입력에 넣으면 F-09가 예약 키로 거부한다. 필드 승격은 M2(F-22/F-24 착수 시) 재검토.
  - [v0.2.2, D-73] **검색 후보 상한**: `search_entities`는 정렬(`neo4j_mapping.md` 4.3 순서) 전 후보를 최대 1,000건까지만 가져온다. `limit`이 1,000을 넘으면 1,000으로 자른다.
  - [v0.2.2, D-73] **min_confidence 적용 순서**: 가시성 필터 → 0.5절 스냅샷 선택 → `min_confidence` 필터. 따라서 최신 스냅샷이 임계값 미만이면 그 쌍은 결과에서 빠지며, 임계값을 넘는 더 오래된 스냅샷으로 대체되지 않는다(F-12도 같은 순서).
  - [v0.2] 질의 구현은 `ontology/neo4j_mapping.md` 5장과 `ontology/cq_queries/CQ-0N.cypher`(architect 작성, Neo4j 미실행 상태)를 출발점으로 한다. 실행해 보고 고친 부분은 architect에게 알린다.
  - [v0.2] `as_of=None`은 이 계층에서 `date.today()`로 바꾼 뒤 Cypher 파라미터 `$as_of`에 **항상 DATE로** 넘긴다(null·문자열 금지).
  - [v0.2, CR-04] `get_relations`는 가시성 필터 후 0.5절 스냅샷 선택(키에 share_class 포함, 최종 동률 relation_id 오름차순)을 적용해 반환한다. 평행 출처(키가 다른 같은 사실)는 둘 다 반환.
  - [v0.2.3, CR-11] 스냅샷 그룹 키에 출처 구분 `r.holder_role IS NOT NULL`을 추가한다(0.5절, `neo4j_mapping.md` 5.2 — `service.py` `_SNAPSHOT`, T-14b).
  - [v0.2, CR-01] 반환 `PathEdge.props`의 HOLDS_SHARES 키는 0.4절 이름(`shares`, `share_class`, `holder_role`, `holder_relation_raw`)으로 되돌려 준다(저장명 `share_count` → `shares`). CQ-02 합계 지분율은 share_class=COMMON 행만 더한다.
- **완료 조건**:
  - [ ] 0.5절 `as_of` 규칙 테스트(픽스처의 시점 다른 동일 관계로 검증)
  - [ ] [v0.2] 픽스처: 보통주·우선주 동시 보유 주주가 2행으로, 평행 출처가 2행으로, 처분 지분이 최신 as_of에서 0행으로 나오는 테스트
  - [ ] [v0.2] 스냅샷 동률(basis_date·disclosed_at·confidence 동일) 케이스에서 relation_id 오름차순 첫 건이 선택되는 테스트
  - [ ] [v0.2.3, CR-11] 같은 쌍에 타법인출자현황 행(share_class = 이름 유래 COMMON, holder_role 없음)과 최대주주현황 행(COMMON)이 있으면 2행 모두 반환(validate.py 회귀 검사와 같은 케이스: CQ-01 라온홀딩스 2행 유지)
  - [ ] 종목코드("005930" 형식)와 이름 부분일치 검색 테스트
  - [ ] M1 CQ-01, 02, 06, 07, 08, 09가 이 API로 답 가능(F-28 골든 질의)
  - [ ] [v0.2.2, D-73] `get_relation`: 존재 ID → PathEdge(현재 as_of에 안 보이는 처분 지분 관계도 반환), 없는 ID → None
  - [ ] [v0.2.2, D-73] `get_industry_peers`: 픽스처에서 자기 제외·비상장 제외·정렬 결정론, induty_code 없는 엔터티 → []
  - [ ] [v0.2.2, D-73] 반환 PathEdge.props에 `basis_date`·`disclosed_at`(date)·`valid_to`(date 또는 None) 존재
  - [ ] [v0.2.2, D-73] min_confidence 테스트: 최신 스냅샷 confidence < 임계값 · 과거 스냅샷 ≥ 임계값인 쌍이 0행

### F-12 경로·노출 탐색 (M1, Must)

- **설명**: 두 기업 간 경로 탐색과, 한 기업 기준 k홉 노출 기업 목록. 방향 규칙: 지분 관계는 양방향 탐색하되 `traversed`로 방향을 기록하고 `side`를 계산한다.
- **인터페이스**:
  ```python
  MAX_PATH_ROWS = 20000  # [v0.2.4] paths.py 모듈 상수. Cypher 행 안전 상한

  class PathFinder:
      def __init__(self, svc: GraphService, hub_ids: list[str] | None = None,
                   hub_file: str | os.PathLike | None = None): ...
          # [v0.2.4] hub_ids 우선. 없으면 hub_file → 환경변수 KGRAPH_HUB_FILE → config/hub_nodes.yaml(없으면 빈 목록)
      last_query_info: dict  # [v0.2.4] 마지막 호출 진단값(아래). 인스턴스 상태 → 요청마다 새 인스턴스(공유 금지)
      def find_paths(self, src_id: str, dst_id: str, max_hops: int = 4, rel_types: list[RelType] | None = None,
                     as_of: date | None = None, min_confidence: float = 0.0, limit: int = 10,
                     exclude_persons: bool = True) -> list[Path]
          # 홉 오름차순, 같은 홉은 score(대표 엣지 confidence 곱) 내림차순, 그다음 노드열
      def exposure(self, entity_id: str, max_hops: int = 3, rel_types: list[RelType] | None = None,
                   as_of: date | None = None, listed_only: bool = True, min_confidence: float = 0.0,
                   limit: int = 100, exclude_persons: bool = True) -> list[ExposureItem]
          # 홉 수 오름차순 → 노드열(경로) 수 내림차순 → entity_id
  ```
  - [v0.2.4, D-92] **인터페이스 추가 4건(T-21 구현 확정, 기존 호출과 호환)**:
    1. `exclude_persons=True`: 개인(`:Person`) 노드를 경로 **중간** 노드로 쓰지 않음. 끝점(src/dst/entity_id)이 개인인 것은 허용. False면 중간 개인 허용.
    2. 생성자 `hub_ids`/`hub_file`: 허브 목록 주입(테스트·API용). 허브도 끝점은 허용, 중간 노드만 제외.
    3. `last_query_info` 키 고정: `hub_ids_excluded: list[str]`, `persons_excluded_as_intermediate: bool`, `as_of: date`(해석된 값), `rows: int`(Cypher 행 수), `truncated: bool`(행 수가 `MAX_PATH_ROWS`에 도달해 결과가 불완전할 수 있음, 경고 로그 동반). "결과에 허브 제외 사실 표시"는 이 속성으로 충족한다(0.4 모델 필드 추가 없음).
    4. 대표 엣지 `PathEdge.props`의 `alt_relation_ids: list[str]`, `alt_evidence_ids: list[str]`: 같은 위치(노드 쌍)에서 대표로 뽑히지 않은 후보 관계와 그 근거. 후보가 대표 하나뿐이면 빈 리스트. F-11 PathEdge 출력 전용 키(`basis_date` 등, D-73)와 같이 **출력 전용** — `Relation.props` 입력에 쓰지 않는다.
  - [v0.2.4, D-92] **대표 엣지 선택 순서**(위치마다): (1) 0.5절 스냅샷 키 그룹별 첫 건 (2) `min_confidence` 필터 (3) 남은 후보 중 confidence 최대(동률은 스냅샷 정렬 순서). 어느 위치든 후보 0이면 그 노드열 제외. `Path.score` = 대표 엣지 confidence 곱.
  - [v0.2.4, D-92] **side 판정 기준**: 대상 기업별로 **최소 홉 경로들만** 본다. 그 경로들의 모든 엣지 `traversed`가 BACKWARD → UPSTREAM, 모두 FORWARD → DOWNSTREAM, 그 외(최소 홉 경로 간 방향이 다르거나 한 경로 안에 섞임) → MIXED. 더 긴 경로의 방향은 side에 반영하지 않는다(CQ-05 expected와 일치). 대표 경로는 (홉, score) 상위 최대 3개.
  - [v0.2.4, D-93 — 사용자 확인 필요] **`rel_types=None` 기본 정책**: 전 관계 유형을 탐색한다(현 구현 유지). 같은 위치에 서로 다른 유형이 평행하면 위 선택 순서대로 confidence 최대 하나가 대표가 되고, 다른 유형 관계는 `alt_relation_ids`로 붙는다(예: HOLDS_SHARES 1.0 대표, GUARANTEES 0.88 alt). M1 실데이터는 HOLDS_SHARES만 적재되므로 혼합은 픽스처에서만 생긴다. 유형별 의미가 필요한 호출자는 `rel_types`를 지정한다. M2(F-15 보증·신용보강 적재) 착수 시 재검토.
  - 허브 노드(관계 수 상위, 예: 국민연금공단·대형 금융지주 등) 경유 폭발 방지: `config/hub_nodes.yaml`의 노드는 경로 중간 노드로 쓰지 않음(기본), 결과에 그 사실을 표시
  - [v0.2] **질의와 집계의 분리**(`neo4j_mapping.md` 5.3~5.4, `04_ontology_spec.md` 7장): Cypher는 **경로 단위 행**(노드열 + 엣지 목록)만 반환하고, 기업 단위 집계(최소 홉, 대표 경로 최대 3개, side 판정, 평행 관계 중 대표 엣지 선택)는 Python에서 한다. SPARQL(F-10 대조)과 같은 행 모양을 유지하기 위함
    - 경로의 모든 관계에 가시성 조건(0.5절), 중간 노드 개인 제외, 허브 제외(`$hub_ids` 또는 `:Hub`), 노드 중복 금지
    - 평행 관계: 노드열만 필요한 경우 DISTINCT 노드열, 근거가 필요한 경우 엣지 수준 경로를 모두 받아 노드열별로 0.5절 스냅샷 규칙(+ confidence 곱 최대, [v0.2.3, CR-11] 키에 출처 구분 포함 — F-11과 같은 키)으로 대표 경로 1개를 고르고 나머지 관계의 evidence_ids는 보조 근거로 붙일 수 있다
    - `max_hops`는 Cypher 파라미터로 받을 수 없으므로 Python에서 정수·상한(6) 검사 후 질의 문자열에 삽입
    - 성능 부족 시 QPP 패턴(`neo4j_mapping.md` 5.1)으로 교체 — 실측 후 결정
- **완료 조건**:
  - [ ] 픽스처에서 알려진 3홉 경로를 찾고, 존재하지 않는 경로는 빈 리스트
  - [ ] [v0.2] 픽스처(examples.ttl 구조)에서 `ontology/cq_queries/CQ-03/04/05.expected.json`과 같은 노드열·side 결과(as_of 최신, 2023-12-27 두 시점)
  - [ ] `max_hops` 상한 6 강제(초과 시 ValueError)
  - [ ] 실데이터 성능 SC-05 (p95 2초) — F-28이 측정
  - [ ] 모든 Path의 모든 edge에 evidence_ids 존재(SC-06)
  - [ ] [v0.2.4] 개인 중간 제외·끝점 허용·`exclude_persons=False` 해제, 허브 중간 제외·끝점 허용·`last_query_info` 기록, 평행 관계 대표+alt, 행 상한 도달 시 `truncated=True`(상한 monkeypatch) — T-21/T-22에서 확인됨

### F-13 파급 분석 엔진 (M3, Must, 난이도 상)

- **설명**: 이벤트 대상 기업에서 관계를 따라 충격을 전파해 영향 기업을 점수화·분류한다. **LLM을 쓰지 않는 결정론적·설명 가능한 규칙 모델**이며, 파라미터는 `config/impact.yaml`.
- **전파 규칙(v1, 기본값은 백테스트로 조정)**:

  | 부실 기업 D와의 관계 | 영향받는 쪽 | 기본 가중치 w |
  |---|---|---|
  | 영향 쪽이 D의 지분 보유(HOLDS_SHARES, 영향→D) | 출자자 | 장부가액/출자자 자기자본(상한 1); 재무 없으면 지분율/100 x 0.5 |
  | 영향 쪽이 D의 채무 보증(GUARANTEES/CREDIT_ENHANCEMENT, 영향→D) | 보증인 | 보증액/보증인 자기자본(상한 1); 없으면 0.5 |
  | 영향 쪽이 D에 공급(SUPPLIES_TO, 영향→D) | 공급사(매출채권) | 매출비중/100 |
  | D가 영향 쪽 지분 보유(D→영향) | 피출자 자회사 | 0.3 x 지분율/100 (지원 중단) |
  | D가 영향 쪽을 위해 보증(D→영향) | 피보증인 | 0.4 (보증 소멸 위험) |
  | 같은 기업집단(MEMBER_OF_GROUP 공유) | 계열사 | 0.2 |

  - 경로 점수 = Π(w_i x confidence_i) x decay^(hops-1), decay 기본 0.5. 노드 점수 = 최대 경로 점수. 최대 홉 기본 3.
  - 방향: 위 규칙으로 도달 = NEGATIVE. 동일 KSIC 업종 상장사 중 연결 경로가 없는 상위 N개 = POSITIVE_HYPOTHESIS(점수 상한 0.1, rationale에 "가설: 경쟁사 반사이익 가능성, 공시 근거 없음" 명시). Q8 결정에 따라 비활성화 가능.
  - `rationale`은 템플릿 문장(예: "{A}는 {D}의 지분 {r}%를 보유(장부가 {v}억원, 자기자본의 {p}%) [근거: {rcept_no}]")
- **인터페이스**:
  ```python
  class ImpactEngine:
      def __init__(self, svc: GraphService, finder: PathFinder, params: ImpactParams): ...
      def simulate(self, event: Event, as_of: date | None = None, max_hops: int = 3,
                   top_k: int = 50, listed_only: bool = True) -> ImpactResult
  class ImpactParams(BaseModel): ...   # config/impact.yaml 로드, 위 표 값
  ```
  - `limitations` 기본 문구: 공시 관계만 반영, 비공시 PF/ABCP 미포함, 익명 거래처 미반영 등
- **완료 조건**:
  - [ ] 픽스처에서 손으로 계산한 점수와 일치(5개 케이스)
  - [ ] as_of 이후 공시 관계가 결과에 섞이지 않음(누수 테스트)
  - [ ] 동일 입력 동일 출력(결정론)
  - [ ] 실데이터 3홉 시뮬레이션 5초 이내
  - [ ] 모든 ImpactItem에 best_path와 rationale 1개 이상(POSITIVE_HYPOTHESIS 제외)

### F-14 추출 대상 섹션 선별·청크 (M2, Must)

- **설명**: `ParsedDoc`에서 관계 정보가 있는 섹션만 골라 LLM 입력 청크로 만든다. 비용 통제의 핵심.
- **대상 섹션(초안)**: 사업보고서 "II. 사업의 내용"(주요 매출처·원재료 매입처), "대주주 등과의 거래내용"(채무보증·담보), "그 밖에 투자자 보호를 위하여 필요한 사항" 중 우발부채·채무보증·약정(PF 신용보강), 연결재무제표 주석 중 우발부채·약정사항. 키워드 사전 `config/extract_sections.yaml`.
- **인터페이스**:
  ```python
  class Chunk(BaseModel):
      chunk_id: str; rcept_no: str; section_id: str; section_title: str
      text: str                 # 표는 마크다운 표로 직렬화
      char_start: int; char_end: int
      target_rel_types: list[RelType]
  def select_chunks(doc: ParsedDoc, max_chars: int = 12000) -> list[Chunk]
  ```
- **완료 조건**:
  - [ ] F-29 정답셋 문서에서 정답 관계가 들어 있는 섹션의 **95% 이상**이 선택됨(섹션 재현율)
  - [ ] 문서당 평균 선택 분량이 전체 문서의 20% 이하(비용 통제), 수치 리포트
  - [ ] 표가 청크 경계에서 잘리지 않음

### F-15 LLM 관계 추출기 (M2, Must, 난이도 상)

- **설명**: Claude API로 청크에서 관계를 구조화 추출. 출력은 JSON 스키마 강제(tool use 또는 structured output). 모델명은 설정값(PRD Q3).
- **출력 스키마**:
  ```json
  {
    "chunk_id": "...",
    "relations": [{
      "rel_type": "GUARANTEES | CREDIT_ENHANCEMENT | SUPPLIES_TO | HOLDS_SHARES | MEMBER_OF_GROUP",
      "subject_name": "보증인/공급사/출자자 원문 표기",
      "object_name": "피보증인/매출처/피출자 원문 표기 (익명이면 원문 그대로, is_anonymous=true)",
      "is_anonymous": false,
      "creditor_name": null,
      "amount": 150000, "amount_unit_raw": "백만원", "currency": "KRW",
      "ratio_pct": null,
      "enhancement_type": "채무보증 | 채무인수 | 자금보충 | 책임준공 | 기타",
      "start_date": "2023-03-31", "end_date": null,
      "basis_date": "2023-12-31",
      "evidence_text": "원문에서 그대로 복사한 문장 또는 표 행",
      "confidence": 0.0
    }]
  }
  ```
- **인터페이스**:
  ```python
  class LlmExtractor:
      def __init__(self, settings: Settings, model: str, prompt_version: str): ...
      def extract(self, chunk: Chunk) -> ExtractionResult
  class ExtractionResult(BaseModel):
      chunk_id: str; model: str; prompt_version: str
      relations: list[dict]     # 위 스키마
      input_tokens: int; output_tokens: int; latency_ms: int
      raw_response_path: Path   # data/raw/llm/{chunk_id}_{prompt_version}.json
  # CLI: python -m kgraph.extract.run --rcept-list targets.txt --model <설정값> --budget-usd 50
  ```
  - 프롬프트는 `src/kgraph/extract/prompts/{prompt_version}.md`로 버전 관리
  - 같은 (chunk_id, model, prompt_version)은 캐시 재사용, 재호출 없음
  - 예산(`--budget-usd`) 초과 예상 시 중단
- **완료 조건**:
  - [ ] JSON 스키마 위반 응답은 1회 재시도 후 실패 기록(파이프라인 중단 없음)
  - [ ] 토큰·비용 집계 리포트(문서당 평균, 전체)
  - [ ] F-29 평가로 SC-07, SC-08 측정 가능
  - [ ] 프롬프트에 "원문에 없는 관계 금지, 익명 거래처 실명 추정 금지" 규칙 포함

### F-16 추출 후처리·적재 정책 (M2, Must)

- **설명**: LLM 결과를 검증·정규화해 `Relation`으로 만들고 F-09로 적재 가능한 JSONL을 쓴다.
- **처리 순서**: (1) `evidence_text`가 청크 원문에 존재하는지 검사(공백·줄바꿈 정규화 후 부분 문자열) — 없으면 폐기(SC-09) (2) 금액 단위 정규화(원/천원/백만원/억원, 외화는 원통화 보존 + KRW 환산 없음 표시) (3) subject/object 엔터티 해소(F-08), 익명은 `ANONYMOUS` 엔터티(보고 회사별 고유, ID는 `ids.make_anonymous_id(보고회사 corp_code, 원문명)` = `ANO:` 형식 [v0.2, CR-06]). Evidence `filer_id` = 보고 회사(CR-05) (4) confidence = LLM confidence x 해소 점수 (5) 임계값(`config/extract_policy.yaml`, 기본 0.6) 미만은 `data/normalized/review_queue.jsonl`로 (6) 같은 관계가 정형 API와 겹치면 정형 API 우선, LLM 관계는 evidence만 추가
- **인터페이스**:
  ```python
  def postprocess(results: Iterable[ExtractionResult], chunks: dict[str, Chunk], resolver: Resolver,
                  policy: ExtractPolicy) -> PostprocessOutput
  class PostprocessOutput(BaseModel):
      relations: list[Relation]; entities: list[Entity]; evidence: list[Evidence]
      dropped: list[dict]       # 사유 포함: NO_EVIDENCE_MATCH, LOW_CONFIDENCE, SCHEMA_ERROR, ...
  ```
- **완료 조건**:
  - [ ] 원문에 없는 evidence_text를 넣은 테스트 케이스가 100% 폐기
  - [ ] 단위 정규화 테스트(백만원, 억원, USD 등 10개 케이스)
  - [ ] 생성된 Evidence.snippet이 원문 부분 문자열, doc_locator에 섹션 ID 포함
  - [ ] 폐기·검토 대기 사유별 집계 리포트

### F-17 에이전트 도구 레이어 (M3, Must)

- **설명**: F-11~F-13 기능을 Claude tool 정의(JSON Schema)와 실행기로 감싼다. 도구 출력은 LLM 컨텍스트 절약을 위해 요약 형태 + ID(evidence_id, path_id, relation_id)를 반드시 포함.
- **도구 목록**:

  | 도구명 | 입력 | 출력(요약) | 대응 기능 |
  |---|---|---|---|
  | `search_entities` | query, limit<=10 | [{entity_id, name, stock_code, market}] | F-11 |
  | `get_entity_profile` | entity_id | 기본정보 + 최근 재무 요약 | F-11 |
  | `get_relations` | entity_id, rel_types?, direction?, as_of?, min_confidence? | [{relation_id, rel_type, 상대, 주요 수치, confidence, evidence_ids}] 최대 30 | F-11 |
  | `find_paths` | src_id, dst_id, max_hops<=4, rel_types?, as_of? | [Path 요약 + path_id] 최대 5 | F-12 |
  | `exposure` | entity_id, max_hops<=3, rel_types?, as_of? | [ExposureItem 요약] 최대 30 | F-12 |
  | `simulate_impact` | entity_id, event_type, as_of?, max_hops<=3, top_k<=30 | ImpactItem 요약 + path_id | F-13 |
  | `get_evidence` | evidence_ids(<=10) | [Evidence: 보고서명, 접수일, 발췌, url] | F-11 |
  | `get_events` | entity_id?, since?, types? | [Event 요약] | F-11 |

- **인터페이스**:
  ```python
  TOOL_SCHEMAS: list[dict]      # Anthropic tools 파라미터 형식
  class ToolExecutor:
      def __init__(self, svc: GraphService, finder: PathFinder, engine: ImpactEngine): ...
      def run(self, name: str, tool_input: dict) -> ToolOutput
  class ToolOutput(BaseModel):
      content: str              # LLM에 넘길 JSON 문자열(크기 상한 8,000자, 초과 시 잘라내고 truncated 표시)
      registry: dict            # 이번 호출로 등장한 {evidence_id: Evidence, path_id: Path, relation_id: PathEdge}
      truncated: bool
  ```
- **완료 조건**:
  - [ ] 각 도구 입력 스키마 검증 실패 시 LLM이 이해할 오류 메시지 반환(예외 아님)
  - [ ] 출력 크기 상한 테스트
  - [ ] registry에 출력에 등장한 모든 ID가 들어 있음

### F-18 에이전트 오케스트레이터 (M3, Must, 난이도 상)

- **설명**: Claude tool use 루프. 시스템 프롬프트로 규칙을 강제하고, 최종 답변을 F-19로 검증한 뒤 반환한다.
- **규칙(시스템 프롬프트 + 코드 이중 강제)**:
  1. 모든 사실 문장 끝에 `[ev:...]` 또는 `[path:...]` 인용 표기. 도구 결과에 없는 ID 사용 금지.
  2. 그래프에 근거가 없으면 "공시 데이터에서 확인되지 않음"이라고 답한다(배경지식으로 채우지 않음).
  3. 투자의견·목표주가·매매 권유 요청은 거절 문구로 응답(`refused=true`).
  4. 도구 호출 최대 10회/질문, 시간 상한 60초.
  5. 질문에 시점이 있으면 `as_of`를 모든 도구 호출에 전달.
- **인터페이스**:
  ```python
  class AgentOrchestrator:
      def __init__(self, settings: Settings, executor: ToolExecutor, verifier: EvidenceVerifier, model: str): ...
      def chat(self, session_id: str, message: str, as_of: date | None = None) -> ChatResponse
  class Claim(BaseModel): claim_id: str; text: str; evidence_ids: list[str]; path_ids: list[str]
  class ChatResponse(BaseModel):
      session_id: str
      answer_markdown: str
      claims: list[Claim]
      highlight: dict           # {"node_ids": [...], "edge_ids": [...]}  ← path_ids에서 계산
      paths: dict[str, Path]
      evidence: dict[str, Evidence]
      tool_trace: list[dict]    # [{tool, input, truncated, latency_ms}]
      verification: dict        # {"passed": bool, "unsupported_claims": [...], "retries": int}
      refused: bool
  ```
  - 세션 대화 이력은 메모리(서버 재시작 시 소멸) — 영속화는 범위 밖
  - 검증 실패 시 미지원 주장 목록을 붙여 1회 재작성 요청, 그래도 실패하면 해당 문장을 제거하고 `verification.passed=false` 표시
  - 모든 요청/응답을 `data/logs/agent/{date}.jsonl`에 기록(키 제외)
- **완료 조건**:
  - [ ] LLM 모킹 테스트: 도구 호출 루프, 최대 횟수, 거절, 재작성 분기
  - [ ] 실호출 스모크 테스트 3문항(시나리오 A·B·E) 통과
  - [ ] SC-11(미지원 주장 0건), SC-12(거절 100%)를 F-31로 측정 가능

### F-19 근거 검증기 (M3, Must)

- **설명**: 답변 텍스트에서 인용 표기를 파싱하고, 인용 ID가 해당 세션의 도구 registry에 실재하는지, 인용 없는 사실 문장이 있는지 검사한다. LLM 독립적인 순수 코드.
- **인터페이스**:
  ```python
  class EvidenceVerifier:
      def split_claims(self, answer_markdown: str) -> list[Claim]     # 문장 단위, 인용 표기 추출
      def verify(self, claims: list[Claim], registry: dict) -> VerificationResult
  class VerificationResult(BaseModel):
      passed: bool
      unsupported_claims: list[str]      # 인용 없음 또는 존재하지 않는 ID
      unknown_ids: list[str]
  ```
  - "사실 문장" 판정: 숫자·기업명·관계 동사를 포함한 문장(규칙 기반). 서론·면책 문장("다음은 결과입니다")은 제외 목록.
  - (Should) 인용된 evidence의 수치와 문장 속 수치 일치 검사(지분율·금액)
- **완료 조건**:
  - [ ] 정상/인용 누락/가짜 ID/면책 문장 케이스 각 5개 이상 테스트
  - [ ] 오탐률 측정용 샘플 30문장 테스트 리포트

### F-20 리서치 브리프 생성 (M4, Should)

- **설명**: 시나리오 D. 정해진 템플릿(재무 3개년 표 + 주요 관계 + 최근 이벤트)에 데이터를 채우고, 서술 부분만 LLM이 작성. 서술도 F-19 검증 통과 필수.
- **인터페이스**:
  ```python
  def generate_brief(entity_id: str, as_of: date | None = None, years: int = 3) -> BriefResult
  class BriefResult(BaseModel): markdown: str; evidence: dict[str, Evidence]; verification: dict
  ```
- **완료 조건**:
  - [ ] 표 수치는 LLM을 거치지 않고 FinancialFact에서 직접 생성
  - [ ] 투자의견·목표주가 표현 금칙어 검사 통과
  - [ ] 상장사 5개 샘플 브리프 생성, 검증 통과

### F-21 공시 감시·알림 (M4, Must)

- **설명**: 주기적으로 당일 공시 목록을 조회해 새 공시를 이벤트로 분류하고, 워치리스트와 경로로 연결되면 알림을 만든다.
- **처리**: (1) `list.json` 폴링(기본 5분, 당일 범위) → 신규 rcept_no만 (2) 분류: 주요사항보고서(`pblntf_ty=B`)는 F-06 매핑, 그 외는 `report_nm` 키워드 규칙(`config/monitor_rules.yaml`: 부도, 회생, 관리절차, 영업정지, 채무보증, 채무인수 등) (3) 대상 기업이 워치리스트 기업과 `max_hops` 이내인지 F-12 `find_paths`로 확인 (4) 알림 생성, 요약은 템플릿(LLM 요약은 Could)
- **인터페이스**:
  ```python
  class Watchlist(BaseModel): watchlist_id: str; name: str; entity_ids: list[str]; max_hops: int = 2
  class Alert(BaseModel):
      alert_id: str; watchlist_id: str; filing: FilingMeta; event_type: EventType | None
      affected: list[dict]      # [{entity_id, path: Path}]
      summary: str; detected_at: datetime; severity: Literal["HIGH", "MEDIUM", "LOW"]
  class Monitor:
      def poll_once(self, now: datetime | None = None) -> list[Alert]
      def run_forever(self, interval_s: int = 300) -> None
  ```
  - 워치리스트·알림 저장: SQLite(`data/app.db`) [제안] — 그래프 저장소와 분리
- **완료 조건**:
  - [ ] 과거 날짜 재생(replay) 모드: 2023-12-28 공시 목록으로 실행 시 태영건설 관련 공시가 건설 워치리스트에 알림 생성
  - [ ] 중복 알림 없음(같은 rcept_no x 워치리스트)
  - [ ] 탐지 지연 로그로 SC-15 측정

### F-22 백엔드 REST API (M1~M4, Must)

- **설명**: FastAPI. 응답은 0.4절 모델 JSON. 경로 접두사 `/api/v1`. OpenAPI 문서 자동 생성. 인증 없음(범위 밖), 로컬 바인딩 기본.
- **엔드포인트(마일스톤별로 추가)**:

  | 마일스톤 | 메서드·경로 | 요청 | 응답 |
  |---|---|---|---|
  | M1 | GET `/entities?q=&limit=&listed_only=` | - | `list[Entity]` |
  | M1 | GET `/entities/{id}` | - | `Entity` |
  | M1 | GET `/entities/{id}/relations?rel_types=&direction=&as_of=&min_confidence=` | - | `list[PathEdge]` |
  | M1 | GET `/paths?src=&dst=&max_hops=&rel_types=&as_of=` | - | `list[Path]` |
  | M1 | GET `/entities/{id}/exposure?max_hops=&rel_types=&as_of=&listed_only=` | - | `list[ExposureItem]` |
  | M1 | GET `/evidence/{id}` | - | `Evidence` |
  | M1 | GET `/meta/coverage` | - | 커버리지 수치 dict |
  | M1 | GET `/health` | - | `{"status":"ok","graph":"ok"}` |
  | M2 | GET `/entities/{id}/financials?years=` | - | `list[FinancialFact]` |
  | M2 | GET `/subgraph?ids=&as_of=&depth=1` | - | `{"nodes":[Entity],"edges":[PathEdge]}` |
  | M3 | POST `/impact` | `{entity_id, event_type, as_of?, max_hops?, top_k?}` | `ImpactResult` |
  | M3 | GET `/events?entity_id=&since=&types=` | - | `list[Event]` |
  | M3 | POST `/agent/chat` | `{session_id, message, as_of?}` | `ChatResponse` |
  | M4 | PUT/GET `/watchlists/{id}` | `Watchlist` | `Watchlist` |
  | M4 | GET `/alerts?watchlist_id=&since=` | - | `list[Alert]` |
  | M4 | POST `/brief` | `{entity_id, as_of?}` | `BriefResult` |

  - 오류 형식: `{"error": {"code": "NOT_FOUND|INVALID_ARG|UPSTREAM|INTERNAL", "message": "..."}}`
  - 날짜는 ISO 8601(`YYYY-MM-DD`)
  - [v0.2.4, D-93 — 사용자 확인 필요] **`rel_types` 미지정 기본값**: F-12와 같이 None(전 유형)을 그대로 전달한다(API 쪽 기본값 고정 없음). `/paths`·`/exposure`의 OpenAPI `rel_types` 설명에 "미지정 시 전 관계 유형. 같은 노드 쌍에 여러 유형이 평행하면 confidence 최대 관계가 대표 엣지, 나머지는 `props.alt_relation_ids`/`alt_evidence_ids`(다른 유형 포함 가능)"를 적는다. 반복 파라미터 형식 `?rel_types=HOLDS_SHARES&rel_types=...`(현 구현) 유지.
  - [v0.2.4, D-94] **행 상한 잘림(truncated) 노출**: `/paths`·`/exposure` 응답에 헤더 2개를 **항상** 붙인다 — `X-KGraph-Truncated: true|false`(= `last_query_info["truncated"]`), `X-KGraph-Rows: <정수>`(= `rows`). 본문은 `list[Path]`·`list[ExposureItem]` 그대로(0.4 모델·F-23 타입 불변). OpenAPI 응답 헤더로 문서화. 본문 봉투(`{"items":..., "truncated":...}`) 전환은 M2(F-23/F-24 착수 시) 재검토 — 웹 UI가 헤더를 읽으려면 CORS `Access-Control-Expose-Headers`가 필요(F-23 몫).
  - [v0.2.4] `PathFinder`는 요청마다 새로 만든다(`last_query_info` 인스턴스 상태 경쟁 방지, T-22 권고, T-24 반영됨).
- **완료 조건**:
  - [ ] 마일스톤별 엔드포인트에 대해 픽스처 그래프 기반 API 테스트(정상·404·잘못된 인자)
  - [ ] OpenAPI 스키마가 0.4절 모델과 일치
  - [ ] 응답 어디에도 비밀값 없음
  - [ ] [v0.2.4] `/paths`·`/exposure` 정상 응답에 `X-KGraph-Truncated`·`X-KGraph-Rows` 헤더 존재, 상한 monkeypatch 시 `true`, 평시 `false`; 오류(404·422) 응답에는 붙이지 않아도 된다. OpenAPI에 두 헤더와 `rel_types` 기본 정책 설명 존재

### F-23 웹 UI 골격·기업 검색·상세 (M2, Must)

- **설명**: React + TypeScript + Vite [제안]. 레이아웃(좌: 검색/결과, 중앙: 그래프, 우: 상세·근거 패널), 기업 검색 자동완성, 기업 상세(기본정보, 재무 3개년, 관계 표).
- **인터페이스**: F-22 OpenAPI에서 TS 타입 생성(`openapi-typescript` 등) — 수작업 타입 정의 금지. API 클라이언트 `web/src/api/client.ts`.
- **완료 조건**:
  - [ ] 종목코드·이름으로 검색 → 상세 화면 진입
  - [ ] 관계 표의 각 행에 근거 링크(DART 뷰어 새 탭)
  - [ ] 기준 시점(as_of) 선택기가 전역 상태로 모든 요청에 반영
  - [ ] API 오류 시 사용자 메시지 표시

### F-24 웹 UI 그래프 뷰·근거 패널 (M2, Must)

- **설명**: 재사용 그래프 컴포넌트(Cytoscape.js [제안])와 근거 패널. F-25·F-26·F-27이 이 컴포넌트를 쓴다.
- **인터페이스**:
  ```ts
  interface GraphViewProps {
    nodes: Entity[]; edges: PathEdge[];
    highlight?: { nodeIds: string[]; edgeIds: string[] };     // ChatResponse.highlight와 동일 구조
    onSelectNode?(id: string): void; onSelectEdge?(relationId: string): void;
    filters?: { relTypes?: RelType[]; minConfidence?: number };
  }
  interface EvidencePanelProps { evidenceIds: string[] }        // GET /evidence/{id}로 조회
  ```
  - 시각 규칙: 관계 유형별 색, method=LLM 엣지는 점선, confidence는 두께, 상장사/비상장/개인/익명 노드 모양 구분, 미해소 노드 표시
  - 노드 더블클릭 시 1홉 확장(`/subgraph`)
- **완료 조건**:
  - [ ] 노드 300개·엣지 600개에서 상호작용 지연 체감 없음(프레임 30fps 이상 측정)
  - [ ] highlight 지정 시 해당 경로만 강조, 나머지 흐리게
  - [ ] 엣지 클릭 → 근거 패널에 보고서명·접수일·발췌·링크·method·confidence

### F-25 웹 UI 파급 분석 화면 (M3, Must)

- **설명**: 시나리오 A 화면. 기업·이벤트 유형·as_of·최대 홉 입력 → 영향 기업 표(방향·점수·홉·대표 경로·노출 금액) + 그래프 하이라이트 + limitations 표시 + CSV 내보내기.
- **완료 조건**:
  - [ ] 표 행 선택 시 해당 best_path 하이라이트
  - [ ] POSITIVE_HYPOTHESIS 행은 시각적으로 구분되고 "가설" 라벨
  - [ ] CSV에 경로 문자열과 접수번호 포함
  - [ ] 시나리오 A를 3분 이내 수행 가능(SC-16, evaluator 측정)

### F-26 웹 UI 에이전트 채팅 (M3, Must)

- **설명**: 채팅 패널 + 그래프 뷰 연동. 답변의 인용 표기 `[ev:..]`/`[path:..]`를 클릭 가능한 각주로 렌더링, 클릭 시 경로 하이라이트·근거 패널. 응답 대기 중 tool_trace 진행 표시(스트리밍은 Could).
- **완료 조건**:
  - [ ] ChatResponse.highlight가 그래프에 자동 반영
  - [ ] verification.passed=false인 답변에 경고 배지
  - [ ] refused 답변은 거절 스타일로 표시

### F-27 웹 UI 감시 대시보드 (M4, Should)

- **설명**: 워치리스트 편집, 알림 목록(심각도·시간순), 알림 클릭 시 경로 그래프와 원문 링크.
- **완료 조건**:
  - [ ] 워치리스트 생성·수정·삭제
  - [ ] 새 알림 자동 갱신(폴링 30초)

### F-28 CQ 골든 질의·회귀·성능 테스트 (M1~, Must)

- **설명**: PRD 7장 CQ마다 실데이터 기반 골든 질의(입력, 기대 결과, 근거 접수번호)를 사람이 DART에서 확인해 작성하고, F-11/F-12 API로 자동 회귀 테스트. 성능 측정 포함.
- **포맷**: `eval/cq_golden/{CQ-ID}_{n}.yaml`
  ```yaml
  cq: CQ-04
  input: {src: "<corp_code>", dst: "<corp_code>", max_hops: 4, as_of: "2025-06-30"}
  expect: {type: path_exists, must_include_relation_evidence: ["<rcept_no>"]}
  verified_by: "사람 확인 일자/방법"
  ```
- **인터페이스**: `python -m eval.cq_golden.run --milestone M1` → `eval/reports/cq_{date}.md`(통과/실패, 지연 p50/p95)
- **완료 조건**:
  - [ ] M1 CQ(CQ-01~09) 골든 질의 20개 이상, SC-04 판정 가능
  - [ ] SC-05 성능 측정(질의 50회) 리포트
  - [ ] SC-06 자동 검사(모든 반환 엣지의 evidence 존재)

### F-29 추출 정답셋·평가 (M2, Must)

- **설명**: 추출 정답셋 구축 도구와 평가 스크립트. 정답셋은 사람이 확정(PRD Q9).
- **정답셋**: 문서 50건 이상(층화: 건설 20, 2차전지·소재 10, 대규모기업집단 소속 20), 형식은 F-15 출력 스키마와 동일한 JSONL(`eval/extraction_gold/{rcept_no}.jsonl`). LLM 초안 → 사람 검수 워크플로 지원(검수용 CSV 내보내기/가져오기).
- **매칭 규칙**: rel_type 일치 AND subject·object 해소 ID 일치(미해소면 정규화명 일치) AND (금액이 있으면 ±1% 이내) → TP.
- **인터페이스**: `python -m eval.extraction.run --gold eval/extraction_gold --pred data/normalized/relations/llm_*.jsonl` → 관계 유형별 정밀도·재현율·F1, 오류 사례 목록
- **완료 조건**:
  - [ ] 정답셋 50건 이상, 검수자·일자 기록
  - [ ] SC-07, SC-08, SC-09 판정 리포트
  - [ ] 프롬프트 버전별 비교 표

### F-30 백테스트 프레임워크 (M3, Must, 난이도 상)

- **설명**: 과거 사건에 대해 "그 시점에 알 수 있었던 공시만으로" 피해 기업을 얼마나 상위에 올렸는지 측정. **1차 백테스트 대상은 결정론적 엔진(F-13)** 이다(LLM 에이전트는 사건 사후 지식을 학습했을 수 있어 누수 위험 — 에이전트 백테스트는 참고용으로만 별도 표기).
- **입력 포맷**:
  - `eval/backtest/events.yaml`: `[{case_id, entity_id, event_type, event_date, as_of, label_file, notes}]`
  - `eval/backtest/labels/{case_id}.csv`: `entity_id, name, label_source(공시/신평사/기사 등 출처 문자열), label_date, note`
- **처리**: as_of 시점 스냅샷(0.5절)으로 F-13 실행 → 순위 리스트. 기준선: B1(1홉 지분 관계만), B2(1홉 전체 관계), B3(동일 업종 무작위 — 시드 고정, 100회 평균).
- **지표**: Recall@10/20/50, Precision@20, 첫 정답 순위(MRR), 라벨 기업 중 그래프에 노드·경로가 아예 없는 비율(데이터 공백률).
- **누수 검사**: 결과에 쓰인 모든 evidence의 `rcept_dt <= as_of` 자동 확인, 위반 시 실패.
- [v0.2, CR-03] as_of 스냅샷의 관계 소멸(처분)은 F-09가 계산한 `valid_to`에 의존한다. 백테스트 전 적재 연도가 사건 as_of 전후를 빈틈없이 덮는지 확인하고(M2: FY2021~최신), 빈 연도가 있으면 리포트에 "처분 미반영 가능" 한계로 기록.
- **인터페이스**: `python -m eval.backtest.run --case taeyoung_2023` → `eval/reports/backtest_{case}_{date}.md`
- **완료 조건**:
  - [ ] 사건 3건 이상 리포트(SC-14)
  - [ ] 태영건설 사건 SC-13 판정
  - [ ] 누수 검사 테스트(as_of 이후 관계를 일부러 넣은 픽스처가 실패해야 함)
  - [ ] 파라미터(`impact.yaml`) 민감도 표(감쇠·가중치 3수준)

### F-31 에이전트 평가셋 (M3, Must)

- **설명**: 질문 30개(시나리오 A·B·E 각 6개 이상, 시점 질의 4개, 데이터 없음 질의 4개) + 투자의견 유도 질문 10개. 기대 답(핵심 사실·필수 인용 근거)을 사람이 작성. 실행기는 응답·검증 결과를 수집하고, 정답 여부는 사람이 채점 시트에 기록.
- **포맷**: `eval/agent/questions.yaml` (`id, question, as_of, expected_facts[], required_evidence_rcept_nos[], category`)
- **인터페이스**: `python -m eval.agent.run` → `eval/reports/agent_{date}.md` + 채점용 CSV
- **완료 조건**:
  - [ ] SC-10, SC-11, SC-12 판정 리포트
  - [ ] 질문별 도구 호출 수·지연·토큰 집계

### F-32 실행 환경 (M1, Must, integrator)

- **설명**: `docker-compose.yml`(그래프 DB, API, 웹), 의존성 고정(`pyproject.toml`, `package.json`), `.env.example`, 원커맨드 실행 스크립트, 테스트 실행 명령 통일.
- **완료 조건**:
  - [ ] 새 환경에서 `README`만 보고 픽스처 데이터로 API 기동까지 15분 이내
  - [ ] `.env`는 `.gitignore`, `data/`도 제외
  - [ ] `pytest` 한 명령으로 전체 단위 테스트 실행

---

## 3. 미결정 사항 (기능 수준, v0.2 / v0.2.2 / v0.2.5 갱신)

PRD 9장(Q1~Q12)과 별개로, 구현 착수 전·중에 확인해야 하는 기능 수준의 질문이다.

[v0.2.2] 해소 현황: **U-01 해소(D-67)** `relate` 완전 일치 {본인, 최대주주, 최대주주본인, 최대주주의본인} → LARGEST, 보고서당 복수 허용(spec 부록 B) / **U-02 해소(D-66)** `stock_knd` 순서 규칙(spec 부록 A) / **U-06 해소(D-68)** F-08 합산(`neo4j_mapping.md` 2.5), relation_id 공식 불변 / **U-07 해소(D-69)** 원 단위, 환산 없음 / ~~U-04 미해소(메모 D-70)~~ → [v0.2.5] **U-04 해소(T-35, D-109, 매핑 6.1 v0.1.3)** — 아래 표 참조. 미해소: U-03, U-05.

| ID | 질문 | 관련 | 결정 주체 | 결정 필요 시점 |
|---|---|---|---|---|
| ~~U-01~~ **해소(D-67)** | 최대주주현황 `relate` 값 중 무엇을 LARGEST_SHAREHOLDER로 볼 것인가? ("본인"만인가, 법인 최대주주 행 표기는 무엇인가) | F-03, CQ-02 | F-03 담당이 실데이터 빈도표 제시 → architect 확인 | F-03 완료 전 |
| ~~U-02~~ **해소(D-66)** | `stock_knd` 변형값("의결권 있는 주식", "종류주식" 등) → COMMON/PREFERRED/OTHER 매핑 표는? | F-03, CR-01 | F-03 담당 → architect 확인 | F-03 완료 전 |
| U-03 | `Event.event_id`, `FinancialFact` ID 형식은? (내용 해시 규칙, 정정공시 시 ID 유지 여부) | F-04, F-06, F-10, CR-09 | planner + architect | F-04 착수 전(M2), F-06 착수 전(M3) |
| ~~U-04~~ **해소(T-35, D-109, 매핑 6.1 v0.1.3)** — 같은 기준일의 더 늦은 접수본도 "다음 보고서"로 보아 앞 접수본 관계를 닫는다(0.5절, 매핑 6장). 정정 여부 판별 불필요(DART 호출 0). 정기 기간 밖 접수(최종본만 응답)는 `disclosed_at` = 받은 보고서 접수일 유지(당기지 않음). 구현 F-09 T-42 | 같은 기준일의 정정보고서(기재정정)가 적재되면 원보고서 행 중 정정본에 없는 행을 어떻게 닫는가? (현재 valid_to 규칙은 "basis_date가 더 늦은 보고서"만 봄) | F-03, F-09, CR-03 | architect | M1 실데이터 적재 중 정정보고서 존재 여부 확인 후 — [v0.2.2 메모, D-70] API는 최종본 1개만 반환하므로 같은 (filer, API, basis_date) 2개는 M1에서 생기지 않음 → valid_to 규칙 변경 없음. 표본 13%가 정기 기간 밖 접수(정정본 추정): F-03 리포트(T-18) → integrator 확인(T-34) → **T-35에서 확정**(v0.2.5: 확정됨 — D-109. 전제 "API는 최종본 1개만 반환"은 T-34 실측으로 정정: 같은 stlm_dt 접수본 2개 응답 6건/3사) |
| U-05 | 해외 법인 표시 필드(`is_foreign` 등)가 필요한가? 0.4 `Entity`에 없음. M1 CQ에는 불필요 | F-08, F-13(해외 노출 표시), F-24(노드 모양) | planner (필요 시 architect에 요청, v0.1.x 추가 가능) | **M2 검토** |
| ~~U-06~~ **해소(D-68)** | 타법인출자현황 한 보고서 안에 같은 피출자 회사가 여러 행(취득 건별 등)으로 나오는 경우가 있는가? 있으면 relation_id가 충돌한다(share_class 없음) | F-03, F-08, CR-02 | F-03 담당이 실데이터 확인 → 있으면 planner/architect가 합산 또는 행 번호 해시 추가 결정 | F-03 완료 전 |
| ~~U-07~~ **해소(D-69)** | 장부가액(`trmend_blce_acntbk_amount`) 단위가 회사별로 다른가? | F-03 | F-03 담당 실데이터 확인 | F-03 완료 전 |
