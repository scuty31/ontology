"""T-34: `python -m kgraph.store.load --all` 을 그대로 실행하면서 단계별 시간·드라이버 알림을 stderr로 기록.

    .venv/Scripts/python scripts/t34_timed_load.py --all [--no-hubs] > out.json 2> out.log

- 적재 로직은 바꾸지 않는다: kgraph.store.load.main(argv)를 호출하고 GraphLoader 메서드에 시간 측정만 감싼다.
- stdout = 원래 CLI JSON 그대로. stderr = 단계별 시간, 벽시계 총 시간, `neo4j.notifications` 로그와 GQL 코드별 건수.
- 7687이 아닌 URI면 거부(7688 테스트 인스턴스 사용 금지). 접속 값은 출력하지 않는다.
"""
from __future__ import annotations

import functools
import logging
import re
import sys
import time
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != _HERE]  # scripts/neo4j.py 가 드라이버를 가리지 않게

from kgraph.common.config import get_settings  # noqa: E402
from kgraph.store import load as load_cli  # noqa: E402
from kgraph.store.loader import GraphLoader  # noqa: E402

STEPS = ["ensure_schema", "load_entities", "load_evidence", "load_relations", "compute_valid_to",
         "apply_hubs", "resample_indexes", "coverage"]
CODES = Counter()


class _NotifCounter(logging.Handler):
    def emit(self, record: logging.LogRecord) -> None:
        msg = record.getMessage()
        for code in re.findall(r"\b(0[0-9A-Z]{4})\b", msg):
            CODES[code] += 1
        CODES[f"_{record.levelname}"] += 1


def _log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


def _timed(name: str, fn):  # noqa: ANN001, ANN202
    @functools.wraps(fn)
    def wrapper(*a, **kw):  # noqa: ANN002, ANN003, ANN202
        _log(f"start {name}")
        t0 = time.perf_counter()
        try:
            return fn(*a, **kw)
        finally:
            _log(f"end   {name} {time.perf_counter() - t0:.1f}s")
    return wrapper


def main(argv: list[str]) -> int:
    uri = str(get_settings().neo4j_uri or "")
    if not uri.rstrip("/").endswith(":7687"):
        print("[거부] NEO4J_URI 가 7687 이 아님", file=sys.stderr)
        return 2
    logging.basicConfig(level=logging.WARNING, stream=sys.stderr,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    nl = logging.getLogger("neo4j.notifications")
    nl.setLevel(logging.DEBUG)
    nl.addHandler(_NotifCounter())
    for s in STEPS:
        setattr(GraphLoader, s, _timed(s, getattr(GraphLoader, s)))
    _log(f"argv={argv} target=7687")
    t0 = time.perf_counter()
    rc = load_cli.main(argv)
    _log(f"TOTAL wall {time.perf_counter() - t0:.1f}s rc={rc}")
    _log(f"notifications by code/level: {dict(CODES) or '{} (0건)'}")
    _log(f"01N51={CODES.get('01N51', 0)} 01N52={CODES.get('01N52', 0)}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
