# T-31b 1부(G2) 보고

- 수정: `src/kgraph/resolve/directory.py` `find_corpcode_zip` — 메타 requested_at(ISO, tz 없으면 UTC)을 epoch 초로 변환, mtime도 epoch 초로 비교(기존은 ISO 문자열 vs `%020.6f` 사전식 비교). 깨진 메타는 mtime 폴백.
- 테스트: `tests/resolve/test_directory_zip_select.py` 4개(메타 2020 vs 무메타 2026 -> 2026, 둘 다 메타(tz 오프셋 포함), 둘 다 없음, 깨진 메타).
- 실행: `.venv/Scripts/python -m pytest -q tests/resolve tests/common -m "not neo4j and not live" -p no:cacheprovider` -> 439 passed.
- 실데이터 캐시(ZIP 1개 bf21a9e8...zip) 선택 결과 불변 확인.
- 해소기 버전: 0.2.2 유지. 단일 ZIP에서 결과 불변, 버전 올리면 산출물 버전 표기만 바뀌어 불필요한 재생성 유발.
- G1(`_listed_variant`) 미접촉. 2부 대기(T-31a). tasks.md T-31b 비고에 1부 완료 추기, 상태 doing 유지. 인터페이스/스키마 변경 요청 없음.

## 2부 (G1, D-95 b)

- `resolver.py`: `_listed_variant`와 호출 삭제(detail `variant_listed_over_directory` 소멸). `RESOLVER_VERSION` 0.2.2 -> **0.2.3**(보정 파일 해시도 바뀜: `0.2.3+ov.ac781275`). 결과가 바뀌므로 패치 올림.
- `config/alias_overrides.csv` +5행(filer 범위, note에 D-95): 씨제이(주) x2(00303873, 00635134 -> 00148540), 에스케이씨(주) x2(00307189, 00572905 -> 00139889), (주)엘지(00139834 -> 00120021). (주)아이에스씨는 보정 없음.
- `tests/resolve/test_resolver.py`: 기존 `test_listed_variant_beats...`를 "보정 없으면 씨제이(주)는 EXACT, 00148540 아님"으로 교체, `test_filer_scoped_override_resolves_to_cj` 추가(해당 filer만 override_filer, 다른 filer는 EXACT).
- 테스트: `.venv/Scripts/python -m pytest -q tests/resolve tests/common -m "not neo4j and not live" -p no:cacheprovider` -> **440 passed**.
- 재해소(DART 0, 기본 옵션 -> `data/normalized`, 참고 `--no-directory` -> `data/work/t30_no_directory`).
  - 리포트(77,744행) 변경 6행: detail만 바뀐 5행(variant_listed_over_directory -> override_filer, 엔터티 불변: (주)엘지/00139834, 씨제이(주)/00303873·00635134, 에스케이씨(주)/00307189·00572905, 후보 목록에서 이름표 동명 제거) + 엔터티 바뀐 1행((주)아이에스씨, filer 00385415: 00572905 (주)아이에스시 KOSDAQ -> **00604897** 아이에스씨 UNLISTED, ALIAS -> EXACT, DIRECTORY).
  - `variant_listed_over_directory` **0행**(전 6 -> 후 0). `--no-directory`도 0행(변경 5행은 variant -> override_filer, 엔터티 불변).
  - 관계: `ownership_2022` 50,243 그대로, 1개 교체(rel:b0ae11b46b680e86 00385415->00572905 -> rel:18ef1776b41f2b5d 00385415->00604897, 지분 29.0%). `ownership_2025` 변화 없음. 총 98,912 그대로. 새 이름표 엔터티 +1(directory 8,015 -> 8,016), `--no-directory`는 98,935 그대로.
  - 해소율: 이름 36.6%, 끝점 38.1% 그대로(해소 건수 불변, 해소 끝점 출처만 MASTER 7,639 -> 7,638, DIRECTORY 18,568 -> 18,569). EXACT +1, ALIAS -1.
- SC-03 시트(`eval/sc03/sc03_sheet_20261202.csv`, 버전 열 0.2.1) 미재발행(D-88). 바뀐 6행의 (filer, 원문명)이 시트 200행에 **하나도 없음**(0건) -> 시트 유효. 시트의 해소기 버전 열은 0.2.1로 남는다.
- 알려진 한계: F-28/T-36 골든에서 rel:b0ae11b46b680e86 참조가 있으면 갱신 필요(미확인, 범위 밖). T-34 재적재 시 옛 관계 삭제 필요(DB 초기화 방침).
- 인터페이스/스키마 변경 요청 없음. 상태 review. commit 안 함.
