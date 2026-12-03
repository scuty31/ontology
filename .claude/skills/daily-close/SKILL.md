---
name: daily-close
description: 하루 마감 절차(pm). 일일 보고서, 다음 날 Claude 세션 인계서, GPT 인계서 작성. 진척·미커밋·Neo4j·DART 사용량·다음 날 첫 일을 빠짐없이 남긴다.
---

# 일일 마감 절차 (pm, D-101)

일차별 세션 운영: 당일 세션만 에이전트를 호출하고, 하루 끝에 다음 날 세션용 인계를 남긴다.

## 1. 수집 (명령으로 확인, 추정 금지)
- `docs/tasks.md` 상태별 개수, 오늘 done 목록(decisions.md 오늘 날짜 D-번호)
- `git status --porcelain`, `git log --oneline` 오늘 커밋, origin과의 차이(`git status -sb`)
- DART 사용량 `data/cache/dart_usage.json`(값만, 키 아님)
- 테스트 1회: `.venv/Scripts/python -m pytest -q -m "not neo4j and not live" -p no:cacheprovider` → 수치
- Neo4j 7687 적재 상태(있다면 노드·관계 수), 7688 사용 알림이 닫혔는지
- `docs/claude_gpt/` 오늘 `_gpt.md` 중 미처리 요청
- 캔버스 적용 작업의 반려 수(D-101 효과 확인)

## 2. 일일 보고서 `docs/reports/daily/YYYY-MM-DD.md`
1. 한 줄 요약(진척 x/y, 오늘 done n건)
2. 작업별 결과(작업, 담당, 결과, 근거 파일)
3. 결정(D-번호 목록, 사용자 결정 표시)
4. 문제·반려와 원인, 에스컬레이션 내역
5. 수치(테스트, DART, Neo4j, 해소율 등 바뀐 것)
6. 미커밋 목록과 이유
7. 내일 첫 일

## 3. Claude 인계 `docs/reports/daily/<다음날>_handover_from_day<n>.md`
- 먼저 읽을 것 / 작업 상태 표(doing·review·todo 바로 가능·대기·blocked) / 미커밋과 커밋 계획 / GPT 대기 작업 / 사용자 작업 / 내일 순서 / Neo4j 사용 순서 / 알아 둘 사실(테스트 명령, 데이터 버전, DART 사용량)

## 4. GPT 인계 `docs/claude_gpt/<다음날>_handover_gpt.md`
- 어제 GPT 결과 표 / 오늘 GPT 할 일(우선순위, 시작 조건, 요청 글·캔버스 링크) / Neo4j 7688 사용 계획 / 사용자 일정(GPT가 건드리면 안 되는 파일) / 보고 방식

## 5. 마무리
- `docs/status.md` 마지막 점검 일자·진척 갱신
- 커밋 묶음을 오케스트레이터에게 넘김(`commit-keycheck`)
