# 7일차(2026-12-07) Claude 세션 인계 — 6일차에서

## 먼저 읽을 것
1. `docs/reports/daily/2026-12-06.md`: 6일차 결과·운영 사건
2. `docs/decisions.md` D-178~D-182. 배정은 D-179, 알려진 실패 규칙은 D-181, 사용자 확인 D-182는 D-183으로 확정
3. `docs/status.md` 1·3·4·5장, `docs/tasks.md` 2M2절(머리 규칙 3줄 포함)
4. 캔버스 `docs/specs/T-60.md`·`T-55.md`·`T-57.md`·`T-59.md`, 요청 글 `docs/claude_gpt/2026-12-07_T-{60,55,57,59}_claude.md`
5. M2 기준 문서 `docs/02_features.md` v0.2.9, `docs/03_milestones.md` v0.1.5, `docs/04_ontology_spec.md` 16장

## 작업 상태
| 구분 | 작업 |
|---|---|
| done(6일차) | T-46·T-47(C-1~C-3 충족), T-48, T-51, T-52 |
| doing / review / blocked | 없음 |
| 바로 가능 — GPT | **T-60**(첫 작업, 알려진 실패 5건 해소), **T-57**(병렬, `web/`만) |
| 바로 가능 — GPT, 순서 대기 | T-55(T-60 review 뒤), T-59(T-55 뒤 7688) |
| 바로 가능 — Claude | **T-53** 확장 수집(캔버스 필요, D-168 분할 1일차 FY2024+FY2023, 2일차에 D-183 FY2025 E 보충) |
| 사용자 | T-49 SC-03 새 표본 검수(12-08~09), 키 2건(12-07) |
| 대기 | T-50(T-49), T-54(T-53·T-50·T-59), T-56(T-60·DART 2일차), T-58(T-57), T-61(T-60·T-55 done) |
| 2차 분해(키 확인 뒤) | F-07, F-15, F-16, F-29, F-05 → F-14(GPT), F-10, F-28 M2 골든 |
| M2 착수 조건 | 3/4. 남은 것은 (4) 키 2건 |

## 커밋
- 6일차 커밋 15개(ce0858f~f695a15)는 **모두 푸시했다**(사용자 지시, origin/main = f695a15). 작업 트리는 깨끗하다.
  - 작업 커밋: T-51(ce0858f), T-48(b69e95a), T-46(1162dad), T-47(16dab93), M2 스키마(b4998ad), T-52(70f7556)
  - pm·planner 커밋: e156803, 6c2b148, 840307f, ea1b05b, 마감 df37581·764f0b9, D-183(1f53f90)
  - 옛 시트 보존(f695a15): `eval/sc03/sc03_sheet_20261202.csv`의 사용자 M1 SC-03 검수 결과(verdict 200행·correct_entity_id 10행, score 열은 표기 차이)를 사용자 지시로 커밋했다. 이 파일은 계속 사용자 소유이며 읽기만 한다.
- 이 인계서 작성 뒤 오케스트레이터가 푸시·D-183·옛 시트 보존 사실을 보완했다(pm 마감본 기준 수정).

## GPT 대기 작업
- GPT 인계는 `docs/claude_gpt/2026-12-07_handover_gpt.md`.
- 동시 `doing`은 최대 2개다. 슬롯 A는 T-60 → T-55 → T-59, 슬롯 B는 T-57.
- 같은 작업 트리를 쓰므로 T-60이 review로 올라가기 전에는 T-55를 시작하지 않는다(D-181).
- QA는 Claude qa-tester가 `.claude/skills/qa-verdict/SKILL.md`로 한다. 호출 때 알려진 실패 규칙(D-181)을 함께 준다.

## 사용자 작업
- **D-182: 확정(D-183)** — 권장 ②. T-53 2일차에 FY2025 E 1,253사 보충(DART 최대 2,506회, 그날 최대 10,552회), 합계 상한 24,138 → 26,644. 실행 전 `dart_usage.json` 잔량 확인, 초과 예상 시 재확인.
- 키 2건을 `.env`에 직접 입력하고 "입력 완료"만 알린다(D-161·D-163).
- T-49 검수일(12-08~09 중 하루)을 정한다.
- 옛 시트: **보존 커밋 완료**(f695a15, 사용자 결정 ①).
- 푸시: **완료**(6일차분 전부). 7일차 커밋의 푸시 시점은 다시 묻는다.

