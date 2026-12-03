# T-36 실데이터 골든 초안 · 2026-12-03

**review 요청.** T-44 재적재 전 7687 그래프에서 20개를 추출했다. 모든 원본의 verified_by는 빈 문자열이다. 사용자 검수는 T-37에서 한다.

| CQ | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
|---|---|---|---|---|---|---|---|---|---|
| 개수 | 3 | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |

- 재현 명령은 프로젝트 루트에서 `.venv/Scripts/python -m eval.cq_golden.tools.t36_extract`이다. 작은 연결 집합을 우선 선택하고 요청별 PathFinder와 공식 query()의 투영을 사용했다. CQ-04는 path_exists 및 rows 각 1개. 사례별 0~5행이며 행 상한 초과 없음. CQ-01·02에 2024-06-30 스냅샷을 하나씩 포함했다.
- 생성 당시 그래프는 Entity 57,450·Evidence 14,150·관계 98,907·Listed 2,770·Hub 49. 입력 파일 8개의 해시는 T-34 기준과 일치했다. U-04 세 회사, R-3, 열 어긋남 회사, R-1 거부 관계 양 끝점은 입력·결과·감사 관계에서 제외했다.
- CQ-04_1은 삼성증권(00104856)이 끝점인 한 홉 경로다. CQ-04_2는 00351427 → 삼성증권 → 00577593가 허브 필터를 풀면 나타나고, 허브를 중간에서 제외하면 두 홉 이내 0행이다. 두 비교 관계의 원문 위치도 목록에 기록했다.
- 근거는 DART 원응답 파일을 정규화하여 제출회사·접수번호·상대방 원문명·기준일·지분율·주식 수·장부가액을 대조했다. 관계 근거 후보 접수번호는 13개다. CQ-07·09는 D-112에 따라 기업개황 파일과 마스터 속성을 대조하고 확인 목록에 회사코드·파일·수집일·마스터 지문을 기록했다. 숫자 단위는 기존 수집기의 장부가액 배수를 따른다.
- 원본 20개를 GoldenCase.model_validate로 검사한 결과 모두 verified_by 한 필드에서만 거부됐다. 기본 디렉터리 하네스도 CQ-01_1의 빈 확인자로 중단됐다. data/work/t36/selfcheck 사본만 확인자 문자열을 임시 설정하여 공식 하네스 `--milestone M1 --gold data/work/t36/selfcheck --verified-receipts eval/cq_golden/receipts_candidate.txt --report data/work/t36/selfcheck_report.md`로 실행했다. **20/20 passed (50 samples per case)**, 근거 검사 포함. 사용자 확인 및 최종 SC-04/06 판정은 별도다.
- 전체 비Neo4j 회귀 **739 passed**, 249 deselected. 7687 쓰기 및 DART 호출 0. DART 사용기록 SHA-256 전후 2c33b91afeaff626b5a4d8f6515ea56e9dc14808669d899aac87de6b7e4712e6. 최종 읽기 종료를 인계 폴더에 기록했다.
- T-44 뒤 허브 목록과 유효기간이 바뀔 수 있어 T-37 전에 기존 입력의 기대값을 다시 확인한다.

[사용자 확인 목록](../../eval/cq_golden/t37_checklist.md) · [후보 접수번호](../../eval/cq_golden/receipts_candidate.txt) · [추출 코드](../../eval/cq_golden/tools/t36_extract.py)
