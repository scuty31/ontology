# 08. M2 기획 문서 동기화 (planner, 2026-12-07)

- 성격: pm 요청 묶음(D-189 (1)·D-191 (5)·D-193 (2)②·D-194 (7)·D-203 (3)) 반영. **범위 변경 없음**(정의·명칭 동기화). 코드·데이터·`ontology/`·tasks/status 수정 0, 커밋 0.
- 결정 기록: D-204(묶음 반영), D-205(F-14 20% 분모 정의).

## 1. 변경 파일·버전

| 파일 | 버전 |
|---|---|
| `docs/02_features.md` | v0.2.9 → **v0.2.10** (변경 이력 5행 + U-11) |
| `docs/03_milestones.md` | v0.1.5 → **v0.1.6** |
| `docs/01_prd.md` | v0.1.7 → **v0.1.8** |
| `docs/decisions.md` | D-204·D-205 append |

## 2. 항목별 반영 위치·근거

| # | 항목 | 반영 위치 | 근거 |
|---|---|---|---|
| 1 | 공정위 키 `DATA_API_KEY`/`data_api_key`, 제안 이름 `DATA_GO_KR_API_KEY` 삭제, 비밀값 목록 추가 | 0.3 공통 규칙 1(+ `ServiceKey` URL 비노출), F-00 Settings 코드 블록(`config.py` 34행과 같은 위치·타입), F-00 호출 규칙 주석 `require("data_api_key")`, F-00 "M2 환경 설정 확장" 공정위 키 항목, F-07 v0.2.7 출처 항목 | D-189 (1), D-190 (3) |
| 2 | F-07 실측·T-63 시그니처 | F-07 인터페이스 코드 블록(`designated_yms`·`ym_to_date`·`fetch_groups(client, presentn_ym)`·`fetch_group_members(client, group_code, presentn_ym)`, 상세는 T-63 R1~R10) + "[v0.2.10] 확정 사실" 소절: Q7 (a) 최종, `jurirno` 100%, 방법 A, 6자리 지정년월(202105~202605), `invstmntLmtt`, 매핑·`출자총액제한집단`→UNKNOWN, `api_endpoint` = 서비스 이름, 해소 순서(법인등록번호 정확 1건 → `Resolver` → UNR) | D-191 (1)~(4), D-193 (2), `docs/specs/T-63.md`, `docs/reports/t62_report.md` |
| 3 | F-05 원문 저장·T-70 규칙 | F-05 저장 줄(`{rcept_no}.zip` 취소선) + 캐시 한 벌 항목 + "T-70 실측 규칙 요약"(구현 위치, level 0 `COVER`·`CORRECTION`·`ALL`, section_id 안정성, 표 규칙, `report_nm` 구분, 정정본 선택, 본문 파일, 폴백 3종). 모델 필드 추가 없음 | D-194 (7), D-201, D-203 (4), `docs/reports/t70_report.md` 3장 |
| 4 | F-14 분모 정의·제목 기준 선택 | F-14 인터페이스 아래 두 항목 + AC 줄 끝 참조 | D-203 (3)(4), D-205 |
| 5 | 비용 문구 | F-15 "비용 통제(실행 규칙)" 항목 + AC 1줄(예산 초과 전 중단·소진 오류 중단 테스트 — T-76 완료 조건과 같은 내용), F-00 예산 항목 Console 문장 취소선 | D-189 (3), D-192, D-199, D-200 |
| 6 | 03_milestones | M2 머리에 착수 확정(D-187, 2026-12-07)·2차 분해 T-62~T-82 기능별 대응 한 줄, 선행 조건 표 전부 "충족", 비용 한도 문단 Console 문구 교체. 범위·DoD 불변 | D-187, D-188, D-192, D-199, D-200 |
| 7 | 01_prd | 9장 Q7 "(a) 최종 확정(D-191)·`DATA_API_KEY`", Q3·Q4 Console 문구 교체 | D-187, D-191, D-192, D-199, D-200 |

## 3. 테스트(0.4 계약 대조)

- `tests/common/test_models_qa.py`는 `### 0.4`~`### 0.5` 사이 첫 python 블록만 실행·대조한다. 이번 변경은 그 구간 밖(0.3, F-00 이하)이며 0.4 블록은 바꾸지 않았다. F-00 Settings 블록은 `config.py`(ec46610)와 필드명·타입·순서가 같다.
- **pytest는 실행하지 못했다**: 이 planner 세션에는 셸(Bash) 도구가 없다. 변경 전 수치는 없음(HEAD 기준 이번 세션 실행 없음). 오케스트레이터가 `.venv/Scripts/python -m pytest -q tests/common -m "not neo4j and not live" -p no:cacheprovider`를 돌려 실패 0을 확인해야 한다.

## 4. 남은 질문

- U-11(02_features 3장): F-14 AC "평균"이 문서별 비율의 산술평균인지 합 비율인지 — 제안: 판정은 문서별 평균, 합 비율 병기. T-72 캔버스 전 pm.
- F-07 AC 1 "지정 연도 대규모기업집단 전부와 소속회사 수가 공정위 발표 수치와 일치"의 대조 기준(응답 `sumCmpnyCo` vs 공정위 보도자료)은 T-64 캔버스에서 pm이 정할 것(문구 미변경).
