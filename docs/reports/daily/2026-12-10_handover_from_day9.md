# 10일차(2026-12-10) Claude 세션 인계 — 9일차에서

> **마감 뒤 갱신 (2026-12-09 23:30, 오케스트레이터)**: 아래 본문보다 이 절이 우선한다.
> - **GPT가 T-50(SC-03 채점)을 완료하고 Claude QA review를 요청했다** — `docs/claude_gpt/2026-12-10_T-50_gpt.md`, 보고서 `docs/reports/t50_report.md`, 결과 `eval/sc03/sc03_sheet_20261206_m2_result.md`·`_result.json`(미커밋). GPT 주장(미검증): 공식 정확도 96.00%(192/200) ≥ 95%, Wilson 95% 하한 92.31%, 미해소 놓침률 6.02%, 대리 입력 O 3건이 X라는 가정 시 94.50%, 원본 시트 불변, 비DB 1,210 passed·실패 0.
> - `docs/specs/T-50.md`에 GPT의 11장 기입으로 보이는 미커밋 변경이 있다(QA에서 11장 기입 확인).
> - 따라서 10일차 QA 대기 = **T-73 → T-66(7688) → T-50** 3건. T-50 done 뒤 T-54는 7687 쓰기 전 사용자 확인(D-235).
> - 사용자 지시는 그대로 "QA 등은 내일 진행" — 9일차에는 이 메모 외 작업 없음. 푸시·`product`(D-258) 답은 아직 없음.

> 9일차 사용자 지시: T-73·T-66 QA 등 남은 일은 "내일 진행". 9일차에는 마감 문서 외에 다른 작업을 하지 않았다.

## 먼저 읽을 것
1. `docs/reports/daily/2026-12-09.md`(오늘 결과·사건·수치)
2. `docs/decisions.md` D-244~D-262. 특히 다음 결정을 본다.
   - D-250·D-251: `[첨부정정]` 제외. `data/normalized/docs/` 소비자는 rcept_list만 입력으로 쓴다.
   - D-254·D-255: 관계 ID 병합 키, 11장 예외
   - D-257: T-66 QA 테스트 분할 승인
   - D-258: `product` 갭
   - D-259: T-49 입력 경위·해석 한계
   - D-260: T-50 캔버스·GPT 대기열
   - D-261: T-49 ② 종결(81행은 사용자 개별 확인·입력 대리, 재확인 없음) → T-50 착수 가능
3. `docs/tasks.md` 2M2·2M2b절, `docs/status.md` 1·4·5장
4. 캔버스 `docs/specs/T-73.md`·`T-66.md`(QA용), `T-74.md`·`T-78.md`·`T-50.md`(다음 GPT)
5. GPT 인계 `docs/claude_gpt/2026-12-10_handover_gpt.md`

## 작업 상태 (M2 22/37 done, 59%)
| 구분 | 작업 |
|---|---|
| done(9일차 5건) | T-58(D-244)·T-71(D-251)·T-83(D-255)·T-77(D-258)·T-49(D-259) |
| doing | 없음 |
| review | **T-73**(GPT, 요청 `docs/claude_gpt/2026-12-09_T-73_gpt.md`, GPT 주장: 집중 87 passed·비DB 1,210 passed·실패 0, 자원 없음) · **T-66**(GPT, 요청 `docs/claude_gpt/2026-12-09_T-66_gpt.md`, GPT 주장: 7688 276 passed + PERF 2 passed·비DB 1,210 passed·실패 0, 7688 반납 22:39:39) |
| blocked | 없음 |
| 바로 가능 — Claude | qa-tester T-73 QA → T-66 QA(7688) |
| 바로 가능 — GPT | **T-50**(착수 조건 충족 D-261, 요청 글 `docs/claude_gpt/2026-12-09_T-50_claude.md` ② 칸 기입 완료). 나머지는 QA·done 뒤에 가능 |
| 사용자 | 아래 "사용자 확인 필요" 3건 |
| 대기 | T-74·T-78(T-73 done) · T-67(T-66 done, 7688) · T-54(T-50 done + 사용자 7687 확인) · T-79(T-73·T-74·T-75·T-77·T-78 등) · T-80(T-79 + 사용자 비용 승인) · T-56·T-68·T-69·T-75·T-81·T-82 |

