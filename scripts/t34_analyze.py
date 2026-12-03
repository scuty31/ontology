"""T-34 집계(읽기 전용): UNLISTED 대조, SC-01, SC-02(FY2022·FY2025), 허브 후보 분포·상위 50.

    .venv/Scripts/python scripts/t34_analyze.py [--out data/work/t34/analysis.json]

- DB는 7687 READ 세션만 사용(7687 아닌 URI 거부). 접속 값은 출력하지 않는다.
- 연도 귀속은 관계 파일(`relations/ownership_{YYYY}.jsonl`)의 relation_id 집합으로 한다.
- SC-02 분모 회사 집합 = `raw_relations/ownership_{YYYY}.parts/*.meta.json` 중 inv_rows > 0
  (수집 리포트 `corps_with_investment_rows`와 같은 정의, 개수 대조 출력).
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != _HERE]

from neo4j import READ_ACCESS, GraphDatabase  # noqa: E402

from kgraph.common.config import get_settings  # noqa: E402

ROOT = _HERE.parent
NORM = ROOT / "data" / "normalized"
YEARS = (2022, 2025)


def _ids(path: Path, key: str) -> list[str]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line)[key] for line in f if line.strip()]


def _q(sess, query: str, **p):  # noqa: ANN001, ANN003, ANN202
    return sess.execute_read(lambda tx: [r.data() for r in tx.run(query, **p)])


def _quantiles(vals: list[int]) -> dict[str, float]:
    v = sorted(vals)
    if not v:
        return {}
    def pct(p: float) -> float:
        i = min(len(v) - 1, max(0, round(p * (len(v) - 1))))
        return v[i]
    return {"n": len(v), "min": v[0], "p50": pct(.5), "p75": pct(.75), "p90": pct(.9), "p95": pct(.95),
            "p99": pct(.99), "p99.5": pct(.995), "p99.9": pct(.999), "max": v[-1], "mean": round(statistics.mean(v), 2),
            "ge10": sum(x >= 10 for x in v), "ge20": sum(x >= 20 for x in v), "ge30": sum(x >= 30 for x in v),
            "ge50": sum(x >= 50 for x in v), "ge100": sum(x >= 100 for x in v)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "work" / "t34" / "analysis.json")
    a = ap.parse_args()
    s = get_settings()
    if not str(s.neo4j_uri or "").rstrip("/").endswith(":7687"):
        print("[거부] NEO4J_URI 가 7687 이 아님", file=sys.stderr)
        return 2
    rel_year = {}
    for y in YEARS:
        for rid in _ids(NORM / "relations" / f"ownership_{y}.jsonl", "relation_id"):
            rel_year[rid] = y
    dir_ids = set(_ids(NORM / "entities" / "dart_directory.jsonl", "entity_id"))

    with GraphDatabase.driver(s.neo4j_uri, auth=(s.neo4j_user, s.neo4j_password.get_secret_value())) as drv, \
            drv.session(default_access_mode=READ_ACCESS) as sess:
        ents = _q(sess, "MATCH (n:Entity) RETURN n.entity_id AS id, n.name_ko AS name, n.market AS market, "
                        "n.kind AS kind, n.stock_code AS stock_code, n:Listed AS listed")
        rels = _q(sess, "MATCH (s:Entity)-[r:HOLDS_SHARES]->(t:Entity) RETURN r.relation_id AS rid, s.entity_id AS src, "
                        "t.entity_id AS dst, r.holder_role AS role")
    ent = {e["id"]: e for e in ents}
    out: dict = {}

    # --- UNLISTED vs 이름표 파일
    unl = {e["id"] for e in ents if e["market"] == "UNLISTED"}
    out["unlisted"] = {"db_unlisted": len(unl), "file_directory": len(dir_ids), "equal_sets": unl == dir_ids,
                       "db_not_in_file": sorted(unl - dir_ids)[:20], "file_not_in_db": sorted(dir_ids - unl)[:20],
                       "unlisted_with_listed_label": sum(1 for e in ents if e["market"] == "UNLISTED" and e["listed"]),
                       "directory_with_stock_code": sum(1 for i in dir_ids if ent.get(i, {}).get("stock_code"))}

    # --- SC-01
    listed = [e for e in ents if e["listed"]]
    ykn = [e for e in listed if e["market"] in ("KOSPI", "KOSDAQ", "KONEX")]
    master_e = [e for e in ents if ":" not in e["id"] and e["market"] == "UNKNOWN"]
    out["sc01"] = {"numerator_listed_ykn": len(ykn), "denominator": 2770, "ratio": round(len(ykn) / 2770, 6),
                   "listed_by_market": dict(Counter(e["market"] for e in listed)),
                   "e_master_unknown_market": len(master_e),
                   "e_with_stock_code": sum(1 for e in master_e if e["stock_code"]),
                   "directory_in_listed": len({e["id"] for e in listed} & dir_ids)}

    # --- SC-02
    sc02 = {}
    for y in YEARS:
        denom = set()
        for p in (NORM / "raw_relations" / f"ownership_{y}.parts").glob("*.meta.json"):
            m = json.loads(p.read_text(encoding="utf-8"))
            if m.get("inv_rows"):
                denom.add(m["corp_code"])
        rep = json.loads((NORM / "raw_relations" / f"ownership_{y}.report.json").read_text(encoding="utf-8"))
        srcs = {r["src"] for r in rels if r["role"] is None and rel_year.get(r["rid"]) == y}
        num = denom & srcs
        sc02[str(y)] = {"denominator_report": rep["corps_with_investment_rows"], "denominator_parts": len(denom),
                        "numerator": len(num), "ratio": round(len(num) / rep["corps_with_investment_rows"], 6),
                        "srcs_outside_denominator": len(srcs - denom),
                        "missing_examples": sorted(denom - srcs)[:20], "missing_count": len(denom - srcs),
                        "targets": rep["targets"], "data_returned": rep["data_returned"]}
    out["sc02"] = sc02

    # --- 허브 후보: 법인(8자리 corp_code, PER:/UNR: 제외) HOLDS_SHARES in+out
    def degree(year: int | None) -> Counter:
        c: Counter = Counter()
        for r in rels:
            if year is not None and rel_year.get(r["rid"]) != year:
                continue
            for x in (r["src"], r["dst"]):
                if ":" not in x:
                    c[x] += 1
        return c
    hubs = {}
    for label, y in (("both", None), ("fy2025", 2025)):
        d = degree(y)
        corp_ids = [e["id"] for e in ents if ":" not in e["id"]]
        top = d.most_common(50)
        hubs[label] = {
            "distribution_all_corps": _quantiles([d.get(i, 0) for i in corp_ids]),
            "distribution_corps_with_rel": _quantiles([v for v in d.values() if v > 0]),
            "top50": [{"rank": k + 1, "entity_id": i, "name": ent[i]["name"], "market": ent[i]["market"], "rels": n,
                       "out": sum(1 for r in rels if r["src"] == i and (y is None or rel_year.get(r["rid"]) == y)),
                       "in": sum(1 for r in rels if r["dst"] == i and (y is None or rel_year.get(r["rid"]) == y))}
                      for k, (i, n) in enumerate(top)],
        }
    out["hubs"] = hubs
    out["rel_year_unmatched"] = sum(1 for r in rels if r["rid"] not in rel_year)

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "hubs"}, ensure_ascii=False, indent=1))
    for label in hubs:
        print(label, json.dumps(hubs[label]["distribution_corps_with_rel"]), json.dumps(hubs[label]["distribution_all_corps"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
