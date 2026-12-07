# T-60 구현 및 검증 기록

## 재무 데이터 적재

`load_financials`는 배치 안에서 같은 `fact_id`가 반복되면 마지막 유효 행을 사용한다. 근거와 기업 검사를 통과한 행만 적재하며, 거부 기록에 해당 행의 `fact_id`를 남긴다. 하나의 Cypher 트랜잭션에서 기존 노드의 네 속성(기업, 연도, 계정, 재무제표 구분)을 대조해 누락된 ID를 채우고, ID 기준으로 값을 갱신하고 기업을 연결한다. 기존 노드의 ID를 보충한 경우 갱신으로 집계한다.

| 기업 | 연도 | 구분 | 계정 | 온톨로지와 픽스처의 ID |
|---|---|---|---|---|
| 99990002 | 2025 | CFS | REVENUE | `fin:02f2025000000001` |
| 99990002 | 2025 | CFS | TOTAL_ASSETS | `fin:02f2025000000004` |
| 99990002 | 2025 | CFS | TOTAL_LIABILITIES | `fin:02f2025000000005` |
| 99990002 | 2025 | CFS | TOTAL_EQUITY | `fin:02f2025000000006` |

매출 노드의 원래 기업 연결은 `ontology/examples.ttl`에 있고 같은 노드의 ID는 `ontology/examples_m2.ttl`에 있다.

## 검증

- 변경 후 `tests/common` 271건 통과.
- 변경 후 전체 비DB 819건 통과, 9건 건너뜀, 실패 0건. D-181의 계약 실패 5건 해소.

착수 전 `test_models_qa.py`는 35건 통과, D-181의 5건 실패였다. 새 DB 테스트는 재적재 때의 금액·건수와 기존 노드의 내부 ID 보존을 각각 확인한다.

## 변경 및 기존 테스트 대조

모델·ID는 `src/kgraph/common/{models,ids}.py`, 적재는 `src/kgraph/store/loader.py`의 `load_financials`, 픽스처는 `tests/fixtures/mini_graph/{financials.jsonl,README.md}`에 반영했다. 기존 테스트 두 파일에서 수정한 줄은 아래와 같다. 신규 검증은 `tests/common/test_models_m2.py`와 `tests/store/test_financials_fact_id.py`에 있다. 캔버스 11장, 이 보고서와 GPT 답변에 실행 기록을 남긴다.

```diff
@@ -65 +65 @@ MODELS = {
-    "FinancialFact": lambda: FinancialFact(entity_id="99990002", fiscal_year=2025,
+    "FinancialFact": lambda: FinancialFact(fact_id="fin:1", entity_id="99990002", fiscal_year=2025,
@@ -100 +100 @@ def test_financial_fact_empty_evidence_rejected():
-        FinancialFact(entity_id="x", fiscal_year=2025, account="REVENUE", value_krw=1,
+        FinancialFact(fact_id="fin:1", entity_id="x", fiscal_year=2025, account="REVENUE", value_krw=1,
@@ -33 +33 @@ def test_doc_declares_expected_classes():
-                                "Path", "ExposureItem", "ImpactItem", "ImpactResult"}
+                                "Path", "ExposureItem", "ImpactItem", "ImpactResult", "ExtractionActivity"}
@@ -101 +101 @@ def test_financial_fact_requires_evidence():
-        M.FinancialFact(entity_id="x", fiscal_year=2025, account="REVENUE", value_krw=1,
+        M.FinancialFact(fact_id="fin:1", entity_id="x", fiscal_year=2025, account="REVENUE", value_krw=1,
```

7688 전체는 246건 통과, T-59 소관 DDL 기대 개수 실패 1건, 성능 옵션이 필요한 테스트 2건 건너뜀이다. 신규 적재 테스트와 재무 조회 회귀가 통과했다.
