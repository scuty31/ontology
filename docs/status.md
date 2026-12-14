# 상태 보고 (status)

**최신 점검: 2026-12-14 13일차 pm — T-92 단계 A 통과(D-315), T-75 행 판정 반영** — M2 **39/47 done(83%)**, doing 3(T-56·T-75·T-92), review 0, todo 5(T-79·T-80·T-81·T-82·T-93), blocked 0. **T-92**: 단계 A는 QA PASS(비DB 1,716 passed·실패 0, 반려 0), pm 재실행 341 passed. B2 161건은 제출됐고 Claude가 전수 대조 중이다. 단계 C가 남아 done이 아니다. **T-75**: 행 판정 770건(O 591·M 98·X 81)을 반영해 커밋했다(`c7300bd`, 푸시 안 함). 문서 50개는 DRAFT이며 보충분을 합친 뒤 완료로 바꾼다. **T-56**: 개정 1이 제출돼 Claude QA 중이다. DART 42회 사용, 재개는 QA PASS 뒤. **리스크**: ① T-93 보충이 끝나기 전에는 SC-07·08을 판정할 수 없다. ② T-79가 약 2일 늦어진다. ③ 다른 연도에서도 302가 나면 DART 여유 31회가 줄어든다. 사용자 확인 새 항목 없음. 다음: Codex T-93 단계 1, 단계 A 커밋 뒤 프롬프트 v2 보완(T-92 2.6). Claude T-56 개정 1 QA ∥ T-92 B2 대조.

이전 점검: **2026-12-14 13일차 pm — 검수 원칙·누락 보충 승인(D-309·D-314), T-92 B1 확인(D-310), T-56 개정 1(D-312)** — M2 **39/47 done(83%)**(분모 +1 = T-93), doing 3(T-56·T-75·T-92), review 0, todo 5(T-79·T-80·T-81·T-82·T-93), blocked 0. **T-56**: 단계 A QA PASS. 실수집은 FY2025 배치 30의 HTTP 302로 멈췄다. Codex가 개정 1을 고치고 Claude QA가 통과하면 재개한다. DART 42회 사용, 합계 예상 219회(상한 250). **T-92**: 단계 A는 Claude QA 중, B1 확인 통과, B2(161행) 착수 가능. **T-75**: 대조 770건 완료, 원칙 승인. "확실" 행 35건을 원칙에 맞춰 고친다(`data/work/t75/principle_fixes.csv`). 행 판정만 먼저 가져오고 문서는 DRAFT로 둔다. **T-93**: 빠진 관계 약 575건(추정) 보충을 등록했다([캔버스](specs/T-93.md)). **리스크**: ① 보충이 끝나기 전에는 SC-07·08을 판정할 수 없다. ② T-79가 약 2일 늦어진다. ③ 다른 연도에서도 302가 나면 DART 여유 31회가 줄어든다. 사용자 확인 새 항목 없음. 보충은 650건·질문 25개·45분을 넘을 것 같으면 다시 묻는다. 다음: Codex T-56 개정 1 → T-92 B2 → T-93 단계 1, Claude T-75 행 판정 반영 ∥ T-92 A QA.

이전 점검: **2026-12-14 13일차 pm — A안 승인(D-304), T-92 추가(D-305), T-56 단계 A 조건부 통과(D-306)** — M2 **39/46 done(85%)**(분모 +1 = T-92), doing 0, review 1(T-56), todo 6(T-75·T-79·T-80·T-81·T-82·T-92), blocked 0. T-78은 교차 QA PASS로 done 유지(D-303). T-56은 Codex가 수정 3건을 제출해 Claude 재검증을 기다린다. **T-92 단계 A는 착수 가능**하다([캔버스](specs/T-92.md)). 새 청크 규칙은 T-75 3회차 가져오기가 끝난 뒤에만 기본값이 된다. T-79는 T-75·T-92·비용 승인 전에 시작할 수 없다. **T-75 검수 방식이 바뀌었다(D-307)**: Claude가 770건을 전수 대조하고 사용자는 판단 항목만 확인한다(대조 진행 중). **리스크**: ① 사람이 모든 행을 본 정답이 아니어서 AI가 똑같이 잘못 읽은 행이 남을 수 있다. T-79 보고서에 한계로 적는다. ② XI.1 보충 행을 적게 추정했다(약 90행 → 약 170행). 사용자가 **당기 금액이 있는 계약만** 보충하기로 정했다(D-308, 상한 200행). **사용자 확인 필요**: T-56 단계 B 직전 DART 예상 205회·상한 250회 실행. 다음: T-56 재검증 → Codex T-92 A·B1 → pm의 B1 확인 → B2, T-75 1회차 가져오기.

**최신 점검: 2026-12-14 13일차 pm — 사용자 결정 반영(D-300), T-56 캔버스 확정(D-301)** — M2 **39/45 done(87%)**, doing 0, review 0, todo 6(T-56·T-75·T-79·T-80·T-81·T-82), blocked 0. **T-56 단계 A 착수 가능**(Codex 픽스처 구현, DART 0회, [캔버스](specs/T-56.md)). T-75는 오늘 1회차(D01~D16)부터 하루 1회차씩 사용자가 검수한다. 다음: Codex T-56 A → Claude 교차 QA → 사용자 재확인 → 단계 B 실수집. 리스크: 주요계정 API의 요청당 회사 수 한도와 응답 필드가 미확인이라 첫 1회 호출로 확인한다. **사용자 확인 필요(단계 B 직전)**: DART 예상 205회·상한 250회 실행.

**12일차 최종 마감: 2026-12-13 오케스트레이터** — M2 **39/45 done(87%)**, doing 0·review 0·todo 6(T-56·T-75·T-79·T-80·T-81·T-82)·blocked 0. 오늘 done T-88·T-91·T-74, 교차 QA PASS 5건(반려 0). 커밋 10개 모두 푸시, 작업 트리 깨끗함. 다음: **T-75 사용자 검수**(CSV 3개, 일정 사용자 확인). [12일차 기록](reports/daily/2026-12-13.md) · [13일차 인계](reports/daily/2026-12-14_handover_from_day12.md)

**최신 점검: 2026-12-13 pm — T-74 done(D-299)** — M2 **39/45 done(87%)**, doing 0, review 0, todo 6(T-56·**T-75 사용자 검수 착수 가능**·T-79·T-80·T-81·T-82), blocked 0. 공식 정답 초안 50문서 770관계, 검수 CSV 3개(2.55·3.10·2.97시간), 안내서 `eval/extraction_gold/REVIEW_GUIDE.md`. **사용자 확인 필요: T-75 검수 일정(3회차, 약 8.6시간).** 검수 CSV를 저장해 알려 주면 오케스트레이터가 회차별로 가져온다.

**최신 점검: 2026-12-13 pm — T-74 공식 초안·T-75 CSV 생성 허가(D-298), D24·D28 판정(D-297)** — M2 **38/45 done(84%)**, doing 1(T-74 Codex 생성 단계). 사본 770후보·원문 모호 15.32%·R4 517.25분(Claude 사전 점검 `docs/qa/T-74_precheck.md` 재현). 다음: Codex 생성(`docs/claude_gpt/2026-12-14_T-74_claude.md`) → review → qa-tester → T-74 done. **사용자 확인 필요: T-75 검수 일정(약 8.6시간, CSV 3개).**

**최신 점검: 2026-12-13 pm — T-91 done(D-296)** — M2 **38/45 done(84%)**, doing 1(T-74), review 0, todo 6(T-56·T-75·T-79·T-80·T-81·T-82), blocked 0. 금액 정책 `f16-0.1.3`(`백만외화` 7통화). Claude 교차 QA PASS(반려 0), pm 재실행 184+38 passed, 비DB 1,538 passed·실패 0(QA). 다음: Codex T-74 — 395블록 대조 마무리와 D47 33건 작업 사본 반영 → validate·T-78 정규화 → D-286 재판정.

**12일차 마감: 2026-12-13 pm** — M2 **37/45 done(82%)**, doing 1(T-74 Codex 395블록 대조), review 1(T-91 Codex 구현 완료·Claude 교차 QA 대기, 미커밋), todo 6(T-56·T-75·T-79·T-80·T-81·T-82), blocked 0. 오늘 done T-88(D-292). 교차 QA PASS: T-90(D-293), T-68·T-69(D-294, 경미 3건은 F-11 API 노출 때 문서화). T-91 캔버스 수정 1(D-295) 뒤 Codex가 구현하고 review 요청(33행 대조 PASS, 회귀는 Codex 환경 미실행 → QA 재실행). 비DB 1,489 passed·11 skipped·330 deselected·실패 0. 7687 읽기·7688 QA는 반납했고 8010·DART·Anthropic은 0. **사용자 확인 필요: 푸시(origin보다 앞선 커밋).** [마감 기록](reports/daily/2026-12-13.md) · [13일차 인계](reports/daily/2026-12-14_handover_from_day12.md)

**최신 점검: 2026-12-13 12일차 pm — T-88 done(D-292), T-90 교차 QA PASS(D-293), T-91 추가(D-290·D-291)** — M2 **37/45 done(82%)**(분모 +1 = T-91). doing 1(T-74), review 0, todo 7(T-56·T-75·T-79·T-80·T-81·T-82·T-91), blocked 0. M1 골든 20/20 회복(QA 하네스 rc 0). T-90은 done 유지(교차 QA 29+144 passed, 실후보 금액 294행 오류 0). 다음: T-90 묶음 커밋 → Codex T-91(`docs/specs/T-91.md`) ∥ Codex T-74 395블록 대조(`docs/claude_gpt/2026-12-13_T-74_claude.md`), Claude T-68 → T-69 사후 QA(D-282, 7688 알림 열림).

**최신 점검: 2026-12-11 [Codex 대행] — T-90 done(D-288), T-74 최종 대조 진행** — M2 **36/44 done**. T-74 사본 50문서 546후보, 원문 모호 87건(15.93%), R4 461.25분. D47 백만 단위 보증 33건의 단위·중복 대조가 추가로 남아 있다. 공식 정답 확정·T-75 CSV는 대기.

**11일차 마감: 2026-12-11 [Codex 대행]** — M2 **35/44 done**, 오늘 완료 T-89(`a0cdb9a`). T-74 시범·확대 판정과 T-88 실행 준비 완료. T-74 50문서 504후보(원문 모호 17.06%, R4 449.25분), 최종 원문 대조 진행 중. T-90 review. [마감 기록](reports/daily/2026-12-11.md) · [12일차 인계](reports/daily/2026-12-12_handover_from_day11.md)

**최신 점검: 2026-12-11 [Codex 대행] — T-74 세부 공시 추가 대조** — 50문서 504후보, 원문 모호 86건(17.06%), R4 449.25분. 일성건설·GS건설·LS에서 후보 97건 추가. T-90 review 유지, 공식 정답 및 T-75 CSV 대기.

**최신 점검: 2026-12-11 [Codex 대행] — T-74 후속 누락 대조** — 50문서 407후보, 원문 모호 85건(20.88%), R4 425분. D17·D47·D48 후보 61건 추가. T-90 행 통화 AUD·SAR·BRL 지원 추가, 금액 행 248건 정규화 통과, 회귀 144 passed, review 유지.

**최신 점검: 2026-12-11 [Codex 대행] — T-90 추가 단위 구현 완료, review** — M2 **35/44 done**. `f16-0.1.2`에 INR·천JPY·RUB 추가, 회귀 141 passed. T-74 사본의 금액 행 208건 정규화 오류 0. 공식 정답 확정과 T-75 CSV 생성 전 T-90 검토·완료 판정 및 T-74 원문 누락·중복 전수 대조가 남았다.

**최신 점검: 2026-12-11 [Codex 대행] — T-89 done(D-287)** — M2 **35/43 done**. Claude 교차 QA PASS(반려 0), PM 재실행 137 passed. T-74 작업 사본은 50문서 346후보, 원문 모호 24.57%. 전수 누락·중복 대조와 B′에서 추가 확인한 미지원 단위(INR·천JPY·RUB) 처리 후 공식 정답 및 T-75 CSV를 생성한다.

**최신 점검: 2026-12-11 [Codex 대행] — T-74 원문 재대조** — 50문서 346후보, 원문 모호 85건(24.57%), 검수 408.25분으로 D-286 수치 조건 충족. D05 차주 21건 해소, D33 보증액 상충 1건 추가. 공식 정답 및 T-75 CSV 생성은 미지원 단위 처리와 T-89 QA·완료 판정 이후.

**최신 점검: 2026-12-11 [Codex 대행] — T-74 D-286 중단 조건 도달** — 첫 판독 작업 사본 50문서·346후보, `TEXT_AMBIG` 105건(30.35%), R4 408.25분. 25% 상한 초과로 B′ 후속 작업을 중단했다. 원문 검증 오류 0건·D24 중복 경고 6건. 공식 정답 확정 및 T-75 CSV 생성 대기.

**최신 점검: 2026-12-11 [Codex 대행] — D-286 선행 검증 완료, B′ 첫 판독 착수** — 검증된 시범은 119후보, `TEXT_AMBIG` 26건(21.85%), R4 외삽 약 8시간 21분. B′ 첫 후보 묶음 49건의 원문 검증 이슈 0건. T-74 doing, 전체 50문서 게이트 판정 대기. 단위 정책 후속 T-89는 review, 12일차 Claude 교차 QA 대기.

**최신 점검: 2026-12-11 [Codex 대행] — T-74 단계 C 기준 확정(D-285)** — M2 **34/42 done(81%)**. T-74는 doing, B′ 40문서 착수 보류. 기존 시범 후보 재집계에서 `RULE_PENDING` 0건·`TEXT_AMBIG` 29/93건(31.2%), 검수 시간 외삽 약 7시간 49분. 시범 10문서의 누락·중복 추가 확인과 D-283 금액 단위 정책 확장이 남았다.

**최신 점검: 2026-12-11 11일차 오전 Claude 오케스트레이터 — 10일차 GPT 보고서 검토(상태 변경 없음)** — M2 **34/42 done(81%)**, doing 1(T-74, B′ 보류: AMBIG 63/107 = 58.9%), todo 7(T-56·T-75·T-79·T-80·T-81·T-82·T-88). **사용자 답 반영(D-281~D-284)**: Codex 위임 유효(D-281), T-68·T-69 12일차 Claude 사후 교차 QA(D-282), 금액 단위 23건 정책 확장 새 작업(D-283), T-74 단계 C 규칙 4건은 선택지 정리 후 사용자 확인(D-284). T-74 B′ 40문서 조건부 착수 승인(D-286: 신규 25건 검증 후, 전체 TEXT_AMBIG 25%·R4 12시간 초과 시 멈춤). 원래 확인 항목: ① D-276~D-280(T-87·T-78·T-67·T-68·T-69)을 `pm 대행 Codex`가 done 판정·커밋했으나 위임 지시가 decisions.md에 없음(D-275는 "사용자 확인 필요"로 남김) → 사용자 확인 후 D-281 기록 ② T-68·T-69는 D-275 배정 밖이며 명세 작성·구현·QA·done·커밋을 모두 Codex가 함, 교차 QA 없음 → 12일차 Claude qa-tester 사후 QA 제안 ③ T-74 단계 C 규칙 4건과 금액 단위 23건 정책 결정 필요. 상세: `docs/claude_gpt/2026-12-11_day10_review_claude.md`.

**최신 점검: 2026-12-10 T-69 완료(D-280)** — M2 **34/42 done(81%)**. 픽스처와 로컬 상장사 100곳의 SHACL 위반 0건, CQ 51/51, 비DB 1,385건 통과. 다음은 T-74 시범 범위 판정.

**마지막 점검: 2026-12-10 10일차 마감 pm — T-86·T-54 done(D-272·D-273), T-74 단계 B 허가(D-274), 11일차 GPT 전담 인계(D-275)** — **T-86 done**: QA 자체 PASS + pm 독립 재실행 비DB **1341 passed·11 skipped·280 deselected·실패 0**, 대상+config_qa 229 passed, 관계 줄 수·E 1,253·투자 원천 168,029 pm 독립 집계 일치. **T-54 done → M1 조건 C-5 충족**: 교차 QA PASS(7687 재측정 Entity 66,272·Evidence 29,975·HOLDS_SHARES 260,691·Hub 58·제약 9·인덱스 16, md5 19개), e2e 11 passed(integrator 로그). 골든 CQ-01_1·CQ-02_1 18/20 = 정당한 변화 → **T-88**(architect, `as_of`만 FY2022 구간으로, 사용자 재확인 불요). README 4단계 해소 명령 입력 순서 미반영 → **T-87**(GPT). **T-74**: pm 선정 재현 바이트 동일 → 단계 B 허가·B' 진행 조건 사전 판정, doing. 사용자 지시 "11일차까지 GPT" → 11일차 GPT 슬롯 A T-74, 슬롯 B T-78 → T-67 → T-87, done·커밋·QA는 12일차 Claude(구분은 사용자 확인 필요 — 4장). **M2 29/42 done(69%)**, doing 1(T-74), review 0, blocked 0, 오늘 done 7건.

이전 점검: **마지막 점검: 2026-12-10 10일차 pm T-54 실행 중 멈춤 판정(D-271)** — integrator가 R6 뒤·R7 전에서 규칙대로 멈춤(7687 쓰기 0·외부 API 0, R1~R6 완료: FY2025 승격·백업 2종·5개 연도 재해소 종료 0·R5 ①② 차이 0·엔터티 ID 변화 0). 판정: **Q1** `dart_directory.jsonl`은 해소 CLI 출력(캔버스 R3 pm 오기) → R3 백업·R7 승격·소유 파일에 추가(pm 대조 공식 8,021개 내용 불변 + 신규 713, D-264 승인 범위 안). **Q2** 그대로 수용 안 함 — 1차 스테이징은 M1 미해소 958개의 기존 이름이 이름·별칭에서 사라짐 → `--in` 파일 순서 2022·2025·2021·2023·2024로 재실행(코드 변경 0). pm 시험 실행(scratchpad): 관계·근거·이름표 md5 동일, M1 `name_ko` 변경 1,101 → **61**, 별칭 빠짐 45(5개 상한) — 상한으로 R5 ④에 넣음, D-264 승인 범위 안(사용자에게 정보 보고). **Q3·정답셋 가드** → 새 작업 **T-86**(qa-tester, T-54 R7 뒤, R8~과 병렬, T-54 done 선행). T-74의 `eval/extraction_gold/` 생성은 캔버스 허용, T-73 가드는 전후 상태 동일 가드로 대체. 알려진 실패 5종 D-181 규칙 등록. T-54 = **doing 유지**(반려 0, blocked 아님). 캔버스 T-54 개정 2·T-86 확정. **M2 27/40 done(67.5%)**, doing 1(T-54), todo 12(T-86 추가), blocked 0. 기록 `docs/reports/pm_day10_t54_hold.md`.

이전 점검: **마지막 점검: 2026-12-10 10일차 pm T-66·T-50 done(D-268·D-269)·T-54 준비·T-67 캔버스(D-270)** — **T-66 done**: qa-tester 1차 PASS(반려 0), 7688 276 passed·2 skipped(PERF)·실패 0(QA 실측, pm은 갈음), pm 재실행 T-66 비DB 5파일 **38 passed**·실패 0, 변경 전부 캔버스 5장 안·스키마/픽스처 diff 0. 경미 3건 수용(매니페스트 검사·FTC 빈 값 검사는 T-81 캔버스 요구로). Codex 독립 검증 파일은 커밋에 넣되 참고 기록(done 근거 아님). **T-50 done — SC-03 공식 판정 충족 192/200 = 0.9600**(Wilson 하한 0.9231), pm 재실행 `tests/resolve`+`test_config_qa` **254 passed**·시트 md5 불변·독립 대조 일치. **해석 한계 D-269 ①~④**(대리 입력 163행 전부 O·재확인 없음, 직접 입력 37행 0.7838, 오답 8건 모두 직접 UNRESOLVED, 여유 2행, 0.7980은 가정치) — M2 evaluator 필수 참조. **T-54**: 착수 조건 전부 충족·입력 md5 일치, **T-66 커밋 직후 integrator 호출 가능**(캔버스 개정 1). **T-67**: 캔버스 확정·GPT 요청 작성, GPT 슬롯(T-74·T-78) 빌 때 대기열 ①. **M2 27/39 done(69%)**. tasks.md 실측(T-48 이후): done 27·todo 12·doing 0·review 0·blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-10 10일차 pm T-84·T-85 done(D-267)** — qa-tester 1차 PASS 둘 다(반려 0, `docs/qa/T-84.md`·`T-85.md`), pm 재실행 `tests/extract`+`tests/eval/test_extraction_gold*.py` **232 passed**·`test_config_qa` 포함 288 passed·실패 0, 비DB는 QA 실측 1,337 passed·11 skipped·280 deselected·실패 0으로 갈음(T-66 미커밋·T-66 QA 7688 진행 중). 실호출 0(`data/raw/llm/`·원장 없음), 변경 전부 두 캔버스 5장 안. QA 경미 4건: ① 캔버스 문구 정오(12장) ② CRLF는 `.gitattributes` eol=lf로 스테이징 때 정규화 — 조치 없음 ③ `product` 앞뒤 공백 → **T-74 캔버스 개정 2**(A14 1문장) ④ 옛 CSV 거부 영향 0. 한 커밋 뒤 **T-78 착수 조건 충족 → GPT 슬롯 2 = T-78**, T-74 단계 B는 단계 A pm 회신에서 해시와 함께 허가. **M2 25/39 done(64%)**. tasks.md 실측: done 25·review 2(T-66·T-50)·todo 12·doing 0·blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-10 10일차 pm T-73 done(D-263)·사용자 답(D-264)·`product` 후속 T-84·T-85(D-265)·T-74/T-78 순서(D-266)** — **T-73 done**: qa-tester 1차 PASS(반려 0), pm 재실행 T-73 집중+QA 보강+`test_config_qa` **139 passed**·실패 0, 비DB는 QA 실측 1,210 passed·11 skipped·280 deselected·실패 0으로 갈음(T-66 미커밋·T-66/T-50 QA 동시 진행, D-196). QA 경미 4건 수용 — ① A 행 키 칸 복구 없음 → 가져오기는 항상 `--docs-dir`·`--rcept-list`(T-74 개정 1·r2). **사용자 답(D-264)**: `product` (a) 추가(planner v0.2.14 반영), T-54 7687 쓰기 진행 승인(착수 = T-50 done), 푸시 완료(fe67829 = origin). **신규 T-84(F-15 `_RelationFields`·프롬프트)·T-85(F-29 정답 형식·CSV 칸)** — Claude programmer sonnet 한 세션·함께 QA·한 커밋(T-84 단독 반영 시 T-73 가져오기 테스트 깨짐, `gold_tools.py` 42·386행). U-12 = v1 그 자리 수정(실호출 0 확인), U-13 = 비 SUPPLIES_TO 값 경고·T-78 E9 보고만. **GPT**: T-74 단계 A 지금, 단계 B·T-78은 T-84·T-85 커밋 뒤. **M2 23/39 done(59%)**(분모 +2). tasks.md 실측: done 23·review 2(T-66·T-50 — T-50 상태 todo → review 반영, Claude QA 중)·todo 14·doing 0·blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-09 9일차 마감(pm daily-close, D-261·D-262)** — 오늘 done 5건(T-58·T-71·T-83·T-77·T-49), **M2 17/36 → 22/37 done(59%)**. tasks.md 실측(마감 반영 뒤): done 22·review 2(T-66·T-73, GPT review 요청 → Claude QA 10일차, 사용자 지시 "내일 진행")·todo 13·doing 0·blocked 0, QA 반려 0. **D-261 [확정-사용자]**: T-49 ② 종결. 사용자 "다 내가 확인했어. 근데 바꾸기 번거로우니까 일괄 처리해줘." → (c) 81행은 사용자 개별 확인·입력 대리, 재확인 없음, 시트 불변. T-50 캔버스 개정 1·요청 글 ② 칸 기입 → **T-50 착수 가능**. 외부 사용량: DART 1,827(T-71), data.go.kr 0, Anthropic 0, 7687 쓰기 0, 7688 열린 알림 0(T-66 GPT 22:39:39 반납). 비DB는 pm 마지막 실측 1,179 passed·실패 0(D-258)으로 갈음한다(GPT 미커밋 섞임, D-196). 인계: `docs/reports/daily/2026-12-10_handover_from_day9.md`, `docs/claude_gpt/2026-12-10_handover_gpt.md`. 사용자 확인 남음: `product`(D-258), T-54 7687 쓰기(T-50 뒤), 푸시 시점.

이전 점검: **2026-12-09 9일차 밤 pm T-49 done(D-259)·T-50 캔버스(D-260)** — 사용자 SC-03 새 표본 검수 시트 pm 재검사: 200행·verdict 빈칸 0·검수 3열 외 차이 0(HEAD b69e95a 대조)·형식 모순 0, EXACT 61 O / ALIAS 6 O / UNRESOLVED 125 O·8 X(점추정 192/200, 공식 채점은 T-50). 입력 경위 기록(대리 일괄 입력 O 163/192행, 90·54행은 사용자 직접 수정 — D-259 정정) → **사용자 확인 필요 1건**(4장). T-50 캔버스 확정·GPT 요청 `claude_gpt/2026-12-09_T-50_claude.md`(착수 = 시트 커밋 + 사용자 답). **M2 22/37 done(59%)**, GPT T-66·T-73 review 요청(Claude QA 대기), blocked 0.

이전 점검: **마지막 점검: 2026-12-09 9일차 pm T-77 done(D-258)** — qa-tester 1차 PASS(반려 0, R1~R11 PASS), pm 재실행 `tests/extract`+`test_config_qa` 168 passed·비DB 1179 passed·11 skipped·274 deselected·실패 0, 변경 전부 캔버스 5장 범위, 해소기·common·ontology·기존 extract 모듈 diff 0, 실호출 0(`data/raw/llm/`·원장 없음). QA 경미 ② 관찰 카운터·③ 빈 relations 폐기 기록 없음은 수용(코드 변경 없음). ① **`product` 공급 갭은 F-15 출력 스키마 명세 누락**(T-76·T-77 결함 아님) → 사용자 확인 필요(4장). **M2 21/37 done(57%)**, doing 1(T-66 GPT)·review 0·blocked 0. T-78 착수 조건: T-77 review **충족**(done), T-73 done **미충족**(GPT 대기열, 아직 미착수).

이전 점검: **마지막 점검: 2026-12-09 9일차 pm T-66 재검수 질문 판정(D-257)** — GPT가 7688 기준선(270 passed·2 skipped·실패 0, 21:10:38 반납) 뒤 `test_loader_qa.py::test_non_structured_relation_valid_to_untouched`가 R6 (b)와 충돌한다고 보고하고 구현을 멈췄다. pm 대조 결과 새 명세가 맞다(04 스펙 16.8·F-09 v0.2.13, `rel:0508202260000001`은 2026-03-25로 닫힘 = examples_m2.ttl). 해당 테스트 1개만 (a) DART_DOC ID별 정확 대조 `(1, 3)`와 (b) FTC 5건 `ftc_completeness=None` 미변경 `(0, 0)`으로 나누도록 승인했다(약화 금지 조건 포함). R10은 두 TTL 한 그래프 파싱·10건·DERIVED/USER 사례로 보충했다. 캔버스 개정 2(R10·5장 표만, 11장 미수정), 회신 `docs/claude_gpt/2026-12-09_T-66_claude_r3.md`. 교차 검증 2라운드째라 pm이 확정했고 사용자 확인은 불요. **7688 다음 사용 순서: ① T-66 구현 재개(GPT, 최종 7688 전체 1회 — 답변 파일에 시작·종료 줄) → ② T-66 QA(qa-tester) → ③ T-67(GPT)**. 현재 7688 열린 알림 없음(T-66 기준선 21:10:38 반납). 상태 변화 없음: doing 2(T-66·T-77), blocked 0, M2 20/37(54%).

이전 점검: **마지막 점검: 2026-12-09 9일차 pm T-83 done(D-255)·planner 질문 판정(D-256)** — **T-83 done**: qa-tester 1차 PASS(반려 0), pm 재실행 집중+config_qa 202 passed·비DB 1122 passed·11 skipped·274 deselected·실패 0, architect v0.2.1(커밋 9b23bd5, 매핑 2.4·16.15)과 코드 일치. 절차 위반(programmer 캔버스 11장 미기재) → 1회 예외 승인·pm 사후 기록, 재발 방지는 호출 프롬프트·에이전트 정의·스킬 보강 **제안**(D-255 (2), 정의 파일 수정은 사용자 확인). `t83_report.md` 참고 기록으로 수용. **D-256**: planner 질문 4건 — F-09 검사 4개·`compute_valid_to` 인자 반영, `pick_annual_report` 정합 작업 없음(D-251 ①), F-29 매칭 규칙 반영, F-15 AC 보류 표시 — 모두 결정 문구 반영, 사용자 확인 불요. **T-77 review는 T-83 커밋을 기다린다.** **M2 20/37 done(54%)**, doing 2(T-66·T-77 GPT)·review 0·blocked 0.

이전 점검: **마지막 점검: 2026-12-09 9일차 pm 관계 ID 판정(D-254)** — architect 제안서 `docs/reports/arch_relation_id_merge_key.md` **안 A 채택**: `make_relation_id`에 선택 인자 `merge_key`(없으면 6개 값 공식 그대로 — M1·FTC·픽스처 ID 불변, 7687 재적재 0) + `llm_merge_key`(금액·통화·채권자·기간). pm 대조: `ids.py` 19~23행 6개 값, 호출처 3곳 모두 6개 인자, `postprocess.py` 미생성·LLM 관계 실데이터 0. 사용자 확인 불요(범위·비용·사용자 작업량 변화 없음). **새 작업 T-83**(Claude programmer sonnet → qa-tester, [캔버스](specs/T-83.md)), T-77 R7 개정 2(회신 `claude_gpt/2026-12-09_T-77_claude_r3.md`, review 제출 = T-83 커밋 뒤, `PIPELINE_VERSION` 유지), T-78 캔버스 개정 1(⑨ 사유). **D-253 발동 조건 정정**: 정답 쪽 충돌은 생길 수 없음(합성 청크 `chunk_id = gold_id`), 위험은 예측 쪽 FN → SC-07·08 과소 측정 — 시한 T-79 실측 전 필수·T-80 실행 전 절대선. 후속: architect v0.2.1, planner CR-20. **M2 19/37 done(51%)**(T-83 추가), doing 2(T-66·T-77 GPT)·review 0·blocked 0.

