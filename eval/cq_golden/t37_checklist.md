# T-37 실데이터 골든 확인 목록

허브 목록 변경 또는 T-44 재적재 후 경로와 기대값을 다시 점검한다. 사용자가 원문을 확인한 뒤 확인자와 결과를 기재한다.

## CQ-01_1.yaml · CQ-01

어디에 얼마나 출자했는가?

- 입력 `{"entity_id": "00100601", "as_of": "2024-06-30"}`
- 기대 3행 · 첫 행 [['01160363', '(주)에코프로비엠', 'KOSDAQ', 'UNSPECIFIED', 0.01, 10444, 962000000, '2022-12-31', 'rel:34f1e9c4650e4151']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:341ee021bf271bf4 · 타법인출자현황 · 20230714000080 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230714000080 · data/raw/dart/otrCprInvstmntSttus/a0833afbcee51d04a9d9748fff25479584b3ce8e.json · (주)강원이솔루션 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:34f1e9c4650e4151 · 타법인출자현황 · 20230714000080 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230714000080 · data/raw/dart/otrCprInvstmntSttus/a0833afbcee51d04a9d9748fff25479584b3ce8e.json · (주)에코프로비엠 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:b52d19568a20984f · 타법인출자현황 · 20230714000080 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230714000080 · data/raw/dart/otrCprInvstmntSttus/a0833afbcee51d04a9d9748fff25479584b3ce8e.json · 자본재공제조합 · 지분율/주식 수/장부가액/기준일 대조 일치
- 비고(pm, D-134 (4)): 근거 20230714000080은 **기재정정본**(사용자가 DART 뷰어에서 확인). 캐시 접수본 = 이 정정본, U-04(D-109) 최신 접수본 우선 규칙상 근거로 맞음. 기대값 유지, 원본(3월본)은 캐시에 없음·DART 호출 안 함
- 사용자 확인: __________

## CQ-01_2.yaml · CQ-01

어디에 얼마나 출자했는가?

- 입력 `{"entity_id": "00104120", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['UNR:8a8ee12efa3a', '광진모터스(주)', 'UNKNOWN', 'UNSPECIFIED', 100.0, 50000, 3763000000, '2025-12-31', 'rel:842f254f563f1f66']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:842f254f563f1f66 · 타법인출자현황 · 20260313000859 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260313000859 · data/raw/dart/otrCprInvstmntSttus/4d3e72c86c410d8b7110b526c5343e0e895627c9.json · 광진모터스(주) · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-01_3.yaml · CQ-01

어디에 얼마나 출자했는가?

- 입력 `{"entity_id": "00104573", "as_of": "2026-12-01"}`
- 기대 5행 · 첫 행 [['00150590', '진영지업', 'UNLISTED', 'UNSPECIFIED', 30.0, 5460, 3710570000, '2025-12-31', 'rel:9530943bf21408db']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:9530943bf21408db · 타법인출자현황 · 20260320000352 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000352 · data/raw/dart/otrCprInvstmntSttus/8e2eb631db89b95eceef2bd5e1af194134d9eb7b.json · 진영지업 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:bdefba2a7062b332 · 타법인출자현황 · 20260320000352 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000352 · data/raw/dart/otrCprInvstmntSttus/8e2eb631db89b95eceef2bd5e1af194134d9eb7b.json · 퀀타피아 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:c64a5139ca162dad · 타법인출자현황 · 20260320000352 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000352 · data/raw/dart/otrCprInvstmntSttus/8e2eb631db89b95eceef2bd5e1af194134d9eb7b.json · 소재의맥 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:e819742d8b9fb634 · 타법인출자현황 · 20260320000352 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000352 · data/raw/dart/otrCprInvstmntSttus/8e2eb631db89b95eceef2bd5e1af194134d9eb7b.json · 국일그래핀(주) · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:f7fc2ed1732c1117 · 타법인출자현황 · 20260320000352 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000352 · data/raw/dart/otrCprInvstmntSttus/8e2eb631db89b95eceef2bd5e1af194134d9eb7b.json · 주성코퍼레이션 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-02_1.yaml · CQ-02

최대주주와 보유 비율은?

- 입력 `{"entity_id": "00103015", "as_of": "2024-06-30"}`
- 기대 5행 · 첫 행 [['PER:22f8e904ded8', '박상훈', 'PERSON', 'LARGEST_SHAREHOLDER', '본인', 'COMMON', 38.84, 4273330, '2022-12-31', 'rel:2efdb3883118635c', 50.19000000000001]]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:2efdb3883118635c · 최대주주현황 · 20230309000851 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230309000851 · data/raw/dart/hyslrSttus/0a16c04f42a1ff9fbab483c832d66f2f50c86560.json · 박상훈 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:5370c4f80bb7044e · 최대주주현황 · 20230309000851 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230309000851 · data/raw/dart/hyslrSttus/0a16c04f42a1ff9fbab483c832d66f2f50c86560.json · 박순주 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:5d625bdf8f0ca619 · 최대주주현황 · 20230309000851 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230309000851 · data/raw/dart/hyslrSttus/0a16c04f42a1ff9fbab483c832d66f2f50c86560.json · 박해룡 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:ab148a44ea9a2945 · 최대주주현황 · 20230309000851 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230309000851 · data/raw/dart/hyslrSttus/0a16c04f42a1ff9fbab483c832d66f2f50c86560.json · 박선영 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:ec364b363ecd17c6 · 최대주주현황 · 20230309000851 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20230309000851 · data/raw/dart/hyslrSttus/0a16c04f42a1ff9fbab483c832d66f2f50c86560.json · 박우진 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-02_2.yaml · CQ-02

최대주주와 보유 비율은?

- 입력 `{"entity_id": "00104120", "as_of": "2026-12-01"}`
- 기대 4행 · 첫 행 [['PER:22c67b804ddf', '이수진', 'PERSON', 'RELATED_PARTY', '특수관계인', 'COMMON', 2.52, 161554, '2025-12-31', 'rel:c3738cf6b1220760', 42.69]]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:41b3cfb980e0fbf3 · 최대주주현황 · 20260313000859 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260313000859 · data/raw/dart/hyslrSttus/4d3e72c86c410d8b7110b526c5343e0e895627c9.json · 허순임 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:85951b34ee9cee93 · 최대주주현황 · 20260313000859 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260313000859 · data/raw/dart/hyslrSttus/4d3e72c86c410d8b7110b526c5343e0e895627c9.json · 박세철 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:a96596ff2f542c7d · 최대주주현황 · 20260313000859 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260313000859 · data/raw/dart/hyslrSttus/4d3e72c86c410d8b7110b526c5343e0e895627c9.json · 허정도 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:c3738cf6b1220760 · 최대주주현황 · 20260313000859 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260313000859 · data/raw/dart/hyslrSttus/4d3e72c86c410d8b7110b526c5343e0e895627c9.json · 이수진 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-02_3.yaml · CQ-02

최대주주와 보유 비율은?

- 입력 `{"entity_id": "00104573", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['00874098', '삼라마이다스', 'ORG', 'LARGEST_SHAREHOLDER', '본인', 'COMMON', 89.14, 1005000000, '2025-12-31', 'rel:9dadcceaf11c2bcb', 89.14]]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:9dadcceaf11c2bcb · 최대주주현황 · 20260320000352 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000352 · data/raw/dart/hyslrSttus/8e2eb631db89b95eceef2bd5e1af194134d9eb7b.json · (주)삼라마이다스 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-03_1.yaml · CQ-03

어떤 상장사가 이 기업에 출자했는가?

- 입력 `{"entity_id": "00101044", "as_of": "2026-12-01", "max_hops": 1}`
- 기대 1행 · 첫 행 [['00152385', '(주)에이프로젠', 1, '00152385|00101044']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:c27c9f39ebb8640e · 최대주주현황 · 20260320000910 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000910 · data/raw/dart/hyslrSttus/6146b70faa562fd866bde27e02698a183aa91749.json · ㈜에이프로젠바이오로직스 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:6b64d11084e2d14a · 타법인출자현황 · 20260323001476 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260323001476 · data/raw/dart/otrCprInvstmntSttus/335974b47845288295e7fb195d0c31c535a1dd23.json · 주식회사 에이프로젠바이오로직스 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:7040a36deae07380 · 최대주주현황 · 20261201000350 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000350 · data/raw/dart/hyslrSttus/5a3f5da0d725b491dd785412e3e84219815465f8.json · ㈜에이프로젠 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:c14cab600ff22b6d · 타법인출자현황 · 20261201000350 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000350 · data/raw/dart/otrCprInvstmntSttus/5a3f5da0d725b491dd785412e3e84219815465f8.json · ㈜앱토크롬 · 지분율/주식 수/장부가액/기준일 대조 일치
- 비고(pm, D-134 (1)·(3)): ㈜에이프로젠 = 00152385, ㈜에이프로젠바이오로직스 = 00101044 상장사 쪽이 맞음(사용자 판단). as_of 당일 접수본 20261201000350 근거 포함(사용자 판단)
- 사용자 확인: __________

## CQ-03_2.yaml · CQ-03

어떤 상장사가 이 기업에 출자했는가?

- 입력 `{"entity_id": "00107598", "as_of": "2026-12-01", "max_hops": 1}`
- 기대 1행 · 첫 행 [['00155452', '풍국주정공업(주)', 1, '00155452|00107598']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:60b02a127a7c23f5 · 타법인출자현황 · 20260318001648 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318001648 · data/raw/dart/otrCprInvstmntSttus/c3b2032f1a604d9f76d94971f55cafc7e1a854f6.json · 남양유업(우) · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:8d1fc3a60bbe95f2 · 타법인출자현황 · 20260318001648 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318001648 · data/raw/dart/otrCprInvstmntSttus/c3b2032f1a604d9f76d94971f55cafc7e1a854f6.json · 남양유업 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-04_1.yaml · CQ-04

두 기업을 연결하는 경로가 있는가?

- 입력 `{"src": "00351427", "dst": "00104856", "max_hops": 1, "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [[1, '00351427|00104856', 'B', 'rel:339f72c9847ef380', '20260312001379']]
- 허브/변경 예정: 허브 끝점 00104856 삼성증권(주) · 회피 대상 없음
- 결과 근거 rel:339f72c9847ef380 · 타법인출자현황 · 20260312001379 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260312001379 · data/raw/dart/otrCprInvstmntSttus/5914390d0f59f6b22b09c8cd008d72ec58ae2724.json · (주)와이즈넛 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-04_2.yaml · CQ-04

두 기업을 연결하는 경로가 있는가?

- 입력 `{"src": "00351427", "dst": "00577593", "as_of": "2026-12-01", "max_hops": 2}`
- 기대 0행 · 첫 행 []
- 허브/변경 예정: 허브 제외로 빠진 경로 00351427 → 00104856 → 00577593 · 00104856 삼성증권(주) · 회피 대상 없음
- 허브 제외 전 비교 근거 rel:339f72c9847ef380 · 타법인출자현황 · 20260312001379 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260312001379 · data/raw/dart/otrCprInvstmntSttus/5914390d0f59f6b22b09c8cd008d72ec58ae2724.json · (주)와이즈넛 · 지분율/주식 수/장부가액/기준일 대조 일치
- 허브 제외 전 비교 근거 rel:46ac4b5e183a5ee2 · 타법인출자현황 · 20260312001379 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260312001379 · data/raw/dart/otrCprInvstmntSttus/5914390d0f59f6b22b09c8cd008d72ec58ae2724.json · 져스텍 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-05_1.yaml · CQ-05

한 홉 이내 상장사와 노출 방향은?

- 입력 `{"entity_id": "00100601", "as_of": "2026-12-01", "max_hops": 1}`
- 기대 1행 · 첫 행 [['00620868', '(주)아이티센글로벌', 1, 'DOWNSTREAM', '00100601|00620868']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:8b23ecdc1c94f292 · 타법인출자현황 · 20260320000921 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000921 · data/raw/dart/otrCprInvstmntSttus/92a3eafeff59fe5fb55ed084fe0664fb978f023d.json · (주)아이티센글로벌 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-05_2.yaml · CQ-05

한 홉 이내 상장사와 노출 방향은?

- 입력 `{"entity_id": "00101044", "as_of": "2026-12-01", "max_hops": 1}`
- 기대 2행 · 첫 행 [['00152385', '(주)에이프로젠', 1, 'UPSTREAM', '00101044|00152385']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:c27c9f39ebb8640e · 최대주주현황 · 20260320000910 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000910 · data/raw/dart/hyslrSttus/6146b70faa562fd866bde27e02698a183aa91749.json · ㈜에이프로젠바이오로직스 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:6b64d11084e2d14a · 타법인출자현황 · 20260323001476 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260323001476 · data/raw/dart/otrCprInvstmntSttus/335974b47845288295e7fb195d0c31c535a1dd23.json · 주식회사 에이프로젠바이오로직스 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:7040a36deae07380 · 최대주주현황 · 20261201000350 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000350 · data/raw/dart/hyslrSttus/5a3f5da0d725b491dd785412e3e84219815465f8.json · ㈜에이프로젠 · 지분율/주식 수/장부가액/기준일 대조 일치
- 결과 근거 rel:c14cab600ff22b6d · 타법인출자현황 · 20261201000350 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261201000350 · data/raw/dart/otrCprInvstmntSttus/5a3f5da0d725b491dd785412e3e84219815465f8.json · ㈜앱토크롬 · 지분율/주식 수/장부가액/기준일 대조 일치
- 비고(pm, D-134 (1)·(3), D-127 (a)): ㈜에이프로젠·㈜에이프로젠바이오로직스 상장사 쪽이 맞음, 20261201000350 근거 포함, 앱토크롬 0주·"-" 관계 노출 포함(사용자 판단)
- 사용자 확인: __________

## CQ-06_1.yaml · CQ-06

이 관계의 공시 근거는?

- 입력 `{"relation_id": "rel:ebbd7a01e19aa543", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['HOLDS_SHARES', '00100601', '01717897', '2025-12-31', '2026-03-20', None, 'STRUCTURED_API', 1.0, 'ev:6ae27fc3c900aec9', 'DART_API', '20260320000921', '사업보고서 (2025.12)', 2025, '2026-03-20', 'otrCprInvstmntSttus', None, None, 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000921', '00100601']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:ebbd7a01e19aa543 · 타법인출자현황 · 20260320000921 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260320000921 · data/raw/dart/otrCprInvstmntSttus/92a3eafeff59fe5fb55ed084fe0664fb978f023d.json · (주)강원이솔루션 · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-06_2.yaml · CQ-06

이 관계의 공시 근거는?

- 입력 `{"relation_id": "rel:e93ff748b83ba640", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['HOLDS_SHARES', '00100939', '00100425', '2025-12-31', '2026-03-18', None, 'STRUCTURED_API', 1.0, 'ev:52c7dc78d6b3cc70', 'DART_API', '20260318001400', '사업보고서 (2025.12)', 2025, '2026-03-18', 'otrCprInvstmntSttus', None, None, 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318001400', '00100939']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:e93ff748b83ba640 · 타법인출자현황 · 20260318001400 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318001400 · data/raw/dart/otrCprInvstmntSttus/edfcec4d5a9a1cad622ab538ab0df5f921e5da0a.json · 강남화성(주) · 지분율/주식 수/장부가액/기준일 대조 일치
- 사용자 확인: __________

## CQ-07_1.yaml · CQ-07

이 회사의 상장·산업 속성은?

- 입력 `{"entity_id": "00100601", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['00100601', '(주)강원에너지', 'KOSDAQ', True, '114190', '289', '28', '1101110191398', True]]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 접수번호·공시 뷰어: 해당 없음(기업개황)
- 마스터 sha256 e955e95c8d1c4f8e · 기업개황 및 마스터 속성 대조 완료
- 00100601 · data/raw/dart/company/ce16a141afd0fe1eaa9004b872e5d5c3f63febe7.json · 수집 2026-12-01
- 사용자 확인: __________

## CQ-07_2.yaml · CQ-07

이 회사의 상장·산업 속성은?

- 입력 `{"entity_id": "00101044", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['00101044', '(주)에이프로젠바이오로직스', 'KOSPI', True, '003060', '212', '21', '1101110036396', True]]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 접수번호·공시 뷰어: 해당 없음(기업개황)
- 마스터 sha256 e955e95c8d1c4f8e · 기업개황 및 마스터 속성 대조 완료
- 00101044 · data/raw/dart/company/91280819598c30af7e85b74066a312e55a3fd843.json · 수집 2026-12-01
- 사용자 확인: __________

## CQ-08_1.yaml · CQ-08

이 비상장사에 투자한 상장사는?

- 입력 `{"entity_id": "00100090", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['00120021', '(주)LG', 'KOSPI', 'UNSPECIFIED', 100.0, 106097000000, '2025-12-31', 1.0, 'rel:5e2408944d6b701c']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:5e2408944d6b701c · 타법인출자현황 · 20260318001025 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318001025 · data/raw/dart/otrCprInvstmntSttus/b350807bfa8e8bc8dd0cc15d61464d48d81c8306.json · (주)엘지스포츠 · 지분율/주식 수/장부가액/기준일 대조 일치
- 비고(pm, D-134 (2)): 원문 "(주)엘지스포츠" = 00100090 "LG스포츠" 같은 회사, ALIAS 연결 맞음(사용자 판단)
- 사용자 확인: __________

## CQ-08_2.yaml · CQ-08

이 비상장사에 투자한 상장사는?

- 입력 `{"entity_id": "00100294", "as_of": "2026-12-01"}`
- 기대 1행 · 첫 행 [['00114765', '케이비아이동국실업(주)', 'KOSPI', 'UNSPECIFIED', 14.7, None, '2025-12-31', 1.0, 'rel:8bc6642f09847409']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 결과 근거 rel:8bc6642f09847409 · 타법인출자현황 · 20260317000470 · https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260317000470 · data/raw/dart/otrCprInvstmntSttus/1fe8efcb6c6b2067080e886445a58b8a511bca69.json · KBI정무산업㈜ · 지분율/주식 수/장부가액/기준일 대조 일치
- 비고(pm, D-134 (2)): 원문 "KBI정무산업㈜" = 00100294 "케이비아이정무산업" 같은 회사(사용자 판단, 사용자 표기 "케이바이아이"는 "케이비아이" 오타로 기록)
- 사용자 확인: __________

## CQ-09_1.yaml · CQ-09

같은 산업 중분류의 상장사는?

- 입력 `{"entity_id": "00100601", "limit": 2}`
- 기대 2행 · 첫 행 [['01020269', '(주) 탈로스', 'KONEX', '28202', '28']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 접수번호·공시 뷰어: 해당 없음(기업개황)
- 마스터 sha256 e955e95c8d1c4f8e · 기업개황 및 마스터 속성 대조 완료
- 00100601 · data/raw/dart/company/ce16a141afd0fe1eaa9004b872e5d5c3f63febe7.json · 수집 2026-12-01
- 00101488 · data/raw/dart/company/c36ec827cc058fad72f40afabe02a6b50ea3842a.json · 수집 2026-12-01
- 01020269 · data/raw/dart/company/bcf9f2eca7eff010b20c2cea7b3ba16dd4c8f3ef.json · 수집 2026-12-01
- 사용자 확인: __________

## CQ-09_2.yaml · CQ-09

같은 산업 중분류의 상장사는?

- 입력 `{"entity_id": "00101044", "limit": 2}`
- 기대 2행 · 첫 행 [['00380429', '(주)CMG제약', 'KOSDAQ', '212', '21']]
- 허브/변경 예정: 별도 사례 없음 · 회피 대상 없음
- 접수번호·공시 뷰어: 해당 없음(기업개황)
- 마스터 sha256 e955e95c8d1c4f8e · 기업개황 및 마스터 속성 대조 완료
- 00101044 · data/raw/dart/company/91280819598c30af7e85b74066a312e55a3fd843.json · 수집 2026-12-01
- 00101664 · data/raw/dart/company/8fb423b5879d53ecdb373ffcb9573dcbf825193e.json · 수집 2026-12-01
- 00380429 · data/raw/dart/company/08f5c8f1c60ba9760c9b2332c30c2412961e92b5.json · 수집 2026-12-01
- 사용자 확인: __________
