# T-78 추출 평가 스크립트 보고

## 1. 구현

- E1–E2. 검수 정답을 행 단위 합성 청크로 구성해 T-77 후처리에 전달한다. 정답 행 수를 유지하며 폐기 이유를 GOLD_DROPPED로 기록한다. 예측은 관계 파일과 형제 파일 세 개를 읽어 모델·프롬프트·파이프라인 버전으로 묶는다.
- E3–E7. 방향이 있는 끝점 키와 정규화 금액·통화로 관계를 대조한다. 유형·층별 micro P/R/F1, 청크 안 재현율, SC-07·08 판정을 계산한다.
- E8–E10. 선택 접수번호 목록에 있는 문서만 읽고 섹션 청크를 재생성해 SC-09를 확인한다. TP 쌍의 필드별 일치, SUPPLIES_TO의 품목 일치, F-14의 정답 섹션 재현율을 보고한다. 후처리 보고서가 있으면 NO_EVIDENCE_MATCH 건수도 표시한다.

## 2. 매칭 규칙

같은 문서·유형에서 방향과 양 끝점이 같아야 한다. 정답 금액이 있으면 예측 통화가 같고 정답 금액 대비 절대 차이가 1% 이하여야 한다. 정답 ID 순서로 후보를 하나씩 배정하며, 상대 금액 차이와 예측 ID로 동률을 해소한다. 이 탐욕 배정은 가능한 모든 조합에서 TP 총수를 최대화한다고 보장하지 않는다.

## 3. 출력 예시

가상 공시를 사용한 `python -m eval.extraction.run` 실행은 프롬프트 v1과 v2를 비교한다. v1은 정답 관계가 일치하고, v2는 출발점과 도착점을 뒤집어 FP 1건과 FN 1건이 발생한다.

| 프롬프트 | SUPPLIES_TO P/R/F1 | SC-08 | SC-09 |
|---|---|---|---|
| v1 | 1.0000 / 1.0000 / 1.0000 | 판정 불가(정답 문서 1건) | PASS |
| v2 | 0.0000 / 0.0000 / 0.0000 | 판정 불가(정답 문서 1건) | PASS |

JSON은 전체 결과, Markdown은 버전 비교와 주요 오류, UTF-8 BOM CSV는 FP·FN 전부를 담는다.

## 4. F-29 완료 조건 대조

- SC 판정과 예외는 `test_outside_gold_and_outside_chunk_denominators`, `test_gold_normalization_preserves_dupes_and_reports_bad_units`, `test_sc09_three_outcomes_and_section_recall`에서 검증한다.
- 비교 표와 3개 산출물은 `test_cli_two_runs_and_deterministic_outputs`에서 실제 모듈 진입점과 재실행 바이트 대조로 확인한다.
- 원문 공백 처리 계약은 `test_gold_and_postprocess_whitespace_agree`의 10개 사례로 확인한다.

## 5. 테스트

- 추출 평가·정답셋·후처리·설정 검증 묶음에서 338건이 통과했다. 실데이터·Neo4j 조건을 제외한 실행이다.
- 끝점 이름 처리 마지막 정리 뒤 T-78 집중 테스트 26건이 모두 통과했다.
- 통합 비DB 회귀는 1,367 passed·11 skipped·280 deselected·실패 0이었다. 8010 실데이터 API가 필요한 11건을 건너뛰었다.
- 가상 마스터·이름표와 두 개의 후처리 출력으로 실행한 모듈 CLI가 종료 코드 0을 반환했다. 같은 입력을 다시 넘긴 결과 JSON·Markdown·CSV가 바이트 단위로 일치했다.
- 이번 작업은 외부 호출과 Neo4j 연결 없이 실행했다. LLM 원문 저장 경로와 비용 원장 경로는 작업 전후 모두 없었다.

## 6. T-79 실행 메모

```text
python -m eval.extraction.run --gold eval/extraction_gold --pred <relations/llm_tag.jsonl> --docs-dir data/normalized/docs --rcept-list data/normalized/manifests/documents_m2.rcept_list.txt --manifest data/normalized/manifests/documents_m2.manifest.jsonl --out <출력 폴더> --label <평가 이름>
```

공식 평가에서는 검수를 마친 정답을 사용한다. 문서 50건 미만 또는 유형 정답 0건은 판정 불가이며, 정답이 후처리에서 폐기되면 SC-07·08을 보류한다. `--allow-draft`는 모든 SC 판정을 무효로 표시한다.