이전 점검: **마지막 점검: 2026-12-09 9일차 pm GPT 질문 회신(D-253)** — T-66·T-77 착수 검수 질문 3건 pm 확정(명세 보충, 범위·완료 조건 의미 변경 없음, 사용자 확인 불요). **T-77**: (1) 범위 밖 `ratio_pct`는 F-15 필드 검증 전에 None + `ratio_out_of_range`(F-16 CR-13 우선), 비SUPPLIES_TO 비율은 `ratio_ignored` (2) 병합 키는 다른데 `relation_id`가 같으면 충돌 그룹 전부 `RELATION_ID_CONFLICT` 폐기·검토 대기열 — ID 공식(CR-02)과 CR-14 병합 키의 빈틈은 **ontology-architect 검토 요청**(T-77을 막지 않음). **T-66**: R5 ② 때문에 깨질 직접 적재 테스트 5개(`test_loader.py` 4 + `test_cq_golden_qa.py` 1)에 추출 활동 적재 1줄 허용(R9 누락 보완, 단언 불변). 회신 `claude_gpt/2026-12-09_T-66_claude_r2.md`·`T-77_claude_r2.md`, 캔버스 개정 1(R 조항·5장 표만, 11장 미수정). M2 19/36 done(53%) 변화 없음, doing 2(T-66·T-77 — GPT 11장 재확인 뒤 구현)·review 0·blocked 0.

이전 점검: **마지막 점검: 2026-12-09 9일차 pm 캔버스 묶음 D(D-252)** — F-29 캔버스 3개 확정: **T-73**(정답셋 도구 — 형식 `index.jsonl`+`{rcept_no}.jsonl`, 검수 CSV `utf-8-sig`·키 칸 `="값"`·잠금 칸 원본 복구로 엑셀 앞자리 0 방지, 오류 1건이면 파일 변경 0, 검수자·일자 CLI 필수) · **T-74**(50문서 선정 = rcept_list ∩ 매니페스트 OK, 층 × 연도 할당·`sha1` 순서·회사 중복 없음, 청크 밖 키워드 줄까지 초안, GPT 직접 판독·LLM API 0, 멈춤 4개 — 검수 시간 외삽 > 12시간이면 사용자 보고) · **T-78**(정답도 T-77 `postprocess`로 정규화, SC-07 = GUARANTEES·SC-08 = SUPPLIES_TO, 재현율 분모 = 청크 밖 포함, SC-09 UNVERIFIABLE = 실패). 요청 글 `claude_gpt/2026-12-09_T-73_claude.md`·`T-74_claude.md`·`T-78_claude.md`. 소유 파일 서로·T-66·T-77과 겹침 0. GPT doing 2(T-66·T-77 — tasks 상태 todo → doing 반영, 둘 다 착수 검수 질문 pm 회신 대기). **M2 19/36 done(53%)** 변화 없음, doing 2·review 0·blocked 0. 사용자 작업량 변화 없음(T-75 6~12시간 유지).

이전 점검: **마지막 점검: 2026-12-09 9일차 pm T-71 done(D-251)** — QA 1차 PASS(qa-tester 교차 QA 대행, 반려 0, `docs/qa/T-71.md`). pm 재실행 T-71 단위+QA 보강+`test_config_qa` 92 passed, 비DB 고정 명령 1075 passed·11 skipped·274 deselected·실패 0. pm 독립 집계: 매니페스트 1,365행 OK 1,354·NOT_FOUND 11·FAILED 0, `[첨부정정]` 0, toc MATCH 1,354, rcept_list 1,354줄. DART 12-09 1,827회(T-71 누계 1,827 / 승인 2,200). QA 경미 4건 처리(D-251): `data/normalized/docs/` 밖 JSON 5개 = T-70 산출물 확인, 소비자는 rcept_list만 입력. **M2 19/36 done(53%)**, doing 0·review 0·blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-09 9일차 pm T-71 멈춤 판정(D-250)** — T-71 실행 1(15:25~16:09 KST)이 멈춤 조건 4(누적 실패 20)로 정상 정지. pm 재집계: 매니페스트 1,365행 OK 966·NOT_FOUND 11·FAILED 20·SKIPPED 368, DART 1,436회 = 로그 합 = `dart_usage.json` 12-09 값(남은 승인 764). 원인 1개: `pick_annual_report`가 고른 `[첨부정정]` 접수 33행(FAILED 20 `014` + 본문이 감사보고서뿐인 OK·MISMATCH 3 + SKIPPED 10). 판정: `filings.py`는 바꾸지 않고(T-77·T-80·T-70 표본 CLI·`test_filings` 파급) `universe_docs.py`에서 `[첨부정정]`을 걸러 재선택(캔버스 개정 1 R4-b·R11·U8·U9). 목록 캐시 사전 대조로 33행 모두 대체 후보 있음, 재개 예상 391회 → 누계 약 1,827 ≤ 2,200(사용자 재승인 불요). 해석 메모 5건 수용. planner 묶음에 F-05 정정본 선택 문구 추가. T-71 **todo → doing**(반려 0). M2 18/36 done(50%) 변화 없음, doing 1(T-71)·review 0·blocked 0. 다음: programmer T-71 재개(코드 보완 → 테스트 → 재개 실행) → 교차 QA → pm done. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-09 9일차 pm 묶음 C(D-245~D-249)** — 사용자 승인 확정 2건: T-71 DART 최대 2,200회(D-245, 같은 날 합계 18,000 이하 유지, 오늘 `dart_usage.json` 12-08 날짜라 0에서 시작), 에이전트 모델 기본값 Sonnet/Opus(D-246, doc-writer haiku → sonnet은 커밋 d22c411, 제품 추출 모델 Haiku 5.5와 무관 — D-243 (3) 종결). 캔버스 확정 4건: **T-71**(D-247, Claude programmer sonnet, 멈춤 조건 6종) · **T-66**(D-248, GPT, 7688) · **T-77**(D-248, GPT, 실호출 0, U-08·U-09·유형 누락 확정) · **T-80**(D-249, 착수는 T-71·T-77·T-78·T-79 done + 사용자 비용 승인 뒤, Batch 예약 정리 절차). GPT 요청 `claude_gpt/2026-12-09_T-66_claude.md`·`2026-12-09_T-77_claude.md`. 세 작업 소유 파일 겹침 0. M2 18/36 done(50%) 변화 없음, doing 0·review 0·blocked 0(착수는 각 담당 11장 뒤).

이전 점검: **2026-12-09 9일차 pm T-58 done(D-244)** — QA 1차 PASS(반려 0, `docs/qa/T-58.md`). pm 재실행 `web/` `npm ci`·`npm run build` 성공, `npm test` **11 passed·실패 0**, 임시 디렉터리 생성본 md5 = `web/` 생성 파일 2개(cc5398a5…·c5fc5f53…), `src`·`tests` diff 0(비DB 회귀는 QA 1,039 passed·실패 0 인용). QA 경미 4건: R7 fps GPT 53.0fps 수용·독립 재측정 M2 evaluator 이월(조건부), `tap`·`dbltap` 자동 테스트는 다음 `web/` 캔버스 필수, KRW "—" 수용, audit 4건 전부 개발 의존성(`--omit=dev` 0). **M2 18/36 done(50%)**, doing 0·review 0·blocked 0. 사용자 대기 항목은 아래 이전 점검과 같음(새 항목 없음).

이전 점검: **마지막 점검: 2026-12-09 0시경(8일차 마감, pm daily-close, D-243)** — 8일차 done 10건(T-57·T-53·T-63·T-59·T-72·T-61a·T-64·T-65·T-61·T-76), **M2 17/36 done(47%)**(아침 7/35). tasks.md 실측: done 17·review 1(T-58, QA 1차 PASS 반려 0, **pm done 판정·커밋은 9일차 첫 일**)·todo 18·doing 0·blocked 0. 사용자 대기: T-71 DART 2,200회 승인(D-240), planner 기획 문서 변경 5건(D-237), T-49 검수(T-50 선행), T-54 7687 쓰기 전 확인(D-235), 에이전트 모델 기본값(Sonnet 지정) 변경 여부 확인(D-243 (3)). 외부 사용량: DART 8,095(누계 T-53 21,869/26,644), data.go.kr 517, Anthropic 0. 인계: `docs/reports/daily/2026-12-09_handover_from_day8.md`, `docs/claude_gpt/2026-12-09_handover_gpt.md`.

이전 점검: 2026-12-08 8일차 심야 pm T-76 done(D-242)** — QA PASS 반려 0, pm 재실행 111 passed, 경미 3건(Batch pending 예약 정리는 T-80 이월). 이전: T-61 done(D-241)** — QA 1차 PASS(반려 0), pm 재실행 집중 113 passed, QA 실측 비DB 1,001·7688 272 passed 실패 0. 경미: test_financials 재구성은 승인 기록 없음, 강화 방향이라 수용(편차 기록). T-66·T-69 의존(T-61) 해소. 이전 점검: **2026-12-08 8일차 밤 pm 사용자 결정 반영·T-65 done(D-237~D-240)** — 코드 변경 0, 외부 호출·Neo4j 0. (1) **사용자 결정 D-237**: 추출 기본 모델 = **Haiku 5.5**(T-65 비용 확인 답 "C"). D-161 "Haiku·Sonnet 비교"를 "Haiku 먼저, SC-07·08 미달이면 Sonnet 호출 없이 사용자 확인"으로 바꾸고, Haiku 게이트(T-79 층별 P·R·잘림·폐기율 보고, T-80 파일럿 30문서)를 추가. 상한 $300·50% 알림 불변, 배정 = 정답셋 Haiku 약 $3 + 유니버스 Haiku Batch 약 $8(중앙 합 약 $11, 2배 약 $21, 잔액 $20 — 사실). 정답셋 초안 = GPT 규칙 유지. (2) **T-76 캔버스 수정 D-238**(GPT 미착수 확인 → 본문 수정): S14 모델별 `max_output_tokens`·`context_tokens`(T-79 pm 확정)·Haiku 가격 구간 10만 토큰. (3) **T-65 done D-239**: pm 재실행 `tests/analysis` 12 passed·`test_config_qa` 56 passed·CLI 2회 md5 동일, R2 420·U 455·비용 4줄 독립 재계산 일치, Haiku 기준 확인 조건 4가지 통과. (4) **T-71 DART 상한 2,200회 승인 요청 D-240**(사용자 확인 필요, 4장). (5) planner 변경 요청 5건(PRD Q3·Q4, 02_features F-00·F-15, 03_milestones 비용 내역 — 5장). **M2 15/36 done(42%)**, doing 1(T-61), review 0, blocked 0.

이전 점검: **2026-12-08 8일차 저녁 pm 캔버스 4건(D-233~D-236)** — 코드 변경 0, 외부 호출·Neo4j 0. (1) **T-65**(Claude, 지금 착수 가능): 상장 = KOSPI·KOSDAQ·KONEX, 집단 = 202605 소속, 건설 KSIC `41`·`42`, 2차전지 KSIC `282` + 소재 보충 8사, FY2023~2025, 층 건설 > 2차전지 > 집단. pm 사전 계산 U 455·문서 1,354·T-71 DART 1,809회·Sonnet Batch 약 $139~$155 → $150 기준을 근소하게 넘을 수 있어 review 때 사용자 확인 가능성(D-233). (2) **T-76**(GPT, 지금 착수 가능): 원장 `data/cache/llm_cost_ledger.jsonl`, 단가 `config/llm_pricing.yaml`(모델 ID는 T-79 때 확정), 50% 알림 = 원장 줄·파일·경고, 호출 전 상한 사전 중단, credit 소진 = 재시도 0·종료 코드 3, Batch 모의 구현, 큰 표 비분할 + `max_tokens` 8,192(D-234). (3) **T-54**(integrator, T-50 done 대기): FY2025 승격(`.parts` 포함) → 스테이징 재해소 → M1 보존 대조 → **사용자 확인 뒤** 7687 MERGE 적재(삭제 금지) → C-5·`assert filtered`·README(D-235). (4) **T-58**(GPT, 다음 빈 슬롯): `/subgraph` 없음 → `/entities/{id}/relations`로 1홉 확장, CQ-15 준비 중·CQ-17 미표시, 생성 파일 임시 디렉터리 md5, 페이지네이션·"준비 중" 테스트(D-236). `/subgraph`·`/financials` 담당은 T-68 캔버스에서. **M2 14/36 done(39%)**, doing 1(T-61), review 0, blocked 0. pm `test_config_qa.py` 실행 결과는 5장.

이전 점검: **마지막 점검: 2026-12-08 8일차 pm T-64 done·T-61 r2 판정(D-231·D-232)** — (1) **T-64 done**(D-231): GPT 교차 QA PASS(반려 0, 원응답 XML 직접 재계수·해소 표본 12행), pm 산출물 md5·사용량 517 재확인. 경미: 보고서 오기(`duplicate_corp_reg_no` = 0), 10위 동률 5개(T-65 캔버스에 반영), 알림은 호출 전 생성(종결). **T-65 착수 가능**(캔버스 다음 일). (2) **T-61 → doing**(GPT): r2 착수 기준선 실패 0(비DB 986·7688 272) → 픽스처 반영 뒤 `test_m1_jsonl_roundtrip` 2건 실패를 pm이 재현. 원인은 테스트가 전체를 M1으로 가정한 것(캔버스 빈틈, 반려 아님). 승인 = 캔버스 5장 R6-b(22행만 규칙 기반 대상 분리, 23·24행 불변, 하드코딩·약화 금지). 변경 후 7688 전체 회귀·영향 분석이 남음(D-232, 답신 `claude_gpt/2026-12-08_T-61_r3_claude.md`). **M2 14/36 done(39%)**, doing 1(T-61), review 0, blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-08 8일차 pm T-61a done(D-230)** — pm 재실행 `test_config_qa.py` **56 passed**(38 + 새 18), 전수 스캔 적중 0. 변이 2개를 직접 재현(거부 목록 제거·serviceKey 규칙 제거 → 각각 검출 사례가 뒤집힘). diff는 캔버스 구역 안이고 `_SECRET_PAT`·기존 7사례는 그대로. 편차 2건 수용: serviceKey 따옴표 허용(검사 강화), 별도 보고서 파일(경미). **T-61 재착수 조건 ① 충족(T-61a 커밋 뒤)** — 요청 `claude_gpt/2026-12-08_T-61_r2_claude.md` 유효. **M2 13/36 done(36%)**, doing 0, review 1(T-64), blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-08 8일차 pm T-61 충돌 판정·T-64 review·T-72 done(D-226~D-229)** — (1) **T-61**: GPT가 착수 검수에서 정지(픽스처 변경 0, 7688 19:24:43 반납). R2·R5의 가상 40자리 `source_text_sha1`이 비밀값 검사 `test_no_secret_literals_in_src_and_tests`에 걸림(재현 확인). 판정 = 캔버스 결함으로 생긴 명세 충돌, 키 노출 아님(D-226). 해결 = 새 선행 작업 **T-61a**(qa-tester, [캔버스](specs/T-61a.md)) — `tests/` 아래 `*_sha1` 필드에 바로 붙은 값만 예외, 지금 못 잡는 data.go.kr `serviceKey` 검출 추가, 기존 패턴·사례 유지. T-61은 **todo 보류**(반려 아님)이고 재착수 = T-61a 커밋 뒤 기준선 재측정(D-227, 요청 `claude_gpt/2026-12-08_T-61_r2_claude.md`). (2) **T-64 → review**(D-228): data.go.kr 517회(≤ 1,300), FAILED 0. pm이 보고서와 작업 파일을 대조해 불일치 0(md5 6개, AC 1 년월 6개 집단 수·소속 수, AC 2 방법별·상장, AC 3 위반 0). 보고서의 "법인등록번호 2건 일치 미산출"은 오기 — `report.json` `duplicate_corp_reg_no` = 0. 방법별 년월 분해 없음·보도자료 미확인은 완료 조건에 걸리지 않음. GPT 교차 QA 요청(`claude_gpt/2026-12-08_T-64_qa_request_claude.md`). (3) **T-72 done**(D-229): qa-tester 1차 PASS(반려 0), pm 재실행 `tests/extract` + 비밀값 검사 55 passed, QA 비DB 968 passed·실패 0. AC 1·4 충족, AC 2·3은 T-79. 경미 3건 중 2건을 T-76(큰 표 15,085자)·T-79(주석 블록 제목 미검출 2건)로 넘김. T-76 의존 충족. **M2 12/36 done(33%)**(T-61a 추가), doing 0, review 1(T-64), blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-08 8일차 pm T-59 done(D-225)** — qa-tester 1차 PASS(반려 0). pm 재실행 `tests/store tests/infra` 비DB **31 passed·실패 0**, 전체 비DB는 D-223 실행(951 passed·실패 0, T-59 포함 트리), 7688은 QA 근거(270 passed·2 skipped = `KGRAPH_QA_PERF` 전용, 별도 PERF 실행 통과 — 캔버스 "skip 0"과의 차이는 경미). diff는 5장 소유·사전 승인 줄만, `loader.py`·`ontology/` 변경 0. **D-174 ① 해소 → 알려진 실패 규칙 종료, 알려진 실패 0(비DB·neo4j)**. 의존 해소: **T-61 착수 가능**, T-54는 T-50만, T-66은 T-61만 남음. 7688 비어 있음. T-64 캔버스 3장에 T-63 커밋 `aec47c5`. **M2 11/35 done(31%)**, doing 0, review 0, blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-08 8일차 pm T-53·T-63 done, 키 검사 오탐 정리(D-222~D-224)** — (1) T-53 GPT 교차 QA FAIL 1건(`test_no_secret_literals_in_src_and_tests`)은 pm이 41c3e64에서 `docs/specs/T-64.md` 3장에 쓴 corpCode 캐시 ZIP 파일명(sha1 40자리) 오탐 — 키 아님·노출 없음. 표기를 `corpCode/*.zip` + md5로 바꾸고 docs·src·tests 전수 적중 0, 집중 명령 38 passed. 앞으로 캔버스·문서에 캐시 파일명·40자리 커밋 해시 금지(D-222). (2) **T-53 done**(D-223): FAIL은 T-53 밖 원인이라 반려에 세지 않음(누적 0), AC 9개 GPT PASS, pm 재실행 비DB **951 passed·11 skipped·274 deselected·실패 0**(149s, T-59·T-63 미커밋 섞임 D-196), GPT 재확인 불요. (3) **T-63 done**(D-224): qa-tester PASS(반려 0), pm 재실행 FTC 38 passed, usage md5 불변·파일 21. T-64 캔버스 3장 기준 = 내용 md5(커밋 전 판정), **R2 dry-run 700 게이트 모순 해소**(T-63 dry-run 고정 가정 1,207 — 가정 확인용으로 바꿈). **M2 10/35 done(29%)**, doing 1(T-59), review 0, blocked 0. T-64 착수 가능(Claude), T-54는 T-50·T-59 대기. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-08 8일차 pm T-57 done(D-221)** — 2차 QA **PASS**(`docs/qa/T-57.md` 2차 절, 누적 반려 1회). pm 재실행 `web/` `npm test` **5 passed·실패 0**, 실행 전후 생성 파일 md5 불변(cc5398a5…·c5fc5f53…, QA 임시 디렉터리 생성본과 같음). Python 변경 0(`src/kgraph/api` diff·log 0)이라 비DB pytest는 재실행하지 않음 — 지금 트리에 GPT T-59·T-63 미커밋 파일이 섞여 T-57 근거가 안 됨(D-196), Python 회귀 근거는 QA 1차 951 passed·실패 0. 변경 파일은 캔버스 5장 소유 + QA·보고서 안, `web/node_modules`·`web/dist`는 `.gitignore` 제외 확인. T-58 의존 충족 → T-58 캔버스(D-217 (2) 문구 포함). **M2 8/35 done(23%)**, doing 2(T-59·T-63), review 1(T-53), blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **2026-12-08 8일차 pm T-53 2일차 점검 → review(D-218~D-220)** — T-53 2일차(FY2025 E 보충 → FY2021, 17:24~17:44) 보고 수치를 작업 기록과 대조해 불일치 0: 종료 코드 0·0, `network_calls` 1,432 + 6,663 = **8,095 = `dart_usage.json` 12-08 값**, T-53 누계 **21,869 ≤ 26,644**, FAILED 0, 불변식 전부 True(pm이 `check_inv.py 2021` 재실행), 병합 검증 (a)(b)(c) pm 재실행 출력이 기록과 바이트 동일, 기존 산출물 md5 불변(pm 재계산), E 집합 = master UNKNOWN 1,253사·Y/K/N 네트워크 0(pm 독립 확인). T-53 **doing → review**. 남은 것: GPT 교차 QA(요청 `docs/claude_gpt/2026-12-08_T-53_qa_request_claude.md`, **슬롯 비점유 예외** D-220), 비DB 고정 명령(GPT QA + pm done 때), 보고서 SC-02 표 형식 보완(경미, programmer). FY2025 병합본 승격은 캔버스대로 T-54 첫 단계(integrator), 작업 경로 동결·기준 md5(D-219). T-54 착수 조건 3개 모두 아직 미충족(T-53 review·T-50 todo·T-59 doing), 입력 md5 확정으로 캔버스 초안은 가능. DART 오늘 8,095/18,000. 사용자 확인 필요 없음.

이전 점검: **2026-12-08 8일차 pm T-57 QA 1차 처리(D-217)** — T-57 QA 1차 **FAIL, 반려 1회**(`docs/qa/T-57.md`, 사유 B2 하나: 12-07 제출 생성 파일이 T-55 이전 API 기준). 나머지 AC 충족(build·`npm test` 5 passed, 비DB 951 passed·11 skipped·실패 0, `main.py` diff 0, 실API 160행·숨김 52행). pm 확인: 임시 디렉터리 생성본 md5(cc5398a5…·c5fc5f53…) = 현재 `web/` 두 파일(QA 재생성본). done으로 넘기지 않은 이유: QA PASS 없음, 보고서 R2에 검증력 없는 문장, QA 재생성본의 구현 담당 채택 확인 필요. T-57 review → **doing**, GPT 축소 재작업(채택 확인·`gen:api` 전후 md5·R2 정정·11장, `claude_gpt/2026-12-08_T-57_rework_claude.md`), **슬롯 비점유 예외**. QA 덮어쓰기는 캔버스가 지정한 확인 절차라 위반 아님, 이후 미추적 생성 파일은 임시 디렉터리 비교(D-217 (2), T-58 캔버스에 반영). 캔버스 R2·10장 2 수정. **M2 7/35 done(20%)**, doing 4(T-53·T-57·T-59·T-63), review 0, blocked 0. 사용자 확인 새 항목 없음.

이전 점검: **2026-12-08 8일차 pm 상태 반영·캔버스 묶음(D-212~D-216, 17:30 KST 무렵)** — 상태: T-59 → **doing**(GPT 슬롯 A, 7688 알림 열림 — 12-07 23:39 시작, 12-08 17:24 전체 회귀 재개, 종료 줄 없음), T-63 → **doing**(GPT 슬롯 B, 보고서 초안 있음, review 요청 전), T-57 **review**(추가 기록 2건 충족 → qa-tester QA 진행 중, QA의 7687·8010 사용 17:25~17:26 종료), T-53 **doing**(2일차 DART 17:27 시작, cap2 10,552). **M2 7/35 done(20%)**, doing 3, review 1, blocked 0. GPT 대기열(D-212): ① T-72 ② T-50(T-49 뒤) ③ T-61(T-59 done 뒤) ④ T-58 ⑤ T-73. **U-11 확정(D-213)**: 판정 = 문서별 비율 산술평균 ≤ 20%, 합 비율·중앙값 병기, 분모 0·폴백 문서 제외, AC 판정은 T-79 정답셋 — 정의 보충(AC 의미 불변). 캔버스 확정 3건: **T-61**(D-214, GPT, 착수 = T-59 done, 기대값 영향 표 필수), **T-72**(D-215, GPT, 전달 10항·표본 실측), **T-64**(D-216, Claude, 지정년월 6개, AC 1 = API 공표 수치(`totalCount`·`sumCmpnyCo`) 대조 + 보도자료 참고, data.go.kr ≤ 1,300회 — 사용자 확인 불필요, 착수 = T-63 done). GPT 요청 글 2건(`claude_gpt/2026-12-08_T-61_claude.md`·`T-72_claude.md`). 사용자 확인 새 항목 없음.

이전 점검: **2026-12-07 밤 pm T-55 done 판정(D-211)** — 2차 QA **PASS**(`docs/qa/T-55.md` 2차 절, R3-1~R3-7 충족, 누적 반려 1회). pm 재실행 비DB **943 passed·11 skipped·273 deselected·실패 0**(110.44s, T-57·T-63 미커밋 섞인 트리). 7688 93 passed·8010 e2e 11 passed는 QA 실측으로 갈음(공유 자원 미사용). r3 변경 파일 전부 캔버스 4·5장 안, `service.py`·`ontology/`·QA 소유 테스트 diff 0, 키 패턴 0. D-181 임시 ③(`test_edge_args`) 종료. QA 경미 3건: E302 빈 줄·`hops` 덮어쓰기 → 다음에 해당 파일을 소유하는 작업 캔버스, e2e 공허 통과 → T-54 캔버스. **M2 7/35 done(20%)**(1차 5/14). 다음: GPT 슬롯 A **T-59**(7688), T-57 브라우저 확인 기록 → qa-tester T-57 QA, pm T-61 캔버스. 사용자 확인 새 항목 없음.

이전 점검: **2026-12-07 밤 pm T-55 QA 1차 판정(D-209·D-210)** — QA 1차 **FAIL, 반려 1회**(`docs/qa/T-55.md`). 구현 R1~R11은 모두 충족했고, 실패 사유는 캔버스 4장·10장 1·4의 새 테스트 파일 누락이다. 지금 done으로 두지 않는 이유는 세 가지다. ① `main.py` OpenAPI 헤더 설명 2건이 사용자에게 보이는 오류로 남는다(Result-Limit "10/100 고정", Result-Limited 정의에 offset 빠짐). ② 실데이터 페이지 이음은 수동 1회 확인뿐이라 회귀 감시 테스트가 없다. ③ None·"-" 지분율 탈락을 검사하는 테스트가 없다. 처리: QA가 쓴 테스트를 U1~U7·A1~A4로 인정하도록 캔버스를 고쳤고, GPT는 공백만 채우는 축소 재작업 r3를 한다(`claude_gpt/2026-12-08_T-55_claude_r3.md`). T-55는 review → **doing**이다. 2차 FAIL이면 blocked. pm 재실행 `tests/api tests/query tests/e2e` 비DB 57 passed·9 skipped·실패 0. limit 상한은 **노출 500·경로 50·offset 20,000으로 확정**했다(QA A/B: EA 1,561.0·PA 1,398.2·EB 1,403.3·PB 1,335.1 ms, 회귀 없음). R3(SC-05 여유)는 M2 재적재 뒤 재측정을 트리거로 갱신했다. GPT 순서: 슬롯 A T-55 r3, 슬롯 B T-57 실API 스모크 → T-63. M2 6/35 done(17%). 사용자 확인 새 항목 없음.

이전 점검: **2026-12-07 밤(8일차 파일 기준) pm T-55 성능 처리(D-208)** — GPT가 R10(c)로 잰 SC-05 p95 3,665.86 ms(기준 2,000)는 비교할 수 없는 측정이다. 워밍업 없이 1회만 쟀고 대조군·표본별 원자료가 없다. M1 기준선은 워밍업 뒤 906.61 ms, 워밍업 회차는 1,905.33 ms다. 그래서 회귀 여부를 아직 판정하지 않는다. 코드로 확인한 점: Cypher 행 상한은 고정이고 limit·offset·필터는 Python 후처리라서 상한을 내릴 근거가 없다. 잠정 상한 노출 500·경로 50·offset 20,000을 유지한다. SC-05는 M1과 같이 기본 인자로 판정하고(PRD 정의 그대로, 사용자 확인 불필요), limit 500·필터 조합은 따로 표기한다. 재측정은 qa-tester가 T-55 QA 안에서 한다. HEAD(T-46)와 T-55 코드를 워밍업 뒤 번갈아 3회 재고 노출·경로를 모두 잰다. 판정 규칙은 측정 전에 고정했다: 회귀 1.25배이고 차이 200 ms 초과면 FAIL, limit 영향이 200 ms 넘으면 상한을 200·20으로 내린다. T-55 doing → **review**. GPT 재작업은 지금 없다. M2 6/35 done(17%), doing 1(T-53), review 2(T-55·T-57). 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-07 7일차 pm 마감(D-206)** — 오늘 done 3건(T-60·T-62·T-70) + T-53 1일차(doing 유지), M2 착수(D-187), **M2 6/35 done(17%)**(1차 4/14, 2차 2/21). doing 2(T-53 Claude 2일차 대기·T-55 GPT 구현 중 미커밋), review 1(T-57 추가 기록 대기), blocked 0, QA 반려 0. **비DB 마감 재측정 901 passed·9 skipped·251 deselected·실패 0**(556.88s, T-55·T-57 미커밋 섞임, D-196). DART 12-07 13,794(T-53 13,774 + T-70 20), data.go.kr 12, Anthropic 0, 7687 쓰기 0, 열린 자원 알림 0. 키 패턴 점검 0건. 사용자 확인: 7일차 커밋 13개 푸시 여부, 사전 비용 승인 규칙 유지 여부(답 없음 → 유지). 보고 `docs/reports/daily/2026-12-07.md`, 인계 `docs/reports/daily/2026-12-08_handover_from_day7.md`·`docs/claude_gpt/2026-12-08_handover_gpt.md`.

