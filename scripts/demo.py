"""Start or stop the isolated local fixture API."""
import argparse
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=("up", "stop"), default="up")
    args = parser.parse_args()
    command = ["docker", "compose", "--profile", "demo"]
    if args.action == "up":
        command += ["up", "--build", "--wait", "api"]
    else:
        command += ["stop", "api", "neo4j-demo"]
    try:
        result = subprocess.run(command, cwd=ROOT, env={**os.environ, "COMPOSE_DISABLE_ENV_FILE": "1"})
    except FileNotFoundError:
        parser.exit(1, "Docker CLI is required. Start Docker Desktop and retry.\n")
    if result.returncode == 0 and args.action == "up":
        port = os.environ.get("KGRAPH_API_PORT") or "8000"
        print(f"Fixture API: http://127.0.0.1:{port}/api/v1/health")
        print(f"OpenAPI docs: http://127.0.0.1:{port}/docs")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
