"""T-65 M2 추출 유니버스 확정 (외부 호출 0, 로컬 파일만).

U = G(202605 대규모기업집단 소속 상장사) ∪ C(KSIC 41·42) ∪ B(KSIC 282 + 소재 보충).
`build_universe`는 순수 함수이며, CLI가 파일 입출력과 md5를 담당한다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = ROOT / "config" / "m2_universe.yaml"
INPUT_PATHS = {
    "master": "data/normalized/entities/dart_master.jsonl",
    "ftc_relations": "data/normalized/ftc/relations/ftc.jsonl",
    "ftc_entities": "data/normalized/ftc/entities/ftc.jsonl",
    "t64_listed": "data/work/t64/listed_202605_corp_codes.json",
    "manifest_2023": "data/normalized/manifests/ownership_2023.manifest.jsonl",
    "manifest_2024": "data/normalized/manifests/ownership_2024.manifest.jsonl",
    "manifest_2025": "data/normalized/manifests/ownership_2025.manifest.jsonl",
    "selection_stats": "data/work/t72/selection_stats.json",
}


def load_config(path: Path | None = None) -> dict:
    with open(path or DEFAULT_CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)


def code_matches(induty_code: str | None, prefixes: list[str]) -> bool:
    """접두어 비교(자릿수 무관). 빈 값은 불일치."""
    code = (induty_code or "").strip()
    return bool(code) and any(code.startswith(p) for p in prefixes)


def cost_table(documents: int, cfg: dict) -> dict:
    """모델 x (표준, Batch) x k x 불확실성. 문서당 입력 = k*chars + chunks*overhead."""
    c = cfg["cost"]
    out_tok = c["chunks_per_doc"] * c["output_tokens_per_chunk"]
    table: dict[str, Any] = {}
    for model, pr in c["prices_usd_per_mtok"].items():
        for k in c["k_values"]:
            in_tok = k * c["chars_per_doc"] + c["chunks_per_doc"] * c["overhead_tokens_per_chunk"]
            std = documents * (in_tok * pr["input"] + out_tok * pr["output"]) / 1e6
            row = {}
            for mode, mult in (("standard", 1.0), ("batch", c["batch_discount"])):
                for u in c["uncertainty"]:
                    row[f"{mode}_x{u}"] = round(std * mult * u, 2)
            table[f"{model}_k{k}"] = row
    return table


def group_distribution(members: dict[str, set[str]], names: dict[str, str], n: int) -> dict:
    """집단별 상장 계열사 수, 상위 n(10위 동률 전부 포함)."""
    counts = {g: len(m) for g, m in members.items() if m}
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    cutoff = ranked[n - 1][1] if len(ranked) >= n else 0
    top = [g for g, v in ranked if v >= cutoff]
    return {
        "tenth_value": cutoff,
        "top": [{"group_id": g, "name_ko": names.get(g), "listed_count": counts[g]} for g in top],
        "all": [{"group_id": g, "name_ko": names.get(g), "listed_count": v} for g, v in ranked],
    }


def build_universe(master_rows, ftc_rel_rows, ftc_entity_rows, t64_codes, manifests, stats,
                   cfg: dict, inputs: dict | None = None) -> dict:
    markets = set(cfg["listed_markets"])
    master = {r["entity_id"]: r for r in master_rows}
    listed = {c for c, r in master.items() if r.get("market") in markets}
    gnames = {e["entity_id"]: e.get("name_ko") for e in ftc_entity_rows}

    # R2
    cur_date = cfg["group_basis_date"]
    rel_type = cfg["group_rel_type"]
    cur_groups: dict[str, set[str]] = defaultdict(set)  # corp -> groups (202605)
    other_corps: set[str] = set()
    for r in ftc_rel_rows:
        if r.get("rel_type") != rel_type:
            continue
        if r.get("basis_date") == cur_date:
            cur_groups[r["src_id"]].add(r["dst_id"])
        else:
            other_corps.add(r["src_id"])
    in_master = {c for c in cur_groups if c in master}
    if in_master != set(t64_codes):
        raise ValueError(
            f"R2 mismatch: src_id∩master={len(in_master)} vs t64={len(set(t64_codes))}; "
            f"only_here={sorted(in_master - set(t64_codes))[:5]} only_t64={sorted(set(t64_codes) - in_master)[:5]}")
    excluded_e = sorted(in_master - listed)
    past_only = sorted((other_corps & listed) - set(cur_groups))
    G = {c for c in cur_groups if c in listed}

    # R3, R4
    C = {c for c in listed if code_matches(master[c].get("induty_code"), cfg["construction_prefixes"])}
    B_ksic = {c for c in listed if code_matches(master[c].get("induty_code"), cfg["battery_prefixes"])}
    supp = [s["corp_code"] for s in cfg["battery_supplement"]]
    for s in supp:
        if s not in listed:
            raise ValueError(f"R4-b supplement not listed: {s}")
    B = B_ksic | set(supp)
    U = G | C | B

    # R7 proxy
    years = cfg["years"]
    has_doc: dict[int, set[str]] = {}
    for y in years:
        has_doc[y] = {r["corp_code"] for r in manifests[y]
                      if r.get("endpoint") == cfg["proxy_endpoint"] and r.get("rcept_nos")}

    def stratum(c: str) -> str:
        flags = {"construction": c in C, "battery": c in B, "group": c in G}
        for s in cfg["stratum_priority"]:
            if flags[s]:
                return s
        raise AssertionError(c)

    companies = []
    for c in sorted(U):
        m = master[c]
        companies.append({
            "corp_code": c, "name_ko": m.get("name_ko"), "stock_code": m.get("stock_code"),
            "market": m.get("market"), "induty_code": m.get("induty_code"),
            "in_group": c in G, "group_ids": sorted(cur_groups.get(c, [])),
            "is_construction": c in C, "is_battery": c in B,
            "battery_basis": ("KSIC" if c in B_ksic else "SUPPLEMENT") if c in B else None,
            "stratum": stratum(c),
            "docs_proxy": {str(y): c in has_doc[y] for y in years},
        })

    docs_by_year = {str(y): sum(1 for c in U if c in has_doc[y]) for y in years}
    docs_total = sum(docs_by_year.values())
    n = len(U)
    dart_calls = n + docs_total

    strata = {}
    for s in cfg["stratum_priority"]:
        members = [x for x in companies if x["stratum"] == s]
        docs = sum(sum(x["docs_proxy"].values()) for x in members)
        need = cfg["stratum_need"][s]
        strata[s] = {"companies": len(members), "docs": docs,
                     "docs_by_year": {str(y): sum(1 for x in members if x["docs_proxy"][str(y)]) for y in years},
                     "need": need, "docs_lt_2x_need": docs < need * cfg["stratum_min_factor"]}

    # R9, R10
    ct = cost_table(docs_total, cfg)
    b = cfg["bounds"]
    central = ct["sonnet_5_5_k1.3"]["batch_x1.0"]
    ref = cfg["cost"]["reference_d161"]
    flags = {
        "companies_out_of_range": not (b["companies"][0] <= n <= b["companies"][1]),
        "dart_calls_out_of_range": not (b["dart_calls"][0] <= dart_calls <= b["dart_calls"][1]),
        "sonnet_batch_central_over_150": central > b["sonnet_batch_central_max_usd"],
        "dev_plus_central_over_300": b["dev_eval_usd"] + central > b["total_max_usd"],
    }
    flags["user_confirmation_required"] = any(flags.values())

    # R12
    t64_members: dict[str, set[str]] = defaultdict(set)
    r1_members: dict[str, set[str]] = defaultdict(set)
    for c, gs in cur_groups.items():
        for g in gs:
            if c in t64_codes:
                t64_members[g].add(c)
            if c in listed:
                r1_members[g].add(c)
    dist = {"t64_basis": group_distribution(t64_members, gnames, cfg["top_n_groups"]),
            "r1_basis": group_distribution(r1_members, gnames, cfg["top_n_groups"])}
    def has(g: str) -> bool:
        return any(x["group_id"].removeprefix("GRP:") == g for x in dist["t64_basis"]["top"])
    tie_missing = [g for g in cfg["tie_groups_expected"] if not has(g)]

    def ov(a, b2): return len(a & b2)
    counts = {
        "master_total": len(master), "listed_base": len(listed),
        "group_listed": len(G), "construction": len(C),
        "battery": len(B), "battery_ksic": len(B_ksic), "battery_supplement": len(supp),
        "universe": n,
        "overlap": {"G_and_C": ov(G, C), "G_and_B": ov(G, B), "C_and_B": ov(C, B), "G_and_C_and_B": len(G & C & B)},
        "strata": {s: strata[s]["companies"] for s in strata},
        "groups_202605": len({g for gs in cur_groups.values() for g in gs}),
    }
    return {
        "version": cfg["version"],
        "inputs": inputs or {},
        "definition": {
            "listed_markets": cfg["listed_markets"], "group_basis_date": cur_date,
            "construction_prefixes": cfg["construction_prefixes"],
            "battery_prefixes": cfg["battery_prefixes"], "battery_supplement": supp,
            "years": years, "stratum_priority": cfg["stratum_priority"],
        },
        "companies": companies,
        "excluded": {
            "group_unlisted_E": [{"corp_code": c, "name_ko": master[c].get("name_ko"),
                                  "market": master[c].get("market")} for c in excluded_e],
            "group_unlisted_E_count": len(excluded_e),
            "past_group_only_listed_count": len(past_only),
        },
        "counts": counts,
        "estimates": {
            "docs_proxy_by_year": docs_by_year, "docs_proxy_total": docs_total,
            "dart_calls": dart_calls, "dart_calls_formula": "N + sum(docs)",
            "cost_usd": ct,
            "cost_reference_d161": ref,
            "strata": strata,
            "group_distribution": dist,
            "tie_groups_missing": tie_missing,
            "t72_inputs": {"numerator_sum": sum(d["numerator"] for d in stats["documents"]),
                           "documents": len(stats["documents"]),
                           "chunks": stats["summary"]["chunks"]},
            "r10": {"sonnet_batch_k1.3_central": central,
                    "dev_eval_plus_central": round(b["dev_eval_usd"] + central, 2),
                    "haiku_batch_k1.3_central": ct["haiku_5_5_k1.3"]["batch_x1.0"],
                    "range_0.5x_2x": [ct["sonnet_5_5_k1.3"]["batch_x0.5"], ct["sonnet_5_5_k1.3"]["batch_x2.0"]],
                    "balance_usd": cfg["cost"]["balance_usd"], "flags": flags},
        },
    }


def _jsonl(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def run(out: Path, root: Path = ROOT, config: Path | None = None) -> dict:
    cfg = load_config(config)
    paths = {k: root / v for k, v in INPUT_PATHS.items()}
    inputs = {k: {"path": INPUT_PATHS[k], "md5": _md5(p)} for k, p in paths.items()}
    manifests = {y: _jsonl(paths[f"manifest_{y}"]) for y in cfg["years"]}
    with open(paths["t64_listed"], encoding="utf-8") as f:
        t64 = set(json.load(f))
    with open(paths["selection_stats"], encoding="utf-8") as f:
        stats = json.load(f)
    result = build_universe(_jsonl(paths["master"]), _jsonl(paths["ftc_relations"]),
                            _jsonl(paths["ftc_entities"]), t64, manifests, stats, cfg, inputs)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(dumps(result).encode("utf-8"))
    return result


def dumps(obj: dict) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=1) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/normalized/universe/m2_universe.json")
    ap.add_argument("--config", default=None)
    a = ap.parse_args(argv)
    res = run(Path(a.out), config=Path(a.config) if a.config else None)
    print(json.dumps({"universe": res["counts"]["universe"], "docs": res["estimates"]["docs_proxy_total"],
                      "dart_calls": res["estimates"]["dart_calls"],
                      "flags": res["estimates"]["r10"]["flags"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