이전 점검: **마지막 점검: 2026-12-07 7일차 pm T-70 done·실측 기획 영향(D-201~D-203)** — T-70(F-05 파서 + 표본 10건, Claude opus) QA 1차 PASS(반려 0, qa-tester가 GPT 대신 수행 — 캔버스 9장 대체 조항, D-201 기록). pm 재실행 `tests/ingest` 비DB **339 passed·1 deselected·실패 0**(= QA 335 + QA 보강 4). 대목차 145/145, 표 5개 불일치 0, 결정론 10/10, 정정본 선택 10/10, DART 20회(13,774 → 13,794, 상한 60). QA 경미 4건(D-202): 대조 스크립트는 T-71 캔버스에서 저장소 코드로 요구(T-71 programmer, T-65 done 뒤), 나머지 기록만. 실측 영향(D-203): 평문 중앙값 약 9.7만 자(05 가정 20만~50만보다 작음), 표 셀 포함 약 42만 자 → 20% = 약 8.4만 자로 05 비용 입력(선택 7만 자)과 같은 규모라 **재산정 보류**, T-72가 표본 10건 선택 분량 실측 → 중앙값 10만 자 초과 시 pm이 T-76 전 재계산. planner 묶음에 F-14 AC 20% 분모 정의 추가. T-72 착수 가능(캔버스·GPT 슬롯 필요), T-71은 T-65 남음. M2 2차 **2/21 done**. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-07 7일차 pm 사용자 결정 기록(D-198~D-200)** — (1) **D-198 [확정-사용자]**: T-70 DART **최대 60회 승인**(D-194 해소). 오늘 12-07 실행 가능 — `dart_usage.json` 12-07 = 13,774(T-53 1일차, pm 확인) + 60 = 13,834 ≤ 일 18,000, T-53 2일차는 12-08이라 겹치지 않음. `--daily-cap = min(18000, u+60)` 캔버스 그대로(12-08로 넘어가면 T-53 2일차 종료 뒤). (2) **D-199 [확정-사용자]**: Anthropic 자동 충전 꺼짐·켜지 않음 → 충전액 **$20이 실제 상한**(D-192 전제 확인). (3) **D-200 [확정-사용자]**: 크레딧 소진 시 "소진됐다"고만 알리고 충전 요청·재촉 안 함(D-189 (3)②·D-192 (2)② 충전 요청 문구 대체). 실행 중 소진 오류면 즉시 중단·부분 결과·비용 기록. 실행 전 예상 비용 사전 승인 규칙은 유지. T-76 캔버스에 소진 오류 정상 중단 테스트 메모. 작업 상태 변경 없음. 사용자 확인 새 항목 없음.

이전 점검: **마지막 점검: 2026-12-07 7일차 pm T-60 done·D-181 ① 종료(D-195~D-197)** — T-60(GPT) QA 1차 PASS(반려 0). pm 재실행 `tests/common` + `tests/store/test_financials_fact_id.py` 비DB **276 passed·실패 0**, `test_models_qa.py` 40 passed, 7688 `test_financials_fact_id.py` **2 passed**(15:41, 알림 `claude_gpt/2026-12-07_T-60pm_claude.md`). 비DB·7688 전체는 QA 실측(847 passed·실패 0 / 245 passed·2 failed — D-181 ② + T-55 원인 1). **D-181 ① 규칙 종료 — 비DB 알려진 실패 0**, 기준선은 "실패 0"(847은 T-55·T-57·T-70 미커밋이 섞인 값, passed 수는 7일차 마감에 pm이 재측정, D-196). `test_paths_qa.py::test_edge_args`는 T-55 R5(`limit<=0` 거부) 결과 → T-55 QA가 기대값 갱신, 그때까지 임시 알려진 실패 ③(D-197, GPT 안내 `claude_gpt/2026-12-07_T-55_claude_r1.md`). 레거시 중복 노드 경미는 기록만(T-81 캔버스 점검 1줄). T-63 착수 조건 중 T-60 done 충족 — 남은 조건은 GPT 슬롯(T-55 review 시 슬롯 A). 사용자 확인 새 항목 없음.

이전 점검: **2026-12-07 7일차 pm 사용자 결정 기록·T-63·T-70 캔버스(D-192~D-194)** — (1) **D-192 [확정-사용자]**: Anthropic Console 월 지출 한도 **설정 안 함**(사용자 2번). 비용 통제 = D-189 실행 규칙(사전 승인, `--budget-usd` = min(승인액, 잔액), 누적 $150 알림, $300 초과 실행 금지) + 충전액 상한(현재 $20, 부족하면 pm이 금액·근거와 함께 추가 충전 요청). (2) **T-63 캔버스 확정**(D-193, GPT, [specs/T-63.md](specs/T-63.md), 요청 `claude_gpt/2026-12-07_T-63_claude.md`): 실호출 0(픽스처 + T-62 캐시 사본), `api_endpoint` = 서비스 이름, 함수 인자 = 지정년월 6자리, 해소 = `jurirno` → `corp_reg_no` 정확 1건(마스터 3,984건 중복 0) 아니면 F-08 0.2.3, 완료 조건에 `ftc_usage.json` md5 불변. 착수 = T-60 done + 먼저 비는 GPT 슬롯(T-59·T-50보다 먼저, D-188 배치 변경). (3) **T-70 캔버스 확정**(D-194, Claude opus, [specs/T-70.md](specs/T-70.md)): **DART 최대 60회 사용자 승인 대기**(기본 20 + 교체 20 + 재시도 20, 예상 20~30), 12-08이면 T-53 2일차 종료 뒤, 승인 전 코드·오프라인 테스트만. 원문 저장 = DartClient 캐시 한 벌. 작업 행 done 변경 없음. 사용자 확인 필요: T-70 DART 60회 승인 1건.

이전 점검: **2026-12-07 7일차 pm T-62 done·Q7 (a) 확정(D-190·D-191)** — T-62 QA 1차 PASS(반려 0), pm 재실행 config 3파일 + ftc 2파일 **78 passed**·실패 0. data.go.kr 12회/40(캐시 10 + 오류 미캐시 2 = `ftc_usage.json` 12). 커밋 전 조건: `config.py` 35행 공백을 오케스트레이터가 HEAD 줄로 복원(diff +1줄만, U1 55 passed 확인). Q7 **(a) 유지 확정**: 4개 API 인증, `jurirno` 채움 100%, 일치 행 전부 상장(비상장 미해소는 마스터 범위 때문이라 (b) 전환 사유 아님) — 사용자 보고 불필요. `출자총액제한집단`은 UNKNOWN 유지·CR 없음(T-64 범위 2021~ 6개 지정년월에는 안 나옴, 나오면 멈춤). T-63 입력: 방법 A(집단코드별, 약 650회 추정) 채택, 202605 집단명 102/102 고유, `smerNm` 빈 값 None, 지정년월 6자리만, `base_url` 시그니처 인정. M2 2차 1/21 done. 다음: T-60 review·QA → done → T-63 캔버스(GPT). 사용자 확인 필요 새 항목 없음.

이전 점검: **2026-12-07 7일차 pm M2 착수 조건 판정·2차 분해(D-187~D-189)** — **M2 착수 조건 4/4 충족, 현재 마일스톤 M2로 전환**(D-187). (1) Q 결정 D-161 (2) C-1~C-3 D-175·D-176 (3) 스키마 D-174 — 조건부였던 validate.py 재실행을 pm이 오늘 했다: 종료 코드 0, CQ 51/51, 전체 실패 0건 (4) 키: Anthropic SET(오케스트레이터 확인, 크레딧 $20), 공정위 4개 API 활용신청·`.env` `DATA_API_KEY` 입력(인식은 T-62 첫 단계). 단서: Console 지출 한도 설정 미확인(T-79 전), `DATA_API_KEY` 인증·법인등록번호는 T-62에서 확인. D-185(GPT 작성, 사용자 확인 12-07)의 키 3/4 부분은 이번 판정으로 갱신, 검수일 12-08 유효. **2차 분해 T-62~T-82 21행**(D-188, tasks 2M2b절): Claude = T-62·T-64·T-65·T-70·T-71·T-79·T-80(실데이터·비용), GPT = T-63·T-66~T-69·T-72~T-74·T-76~T-78·T-82, integrator T-81, 사용자 T-75(정답셋 검수 6~12시간). **오늘 착수 T-62**(F-00 `data_api_key` + F-07 1단계, Claude sonnet, data.go.kr ≤ 40회, [캔버스](specs/T-62.md) D-189). GPT 새 착수 0(슬롯 T-60 doing·T-57 review 점유). Anthropic 비용 규칙(D-189): 실호출 전 사용자 승인, `--budget-usd` ≤ 잔액($20), 누적 $150 알림·$300 상한. 상태 정정: T-60 doing, T-57 review(추가 기록 2건 대기).

이전 점검: **2026-12-07 사용자 확정(D-185, GPT 작성·사용자 확인 12-07)** — T-49 검수일 12-08. (키 부분 '3/4'는 D-187로 갱신.)

이전 점검: **2026-12-07 7일차 pm T-53 1일차 점검 — 2일차 Go(D-186)** — T-53 1일차(FY2024 → FY2023)가 14:08~14:41에 끝났다. 두 연도 종료 코드 0, FAILED 0, `error_kind_counts {}`. FY2024는 data 2,906·013 1,117·관계 54,775행, FY2023은 2,821·1,202·52,733행. pm이 다시 확인한 결과 매니페스트 불변식이 전부 맞고, 기존 공식 산출물 11개 md5가 그대로이며 `.parts`도 변경 0이다. **DART 13,774회**(= network_calls 합 = `dart_usage.json` 12-07 증가분) ≤ 16,092. 이상 관찰 4건은 모두 2일차를 막지 않는다. ① 숫자형 `stock_knd`는 원천 오류(1개 보고서)라 기록만 한다. ② 2026-12 정정 접수는 기간 밖 항목이 정상적으로 잡은 것이라 기록만 한다. ③ `dart_usage` 쓰기 충돌은 2일차 운영 규칙으로 처리한다(실행 중 읽기 금지, 연도마다 count 대조). ④ FY2023에만 붙은 null 키 2개는 T-54 입력 규칙으로 넘긴다. **2일차(12-08~)**: FY2025 E 보충 → FY2021, 허용량 10,552(26,644 − 13,774 = 12,870보다 작음), `cap2 = min(18000, u2 + 10552)`. T-53 상태는 doing(2일차 대기)이다. 남은 DART 합계는 12,870이다. 사용자 확인 필요 없음.

이전 점검: **2026-12-07 7일차 pm T-53 캔버스 확정(D-184)** — `docs/specs/T-53.md` 확정, T-53 1일차(FY2024 → FY2023, 4,023사, 최대 16,092회) **오늘 착수 가능**(programmer Claude sonnet). 실행일 해석: T-52가 12-06 done이라 D-168 본문대로 12-07 = 1일차. 2일차(12-08 이후) FY2025 E 보충 → FY2021 최대 10,552, 합계 상한 26,644·일 18,000, `--daily-cap` 그날 계산값(1일차 `min(18000, u1+16092)`). DART 사용량 `{"date":"2026-12-02","count":11941}` → 오늘 0부터. FY2025 E 보충은 `data/work/t53_fy2025e/`에만 쓰고 공식 반영은 T-54 첫 단계. 코드 변경 없음, Neo4j 0, GPT 작업과 소유 파일 겹침 0. 교차 QA GPT는 2일차 뒤 일괄, 1일차 뒤 pm 점검 통과 시 2일차 진행. M2 1차 done 3/14 유지, doing 0(T-53은 programmer 착수 시 doing). 사용자 확인 필요 없음(승인 범위 안).

이전 점검: **2026-12-06 6일차 마감(pm)** — 오늘 done 5건(T-46·T-47·T-48·T-51·T-52), M1 63/63, C-1~C-3 충족, M2 착수 조건 3/4(키 2건 남음), M2 1차 3/14 done. 비DB 마감 재실행 806 passed·9 skipped·5 failed(알려진 실패 D-181 5건뿐, 249 deselected, 154.93s, pm 마감 재실행). DART 11,941/19,000(12-02 기록, 오늘 0). 7687 쓰기 0·열린 알림 없음, 7688 미사용. 미푸시 커밋 10개 + 마감 커밋, 미커밋은 사용자 옛 시트 1개. 일일 보고 `docs/reports/daily/2026-12-06.md`, 인계 `docs/reports/daily/2026-12-07_handover_from_day6.md`·`docs/claude_gpt/2026-12-07_handover_gpt.md`. 사용자 대기: 옛 시트 보존(커밋 권장), 푸시 시점, 키 2건(12-07), T-49 일정(12-08~09). DART 키 노출 점검 완료 — 패턴(data·git 이력) 0건, 실제 값 대조(`data/` 87,703개 파일) 0개. 이후 오케스트레이터: 6일차 커밋 전부 푸시(origin/main = f695a15), 옛 시트 보존 커밋.

6일차 pm GPT 배정 확대·T-52 done·회귀 5건(2026-12-06, D-178~D-182): 사용자가 GPT 배정 확대 승인(D-178). pm 세부(D-179): GPT = T-50·T-55·T-57·T-59·T-60(+T-61·F-14 후보·Claude 구현 교차 QA), 동시 `doing` 최대 2개, P-1 limit 잠정 노출 500·경로 50, README 경미 2건은 T-54 유지, F-14는 F-05 뒤로(행 없음). **T-52 done**(D-180: QA 1차 PASS, pm 재실행 `tests/ingest` 262 passed, dart_usage md5 불변 → DART 0, 재생성 md5 일치, 분류 A~F·GPT 집계 일치) → T-53 12-07부터 실행 가능. **회귀 5건**(`tests/common/test_models_qa.py`, 02_features v0.2.9 0.4와 `models.py` 불일치) = 알려진 실패로 분리하고 **T-60(F-00 M2 모델·ID + fact_id 적재, GPT)을 7일차 첫 작업**으로(D-181, 문서 되돌리기 안 기각). 캔버스·요청 확정: T-60·T-55·T-57·T-59. ~~사용자 확인 1건: FY2025 E 1,253사 보충 수집(D-182)~~ → **확정 D-183(권장 ②, T-53 2일차 최대 2,506회 추가 → 합계 상한 26,644)**.

6일차 pm T-47 done(2026-12-06, D-176): QA 1차 PASS(새 세션, 반려 0) — README만으로 데모 3 재현(HTTP 200·100개·`ev:2ef68460f76c54b6`, t39_demo 첫 세 상장사 일치), README 밖 정보 필요 0. pm diff 확인: 금지 패턴 0줄, R11 원문 1줄, 161 추가·0 삭제, 키 값 0. **M1 조건 C-1~C-3 모두 충족 → M2 착수 조건 (2) 충족, M2 착수 조건 3/4**(남은 것: 사용자 키 2건, 12-07 예정). QA 경미 2건(적재 표 11,941 칸 실측·추정 혼재, 데모 3 시간 "약 2~3초" vs 실측 3.4초)은 T-54(재적재 뒤 README 적재본 수치 갱신)에서 함께 고친다.

6일차 pm T-46 done(2026-12-06, D-175): Claude QA 1차 PASS(반려 0), pm 재실행 `tests/api tests/query tests/e2e`(비DB) 39 passed·9 skipped·실패 0, 실데이터 e2e는 QA 실측 9 passed(데모 3·5·6 Result-Limited true/true/false). **M1 조건 C-1 충족**, C-3은 OpenAPI 부분 완료·T-47 done 뒤 충족. 전체 비DB 고정 명령의 실패 4건(`tests/ingest/test_manifest.py`)은 T-52 진행 중 파일이라 T-46 무관으로 분리 — T-52 판정에서 해소 확인. T-55·T-57의 T-46 의존 해소, T-47 done 판정 선행 조건 충족(T-47 QA 진행 중).

6일차 pm M2 스키마 사용자 결정·착수 조건 판정(2026-12-06, D-173·D-174): 사용자가 `docs/reports/06_m2_schema_report.md` 6장 3건을 **권장안**으로 확정(D-173) — 외화 보증 환산 없음(CQ-17 합계 제외·건수만), CQ-17 한도 금액 합산 + 한도/잔액 기준 표시, w3id.org 미등록(외부 공개 시 등록). 세 결정 모두 architect v0.2.0(04 스펙 2·16장)과 같아 **스키마 수정 0**. **M2 착수 조건 (3) "architect M2 스키마" 충족**(D-174, 오케스트레이터 `validate.py` 재실행 실패 0 확인 조건부) — TTL·SHACL·SPARQL CQ-10~17 검증 101/101, Cypher 미실행은 M1 선례(T-23)처럼 M2 픽스처 뒤 F-11/F-28 완료 조건으로 이관. **M2 착수 조건 2/4**. 스키마 대기 해제: T-54(남은 의존 T-53·T-50·F-09 DDL 작업), T-56(남은 의존 planner CR-15·DART), T-58(남은 의존 T-57·planner F-24 표시 요구). D-165 (7)(8) 확정(architect 동의). **알려진 실패 1(Neo4j 테스트, 스키마 선행)**: 매핑 DDL 15 → 17문장이라 `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`가 실패 — F-09 DDL 작업(integrator, 2차 분해)에서 해소, 그 전까지 다른 작업 판정에서 제외.

6일차 pm T-48 done(2026-12-06, D-171): QA 1차 PASS(반려 0), pm 재실행 `tests/resolve` 198 passed. 새 시트 `eval/sc03/sc03_sheet_20261206_m2.csv` 200행(이전 표본과 키·name_clean 겹침 0, 해소기 0.2.3 단일, 검수 열 빈칸 200/200). SC-03 공식 지표 = 표본 전체 정확도 점추정 O/(O+X) ≥ 0.95(PRD·`score_sheet`·M1 선례)라 비례 표본으로 판정 가능 — 해소 행 정밀도(67행, Wilson 하한 약 0.946 한계)·ALIAS/FUZZY 방법별은 참고값·알려진 한계로만 기록, 보강 표본 불필요(D-164 변경 없음). **T-49 사용자 검수 착수 가능**(12-08~12-09, D-168 (2)).

6일차 pm 사용자 결정·T-51 done·T-52 캔버스(2026-12-06, D-168~D-170): 사용자가 D-166·T-51 확인 4건을 **모두 권장안**으로 확정(D-168) — D-166 해소. ① T-53 DART 2일 분할 승인(일 상한 18,000, 1일차 FY2024+FY2023 최대 16,092·2일차 FY2021 최대 8,046 + F-04 소량), 실행은 **T-52 done 다음 날부터**(빨라도 12-08), 착수 시 `dart_usage.json` 잔량 확인, 합계 24,138·일 18,000 초과 예상 시 재확인. ② T-49 검수 12-08~12-09 중 하루(3~4시간), 시트는 12-07까지. ③ 확장 연도 대상 = 종목코드 보유 전체 4,023사. ④ FY2025 E 회사 보충 수집은 보류(T-52 리포트 뒤 재결정). **T-51 done**(D-169: R1~R6 대조, `git diff` hunk 10개 의도 범위, pm 확인 4건 처리 — `client.py` 정보 노출만 T-52 소유, 매니페스트 필드·경로·시그니처 T-52 캔버스 확정, 머리 버전 줄 승인). **T-52 캔버스 확정**(D-170, [캔버스](specs/T-52.md)) → programmer(Claude, sonnet) 착수 가능(DART 0·Neo4j 0).

6일차 pm 키 일정·M2 1차 분해(2026-12-06, D-163~D-166): Anthropic·공정위 키는 **2026-12-07 발급 예정**(사용자 지시). 키 없는 작업은 선행 착수한다 — 규칙: 키 불필요 + T-46·T-47 파일·산출물과 무관 + architect M2 스키마와 무관이면 M2 착수 조건 충족 전에도 시작(D-163). M2 1차 작업 **T-48~T-58** 11행(tasks.md 2M2절, D-164). **오늘 착수 가능 2건**: T-48(C-4 SC-03 새 표본 시트, programmer, [캔버스](specs/T-48.md))·T-51(C-6 매니페스트·F-03 확장 요구, planner, [캔버스](specs/T-51.md)). T-46 done 대기: T-55 P-1·T-57 F-23. 스키마 대기: T-54 재적재·T-56 F-04·T-58 F-24. DART 대기: T-53(사용자 확인 D-166 (1)). P-1 세부 D-165(planner 제안 확정, 필터 단위·None 처리는 architect 의견 뒤 확정).

6일차 pm 사용자 결정 기록(2026-12-06, D-161): 사용자가 `docs/reports/05_m2_prep_report.md` 결정 5건을 **모두 권장안**으로 확정했다. Q3 (a) SDK 직접 루프·추출 모델 Haiku 5.5/Sonnet 5.5 비교, Q4 (b) 유니버스 약 300~500사 × 3개년·상한 $300, Q7 (a) 공정위 OpenAPI(불가 시 (b)), Q9 (b) 다른 모델 초안 + 50문서 전수 검수, P-1 M2 편입(범위 변경 승인). D-155 [제안]이 확정됐다. **M2 착수 조건 1/4 충족**(PRD Q 결정). 남은 것: T-46·T-47 done, architect M2 스키마, 사용자 키 발급 2건. 현재 T-46은 GPT 착수 전 검수에서 **보류**(T-47 알림 열림 + GPT 환경 docker PATH 없음), T-47은 integrator 재개 중(14:10 KST, 7687 읽기·8010).

6일차 pm C 단계(2026-12-06): M1 조건 C-1~C-3 작업 행 **T-46**(C-1 + C-3 OpenAPI, GPT)·**T-47**(C-2 + C-3 README, integrator) 신설, 캔버스 확정(D-156~D-159). M1 done 63/63 유지, M2 착수 전 조건 작업 0/2 done(todo 2). PRD Q3·Q4·Q7·Q9·P-1은 사용자 결정 대기.

5일차 마감(2026-12-05): **M1 조건부 Go 확정(D-154)** — 사용자가 D-152 6건 권장안 확정(D-153). M1 done **63/63(100%)**. 조건 C-1~C-3은 M2 착수 전, C-4 M2 첫 주, C-5 M2 첫 재적재, C-6 M2 첫 재수집 전. 6일차 첫 일: planner(03_milestones·PRD Q3·Q4·Q7·Q9). (4일차 마감 [pm 대행 GPT]: done 55/63, review 5, T-45 신설로 분모 62→63.)

- 마지막 점검: 2026-12-06 6일차 pm M2 스키마 사용자 결정·착수 조건 판정 (D-173·D-174, pm 대조: 04 스펙 2·16장, `git diff ontology/neo4j_mapping.md` DDL +2, `tests/infra/test_neo4j_capabilities.py` 15문장 단언, `service.py` `_REL_UNION`). 이전: 2026-12-06 6일차 pm T-48 done (D-171, pm 재실행 `tests/resolve` 198 passed, SC-03 지표 정의 확인). 이전: 2026-12-06 6일차 pm 사용자 결정·T-51 done·T-52 캔버스 (D-168~D-170, pm 재실행 `tests/ingest` 231 passed·1 deselected = T-52 기준선). 이전: 2026-12-06 6일차 pm 키 일정·M2 1차 분해 (D-163~D-166: 키 12-07 예정, 키 없는 작업 선행 착수 규칙, T-48~T-58, 캔버스 T-48·T-51, P-1 세부, 사용자 확인 2건). 이전: 2026-12-06 6일차 pm 사용자 결정 기록 (D-161: Q3·Q4·Q7·Q9·P-1 모두 권장안, D-155 확정. T-46 GPT 착수 전 보류 `docs/claude_gpt/2026-12-06_T-46_gpt.md`, T-47 integrator 재개 중 `docs/claude_gpt/2026-12-06_T-47_integrator_claude.md`). 이전: 2026-12-06 6일차 pm C 단계 (D-156~D-159: C-1~C-3 → T-46·T-47 파일 기준 분할, T-46 GPT·T-47 integrator 배정, C-1 헤더 `X-KGraph-Result-Limited`·`X-KGraph-Result-Limit` 채택·e2e true 비고정, C-3 인용 규칙·705 줄 제외, C-2 재현은 qa-tester 새 세션). 이전: 2026-12-05 5일차 마감 (D-153·D-154: 사용자 D-152 확정, T-41 done·M1 조건부 Go 확정, 일일 보고·6일차 인계). 이전: T-40·T-41 판정 (D-150~D-152: T-40 done, 교차 검증 1라운드 종결·사실 보정 2건, M1 조건부 Go 잠정·조건 C-1~C-6, 사용자 결정 6건). 이전: T-39 판정 (D-148·D-149: T-39 done, pm 판정 5건 — `--report` 명시 규칙, 키 grep 픽스처 예외, SC-03 같은 표본 한계·M2 재측정, 데모 단건 2초 초과는 T-40 관찰, 데모 5 차이 수치 인용 금지). 이전: 13:40 KST (D-146·D-147: 7687 재기동 뒤 pm 재실행 ② 20/20 → T-45·T-38b done, T-39 캔버스·GPT 요청 글). 이전: 13:20 KST (D-142~D-145: 5일차 계획 승인·T-40 Claude evaluator, D-136(3) 세션 분리 교차 검증 인정, T-37·T-32·T-33 done, T-45·T-38b review 유지 — 7687 호스트 포트 미게시로 재실행 ② 실패). 이전: 2026-12-03 3일차 마감 후 추가 (pm — D-134·D-135: T-37 사용자 판단 4건 기록, 판단 대기 0, 골든 yaml 변경 0). 이전: (pm — D-132·D-133: T-38a done, SC-05 여유 처리. 그 전 D-130 PRD v0.1.5, D-131 T-38 분할). 이전: 3일차 마감 (pm — D-126~D-129: T-36 done, 사용자 결정 CQ-05_2 (a)·4일차 일정, 일일 보고·인계). 이전: (pm — D-123~D-125: T-44·T-34b done, 비밀값 검사 테스트 보정 기록, GPT T-36 재추출 요청). 이전: (pm — D-122: T-44 허브 기준 B 9개 채택·허브 58, T-34b 신설, T-37 사전 대조 링크, 0주 관계 정책 질문 사용자 확인 필요). 이전: (pm — D-119~D-121: T-42·T-43 done, T-36 review(QA는 T-44 뒤), T-44 착수 조건 충족). 이전: (pm — D-118: T-17d done, T-42·T-43 review → GPT QA 요청). 이전: (pm — D-110~D-116: T-35·T-17c done, T-34a·T-36 예외 사후 기록, 후속 T-42·T-43·T-44·T-17d 신설, 재적재 전략, 허브 기준 B). 이전: T-34a done, T-35·T-36·T-17c 캔버스 확정
- 현재 마일스톤: **M2 — 관계 확장 + 그래프 탐색 UI**(D-187, 2026-12-07 착수). M1은 조건부 Go 확정(D-154), 조건 C-4~C-6은 M2 진행 중
- 작업 보드: `docs/tasks.md` (M1 작업 62개: T-01~T-44(T-38은 T-38a·T-38b로 분할, D-131) + T-07a·T-07b·T-09a·T-14b·T-17b·T-17c·**T-17d**·T-18a·T-18b·T-20a·T-21a·T-24a·T-30a·T-31a·T-31b·T-34a·**T-34b**)

## 1. 진척

