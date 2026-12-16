# T-94 보고서 - 외화 고정 단위 4종 추가 (F-16 f16-0.1.4)

작성: Claude programmer, 2026-12-16. 상태 제안: review (tasks.md는 pm 소유라 수정하지 않음).

## 1. 변경 diff 요약
- `config/extract_policy.yaml`: `pipeline_version` f16-0.1.3 -> f16-0.1.4. `units`의 `RUB` 다음에 `천CNY: [CNY, 1000]`, `천EUR: [EUR, 1000]`, `GBP: [GBP, 1]`, `천BRL: [BRL, 1000]` 추가(기존 줄 불변, 단위 22 -> 26).
- `src/kgraph/extract/postprocess.py`: `PIPELINE_VERSION = "f16-0.1.4"` 한 줄.
- 기존 테스트 단언 갱신: `test_postprocess_qa.py` 44-45행 버전 2줄, `test_postprocess_t89_qa.py` 120행, `test_postprocess_t90_qa.py` 60행, `test_postprocess_t91_qa.py` 버전, `len(pol.units) == 26`, 매개변수에서 `"GBP"` 제거, 옛 버전 거부를 `replace("f16-0.1.4", "f16-0.1.3")`로.
- 새 `tests/extract/test_postprocess_t94.py` (23개): A1 8(단위 4 x 공백 변형 2), A2 8(충돌 4 + 통화 칸 없음 4), A3 6(정책 형태 1 + 여전히 UNKNOWN_UNIT 5: 백만·PLN·백만PLN·백만GBP·천GBP), A4 1.

## 2. 테스트
- 착수 기준선 집중 회귀(T-94 새 테스트 제외 6개 파일): 222 passed.
- 집중 회귀(캔버스 10장 명령): 244 passed, 실패 0 (= 222 - 1 + 23).
- 비DB 전체: 1767 passed, 11 skipped, 330 deselected, 1 xfailed, 실패 0, 841초 (기준 1,745 + 22).

## 3. A5 (16행 대조, 스크래치 스크립트, 기본 `load_policy()`, `normalize_gold`)
| gold_id | 원문 단위 | 통화 | 금액 | 기대 amount_orig | 실제 | 일치 |
|---|---|---|---|---|---|---|
| G-20250318001023-009 | 천CNY | CNY | 10000 | 10,000,000 | 10,000,000 CNY | O |
| G-20250318001023-010 | 천CNY | CNY | 20000 | 20,000,000 | 20,000,000 CNY | O |
| G-20250318001023-011 | 천CNY | CNY | 6600 | 6,600,000 | 6,600,000 CNY | O |
| G-20250318001023-012 | 천CNY | CNY | 12000 | 12,000,000 | 12,000,000 CNY | O |
| G-20250725000806-031 | 천EUR | EUR | 7500 | 7,500,000 | 7,500,000 EUR | O |
| G-20250725000806-033 | 천EUR | EUR | 600 | 600,000 | 600,000 EUR | O |
| G-20260312001285-013 | GBP | GBP | 3120000 | 3,120,000 | 3,120,000 GBP | O |
| G-20260313001328-007 | 천EUR | EUR | 20000 | 20,000,000 | 20,000,000 EUR | O |
| G-20260313001328-009 | 천EUR | EUR | 15000 | 15,000,000 | 15,000,000 EUR | O |
| G-20260318001427-190 | 천CNY | CNY | 44000 | 44,000,000 | 44,000,000 CNY | O |
| G-20260318001427-191 | 천CNY | CNY | 10000 | 10,000,000 | 10,000,000 CNY | O |
| G-20260318001427-192 | 천CNY | CNY | 80000 | 80,000,000 | 80,000,000 CNY | O |
| G-20260318001427-193 | 천CNY | CNY | 40120 | 40,120,000 | 40,120,000 CNY | O |
| G-20260318001427-194 | 천CNY | CNY | 10000 | 10,000,000 | 10,000,000 CNY | O |
| G-20260318001427-195 | 천CNY | CNY | 10000 | 10,000,000 | 10,000,000 CNY | O |
| G-20260318001427-196 | 천BRL | BRL | 18815 | 18,815,000 | 18,815,000 BRL | O |

16행 모두 탈락 0, `amount_krw` 없음.

## 4. A6
초안 633행(`supplement/*.jsonl`, 43문서, index SHA256 4e757af9...b7b86 확인) 중 금액 있는 행 458행을 기본 정책으로 정규화: 정규화 458, 탈락 0. `stage2.py`는 import·실행하지 않았고 `data/work/t93`에는 읽기만 했다. 스크립트: `C:\Users\jihoo\AppData\Local\Temp\claude\s\954369890344\scratchpad\t94\check.py`(저장소 밖). 참고: 스크립트는 supplement 행만 입력으로 쓰고 기존 정답은 합치지 않았다.

## 5. git status --short
```
 M config/extract_policy.yaml
 M src/kgraph/extract/postprocess.py
 M tests/extract/test_postprocess_qa.py
 M tests/extract/test_postprocess_t89_qa.py
 M tests/extract/test_postprocess_t90_qa.py
 M tests/extract/test_postprocess_t91_qa.py
?? tests/extract/test_postprocess_t94.py
```
(보고서·캔버스 11장 기입 전 시점. `git status --short eval/ data/` 변화 없음.)

## 6. 자원 사용
DART 0, Anthropic 0, 외부 API 0, Neo4j 0, `.env` 열람 0.
