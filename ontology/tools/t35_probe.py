"""T-35 읽기 전용 조사 도구 (ontology-architect 소유, 실데이터 7687 전용).

    PYTHONPATH=src .venv/Scripts/python ontology/tools/t35_probe.py query  "<cypher>" ['{"param": ...}']
    PYTHONPATH=src .venv/Scripts/python ontology/tools/t35_probe.py profile <file.cypher|"<cypher>"> '{"param": ...}'

- 접속은 .env/환경변수(NEO4J_URI·USER·PASSWORD)만 쓰고 값은 출력하지 않는다. 7687이 아니면 거부한다.
- 세션은 항상 READ 모드. 쓰기 키워드(CREATE/MERGE/SET/DELETE/REMOVE/DROP/LOAD CSV/CALL ... IN TRANSACTIONS)가
  들어간 질의는 실행 전에 거부한다(주석 제거 후 검사).
- profile: PROFILE 결과의 db hits 합, 행 수, 소요(ms, 서버 보고 + 벽시계), 연산자 목록과
  주의 연산자(CartesianProduct, AllNodesScan, NodeByLabelScan, DirectedAllRelationshipsScan, ...)를 JSON으로 낸다.
  `$as_of`가 'YYYY-MM-DD' 문자열이면 DATE로 바꿔 넘긴다. `"hub_ids": "@hubs"`면 config/hub_nodes.yaml 목록,
  `"_timeout": 초`(기본 120)는 트랜잭션 제한 시간.
"""
from __future__ import annotations

import json
import re
import sys
import time
from datetime import date
from pathlib import Path

from neo4j import READ_ACCESS, GraphDatabase, Query

from kgraph.common.config import get_settings

_WRITE_RE = re.compile(r"\b(CREATE|MERGE|SET|DELETE|DETACH|REMOVE|DROP|FOREACH|LOAD\s+CSV|IN\s+TRANSACTIONS)\b", re.I)
_WATCH = ("CartesianProduct", "AllNodesScan", "NodeByLabelScan", "AllRelationshipsScan",
          "DirectedAllRelationshipsScan", "UndirectedAllRelationshipsScan", "Eager")


def _strip_comments(q: str) -> str:
    return "\n".join(line.split("//", 1)[0] for line in q.splitlines())


def _check_read_only(q: str) -> str:
    body = _strip_comments(q)
    if _WRITE_RE.search(body):
        raise SystemExit(f"[거부] 쓰기 키워드 포함: {_WRITE_RE.search(body).group(0)}")
    return body


def _params(raw: str | None) -> dict:
    p = json.loads(raw) if raw else {}
    for k in ("as_of",):
        if isinstance(p.get(k), str):
            p[k] = date.fromisoformat(p[k])
    if p.get("hub_ids") == "@hubs":  # config/hub_nodes.yaml (읽기만)
        from kgraph.store.loader import load_hub_ids  # noqa: PLC0415
        p["hub_ids"] = load_hub_ids(Path("config/hub_nodes.yaml"))
    return p


def _walk(plan: dict, ops: list[dict]) -> int:
    hits = int(plan.get("dbHits", plan.get("args", {}).get("DbHits", 0)) or 0)
    ops.append({"op": plan.get("operatorType", "").split("@")[0], "rows": plan.get("rows"),
                "db_hits": plan.get("dbHits"), "details": str(plan.get("args", {}).get("Details", ""))[:160]})
    for c in plan.get("children", []):
        hits += _walk(c, ops)
    return hits


def _driver():
    s = get_settings()
    s.require("neo4j_uri", "neo4j_user", "neo4j_password")
    if not str(s.neo4j_uri).rstrip("/").endswith(":7687"):
        raise SystemExit("[거부] NEO4J_URI 가 7687 이 아님")
    return GraphDatabase.driver(s.neo4j_uri, auth=(s.neo4j_user, s.neo4j_password.get_secret_value()))


def main(argv: list[str]) -> int:
    mode, q = argv[0], argv[1]
    if mode == "profile" and Path(q).is_file():
        q = Path(q).read_text(encoding="utf-8")
    body = _check_read_only(q)
    params = _params(argv[2] if len(argv) > 2 else None)
    with _driver() as drv, drv.session(default_access_mode=READ_ACCESS) as sess:
        if mode == "query":
            rows = [r.data() for r in sess.run(body, **params)]
            for r in rows:
                print(json.dumps(r, ensure_ascii=False, default=str))
            return 0
        t0 = time.perf_counter()
        timeout = float(params.pop("_timeout", 120))
        res = sess.run(Query("PROFILE " + body, timeout=timeout), **params)
        n = sum(1 for _ in res)
        summary = res.consume()
        wall = (time.perf_counter() - t0) * 1000
        ops: list[dict] = []
        hits = _walk(summary.profile, ops) if summary.profile else None
        out = {
            "rows": n, "db_hits": hits, "server_ms": summary.result_available_after + summary.result_consumed_after,
            "wall_ms": round(wall, 1),
            "watch": sorted({o["op"] for o in ops if any(o["op"].startswith(w) for w in _WATCH)}),
            "ops": ops,
            "notifications": [getattr(x, "code", None) or x.get("code") for x in (summary.notifications or [])],
        }
        print(json.dumps(out, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