| 구분 | 값 | 근거 |
|---|---|---|
| M1 작업 done | **63/63 (100%)** · D-154: T-41 | 5일차 pm D-144: T-37·T-32·T-33, D-146: T-45·T-38b, D-148: T-39, D-150: T-40 done |
| M1 조건 C-1~C-3 작업(M2 착수 전) | **2/2 done**(T-46 D-175, T-47 D-176). C-1·C-2·C-3 **모두 충족** | 근거 `docs/qa/T-46.md`·`docs/qa/T-47.md`·D-175·D-176. 이전 기록: D-156: C-1 = T-46, C-2 = T-47, C-3 = T-46 + T-47. 캔버스 `docs/specs/T-46.md`·`T-47.md` 확정. T-46 보류 근거 `docs/claude_gpt/2026-12-06_T-46_gpt.md`(T-47 알림에 종료 기록 없음, GPT PowerShell에서 `docker` 명령 없음 → 포트·관계 수 미확인, 구현 0). T-47 알림: 13:41 시작 → 14:09 중단(세션 종료, 8010 정리) → 14:10 재개(7687 읽기·8010, 쓰기 0·DART 0) |
| M2 착수 조건 | **4/4 충족 — M2 착수(D-187)** | (1) Q 결정 D-161 (2) C-1~C-3 D-175·D-176 (3) 스키마 D-174, validate.py pm 재실행 2026-12-07 종료 코드 0·CQ 51/51·실패 0 → 조건부 해소 (4) 키: Anthropic SET(오케스트레이터)·크레딧 $20, 공정위 4개 API 신청·`DATA_API_KEY` 입력. 단서: Console 지출 한도 미확인(T-79 전), `DATA_API_KEY` 인증·법인등록번호는 T-62. 이전 기록: 3/4(D-176) |
| M2 1차 작업(키 없는 작업, D-164 + D-179·D-181 추가 T-59~T-61) | **13/15 done**(**T-50 D-269**; **T-49 D-259**; **T-58 D-244**, T-61a 추가 D-226, T-61a D-230, **T-61 D-241**)(T-51 D-169, T-48 D-171, T-52 D-180, T-60 D-195, T-55 D-211, T-57 D-221, T-53 D-223, **T-59 D-225**). M2 전체 14/36 done(39%, 당시 값 — 8일차 마감 실측 17/36, D-243). T-61 보류(D-227, T-61a 커밋 뒤 재착수). T-61 캔버스 확정(D-214, 착수 = T-59 done). T-49 사용자 12-08~09. 대기: T-50(T-49)·T-54(T-53·T-50·T-59)·T-56(T-60·DART 2일차)·T-58(T-57)·T-61(T-60·T-55) | `docs/tasks.md` 2M2절 |
| M2 2차 작업(D-188, T-62~T-82 + **T-83 D-254** + **T-84·T-85 D-265**) | **17/24 done**(T-69 D-280, T-68 D-279, T-67 D-278, T-78 D-277, **T-66 D-268**; **T-84·T-85 D-267**; **T-73 D-263**; **T-77 D-258**; **T-83 D-255**; **T-71 D-251**; T-62 D-190, Q7 (a) 확정 D-191; T-70 D-201; T-63 D-224; T-72 D-229; T-64 D-231; **T-65 D-239**). M2 전체 **34/42 done(81%)**(T-87 D-276, 이전 29/42는 **T-86 D-272·T-54 D-273**, T-87·T-88 추가 D-273; 이전 27/40 — T-86 추가 D-271; 이전 27/39 — **T-66 D-268·T-50 D-269**; 이전 25/39 — **T-84·T-85 D-267**; 이전 23/39 — **T-73 D-263**, T-84·T-85 추가 D-265; 이전 22/37 — **T-49 D-259**; **T-77 D-258**; **T-83 D-255**; T-83 추가 D-254; **T-71 D-251**; T-58 D-244). 추출 기본 모델 Haiku 5.5(D-237). T-71 DART 2,200회 승인 확정(D-245), 캔버스 T-71·T-66·T-77·T-80 확정(D-247~D-249). T-65 착수 가능(D-231). T-64 착수 가능(D-224). 캔버스 확정 8일차: **T-72**(D-215, GPT 대기열 ①), **T-64**(D-216, 착수 = T-63 done). U-11 = D-213. T-71은 T-65 남음. 캔버스 확정: **T-63**(D-193, 착수 = T-60 done **충족(D-195)** + 먼저 비는 GPT 슬롯), **T-70**(D-194, DART 60회 사용자 승인 대기). 다음 GPT: T-63, T-66(T-59·T-61 뒤) | `docs/tasks.md` 2M2b절, `docs/qa/T-62.md` |
| doing | **1**(T-74 GPT 단계 B, D-274). 이전: **0**(D-270 기준 — T-74·T-78은 GPT 진행/전달 중이나 GPT 착수 기록 파일 미확인으로 todo 유지). 이전: 0(D-267 기준 — T-84·T-85 → done). 이전: 0(10일차 D-266 기준, T-84·T-85는 todo — Claude programmer 착수 대기). 이전: **0**(T-66 → review D-262). 이전: 1(GPT T-66; T-77 → done D-258). 이전: 2(GPT T-66·T-77 — D-252 때 tasks 반영). 이전: 0(T-71 → done D-251). 이전: 0(9일차 T-58 done 뒤). 이전: 0(8일차 마감 기준, T-58은 review). 이전: 0(T-64 → review D-228, T-61 착수 검수 정지 → todo 보류 D-227). 이전: 1(T-59 → done D-225) | D-225·D-227·D-228 |
| review | **0**(T-66 → done D-268, T-50 → done D-269). 이전: **2**(T-66·T-50 GPT, Claude QA 진행 중 — T-73 → done D-263, T-50 todo → review D-266). 이전: **2**(T-66·T-73 GPT review 요청, Claude QA 10일차 — D-262). 이전: 0(T-58 → done D-244). 이전: 1: T-64(Claude, GPT 교차 QA 요청 D-228). T-72 → done(D-229). 이전: 0 | D-228·D-229 |
| todo | M2 **12**(D-275 실측: T-56·67·68·69·75·78·79·80·81·82·87·88). 이전 12(D-270 실측 동일: T-54·56·67·68·69·74·75·78·79·80·81·82). 이전 12(D-267 실측: T-54·56·67·68·69·74·75·78·79·80·81·82). 이전: 14(D-266, T-84·85 포함). 이전: M2 23(T-83 → done D-255; 이전 24 — T-83 추가 D-254; 이전 23 — 1차 6 + T-61a·2차 16). 캔버스 확정: **T-61a**(D-226, T-72 QA 뒤 착수), T-61(D-227, T-61a 커밋 뒤 재착수) | `docs/tasks.md` 2M2·2M2b절, D-214~D-216 |
| blocked | 0 | 반려 2회 이상 없음(T-09a·T-31b·T-28 1회 후 통과) |
| M1 DoD 충족 | **9/9 충족 — M1 조건부 Go 확정(D-154)**, SC-03 조건부 충족 사용자 수용(D-153 (e)) (D-151). 03_milestones 체크박스는 planner 갱신 요청 | SC-01 2,770/2,770 · SC-02 FY2025 2,318/2,318 · SC-03 200/200(보정·재검수 후, 같은 표본 재측정, 원측정 94.00%) · SC-04 20/20 · SC-05 p95 노출 1,148.26·경로 1,192.00 ms · SC-06 이슈 0 · 752 passed·QA 대응표 · 픽스처 기동(T-29)+README 표식 제거 · 키 값 0/0/0. 근거 [t39_report](reports/t39_report.md), [eval_M1](eval/eval_M1.md) |
| 온톨로지 검증 | **통과 (v0.1.3)** | pm 재실행 2026-12-03(T-35 done): `ontology/tools/validate.py` → [PASS] 48, CQ 26/26, 전체 실패 0건 |
| 테스트(비Neo4j) | **기준 = 실패 0(D-196)**. **7일차 마감 pm 재측정 901 passed·9 skipped·251 deselected·실패 0**(556.88s, T-55·T-57 미커밋 섞임 — passed 수 기준 아님). 참고 847 passed·9 skipped·251 deselected·실패 0 — T-60 QA 실측 2026-12-07(595s, T-60 + T-55·T-57 미커밋 + T-70 미추적 테스트가 섞인 값, passed 수 기준 아님 — 7일차 마감 pm 재측정). pm 재실행 `tests/common`+`test_financials_fact_id.py` 276 passed(D-195). 이전: **806 passed·9 skipped·5 failed(알려진, D-181)** — T-52 QA 실측 2026-12-06(T-52 미커밋분 포함). pm 재실행 `tests/ingest` 262 passed(D-180). 이전 기록: | **pm 마감 재실행 2026-12-05**: 752 passed, 6 skipped(tests/e2e), 249 deselected(312.01s). 이전 **pm 재실행 2026-12-05(D-144)**: 전체 → **752 passed, 249 deselected**(195.49s, 경고 1). 이전 4일차 마감 GPT 752 passed. 이전 **pm 재실행 2026-12-03 T-38a done(D-132)**: 전체 → **747 passed, 249 deselected**(55.03s, 경고 1). 이전 **pm 재실행 2026-12-03 마감(D-126)**: 전체 → **747 passed, 249 deselected**(56.50s, 경고 1). 이전 **pm 재실행 2026-12-03(D-123·D-124, 58개 yaml)**: 전체 → **747 passed, 249 deselected**(57.44s, 경고 1), `tests/store/test_loader_unit.py` 22 passed, `tests/common/test_config_qa.py` 38 passed. 이전 **pm 재실행 2026-12-03(D-119·D-120)**: `tests/store tests/ingest` → 252 passed, 52 deselected(30.95s), 전체 → **739 passed, 249 deselected**(42.48s, 경고 1). 이전 **pm 재실행 2026-12-03(T-35 done, D-113)**: 전체 `-m "not neo4j and not live"` → **714 passed, 249 deselected**(165s, ontology v0.1.3 미커밋 포함). 이전 **pm 재실행 2026-12-03(T-34a done)**: 전체 `-m "not neo4j and not live"` → **714 passed, 249 deselected**(44.53s), 경고 1. 이전 **pm 재실행 2026-12-03(D-107)**: 전체 `-m "not neo4j and not live"` → **713 passed, 1 failed, 249 deselected**(41.37s). 실패 = `tests/store/test_loader_unit.py::test_repo_hub_file_is_empty_list`(허브 빈 목록 가정, D-105로 낡음) → T-34a. 이전 **pm 재실행 2026-12-03(D-104)**: 전체 `-m "not neo4j and not live"` → **714 passed, 249 deselected**(44.35s), 경고 1(Starlette). 작업 트리에 T-34 미커밋 스크립트 포함. 이전 **pm 재실행 2026-12-03(T-31b)**: `tests/resolve tests/common` → **443 passed**(6.79s). 이전 **pm 재실행 2026-12-02 밤**: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → **705 passed, 248 deselected**(56.2s), 경고 1(Starlette TestClient 사용 중단, 테스트 한정). T-09a QA 재검증의 비Neo4j 수치(705)와 같음 |
| 테스트(Neo4j) | QA 결과 근거(pm 미실행) | tests/query service 123 passed(T-14b), paths 71 passed(T-22), tests/api·eval 통과(T-25·T-27), tests/store·infra 74 passed·1 failed(T-09a) |
| 알려진 실패 | **0 — 규칙 종료(D-225)**: D-174 ① `test_mapping_ddl_runs_twice_and_matches` T-59로 해소. 이후 기준은 실패 0, 새 분리는 새 결정 필요. 이전: **1**(neo4j만, D-211: 임시 ③ 종료 — T-55 2차 QA 7688 통과) — 비DB 0(D-181 ① 5건 해소·규칙 종료, D-196) / ~~임시 ③~~ `tests/query/test_paths_qa.py::test_edge_args`(7688, T-55 R5 영향, T-55 QA 판정까지, D-197) / neo4j 1: `tests/infra/test_neo4j_capabilities.py::test_mapping_ddl_runs_twice_and_matches`(D-174 ①, T-59에서 해소) | 다른 작업 판정에서 같은 테스트 ID·같은 원인일 때만 분리. 이전: 0(T-34a done) |
| F-00 / F-01 / F-02 | done | T-03·T-04 / T-07·T-08(+a·b) / T-11·T-12 |
| F-03 지분 수집 | **done**(T-13·T-18·T-18a·T-18b·T-19) + 재작업 T-43(R-1·D-108 지표) 대기 | T-18b로 v0.2.3 완료 조건 잔여(지정 주주명·column_shift 목록) 충족 |
| F-08 엔터티 해소 | **done**(T-20·T-20a·T-30·T-31·T-30a·T-31a·**T-31b**) | 해소기 **0.2.3**(D-95(b), 보정 5행): 98,912관계(48,669/50,243), 중복 0, 1건 교체. v022 시트 200행 영향 0. SC-03 판정은 T-32·T-33 |
| F-09 GraphLoader | done(T-09·T-10·T-09a·T-34·T-34a·T-42·**T-44**·**T-34b**) | 실데이터 7687(T-44, D-123): Entity 57,450·Evidence 14,150·HOLDS_SHARES **98,912**(rejected 0)·valid_to 변경 80·평행 쌍 0·`:Hub` **58**(A 49 + B 9), 적재 ≤60.0s, SC-01 100%, SC-02 FY2025 100% |
| F-11 GraphService | **done**(T-14·T-15·T-14b) | CR-11 출처 구분 키 반영 |
| F-12 PathFinder | **done**(T-21·T-22) + 명세 보완 T-21a | 실데이터 SC-05 PASS·SC-06 PASS(T-38a, D-132). 고차수 입력 지연은 M1 알려진 한계(D-133) |
| F-22 REST API | **done**(T-24·T-25·**T-24a**, GPT 구현) | 8 엔드포인트, OpenAPI = 0.4절 모델 |
| F-28 골든 하네스 | **done**(T-26·T-27, GPT 구현) + 실데이터 골든 **T-36 done**(D-126) | 골든 20개(verified_by 빈 값, T-37 대기), T-44 뒤 변경 0/20. SC-04 판정 T-38b |
| F-32 실행 환경 | **done**(T-28·T-29, GPT 구현) | T-29 2차: 새 venv README 그대로 bootstrap 성공, 686 passed, 데모 8000·8001 health ok |

### 실데이터 현황
| 항목 | 값 | 근거 |
|---|---|---|
| Entity(종목코드 보유 법인) | 4,023 (Y 828 / K 1,834 / N 108 / E 1,253) | `data/normalized/entities/dart_master.jsonl` |
| SC-01 분모(D-61) | Y/K/N 2,770 | D-61 |
| F-03 RawRelation(T-18a 재생성) | FY2025 **48,857**행(대상 2,770, 데이터 2,710, 013 60, 오류 0, column_shift 8행 제외) / FY2022 50,447행(대상 4,023, 데이터 2,732, 013 1,291, 오류 0) | `wc -l`(pm 점검 2), `docs/reports/t18a_report.md` |
| 리포트 | LARGEST 0명 2·4(fallback 적용 67·89), stock_knd 미적용 8(+column_shift 8)·1행, relate 미적용 794·751종, 기한 밖 532·684 | `ownership_*.report.json`(pm 확인) |
| F-08 해소 산출물(0.2.2) | relations 98,912(FY2025 48,669 / FY2022 50,243), 중복 0, 끝점·evidence 누락 0 | `docs/qa/T-31.md` 5장 3항 |
| SC-03 시트 | 0.2.1 `eval/sc03/sc03_sheet_20261202.csv`(200행) 존재. **사용자용 0.2.2 `sc03_sheet_20261202_v022.csv`는 T-30a에서 생성 예정** | D-88 |
| DART 사용량(2026-12-02 기록) | **11,941 / 19,000** | `data/cache/dart_usage.json` — 3일차 호출 0(파일 날짜 2026-12-02 그대로, 3일차 마감 pm 확인) |

## 2. 완료·차단 작업

- **2026-12-10(D-279)**: T-68 QA PASS·반려 0·done. 통합 70건, 독립 1건, 비DB 1,383건 통과.

- **2026-12-10(D-278)**: T-67 done. 독립 QA PASS·반려 0, 7688 M2·M1 53 passed·1 xfailed, CQ-17-1의 비율 정밀도 차이 재현, 근거 15개 확인, 비DB 1,375 passed·실패 0.

- **2026-12-10(D-277)**: T-78 done. 독립 QA PASS·반려 0, 손계산 경계 검증 포함 집중 89 passed, 비DB 전체 1,375 passed·실패 0.

- **2026-12-10(D-276)**: T-87 QA PASS, 독립 재현 12/12 일치, 반려 0, done.

- **2026-12-10 마감 pm(D-272·D-273)**: done **T-86**(qa-tester 수행, pm 독립 재실행 1341 passed 실패 0), **T-54**(integrator, 교차 QA qa-tester 1차 PASS 반려 0, C-5 충족). 신설 T-87(GPT)·T-88(architect). blocked 없음
- **2026-12-10 pm(D-268·D-269)**: done **T-66**(GPT, qa-tester 1차 PASS 반려 0, 7688 276 passed QA 실측, pm 비DB 38 passed), **T-50**(GPT, qa-tester 1차 PASS 반려 0, SC-03 0.9600 충족, pm 254 passed, 해석 한계 D-269). blocked 없음
- **2026-12-10 pm(D-267)**: done **T-84·T-85**(Claude programmer 한 묶음, qa-tester 1차 PASS 반려 0, pm 232 passed·비DB QA 1,337 passed 실패 0, 실호출 0). blocked 없음
- **2026-12-10 pm(D-263~D-266)**: done **T-73**(GPT, qa-tester 1차 PASS 반려 0, pm 139 passed·비DB QA 1,210 passed 실패 0). 신설 **T-84·T-85**(`product`, Claude programmer 한 묶음). blocked 없음
- **2026-12-09 밤 pm(D-259)**: done **T-49**(사용자 검수, QA 대신 pm 시트 재검사 — 200행·빈칸 0·검수 열 외 불변). 해석 한계·사용자 확인 1건(②)은 4장. blocked 없음
- **2026-12-09 pm(D-258)**: done **T-77**(GPT, qa-tester 1차 PASS 반려 0, pm 168 passed·비DB 1179 passed 실패 0, 실호출 0). blocked 없음
- **2026-12-09 pm(D-255)**: done **T-83**(Claude programmer, qa-tester 대행 1차 PASS 반려 0, pm 202 passed·비DB 1122 passed 실패 0, architect v0.2.1 반영 확인). 캔버스 11장 미기재 → 1회 예외 승인(반복 시 QA FAIL 절차). blocked 없음
- **2026-12-09 pm(D-251)**: done **T-71**(Claude, qa-tester 교차 QA 1차 PASS 반려 0, pm 92 passed·비DB 1075 passed 실패 0, DART 1,827/2,200). blocked 없음
- **2026-12-09 pm(D-244)**: done **T-58**(GPT, qa-tester 1차 PASS 반려 0, pm `npm test` 11 passed·build 성공·생성 파일 md5 불변). R7 QA 재측정은 M2 evaluator 이월(조건부). blocked 없음
- **2026-12-08 밤 pm(D-237~D-240)**: done **T-65**(pm 판정, 독립 재계산 일치, 사용자 Haiku 선택으로 완료 조건 6 충족). blocked 없음
- **2026-12-08 pm(D-231·D-232)**: done **T-64**(GPT 교차 QA PASS 반려 0). T-61 doing(r2 질문 승인, 반려 아님). blocked 없음
- **2026-12-08 pm(D-230)**: done **T-61a**(qa-tester 구현, pm 재실행 56 passed, D-107 선례). blocked 없음
- **2026-12-08 pm(D-229)**: done **T-72**(GPT, qa-tester PASS 반려 0, pm 55 passed). AC 2·3은 T-79. blocked 없음
- **2026-12-08 pm(D-226~D-228)**: done 0건 추가. T-61 착수 검수 정지 → todo 보류(반려 아님, 선행 T-61a 신설). T-64 → review, T-72 → review. blocked 없음
- **2026-12-08 pm(D-225)**: done **T-59**(GPT, qa-tester PASS 반려 0, pm 비DB 31 passed, 7688은 QA 근거). 알려진 실패 0. blocked 없음
- **2026-12-08 pm(D-222~D-224)**: done **T-53**(Claude, GPT 교차 QA — FAIL 1건은 T-64 캔버스 오탐이라 반려 0, pm 비DB 951 passed·실패 0), done **T-63**(GPT, qa-tester PASS 반려 0, pm FTC 38 passed). blocked 없음
- **2026-12-08 pm(D-221)**: done **T-57**(GPT, Claude 2차 QA PASS, 누적 반려 1회, pm 재실행 `npm test` 5 passed, Python 변경 0이라 비DB는 QA 1차 951 passed로 갈음). QA 경미 3건 이월(D-221 (4)). blocked 없음
- **2026-12-08 pm(D-218~D-220)**: T-53 doing → **review**(2일차 수집 끝, 보고 수치 = 파일, 호출 누계 21,869 ≤ 26,644). done 0건 추가. blocked 없음
- **2026-12-08 pm(D-217)**: T-57 QA 1차 **FAIL(반려 1회, B2만)** → doing, GPT 축소 재작업(문서·해시 기록만, 슬롯 비점유). blocked 없음
- **2026-12-07 밤 pm(D-211)**: done **T-55**(GPT, Claude 2차 QA PASS, 누적 반려 1회, pm 재실행 비DB 943 passed·11 skipped·실패 0, 7688·8010은 QA 실측). D-181 임시 ③ 종료. QA 경미 3건 이월(D-211 (2)). blocked 없음
- **2026-12-07 밤 pm(D-209·D-210)**: T-55 QA 1차 **FAIL(반려 1회)** → doing, GPT r3 축소 재작업(새 파일 2·헤더 설명 2·bool 검사·보고서 R10(d) 정정). blocked 없음. limit 상한 500·50·20,000 확정
- **2026-12-07 7일차 마감(D-206)**: 오늘 done 3건(T-62 D-190·T-60 D-195·T-70 D-201), T-53 1일차 완료(doing). QA 반려 0, blocked 0
- **2026-12-07 7일차 pm(D-201~D-203)**: done **T-70**(Claude opus, qa-tester QA 1차 PASS, 반려 0, pm 재실행 `tests/ingest` 339 passed). QA 경미 4건 D-202(스크립트 → T-71 캔버스 R, 나머지 기록만). blocked 없음
- **2026-12-07 7일차 pm(D-195~D-197)**: done **T-60**(GPT, Claude QA 1차 PASS, 반려 0, pm 재실행 276 passed + 7688 2 passed). D-181 ① 종료. QA 이슈 1(`test_edge_args`)은 T-55로 이관, 경미 2건 기록만. blocked 없음
- **2026-12-07 7일차 pm(D-190·D-191)**: done **T-62**(QA 1차 PASS, 반려 0, pm 재실행 78 passed). 경미 3건: config.py 공백 → 오케스트레이터 커밋 전 복원, 호출 수 분해 → 기록만(캐시 10 + 오류 2 = 12), httpx 로거 전역 → 허용·T-63 메모. Q7 (a) 유지 확정. blocked 없음

- **2026-12-06 6일차 pm(D-178~D-182)**: done **T-52**(QA 1차 PASS, 반려 0, pm 재실행 `tests/ingest` 262 passed). 11장 체크박스 미기입은 보고서 기록으로 대체(절차 이탈 경미, 반려 안 함). 신설 T-59·T-60(재정의)·T-61. blocked 없음
- **2026-12-06 6일차 pm(D-176)**: done **T-47**(QA 1차 PASS, 반려 0, 새 세션 데모 3 재현). C-2·C-3 충족, M1 조건 C-1~C-3 완료. QA 경미 2건은 T-54 캔버스로. blocked 없음
- **2026-12-06 6일차 pm(D-175)**: done **T-46**(Claude QA 1차 PASS, 반려 0, pm 재실행 비DB 39 passed·9 skipped). C-1 충족. QA 경미 2건(헤더 limit 상수 분리·조기 반환 키 집합)은 T-55 캔버스에 넣음. blocked 없음
- **2026-12-06 6일차 pm(D-173·D-174)**: 작업 행 done 변경 없음. M2 착수 조건 (3) 충족(조건부). blocked 없음
- **2026-12-06 6일차 pm(D-171)**: done **T-48**(QA 1차 PASS, 반려 0, pm 재실행 `tests/resolve` 198 passed). 알려진 한계: 해소 행 정밀도 판정력 약함(67행)·ALIAS/FUZZY 방법별 추정 불가 — 공식 지표(전체 정확도)와 무관. blocked 없음

- **2026-12-05 마감(D-153·D-154)**: done **T-41** — M1 조건부 Go 확정. 5일차 done 8건(T-37·T-32·T-33·T-45·T-38b·T-39·T-40·T-41), 5일차 QA FAIL 0, blocked 0
- **2026-12-05 5일차 pm(D-150~D-152)**: done **T-40**(평가서 조건부 Go, GPT 1라운드 동의). T-41 **조건부 Go 잠정**(조건 C-1 잘림 구별·C-2 README 실데이터 절·C-3 데이터 범위 문서·C-4 SC-03 새 표본·C-5 재적재 e2e 갱신·C-6 수집 매니페스트), 사용자 확인 후 확정. blocked 없음
- **2026-12-05 5일차 pm(D-148·D-149)**: done **T-39**(QA 1차 PASS 반려 0, GPT 데모 1~6 HTTP 200·e2e 6 passed, integrator DoD 증거표, pm 재실행 e2e 기본 6 skipped). blocked 없음
- **2026-12-05 5일차 pm(D-146·D-147)**: 사용자 7687 재기동(포트 127.0.0.1:7687) 뒤 pm 재실행 ② 골든 20/20·종료 0(`eval/reports/cq_2026-12-05.md`), 읽기 집계 Entity 57,445·Evidence 14,150·HOLDS_SHARES 98,912·Hub 58 → done **T-45**·**T-38b**. T-39 캔버스 확정(README 충돌 표식 발견 → T-39 integrator 몫). blocked 없음
- **2026-12-05 5일차 pm(D-142~D-145)**: done **T-37**(사용자 확인 20/20, verified_by 20/20)·**T-32**(v022 O 188·X 12)·**T-33**(QA PASS, 보정 후 200/200, D-143 교차 검증 인정 + pm 별칭 12/12 대조). review 유지 **T-45·T-38b**: pm 재실행 ② 골든 하네스가 7687 연결 거부(컨테이너 healthy, 호스트 포트 미게시)로 미실행 → 재기동 후 재판정. blocked 없음, QA FAIL 누적 2회 작업 없음(T-38b 1회)
- **2026-12-03 마감 후 추가(D-130~D-133)**: PRD v0.1.5(D-130, planner, 작업 행 없음). T-38 → T-38a/T-38b 분할(D-131). done **T-38a**(QA 1차 PASS, 반려 0, pm 재실행 747 passed): SC-05 PASS(노출 p95 1,785·경로 p95 1,493 ms), SC-06 PASS(전 그래프·반환 엣지 9,882 근거 이슈 0). SC-05 여유 처리 D-133. blocked 없음
- **2026-12-03 마감(D-126~D-129)**: done **T-36**(Claude QA 1차 PASS, 반려 0, pm 재실행 747 passed). 3일차 done 14건, QA FAIL 0, blocked 0. 사용자 결정 D-127(CQ-05_2 (a))·D-128(T-37 직접·4일차 첫 작업, 푸시 보류). 일일 보고 `docs/reports/daily/2026-12-03.md`
- **2026-12-03(D-123~D-125)**: done **T-44**(QA 1차 PASS, valid_to 98,912 전수 재계산 불일치 0, 허브 58)·**T-34b**(pm 재실행 747 passed). 비밀값 검사 테스트 보정 기록(D-125, 문서는 짧은 SHA). T-36 review(GPT 재추출 대기). 반려 0, blocked 없음
- **2026-12-03(D-119~D-121)**: done **T-42**(GPT QA PASS, 7688 72 passed)·**T-43**(GPT QA PASS, relation_id 98,912 유지). T-36 review(QA 보류: T-44 뒤). T-44 착수 가능. 반려 0, blocked 없음
- **2026-12-03(D-118)**: done **T-17d**(문서만, pm diff·grep, 반려 0). T-42·T-43 review(GPT QA 대기). blocked 없음
- **2026-12-03(D-110~D-116)**: done **T-35**(pm validate 48/48·CQ 26/26, 714 passed, 반려 0)·**T-17c**(diff·grep, 반려 0). 사후 기록 T-34a done(D-110, 11장 첫 누락)·T-36 CQ-09 as_of 예외(D-111). T-36 질문 2 답(D-112). 신설 **T-42·T-43·T-44·T-17d**(캔버스 확정). 허브 기준 B(D-116). blocked 없음
- **2026-12-03(T-34a)**: done **T-34a**(QA = pm diff + 재실행 714 passed, D-107). 절차 위반 1: 캔버스 11장 미기입(D-101 첫 누락) → pm 사후 기록, 판정 영향 없음. 캔버스 확정 T-35·T-36·T-17c. blocked 없음
- **2026-12-03(D-106·D-107)**: done **T-34**(QA 1차 PASS, 반려 0). SC-02 분모 (b) 사용자 확정. 신설 **T-34a**(낡은 허브 테스트)·**T-17c**(PRD SC-02 문구). blocked 없음
- **2026-12-03(D-104)**: done **T-24a**(T-25 재확인 PASS, 반려 0)·**T-28**·**T-29**(T-29 2차 PASS, 반려 누적 1회). F-22·F-32 완료. blocked 없음
- **2026-12-03(D-103)**: done **T-31b**(2차 QA PASS, 반려 누적 1회). T-34 캔버스 확정(착수 가능). blocked 없음
- **2026-12-02 밤 최종(D-89·D-90·D-99)**: done T-30a·T-09a·T-21a·T-23·T-31a. T-28 review → doing. T-31b review. blocked 없음
- **2026-12-02 밤(D-88)**: done **T-14b·T-18b·T-20·T-20a·T-21·T-22·T-24·T-25·T-26·T-27·T-30·T-31**. T-09a review → **doing**(QA FAIL). T-28 review 유지. 신설 T-21a·T-24a·T-30a·T-31a·T-31b. blocked 없음
- **2026-12-02 오후 점검 2(D-85)**: done **T-13·T-18·T-18a·T-19**(F-03), **T-17b**(planner). review 유지 T-20a(QA T-31). 신설 **T-18b**(F-03 리포트 보완, T-30 비차단). T-30 착수 가능. blocked 없음. 반려 2회 이상 작업 없음
- **2026-12-02 오후 추가(D-83)**: done **T-14·T-15**(T-15 2차 재검증 PASS, pm 재실행 tests/query 118 passed). T-14b 착수 가능(경로 (a)), T-21 착수 조건 충족
- **2026-12-02 오후(D-81)**: done **T-17**. review 유지 T-14(T-15 재검증 대기)·T-18(T-18a 후 T-19)·T-20(T-31). T-15 상태 표기 `qa-FAIL` → `doing`(1장 상태 값으로 정리). 신설 T-18a·T-20a·T-14b·T-17b. T-09a 범위 보강(v0.1.1 DDL·중복 거부·source_row_count + integrator infra 기대값). T-19 의존 += T-18a, T-30 의존 += T-20a. blocked 없음
- 2026-12-02 오전(D-65): done T-07b·T-09·T-10·T-16
- 2026-12-01 밤(D-63): done T-06·T-07a·T-11·T-12

## 3. 리스크 (상위 순)

