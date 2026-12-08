# T-59 DDL v0.2.0 검증

- 매핑의 ExtractionActivity와 FinancialFact 고유 제약 두 개를 추가했다.
- 매핑 4장의 17문장 대조와 M1 데이터 보존 시험을 추가했다. 기존 기대 수는 제약 9개와 인덱스 16개로 갱신했다.
- 집중 검증 5건 통과. 매핑 DDL 반복 적용의 기존 실패(D-174 ①)가 해소됐다. M1 테스트는 fact_id가 없는 재무 노드를 직접 생성해 기존 데이터를 확인했다.
- 비DB 회귀는 951 passed·11 skipped·274 deselected·실패 0. 변경 전 943건에 T-59 비DB 테스트 2건과 동시 작업 T-63 테스트 6건이 더해졌다.

## 요구사항 대응

| 요구 | 검증 |
|---|---|
| R1 | 고유 제약 두 개 추가, 명시적 인덱스 목록 유지 |
| R2 | 공백을 정규화해 매핑과 코드의 17개 DDL 문장 집합 대조 |
| R3 | 두 기존 테스트의 기대 개수와 제약 이름 갱신 |
| R4 | M1 제약 7개·인덱스 14개에서 2회 적용 후 9개·16개, 기존 노드 2개·관계 1개 유지 |
| R5 | 매핑 DDL의 반복 적용과 레거시 인덱스 정리 검증, 적재기 변경 없음 |

```diff
@@ -48 +48 @@ def test_mapping_ddl_runs_twice_and_matches(neo4j_empty_db):
-    assert len(stmts) == 15, stmts
+    assert len(stmts) == 17, stmts
@@ -61 +61 @@ def test_mapping_ddl_runs_twice_and_matches(neo4j_empty_db):
-        "entity_id_unique", "evidence_id_unique",
+        "entity_id_unique", "evidence_id_unique", "extraction_id_unique", "financial_fact_id_unique",
@@ -317,2 +317,2 @@ def test_t09a_ddl_twice_counts_match_mapping_v011(base, neo4j_driver):
-    assert len(cons) == 7
-    assert len(idx) == 14
+    assert len(cons) == 9
+    assert len(idx) == 16
```

## 전체 회귀

- `KGRAPH_REQUIRE_NEO4J=1 pytest -q -m "neo4j and not live" -p no:cacheprovider`, 로컬 Neo4j 5.26.34(7688). 270건 통과, 실패 0, 2건 건너뜀(합성 성능 테스트), 964 deselected. 실행 시간 1,497.29초. 기존 매핑 DDL 테스트(D-174 ①)와 M1 업그레이드 검증을 포함한다.
- `pytest -q -m "not neo4j and not live" -p no:cacheprovider`. 951건 통과, 실패 0, 실API e2e 11건 건너뜀. 실행 시간 890.57초.

- `KGRAPH_QA_PERF=1`로 기본 실행에서 건너뛴 합성 성능 2건을 별도 실행했다. 10,000행과 20,000행 적재·재적재가 모두 통과했다. 적재 5.4초·10.8초, 재적재 7.1초·12.3초. 실패 0.
- 7688 사용은 12월 7일 23:39 KST에 시작했고, 12월 8일 17:24 KST에 전체 회귀를 재개했다. 2026-12-08T17:50:41+09:00에 반납했다.
