---
name: commit-keycheck
description: 커밋 절차와 API 키 검사. 오케스트레이터가 pm이 판정한 커밋 묶음을 커밋할 때 사용. 보류 파일 unstage, 묶음별 add, 키 검사 3종(출력 없음/0 확인), 메시지 형식, 푸시는 사용자 확인 후.
---

# 커밋·키 검사 절차 (D-101, 이전 `docs/status.md` 6.2)

커밋은 Claude 오케스트레이터(또는 사용자)만 한다. GPT·서브에이전트는 커밋하지 않는다.

## 1. 준비
1. `git status --porcelain`으로 현재 변경을 본다. pm 커밋 묶음에 없는 파일(판정 전 작업, 다른 세션 작업)은 **스테이징하지 않는다**. 이미 스테이징돼 있으면 `git restore --staged <파일>`.
2. 다른 세션·GPT가 작업 중인 파일이 섞여 있으면 멈추고 사용자에게 알린다.

## 2. 묶음별로
1. `git add <묶음 파일>` (디렉터리 통째 add 금지, `git add -A` 금지)
2. 키 검사 — **모두 출력 없음 또는 0**이어야 커밋한다.
```
# (1) .env·data 스테이징 금지 — 출력 없어야 함
git diff --cached --name-only | grep -E '(^|/)\.env' | grep -v '\.env\.example$'
git diff --cached --name-only | grep -E '^data/'

# (2) 형식 패턴 — 출력 없어야 함
git diff --cached -U0 | grep -nE 'crtfc_key=[0-9A-Za-z]{20,}|sk-ant-[A-Za-z0-9_-]{20,}|(DART_API_KEY|ANTHROPIC_API_KEY|DATA_API_KEY|NEO4J_PASSWORD)[[:space:]]*=[[:space:]]*[^<"$[:space:]]{6,}'

# (3) 실제 키 값 대조 — 값은 출력하지 않고 항목별 0/HIT만
.venv/Scripts/python - <<'PY'
import subprocess
from kgraph.common.config import get_settings
s = get_settings()
diff = subprocess.run(["git", "diff", "--cached"], capture_output=True, text=True, encoding="utf-8").stdout
for name in ("dart_api_key", "anthropic_api_key", "data_api_key", "neo4j_password"):
    v = getattr(s, name, None)  # data_api_key는 T-62 전에는 필드가 없어 None
    v = v.get_secret_value() if v is not None else ""
    print(name, "HIT" if len(v) >= 6 and v in diff else "0")
PY
```
   - HIT 또는 출력이 있으면 커밋하지 않고 `git restore --staged <파일>` 후 해당 파일 담당에게 반려.
   - `crtfc_key=***` 같은 마스킹 값은 (2)에 걸리지 않는다. 테스트 픽스처의 가짜 키 상수가 걸리면 내용 확인 후 진행.
3. 커밋 메시지: `<작업ID> done: <무엇을> (<D-번호>)` 또는 `pm: ...`, `docs(...): ...`. 끝에 시스템이 지정한 Co-Authored-By 줄.

## 3. 끝
- `git status --porcelain`에 보류 파일만 남았는지 확인.
- **푸시(`git push`)는 사용자 확인 후.** 원격: origin/main.
