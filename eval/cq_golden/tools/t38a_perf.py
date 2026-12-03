"""T-38a: SC-05 measurement on the real 7687 graph (read-only). Samples are deterministic (Random(38)).

Run: .venv/Scripts/python -m eval.cq_golden.tools.t38a_perf
"""
import ctypes
import json
import math
import platform
import random
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from statistics import median
from time import perf_counter
from urllib.parse import urlparse

import neo4j
import yaml
from neo4j import GraphDatabase, READ_ACCESS

from eval.cq_golden.run import audit_evidence
from eval.cq_golden.tools.t38a_sc06 import load_receipts
from kgraph.common.config import get_settings
from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

DAY = "20261203"
WORK = Path("data/work/t38a")
REPORTS = Path("eval/reports")
BUDGET_MS = 2000.0
EXPECTED = {"Entity": 57450, "Evidence": 14150, "HOLDS_SHARES": 98912, "Hub": 58, "Listed": 2770}
FIXED_PAIRS = [("삼성전자", "삼성물산"), ("카카오", "삼성전자")]
POP = ("MATCH (n:Entity:Listed) WHERE NOT n:Hub WITH n, COUNT { (n)-[:HOLDS_SHARES]-() } AS deg "
       "WHERE deg >= 1 RETURN n.entity_id AS id, deg ORDER BY id")
FORBIDDEN = ("CREATE", "MERGE", "SET ", "DELETE", "REMOVE", "DROP", "LOAD CSV", "CALL DB.", "CALL APOC")


class ReadDriver:
    def __init__(self, driver):
        self.driver = driver

    def session(self, **kwargs):
        return self.driver.session(default_access_mode=READ_ACCESS, **kwargs)


def p95(values):
    v = sorted(values)
    return v[math.ceil(0.95 * len(v)) - 1]


def stats(ms):
    return {"p50": median(ms), "p95": p95(ms), "max": max(ms), "over_2s": sum(1 for x in ms if x > BUDGET_MS)}


def env_info(sess, svc_session):
    info = {"measured_at": datetime.now().astimezone().isoformat(timespec="seconds")}
    info["git_sha"] = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True).stdout.strip()
    info["components"] = [r.data() for r in sess.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition")]
    try:
        info["memory_settings"] = {r["name"]: r["value"] for r in sess.run(
            "SHOW SETTINGS YIELD name, value WHERE name STARTS WITH 'server.memory' RETURN name, value")}
    except Exception as exc:  # noqa: BLE001
        info["memory_settings"] = f"조회 불가: {type(exc).__name__}"
    stats_out = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{.Name}} {{.MemUsage}} {{.MemPerc}} {{.CPUPerc}}", "kgraph-neo4j"],
                               capture_output=True, text=True)
    info["docker_stats"] = stats_out.stdout.strip() or "조회 불가"

    class MS(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("ml", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                    ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
    try:
        ms = MS()
        ms.l = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms))
        info["host_ram_gb"] = round(ms.tp / 2 ** 30, 1)
    except Exception:  # noqa: BLE001
        info["host_ram_gb"] = "조회 불가"
    info["host"] = f"{platform.platform()} / {platform.processor()} / logical CPUs {__import__('os').cpu_count()}"
    info["python"] = platform.python_version()
    info["neo4j_driver"] = neo4j.__version__
    return info


def main():
    cfg = get_settings()
    assert urlparse(cfg.neo4j_uri).port == 7687
    WORK.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    with GraphDatabase.driver(cfg.neo4j_uri, auth=(cfg.neo4j_user, cfg.neo4j_password.get_secret_value())) as driver:
        rd = ReadDriver(driver)
        svc = GraphService(cfg, driver=rd)
        run_log = []
        orig_run = svc._run

        def timed_run(query, **params):
            assert not any(w in query.upper() for w in FORBIDDEN), "write-like query refused"
            t = perf_counter()
            try:
                return orig_run(query, **params)
            finally:
                run_log.append((perf_counter() - t) * 1000)
                timed_run.last = (query, params)
        svc._run = timed_run
        main_body(cfg, svc, rd, run_log, timed_run)
    return 0