| # | 리스크 | 영향 | 대응 |
|---|---|---|---|
| R1 | **엔터티 해소 정확도(SC-03 95%)** | M1 DoD 핵심 | **D-88 갱신**: 실데이터 해소 완료(0.2.2, 피출자 34.63%, ambiguous 830 등 알려진 한계 `docs/qa/T-31.md`). 시트 200건(DIRECTORY 49·MASTER 18·미해소 133) 사용자 검수 T-32 대기 → T-33. 이전 메모:  T-20a 표본(T-16) 피출자 해소율 이름표 포함 43.65% / master만 8.56%. DIRECTORY 출처 오매칭 정확도는 미측정 → T-30 시트(층화, 표본 시험 DIRECTORY 69/200)에서 출처별 집계, T-32 검수. 출처별 정확도는 표본이 작아(약 70건) 신뢰구간이 넓음 — SC-03 판정은 전체 200건 기준 |
| R2 | ~~U-06·U-01/U-02 결과가 공통 계약 변경~~ | — | **해소**(T-17 done): relation_id·make_person_id·make_unresolved_id 공식 불변, F-00 재작업 없음 |
| R2a | LARGEST fallback 정확도(첫 행 = 최대 지분 조건만 확인) | CQ-02 일부 보고서 | T-18a 리포트 `largest_inferred_reports`로 추적, T-36 골든에서 CQ-02 표본 확인(architect 권고) |
| R3 | Cypher CQ 실데이터 성능(SC-05) — **여유 작음**(M2 DoD "M1 DoD 회귀 없음") | M2 재적재 뒤 SC-05 재현 실패, UI 고차수 대기 | T-55 QA A/B(D-208 (3), 3회 중앙값): EA 1,561.0·PA 1,398.2 ms, HEAD EH 2,006.6·PH 1,902.6 ms, 회차별 p95 1.3~2.6초. 단건 최대 10.7s(경로 `00126380>00149655`)·7.2s(노출 `00126256`), HEAD·T-55 공통. **D-210 (2)**: 트리거 = T-81 재적재 뒤 기본 인자 SC-05(3회 중앙값) 노출 또는 경로 p95 > 2,000 ms → pm 질의 최적화 작업 생성. 고차수 대기 표시는 T-58 캔버스 요구로. 이전: T-38a 1,785 ms·D-133 알려진 한계 |
| R3a | 관계 인덱스 계획(D-56) | T-34 적재 시간 | D-71로 유니크 제약 채택 → T-09a 구현 필요(T-34 전) |
| R4 | DART 일일 한도 | 수집 지연 | 오늘 11,941 사용. T-18a는 캐시 재생성(호출 0) 조건 — 호출이 생기면 중단·보고 |
| R5 | `.env` 접근(보안) | 키 유출 | deny 규칙 21개(69add3d). **D-82**: `-m`이 addopts를 덮어써 live 테스트가 실행될 수 있음(이번엔 캐시 적중, 사용량 불변, 키 미출력) → 명령 `-m "not neo4j and not live"` 고정 |
| R6 | 같은 파일 동시 편집(세션·에이전트 병렬) | 산출물 손상 | 오전 T-20 중복 실행 사례. T-14b를 T-15 재검증과 분리(D-81). T-18a(ownership.py)·T-20a(resolve/)·T-17b(02_features)는 소유 파일이 겹치지 않음 |
| R7 | 사람 작업량 — T-32 3~4시간 + T-37 1~2시간(추정) | 임계 경로 | 준비 시점 사전 공지 |
| R8 | Neo4j 테스트 인스턴스 순차 사용 | 거짓 FAIL·대기 | 순서: T-15 → T-14b(짧음) / T-21 / T-09a(+infra) — 동시 실행 금지(D-57 잠금) |
| R9a | G1 `_listed_variant` 명세 밖 우선순위 예외 | 6행·9관계, SC-03 시트 0행 | T-31a(architect) → T-31b. T-34 전 |
| R9b | T-09a 반려 누적(1회) | T-34·T-29 지연 | GPT 수정 중. 2회째 FAIL이면 integrator(Claude)로 재배정 검토 |
| R9 | 미커밋 변경 누적(점검 2 기준 수정 20 + 신규 12, 79c7776 이후 — T-14b·T-21 진행분 포함) | 작업 손실·추적 불가 | C1~C6 커밋 완료(a127b34~79c7776). 남은 것 C9→C10→C11→C7(6장). T-14b·T-21 파일 제외 |
| R10 | T-18b 재생성이 T-30 입력 jsonl을 덮어쓸 위험 | T-30 결과 오염 | T-18b는 임시 경로 재생성 → md5 동일 확인 → report만 교체(D-85) |
| R11 | ~~T-34 관계 5건 거부~~ **해소(D-123: 98,912·rejected 0)**(지분율 0~100 밖, DART 원문 오기) | 98,907/98,912, SC 영향 0(끝점 UNR) | D-109 (나) 채택 → T-43(F-03 None) → T-44 재적재로 98,912. 그 전까지 D-105 한계 유지 |
| R12 | ~~SC-02 FY2025 캔버스 정의 85.54% < 98%~~ | — | **해소(D-106)**: 분모 (b) 실제 투자 이름 행 제출 회사 → FY2025 2,318/2,318 = 100%. PRD 문구 수정 T-17c(planner) |
| R15 | ~~비Neo4j 회귀에 알려진 실패 1~~ | — | **해소(T-34a done)**: 714 passed, 실패 0 |
| R16 | 캔버스 11장(착수 전 검수) 미기입 — D-101 첫 누락(T-34a programmer) | 착수 시점 입력·git 상태 증거 부재, 동시 편집 충돌 탐지 실패 가능 | 이번은 pm 사후 기록. 다음 호출부터 오케스트레이터가 호출 지시에 "11장 기입 후 착수, 미기입 시 review 접수 안 함"을 명시. 2회째 누락이면 pm이 해당 작업 review를 반려 |
| R13 | **해소(D-123: 평행 쌍 0·valid_to < disclosed_at 0)** ~~U-04 정정 동반 평행 관계 32쌍(FY2022 3사) + valid_to < disclosed_at 48건(SHACL v0.1.3 위반) | 과거 as_of 중복 엣지, F-10 내보내기 실패 | D-109 규칙 확정 → T-42 → T-44(평행 쌍 0·위반 0 확인). 기본 as_of CQ 결과는 불변 |
| R17 | 7687 쓰기(T-44)와 T-36 GPT 읽기·T-33 재적재 순서 | 읽는 중 데이터 변경, 골든 재작업 2회 | D-115: T-44는 T-36 읽기 종료 뒤, T-37은 T-44 뒤 골든으로만. T-33이 relation_id를 바꾸면 reset 재적재 1회 더(불가피) |
| R18 | 허브 기준 B(D-116)로 CQ-03/04/05 결과 변화 | T-36 골든 갱신 | T-44에서 정확히 6개일 때만 자동 반영, 다르면 pm 확정. T-36 갱신(9장 2항)에 포함 |
| R19 | 매핑 v0.2.0 DDL(제약 9·인덱스 16)과 코드·테스트 불일치 — `tests/infra` 매핑 DDL 테스트 1건 실패(Neo4j 마커), `schema.py` 제약 7 | 다른 작업 Neo4j 테스트 판정 혼선, T-54 재적재 2회 위험 | D-174 ①: 알려진 실패로 분류(판정 제외), **T-59**(GPT, 7688, D-179)를 T-54 전에 끝냄 |
| R21 | 계약 문서(02_features 0.4) 변경이 구현 작업 없이 커밋 → 비DB 고정 명령 5 failed(D-181) | 다른 작업 QA 판정 혼선, 기준선 불명 | 알려진 실패 5건 분리 규칙(D-181), T-60 7일차 첫 작업. 재발 방지: 0.4 변경 커밋 날 pm이 F-00 행 생성, 기획 문서 커밋 뒤에도 비DB 고정 명령 1회 |
| R22 | GPT 동시 작업 2개가 같은 작업 트리를 공유 | 한 작업의 미완성 변경이 다른 작업 테스트를 깨뜨림 | D-179 (3)·D-181: 모델·픽스처 변경(T-60) review 전에는 다른 Python 작업 시작 안 함, `web/`(T-57)만 병렬 |
| R20 | `MEMBER_OF_GROUP` 적재 시 경로·노출 질의 허브화(`_REL_UNION` 기본값이 모든 유형) | CQ-03~05·SC-05 결과·성능 악화 | D-174 ④: T-55 캔버스에 기본 유형 제외 포함, 첫 MEMBER_OF_GROUP 7687 적재 전 완료 |
| R14 | `scripts/neo4j.py`가 scripts/ 안 스크립트의 `import neo4j`를 가림 | T-36·T-39 스크립트 오동작 | M1 이름 유지, sys.path 우회 또는 scripts/ 밖 배치(D-105 7항), M2 이름 변경 후보 |

## 4. 사용자 확인 필요

- **(2026-12-10 마감 D-275)** — 1건 + 정보:
  1. **11일차 GPT 전담의 범위**: 지시 "11일차까지 진행되는 모든 일을 GPT로"를 CLAUDE.md 규칙 안에서 "GPT가 구현·답변·review 요청까지, done 판정·커밋·GPT 작업 QA는 12일차 Claude"로 적용했다. 그래서 11일차에는 done·커밋이 0이고 GPT 결과는 미커밋으로 쌓인다. GPT에게 QA·커밋까지 맡기려면 규칙 변경(CLAUDE.md·D-178)이 필요하다 — 지금 방식이면 답 불필요, 바꾸려면 알려 달라.
  2. (정보) 푸시: origin보다 7커밋 앞 + 오늘 마감 커밋 2개 예정. 푸시 시점은 사용자 결정.
  3. (정보) 골든 2건 18/20은 데이터 변화(정당)로 판정, T-88로 `as_of`만 옮겨 사용자 재확인 없이 20/20 회복 예정. FY2023 새 케이스는 T-82(사용자 확인 포함) 후보 — 지금 추가 작업량 없음.

- **(2026-12-10 D-268~D-270)** — 새로 물을 것 없음. (정보) T-54는 D-264 승인 범위 안이라 재승인 없이 T-66 커밋 직후 시작 — 오케스트레이터가 시작 시각만 사용자에게 알린다(약 1~1.5시간 8010 데모 불가). SC-03은 충족으로 기록했고 대리 입력 한계는 D-269에 남겨 M2 평가 때 본다(D-261대로 재확인 없음).

- **(2026-12-10 D-264)** — **종결 3건**: ① D-258 `product` → (a) 추가(planner v0.2.14, 후속 T-84·T-85 D-265) ② T-54 7687 쓰기 → 진행 승인(착수 = T-50 done, 시작 시각만 알림, 범위·자원이 바뀌면 재확인) ③ 푸시 → 완료(f362122..fe67829). **새로 물을 것 없음**(U-12·U-13은 pm 판정 D-265, T-75 칸 1개 증가는 (a) 선택에 포함 — T-74 단계 B 시범 추정에서 12시간 넘으면 그때 보고).

- **(2026-12-09 밤 pm D-259)** — **종결(D-261)**. T-50 착수 조건 충족:
  1. ~~90행(EXACT, 강동스텐) 의도~~ → **종결**: 사용자가 X→O로 직접 고침(22:53~22:56 저장, 오케스트레이터 필터 대상 아님 — D-259 정정). 확인 불필요.
  2. ~~(c) UNRESOLVED 빈칸 81행 일괄 O~~ → **종결(D-261 [확정-사용자])**: "다 내가 확인했어. 근데 바꾸기 번거로우니까 일괄 처리해줘." 사용자가 개별 확인했고 입력만 대리했다. 재확인은 하지 않고 시트도 바뀌지 않았다. T-50 보고서에는 "사용자 진술 기반, 별도 재확인 없음"과 민감도 표를 유지한다. (원래 문구:) 80행이 국내형 이름인데 근거가 "남은 것은 다 DART에 없다" 한 문장. 사용자가 개별 조회한 UNRESOLVED 20행은 8행이 X였다. 점추정 192/200은 경계(190)보다 2행 여유뿐 → 대리 O 3행이 X면 95% 미달. 선택: (가) 그대로, T-50 보고서에 한계·민감도 기록 (나) 국내형 80행 조회 도구로 재확인(추정 40~80분) (다) 무작위 20행만 재확인해 오류율 추정(약 15~20분). pm은 결정하지 않음.

- **(2026-12-09 pm D-258)** — 선택 1건(비용 0, 범위·검수 작업량 소폭):
  1. **SUPPLIES_TO `product`(품목) 공급 여부**: F-15 출력 스키마(`docs/02_features.md`)에 `product`가 빠져 있어 실호출 결과의 품목이 항상 빈다(CR-13·F-16은 "`product` 원문" 요구, M2 AC는 값 존재를 측정하지 않음). (a) **추가(pm 권고)** — planner가 F-15 스키마에 선택 필드 1개, 소규모 후속 작업(T-76 도구 스키마·프롬프트, Anthropic 0), T-73 정답 형식 선택 키, T-75 검수 때 SUPPLIES_TO 행에 품목 칸 1개가 늘어남. 시한: T-74 초안 전(늦어도 T-79 전). (b) **M3로 미룸** — M2 품목 공란을 알려진 한계로 기록, 추가 작업 0. 답은 "(a)" 또는 "(b)"면 된다.

- **(2026-12-09 pm D-255·D-256)** — **종결**: 사용자가 승인해 커밋 72c662a로 반영했다(programmer·integrator 정의, qa-verdict·done-verdict 첫 항목).
  1. **재발 방지 정의 보강(D-255 (2) ②③)**: `.claude/agents/programmer.md` 착수 전 검수·보고 절, `.claude/skills/qa-verdict`·`done-verdict` 체크리스트 첫 항목에 "캔버스 11장 파일 기입" 추가 — 반영 여부. 호출 프롬프트 고정 문구(①)는 승인 없이 오케스트레이터가 적용.
  2. (정보) D-256 planner 4건은 결정 문구 반영·AC 의미 불변(F-09 검사 3→4개는 D-248에서 확정된 시험 추가)으로 판단해 올리지 않음.

- **(2026-12-09 pm 묶음 C, D-245~D-249)** — 새 승인 요청 없음:
  1. ~~T-71 DART 2,200회~~ → **확정(D-245)**. 실행 중 상한 초과가 예상되면(캔버스 7장 멈춤 1) 그때만 다시 묻는다.
  2. ~~에이전트 모델 기본값~~ → **확정(D-246)**: Sonnet/Opus, doc-writer만 haiku → sonnet.
  3. (예고) **T-80 실행 전 사전 비용 승인**: T-79 실측 뒤 pm이 금액(Haiku Batch 중앙 약 $8, 2배 약 $15)·잔액·Batch 목록 조회(과금 없음) 포함으로 올린다. T-79 실호출(약 $3) 승인 요청이 먼저다.
  4. (정보) 남은 사용자 일: T-49 검수(T-50 선행), T-54 7687 쓰기 전 확인(D-235), 푸시 시점.

- **(2026-12-08 밤 D-239·D-240) 새 승인 요청 1건 + 정보**:
  1. **T-71 DART 최대 2,200회 승인 요청(D-240)**: M2 추출 유니버스 455사 × FY2023~2025 사업보고서 원문 수집. 기본 1,809회(목록 455 + 원문 1,354) + 문서 수 오차·재시도·정정본 여유 → 상한 2,200회(D-161 범위 1,600~2,400 안). 시점 2026-12-09 이후 T-71 캔버스 확정 뒤 1회(1~2시간, 중단 시 같은 상한 안에서 재개), 그날 다른 DART 작업 합계 ≤ 18,000. 승인하면 "T-71 DART 2,200회 승인"만 알려 주면 된다.
  2. (정보) D-237 반영: Sonnet 비교 실행은 기본에서 빠졌다(Haiku가 SC-07·08을 넘으면 비교해도 Haiku 선택). 미달이면 그때 선택지(Sonnet 정답셋 약 $11 → 유니버스 Sonnet Batch 약 $155 / 프롬프트 추가 / 범위 축소)를 올린다. 사실: Haiku 계획 중앙 약 $11·2배 약 $21, 잔액 $20.
  3. ~~(D-233 예고 1) T-65 비용 확인~~ → 해소(D-237, Haiku 선택). ~~(예고 3) 소재 보충 8사~~ → 정의 유지로 실행·done(D-239).

- **(2026-12-08 저녁 D-233·D-235) 예고 — 지금 결정할 것 없음**:
  1. **T-65 결과 보고 때(review)**: 유니버스 비용 재추정이 D-161 배정액 $150을 근소하게 넘을 수 있다(pm 사전 계산 Sonnet 5.5 Batch 1회 약 $139~$155, 개발·평가 $70을 더해도 $300 안, 잔액 $20). 넘으면 그때 사실(추정값·Haiku 대안 약 $7~$8)을 T-71 DART 승인 요청(사전 계산 약 1,809회)과 함께 올린다. 사 수 사전 계산 455사(300~500 안).
  2. **T-54 7687 재적재 시작 전**: MERGE 적재(삭제 없음), 점유 약 1~1.5시간, 그동안 8010 데모 불가 — T-50 done 뒤 시작 시각을 정해 확인을 받는다(D-163 (3)).
  3. (정보) 2차전지·소재 정의에 KSIC `282` 외 소재 보충 8사(에코프로·코스모신소재·천보·후성·엔켐·대주전자재료·롯데에너지머티리얼즈·솔루스첨단소재)를 넣었다(KSIC만으로는 천보·에코프로가 빠짐). 다르게 원하면 T-65 실행 전에 알려 주면 된다.

- **(2026-12-07 마감) 남은 사용자 확인 2건**:
  1. ~~7일차 커밋 13개 푸시 여부~~ → 푸시 완료(사용자 지시 2026-12-07). (origin/main 대비 ahead, ad5f2d9~ed37794 + 마감 커밋). 6일차는 사용자 지시로 푸시했다.
  2. ~~Anthropic 실호출 전 예상 비용 사전 승인 규칙(D-189 (3)①) 유지 여부~~ → **유지 확정(D-207)**.  — 7일차에 물었으나 답이 없어 **유지 상태로 인계**. 첫 실호출 작업은 T-79(약 $70 안)이라 그 전까지만 답하면 된다.
- (정보) 12-08 사용자 일: **T-49 SC-03 새 표본 200행 검수**(D-185, 3~4시간, 시트 `eval/sc03/sc03_sheet_20261206_m2.csv`).

- ~~**(2026-12-07 D-194) 새 승인 요청 — T-70 DART 최대 60회**~~ → **해소(D-198, 사용자 2026-12-07 승인, 오늘 실행 가능)**. 원문: F-05 파서 표본 사업보고서 10건(연도 4개 이상·유가/코스닥/코넥스·건설/2차전지/집단·금융업·정정본 포함). 산정 = 기본 20(목록 10 + 원문 10) + 교체 여유 20 + 재시도·오류 여유 20, **예상 실사용 20~30회**. 12-08 실행이면 T-53 2일차(최대 10,552) 뒤 → 그날 합계 ≤ 10,612(일 상한 18,000 안). 승인하면 "T-70 DART 60회 승인"만 알려 주면 된다. 승인 전에는 코드·오프라인 테스트만 한다. 근거 `docs/specs/T-70.md` 8장.
- ~~**(2026-12-07 D-192) 질문 1건**~~ → **해소(D-199, 사용자 2026-12-07: 자동 충전 꺼짐, 켜지 않음 — $20이 실제 상한)**. 원문: Anthropic Console 자동 충전(auto-reload)을 켜지 않은 상태로 본다. 켜 두었다면 알려 달라 — 그 경우 충전액 상한이 실제 지출 상한이 아니게 되어 D-189 규칙만 남는다.
- **(2026-12-07 D-187·D-189) 새 항목**:
  1. ~~**Anthropic Console 월 지출 한도 $300 설정 여부**~~ → **해소(D-192, 사용자 2026-12-07: 설정 안 함)**. 비용 통제는 D-189 실행 규칙 + 충전액 상한($20, 추가 충전은 사용자 판단 — D-200).
  2. **(정보) Anthropic 비용 실행 규칙**: 실호출 작업(T-79 약 $70 안, T-80 약 $150 추정)은 실행 전 pm이 예상 비용을 보고하고 승인을 받는다. 실행별 상한 = min(승인액, 알려 준 잔액). 현재 잔액 $20. 크레딧이 소진되면 "소진됐다"고만 알리고 충전을 요청·재촉하지 않는다(D-200). 실행 전 예상 비용 보고·승인은 유지 — 그 보고에 예상 비용과 잔액을 사실로 적는다.
  3. **(예고 → D-194로 요청함, 위 항목) DART 소량 승인**: T-70(F-05 파서 표본 10건, 약 20~60회) — 캔버스 작성 때 정확한 상한과 함께 요청. T-71(유니버스 원문 1,600~2,400회)은 T-65 유니버스 확정 뒤.
  4. **(예고) T-75 정답셋 50문서 검수 6~12시간** — T-74 초안 뒤(추정 12-12~12-15 이후) 2~3회 분할 제안. D-161 (4) 9~16시간 안.
  5. ~~**(조건부) Q7 (b) 전환**~~ → 해당 없음(D-191: 인증 성공·`jurirno` 100%, (a) 유지 확정).
- ~~(D-185) T-49 검수일 12-08 재확인~~ → 사용자 확인 완료(2026-12-07, 오케스트레이터 전달).
- ~~(D-163) 키 2건 입력~~ → 완료(D-187).

- ~~옛 시트 보존 방법~~ — **해소(2026-12-06, 사용자 ① 보존 커밋 f695a15)**: 사용자 M1 SC-03 검수 결과(verdict 200행·correct_entity_id 10행). 파일은 계속 사용자 소유, 읽기만.
- ~~**(2026-12-06 D-182) FY2025 E 회사 보충 수집 여부**~~ → **해소(D-183, 권장 ②)**: T-53 2일차에 FY2025 E 1,253사 보충(최대 2,506회, 그날 최대 10,552), 합계 상한 26,644. 원문: T-52 분류: 열린 FY2022 관계 7,534개 중 7,360개(97.7%, 351사)가 FY2025 수집 대상 밖(현재 corp_cls E) 회사라서 열린 채 보임, 처리 결함 0. 선택: ① 보충 안 함(문서화 유지, 같은 문제가 FY2024 관계로 옮겨 남음) ② **FY2025 E 1,253사 보충, DART 최대 2,506회를 T-53 2일차에 추가(그날 최대 10,552회, 승인 합계 24,138 → 26,644)** ③ T-53 결과 뒤 결정. **pm 권장 ②**(재적재 1회, 4,023사 모두 같은 최신 연도). 사용자 작업량 변화 없음. T-53 1일차는 결정과 무관하게 진행 가능
- ~~**(2026-12-06 06_m2_schema_report 6장) 외화 환산·CQ-17 한도 합산·w3id.org 3건**~~ → **해소(D-173, 모두 권장안)**. 새로 올릴 항목 없음
- ~~**(2026-12-06 D-166) M2 1차 분해 — 사용자가 정할 것 2건**~~ → **해소(D-168, 모두 권장안)**: T-53은 T-52 done 다음 날부터 2일 분할(합계 상한 24,138·일 18,000, 초과 예상 시 재확인), T-49는 12-08~12-09 중 하루, 확장 대상 4,023사, FY2025 E 보충 보류(T-52 리포트 뒤 재결정 — 하기로 하면 +2,506회라 별도 승인). 원문:
  1. **F-03 확장 DART 호출(T-53)**: FY2021·FY2023·FY2024 × 2 API, 약 1.7만~2.4만 회 → 하루 한도 19,000을 넘을 수 있어 **2일 분할**(1일차 FY2024+FY2023 최대 16,092회, 2일차 FY2021 최대 8,046회 + F-04 재무 소량, 하루 상한 18,000). 실행 날짜·분할안 승인. 실행은 T-52(매니페스트) done 뒤라 빨라도 12-08 이후.
  2. **C-4 SC-03 새 표본 검수(T-49) 일정**: 약 3~4시간, M2 첫 주. pm 제안 **12-08(화)~12-09(수) 중 하루**(시트 T-48은 12-07까지 준비 목표, 키 발급일 12-07과 분리).
- **(2026-12-06 D-163) 키 일정**: Anthropic·공정위 키 **12-07 발급 예정**(사용자). `.env` 직접 입력 후 "입력 완료"만 알림. 그 전에는 키 없는 작업만 진행.

- **(2026-12-06 D-161) 사용자 할 일 3건 — M2 준비**(결정은 끝남, 아래는 실행만):
  1. **Anthropic API 키**(Q3·Q4): Anthropic Console에서 키 발급 → 크레딧 구매(최소 $5, 무료 등급 없음) → `.env`의 `ANTHROPIC_API_KEY`에 직접 입력 → Console 월 지출 한도를 **$300**(Q4 상한)으로 설정. 에이전트에는 "입력 완료"만 알림. 현재 미설정(T-39 키 대조). F-15 추출 착수 전 필요.
  2. **공정위 키**(Q7): data.go.kr 로그인 → **15091886·15091894·15091910** 활용신청(선택 15093659) → 마이페이지 일반 인증키 → `.env`에 새 변수로 직접 입력(제안 이름 `DATA_GO_KR_API_KEY`, F-07 캔버스에서 확정) → "입력 완료"만 알림. 승인에 며칠 걸리면 그 사실만 알림(architect 스키마는 병행). 발급 불가면 Q7 (b)로 전환(D-161 (3)).
  3. **Q9 시간 확보**: M2 동안 **9~16시간** — C-4 SC-03 새 표본 200건 3~4시간(M2 첫 주) + 추출 정답셋 50문서 전수 검수 6~12시간(M2 중반, F-15 프롬프트 1차 뒤). 일정은 pm이 M2 작업 분해 때 제안.
- ~~**(2026-12-06 05_m2_prep_report 5장) Q3·Q4·Q7·Q9·P-1 결정 5건**~~ → 해소(D-161, 모두 권장안).

- ~~**(2026-12-05 D-152) M1 판정 확정용 6건**~~ → 해소(D-153, 모두 권장안): (a) C-1 시점·범위(권장: M2 착수 전 최소안, 정확 건수는 planner 검토) (b) FY2025 근거 없는 352사·7,370개 FY2022 관계 '현재' 정책(권장: 유지+문서화, M2 매니페스트 뒤 결정) (c) 0주·'-' 기본 필터(권장: API 현행, UI 기본 숨김) (d) SC-03 새 표본 검수 일정(권장: M2 첫 주, 3~4시간) (e) SC-03 '조건부 충족' 수용(권장: 수용 → 조건부 Go 확정) (f) M2 선행 PRD Q3·Q4·Q7·Q9(권장: 6일차 planner와 정리). 상세 선택지·영향은 decisions D-152
- ~~**(2026-12-05 D-145) 실데이터 Neo4j 재기동 필요**~~ → 해소(사용자 재기동, D-146): `kgraph-neo4j`가 healthy이나 7687·7474 호스트 포트가 게시되지 않아 접속 불가. 볼륨을 유지한 재기동(`docker restart kgraph-neo4j` 또는 `scripts/neo4j.py down data` → `up data`, **reset-data 금지**)을 사용자 또는 오케스트레이터가 실행. 그 뒤 pm 재실행 ② → T-45·T-38b done → T-39 캔버스.
- (2026-12-03 D-133, **정보 — 지금 결정할 것 없음**) SC-05는 PASS지만 여유가 작다(노출 p95 1,785 ms / 한도 2,000). 삼성전자 같은 고차수 기업을 넣으면 3홉 노출 3~4초, 4홉 경로 최대 약 9초(삼성전자–삼성물산)가 걸린다 — M1 알려진 한계로 기록. T-38b 때 재측정해 p95가 2초를 넘으면 질의 개선 작업과 M1 일정 연기를 그때 사용자 확인에 올린다.
- (2026-12-03 D-134·D-135) **T-37 판단 4건 해소**(사용자): 동명 법인 = 상장사 쪽 맞음, 별칭 2건 = 같은 회사(CQ-08_2 "케이바이아이"는 "케이비아이" 오타로 기록 — 다르게 뜻했다면 정정 요청), 20261201000350 근거 포함, CQ-01_1 근거는 기재정정본(기대값 유지). 골든 yaml 변경 0. **남은 사용자 일**: 골든 20개 뷰어 확인 + 각 `verified_by`·확인 목록 "사용자 확인" 칸 기입.
- **(2026-12-03 마감) 남은 사용자 확인**: (1) **T-37** 4일차 첫 작업(D-128) — ~~판단 4건: 동명 법인 선택(CQ-03_1·CQ-05_2), 별칭 동일 회사 여부(CQ-08_1·CQ-08_2), 시점 경계(CQ-03_1·CQ-05_2), 정정 여부(CQ-01_1)~~ → D-134로 해소, 뷰어 확인·`verified_by` 기입만 남음. (2) **T-32 진행 상황** 보고(미보고). (3) **원격 푸시** 시점(보류 중, origin 대비 ahead 30 + 마감 커밋). (4) T-33 결과로 relation_id가 바뀌면 reset 재적재 1회(D-115, 사용자 작업량 변화 없음 — 알림만).
- ~~**(2026-12-03, T-37 사전 대조) 정책 질문 — "0주·`-` 행" 관계를 노출 경로로 볼지**: CQ-05_2의 앱토크롬 DOWNSTREAM 근거 원문 2행이 "0주·0.00%"(앱토크롬 최대주주현황, 계열회사)와 "-"(바이오로직스 타법인출자현황, 수량·지분율·장부가 없음)뿐이다. 인정하면 CQ-05_2 기대 2행 유지, 인정하지 않으면 1행이 되고 이는 골든이 아니라 데이터 정책(F-03/F-09에서 0주·수량 없는 행을 관계로 만들지) 문제라 planner·architect 후속이 생긴다. 근거 `docs/reports/t37_precheck.md` 2장 B·B' 행. 나머지 사용자 판단 4건(CQ-03_1 동명 tiebreak, CQ-08_1·08_2 별칭 동일 회사 여부, as_of 같은 날 접수)은 T-37 확인 때 함께.~~ → **해소(D-127, 사용자 (a))**: 공시 기재 출자 관계는 노출 경로에 포함, 0주와 "-"는 구분 보존하되 양수 지분 근거로 해석하지 않음, CQ-05_2 2행 유지.
- (2026-12-03 D-122) 허브 기준 B 9개 채택은 pm 소관(D-105·D-116)이라 올리지 않음. 참고: 허브 58이 되면 CQ-05 결과 행 수가 줄고 CQ-04_2(허브 의존 0행)는 T-36 재추출 뒤 다시 봐야 함.
- (2026-12-03 D-110~D-116) 새로 올릴 항목 없음. T-35 U-04 (c) 정정 판별은 DART 호출 불필요(D-109 (5)), 허브 기준 B는 pm 소관(D-116). M2 이후 Evidence 보고서명이 필요해지면 DART 617~3,062회 — 그때 사용자 확인.
- ~~**T-37 확인 주체**(사용자 직접 vs 범위 변경) 여전히 미정~~ → **해소(D-128)**: 사용자 직접, 4일차 첫 작업.
- ~~**SC-02 분모 정의**~~ → **해소(D-106, 2026-12-03 사용자 확정 (b))**. 이전 내용: T-34 실측 — FY2025(판정) 캔버스 정의(리포트 `corps_with_investment_rows`, `-`·합계 행만 낸 회사 포함) **85.54%(2,318/2,710)**, 실제 투자 행 제출 회사 기준 **100%(2,318/2,318)**. FY2022 83.24%(2,274/2,732) / 실출자 기준 2,274/2,275(누락 1 = 네오이뮨텍 자기 해소, R-3). 분모를 실출자 기준으로 바꾸면 F-03 지표(R-2) 수정 여부도 함께 정해야 함. 근거 `docs/reports/t34_report.md` 7절. (T-34 done D-107)
- **T-32 SC-03 검수(3일차, 3~4시간 추정)**: 시트 `eval/sc03/sc03_sheet_20261202_v022.csv` 준비됨(D-89). 단 T-31b QA에서 0.2.3 기준 시트 행 불변이 확인돼야 결과를 그대로 쓴다(D-99).
- **3일차 첫 일**: 운영 규칙 변경안(우아한형제들 방식 3개, `docs/reports/daily/2026-12-02_plan.md` 3b절) 초안 승인.