## 미커밋과 커밋 계획
- **GPT 진행 중(QA·판정 전 커밋 금지)**
  - T-66: `src/kgraph/store/load.py`·`loader.py`·`tests/store/conftest.py`·`test_loader.py`·`test_loader_qa.py`·`test_loader_m2.py`·`test_loader_m2_unit.py`·`tests/query/conftest.py`·`tests/eval/test_cq_golden.py`·`test_cq_golden_qa.py`·`tests/fixtures/store/`·`docs/specs/T-66.md`·`docs/reports/t66_report.md`·`docs/claude_gpt/2026-12-09_T-66_gpt.md`
  - T-73: `eval/extraction/`·`tests/eval/test_extraction_gold.py`·`tests/fixtures/extraction_gold/`·`docs/specs/T-73.md`·`docs/reports/t73_report.md`·`docs/claude_gpt/2026-12-09_T-73_gpt.md`
- **GPT 소유(커밋하지 않음)**: `docs/reports/daily/2026-12-09_gpt_request_plan.md`
- 커밋 순서: T-73 done 때 T-73 파일과 QA 파일을 한 커밋으로 묶는다. 이어서 T-66 done 때 T-66 파일과 QA 파일을 한 커밋으로 묶는다. 두 작업은 트리를 함께 쓰므로 `git add`는 파일 단위로만 한다(D-196).
- 9일차 마감 커밋 묶음(`commit-keycheck`는 오케스트레이터)
  - `docs/reports/daily/2026-12-09.md`, 이 파일, `docs/claude_gpt/2026-12-10_handover_gpt.md`
  - `docs/specs/T-50.md`(개정 1), `docs/claude_gpt/2026-12-09_T-50_claude.md`(② 칸)
  - `docs/status.md`, `docs/tasks.md`, `docs/decisions.md`
- origin보다 18 커밋 앞섰다(마감 커밋 전 기준). **푸시 시점은 사용자 확인 필요.**

## QA 때 볼 것
- **공통**: qa-tester 호출 프롬프트에 다음을 넣는다.
  - `.claude/skills/qa-verdict/SKILL.md`
  - 캔버스 경로와 "캔버스 11장 기입 확인"(72c662a로 체크리스트 첫 항목이 됐다)
  - 트리에 다른 GPT 작업이 섞여 있다는 사실(D-196)
- **비DB 회귀**: 고정 명령 1회로 GPT 주장 1,210 passed·실패 0을 검증한다. 9일차 pm 마지막 실측은 1,179 passed·실패 0(T-77, T-66 변경 없는 트리)이다. 판정 기준은 passed 수가 아니라 **실패 0**이다.
- **T-73**: 외부 API·Neo4j 0. 실제 정답셋 경로를 만들지 않았는지 확인한다. Excel CSV 왕복(`utf-8-sig`·`="값"`·잠금 칸 복구), 오류가 1건이라도 있으면 파일 변경 0, CLI 검수자·일자 필수 여부를 본다. 소유 파일은 `eval/extraction/`·`tests/eval/test_extraction_gold*.py`·`tests/fixtures/extraction_gold/`다.
- **T-66**: 7688 전체는 약 13~16분 걸린다(9일차 GPT 실측). 사용 전후 알림 줄을 남긴다. D-257에서 승인한 범위만 바뀌었는지 확인한다(`test_loader_qa.py` valid_to 테스트를 DART_DOC ID별 정확 `(1,3)`과 FTC 미변경 `(0,0)`으로 분할, 약화 금지). R9 직접 적재 5개 테스트에는 추출 활동 1줄만 허용한다(D-253). R10은 두 TTL을 한 그래프로 파싱해 10건이다. 7687 사용 0이어야 한다.

## 사용자 확인 필요 사항
- (종결) T-49 81행(D-259 ②): 사용자 "다 내가 확인했어. 근데 바꾸기 번거로우니까 일괄 처리해줘." → D-261. 재확인 없음, 시트 불변.
1. **SUPPLIES_TO `product` 추가 여부(D-258)**. 시한은 GPT T-74 초안 작성 전이다.
   - (a) 추가(pm 권고): planner가 F-15에 선택 필드를 넣고 소규모 후속 작업을 만든다. T-73 정답 형식에 선택 키 1개, T-75 검수 칸이 늘어난다.
   - (b) M3로 미룸
2. **T-54 7687 쓰기 확인(D-235)**. T-50 done 뒤에 묻는다.
3. **푸시 시점**(origin보다 18+ 커밋 앞).

