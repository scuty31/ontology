---
name: done-verdict
description: pm의 작업 done 판정 절차. QA PASS 확인, AC별 증거, pm 직접 재실행, 변경 파일이 캔버스 소유 범위 안인지, decisions·tasks·status 갱신, 커밋 묶음 출력까지. 반려 상한(2회 → blocked) 처리도 포함.
---

# done 판정 절차 (pm, D-101)

`done`은 pm만 지정한다. 말이 아닌 증거로 판단한다.

## 1. 체크리스트 (모두 충족해야 done)
0. **캔버스 11장 기입**: 담당자가 캔버스 파일 11장을 직접 채웠다(D-255). 미기입이면 done 불가, QA 절차 FAIL로 돌린다.
1. **QA PASS 파일**: `docs/qa/T-xx.md` 최신 절이 PASS(GPT 구현이면 Claude QA, Claude 구현이면 D-91 배정대로).
2. **AC 증거**: 캔버스 2장(또는 02_features AC) 항목마다 근거(파일·명령 출력) 1개 이상.
3. **pm 재실행**: 테스트 1회 직접 실행. 명령 `.venv/Scripts/python -m pytest -q <경로> -m "not neo4j and not live" -p no:cacheprovider`. 실제 출력 수치를 기록. Neo4j 테스트는 QA 근거로 대신할 수 있고 그 사실을 적는다.
4. **변경 범위**: `git status --porcelain`(미커밋) 또는 해당 커밋 diff의 파일이 캔버스 5장 소유 파일 + 보고서·QA 파일 안인지. 밖이면 이유 확인, 없으면 반려.
5. **스펙 위반 없음**: 온톨로지 스키마 변경이 architect 외에서 없음. 결정이 필요한 변경은 decisions.md에 있음.
6. **키 안전**: 커밋 전 검사는 `commit-keycheck` 스킬(오케스트레이터)이 하지만, 보고서·로그에 키 값이 없는지 눈으로 확인.

## 2. 기록
- `docs/decisions.md` append: `- [YYYY-MM-DD] [pm] [확정] D-번호 <작업ID> done — 근거: <QA 파일>, pm 재실행 <수치>`.
- `docs/tasks.md` 행 상태 `done` + 비고 한 줄(`pm YYYY-MM-DD(D-xx): done`). 비고에 긴 이력을 더 붙이지 않는다(상세는 캔버스·QA 파일).
- `docs/status.md` 1장 진척 수치, 2장, 5장 다음 액션 갱신.

## 3. 반려·상한 (CLAUDE.md 중단·에스컬레이션)
- QA FAIL이면 상태를 `doing`으로 되돌리고 비고에 반려 횟수.
- **FAIL 2회째**: 상태 `blocked`. 원인 분석 후 재배정 / 범위 축소 / 명세(캔버스) 수정 중 하나를 결정해 decisions.md에 기록. **3회째 수정은 사용자 승인 후**(status.md 4장 "사용자 확인 필요"에 올림).
- 교차 검증 쟁점이 2라운드를 넘으면 양쪽 근거를 비교해 pm이 판정. 범위·명세 문제면 사용자에게 올림.

## 4. 출력 (오케스트레이터에게)
- 판정 결과(done / 반려 / blocked)와 근거 3줄
- **커밋 묶음**: `| # | 작업 | 파일 | 메시지 초안 |` — 실행은 오케스트레이터가 `commit-keycheck`로
- 다음에 실행할 작업(캔버스 필요 여부 포함)
