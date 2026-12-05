"""Neo4j 인스턴스 기동·중지·상태 (F-32 / T-05, integrator 소유).

Git Bash / PowerShell / cmd 공통 (프로젝트 루트에서):
    .venv/Scripts/python scripts/neo4j.py up [test|data|all]       기동 + healthy 대기 (기본 test)
    .venv/Scripts/python scripts/neo4j.py down [test|data|all]     중지 (컨테이너 제거, 데이터 볼륨은 유지. 기본 all)
    .venv/Scripts/python scripts/neo4j.py status                   컨테이너 상태·health·메모리 사용량
    .venv/Scripts/python scripts/neo4j.py reset-test               테스트 인스턴스 볼륨 삭제 후 재기동(빈 DB)
    .venv/Scripts/python scripts/neo4j.py reset-data --yes         실데이터 7687 볼륨 초기화 후 재기동
    .venv/Scripts/python scripts/neo4j.py logs [test|data] [-n N]  최근 로그

인스턴스(docker-compose.yml):
    data = 서비스 neo4j       bolt://localhost:7687  (비밀번호 NEO4J_PASSWORD 필수)
    test = 서비스 neo4j-test  bolt://localhost:7688  (비밀번호 NEO4J_TEST_PASSWORD, 기본 kgraph-test-pw)

data 비밀번호는 셸 환경변수 NEO4J_PASSWORD 또는 프로젝트 루트 .env의 NEO4J_PASSWORD 에서 온다
(docker compose가 .env를 직접 읽는다). 이 스크립트는 값이 있는지·8자 이상인지만 확인하고 값을 출력하지 않는다.
reset-data는 지정된 실데이터 서비스의 컨테이너·포트·볼륨을 확인한다.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {"data": "neo4j", "test": "neo4j-test"}
TEST_VOLUME = "kgraph_neo4j_test_data"
MIN_PASSWORD_LEN = 8  # Neo4j 5 기본 dbms.security.auth_minimum_password_length


def _run(args: list[str], check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    if not capture:
        print("$", " ".join(args), flush=True)
    return subprocess.run(
        args, cwd=ROOT, check=check, text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE if capture else None, stderr=subprocess.PIPE if capture else None,
    )


def _compose(*args: str, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    return _run(["docker", "compose", *args], check=check, capture=capture)


def _targets(which: str) -> list[str]:
    return list(SERVICES.values()) if which == "all" else [SERVICES[which]]


def _data_password_ok() -> tuple[bool, str]:
    """NEO4J_PASSWORD 존재·길이만 확인한다. 값은 반환·출력하지 않는다."""
    value = os.environ.get("NEO4J_PASSWORD")
    source = "셸 환경변수"
    if value is None:
        env_path = ROOT / ".env"
        source = ".env"
        if env_path.exists():
            try:
                from dotenv import dotenv_values  # pydantic-settings 의존성으로 설치됨
                value = dotenv_values(env_path).get("NEO4J_PASSWORD")
            except ImportError:  # pragma: no cover
                value = None
    if not value:
        return False, "NEO4J_PASSWORD 가 없습니다(.env 또는 셸 환경변수에 8자 이상으로 설정)."
    if len(value) < MIN_PASSWORD_LEN:
        return False, f"NEO4J_PASSWORD({source})가 {MIN_PASSWORD_LEN}자 미만입니다."
    return True, source


def _container_state(service: str) -> dict | None:
    cp = _compose("ps", "--all", "--format", "json", service, check=False, capture=True)
    out = (cp.stdout or "").strip()
    if cp.returncode != 0 or not out:
        return None
    # compose v2.21+: 한 줄에 JSON 객체 하나. 이전 버전: JSON 배열.
    rows = json.loads(out) if out.startswith("[") else [json.loads(line) for line in out.splitlines() if line.strip()]
    return rows[0] if rows else None


def _wait_healthy(services: list[str], timeout: int) -> bool:
    deadline = time.monotonic() + timeout
    pending = list(services)
    while pending and time.monotonic() < deadline:
        for svc in list(pending):
            st = _container_state(svc) or {}
            health, state = st.get("Health", ""), st.get("State", "")
            if health == "healthy":
                print(f"[ok] {svc}: healthy", flush=True)
                pending.remove(svc)
            elif state in ("exited", "dead"):
                print(f"[실패] {svc}: 컨테이너가 종료됨(state={state}). 로그: scripts/neo4j.py logs", flush=True)
                return False
        if pending:
            time.sleep(3)
    if pending:
        print(f"[실패] {timeout}초 안에 healthy가 되지 않음: {', '.join(pending)}", flush=True)
        return False
    return True


def cmd_up(which: str, timeout: int) -> int:
    services = _targets(which)
    if SERVICES["data"] in services:
        ok, msg = _data_password_ok()
        if not ok:
            print(f"[중단] 실데이터 인스턴스: {msg}", flush=True)
            return 2
        print(f"[확인] 실데이터 비밀번호 출처: {msg} (값은 출력하지 않음)", flush=True)
    _compose("up", "-d", *services)
    return 0 if _wait_healthy(services, timeout) else 1


def cmd_down(which: str) -> int:
    if which == "all":
        _compose("down")  # 볼륨은 유지(--volumes 없음)
    else:
        _compose("rm", "--stop", "--force", SERVICES[which])
    return 0


def cmd_status() -> int:
    print(f"{'instance':8} {'service':11} {'state':10} {'health':10} {'bolt':24} ports")
    names = []
    for key, svc in SERVICES.items():
        st = _container_state(svc)
        if st is None:
            print(f"{key:8} {svc:11} {'(없음)':10}")
            continue
        names.append(st.get("Name", ""))
        bolt = "bolt://localhost:7687" if key == "data" else "bolt://localhost:7688"
        print(f"{key:8} {svc:11} {st.get('State',''):10} {st.get('Health','') or '-':10} {bolt:24} {st.get('Publishers') and ', '.join(sorted({str(p.get('PublishedPort')) for p in st['Publishers'] if p.get('PublishedPort')})) or ''}")
    running = [n for n in names if n]
    if running:
        cp = _run(["docker", "stats", "--no-stream", "--format",
                   "{{.Name}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.CPUPerc}}", *running], check=False, capture=True)
        if cp.returncode == 0 and cp.stdout.strip():
            print("\n메모리 사용량 (name / used / limit / % / cpu)")
            print(cp.stdout.rstrip())
    return 0


def cmd_reset_test(timeout: int) -> int:
    _compose("rm", "--stop", "--force", SERVICES["test"])
    vols = _run(["docker", "volume", "ls", "-q", "--filter", f"name=^{TEST_VOLUME}$"], capture=True).stdout.split()
    if TEST_VOLUME in vols:
        _run(["docker", "volume", "rm", TEST_VOLUME])
    return cmd_up("test", timeout)


def cmd_logs(which: str, n: int) -> int:
    _compose("logs", "--no-color", "--tail", str(n), SERVICES[which], check=False)
    return 0


def cmd_reset_data(timeout: int) -> int:
    service = SERVICES["data"]
    volume = "kgraph_neo4j_data"
    container = "kgraph-neo4j"
    state = _container_state(service) or {}
    if state.get("Name") != container or not _data_password_ok()[0]:
        print("[중단] 실데이터 컨테이너 또는 재기동 자격 설정을 확인하세요.")
        return 2
    port = _run(["docker", "port", container, "7687"], capture=True).stdout.strip()
    mounts = _run(["docker", "inspect", container, "--format", "{{json .Mounts}}"], capture=True)
    data_mounts = [m for m in json.loads(mounts.stdout) if m["Destination"] == "/data"]
    if port != "127.0.0.1:7687" or len(data_mounts) != 1 or data_mounts[0].get("Name") != volume:
        print("[중단] 실데이터 7687 포트 또는 /data 볼륨 불일치.")
        return 2
    _compose("rm", "--stop", "--force", service)
    _run(["docker", "volume", "rm", volume])
    return cmd_up("data", timeout)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="scripts/neo4j.py", description="kgraph Neo4j 인스턴스 관리")
    sub = p.add_subparsers(dest="cmd", required=True)
    up = sub.add_parser("up", help="기동 후 healthy 대기")
    up.add_argument("which", nargs="?", default="test", choices=["test", "data", "all"])
    up.add_argument("--timeout", type=int, default=180)
    dn = sub.add_parser("down", help="중지(볼륨 유지)")
    dn.add_argument("which", nargs="?", default="all", choices=["test", "data", "all"])
    sub.add_parser("status", help="상태·메모리")
    rt = sub.add_parser("reset-test", help="테스트 DB 볼륨 삭제 후 재기동")
    rt.add_argument("--timeout", type=int, default=180)
    rd = sub.add_parser("reset-data", help="실데이터 7687 볼륨 초기화 후 재기동")
    rd.add_argument("--yes", required=True, action="store_true")
    rd.add_argument("--timeout", type=int, default=180)
    lg = sub.add_parser("logs", help="최근 로그")
    lg.add_argument("which", nargs="?", default="test", choices=["test", "data"])
    lg.add_argument("-n", type=int, default=50)
    a = p.parse_args(argv)
    try:
        if a.cmd == "up":
            return cmd_up(a.which, a.timeout)
        if a.cmd == "down":
            return cmd_down(a.which)
        if a.cmd == "status":
            return cmd_status()
        if a.cmd == "reset-test":
            return cmd_reset_test(a.timeout)
        if a.cmd == "reset-data":
            return cmd_reset_data(a.timeout)
        return cmd_logs(a.which, a.n)
    except FileNotFoundError:
        print("[실패] docker 명령을 찾을 수 없습니다. Docker Desktop을 설치·실행하세요.", file=sys.stderr)
        return 3
    except subprocess.CalledProcessError as e:
        print(f"[실패] 명령 실패(exit {e.returncode}): {' '.join(map(str, e.cmd))}", file=sys.stderr)
        if e.stderr:
            print(e.stderr, file=sys.stderr)
        return e.returncode or 1


if __name__ == "__main__":
    sys.exit(main())