## 5. 다음 액션 (우선순위 순)

**D-280 이후** — T-69 완료, 10일 21:58:39 KST에 7688 반납. T-74는 시범 범위 판정 전까지 확대 보류.

**D-278 이후** — T-68 캔버스 확인과 T-74 시범 판단.

**D-277 이후** — T-67 독립 QA 판정.

**D-276 이후** — T-78 독립 QA → T-67 독립 QA(7688 순차). T-87 QA와 완료 판정은 끝났다.

**2026-12-10 10일차 마감(D-272~D-275) — 최신**
0. **오케스트레이터(10일차 안)**: `commit-keycheck`로 커밋 2개 — ① T-86 묶음 ② T-54 묶음 + pm 문서. T-74 GPT 파일·`2026-12-09_gpt_request_plan.md`는 넣지 않는다. 파일 목록은 `docs/reports/daily/2026-12-10.md` 6장.
1. **11일차 GPT(사용자 전달)**: 인계 `docs/claude_gpt/2026-12-11_handover_gpt.md` — 슬롯 A T-74 단계 B·B'(`2026-12-10_T-74_claude_r3.md`), 슬롯 B T-78 → T-67(7688) → T-87. 전부 review까지.
2. **12일차 Claude**: GPT 결과 QA(qa-tester) → pm done → 커밋, T-74 단계 C 애매 규칙 회신, T-88(architect, 7687 읽기), T-56·T-79 일정(DART·Anthropic 사용자 승인 필요).

**2026-12-10 10일차 pm D-268~D-270(T-66·T-50 done) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 커밋 2개 — ① T-66 묶음 ② T-50 묶음 + pm 문서(파일 목록 `docs/reports/pm_day10_t66_t50_done.md` 3장). `2026-12-09_plan.md` 수정분·`2026-12-09_gpt_request_plan.md`는 넣지 않는다. CRLF 경고 파일은 `.gitattributes` eol=lf로 정규화됨(D-267 ②와 같음).
1. **integrator(opus) T-54**: T-66 커밋 직후. 오케스트레이터가 사용자에게 시작 시각 알림(D-264 (2)) → 캔버스 `docs/specs/T-54.md`(개정 1) 11장 기입 → R1~R7 오프라인 → R8 7687 MERGE → e2e·골든·README → review → 교차 QA(GPT 슬롯 차면 qa-tester).
2. **GPT T-78**(슬롯 2, D-267 커밋 해시와 함께 전달 — 진행 중이면 그대로), **GPT T-74 단계 A** → pm 선정 확인 회신(단계 B 허가).
3. **GPT T-67**: 슬롯이 비는 대로 요청 `docs/claude_gpt/2026-12-10_T-67_claude.md` 전달(T-66 커밋 해시 확인 포함, 7688).
4. **M2 evaluator 호출 시**: 프롬프트에 D-269 해석 한계 ①~④ 포함(SC-03).

