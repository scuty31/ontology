from datetime import date
from itertools import product

from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

HS = ["HOLDS_SHARES"]
LISTED = {"KOSPI", "KOSDAQ", "KONEX"}


def _iso(value):
    return value.isoformat() if isinstance(value, date) else value


def query(svc: GraphService, finder: PathFinder, cq: str, inputs: dict):
    """Return projected rows and all API edges to audit."""
    args = dict(inputs)
    if "as_of" in args and isinstance(args["as_of"], str):
        args["as_of"] = date.fromisoformat(args["as_of"])
    if cq in {"CQ-03", "CQ-05"}:
        items = finder.exposure(args.pop("entity_id"), rel_types=HS, **args)
        edges = [edge for item in items for path in item.paths for edge in path.edges]
        if cq == "CQ-03":
            return [[item.entity.entity_id, item.entity.name_ko, path.hops, "|".join(reversed(path.node_ids))]
                    for item in items for path in item.paths
                    if all(edge.traversed == "BACKWARD" for edge in path.edges)], edges
        return [[item.entity.entity_id, item.entity.name_ko, item.hops, item.side,
                 "|".join(item.paths[0].node_ids)] for item in items], edges
    if cq == "CQ-04":
        paths = finder.find_paths(args.pop("src"), args.pop("dst"), rel_types=HS, **args)
        return paths, [edge for path in paths for edge in path.edges]
    if cq == "CQ-06":
        edge = svc.get_relation(args["relation_id"])
        if edge is None:
            return [], []
        rows = [
            [edge.rel_type, edge.src_id, edge.dst_id, *[_iso(edge.props.get(key))
             for key in ("basis_date", "disclosed_at", "valid_to")], edge.method, edge.confidence,
             ev.evidence_id, ev.source_type, ev.rcept_no, ev.report_name, ev.bsns_year, _iso(ev.rcept_dt),
             ev.api_endpoint, ev.doc_locator, ev.snippet, ev.url, ev.filer_id]
            for ev in svc.get_evidence(edge.evidence_ids)
        ]
        return rows, [edge]
    entity_id = args.pop("entity_id")
    if cq == "CQ-07":
        e = svc.get_entity(entity_id)
        return ([[e.entity_id, e.name_ko, e.market, e.market in LISTED, e.stock_code, e.induty_code,
                  (e.induty_code or "")[:2] or None, e.corp_reg_no, e.is_resolved]] if e else []), []
    if cq == "CQ-09":
        return [[e.entity_id, e.name_ko, e.market, e.induty_code, e.induty_code[:2]]
                for e in svc.get_industry_peers(entity_id, **args)], []
    target = svc.get_entity(entity_id) if cq == "CQ-08" else None
    if cq == "CQ-08" and (target is None or target.market != "UNLISTED"):
        return [], []
    outbound = cq == "CQ-01"
    edges = svc.get_relations(entity_id, direction="OUT" if outbound else "IN", rel_types=HS, **args)
    rows = []
    total = sum((edge.props.get("share_ratio") or 0) for edge in edges
                if edge.props.get("holder_role") and edge.props.get("share_class") == "COMMON")
    for edge in edges:
        p = edge.props
        if cq == "CQ-02" and not p.get("holder_role"):
            continue
        e = svc.get_entity(edge.dst_id if outbound else edge.src_id)
        common = [p.get("share_class") or "UNSPECIFIED", p.get("share_ratio")]
        basis = _iso(p.get("basis_date"))
        if outbound:
            rows.append([e.entity_id, e.name_ko, e.market, *common, p.get("shares"),
                         p.get("book_value_krw"), basis, edge.relation_id])
        elif cq == "CQ-02":
            rows.append([e.entity_id, e.name_ko, e.kind, p["holder_role"], p.get("holder_relation_raw"),
                         *common, p.get("shares"), basis, edge.relation_id, total])
        elif e.market in LISTED:
            rows.append([e.entity_id, e.name_ko, e.market, *common, p.get("book_value_krw"),
                         basis, edge.confidence, edge.relation_id])
    return rows, edges


def path_rows(svc: GraphService, paths, evidence):
    rows = []
    for path in paths:
        variants = [[edge, *(svc.get_relation(rid) for rid in edge.props.get("alt_relation_ids", []))]
                    for edge in path.edges]
        for combination in product(*variants):
            if any(edge is None for edge in combination):
                raise ValueError("alternate relation is missing")
            receipts = [next((evidence[eid].rcept_no for eid in edge.evidence_ids if eid in evidence), "")
                        for edge in combination]
            rows.append([path.hops, "|".join(path.node_ids), "".join(e.traversed[0] for e in path.edges),
                         "|".join(e.relation_id for e in combination), "|".join(r or "" for r in receipts)])
    return rows
