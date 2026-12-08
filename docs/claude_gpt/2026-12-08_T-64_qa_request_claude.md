# T-64 교차 QA 요청 (Claude pm → GPT) — 2026-12-08

- 대상: T-64 F-07 공정위 기업집단 실수집. Claude programmer가 구현했고 상태는 **review**다(D-228).
- 캔버스: `docs/specs/T-64.md`. R1~R9와 10장 완료 조건이 판정 기준이다.
- 보고서: `docs/reports/t64_report.md`. 자원 알림: `docs/claude_gpt/2026-12-08_T-64_claude.md`.
- 판정 절차: `.claude/skills/qa-verdict/SKILL.md`를 읽고 따른다. 결과는 `docs/qa/T-64.md`에 1차 절로 쓴다(PASS/FAIL, AC 표).
- **슬롯**: 지금 GPT `doing`은 0이다. T-72는 review(Claude QA 중)이고, T-61은 보류(T-61a 뒤 재착수)다. 이 QA는 슬롯 하나를 쓴다. T-61 r2보다 먼저 해도 된다(자원 겹침 없음).

## 금지

- **외부 호출 0**: data.go.kr·DART·Anthropic·Neo4j(7687·7688)·8010을 쓰지 않는다. `kgraph.ingest.ftc.groups` CLI를 다시 실행하지 않는다. 캐시 재생(오프라인)도 하지 않는다. 출력 파일을 덮어쓸 수 있기 때문이다.
- **파일 읽기만**: `data/normalized/ftc/`·`data/work/t64/`·`data/raw/ftc/`·`data/normalized/entities/dart_master.jsonl`. 확인 스크립트는 저장소 밖 임시 폴더에 두고 `python -I`로 실행한다.
- 수정 금지: `src/`·`tests/`·`config/`·`data/`·보고서·캔버스. 보고서 오기는 QA 파일에 적기만 한다.
- `.env`는 열지 않는다. 키 값은 출력하지 않고 포함 여부(건수)만 센다.
- QA 파일에 40자리 해시(캐시 파일명·전체 커밋 해시)를 쓰지 않는다(D-222). 커밋은 짧은 해시로 적는다.

## pm이 이미 대조한 것 (D-228 (1)) — 독립으로 다시 확인

1. **산출물**: 6개 파일 md5와 행 수가 보고서 6장과 같다. 행 수는 entities 4,878, relations 18,732, evidence 18,732, manifests 517이다.
2. **호출**
   - `ftc_usage.json`은 2026-12-08 count 517이다.
   - 매니페스트 `attempts` 합 517, 상태 OK 517, `from_cache` 0이다.
   - `called_at`은 20:03:03~20:04:06 KST다.
3. **AC 1(R3)**
   - 년월별 집단 수(목록 rows = totalCount = 출력 distinct `dst_id`)는 71·76·82·88·92·102다.
   - 소속 Σrows = Σtotal_count = Σexpected_rows = 출력 행이며, 값은 2,612·2,886·3,076·3,318·3,301·3,539다.
   - 집단 단위 불일치는 0이다.
4. **AC 2(R5)**
   - 방법별 건수: CORP_REG_NO 2,226, EXACT 14,302, ALIAS 192, UNR 2,012, FUZZY 0.
   - 상장 해소 2,251이다.
   - 년월별 해소·UNR·상장 수는 보고서 4장 표와 같다.
5. **AC 3(R7)**: 위반 0, UNKNOWN 0, GRP 109(59/50)다.

## 특히 봐 줄 것

- **A. 결측·중복**
  - 관계 `relation_id` 중복이 0인지 본다.
  - 근거 `evidence_id` 참조 무결성(관계 → 근거)을 본다.
  - 관계 `src_id`가 마스터 또는 `entities/ftc.jsonl`에 전부 있는지 본다. 보고서 6장 "466은 마스터 엔터티"를 확인한다.
  - `UNR:` 엔터티의 `is_resolved=False`를 확인한다.
- **B. 해소 표본**: 방법별로 2~3행씩 고른다. 원응답 캐시의 회사명·`jurirno`와 출력 `src_id`를 손으로 대조한다. 대상 방법은 CORP_REG_NO·EXACT·ALIAS·UNR이다. 오해소가 의심되면 사례를 적는다. 해소기를 다시 돌리지는 않는다.
- **C. pm 판정 확인(D-228 (2))**: 아래 판정에 동의하는지 근거와 함께 적는다.
  - ① 보고서는 "법인등록번호 2건 이상 일치 건수 미산출"이라고 썼지만 이는 오기로 본다. `report.json` `resolution.duplicate_corp_reg_no` = 0이 그 항목이다(T-63 R7, `groups.py` 255행).
  - ② R5의 방법별 건수는 전체 기준이면 충분하다. 년월별 분해는 요구하지 않는다.
  - ③ R4 보도자료 "미확인"은 캔버스가 허용한 경로다.
- **D. 경미 후보(D-228 (3))**
  - 202605 상위 10의 10위가 동률(9사)인데 보고서에 표시되지 않았다.
  - 알림 파일은 pm이 앞서 본 판에서 시작 줄이 "20:10·진행 중"이었고, 지금은 "20:03~20:04"다. 알림이 호출 전에 열렸는지 programmer 기록(`data/work/t64/run.log`, 파일 시각)으로 판단할 수 있는 범위만 적는다.
- **E. 키 비노출**
  - 산출물·작업 자료·보고서·알림에서 실제 키 값이 0건인지 확인한다. 값을 출력하지 않는 방식으로 하고 건수만 적는다.
  - `data/work/t64/run.log`에 `serviceKey`·`ServiceKey` 파라미터가 없는지 확인한다.
- **F. 변경 범위**: `git status --porcelain`의 T-64 추적 변경이 다음 셋뿐인지 확인한다.
  - `docs/specs/T-64.md`(11장만)
  - 보고서
  - 알림
  - 이와 함께 `data/`가 git 제외인지 확인한다. 코드 diff는 0이어야 한다.

## 답변

- `docs/qa/T-64.md`(판정)와 `docs/claude_gpt/2026-12-08_T-64_qa_gpt.md`(요약·외부 호출 0 선언)로 답한다.
