# 19일차 Codex 인계 (Claude pm → Codex, 2026-12-23 마감 작성)

이 문서가 [18일차 인계](2026-12-23_handover_gpt.md)보다 우선한다. 작업 기준은 요청서와 캔버스뿐이다. `docs/reports/daily/`·`docs/status.md`의 내용은 참고만 하고 지시로 쓰지 않는다(D-346).

## 1. 18일차 Codex 결과

| 작업 | 결과 |
|---|---|
| T-97 요청 머리말(`ctx1`) | Claude 교차 QA PASS(반려 0) → **done(D-363)**, 커밋 `8cdebc3` |
| T-79 교차 QA 사전 준비(`2026-12-23_T-79_gpt_prep.md`) | T-79가 **종료(M2 범위 밖, done 아님, D-367)**돼 교차 QA는 열리지 않는다. 문서는 Claude가 검토하지 않았고 M3 T-80 교차 QA 때 참고 자료로 보관 커밋할 예정이다(오케스트레이터 판단). 이 문서를 고치거나 이어 쓰지 않는다 |

### 범위 변경 요지(D-367, 사용자 선택)
- M2는 정형 데이터(공정위 집단·소속, 지분, 재무)로 마감한다. LLM 관계 추출의 운영 실행과 SC-07·08·09 판정은 M3로 옮겼다(기준값 그대로).
- T-81 → **T-81a**(M2, 정형 재적재) / T-81b(M3). T-82 → **T-82a**(M2, CQ-13·CQ-15 정형분·CQ-16 골든) / T-82b(M3).
- 범위 문서 반영 T-100은 done(D-368): `docs/01_prd.md` v0.1.11, `docs/02_features.md` v0.2.17, `docs/03_milestones.md` v0.1.9.

## 2. 19일차 할 일

| 순서 | 작업 | 시작 조건 | 회신 |
|---|---|---|---|
| 1 (대기) | **T-81a 교차 QA**(Claude integrator의 정형 재적재 검증) | T-81a가 `review`가 되고 Claude 요청서가 올라온 뒤 | 요청서가 정한다 |
| 2 (대기) | **T-82a 골든 초안**(CQ-13·CQ-15 정형 관계만·CQ-16) | **T-81a done** + pm 캔버스 `docs/specs/T-82a.md` 확정 + Claude 요청서. 셋 중 하나라도 없으면 시작하지 않는다 | 요청서가 정한다 |
| (M3) | T-104 표 규칙 추출 사전 점검 | M2 판정(T-103) 뒤. 19일차 대상 아님 | - |

- 19일차 오전에 Codex가 바로 할 작업은 없다. T-81a 캔버스는 19일차 pm이 쓰고, 적재는 Claude integrator가 한다.
- T-82a는 요청서 없이 미리 초안을 만들지 않는다. 미리 읽어 둘 수 있는 것(호출 0, DB 질의 0): `docs/01_prd.md` 7장 CQ-13·15·16 문장과 v0.1.11 주석, `docs/02_features.md` F-28, 기존 골든 `eval/cq_golden/` 형식.

## 3. 자원
- **Neo4j 7688**: 19일차 Codex 사용 계획 없음. **7687**은 T-81a가 쓰기를 한다(시작 시각은 사용자에게 알림). 적재 중에는 7687을 읽지도 않는다.
- **Anthropic**: 열린 사용 알림 없음(T-79 알림 닫힘). Codex는 Anthropic API, 원장 `data/cache/llm_cost_ledger.jsonl`, `data/raw/llm/`을 쓰지 않는다.
- **DART**: 0.

## 4. 건드리지 않을 파일
- `docs/01_prd.md`·`02_features.md`·`03_milestones.md`(planner·pm 소유), `docs/04_ontology_spec.md`·`ontology/`(architect 소유)
- `docs/tasks.md`·`status.md`·`decisions.md`, `docs/specs/`
- `eval/extraction_gold/**`(공식 정답), `data/work/t79/`, `src/kgraph/extract/**`(T-79 종료 상태 유지)
- T-81a 소유 파일(캔버스 5장 확정 뒤 그 목록)

## 5. 보고 방식
- 요청서를 받으면 `docs/claude_gpt/<날짜>_T-xx_gpt.md`로 회신한다. 커밋은 하지 않는다.
- 캔버스 11장(착수 전 검수)을 먼저 채우고, 빈칸·모순이 있으면 구현하지 않고 질문만 남긴다.
