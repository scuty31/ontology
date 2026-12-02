"""resolve_report.csv(이름·결과·방법·점수·후보·후보 출처)와 방법별·출처별 해소율 리포트.

candidate_source = 선택된 entity_id 의 출처 MASTER(상장사 마스터)/DIRECTORY(corpCode 이름표), UNRESOLVED·PERSON은 빈칸
(D-76 조건 5, D-84 — Resolution.candidate_source 와 같은 이름).
"""
from __future__ import annotations

import csv
import os
from collections import Counter, defaultdict
from pathlib import Path

from kgraph.resolve.relations import ResolveLog
from kgraph.resolve.resolver import Resolver

REPORT_COLUMNS = [
    "role", "endpoint", "filer_id", "filer_name", "name_raw", "name_clean", "kind_hint", "entity_id", "entity_name",
    "entity_market", "candidate_source", "method", "detail", "score", "foreign_like", "candidates",
    "relation_count", "rcept_no",
    "evidence_url", "resolver_version",
]
METHODS = ["CORP_CODE", "EXACT", "ALIAS", "FUZZY", "UNRESOLVED", "PERSON"]
RESOLVED = {"CORP_CODE", "EXACT", "ALIAS", "FUZZY"}
ENDPOINT_LABEL = {"otrCprInvstmntSttus": "타법인출자", "hyslrSttus": "최대주주"}


def _name(resolver: Resolver, eid: str) -> str:
    e = resolver.get_entity(eid)
    return e.name_ko if e else ""


def report_rows(log: ResolveLog, resolver: Resolver) -> list[dict]:
    out = []
    for row in log.rows.values():
        r = row.resolution
        ent = resolver.get_entity(r.entity_id)
        out.append({
            "role": row.role, "endpoint": row.endpoint, "filer_id": row.filer_id,
            "filer_name": _name(resolver, row.filer_id), "name_raw": " ".join(row.name_raw.split()),
            "name_clean": r.name_clean, "kind_hint": row.kind_hint, "entity_id": r.entity_id,
            "entity_name": ent.name_ko if ent else r.name_clean,
            "entity_market": ent.market if ent else "",
            "candidate_source": r.candidate_source or "",
            "method": r.method, "detail": r.detail, "score": f"{r.score:.4f}",
            "foreign_like": "Y" if r.foreign_like else "N",
            "candidates": "; ".join(f"{i}:{_name(resolver, i)}:{s:.3f}" for i, s in r.candidates),
            "relation_count": row.count, "rcept_no": row.rcept_no, "evidence_url": row.evidence_url,
            "resolver_version": resolver.version,
        })
    return out


def write_report_csv(path: Path, rows: list[dict]) -> int:
    """사람이 엑셀로 열 수 있게 utf-8-sig (1장 2항)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=REPORT_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(tmp, path)
    return len(rows)


def summarize(rows: list[dict]) -> dict:
    """(API, 역할)별 방법 분포. 두 단위: 고유 이름 행(report row) / 관계 끝점(relation_count 가중).
    해소율 = (CORP_CODE+EXACT+ALIAS+FUZZY) / (PERSON 제외 전체). 원문명 해소 대상(corp_code 없는 쪽)도 따로 낸다."""
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[f"{r['endpoint']}/{r['role']}"].append(r)
        if r["method"] != "CORP_CODE":
            groups["ALL_NAME_REFS"].append(r)
    out: dict = {}
    for g, rs in sorted(groups.items()):
        uniq = Counter(r["method"] for r in rs)
        edges = Counter()
        for r in rs:
            edges[r["method"]] += int(r["relation_count"])
        det = Counter(r["detail"] or "-" for r in rs)
        fl = sum(1 for r in rs if r["foreign_like"] == "Y")

        def _rate(c: Counter) -> float | None:
            den = sum(v for k, v in c.items() if k != "PERSON")
            return round(sum(c[k] for k in RESOLVED) / den, 4) if den else None

        # 출처별(D-76 조건 5): 해소된 이름·끝점을 MASTER/DIRECTORY 로 나눈다. 해소율 분모는 위와 같다(PERSON 제외).
        src_names, src_edges = Counter(), Counter()
        for r in rs:
            if r["method"] in RESOLVED:
                src = r.get("candidate_source", "") or "OTHER"
                src_names[src] += 1
                src_edges[src] += int(r["relation_count"])
        den_n = sum(v for k, v in uniq.items() if k != "PERSON")
        den_e = sum(v for k, v in edges.items() if k != "PERSON")
        out[g] = {
            "names": {m: uniq.get(m, 0) for m in METHODS}, "names_total": sum(uniq.values()),
            "resolved_by_source_names": dict(sorted(src_names.items())),
            "resolved_by_source_edges": dict(sorted(src_edges.items())),
            "resolution_rate_by_source_edges": {k: round(v / den_e, 4) for k, v in sorted(src_edges.items())}
            if den_e else {},
            "resolution_rate_by_source_names": {k: round(v / den_n, 4) for k, v in sorted(src_names.items())}
            if den_n else {},
            "edges": {m: edges.get(m, 0) for m in METHODS}, "edges_total": sum(edges.values()),
            "resolution_rate_names": _rate(uniq), "resolution_rate_edges": _rate(edges),
            "foreign_like_names": fl, "detail_top": dict(det.most_common(12)),
        }
    return out


def render_summary_md(summary: dict, meta: dict) -> str:
    lines = ["# F-08 해소 리포트", ""]
    for k, v in meta.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("해소율 = (CORP_CODE+EXACT+ALIAS+FUZZY) / (PERSON 제외). names = 고유 (제출회사, 원문명) 행, "
                 "edges = 관계 끝점 수.")
    for g, s in summary.items():
        ep, _, role = g.partition("/")
        title = f"{ENDPOINT_LABEL.get(ep, ep)} {role}" if role else g
        lines += ["", f"## {title}", "",
                  "| 방법 | 이름 수 | 비율 | 끝점 수 | 비율 |", "|---|---:|---:|---:|---:|"]
        for m in METHODS:
            n, e = s["names"][m], s["edges"][m]
            if n == 0 and e == 0:
                continue
            lines.append(f"| {m} | {n} | {n / max(1, s['names_total']):.1%} | {e} | "
                         f"{e / max(1, s['edges_total']):.1%} |")
        lines.append(f"| 합계 | {s['names_total']} | | {s['edges_total']} | |")
        rn, re_ = s["resolution_rate_names"], s["resolution_rate_edges"]
        lines.append("")
        lines.append(f"- 해소율: 이름 {rn if rn is None else f'{rn:.1%}'}, 끝점 {re_ if re_ is None else f'{re_:.1%}'}"
                     f" / foreign_like 이름 {s['foreign_like_names']}")
        lines.append(f"- 출처별 해소 끝점(MASTER/DIRECTORY): {s.get('resolved_by_source_edges', {})}, "
                     f"해소율 {s.get('resolution_rate_by_source_edges', {})}")
        lines.append(f"- detail 상위: {s['detail_top']}")
    return "\n".join(lines) + "\n"
