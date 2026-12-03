"""T-38a: SC-06 evidence checks (read-only on 7687, DART calls 0).

(a) whole graph; (b) merges the audit of edges returned during the measured round (written by t38a_perf).
Run: .venv/Scripts/python -m eval.cq_golden.tools.t38a_sc06
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from neo4j import GraphDatabase, READ_ACCESS

from kgraph.common.config import get_settings

RAW = Path("data/raw/dart")
WORK = Path("data/work/t38a")
RECEIPT = re.compile(r"[0-9]{14}")


def load_receipts():
    """rcept_no set from DART response caches (hyslrSttus, otrCprInvstmntSttus); no DART call."""
    out = WORK / "cache_receipts.txt"
    stats_path = WORK / "cache_receipts_stats.json"
    if out.exists() and stats_path.exists():
        return set(out.read_text().split()), json.loads(stats_path.read_text())
    receipts, files, bad = set(), 0, 0
    for endpoint in ("hyslrSttus", "otrCprInvstmntSttus"):
        for path in (RAW / endpoint).rglob("*.json"):
            if path.name.endswith(".meta.json"):
                continue
            files += 1
            try:
                data = json.loads(path.read_bytes())
            except ValueError:
                bad += 1
                continue
            for item in data.get("list") or []:
                if item.get("rcept_no"):
                    receipts.add(item["rcept_no"])
    WORK.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(sorted(receipts)))
    stats = {"files": files, "unparseable": bad, "receipts": len(receipts)}
    stats_path.write_text(json.dumps(stats))
    return receipts, stats


GRAPH_CHECKS = {
    "holds_shares_total": "MATCH ()-[r:HOLDS_SHARES]->() RETURN count(r) AS c",
    "evidence_ids_null_or_empty": "MATCH ()-[r:HOLDS_SHARES]->() WHERE r.evidence_ids IS NULL OR size(r.evidence_ids) = 0 RETURN count(r) AS c",
    "referenced_evidence_ids": "MATCH ()-[r:HOLDS_SHARES]->() UNWIND coalesce(r.evidence_ids, []) AS e RETURN count(DISTINCT e) AS c",
    "evidence_node_missing": "MATCH ()-[r:HOLDS_SHARES]->() UNWIND coalesce(r.evidence_ids, []) AS e WITH DISTINCT e "
                             "WHERE NOT EXISTS { MATCH (v:Evidence {evidence_id: e}) } RETURN count(e) AS c",
}


def main():
    cfg = get_settings()
    assert urlparse(cfg.neo4j_uri).port == 7687
    receipts, stats = load_receipts()
    res = {"cache": stats}
    with GraphDatabase.driver(cfg.neo4j_uri, auth=(cfg.neo4j_user, cfg.neo4j_password.get_secret_value())) as driver:
        with driver.session(default_access_mode=READ_ACCESS) as s:
            for k, q in GRAPH_CHECKS.items():
                res[k] = s.run(q).single()["c"]
            rc = [r["rc"] for r in s.run(
                "MATCH ()-[r:HOLDS_SHARES]->() UNWIND coalesce(r.evidence_ids, []) AS e WITH DISTINCT e "
                "MATCH (v:Evidence {evidence_id: e}) RETURN DISTINCT v.rcept_no AS rc")]
    res["referenced_rcept_no_distinct"] = len(rc)
    res["rcept_no_not_14_digits"] = sum(1 for r in rc if not RECEIPT.fullmatch(r or ""))
    res["rcept_no_absent_from_cache"] = sum(1 for r in rc if r not in receipts)
    res["rcept_no_absent_examples"] = sorted(r for r in rc if r not in receipts)[:10]
    perf = WORK / "perf_raw.json"
    if perf.exists():
        res["api_audit"] = json.loads(perf.read_text(encoding="utf-8")).get("audit")
    (WORK / "sc06_raw.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    ok = all(res[k] == 0 for k in ("evidence_ids_null_or_empty", "evidence_node_missing", "rcept_no_not_14_digits", "rcept_no_absent_from_cache"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