## 내일 순서
1. 키 입력 완료 확인. 지연되면 그 사실만 기록한다.
2. GPT에 T-60·T-57 요청 글 경로를 전달한다.
3. pm: T-53 캔버스. D-168 (1) 분할, 착수 시 `dart_usage.json` 그날 잔량 확인, D-180 (2) `--corp` 금지 또는 별도 경로, D-183 FY2025 E 보충을 2일차에 포함(합계 상한 26,644). → programmer(Claude) T-53 1일차, 교차 QA는 GPT.
4. T-60 review → qa-tester T-60 → pm done → D-181의 비DB 5건 규칙 종료 기록. 이어서 GPT T-55.
5. 키 확인 뒤 pm 2차 분해(F-07 첫 단계 법인등록번호 확인, F-15 `--budget-usd` 300·50% 알림 등).
6. 오케스트레이터: `.env.example` 변수와 `commit-keycheck` 키 패턴 추가(공정위 키 이름은 F-07 캔버스에서 확정).

## Neo4j·포트 사용 순서
- 7688: T-60 → T-60 QA → T-55 → T-55 QA → T-59 → T-59 QA. 동시 사용 금지(`neo4j_empty_db`가 제약까지 지운다).
- 7687 읽기와 8010: T-55 → T-55 QA → T-57 스모크.
- 7687 쓰기: 7일차에는 없다(T-54가 나중에 한다).
- DART: T-53(Claude)만 사용한다.

## 알아 둘 사실
- 비DB 고정 명령: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`(D-82).
  - 기준선 **806 passed·9 skipped·5 failed**. 5 failed는 알려진 실패 D-181로, `test_models_qa.py`의 `test_doc_declares_expected_classes`·`test_fields_match_doc[Entity|Evidence|FinancialFact|ExtractionActivity]`다.
  - 6일차 마감 재실행 결과: **806 passed·9 skipped·5 failed(알려진 실패 D-181 5건뿐, 249 deselected, 154.93s, pm 마감 재실행)**
- Neo4j 알려진 실패 1건: `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`(D-174 ①, T-59에서 해소).
- 데이터 버전:
  - 7687: Entity 57,445·Evidence 14,150·HOLDS_SHARES 98,912·Hub 58, 해소기 0.2.3(별칭 1368ddae)
  - `dart_master.jsonl` md5 `1ed68c03…`(4,023사)
  - 매니페스트 `data/normalized/manifests/`(T-52)
- DART 사용량: 11,941/19,000(12-02 기록). 6일차 호출 0.
- 스키마 v0.2.0: DDL 17문장, 제약 9·인덱스 16(코드 반영은 T-59, 7687 반영은 T-54).
- **DART 키 노출 점검: 완료, 노출 0** — 패턴 점검(`data/`·git 이력) 0건, 실제 키 값 대조(`data/` 87,703개 파일) 0개(오케스트레이터, 값 미출력).

## 주의사항(6일차 교훈)
- **`docs/02_features.md` 0.4(데이터 계약)를 바꾸는 커밋은 전후로 비DB 고정 명령을 돌린다.** 오케스트레이터가 840307f 뒤에 돌리지 않아 회귀 5건을 늦게 알았다. pm은 0.4가 바뀌는 날 F-00 구현 행을 같이 만든다(D-181).
- 세션이 끊기면 8010·7687 알림이 열린 채 남을 수 있다. 다음 작업 전에 `docs/claude_gpt/`의 열린 알림과 8010 LISTEN을 확인한다.
- Claude 사용 한도에 대비해, 명세가 분명한 구현은 GPT에 넘기고 Claude는 판정·설계·실데이터 작업을 맡는다(D-178).
- Claude programmer 호출 지시에 "캔버스 11장 체크박스에 직접 기입"을 명시한다(D-180 (5)).