**2026-12-10 10일차 pm D-267(T-84·T-85 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 T-84·T-85 한 커밋(파일 목록 `docs/reports/pm_day10_t84_t85_done.md` 3장). T-66·T-50 파일, `2026-12-09_plan.md` 수정분, `2026-12-09_gpt_request_plan.md`는 넣지 않는다(D-196). 커밋 뒤 `git ls-files --eol src/kgraph/extract/llm.py`가 `i/lf`인지 확인.
1. **GPT T-78 착수 알림(사용자 전달)**: 원 요청 `claude_gpt/2026-12-09_T-78_claude.md` + `2026-12-10_T-78_claude_r2.md` + 커밋 해시(GPT 슬롯 2, T-66 미done이라 T-67보다 먼저).
2. **GPT T-74 단계 A** 진행·답변 → pm 선정 확인 회신에 T-84·T-85 커밋 해시를 넣어 단계 B 허가(캔버스 개정 2 A14 공백 규칙 포함 안내).
3. **qa-tester T-66(7688)·T-50** 진행 중 → pm done(T-66 → T-50) → GPT T-67(7688) / integrator T-54(T-50 done 뒤, 시작 시각 알림).

**2026-12-10 10일차 pm D-263~D-266 뒤**
0. **오케스트레이터**: commit-keycheck로 T-73 묶음 커밋(파일 목록 `docs/reports/pm_day10_t73_done.md` 4장). T-66·T-50 파일과 `2026-12-09_gpt_request_plan.md`는 넣지 않는다(D-196).
1. **GPT 연결(사용자)**: T-74 = 원 요청 `claude_gpt/2026-12-09_T-74_claude.md` + 보충 `2026-12-10_T-74_claude_r2.md` — **단계 A 지금**. T-78 요청(원 + `2026-12-10_T-78_claude_r2.md`)은 T-84·T-85 커밋 해시와 함께 전달.
2. **programmer(Claude, sonnet) T-84 → T-85** 한 세션: 캔버스 `docs/specs/T-84.md`·`T-85.md` 11장 직접 기입 → 구현 → 함께 review → **qa-tester**(`docs/qa/T-84.md`·`T-85.md`) → pm done → 한 커밋. 호출 프롬프트에 "T-84 단독 커밋 금지, `tests/eval/test_extraction_gold*.py`의 중간 실패는 T-85에서 해소" 명시.
3. **qa-tester T-66(7688)·T-50**: 진행 중 → pm done(T-66 → T-50 순서) → GPT T-67(7688) / **integrator T-54**(사용자 승인 D-264, T-50 done 뒤, 시작 시각 알림).
4. GPT T-74 단계 A 답변 → pm 선정 확인 회신(T-84·T-85 커밋 해시 포함 시 단계 B 허가).

**2026-12-09 9일차 마감(D-261·D-262) 뒤 — 최신 (10일차)**
0. **오케스트레이터**: 마감 커밋(pm 문서 + T-50 캔버스·요청 글). T-66·T-73 파일과 `2026-12-09_gpt_request_plan.md`는 제외한다.
1. **qa-tester T-73 QA**(자원 없음) → pm done → GPT T-74(`product` 답 반영).
2. **qa-tester T-66 QA**(7688) → pm done → pm T-67 캔버스 → GPT T-67.
3. **GPT T-50**: 착수 조건이 충족됐다(D-261). 오케스트레이터가 요청 글을 전달한다 → qa-tester QA → pm done → T-54 7687 쓰기 전 사용자 확인(D-235).
4. 사용자: `product` (a)/(b)(D-258, T-74 초안 전), 푸시 시점.

**2026-12-09 9일차 밤 pm D-259(T-49 done)·D-260(T-50 캔버스) 뒤**
0. **오케스트레이터**: commit-keycheck로 한 커밋(T-49 시트 + T-50 캔버스·요청 + pm 문서). `store/*`·`docs/specs/T-66.md`·`T-73.md`·T-66/T-73 GPT 산출물은 넣지 않는다.
1. **사용자**: 4장 D-259 ②에 답 → 오케스트레이터가 요청 글 끝 칸에 적어 GPT에 전달(시트가 바뀌면 pm 캔버스 개정 먼저).
2. **qa-tester T-73 QA**(T-74 임계 경로) → pm done → GPT T-74. 이어서 **qa-tester T-66 QA**(7688) → pm done → GPT T-67.
3. **GPT T-50**(대기열 ①, 자원 없음) → qa-tester QA → pm done → T-54 7687 쓰기 전 사용자 확인(D-235).
4. 이하 D-258 뒤 목록(4장 `product` 결정 등) 그대로.

**2026-12-09 9일차 pm D-258(T-77 done) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 T-77 한 커밋 — `src/kgraph/extract/postprocess.py`·`config/extract_policy.yaml`·`tests/extract/test_postprocess.py`·`tests/extract/test_postprocess_qa.py`·`tests/fixtures/extract/postprocess/`·`docs/specs/T-77.md`·`docs/qa/T-77.md`·`docs/reports/t77_report.md`·`docs/claude_gpt/2026-12-09_T-77_gpt.md`·`docs/decisions.md`·`docs/tasks.md`·`docs/status.md`. `docs/specs/T-66.md`·`store/*`(GPT T-66 진행)·`eval/sc03/*`(사용자 검수)·`docs/reports/daily/2026-12-09_gpt_request_plan.md`는 넣지 않는다.
1. **GPT T-73**(대기열 ①, GPT 슬롯 1개 비었음): 요청 `claude_gpt/2026-12-09_T-73_claude.md`·[캔버스](specs/T-73.md) 그대로 착수. `product` 결정은 기다리지 않는다((a)면 선택 키 1개 후속).
2. **T-78 착수 조건**: T-77 review **충족**(D-258 done) / T-73 done **미충족** → T-73 done 뒤 GPT 대기열 ③. T-74(대기열 ②)도 T-73 done 뒤.
3. **GPT T-66**: 진행 중(D-257 순서 ① 구현 재개 → ② QA → ③ T-67).
4. **사용자 확인**: 4장 D-258 `product` (a)/(b). (a)면 planner(F-15 스키마 선택 필드) → pm 후속 작업 캔버스(T-84 예정, 소유 `extract/llm.py`·`prompts/`) → T-73 선택 키, 모두 T-74 초안 전.
5. 이하 D-255 뒤 목록 3·4 그대로(planner v0.2.13 잔여 확인, D-255 (2) 재발 방지 승인).

**2026-12-09 9일차 pm D-255(T-83 done)·D-256(planner 질문) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 T-83 한 커밋 — `src/kgraph/common/ids.py`·`tests/common/test_ids_merge_key.py`·`tests/common/test_ids_merge_key_qa.py`·`docs/specs/T-83.md`·`docs/qa/T-83.md`·`docs/reports/t83_report.md`·`docs/decisions.md`·`docs/tasks.md`·`docs/status.md`. `docs/specs/T-66.md`·`T-77.md`·GPT 답변 2·`eval/sc03/*`·`docs/reports/daily/2026-12-09_gpt_request_plan.md`는 넣지 않는다.
1. **GPT T-77**: **T-83 커밋이 들어간 뒤** R7 개정 2(`llm_merge_key`·`merge_key` import)로 구현 마무리 → review 제출(D-254 (3)). 오케스트레이터는 커밋 해시를 GPT 채널에 알린다. T-77 review가 T-78 착수 조건.
2. **GPT T-66**: 변화 없음(진행 중).
3. **planner 다음 묶음**(v0.2.13, `docs/02_features.md`만, 막지 않음): D-256 (1) F-09 `compute_valid_to(*, ftc_completeness)`·`load_ftc_completeness`·`--ftc-manifest`·적재 전 검사 4개(AC 954행) (2) F-05 규칙 적용 범위 1줄(`universe_docs.py`만, `pick_annual_report`·T-70 CLI 미필터, 소비자 = rcept_list) (3) F-29 매칭 규칙 줄(1551행) = D-252 (8) (4) F-15 AC(1235행) Q7 (b) 보류 표시.
4. **사용자 확인**: D-255 (2) 재발 방지 — `.claude/agents/programmer.md`·`qa-verdict`·`done-verdict` 보강 반영 여부(호출 프롬프트 고정 문구는 오케스트레이터가 즉시 적용 가능).
5. 이하 D-254 뒤 목록 5 그대로(GPT 대기열 T-73 → T-74 → T-78, T-75 일정 사용자 확인).

**2026-12-09 9일차 pm D-254(관계 ID 판정) 뒤**
0. **오케스트레이터**: commit-keycheck로 pm 묶음 — `docs/decisions.md`·`docs/tasks.md`·`docs/status.md`·`docs/specs/T-83.md`·`docs/specs/T-78.md`·`docs/claude_gpt/2026-12-09_T-77_claude_r3.md`·`docs/reports/arch_relation_id_merge_key.md`(architect 제안서). `docs/specs/T-66.md`·`T-77.md`(pm 개정 1·2 + GPT 미커밋 11장 섞임 — T-66·T-77 커밋 때)·GPT 답변 2개·`eval/sc03/*`·`docs/reports/daily/2026-12-09_gpt_request_plan.md`는 넣지 않는다.
1. **programmer(Claude, sonnet) T-83**: 캔버스 `docs/specs/T-83.md` 11장 → 구현 → review → **qa-tester**(`docs/qa/T-83.md`) → pm done(architect v0.2.1 확인 포함). T-77 review가 이것을 기다린다.
2. **ontology-architect**: 스키마 v0.2.1 반영(D-254 (6)) — T-83 done 판정 전.
3. **planner**: CR-20(D-254 (6)) — 다음 묶음과 함께 가능, 막지 않음.
4. **GPT T-77**: 회신 r3 읽고 R7 개정 2로 구현, review 제출은 T-83 커밋 뒤. **GPT T-66**: 변화 없음.
5. 이하 D-253 뒤 목록 4 그대로(GPT 대기열 T-73 → T-74 → T-78, T-75 일정 사용자 확인, planner F-29 문구).

**2026-12-09 9일차 pm D-253(GPT 질문 회신) 뒤**
0. **오케스트레이터**: commit-keycheck로 pm 묶음 — `docs/decisions.md`·`docs/tasks.md`·`docs/status.md`·`docs/claude_gpt/2026-12-09_T-66_claude_r2.md`·`2026-12-09_T-77_claude_r2.md`. `docs/specs/T-66.md`·`T-77.md`(pm 개정 1 + GPT 미커밋 11장이 섞임 — GPT 작업 중이라 T-66·T-77 커밋 때 함께)·GPT 답변 2개·`eval/sc03/*`·`docs/reports/daily/2026-12-09_gpt_request_plan.md`는 넣지 않는다.
1. **GPT T-77**: 회신 r2 읽고 11장 첫 칸 재확인 → 구현 → review(T-78 착수 조건).
2. **GPT T-66**: 회신 r2 읽고 11장 재확인 → 7688 알림·기준선 → 구현 → review.
3. ~~**ontology-architect**(막지 않음): LLM 관계 ID 공식(CR-02 `make_relation_id`)과 CR-14 병합 키 정합 검토(D-253). T-74 정답 정규화에서 `RELATION_ID_CONFLICT` > 0이면 T-79 전 필수.~~ → **D-254 정정**: 검토 완료(안 A 채택). 이 발동 조건은 성립하지 않는다(정답 행은 합성 청크 `chunk_id = gold_id`라 근거 ID가 행마다 달라 정답 쪽 ID 충돌 불가). 위험은 예측 쪽 충돌 폐기 → FN → SC-07·08 과소 측정 — **T-79 실측 전 필수, T-80 실행 전 절대선**(T-83 + T-77 R7 개정 2로 해소).
4. 이하 D-252 뒤 목록 2~4 그대로(GPT 대기열 T-73 → T-74 → T-78, T-75 일정 사용자 확인, planner F-29 문구).

**2026-12-09 9일차 pm D-252(T-73·T-74·T-78 캔버스) 뒤**
0. **오케스트레이터**: commit-keycheck로 pm 묶음 1개 — `docs/decisions.md`·`docs/tasks.md`·`docs/status.md`·`docs/specs/T-73.md`·`T-74.md`·`T-78.md`·`docs/claude_gpt/2026-12-09_T-73_claude.md`·`T-74_claude.md`·`T-78_claude.md`. `docs/specs/T-66.md`·`T-77.md`·GPT 답변 2개(GPT 작업 중)·`eval/sc03/*`(사용자 검수 중)·`docs/reports/daily/2026-12-09_gpt_request_plan.md`는 넣지 않는다.
1. **pm**: T-66 질문 1건·T-77 질문 2건 회신(R5·R9 순서, R7 관계 ID 충돌) — GPT 두 작업이 멈춰 있다. T-78 착수 조건(T-77 review)도 이것에 달려 있다.
2. **GPT 대기열**: ① T-73(슬롯이 비는 대로) ② T-74(T-73 done 뒤 — 단계 A 뒤 pm 선정 확인) ③ T-78(T-77 review + T-73 done 뒤).
3. **사용자 확인(T-74 단계 B 뒤)**: T-75 일정 — CSV 파일 수(2~3)·회당 시간(추정 4시간 이하)·시작일(T-74 done 다음 날). 외삽이 12시간을 넘으면 그때 선택지와 함께 올린다.
4. planner 다음 묶음(막지 않음): F-29 문구 — 청크 밖 정답 포함·SC-07 = GUARANTEES·재현율 분모·UNVERIFIABLE = 실패·정답 정규화 = `postprocess`(D-252 (4)(7)(9)(10)).

**2026-12-09 9일차 pm D-251(T-71 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 T-71 한 커밋(소스 2·테스트 3·픽스처·캔버스·QA·보고서·DART 알림·decisions·tasks·status). commit-keycheck (3) 실제 키 값 대조 포함. `docs/specs/T-66.md`·`T-77.md`·GPT 답변 2(GPT 작업 중)·`eval/sc03/*`(사용자 검수 중)·`docs/reports/daily/2026-12-09_gpt_request_plan.md`는 넣지 않는다.
1. **pm**: T-74 캔버스(GPT, 선행 T-72·T-73 done 필요 — T-73 먼저) — 입력은 `documents_m2.rcept_list.txt`·매니페스트 `stratum`만(D-251 ①, `data/normalized/docs/` 폴더 훑기 금지). T-73 캔버스(GPT) 우선.
2. **GPT T-66**(7688)·**T-77** 계속 → review 오면 qa-tester → pm.
3. **planner 대기 묶음**(막지 않음): F-05 정정본 선택 문구에 "`[첨부정정]` 접수 제외"(D-250 (6)) + F-16 문구(D-248 (8))·F-09 추출 활동 경로(D-248 (2)).
4. DART: 12-09 사용 1,827회(T-71). 오늘 다른 DART 작업 없음.

**2026-12-09 9일차 pm 묶음 C(D-245~D-249) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 pm 묶음 1개 — `docs/decisions.md`·`docs/tasks.md`·`docs/status.md`·`docs/specs/T-66.md`·`T-71.md`·`T-77.md`·`T-80.md`·`docs/claude_gpt/2026-12-09_T-66_claude.md`·`2026-12-09_T-77_claude.md`. 다른 미추적 파일(`docs/reports/daily/2026-12-09_gpt_request_plan.md`·`scripts/sc03_corp_lookup.py`)은 출처 확인 뒤 별도.
1. **programmer(Claude, sonnet) T-71**([캔버스](specs/T-71.md)): 11장 기입 → dry-run → 목록 → (멈춤 조건 확인) → 원문. DART 알림 `claude_gpt/2026-12-09_T-71_claude.md`. 끝나면 pm 점검 → GPT 교차 QA(슬롯이 차 있으면 qa-tester).
2. **GPT T-66**(7688)·**GPT T-77**(자원 없음): 요청 글 경로를 사용자에게 전달. review 오는 대로 qa-tester → pm 판정(7688: T-66 → T-66 QA).
3. 다음 캔버스 후보: T-73(GPT, T-74 선행)·T-78(T-77 review 뒤)·T-79(T-75·T-76·T-77·T-78 뒤, 실호출 전 사용자 비용 승인). T-49 검수 끝나면 T-50.
4. planner 다음 묶음(막지 않음): F-16 문구 — `filings` 인자·U-08·U-09·Q7 (b) 미구현(D-248 (8)), F-09 추출 활동 경로 `extraction_activities/`(D-248 (2)).

**2026-12-09 9일차 pm D-244(T-58 done) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 T-58 한 커밋(`web/` 변경·`web/src/graph/`·`docs/specs/T-58.md`·`docs/qa/T-58.md`·`docs/reports/t58_report.md`·GPT 답변 2·QA 알림 1·decisions·tasks·status). `web/node_modules`·`web/dist` 제외.
1. 인계서 순서대로: 사용자 응답 확인 후 planner 5건 반영 → T-71 캔버스(D-240 승인 반영, 호출 수 N + N·Y 산식) → 캔버스 T-66·T-77·T-80(T-80에 Batch pending 예약 정리 절차, D-242 ②) → T-49 검수 뒤 T-50 캔버스.
2. 다음 `web/` 작업 캔버스(T-68 뒤)에 D-244 (2)② `tap`·`dbltap` 테스트 필수, ④ vite·vitest 업그레이드 선택 항목. M2 evaluator 지시에 D-244 (2)① fps 독립 재측정 포함.

**2026-12-08 심야 pm D-242(T-76 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 T-76 묶음 + pm 문서 묶음 분리(T-58 web/·T-58 캔버스 제외). 다음: GPT T-77(캔버스 필요), T-80 캔버스에 Batch pending 예약 정리 절차 반영.

**2026-12-08 심야 pm D-241(T-61 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 T-61 묶음(tests/fixtures/mini_graph/*, tests/common/test_fixtures.py·test_fixtures_m2.py·test_models_m2.py, tests/query/test_paths_qa.py·test_service.py·test_service_qa.py, tests/store/test_loader.py·test_loader_qa.py, docs/specs/T-61.md, docs/reports/t61_report.md, docs/qa/T-61.md, T-61 GPT 답변, T-61qa_claude.md) + pm 문서 묶음 별도. T-76·T-58 파일 제외. 다음: GPT T-66(7688, 캔버스 필요), QA 지시에 7688 약 32분 명시.

**2026-12-08 밤 pm D-237~D-240(Haiku 결정·T-65 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 두 묶음 — ① T-65 done(`src/kgraph/analysis/universe.py`·`config/m2_universe.yaml`·`tests/analysis/`·`docs/specs/T-65.md`·`docs/reports/t65_report.md`) ② pm 문서(`docs/decisions.md`·`docs/tasks.md`·`docs/status.md`·`docs/specs/T-76.md`·`docs/claude_gpt/2026-12-08_T-76_claude.md`). GPT T-61 진행 파일·`tests/query/*`·`tests/store/*` 변경은 넣지 않는다. 선택: `data/work/t65/second.json` 삭제(git 제외 복사본, D-239). pm `test_config_qa.py` 56 passed.
1. **사용자**: T-71 DART 2,200회 승인 여부(4장 1).
2. **planner**: 기획 문서 D-237 반영 5건 — ① PRD 9장 Q3 결정 칸(추출 = Haiku 5.5 기본, Sonnet은 Haiku 미달 + 사용자 승인 시, Opus는 둘 다 미달 시) ② PRD Q4 결정 칸 비용 내역(개발·평가 $70 + Sonnet Batch $150 → Haiku 정답셋 약 $3 + Haiku Batch 약 $8, 상한 $300 불변) ③ 02_features F-00 M2 "후보 Haiku·Sonnet(정답셋 비교)" 문구 ④ F-15 [v0.2.7] 모델 문구 + Haiku 게이트(D-237 (2)) + 캐시 경로(D-234 (8), 기존 요청) ⑤ 03_milestones M2 "비용 상한" 내역. 범위 변경 아님.
3. **GPT T-76**(수정 캔버스 D-238, 남은 슬롯) / **GPT T-61 r3** 계속 / GPT T-58 다음 슬롯.
4. **pm**: T-71 캔버스(상한 = D-240 승인값, 사용자 답 뒤 확정). 다음 후보 T-77·T-73·T-68.
5. T-54: T-50 done 뒤 integrator, 7687 쓰기 전 사용자 확인.

**2026-12-08 저녁 pm D-233~D-236(캔버스 4건) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 pm 캔버스 묶음 1개 — `docs/specs/T-65.md`·`T-76.md`·`T-54.md`·`T-58.md`, `docs/claude_gpt/2026-12-08_T-76_claude.md`·`2026-12-08_T-58_claude.md`, decisions·tasks·status. pm 확인 `.venv/Scripts/python -m pytest -q tests/common/test_config_qa.py -p no:cacheprovider` → **56 passed**(2.19s, T-61 미커밋 트리). GPT T-61 진행 파일(픽스처·`test_fixtures*.py`·`test_models_m2.py`·`t61_report.md`·`2026-12-08_T-61_r3_gpt.md`)은 넣지 않는다.
1. **programmer(Claude) T-65**([캔버스](specs/T-65.md), 외부 호출 0) — 임계 경로. review 뒤 pm 판정 + 필요하면 사용자 확인(4장 예고 1) + T-71 캔버스.
2. **GPT T-76**(`claude_gpt/2026-12-08_T-76_claude.md`, 남은 슬롯, 자원 없음).
3. **GPT T-61 r3** 계속(7688) → review → qa-tester.
4. **GPT T-58**(T-61 또는 T-76 review 뒤 빈 슬롯).
5. T-54: T-50 done 뒤 integrator, 7687 쓰기 전 사용자 확인(4장 예고 2).
6. pm 다음 캔버스 후보: T-71(T-65 뒤), T-77(T-76 review 뒤), T-73, T-68(`/subgraph`·`/financials` 담당 확정 포함, D-236).

**2026-12-08 pm D-231·D-232(T-64 done·T-61 r2 판정) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 두 묶음 따로 — ① T-64 done(`docs/qa/T-64.md`·`docs/claude_gpt/2026-12-08_T-64_qa_gpt.md` + decisions·tasks·status) ② T-61 판정(`docs/specs/T-61.md` — pm 5장 R6-b·12장 + GPT 11장 r2 기록, `docs/claude_gpt/2026-12-08_T-61_r2_gpt.md`·`docs/claude_gpt/2026-12-08_T-61_r3_claude.md`). GPT 진행 중 파일(픽스처·`test_fixtures*.py`·`test_models_m2.py`·`t61_report.md`)은 커밋하지 않는다.
1. **GPT T-61 r3**: R6-b 수정 → 집중·비DB → 7688 전체 회귀(변경 후) → 영향 분석 → review → qa-tester(7688).
2. pm 다음 일: T-65 캔버스(동률 5개), T-76 캔버스, T-54·T-58 캔버스.

**2026-12-08 pm D-230(T-61a done) 뒤**
0. **오케스트레이터**: commit-keycheck로 T-61a 묶음 커밋(`tests/common/test_config_qa.py`·`docs/qa/secret_scan_note.md`·`docs/specs/T-61a.md`·`docs/specs/T-61.md`·`docs/reports/t61a_report.md` + decisions·tasks·status).
1. **GPT T-61 r2**(7688, `claude_gpt/2026-12-08_T-61_r2_claude.md`) — T-61a 커밋 뒤. **GPT T-64 교차 QA**(파일 읽기)와 병행 가능.
2. pm T-76 캔버스(큰 표 입력 한도), T-54·T-58 캔버스, T-65 캔버스(T-64 done 뒤).

**2026-12-08 pm D-226~D-229(T-61 충돌 판정·T-64 review·T-72 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 두 묶음 따로 커밋 — ① T-61 판정 묶음(`docs/specs/T-61.md`·`docs/specs/T-61a.md`·`docs/claude_gpt/2026-12-08_T-61_gpt.md`·`docs/claude_gpt/2026-12-08_T-61_r2_claude.md`·decisions·tasks·status) ② T-64 review 묶음(`docs/reports/t64_report.md`·`docs/specs/T-64.md`·`docs/claude_gpt/2026-12-08_T-64_claude.md`·`docs/claude_gpt/2026-12-08_T-64_qa_request_claude.md`). ③ T-72 묶음(`src/kgraph/extract/sections.py`·`config/extract_sections.yaml`·`tests/extract/test_sections.py`·`tests/extract/test_sections_qa.py`·`tests/fixtures/extract/`·`docs/specs/T-72.md`·`docs/reports/t72_report.md`·`docs/qa/T-72.md`·`docs/claude_gpt/2026-12-08_T-72_gpt.md`). pm 문서(decisions·tasks·status)는 ① 묶음에 한 번만.
1. ~~qa-tester T-72 QA~~ → done(D-229). pm T-76 캔버스(설계 판단 Claude, 큰 표 입력 한도 반영)는 GPT 슬롯 여유 때.
2. **GPT T-64 교차 QA**(파일 읽기만, 외부 호출 0, GPT doing 0이라 슬롯 있음) → pm T-64 판정.
3. **qa-tester T-61a**([캔버스](specs/T-61a.md), T-72 QA 뒤) → pm 재실행 판정·커밋 → **GPT T-61 r2**(7688, `claude_gpt/2026-12-08_T-61_r2_claude.md`).
4. T-65 캔버스(T-64 done 뒤), pm T-54 캔버스 초안(T-50만 남음), T-58 캔버스.

**2026-12-08 pm D-225(T-59 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 ① T-59 묶음(`docs/specs/T-59.md`·`src/kgraph/store/schema.py`·`tests/infra/test_neo4j_capabilities.py`·`tests/store/test_loader_qa.py`·`tests/store/test_schema_v020.py`·`docs/reports/t59_report.md`·`docs/qa/T-59.md`·`docs/claude_gpt/2026-12-07_T-59_gpt.md`·`docs/claude_gpt/2026-12-08_T-59qa_claude.md`) → ② pm 묶음(decisions·tasks·status·`docs/specs/T-64.md`).
1. **programmer(Claude) T-64 실수집**(착수 가능, 3장 `aec47c5`·md5 확인).
2. **GPT 슬롯 A·B 둘 다 빔** → 대기열 ① T-72, ③ **T-61**(착수 가능, 7688 사용 — 알림 파일) 동시 배정 가능(자원 겹침 없음). ② T-50은 T-49 검수 뒤.
3. pm T-54 캔버스 초안(T-50만 남음), T-58 캔버스.

**2026-12-08 pm D-222~D-224(T-53·T-63 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 두 묶음 따로 커밋 — ① T-53 묶음(`docs/qa/T-53.md`·`docs/claude_gpt/2026-12-08_T-53_qa_gpt.md`·`docs/specs/T-64.md`·decisions·tasks·status) ② T-63 묶음(`groups.py`·yaml·`test_ftc_groups.py`·`tests/fixtures/ftc/t63/`·`docs/specs/T-63.md`·`docs/reports/t63_report.md`·`docs/qa/T-63.md`·`docs/claude_gpt/2026-12-08_T-63_gpt.md`). T-59 파일 제외. 공유 문서(decisions·tasks·status)는 ①에 한 번만. 순서는 ② → ①(①의 기록이 T-63 커밋을 가리킴).
1. **programmer(Claude) T-64 실수집**([캔버스](specs/T-64.md), data.go.kr ≤ 1,300회, 착수 시 3장 md5·`git status` 확인, dry-run 1,207 확인) — T-63 커밋 뒤.
2. **T-59 QA 결과 → pm done 판정**(qa-tester 진행 중) → T-61·T-54 조건.
3. **GPT 슬롯 B** → 대기열 ① T-72(D-212).
4. **pm T-54 캔버스 초안**(T-53 조건 충족, D-219 (2) 승격 절차·D-186 (4) 입력 규칙, 착수는 T-50·T-59 done 뒤). pm T-58 캔버스(아래 D-221 목록 1).

**2026-12-08 pm D-221(T-57 done) 뒤**
0. **오케스트레이터**: commit-keycheck로 T-57 묶음 커밋(`web/`·T-57 문서 3·GPT 답변 3·decisions·tasks·status). T-59·T-63·T-53 미커밋 파일 제외.
1. **pm T-58 캔버스**(F-24, `web/` 연속성으로 GPT 권장, D-217 (2) 임시 디렉터리 md5 비교 문구, D-221 (4) 페이지네이션·"준비 중" 테스트 보강 검토) → GPT 대기열 ④.
2. 아래 D-218~D-220 목록 그대로(GPT T-53 교차 QA → 보고서 보완 → pm T-53 done). D-217 목록 1번(T-57)은 완료.

**2026-12-08 pm D-218~D-220(T-53 review) 뒤**
1. **GPT T-53 교차 QA**(`claude_gpt/2026-12-08_T-53_qa_request_claude.md`, 슬롯 비점유, DART 0·`data/` 쓰기 0·Neo4j 0) → 판정서 `docs/qa/T-53.md`·답변 `claude_gpt/{날짜}_T-53_qa_gpt.md`.
2. **programmer(Claude) T-53 보고서 보완**(경미, D-218 (2)③: 합계 절 SC-02 표 FY2021~FY2025 + FY2022 data 2,732·013 1,291·errors 0, FY2025 병합본 report md5 2개). 문서만, QA와 병렬 가능.
3. pm T-53 done 판정(`done-verdict`, 비DB 고정 명령 재실행) → 오케스트레이터 커밋 → **T-54 캔버스**(pm, D-219 (2) 승격 절차·D-186 (4) 입력 규칙). T-54 착수는 T-50·T-59 done까지 대기.
4. 아래 D-217 목록 그대로(T-57 재작업 → 2차 QA, GPT 슬롯 대기열). 아래 D-212 목록의 2번(T-53)은 위 1~3으로 대체.

**2026-12-08 pm D-217(T-57 QA 1차 FAIL) 뒤**
1. **GPT T-57 축소 재작업**(`claude_gpt/2026-12-08_T-57_rework_claude.md`, 슬롯 비점유, 자원 없음) → review → **qa-tester T-57 2차 QA**(재작업 diff, B2 임시 디렉터리 md5 대조 — `web/`에 쓰지 않음, `npm ci·build·test`) → pm done(`done-verdict`) → 오케스트레이터 T-57 커밋 → T-58 캔버스(pm, D-217 (2) 문구 포함). 2차 FAIL이면 blocked.
2. 이하 D-212~D-216 목록(아래) 그대로 — 그 목록의 1번(T-57 QA)은 위 1번으로 대체.

**2026-12-08 pm D-212~D-216(캔버스 묶음) 뒤**
1. ~~qa-tester T-57 QA~~ → 1차 FAIL(D-217), 위 최신 1번으로.
2. **programmer T-53 2일차**(진행 중, DART) → 끝나면 pm 점검 → GPT 교차 QA 요청 글(D-184).
3. **GPT 슬롯**: T-63·T-59가 review로 오면 qa-tester QA(T-63 → T-59 순, T-59는 7688 종료 줄 뒤). 비는 슬롯은 D-212 대기열 ① **T-72**(요청 `claude_gpt/2026-12-08_T-72_claude.md`) → ② T-50(T-49 뒤 pm 캔버스) → ③ **T-61**(T-59 done 뒤, 요청 `claude_gpt/2026-12-08_T-61_claude.md`).
4. **T-63 done 뒤**: pm이 `specs/T-64.md` 3장 `groups.py` 커밋 해시를 채움 → programmer(Claude) **T-64** 실수집(data.go.kr ≤ 1,300회, T-53과 병렬 가능).
5. 사용자 T-49 검수 → pm T-50 캔버스. planner 다음 묶음에 U-11 "결정됨(D-213)" 표시 추가.

**2026-12-07 밤 pm D-211(T-55 done) 뒤 — 이전**
0. **오케스트레이터**: commit-keycheck로 (a) T-55 r3 GPT 구현 (b) T-55 2차 QA (c) pm 묶음 커밋. T-57(`web/`·T-57 문서)·T-63(`groups.py`·`test_ftc_groups.py`·`specs/T-63.md`) 미커밋 파일 제외.
1. **GPT 슬롯 A — T-59**(7688, `specs/T-59.md` 확정, 요청 `claude_gpt/2026-12-07_T-59_claude.md`). 시작 전 7688 열린 알림 없음 확인 → 끝나면 qa-tester T-59 QA(7688). 알려진 실패 D-174 ① 해소 대상.
2. **GPT T-57**: 브라우저 클릭·새 탭 확인 기록 → **qa-tester T-57 QA**(8010·7687 읽기, T-55 done 조건 충족) → pm T-57 done.
3. **GPT 슬롯 B — T-63**(작업 트리에 진행 중 파일 있음) → review → qa-tester.
4. **pm**: T-61 캔버스(의존 T-60·T-55 done 충족, 7688, T-59 뒤 순서). T-54 캔버스 때 D-211 (2)② 포함.
5. 사용자 T-49(12-08), Claude T-53 2일차(변경 없음).

**2026-12-07 밤 pm D-209·D-210(T-55 QA 1차 FAIL) 뒤 — 이전**
0. **오케스트레이터**: commit-keycheck로 (a) T-55 본체 1차분 (b) T-55 QA (c) pm 묶음 커밋(`web/`·T-57 문서·`data/` 제외). T-55 r3는 이 커밋 위에서 진행.
1. **GPT 슬롯 B — T-57 실API 스모크**(8010, 지금 가능) → 기록 끝나면 슬롯 B로 **T-63**(오프라인, `specs/T-63.md`).
2. **GPT 슬롯 A — T-55 r3**(`claude_gpt/2026-12-08_T-55_claude_r3.md`, 8010은 T-57 스모크 뒤) → review → **qa-tester T-55 2차 QA**(r3 diff만, 7688 query 3파일, 8010 e2e) → pm done 판정. 2차 FAIL이면 blocked.
3. T-55 done 뒤: qa-tester T-57 QA → pm T-57 done, 7688 T-59(GPT, T-63 다음).
4. 사용자 T-49(12-08), Claude T-53 2일차(변경 없음).

**2026-12-07 7일차 마감 뒤(8일차) — 최신**. 상세 `docs/reports/daily/2026-12-08_handover_from_day7.md`
1. **GPT(Codex) T-55** review 접수 → **qa-tester T-55 QA**(D-197 `test_edge_args` 65~67행 기대값 `pytest.raises(ValueError)` 갱신 포함, 7688·7687 읽기·8010) → pm done 판정
2. **사용자 T-49** 검수(12-08) → pm T-50 캔버스 → GPT T-50
3. **programmer(Claude) T-53 2일차**(FY2025 E 보충 → FY2021, `cap2 = min(18000, u2 + 10,552)`, D-186 운영 규칙: 실행 중 `dart_usage.json` 읽기 금지·연도마다 count 대조)
4. **GPT 슬롯**: T-63(T-55 review 뒤 슬롯 A, D-193) → T-57 추가 기록 2건(스모크는 T-55 QA 8010 종료 뒤) → T-59
5. **pm**: U-11(F-14 "평균" 계산 방식) 결정 → T-72 캔버스, T-64 캔버스(F-07 "공정위 발표 수치" 대조 대상 확정)
6. ~~사용자 확인: 7일차 커밋 푸시 여부, 사전 비용 승인 규칙 유지 여부~~ → 푸시 완료, 유지 확정(D-207)

**2026-12-07 7일차 pm D-201~D-203(T-70 done) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 (a) T-70 묶음 (b) pm 묶음 커밋. GPT T-55·T-57 미커밋(`src/kgraph/query/paths.py`, `src/kgraph/api/main.py`, `tests/api/*`, `docs/specs/T-55.md`·`T-57.md`, `docs/reports/t57_report.md`, `docs/claude_gpt/2026-12-07_T-57_gpt.md`, `web/`)은 제외.
1. **GPT T-55**(doing) → review → qa-tester T-55 QA(`test_edge_args` 갱신 포함, D-197). GPT T-57(review) 진행.
2. **GPT 다음 슬롯**: T-63 먼저(D-193). 그다음 후보 T-72 — pm이 T-72 캔버스 작성(D-203 (2) 표본 선택 분량 실측·(4) 전달 10항 포함) 때 T-59·T-50과 순서 확정.
3. **planner 1회 호출(묶음)**: F-00 키 이름 `DATA_API_KEY`·0.3 비밀값 목록, F-07 시그니처 지정년월 문자열(D-193), F-05 원문 저장 문구 = 클라이언트 캐시(D-194 (7)), **F-14 AC 20% 분모 정의(D-203 (3))**, 03_milestones M2 선행 조건 표.
4. **pm 7일차 마감(daily-close)**: 비DB 전체 1회 재측정 + 섞인 미커밋 작업 목록(D-196 (3)).
5. 12-08: 사용자 T-49 검수, Claude T-53 2일차(DART 최대 10,552 — 오늘 누계 13,794는 12-07 날짜라 12-08 0부터).
6. T-71 캔버스는 T-65 done 뒤(D-202 (2) 대목차 검사 코드화 R, D-203 (5) 호출 수 N + N·Y, DART 사용자 승인).

**2026-12-07 7일차 pm D-195~D-197(T-60 done) 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 (a) T-60 묶음 (b) pm 묶음 커밋. T-55·T-57·T-70 파일(`src/kgraph/query/paths.py`, `docs/specs/T-55.md`·`T-57.md`·`T-70.md`, `web/`, `docs/reports/t57_report.md`, `docs/claude_gpt/2026-12-07_T-57_gpt.md`, `src/kgraph/ingest/dart/{document,filings}.py`, `tests/ingest/test_{document,filings}.py`, `tests/fixtures/dart/document/`)은 제외.
1. **GPT T-55**(doing): `claude_gpt/2026-12-07_T-55_claude_r1.md` 반영(`test_edge_args` 고치지 않고 답변에 기록) → review. 7688 순서 T-55 → T-55 QA → T-59.
2. **GPT T-63**: T-55 review로 슬롯 A가 비면 T-59보다 먼저(D-193). T-57이 먼저 done되면 슬롯 B로. 12-08 오후까지 두 슬롯이 차 있으면 pm이 대체 programmer 검토.
3. **qa-tester T-55 QA**: `test_paths_qa.py::test_edge_args` 65~67행 → `pytest.raises(ValueError)` 갱신 포함(D-197), 임시 ③ 종료.
4. **programmer(Claude, opus) T-70**: 오프라인 단계 진행 중. DART 단계는 사용자 승인(D-194) + T-53 2일차 뒤.
5. **pm 7일차 마감(daily-close)**: 비DB 전체 1회 재측정 + 섞인 미커밋 작업 목록 기록(D-196 (3)).
6. 12-08: 사용자 T-49 검수, Claude T-53 2일차.

**2026-12-07 7일차 pm D-192~D-194 뒤 — 최신**
0. **오케스트레이터**: commit-keycheck로 pm 묶음 커밋 — `docs/decisions.md`(D-192~D-194)·`docs/tasks.md`·`docs/status.md`·`docs/specs/T-63.md`·`docs/specs/T-70.md`·`docs/claude_gpt/2026-12-07_T-63_claude.md`. T-60·T-57·T-55 미커밋 파일(GPT·QA 진행 중)은 제외. 앞선 T-62 묶음(D-190 (1) config.py 35행 복원 조건)이 아직이면 먼저.
1. **사용자**: T-70 DART 최대 60회 승인 여부(status 4장). 자동 충전 사용 여부는 켜 둔 경우만 알림.
2. qa-tester T-60 QA(진행 중) → pm done 판정(D-181 비DB 5건 규칙 종료) → 비DB 전체 회귀 기록.
3. **GPT T-63**: T-60 done 뒤 먼저 비는 슬롯(D-193). 착수 전 캔버스 11장. GPT 슬롯 A T-55(doing) → review 시 T-63 → T-59, 슬롯 B T-57(T-55 QA 뒤 실API 스모크 기록) → T-50(12-08 사용자 T-49 뒤).
4. **programmer(Claude, opus) T-70**: 코드·오프라인 테스트는 지금부터 가능(DART 0). DART 단계는 사용자 승인 + (12-08이면) T-53 2일차 종료 뒤.
5. 12-08: 사용자 T-49 검수, Claude T-53 2일차(DART 최대 10,552).
6. planner 요청 묶음(변경 없음): F-00 키 이름 `DATA_API_KEY`·0.3 비밀값 목록(D-189·D-191 (5)), **F-07 시그니처 지정년월 문자열(D-193 (2) ②)**, **F-05 원문 저장 문구 = 클라이언트 캐시(D-194 (7))**, 03_milestones M2 선행 조건 표.

**2026-12-07 7일차 pm D-190·D-191(T-62 done) 뒤**
0. **오케스트레이터**: `src/kgraph/common/config.py` 35행을 HEAD 줄로 복원(D-190 (1)) → `git diff`가 +1줄만인지, U1 55 passed 확인 → commit-keycheck로 T-62 묶음·pm 묶음 커밋(T-60·T-57 미커밋 파일 제외).
1. GPT T-60 7688 실행 끝 → review → qa-tester T-60 → pm done(D-181 비DB 5건 규칙 종료) → 전체 비DB 회귀(T-62 포함) 기록.
2. pm: T-63 캔버스(GPT, D-191 (4) 반영, T-60 done 뒤 착수). T-70 캔버스(DART 승인 요청 포함).
3. 12-08: 사용자 T-49 검수 → GPT T-50. Claude T-53 2일차(DART).
4. planner 요청 묶음(변경 없음, D-189·D-191 (5)): 02_features F-00 키 이름 `DATA_API_KEY`·0.3 비밀값 목록, 03_milestones M2 선행 조건 표 갱신.

**2026-12-07 7일차 pm D-187~D-189 뒤 — 최신**
0. **오케스트레이터**: `.env.example`에 `DATA_API_KEY=` 추가(`ANTHROPIC_API_KEY=`는 이미 있음), `.claude/skills/commit-keycheck/SKILL.md` 형식 패턴(23행)에 `DATA_API_KEY`·실값 대조 목록(31행)에 `data_api_key` 추가 — T-62 착수 전. 이어서 pm 묶음 커밋(decisions D-187~D-189, tasks, status, `docs/specs/T-62.md`).
1. **programmer(Claude, sonnet) T-62** — `docs/specs/T-62.md`, 11장 체크박스 직접 기입(D-180 (5)). data.go.kr ≤ 40회.
2. GPT: T-60 7688 실행 끝 → review → qa-tester T-60 → pm done(D-181 비DB 5건 규칙 종료) → GPT T-55. T-57은 T-60 review 뒤 Python 회귀, T-55 QA 뒤 실API 스모크 추가 기록 → qa-tester.
3. 12-08: 사용자 T-49 검수 → GPT T-50(슬롯이 비는 대로). Claude T-53 2일차(DART).
4. pm: T-62 review 뒤 Q7 판정 → T-63 캔버스(GPT). T-70 캔버스(DART 승인 요청 포함). T-59 뒤 T-61, T-61 뒤 T-66 캔버스.
5. planner 요청(다음 호출 때 묶음): 02_features F-00 공정위 키 이름 `DATA_API_KEY` 확정·0.3 비밀값 목록, 03_milestones M2 선행 조건 표 "남음" → 충족(D-174·D-176·D-187), 체크박스 갱신.

**2026-12-06 6일차 pm D-178~D-182 뒤 — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) 2묶음 — **T-52 묶음** `src/kgraph/ingest/dart/manifest.py`·`ownership.py`·`client.py`, `tests/ingest/test_manifest.py`·`test_manifest_qa.py`·`test_ownership_t52.py`, `docs/reports/t52_report.md`, `docs/qa/T-52.md`, `docs/specs/T-52.md`(pm 11장 주석) / **pm 묶음** `docs/decisions.md` D-178~D-182, `docs/tasks.md`, `docs/status.md`, `docs/specs/T-55.md`·`T-57.md`·`T-59.md`·`T-60.md`, `docs/claude_gpt/2026-12-07_T-{55,57,59,60}_claude.md`. `eval/sc03/sc03_sheet_20261202.csv`(무관 미커밋)·`data/`(gitignore) 제외. `tests/common/__pycache__/test_config_qa*.pyc` 키 패턴 1건은 추적 안 됨 — 커밋 대상 아님 확인
1. **사용자**: 키 2건(12-07) 입력 완료 알림. (D-182는 D-183으로 확정)
2. **GPT 7일차**(동시 최대 2개): 슬롯 A **T-60**(첫 작업, 알려진 실패 5건 해소) → **T-55**(T-60 review 뒤) → **T-59**(T-55 뒤, 7688) / 슬롯 B **T-57**(`web/`만, 스모크는 T-55 QA 뒤). 7688: T-60 → QA → T-55 → QA → T-59 → QA. 8010·7687 읽기: T-55 → QA → T-57 스모크
3. **qa-tester(Claude)**: T-60 → T-55 → T-57·T-59 QA(`.claude/skills/qa-verdict/SKILL.md`, 알려진 실패 D-181 규칙). pm done 판정. T-60 done이면 D-181 비DB 5건 규칙 종료 기록
4. **programmer(Claude) T-53** 캔버스(pm, 12-07): D-168 분할·`dart_usage.json` 잔량 확인·D-180 (2) `--corp` 금지/별도 경로·**D-183 FY2025 E 1,253사 보충을 2일차(FY2021과 함께, 최대 10,552회)에 포함, 합계 상한 26,644**. 1일차 FY2024+FY2023. 교차 QA GPT
5. pm 2차 분해(키 확인 뒤): F-07·F-15·F-16·F-29·F-05(→ F-14 GPT)·T-61 캔버스·F-10·F-28 M2 골든
6. 일일 보고서·7일차 인계서·GPT 인계서 본문(오케스트레이터 요청 시)

**2026-12-06 6일차 pm D-176(T-47 done) 뒤**
0. 오케스트레이터: 커밋(commit-keycheck) — T-47 묶음(`README.md`, `docs/reports/t47_report.md`, `docs/specs/T-47.md`(11장), `docs/claude_gpt/2026-12-06_T-47_integrator_claude.md`, `docs/claude_gpt/2026-12-06_T-47qa_claude.md`, `docs/qa/T-47.md`) + pm 묶음(decisions D-176, tasks T-47 행, status). T-46 묶음은 아래 D-175 항목
1. pm T-55·T-57 캔버스(아래 D-175 항목 2·3). T-54 캔버스 작성 때 D-176 README 경미 2건(11,941 칸 분리, 데모 3 시간 범위) 포함
2. M2 착수 조건 남은 (4) 키 2건(12-07) 확인 → pm 2차 분해

**2026-12-06 6일차 pm D-175(T-46 done) 뒤**
0. 오케스트레이터: 커밋(commit-keycheck) — T-46 묶음(`src/kgraph/query/paths.py`, `src/kgraph/api/main.py`, `tests/api/test_api.py`, `tests/query/test_paths_c1.py`, `tests/api/test_api_c1.py`, `tests/e2e/test_c1_result_limit.py`, `docs/reports/t46_report.md`, `docs/claude_gpt/2026-12-06_T-46_gpt.md`, `docs/claude_gpt/2026-12-06_T-46qa_claude.md`, `docs/qa/T-46.md`) + pm 묶음(decisions D-175, tasks T-46 행, status). T-47·T-52·architect 파일·옛 시트 제외
1. qa-tester T-47 QA 마무리 → pm T-47 done 판정(선행 T-46 done 충족) → C-2·C-3 충족 확인
2. pm T-55 캔버스: D-165 (1)~(8) + D-174 ④(`MEMBER_OF_GROUP` 기본 제외) + D-175 QA 경미 2건(헤더 limit과 finder 호출 limit을 같은 값에서 얻기, 조기 반환 키 집합 채우기 권장)
3. pm T-57 캔버스(T-46 의존 해소). 그 밖은 아래 D-173·D-174 항목 그대로

**2026-12-06 6일차 pm D-173·D-174(M2 스키마 판정) 뒤 — 최신**
0. 오케스트레이터: `ontology/tools/validate.py` 재실행 결과(실패 0, 101/101)를 pm 판정 근거로 전달 → 실패 0이면 D-174 조건 해소(다음 pm 기록에 한 줄), 실패가 있으면 D-174 철회·architect 재작업. 이어서 커밋 2묶음(commit-keycheck): **architect 묶음** `ontology/kgraph.ttl`·`shapes.ttl`·`neo4j_mapping.md`·`tools/validate.py`·`cq_queries/README.md`·`examples_m2.ttl`·`cq_queries/CQ-10~17.{rq,cypher,expected.json}`(24개)·`docs/04_ontology_spec.md`·`docs/reports/06_m2_schema_report.md`·`docs/decisions.md` D-172 / **pm 묶음** `docs/decisions.md` D-173·D-174, `docs/tasks.md`(T-54·T-56·T-58 의존), `docs/status.md`. decisions.md는 한 파일이라 한 커밋에 D-172~D-174를 함께 넣거나 `git add -p`로 나눔. T-46·T-47·T-52 진행 파일, `eval/sc03/sc03_sheet_20261202.csv`는 제외
1. **planner(opus) 1회 호출** — `docs/04_ontology_spec.md` 16.12 CR-12~CR-19를 `docs/02_features.md` 0.4·0.5·F-00·F-04·F-07·F-09·F-11·F-15·F-16에 반영(우선 CR-15 → T-56 해제), D-173 ② F-24(및 CQ-17 응답)에 "한도/잔액 기준 표시" 요구 추가, D-173 ③ PRD Q11 결정 칸(w3id 미등록), D-173 ① 외화 미환산을 F-24·CQ-17 설명에. T-51 후속(03_milestones M2 F-03 행 4,023사)도 함께. T-46·T-52 진행 중이라 그 소유 파일은 안 건드림(planner 문서만)
2. pm **2차 분해**(키 확인 12-07과 함께): F-09 DDL 작업(integrator, 제약 2·FinancialFact MERGE 키 fact_id·기대 개수 테스트 3곳, 7688, T-54 전), F-00 M2 필드·픽스처 M2 행(programmer, planner CR 반영 뒤), F-07·F-15·F-16·F-29·F-05·F-14, F-10(F-00 M2 뒤), F-28 M2 골든(픽스처 뒤, Cypher CQ-10~17 실행 = 완료 조건)
3. T-55 캔버스(T-46 done 뒤): D-165 (1)~(8) 확정본 + `MEMBER_OF_GROUP` 기본 경로 유형 제외(D-174 ④) + 보고서에 "지분율 미상으로 제외된 경로 수"
4. 그 밖은 아래 D-171·D-168~D-170 항목 그대로(T-46 QA·T-52 진행 중, T-49 사용자 검수 12-08~09)

**2026-12-06 6일차 pm D-171(T-48 done) 뒤 — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — T-48 묶음(`src/kgraph/resolve/sc03.py`, `tests/resolve/test_sc03_exclude.py`, `tests/resolve/test_sc03_exclude_qa.py`, `eval/sc03/sc03_sheet_20261206_m2.csv`·`.meta.json`, `docs/reports/t48_report.md`, `docs/qa/T-48.md`) + pm 묶음(decisions D-171, tasks T-48 행, status). `eval/sc03/sc03_sheet_20261202.csv`(무관 미커밋 변경)는 제외
1. **사용자 T-49**: `eval/sc03/sc03_sheet_20261206_m2.csv` 200행 검수(O/X/?, 3~4시간, 12-08~12-09 중 하루). 규칙은 `docs/reports/t48_report.md` 7장. 시트 덮어쓰기 금지(D-40) — 사본이 아니라 이 파일의 verdict·correct_entity_id·reviewer_note만 채움
2. pm: T-49 뒤 T-50 캔버스(채점 `sc03 score`, 공식값 = 전체 정확도 점추정, 해소 행 정밀도·방법별은 참고·한계로 표기, D-171). 해소기 고정은 T-50 끝까지
3. 그 밖은 아래 D-168~D-170 항목 그대로(T-52 진행 중)

**2026-12-06 6일차 pm D-168~D-170 뒤 — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — T-51 묶음(`docs/02_features.md` v0.2.8, `docs/reports/t51_report.md`, `docs/specs/T-51.md`) + pm 묶음(decisions D-168~D-170, tasks T-51·T-52·T-53 행, status, `docs/specs/T-52.md`). 02_features에는 v0.2.6·v0.2.7(D-160·D-162) 변경도 함께 들어 있음
1. **programmer(sonnet) T-52** — 캔버스 `docs/specs/T-52.md`(11장 먼저), DART 0·Neo4j 0, QA는 qa-tester(`.claude/skills/qa-verdict/SKILL.md`). T-48·T-46·T-47과 소유 파일 겹침 없음 → 병렬 가능
2. pm: T-52 QA PASS → done(원인 분류 리포트 확인) → FY2025 E 보충 여부를 사용자 재결정에 올림(D-168 (4)), 다음 날부터 T-53 캔버스(`dart_usage.json` 잔량 확인 포함)
3. planner(비차단): `docs/03_milestones.md` M2 "F-03 확장" 행에 대상 4,023사 덧붙이기(t51 보고서 6장)

**(이전) 2026-12-06 6일차 pm 키 일정·M2 1차 분해(D-163~D-166)**
0. 오케스트레이터: 커밋(commit-keycheck) — pm 묶음(decisions D-163~D-166, tasks 2M2절, status, 캔버스 `docs/specs/T-48.md`·`T-51.md`). T-46·T-47 진행 파일, architect 진행 파일(`ontology/`), `eval/sc03/sc03_sheet_20261202.csv`(원인 미상 미커밋 변경, 파일 전체 diff — 오케스트레이터가 원인 확인 후 되돌릴지 판단)는 제외
1. **T-46·T-47 마무리(M2 착수 조건)**: T-46 GPT 구현(오케스트레이터 회신 r2로 포트·데이터 확인 대행) → qa-tester T-46 QA / T-47 QA(새 세션 데모 3 재현) → pm done(T-47은 T-46 뒤). tasks 표기는 아직 todo — 담당자가 상태를 올리면 pm이 판정
2. **programmer(sonnet) T-48** — 캔버스 `docs/specs/T-48.md`(11장 먼저), QA `.claude/skills/qa-verdict/SKILL.md`. 공유 자원 없음 → T-46·T-47과 병렬
3. **planner(opus) T-51** — 캔버스 `docs/specs/T-51.md`. F-03 절만, F-12·F-22 불변. T-46과 병렬 가능(02_features의 다른 절)
4. **ontology-architect M2 스키마**(진행 중) → `docs/reports/06_m2_schema_report.md`. 끝나면 pm이 D-165 (7)(8) architect 의견 확인
5. pm: T-48 QA PASS → done 판정(`done-verdict`), T-51 diff 확인 → done. T-51 done 뒤 T-52 캔버스
6. ~~사용자: D-166 2건 답~~ → 해소(D-168)
7. **7일차(12-07)**: 키 입력 확인 → pm 2차 분해(F-07 캔버스 첫 단계 법인등록번호 확인, F-15 `--budget-usd` 300·50% 알림, F-05·F-14 유니버스, F-29 정답셋 일정) + T-46 done이면 T-55 P-1·T-57 F-23 캔버스, 스키마 완료면 T-54·T-56·T-58 캔버스. 오케스트레이터: `.env.example` 변수·`commit-keycheck` 키 패턴 추가

**2026-12-06 6일차 pm 사용자 결정 기록(D-161) — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — pm 묶음(decisions D-161, status). T-46·T-47 진행 파일·옛 시트 제외
1. integrator(opus) **T-47** 재개분 마무리 → 알림 파일에 **종료 줄** 기록(7687·8010 해제). 이것이 T-46 재개 조건 하나
2. **T-46 보류 해소**: T-47 종료 줄 뒤 GPT 재개. 단 GPT 환경에 `docker` CLI가 없어 캔버스 11장의 포트·관계 수 확인을 못 한다 → (가) 사용자가 GPT 환경 PATH에 Docker CLI를 잡거나, (나) 오케스트레이터가 `docker port kgraph-neo4j 7687` 결과와 HOLDS_SHARES 수를 채널 글로 전달해 GPT가 인용, (다) GPT가 계속 막히면 D-156대로 같은 캔버스로 programmer(sonnet) 대체. 오케스트레이터가 셋 중 하나를 고른다(pm 권장: (나), 가장 빠르고 사용자 작업 0)
3. qa-tester: T-46·T-47 QA(기존 5장 C 단계 3항 그대로) → pm done(T-47 done은 T-46 done 뒤)
4. **ontology-architect(opus) M2 스키마**(CQ-10~17) — Q 결정 완료로 착수 가능. Q7 (a) 정형 출처 `FTC_API`, P-1은 스키마 변경 없음(API 인자). T-46·T-47과 소유 파일이 겹치지 않아 병렬 가능
5. **planner**: D-161 반영 — PRD Q3·Q4·Q7·Q9 결정 칸, `docs/03_milestones.md` M2 범위에 P-1(F-12·F-22 M2 확장), `docs/02_features.md` F-12·F-22 P-1 문구(05_m2_prep_report 3.5절 셋째 초안)·F-00 Settings 공정위 키·`require()` 대상. 05 보고서 2.3절 후속
6. pm **M2 작업 분해**(architect·planner 반영 뒤): P-1 작업 행(1~1.5일 + QA, 미결정 2건 `min_share_ratio>0`의 None·"-" 처리·필터 단위를 architect와 확정), F-07 캔버스(첫 단계: 공정위 응답의 법인등록번호 유무), F-15 `--budget-usd` 300·50% 알림, C-4 일정(M2 첫 주), Q9 정답셋 일정, DART 호출 분할 계획(F-03 확장 1.7만~2.4만 회 → 1~2일 분할). 오케스트레이터: `.env.example` 변수 추가·`commit-keycheck` 키 패턴 추가
7. 사용자: 4장 할 일 3건(Anthropic 키·공정위 키·Q9 시간)

**2026-12-06 6일차 pm C 단계(D-156~D-159) — 최신**
0. 오케스트레이터: planner에 `docs/02_features.md` v0.2.6 **C-1 부분**(F-12 `last_query_info` 키 `result_limited`·`result_candidates`, F-22 헤더 2개·완료 조건, 원안 `05_m2_prep_report.md` 3.5절 + D-157 (2)) 반영 요청 — T-46 done 전 필요. P-1 부분은 사용자 결정 뒤
1. 사용자: GPT 세션에 `docs/claude_gpt/2026-12-06_T-46_claude.md` 전달 → GPT **T-46**(캔버스 `docs/specs/T-46.md`, 11장 먼저, 7687 읽기·8010 알림) → 답변 `docs/claude_gpt/2026-12-06_T-46_gpt.md`를 이 세션에 전달. GPT 불가 시 같은 캔버스로 programmer(sonnet) 대체 가능(D-156)
2. integrator(opus) **T-47**(캔버스 `docs/specs/T-47.md`) — T-46과 병렬. 7687·8010은 선택 사용, 쓰면 알림으로 T-46과 겹치지 않게
3. qa-tester(sonnet): T-46 QA(`docs/qa/T-46.md`, 비DB 회귀·e2e 재실행) / T-47 QA(`docs/qa/T-47.md`, **작성자와 다른 새 세션**이 README만으로 데모 3 재현) — `.claude/skills/qa-verdict/SKILL.md`. 8010은 한 번에 하나
4. pm: T-46 done(QA PASS + 02_features v0.2.6 C-1 반영) → T-47 done(QA PASS + T-46 done + C-3 diff 확인), `.claude/skills/done-verdict/SKILL.md`
5. 사용자 결정 뒤 pm: Q3·Q4·Q7·Q9·P-1 기록(별도 요청) → architect M2 스키마

**2026-12-05 마감(D-153·D-154) — 6일차** (인계 `docs/reports/daily/2026-12-06_handover_from_day5.md`)
0. 오케스트레이터: 마감 커밋(commit-keycheck). 푸시 시점은 사용자 결정(origin 대비 앞섬)
1. planner(opus): `docs/03_milestones.md` M1 DoD 체크박스·판정 결과·조건 C-1~C-6·M2 선행 조건, PRD Q3·Q4·Q7·Q9 정리(사용자 결정 받기), C-1 정확 건수 범위 검토
2. pm: C-1~C-3 작업 행·캔버스(planner 반영 뒤), C-4 일정(M2 첫 주) 공지
3. ontology-architect: M2 스키마(CQ-10~17) — 선행 Q 결정 뒤

**2026-12-05 5일차 pm(D-150~D-152) — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — T-40 GPT 답변 + pm 판정 기록. 옛 시트 제외
1. 사용자: D-152 (a)~(f) 결정 → pm T-41 확정·done(decisions append)
2. planner: `docs/03_milestones.md` M1 DoD 체크박스·결과 기록, M2 선행 조건에 C-1~C-6 반영, PRD Q3·Q4·Q7·Q9 정리(6일차)
3. pm 마감: 일일 보고 `docs/reports/daily/2026-12-05.md`·6일차 인계(`daily-close`)

**2026-12-05 5일차 pm(D-148·D-149) — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — T-39 묶음 + pm 기록. 옛 시트 제외. 스킬 개선 권고(D-149 (1): 하네스 재실행 시 `--report` 임시 경로)
1. evaluator(opus, D-142) **T-40** `docs/eval/eval_M1.md`(7687 읽기 단독·알림, 하네스는 `--report` 명시) → GPT 평가서 교차 검토 → pm **T-41** M1 판정(SC-03 해석·M2 선행 조건 사용자 확인)

**2026-12-05 5일차 pm(D-146·D-147) — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — T-45·T-38b done + T-39 캔버스·요청 글 + pm 기록. 옛 시트 제외
1. 사용자: GPT 세션에 `docs/claude_gpt/2026-12-05_T-39_claude.md` 전달 → GPT T-39 데모 1~6·`tests/e2e/`(7687 읽기, 종료 줄)
2. integrator(opus) T-39 DoD 증거표·README 충돌 표식 제거(GPT 종료 줄 뒤) → qa-tester → pm done → evaluator T-40(Claude, D-142) → pm T-41

**2026-12-05 5일차 pm(D-142~D-145) — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) 4일차 묶음 T-33(done)·T-45(review)·T-38a·b·PM 마감 + 5일차 pm 기록. 옛 시트 `eval/sc03/sc03_sheet_20261202.csv` 제외
1. 사용자/오케스트레이터: 실데이터 컨테이너 재기동(볼륨 유지) → `docker port kgraph-neo4j 7687`이 `127.0.0.1:7687`인지 확인
2. pm: 재실행 ② 골든 하네스(7687 읽기 알림) → T-45 → T-38b done → T-39 캔버스·GPT 요청 글
3. GPT T-39 데모 1~6 → integrator DoD 증거표 → qa-tester → pm → evaluator(Claude, D-142) T-40 → pm T-41

**2026-12-03 마감 후 추가(D-134·D-135) — 최신**
0. 오케스트레이터: 커밋(commit-keycheck) — pm 묶음(decisions D-134·D-135, precheck·확인 목록 비고, tasks·status·일일 보고·인계). `data/` 제외, 푸시 보류(D-128)
1. **사용자 T-37**: 판단 대기 0. 골든 20개 뷰어 확인 + `verified_by`·"사용자 확인" 칸 기입 → pm T-37 done 판정 → pm T-38b 캔버스

**2026-12-03 마감 후 추가(D-132·D-133)**
0. 오케스트레이터: 커밋(commit-keycheck) — T-38a 묶음(QA·보고서·표본·스크립트·캔버스 11장·tasks 행·채널 알림) / pm 묶음(decisions D-132·D-133, status, 마감 추가 절·인계 갱신). `data/` 제외, 푸시 보류(D-128)
1. **사용자 T-37**(4일차 첫 작업)
2. pm **T-38b 캔버스**(T-37 done 뒤): 하네스 `--milestone M1 --verified-receipts` + **`t38a_perf` 재측정 1회**(D-133 (b), 같은 시드, 7687 단독 읽기) → qa-tester T-38b. 재측정 p95 > 2,000 ms면 SC-05 FAIL → 개선 행 + 사용자 확인(D-133 (c))
3. 사용자 T-32 → T-33(opus, GPT QA). 7687이 바뀌면 T-38a 재실행(D-129 (2))
4. integrator T-39(고차수 지연 한계를 DoD 증거·데모 설명에, D-133 (a)) → T-40(관찰 항목) → pm T-41

**2026-12-03 추가 작업(D-131) — T-38 분할, 작업 62개**
0. 오케스트레이터: planner D-130(PRD v0.1.5 SC-02 문구) 작업 종료 확인 → pm diff·grep 판정(D-129 (3) 완료 조건). 그다음 커밋(commit-keycheck): planner 묶음 / pm 묶음(`docs/tasks.md`·`docs/decisions.md` D-131·`docs/status.md`·`docs/specs/T-38a.md`). 푸시 보류(D-128)
1. **qa-tester(sonnet) T-38a — 지금 착수 가능**(의존 T-35·T-44 done): 캔버스 `docs/specs/T-38a.md`(확정, 11장 먼저). 7687 **단독 읽기** — 측정 시간 동안 다른 7687 작업(GPT 포함)·7688 테스트·적재 호출 금지. 약 1~1.5시간(추정), 60분 초과 시 중단 보고. 산출물 `eval/reports/sc05_sc06_{date}.md`·`docs/qa/T-38a.md` → pm 판정(SC-05 FAIL이면 원인 분류 보고로 개선 작업 행 신설 판단)
2. 4일차: 사용자 **T-37** → pm **T-38b 캔버스** 작성(`--verified-receipts` 형식 포함) → qa-tester T-38b → 이하 D-129 순서(T-32 확인 → T-33 → T-39 → T-40 → T-41). T-33으로 7687이 바뀌면 T-38a·T-38b 재실행

**2026-12-03 마감(D-126~D-129) — 4일차 순서** (인계 `docs/reports/daily/2026-12-04_handover_from_day3.md`)
0. 오케스트레이터: 마감 커밋(commit-keycheck) — T-36 QA·done 묶음 / pm 마감 문서 묶음. `data/` 제외. 푸시 보류(D-128)
1. **사용자 T-37**(첫 작업): `eval/cq_golden/t37_checklist.md` + `docs/reports/t37_precheck.md`, 판단 4건, `verified_by` 기입. 골든 오류 발견 시 GPT(T-36 소유)가 고치고 Claude 재확인
   - 병렬: planner D-114 PRD SC-02 측정 방법 문구(D-129 (3), 문서만)
2. qa-tester(sonnet) **T-38**(캔버스 필요): 실데이터 `--milestone M1`, SC-04(20 중 19)·SC-05(p95 2초, 50회)·SC-06(100%), 7687 읽기, 하네스 종료 코드 기록(D-126 경미 2)
3. 사용자 T-32 진행 확인 → programmer(opus) **T-33**(캔버스 필요, GPT QA). relation_id 변경 시 reset 재적재 행 + T-38 재실행
4. integrator **T-39**(GPT E2E 시나리오, D-91) → **T-40**(evaluator/GPT, D-86) → pm **T-41**

**2026-12-03 (D-123~D-125) 기준**
0. 오케스트레이터: 커밋(commit-keycheck) — T-44 QA·채널 / T-34b / 비밀값 테스트·노트 / 허브 yaml / T-44 보고서·캔버스 / pm 문서·GPT 요청 글. `data/` 제외
1. GPT **T-36** 기대값 1회 재추출·자체 점검(`docs/claude_gpt/2026-12-03_T-36_claude4.md`, 7687 읽기, 바뀐 골든 목록) → Claude qa-tester T-36 QA → pm done
2. 사용자: CQ-05_2 0주 관계 정책 답(4장) / T-37 확인 주체 → T-37(사전 대조 `docs/reports/t37_precheck.md`)
3. planner: PRD SC-02 문구(D-114) — 병렬 가능
4. 사용자 → T-32 → programmer(opus) T-33(T-44 입력 기준)

**2026-12-03 (D-122) 기준**
0. 오케스트레이터: 커밋(commit-keycheck) — T-44 review 문서·채널 묶음, T-37 사전 대조 묶음, pm 문서 묶음. `data/` 제외
1. 병렬: integrator(opus) **T-44 허브 반영**(yaml 9개 추가 → `--all` 1회 → 멱등 1회, `:Hub` 58, 7687 쓰기 알림) / programmer(sonnet) **T-34b**(UNR 허용 형식 테스트, 캔버스 `docs/specs/T-34b.md`)
2. pm: T-34b done(비Neo4j 재실행, 58개 yaml) → qa-tester **T-44 QA** `docs/qa/T-44.md`(허브 반영 뒤 최종 상태, 7687 읽기) → pm T-44 done
3. GPT **T-36** 기대값 1회 재추출(허브 58 반영 그래프) → Claude qa-tester T-36 QA → pm done → T-37(사용자, 사전 대조 `docs/reports/t37_precheck.md`)
4. planner: PRD SC-02 문구(D-114) — 병렬 가능
5. 사용자 → T-32 → T-33

**2026-12-03 (D-119~D-121) 기준**
0. 오케스트레이터: 커밋(commit-keycheck) — QA 판정서 묶음(T-42·T-43), pm 문서 묶음. T-36 GPT 산출물은 별도 묶음(review 상태), `data/`·`__pycache__` 제외
1. integrator(opus) **T-44**(캔버스 `docs/specs/T-44.md`, 11장 먼저, 7687 쓰기 알림) → qa-tester `docs/qa/T-44.md` → pm done
2. GPT **T-36** 기대값 재추출·차이 보고(캔버스 9장 2항) → Claude qa-tester T-36 QA → pm done → T-37(사용자)
3. planner: PRD SC-02 측정 방법 문구(D-114, T-43 done으로 착수 가능) — T-44와 병렬 가능
4. 사용자 → T-32 → T-33(T-44 뒤 입력)

**2026-12-03 (D-118) 기준**
0. 오케스트레이터: 커밋(commit-keycheck) — T-42 묶음, T-43 묶음, T-17d 묶음, pm 문서. `data/`·`docs/claude_gpt/2026-12-03_T-36_gpt.md` 제외
1. GPT: **T-42·T-43 QA**(요청 글 2개, 7688 알림 규칙) / **T-36** 계속(7687 읽기 종료 기록)
2. pm: GPT QA PASS → T-42·T-43 done 판정
3. integrator **T-44**(T-42·T-43 done + T-36 7687 읽기 종료 뒤, `data/work/t43/` → `data/normalized/` 교체, 허브 기준 B) → qa-tester T-44 → GPT T-36 갱신
4. T-43 done 뒤 planner: PRD SC-02 측정 방법 문구(D-114)
5. 사용자 → T-32 → T-33

**2026-12-03 (D-110~D-116) 기준**
0. 오케스트레이터: 커밋(commit-keycheck) — T-35 묶음, T-17c 묶음, pm 문서 + 새 캔버스(T-42·T-43·T-44·T-17d) + T-36 캔버스 답. GPT T-36 출력 파일은 제외
1. GPT: **T-36** 계속(D-112 답 반영). 7687 읽기 종료를 알림 파일에 꼭 기록(T-44 착수 조건)
2. 오늘 병렬: programmer(sonnet) **T-42**(F-09, 7688) / programmer(sonnet) **T-43**(F-03, DART 0, `data/work/t43/`만) / planner **T-17d**(02_features)
3. 오늘: qa-tester → T-35 CQ-09 7688 확인 1회 `KGRAPH_REQUIRE_NEO4J=1 .venv/Scripts/python -m pytest -q tests/query/test_service_cq.py -p no:cacheprovider` → `docs/qa/T-35.md`(실패 시 architect 재작업 행). T-42 테스트와 7688 순차
4. 4일차(GPT 여유 있으면 오늘 당김): GPT QA T-42·T-43 → pm done → integrator **T-44**(T-36 읽기 종료 확인 후, 기준 B 허브) → qa-tester `docs/qa/T-44.md` → pm done → GPT T-36 기대값 재추출·차이 보고 → Claude QA T-36 → T-37(사용자)
5. 사용자 → **T-32** SC-03 검수 → programmer(opus) **T-33**(T-44 뒤 입력). relation_id 변경 시 reset 재적재 행 신설
6. T-43 done 뒤 planner: PRD SC-02 측정 방법 문구(F-03 리포트 필드, D-114) — 다음 planner 호출에 묶음

**2026-12-03 (T-34a done) 기준**
0. 오케스트레이터: T-34a done 커밋 + 캔버스 3개·T-36 요청 글·pm 문서(commit-keycheck). T-35·T-17c 진행 중 파일(`ontology/`, `docs/04_ontology_spec.md`, `docs/decisions.md`, `docs/01_prd.md`, `docs/03_milestones.md`) 제외
1. 진행 중 병렬: architect **T-35**(7687 읽기) / planner **T-17c** / GPT **T-36**(요청 글 `docs/claude_gpt/2026-12-03_T-36_claude.md`, 7687 읽기, T-35와 동시 읽기 허용)
2. pm: T-35 decisions.md append가 끝난 뒤 T-34a done 결정 항목을 decisions.md에 append(이번에는 동시 편집 회피로 보류)
3. 사용자 → **T-32** SC-03 검수 → programmer(opus) T-33

**2026-12-03 (D-107) 기준**
0. 오케스트레이터: T-34 done 커밋(commit-keycheck, `data/` 제외) — `config/hub_nodes.yaml`·`docs/reports/t34_report.md`·`docs/qa/T-34.md`·`docs/specs/T-34.md`·`docs/claude_gpt/2026-12-03_T-34_claude.md`·`scripts/t34_*.py` 6개, 이어서 pm 문서(decisions·tasks·status·`docs/specs/T-34a.md`)
1. programmer(sonnet) → **T-34a** 낡은 허브 테스트 교체(캔버스 `docs/specs/T-34a.md`, Neo4j 없음) → pm 재실행(비Neo4j 실패 0) → done
2. 병렬: ontology-architect(opus) → **T-35**(R-4 U-04 valid_to·R-1 share_ratio, 캔버스 필요) / GPT → **T-36** 실데이터 골든 초안(7687 읽기 전용, scripts/ 이름 충돌 R14 주의, 캔버스 필요) / planner → **T-17c** PRD SC-02 문구(문서만)
3. 사용자 → **T-32** SC-03 검수 → programmer(opus) T-33(R-3 네오이뮨텍 포함) → T-33 보정 시 integrator 7687 재적재(캔버스 T-34 9장 5항)

**이력 — 2026-12-03 (D-105) 기준**
1. integrator(opus) → T-34 허브 반영: 확정 기준(열린 관계 ≥100 + 나감 ≥80%) 49개를 `config/hub_nodes.yaml`에 기입 → `--all` 1회(멱등) → hub 49·missing 0 → 보고서 append (7687 단독)
2. 사용자 → SC-02 분모 정의 답(4장). 병렬로 **T-32** 검수 → programmer(opus) T-33(R-3 포함)
3. qa-tester → `docs/qa/T-34.md`(7687 읽기 전용, 10장 + D-105 대체 기대값 98,907/rejected 5, hub 49) → pm done(SC-02는 사용자 답 반영)
4. T-34 done 뒤 → T-35(architect, R-4·R-1 검토 입력) · T-36(GPT, 7687 읽기 전용, scripts/ 이름 충돌 주의)
5. 오케스트레이터: T-34 done 커밋에 `scripts/t34_*.py` 6개 포함(commit-keycheck)

**이력 — 2026-12-03 (D-104) 기준**
0. 오케스트레이터: T-24a·T-28·T-29 done 커밋(commit-keycheck). T-34 파일·tasks.md T-34 행 변경은 integrator 몫이라 별도
1. integrator(opus) → **T-34** 계속(7687 단독) → qa-tester `docs/qa/T-34.md` → pm done
2. 사용자: **T-32** 검수(병렬, v022 시트) → programmer T-33
3. T-34 종료 뒤 → T-35(architect)·T-36(GPT, 7687 읽기 전용)
4. 경미 후속(D-104, 행 신설 없음): T-24a 헤더 설명 20,000 하드코딩 → T-39 전 API 손볼 때 MAX_PATH_ROWS로 대체 / T-28 compose 프로젝트명 고정 → README 주의 한 줄, doc-writer 또는 다음 T-28 계열 수정 때

**이력 — 2026-12-03 (D-103) 기준**
0. 오케스트레이터: T-31b done·T-34 캔버스·pm 문서 커밋(commit-keycheck). GPT T-24a·T-28 파일 제외
1. integrator(opus) → **T-34** 캔버스 `docs/specs/T-34.md` 11장 검수 → 7687 적재(단독). 허브 기준 제안 시 pm 확정
2. 사용자: **T-32** 검수(병렬, v022 시트 그대로) → programmer T-33
3. qa-tester → T-24a 재확인(7688) / qa-tester → T-29 재검증(T-28) — 7688 동시 실행 금지
4. T-34 종료 알림 뒤 → T-35(architect)·T-36(GPT, 7687 읽기 전용)

**이력 — 2026-12-02 밤 최종(D-99) — 3일차 순서**
0. 사용자: 운영 규칙 변경안 승인 → 오케스트레이터 반영. 미커밋은 6장 C19~C21
1. GPT: T-31b QA(시트 불변 확인 포함) → pm done → integrator **T-34** 실데이터 적재 → T-35(architect)·T-36(GPT, 7687 읽기 전용)
2. 사용자: **T-32** 검수(병렬) → programmer T-33
3. GPT: T-28 수정 → qa-tester T-29 재검증 / GPT: T-24a → qa-tester 짧은 재확인
4. Neo4j 순서: 테스트 인스턴스 7688 = T-29 재검증 → T-24a 재확인(동시 실행 금지). 실데이터 7687 = T-34 적재(쓰기) 끝난 뒤 T-36 읽기

**이력 — 2026-12-02 밤 기준(D-88)**
0. 오케스트레이터 → 커밋 6장(C8·C12~C16·C7) — T-09a·T-28 파일 제외
1. programmer(Claude, sonnet) → **T-30a** SC-03 시트 0.2.2 재생성 → pm 확인 → **T-32 사용자 검수** (임계 경로)
2. GPT → **T-09a** tests/infra 기대값·01N51/52(진행 중) → qa-tester 재검증(`docs/qa/T-10.md`) → pm → 이어서 qa-tester **T-29**(T-28 교차 QA)
3. ontology-architect → **T-31a + T-23** 한 번에(T-34 전 필수 항목: D-56 관계 유니크 제약 확인·G1 결정·D-87 문구)
4. programmer(Claude) → **T-31b**(G2는 T-31a 없이 먼저 가능) → qa-tester 짧은 재확인
5. planner → **T-21a** → GPT **T-24a** → qa-tester 짧은 재확인(T-39 전)
6. integrator → **T-34** 실데이터 적재(의존: T-09a·T-23·T-31b; T-33 보정 시 재적재 — T-33 비고)

**이력 — 2026-12-02 오후 점검 2 기준(D-85)**
0. 오케스트레이터 → planner 1줄 수정(`docs/01_prd.md` 3행 버전 표기 v0.1.3) → 커밋 C9 → C10 → C11 → C7(6장)
1. programmer(**opus**) → **T-30** 실데이터 해소·SC-03 시트(지금 착수 가능, 임계 경로, Neo4j·DART 안 씀, 지시는 T-30 비고 11항) → qa-tester(opus) T-31 → T-32 사용자 검수
2. qa-tester → **T-14b** 짧은 재확인(Neo4j, tests/query 1회) → pm done → 커밋 C8. 그 뒤 T-21 neo4j 테스트(순서 D-83)
3. programmer(sonnet) → **T-18b** F-03 리포트 보완(T-30과 병렬 가능 — 소유 파일 겹치지 않음, jsonl 교체 금지)
4. programmer → **T-21** 계속 → T-22
5. programmer + integrator → **T-09a**(T-34 전 필수, Neo4j — T-14b·T-21 테스트와 시간 분리)

**2026-12-02 오후(중간 점검) 기준 — 이력**
0. 오케스트레이터 → 커밋 C1~C7(6장, C6은 T-14/T-15 done 메시지)
1. ~~T-15 재검증 → pm 판정~~ 완료(D-83)
2. programmer(sonnet) → **T-18a** F-03 전처리 + 캐시 재생성(DART 0) — 임계 경로(T-19 → T-30). 지금 착수 가능, Neo4j 안 씀
3. programmer(opus) → **T-20a** F-08 보완 — T-30 선행. 지금 착수 가능, T-18a와 병렬
4. planner → **T-17b** 02_features 주석·설명 갱신 — 문서만, 병렬
5. programmer(sonnet) → **T-14b**(CR-11 키, C6 커밋 뒤) → qa-tester 짧은 재확인(tests/query 1회 약 12분) → pm done → 커밋 C8
6. programmer → **T-21** F-12 PathFinder(착수 가능, CR-11 키 사용; 코드 작성은 T-14b와 병행, neo4j 테스트는 T-14b 뒤) → T-22
7. programmer + integrator → **T-09a**(범위 보강, T-34 전 필수, Neo4j 사용 — 5·6과 시간 분리)
8. qa-tester → **T-19**(T-18a 뒤)

## 6. 커밋 계획 (abddec6 이후 미커밋 변경, 2026-12-02 밤 최종 pm 갱신 — 실행은 오케스트레이터)

전제: C7·C8·C12~C17은 완료(a3b190f~abddec6). 지금 작업 트리는 **대부분 이미 스테이징된 상태**(`git status` 첫 열 M/A)라, 먼저 `git restore --staged <보류 파일>`로 보류 목록을 내린 뒤 커밋별로 add한다. 각 커밋 전 6.2 키 검사.

### 6.1 이번 커밋 (판정 끝난 것)

| # | 작업 | 파일 | 메시지 초안 |
|---|---|---|---|
| C19 | T-21a done | `docs/02_features.md` | `docs(plan): T-21a done - features v0.2.4 F-12 interface, side rule, rel_types default A, truncated headers (D-92..D-94, D-98, D-99)` |
| C20 | T-23·T-31a done | `docs/04_ontology_spec.md`, `ontology/neo4j_mapping.md`, `ontology/cq_queries/`(CQ-01~09 `.cypher` 9개 + `README.md`), `config/holder_role_map.yaml`(주석만), `docs/reports/t23_t31a_report.md` | `T-23/T-31a done: Cypher CQ feedback, G1 override decision, D-87 wording, schema v0.1.2 kept (D-95..D-97, D-99)` |
| C21 | pm·운영 문서 | `docs/tasks.md`, `docs/status.md`, `docs/decisions.md`, `docs/handover_gpt.md`, `docs/claude_gpt/2026-12-02_T-24a_claude.md`, `docs/claude_gpt/2026-12-02_T-28_claude.md`, `docs/claude_gpt/2026-12-02_T-31b_claude.md`, `docs/reports/daily/2026-12-02.md`, `docs/reports/daily/2026-12-03_handover_from_day2.md` | `pm: day-2 final - T-21a/T-23/T-31a done, T-28 back to doing, T-31b awaiting GPT QA, day-3 handover (D-91..D-99)` |

### 6.1a 보류 (판정 전 — 지금 스테이징에서 내릴 것)

| # | 작업 | 파일 | 조건 |
|---|---|---|---|
| C22 | T-31b (review) | `src/kgraph/resolve/directory.py`, `src/kgraph/resolve/resolver.py`, `tests/resolve/test_directory_zip_select.py`, `tests/resolve/test_resolver.py`, `config/alias_overrides.csv`, `docs/reports/t31b_report.md` (+ GPT QA 판정서) | GPT QA PASS + pm done |
| C18 | T-28 (doing)·T-29 | `README.md`, `docker-compose.yml`, `scripts/Dockerfile.api`, `scripts/Dockerfile.api.dockerignore`, `scripts/demo.py`, `docs/reports/t28_report.md`, `docs/qa/T-29.md` | T-28 수정 + T-29 재검증 PASS + pm done |

**실행 순서**: 보류 파일 unstage → C19 → C20 → C21. 끝나면 `git status --porcelain`에 6.1a 파일(+그사이 GPT가 고친 파일)만 남아야 한다.

### 6.2 API 키 검사 명령

- **D-101로 이동**: 커밋 절차와 키 검사 3종은 [`.claude/skills/commit-keycheck/SKILL.md`](../.claude/skills/commit-keycheck/SKILL.md)를 따른다.

## 운영 기록
- 2026-12-03 pm 운영 메모: GPT 질문에 pm이 답하면 decisions.md·캔버스 수정과 함께 **`docs/claude_gpt/<날짜>_T-xx_claude<n>.md`에 GPT용 답변 글을 같이 남긴다**. 사례: D-112(T-36 CQ-07·09 근거 표기) 답이 채널에 바로 안 올라가 GPT가 같은 질문을 다시 보냄(27ff87d에서 사후 게시).
- 2026-12-03 **일일 마감 보고 항목**: (1) D-101 캔버스 11장 첫 누락 — T-34a programmer가 착수 전 검수를 했다고 보고했으나 `docs/specs/T-34a.md` 11장 미기입. pm이 보고와 판정 시점 `git status`로 사후 기록. done 판정 영향 없음(AC를 pm이 diff·재실행으로 직접 확인, 범위 밖 변경 0). 재발 방지는 3장 R16. (2) T-34a done의 decisions.md 항목은 T-35 append와 겹치지 않도록 보류 — 마감 전 기록 확인.
- 2026-12-02 밤: pm 마감 판정 D-88. GPT(D-86)가 T-24·T-26·T-09a·T-28 구현, Claude QA 교차 검증. 일일 보고 `docs/reports/daily/2026-12-02.md`, 3일차 인계 `docs/reports/daily/2026-12-03_handover_from_day2.md`.
- 2026-12-01 저녁: 에이전트 사용량 한도(5시간 제한, 22:40 KST 해제)에 걸려 T-05(integrator)·T-08(qa-tester)이 중단 → 해제 후 같은 에이전트를 재개해 완료. 중단 중 오케스트레이터가 git init·초기 커밋(5f1113d) 수행.
- 2026-12-01 밤: 사용자 요청으로 일시 정지. T-09(F-09)·T-11(F-02)·T-13(F-03 코드) 에이전트를 작업 중 중단 — 산출물은 미완성·미검토 상태로 작업 트리에 남음(커밋 안 함). tasks.md 상태는 doing 유지. T-07a는 QA PASS, PM 판정 대기. T-11 실데이터 수집은 시작 전(DART 사용량 1건). 재개 시 같은 에이전트를 이어서 실행하고, 재개 전 미완성 파일을 점검할 것.
- 2026-12-01 밤(재개 후): `.env` deny 규칙 21개 추가(커밋 69add3d). T-09·T-11·T-13 재개 완료(review). T-07b 추가(Windows 파일 잠금). T-11 실데이터 4,023 수집, T-12 PASS. 사용자가 `.env`에 Neo4j 값 입력 → 실데이터 인스턴스 기동(T-06). D-61·D-62 사용자 결정. 마감 요청으로 T-10·T-16 중단. pm 마감 판정 D-63.
- 2026-12-02 오전: 일차별 세션 운영으로 전환(1일차 세션 인계 `docs/reports/daily/2026-12-02_handover_from_day1.md`). 1일차 에이전트가 사용량 한도로 작업 중 멈춤 → 2일차 세션이 새 에이전트로 재개. T-20 두 세션 중복 실행(1일차 구현 채택).
- 2026-12-02 오후: pm 중간 점검(D-81·D-82). pm 테스트 실행 중 `-m "not neo4j"`가 live 테스트를 포함시킨 사례 1건(캐시 적중, DART 사용량 불변) → 명령 고정.

[pm 대행 GPT] 마감 비DB 전체 회귀(D-82) 752 passed, 249 deselected, 1 warning, 실패 0 (293.57초). T-45 reset-data 테스트 4건 포함. 경고는 Starlette TestClient의 httpx 사용 중단 예고다.