## 10일차 순서
1. 아침: `git status`, `docs/claude_gpt/` 열린 알림, 8010·7687·7688 LISTEN, `dart_usage.json` 날짜(12-09 / 1,827 → 12-10은 0부터).
2. 9일차 마감 커밋(아직 안 했다면).
3. **qa-tester T-73 QA**(자원 없음) → pm done(`done-verdict`) → 커밋 → GPT T-74 요청 전달(`product` 답을 받았다면 반영).
4. **qa-tester T-66 QA**(7688) → pm done → 커밋 → GPT T-67(7688).
5. **GPT T-50 요청 전달**(착수 조건 충족, D-261). 사용자 `product` 답 → (a)면 planner를 호출하고 후속 작업 캔버스를 만든다.
6. GPT T-78(T-73 done 뒤, T-74와 병렬 가능. 단 GPT `doing`은 최대 2개).
7. T-50 done 뒤 T-54 사용자 확인.
- 3과 4는 순서를 지킨다(T-74 임계 경로 우선, D-260). 두 작업의 자원이 겹치지 않으므로 Claude 사용 한도 안에서 이어서 진행해도 된다.

## Neo4j·포트·외부 API 사용 순서
- **7688**: 열린 알림 없음(T-66 GPT 22:39:39 반납). 순서는 ① T-66 QA(qa-tester) → ② T-67(GPT)이다. 동시에 쓰지 않는다.
- **7687 읽기·8010**: 필요할 때만 쓰고 알림 줄을 남긴다. **7687 쓰기**: T-54뿐이다(T-50 done + 사용자 확인 뒤).
- **DART**: 10일차 계획 없음. **data.go.kr**: 없음(누계 517). **Anthropic**: 0. 실호출은 T-79부터이고 사전 비용을 보고해 승인받는다(D-189·D-199·D-200).

## 알아 둘 사실
- 비DB 고정 명령: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider`(D-82). 판정 기준은 **실패 0**(D-196). 9일차 마지막 pm 실측은 1,179 passed·11 skipped·274 deselected·실패 0(T-77)이고, GPT 주장은 1,210 passed·11 skipped·280 deselected다(미검증).
- 7688 전체: 9일차 기준선은 270 passed·2 skipped(`KGRAPH_QA_PERF` 전용), 13분 3초. T-66 뒤 GPT 주장은 276 passed다.
- 스키마 v0.2.1(9b23bd5), 매핑 2.4·spec 16.15. 기획 문서: 02_features v0.2.13, PRD v0.1.9, 03 v0.1.7.
- 데이터 버전
  - 7687: Entity 57,445·Evidence 14,150·HOLDS_SHARES 98,912·Hub 58(T-54 전, 변동 없음)
  - T-71 원문: `documents_m2` 매니페스트 1,365행(OK 1,354), rcept_list 1,354줄. 소비자는 rcept_list만 쓴다(D-251).
  - T-49 시트 md5: 작업 트리 `d9f6d8d9…`, LF `d7458c44…`(D-261 뒤에도 불변)
- DART: `dart_usage.json` = 2026-12-09 / 1,827(T-71). T-53 누계 21,869 / 26,644. data.go.kr 517(12-08). Anthropic 0, 크레딧 $20·자동 충전 꺼짐.
- 추출 기본 모델: Haiku 5.5(D-237). 에이전트 기본 모델: Sonnet/Opus(D-246).
- 문서에 40자리 해시·캐시 파일명을 쓰지 않는다(D-222). md5는 앞 8자리 + `…`로 적는다.

## 주의사항(9일차 교훈)
- **요청 글 경로 충돌**: GPT가 같은 경로에 초안을 먼저 만든 일이 있었다. pm이 요청 글을 쓰기 전에 그 경로에 파일이 있는지 확인하고, 있으면 덮어쓰지 말고 `_r2` 등으로 분리한다.
- **11장 미기입 재발 방지**: programmer·integrator 호출 프롬프트에 "캔버스 파일 11장에 직접 기입" 문구를 반드시 넣는다(D-255 ①, 72c662a ②③).
- **재개형 작업**: 실행 전에 매니페스트 사본을 `data/work/`에 남긴다(D-251 ②).
- **대리 입력**: 사용자 검수에 대리 입력이 섞이면 행 목록과 진술 근거를 남기고 해석 한계를 분리해 기록한다(D-259).
- `kgraph-neo4j-demo-1` 컨테이너는 출처 미확인 상태 그대로다(정리는 사용자 판단).
