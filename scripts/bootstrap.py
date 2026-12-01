"""개발 환경 준비 (F-32, integrator 소유).

실행(프로젝트 루트에서):  .venv/Scripts/python scripts/bootstrap.py

1. 프로젝트를 .venv에 editable 설치 (+ dev 그룹: pytest)
2. .venv site-packages에 `kgraph_utf8.pth`를 써서, 이 .venv의 python이 시작될 때마다
   - stdout/stderr를 UTF-8로 재설정 (Windows 파이프·리다이렉트에서 cp949로 한글이 깨지는 문제 해결)
   - 자식 프로세스용 환경변수 PYTHONUTF8=1, PYTHONIOENCODING=utf-8 기본값 설정
   따라서 `.venv/Scripts/python ...`을 그대로 쓰면 된다(래퍼 불필요).
   .pth를 쓰고 싶지 않으면 --no-utf8-hook, 대신 scripts/py(.cmd)를 쓴다.

멱등: 여러 번 실행해도 결과가 같다.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import sysconfig
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PTH_NAME = "kgraph_utf8.pth"
# .pth 파일에서는 'import'로 시작하는 한 줄만 실행된다.
PTH_LINE = (
    "import os, sys; "
    "os.environ.setdefault('PYTHONUTF8', '1'); "
    "os.environ.setdefault('PYTHONIOENCODING', 'utf-8'); "
    "[s.reconfigure(encoding='utf-8') for s in (sys.stdout, sys.stderr) "
    "if s is not None and hasattr(s, 'reconfigure') and (s.encoding or '').lower() != 'utf-8']\n"
)


def in_project_venv() -> bool:
    return Path(sys.prefix).resolve() == (ROOT / ".venv").resolve()


def install_editable() -> None:
    cmd = [sys.executable, "-m", "pip", "install", "-e", str(ROOT), "--group", "dev"]
    print("$", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)


def write_utf8_hook() -> Path:
    site = Path(sysconfig.get_paths()["purelib"])
    target = site / PTH_NAME
    target.write_text(PTH_LINE, encoding="utf-8")
    return target


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-install", action="store_true", help="editable 설치 생략")
    ap.add_argument("--no-utf8-hook", action="store_true", help="UTF-8 .pth 훅 설치 생략")
    args = ap.parse_args()

    if not in_project_venv():
        print(f"오류: 프로젝트 .venv의 python으로 실행하세요 (현재 {sys.prefix})", file=sys.stderr)
        return 2
    if sys.version_info[:2] != (3, 11):
        print(f"오류: Python 3.11 필요 (현재 {sys.version.split()[0]})", file=sys.stderr)
        return 2

    if not args.no_install:
        install_editable()
    if not args.no_utf8_hook:
        print(f"UTF-8 훅 설치: {write_utf8_hook()}")
    print("완료. 확인: .venv/Scripts/python -m pytest")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
