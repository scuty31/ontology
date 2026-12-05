# T-45 T-33 보정 관계 실데이터 재적재

2026-12-04 · integrator · 대상은 Docker 서비스 `neo4j`, 컨테이너 `kgraph-neo4j`, 바인딩 `127.0.0.1:7687`, 데이터 볼륨 `kgraph_neo4j_data`다. T-33 독립 QA PASS 후 staging 13개 파일의 SHA-256이 적용본과 일치함을 확인했다.

## 초기화와 적재

1. 시작 점유를 기록하고 노드 71,600개, 관계 98,912개, 허브 58개를 확인했다.
2. T-34에서 이월한 `scripts/neo4j.py reset-data --yes`를 추가했다. 확인 옵션, 타 포트·타 볼륨 거부, 성공 시 실데이터 서비스만 재기동하는 동작을 모의 테스트로 확인했다. `python -m pytest -q tests/infra/test_reset_data.py -p no:cacheprovider` 결과 4 passed.
3. `reset-data --yes`로 해당 컨테이너만 중지·제거한 뒤 데이터 볼륨을 다시 만들었다. healthy와 노드 0개·관계 0개를 확인했다.
4. `python -m kgraph.store.load --all` 종료 코드 0. 엔터티 57,445개, 근거 14,150개, HOLDS_SHARES 98,912개를 신규 삽입했고 거부 0건이다. 허브 58개를 적용했다.

## 입력과 DB 전수 대조

실제 적재한 JSONL에서 엔터티·근거·관계 ID 집합과 각 관계의 유형, 방향, 양 끝점, 근거 ID 목록을 읽어 DB와 대조했다. 누락·초과·중복 ID 및 참조 차이는 0건이다. T-33으로 폐기한 ID 16개는 모두 사라졌으며 새 ID 16개는 모두 존재한다. FY2022 50,243개, FY2025 48,669개다. 설정 파일과 DB의 허브 58개 ID 집합이 일치한다.

전체 관계의 주 근거와 기준일·공시일로 유효기간을 다시 계산해 DB와 비교했다. 열림 56,095개, 닫힘 42,817개, 공시일 당일 종료 172개이며 종료일 불일치 및 공시일 이전 종료는 0건이다.

증적은 `data/work/t45/before.txt`, `empty.txt`, `load.json`, `load.log`, `verify.py`, `verified.json`, `analysis.json`이다. DART 호출 0건. 다음 작업은 독립 QA의 적재 결과 확인과 T-38a·T-38b 재실행이다.

## 커버리지

SC-01은 2,770/2,770 (100%). SC-02 D-106의 분모는 수집 리포트의 corps_with_actual_investment_rows다. 채점 연도 FY2025는 2,318/2,318 (100%), FY2022 참고값은 2,274/2,275 (99.96%)로 T-44와 같다. 분석 파일의 옛 정의(placeholder 포함)로는 각각 2,318/2,710과 2,274/2,732다. 비상장 8,021개 ID는 이름표 집합과 일치하며 상장 라벨 중복 0개다.