def main_body(cfg, svc, rd, run_log, timed_run):
    with rd.session() as sess:
        counts = {k: sess.run(q).single()["c"] for k, q in {
            "Entity": "MATCH (n:Entity) RETURN count(n) AS c", "Evidence": "MATCH (n:Evidence) RETURN count(n) AS c",
            "HOLDS_SHARES": "MATCH ()-[r:HOLDS_SHARES]->() RETURN count(r) AS c", "Hub": "MATCH (n:Hub) RETURN count(n) AS c",
            "Listed": "MATCH (n:Listed) RETURN count(n) AS c"}.items()}
        if counts != EXPECTED:
            print("GRAPH CHANGED", counts)
            sys.exit(2)
        env = env_info(sess, None)
        env["graph_counts"] = counts
        finder0 = PathFinder(svc)
        env["hub_count_yaml"] = len(finder0.hub_ids)
        pop_rows = [r.data() for r in sess.run(POP)]
        deg = {r["id"]: r["deg"] for r in pop_rows}
        pop = sorted(deg)
        rng = random.Random(38)
        # ---- exposure set
        fixed = []
        for f in sorted(Path("eval/cq_golden").glob("CQ-0[35]_*.yaml")):
            eid = str(yaml.safe_load(f.read_text(encoding="utf-8"))["input"]["entity_id"])
            if eid not in fixed:
                fixed.append(eid)
        chosen = {e: "1:fixed_golden" for e in fixed}
        worst = 0
        for e in sorted(pop, key=lambda x: (-deg[x], x)):
            if worst == 10:
                break
            if e not in chosen:
                chosen[e] = "2:worst_degree"
                worst += 1
        remaining = [e for e in pop if e not in chosen]
        for e in rng.sample(remaining, 50 - len(chosen)):
            chosen[e] = "3:random"
        exposure_set = [{"entity_id": e, "degree": deg.get(e), "in_population": e in deg, "route": r} for e, r in chosen.items()]
        # ---- fixed pairs
        pairs, used_src = [], set()
        fixed_ids = {}
        for nm in {n for p in FIXED_PAIRS for n in p}:
            rows = [r.data() for r in sess.run(
                "MATCH (n:Entity:Listed) WHERE n.name_ko = $a OR n.name_ko STARTS WITH $a + '(' OR n.name_ko = '(주)' + $a "
                "RETURN n.entity_id AS id, n.name_ko AS nm", a=nm)]
            fixed_ids[nm] = rows
            if len(rows) != 1:
                print("FIXED PAIR NAME NOT UNIQUE", nm, rows)
                sys.exit(3)
        for a, b in FIXED_PAIRS:
            s_, d_ = fixed_ids[a][0]["id"], fixed_ids[b][0]["id"]
            pairs.append({"src": s_, "dst": d_, "route": "1:fixed_T35", "note": f"{a}-{b}"})
            used_src.add(s_)
        # ---- reachable pairs (prep, not timed)
        attempts, reach = 0, 0
        prep_t = perf_counter()
        while reach < 24 and attempts < 200:
            attempts += 1
            src = rng.choice(pop)
            if src in used_src:
                continue
            used_src.add(src)
            items = PathFinder(svc).exposure(src, max_hops=4, listed_only=True, limit=1000)
            far = sorted(i.entity.entity_id for i in items if i.hops in (3, 4))
            near = sorted(i.entity.entity_id for i in items if i.hops <= 2)
            pool = far or near
            if not pool:
                continue
            dst = rng.choice(pool)
            pairs.append({"src": src, "dst": dst, "route": "2:reachable", "note": f"hop {'3-4' if far else '<=2'}"})
            reach += 1
        prep_s = perf_counter() - prep_t
        need = 50 - len(pairs)
        seen = {(p["src"], p["dst"]) for p in pairs}
        n = len(pop)
        for idx in rng.sample(range(n * n), need * 3 + 20):
            if len([p for p in pairs if p["route"] == "3:random"]) >= need:
                break
            a, b = pop[idx // n], pop[idx % n]
            if a != b and (a, b) not in seen:
                seen.add((a, b))
                pairs.append({"src": a, "dst": b, "route": "3:random", "note": ""})
        assert len(exposure_set) == 50 and len(pairs) == 50, (len(exposure_set), len(pairs))
        samples = {"seed": 38, "population_size": n, "fixed_pair_ids": fixed_ids, "reachable_attempts": attempts,
                   "reachable_found": reach, "prep_seconds": round(prep_s, 1), "exposure": exposure_set, "pairs": pairs}
        (REPORTS / f"t38a_samples_{DAY}.json").write_text(json.dumps(samples, ensure_ascii=False, indent=1), encoding="utf-8")
    print("samples saved; reachable", reach, "attempts", attempts, f"prep {prep_s:.0f}s", flush=True)
    receipts, _ = load_receipts()

    def one(kind, item, keep):
        err = None
        res = []
        f = None
        run_log.clear()
        t0 = perf_counter()
        try:
            f = PathFinder(svc)
            if kind == "exposure":
                res = f.exposure(item["entity_id"], max_hops=3)
            else:
                res = f.find_paths(item["src"], item["dst"], max_hops=4)
        except Exception as exc:  # noqa: BLE001
            err = f"{type(exc).__name__}: {exc}"[:300]
        ms = (perf_counter() - t0) * 1000
        info = getattr(f, "last_query_info", {}) if f is not None else {}
        rec = {"ms": ms if err is None else float("inf"), "elapsed_ms": ms, "error": err, "results": len(res),
               "rows": info.get("rows"), "truncated": info.get("truncated"), "hubs_excluded": len(info.get("hub_ids_excluded", [])),
               "cypher_ms": sum(run_log), "queries": len(run_log)}
        return rec, res

    out = {"env": env, "samples_file": f"eval/reports/t38a_samples_{DAY}.json"}
    edges_all = []
    for kind, items in (("exposure", exposure_set), ("paths", pairs)):
        cold = [one(kind, it, False)[0] for it in items]
        out[f"{kind}_cold"] = cold
    t_start = perf_counter()
    for kind, items in (("exposure", exposure_set), ("paths", pairs)):
        meas = []
        for it in items:
            rec, res = one(kind, it, True)
            rec["input"] = it
            meas.append(rec)
            if kind == "exposure":
                for x in res:
                    for p in x.paths:
                        edges_all.extend(p.edges)
            else:
                for p in res:
                    edges_all.extend(p.edges)
        out[kind] = meas
        out[f"{kind}_stats"] = stats([m["ms"] for m in meas])
        out[f"{kind}_cold_stats"] = stats([m["ms"] for m in out[f"{kind}_cold"]])
        print(kind, out[f"{kind}_stats"], flush=True)
    out["measure_round_seconds"] = round(perf_counter() - t_start, 1)
    # ---- SC-06 (b)
    uniq = {e.relation_id: e for e in edges_all}
    _, issues = audit_evidence(svc, list(uniq.values()), receipts)
    out["audit"] = {"edges_returned": len(edges_all), "edges_unique": len(uniq), "issues": len(issues), "issue_examples": issues[:10]}
    print("audit", out["audit"], flush=True)
    def dump():
        for k in ("exposure", "paths", "exposure_cold", "paths_cold"):
            for m in out[k]:
                if m["ms"] == float("inf"):
                    m["ms"] = "inf(error)"
        (WORK / "perf_raw.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    dump()
    print("measurement raw saved", flush=True)
    # ---- PROFILE of slowest 3 each (not timed)
    prof = {}
    for kind, items in (("exposure", exposure_set), ("paths", pairs)):
        slow = sorted(out[kind], key=lambda m: -m["elapsed_ms"])[:3]
        prof[kind] = []
        for m in slow:
            it = m["input"]
            timed_run.last = None
            captured = []
            base = svc._run

            def cap(query, **params):
                captured.append((query, params))
                return timed_run.__wrapped__(query, **params) if hasattr(timed_run, "__wrapped__") else base(query, **params)
            svc._run = cap
            try:
                f = PathFinder(svc)
                f.exposure(it["entity_id"], max_hops=3) if kind == "exposure" else f.find_paths(it["src"], it["dst"], max_hops=4)
            finally:
                svc._run = base
            q, params = captured[0]
            assert not any(w in q.upper() for w in FORBIDDEN)
            with rd.session() as sess:
                result = sess.run("PROFILE " + q, **params)
                list(result)
                summ = result.consume()
            ops = []

            def walk(p):
                a = p["args"]
                ops.append({"op": p["operatorType"], "db_hits": a.get("DbHits"), "rows": a.get("Rows")})
                for c in p.get("children", []):
                    walk(c)
            walk(summ.profile)
            total_hits = sum(o["db_hits"] or 0 for o in ops)
            prof[kind].append({"input": it, "ms_measured": m["ms"], "cypher_ms_measured": m["cypher_ms"], "results": m["results"],
                               "rows": m["rows"], "truncated": m["truncated"], "profile_total_db_hits": total_hits,
                               "profile_server_ms": summ.result_available_after + summ.result_consumed_after,
                               "operators": ops})
    out["profile"] = prof
    dump()
    print("done; raw saved")


if __name__ == "__main__":
    sys.exit(main())
