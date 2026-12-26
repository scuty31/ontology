"""T-108: `exposure` 거르기(F-12 "거르기 규칙" v0.2.18).

- 비DB: 명세 예시 G1~G8, 경계값, 조건 없음의 여러 표현, 기준 구현(위치별 후보 전부 조합)과의 무작위 비교, 응답 일관성,
  합집합·페이지, 변경 전 사본과의 무필터 비교.
- 7688(mini_graph): 거르지 않은 `exposure`·`find_paths` 가 변경 전 사본과 같다.

기준 구현(`reference`)은 `paths.py` 의 선택 함수를 부르지 않는다. `LegacyFinder` 는 커밋 aac12dc 의 코드를 그대로 옮긴 것이다.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from datetime import date
from itertools import combinations, permutations, product
from typing import Any, get_args

import pytest

from kgraph.common.ids import make_path_id
from kgraph.common.models import Entity, ExposureItem, Path, RelType
from kgraph.query import paths as paths_mod
from kgraph.query.paths import (
    DEFAULT_EXPOSURE_LIMIT, DEFAULT_PATH_LIMIT, DEFAULT_TRAVERSAL_TYPES, MAX_EXPOSURE_LIMIT, MAX_PATH_LIMIT,
    MAX_PATH_ROWS, MAX_REPR_PATHS, PathFinder, Side, _check_max_hops, _check_page, _exposure_query, _paths_query,
    _snap_key, _snap_order,
)
from kgraph.query.service import GraphService, _as_date

UP, DOWN, MIX = "UPSTREAM", "DOWNSTREAM", "MIXED"
ALL_SIDES = [UP, DOWN, MIX]
SUBSETS = [list(c) for n in range(4) for c in combinations(ALL_SIDES, n)]
D1, D2 = date(2023, 12, 31), date(2024, 12, 31)


# ====================================================================== 변경 전 사본 (aac12dc)
def _passes_share_filter(path: Path, minimum: float) -> bool:
    for edge in path.edges:
        if edge.rel_type == "HOLDS_SHARES":
            ratio = edge.props.get("share_ratio")
            if not isinstance(ratio, (int, float)) or not ratio >= minimum:
                return False
    return True


class LegacyFinder(PathFinder):
    """aac12dc 의 선택·공개 API 메서드 사본. 탐색(`_fetch_rows`·`_group_by_nodes`)은 이번에 바뀌지 않아 상속한다."""

    @staticmethod
    def _represent(ns: tuple[str, ...], slots: list[list[PathEdge]], min_confidence: float) -> Path | None:
        chosen: list[PathEdge] = []
        for cands in slots:
            best_by_key: dict[tuple, PathEdge] = {}
            for e in sorted(cands, key=_snap_order):
                best_by_key.setdefault(_snap_key(e), e)                 # 스냅샷 선택(그룹별 첫 건)
            survivors = [e for e in best_by_key.values() if e.confidence >= min_confidence]
            if not survivors:
                return None
            survivors.sort(key=lambda e: (-e.confidence, _snap_order(e)))
            rep = survivors[0]
            alts = [e for e in survivors[1:]]
            if alts:
                props = dict(rep.props)
                props["alt_relation_ids"] = [a.relation_id for a in alts]
                props["alt_evidence_ids"] = list(dict.fromkeys(x for a in alts for x in a.evidence_ids))
                rep = rep.model_copy(update={"props": props})
            chosen.append(rep)
        score = math.prod(e.confidence for e in chosen)
        return Path(path_id=make_path_id([e.relation_id for e in chosen]), node_ids=list(ns), edges=chosen,
                    hops=len(chosen), score=score)

    def _paths(self, rows: list[dict[str, Any]], min_confidence: float) -> list[Path]:
        out = []
        for ns, slots in self._group_by_nodes(rows).items():
            p = self._represent(ns, slots, min_confidence)
            if p is not None:
                out.append(p)
        out.sort(key=lambda p: (p.hops, -(p.score or 0.0), p.node_ids))
        return out

    @staticmethod
    def _side(paths: list[Path]) -> str:
        dirs = {e.traversed for p in paths for e in p.edges}
        if dirs == {"BACKWARD"}:
            return "UPSTREAM"       # 모든 홉이 BACKWARD: 상장사 -> ... -> X 출자
        if dirs == {"FORWARD"}:
            return "DOWNSTREAM"     # 모든 홉이 FORWARD: X -> ... -> 상장사
        return "MIXED"

    def find_paths(self, src_id: str, dst_id: str, max_hops: int = 4, rel_types: list[RelType] | None = None,
                   as_of: date | None = None, min_confidence: float = 0.0, limit: int = DEFAULT_PATH_LIMIT,
                   exclude_persons: bool = True, offset: int = 0) -> list[Path]:
        """src 와 dst 사이 경로(방향 무시). 짧은 경로 우선, 같은 길이는 엣지 confidence 곱 내림차순.
        노드열마다 대표 경로 1개(평행 관계는 대표 엣지 + alt_* props). 없으면 []."""
        hops = _check_max_hops(max_hops)
        _check_page(limit, offset, MAX_PATH_LIMIT)
        types = self._svc._check_rel_types(rel_types or DEFAULT_TRAVERSAL_TYPES)
        if src_id == dst_id:
            self.last_query_info = {"rows": 0, "truncated": False,
                                    "result_candidates": 0, "result_limited": False}
            return []
        match = (f"MATCH (a:Entity {{entity_id: $src}}), (b:Entity {{entity_id: $dst}}) "
                 f"MATCH p = (a)-[:{types}*1..{hops}]-(b)")
        rows = self._fetch_rows(_paths_query(types, hops, exclude_persons), (match, ""),
                                {"src": src_id, "dst": dst_id}, exclude_persons, _as_date(as_of))
        paths = self._paths(rows, float(min_confidence))
        end = offset + limit
        self.last_query_info.update(result_candidates=len(paths), result_limited=len(paths) > end)
        return paths[offset:end]

    def exposure(self, entity_id: str, max_hops: int = 3, rel_types: list[RelType] | None = None,
                 as_of: date | None = None, listed_only: bool = True, min_confidence: float = 0.0,
                 limit: int = DEFAULT_EXPOSURE_LIMIT, exclude_persons: bool = True,
                 sides: list[Side] | None = None, min_share_ratio: float | None = None,
                 offset: int = 0) -> list[ExposureItem]:
        """entity 에서 max_hops 이내로 닿는 기업. 홉(최소) 오름차순, 같은 홉은 경로(노드열) 수 내림차순, entity_id.
        side 는 최소 홉 경로들만으로 판정(모두 BACKWARD=UPSTREAM, 모두 FORWARD=DOWNSTREAM, 그 외 MIXED).
        대표 경로는 (홉, 점수 내림차순) 상위 3개."""
        hops = _check_max_hops(max_hops)
        _check_page(limit, offset, MAX_EXPOSURE_LIMIT)
        if sides is not None and any(side not in get_args(Side) for side in sides):
            raise ValueError("invalid exposure side")
        if min_share_ratio is not None and (
            isinstance(min_share_ratio, bool)
            or not isinstance(min_share_ratio, (int, float))
            or not 0 <= min_share_ratio <= 100
        ):
            raise ValueError("min_share_ratio must be 0..100")
        types = self._svc._check_rel_types(rel_types or DEFAULT_TRAVERSAL_TYPES)
        label = "Listed" if listed_only else "Entity"
        match = (f"MATCH (x:Entity {{entity_id: $x}}) "
                 f"MATCH p = (x)-[:{types}*1..{hops}]-(y:{label})")
        rows = self._fetch_rows(_exposure_query(types, hops, label, exclude_persons), (match, "y <> x AND "),
                                {"x": entity_id}, exclude_persons, _as_date(as_of))
        by_target: dict[str, list[dict[str, Any]]] = {}
        for r in rows:
            by_target.setdefault(r["path_ids"][-1], []).append(r)
        items: list[tuple[int, int, str, str, list[Path]]] = []
        for tid, trows in by_target.items():
            paths = self._paths(trows, float(min_confidence))
            if not paths:
                continue
            hops = paths[0].hops
            side = self._side([path for path in paths if path.hops == hops])
            if sides is not None and side not in sides:
                continue
            path_count = len(paths)
            if min_share_ratio:
                paths = [path for path in paths if _passes_share_filter(path, min_share_ratio)]
                if not paths:
                    continue
            items.append((hops, -path_count, tid, side, paths))
        items.sort(key=lambda t: (t[0], t[1], t[2]))
        end = offset + limit
        self.last_query_info.update(result_candidates=len(items), result_limited=len(items) > end)
        items = items[offset:end]
        ents = {e.entity_id: e for e in self._entities([t[2] for t in items])}
        return [ExposureItem(entity=ents[tid], hops=h, paths=paths[:MAX_REPR_PATHS], side=side)  # type: ignore[arg-type]
                for h, _, tid, side, paths in items if tid in ents]


# ====================================================================== 작은 그래프
def edge(src, dst, ratio: Any = 30.0, *, conf=0.9, kind="HOLDS_SHARES", cls=None, holder=None, basis=D1,
         disclosed=None, shares=None, rid=None):
    return dict(src=src, dst=dst, ratio=ratio, conf=conf, kind=kind, cls=cls, holder=holder, basis=basis,
                disclosed=disclosed, shares=shares, rid=rid)


def numbered(edges):
    return [dict(e, rid=e["rid"] or f"rel:{i:03d}") for i, e in enumerate(edges)]


def sequences(edges, x, max_hops):
    """x 에서 시작하는 노드 중복 없는 노드열(1..max_hops)과 위치별 엣지 목록."""
    between: dict[frozenset, list] = {}
    for e in edges:
        between.setdefault(frozenset((e["src"], e["dst"])), []).append(e)
    nodes = sorted({n for e in edges for n in (e["src"], e["dst"])})
    frontier = [((x,), [])]
    for _ in range(max_hops):
        frontier = [(ns + (n,), slots + [between[frozenset((ns[-1], n))]])
                    for ns, slots in frontier for n in nodes if n not in ns and frozenset((ns[-1], n)) in between]
        yield from frontier


class FakeService:
    """압축 질의 레코드와 같은 모양을 돌려주는 가짜 서비스."""
    _edge = staticmethod(GraphService._edge)
    _entity = staticmethod(GraphService._entity)
    _check_rel_types = staticmethod(GraphService._check_rel_types)

    def __init__(self, edges, max_hops, x="X"):
        self.edges = edges
        rels = [{"key": e["rid"], "rel_type": e["kind"], "src_id": e["src"], "dst_id": e["dst"], "props": {
            "relation_id": e["rid"], "confidence": e["conf"], "method": "STRUCTURED_API", "evidence_ids": [f"ev:{e['rid']}"],
            "basis_date": e["basis"], "disclosed_at": e["disclosed"], "share_ratio": e["ratio"],
            "share_class": e["cls"], "share_count": e["shares"],
            **({"holder_role": e["holder"]} if e["holder"] else {})}} for e in edges]
        groups = [{"path_ids": list(ns), "n": math.prod(map(len, slots)), "slots": [[e["rid"] for e in s] for s in slots]}
                  for ns, slots in sequences(edges, x, max_hops)]
        self.record = {"groups": groups, "rels": rels}

    def _run(self, query, **params):
        if "ids" in params:
            return [{"p": {"entity_id": i, "name_ko": i, "kind": "ORG"}} for i in params["ids"]]
        return [self.record]


def finder(edges, max_hops=2, cls=PathFinder):
    return cls(FakeService(numbered(edges), max_hops), hub_ids=[])


def ask(edges, max_hops=2, **kw):
    """거른 결과: {기업: (hops, side, [(노드열, [지분율])])}"""
    out = {}
    for item in finder(edges, max_hops).exposure("X", max_hops=max_hops, **kw):
        out[item.entity.entity_id] = (item.hops, item.side, [
            ("".join(p.node_ids), [e.props.get("share_ratio") for e in p.edges]) for p in item.paths])
    return out


# ---------------------------------------------------------------------- 명세 예시 G1~G8
G1 = [edge("X", "Y", 9.44), edge("Y", "X", 39.72)]
G2 = [edge("X", "Y", 26.13, cls="COMMON"), edge("X", "Y", 0.86, cls="PREFERRED")]
G3 = [edge("X", "Y", 6, cls="COMMON"), edge("X", "Y", 5, cls="PREFERRED")]
G4 = [edge("X", "Y", 0.5), edge("X", "A", 30), edge("A", "Y", 20)]
G5 = [edge("X", "A", 5), edge("A", "X", 40), edge("A", "Y", 50)]
G6 = [edge("X", "A"), edge("A", "Y"), edge("Y", "B"), edge("B", "X")]
G7 = [edge("Y", "X"), edge("X", "A"), edge("A", "Y")]
G8 = [edge("X", "Y", 2), edge("A", "X", 30), edge("A", "Y", 30)]


@pytest.mark.parametrize("graph,kw,expected", [
    pytest.param(G1, {"min_share_ratio": 10}, (1, UP, [("XY", [39.72])]), id="G1-10"),
    pytest.param(G1, {"sides": [DOWN]}, (1, DOWN, [("XY", [9.44])]), id="G1-DOWN"),
    pytest.param(G1, {"sides": [UP]}, (1, UP, [("XY", [39.72])]), id="G1-UP"),
    pytest.param(G1, {"sides": [MIX]}, None, id="G1-MIXED"),
    pytest.param(G1, {"min_share_ratio": 10, "sides": [DOWN]}, None, id="G1-10-DOWN"),
    pytest.param(G2, {"min_share_ratio": 10}, (1, DOWN, [("XY", [26.13])]), id="G2-10"),
    pytest.param(G3, {"min_share_ratio": 10}, None, id="G3-10"),
    pytest.param(G4, {"min_share_ratio": 10}, (2, DOWN, [("XAY", [30, 20])]), id="G4-10"),
    pytest.param(G5, {"sides": [DOWN]}, (2, DOWN, [("XAY", [5, 50])]), id="G5-DOWN"),
    pytest.param(G5, {"sides": [MIX]}, (2, MIX, [("XAY", [40, 50])]), id="G5-MIXED"),
    pytest.param(G5, {"sides": [UP]}, None, id="G5-UP"),
    pytest.param(G5, {"min_share_ratio": 10}, (2, MIX, [("XAY", [40, 50])]), id="G5-10"),
    pytest.param(G5, {"min_share_ratio": 10, "sides": [DOWN]}, None, id="G5-10-DOWN"),
    pytest.param(G6, {"sides": [UP]}, (2, UP, [("XBY", [30, 30])]), id="G6-UP"),
    pytest.param(G6, {"sides": [DOWN]}, (2, DOWN, [("XAY", [30, 30])]), id="G6-DOWN"),
    pytest.param(G6, {"sides": [MIX]}, (2, MIX, [("XAY", [30, 30]), ("XBY", [30, 30])]), id="G6-MIXED"),
    pytest.param(G6, {"sides": [UP, DOWN]}, (2, UP, [("XBY", [30, 30])]), id="G6-UP-DOWN"),
    pytest.param(G7, {"sides": [DOWN]}, (2, DOWN, [("XAY", [30, 30])]), id="G7-DOWN"),
    pytest.param(G7, {}, (1, UP, [("XY", [30]), ("XAY", [30, 30])]), id="G7-unfiltered"),
    pytest.param(G8, {"min_share_ratio": 10, "sides": [DOWN]}, None, id="G8-10-DOWN"),
])
def test_spec_examples(graph, kw, expected):
    for order in (graph, graph[::-1]):          # 입력 순서와 무관
        assert ask(order, **kw).get("Y") == expected


def test_g2_rejected_edge_not_in_alternatives():
    path = finder(G2).exposure("X", min_share_ratio=10)[0].paths[0]
    assert "alt_relation_ids" not in path.edges[0].props and "alt_evidence_ids" not in path.edges[0].props
    both = finder(G2).exposure("X", min_share_ratio=0.5)[0].paths[0].edges[0].props
    assert len(both["alt_relation_ids"]) == len(both["alt_evidence_ids"]) == 1


def test_g8_was_returned_before_the_change():
    kw = {"max_hops": 2, "min_share_ratio": 10, "sides": [DOWN]}
    assert "Y" in [i.entity.entity_id for i in finder(G8, cls=LegacyFinder).exposure("X", **kw)]
    assert "Y" not in [i.entity.entity_id for i in finder(G8).exposure("X", **kw)]


# ---------------------------------------------------------------------- 경계값
@pytest.mark.parametrize("ratio,minimum,passes", [
    (10, 10, True), (10.0, 10, True), (9.99, 10, False), (None, 1, False), ("-", 1, False), (0.0, 1, False),
    (0.0, 0.01, False), (100, 100, True),
])
def test_share_boundary(ratio, minimum, passes):
    assert ("Y" in ask([edge("X", "Y", ratio)], 1, min_share_ratio=minimum)) is passes


def test_zero_shares_judged_by_ratio_only():
    assert "Y" in ask([edge("X", "Y", 2.0, shares=0)], 1, min_share_ratio=1)


def test_other_relation_types_pass_share_condition():
    graph = [edge("X", "A", None, kind="GUARANTEES"), edge("A", "Y", 50)]
    assert set(ask(graph, min_share_ratio=10)) == {"A", "Y"}
    assert set(ask([graph[0], edge("A", "Y", 5)], min_share_ratio=10)) == {"A"}


def test_latest_snapshot_is_not_replaced_by_older_value():
    graph = [edge("X", "Y", 8, basis=D2), edge("X", "Y", 12, basis=D1)]
    assert ask(graph, 1, min_share_ratio=10) == {}
    assert ask(graph, 1, min_share_ratio=8)["Y"][2] == [("XY", [8])]


def test_min_confidence_applies_before_filter():
    graph = [edge("X", "Y", 40, conf=0.5, cls="COMMON"), edge("X", "Y", 5, conf=0.9, cls="PREFERRED")]
    assert "Y" in ask(graph, 1, min_share_ratio=10)
    assert ask(graph, 1, min_share_ratio=10, min_confidence=0.8) == {}


def test_mixed_third_path_replaced():
    """score 상위 3개가 모두 DOWNSTREAM 이고 네 번째·다섯 번째만 UPSTREAM 이면 세 번째 자리에 네 번째를 보여 준다."""
    graph = []
    for mid, conf, up in (("A", 1.0, 0), ("B", 0.95, 0), ("C", 0.9, 0), ("D", 0.8, 1), ("E", 0.7, 1)):
        graph += [edge(mid, "X", conf=conf), edge("Y", mid, conf=conf)] if up else [
            edge("X", mid, conf=conf), edge(mid, "Y", conf=conf)]
    for kw in ({"min_share_ratio": 10}, {"sides": [MIX]}):
        hops, side, shown = ask(graph, **kw)["Y"]
        assert (hops, side, [p[0] for p in shown]) == (2, MIX, ["XAY", "XBY", "XDY"])
    assert [p[0] for p in ask(graph)["Y"][2]] == ["XAY", "XBY", "XCY"]       # 거르지 않으면 지금처럼 상위 3개


def test_mixed_swap_tie_prefers_last_position():
    graph = [edge("X", "A", 11, rid="f1"), edge("A", "X", 12, conf=0.5, rid="b1"),
             edge("A", "Y", 13, rid="f2"), edge("Y", "A", 14, conf=0.5, rid="b2")]
    path = next(i for i in finder(graph).exposure("X", max_hops=2, sides=[MIX]) if i.entity.entity_id == "Y").paths[0]
    assert [e.relation_id for e in path.edges] == ["f1", "b2"]
    assert [e.props["alt_relation_ids"] for e in path.edges] == [["b1"], ["f2"]]


# ---------------------------------------------------------------------- 조건 없음의 여러 표현
@pytest.mark.parametrize("graph", [G1, G2, G4, G5, G6, G7, G8])
@pytest.mark.parametrize("kw", [{"sides": []}, {"min_share_ratio": 0}, {"min_share_ratio": 0.0}, {"sides": [], "min_share_ratio": 0},
                                *({"sides": list(p)} for p in permutations(ALL_SIDES)), {"sides": [MIX, UP, MIX, DOWN, UP]}])
def test_no_condition_equals_omitted(graph, kw, monkeypatch):
    base, other = finder(graph), finder(graph)
    want = base.exposure("X")
    monkeypatch.setattr(other, "_filtered", None)        # 거르기 코드를 거치지 않는다
    assert dump(other.exposure("X", **kw)) == dump(want) and want
    assert other.last_query_info == base.last_query_info


@pytest.mark.parametrize("kw", [{"sides": ["OUT"]}, {"sides": [UP, "x"]}, {"min_share_ratio": -0.1},
                                {"min_share_ratio": 100.1}, {"min_share_ratio": math.nan}])
def test_invalid_filters_still_rejected(kw):
    with pytest.raises(ValueError):
        finder(G1).exposure("X", **kw)


def dump(items):
    return [i.model_dump(mode="json") for i in items]


# ====================================================================== 기준 구현 (전부 조합)
def ref_candidates(slot, start, min_conf):
    """한 위치의 후보: 스냅샷 그룹에서 가장 최근 것만, 신뢰도 기준 적용, 순위 순."""
    oldest = date(1, 1, 1)

    def newer_first(e):
        return (oldest - (e["basis"] or oldest), oldest - (e["disclosed"] or oldest), -e["conf"], e["rid"])

    groups: dict[tuple, list] = {}
    for e in slot:
        groups.setdefault((e["kind"], e["src"], e["dst"], e["cls"] or "UNSPECIFIED", bool(e["holder"])), []).append(e)
    kept = [min(g, key=newer_first) for g in groups.values()]
    kept = sorted([e for e in kept if e["conf"] >= min_conf], key=newer_first)
    kept = sorted(kept, key=lambda e: e["conf"], reverse=True)          # 안정 정렬
    return [dict(e, dir="F" if e["src"] == start else "B") for e in kept]


def ref_share_ok(e, share):
    if not share or e["kind"] != "HOLDS_SHARES":
        return True
    return type(e["ratio"]) in (int, float) and e["ratio"] >= share


def ref_side(chosen):
    seen = "".join(sorted({e["dir"] for p in chosen for e in p["edges"]}))
    return {"B": UP, "F": DOWN, "BF": MIX}[seen]


def ref_best(combos):
    top = max(c["score"] for c in combos)
    return min((c for c in combos if c["score"] == top), key=lambda c: c["rank"])


def reference(edges, x, max_hops, *, min_conf=0.0, share=None, sides=(), seen=None):
    """F-12 "거르기 규칙"을 위치별 후보 전부 조합으로 계산한다. 반환: 정렬된 기업 목록(자르기 전)."""
    seen = Counter() if seen is None else seen
    wanted = [s for s in ALL_SIDES if s in sides]
    if len(wanted) == 3:
        wanted = []
    filtering = bool(share or wanted)
    by_target: dict[str, list] = {}
    for ns, slots in sequences(edges, x, max_hops):
        cands = [ref_candidates(slot, ns[i], min_conf) for i, slot in enumerate(slots)]
        combos = []
        for ranks in product(*(range(len(c)) for c in cands)):
            es = [c[r] for c, r in zip(cands, ranks)]
            if all(ref_share_ok(e, share) for e in es):
                combos.append({"ns": ns, "edges": es, "rank": ranks, "score": math.prod(e["conf"] for e in es)})
        if combos:
            by_target.setdefault(ns[-1], []).append((cands, combos))

    def finish(cands, combo, direction=None):
        alts = [[e for e in c if e["rid"] != p["rid"] and ref_share_ok(e, share) and direction in (None, e["dir"])]
                for c, p in zip(cands, combo["edges"])]
        return dict(combo, alts=alts)

    def ranked(ps):
        return sorted(ps, key=lambda p: (len(p["edges"]), -p["score"], p["ns"]))

    out = []
    for target, seqs in by_target.items():
        base = ranked(finish(c, ref_best(cs)) for c, cs in seqs)
        base_side = ref_side([p for p in base if len(p["edges"]) == len(base[0]["edges"])])
        options = {} if wanted else {base_side: base}
        for s, d in ((UP, "B"), (DOWN, "F")):
            hit = [(c, [k for k in cs if {e["dir"] for e in k["edges"]} == {d}]) for c, cs in seqs] if s in wanted else []
            hit = ranked(finish(c, ref_best(ks), d) for c, ks in hit if ks)
            if hit:
                options[s] = hit
        if MIX in wanted:
            pool = []
            for c, cs in seqs:
                both = [k for k in cs if len({e["dir"] for e in k["edges"]}) == 2]
                pick = ref_best(both or cs)
                if both and any(pick["edges"][i]["rid"] != e["rid"] for i, e in enumerate(ref_best(cs)["edges"])):
                    seen["mixed_swap"] += 1
                pool.append(finish(c, pick))
            for h in range(1, max_hops + 1):
                level = [p for p in pool if len(p["edges"]) == h]
                if level and ref_side(level) == MIX:
                    options[MIX] = ranked(p for p in pool if len(p["edges"]) >= h)
                    break
        if not options:
            continue
        side = sorted(options, key=lambda s: (len(options[s][0]["edges"]), 0 if s == base_side else 1,
                                              -options[s][0]["score"], ALL_SIDES.index(s)))[0]
        chosen = options[side]
        shown = chosen[:3]
        if filtering and side == MIX and ref_side(shown) != MIX:
            one = shown[0]["edges"][0]["dir"]
            shown[2] = next(p for p in chosen[3:] if len(p["edges"]) == len(chosen[0]["edges"])
                            and any(e["dir"] != one for e in p["edges"]))
            seen["third_replaced"] += 1
        seen["four_or_more"] += filtering and len(chosen) >= 4
        out.append({"id": target, "hops": len(chosen[0]["edges"]), "side": side, "count": len(chosen), "paths": [
            (list(p["ns"]), [e["rid"] for e in p["edges"]], p["score"],
             [[a["rid"] for a in alt] for alt in p["alts"]]) for p in shown]})
    return sorted(out, key=lambda i: (i["hops"], -i["count"], i["id"]))


def as_reference(items):
    out = []
    for i in items:
        for p in i.paths:
            assert p.path_id == make_path_id([e.relation_id for e in p.edges]) and p.hops == len(p.edges)
            for e in p.edges:
                assert e.props.get("alt_evidence_ids", []) == [f"ev:{r}" for r in e.props.get("alt_relation_ids", [])]
                assert e.props.get("alt_relation_ids") != []
        out.append({"id": i.entity.entity_id, "hops": i.hops, "side": i.side, "paths": [
            (p.node_ids, [e.relation_id for e in p.edges], p.score,
             [e.props.get("alt_relation_ids", []) for e in p.edges]) for p in i.paths]})
    return out


def without_count(ref):
    return [{k: v for k, v in i.items() if k != "count"} for i in ref]


def random_graph(seed):
    """(엣지, max_hops, min_confidence). 3개 중 1개는 노드가 7~8개이고 X·Y 를 잇는 2홉 경로가 많은 그래프."""
    rng = random.Random(seed)
    hub_like = seed % 3 == 0
    nodes = list("XYABCDEF")[:rng.randint(7, 8) if hub_like else rng.randint(3, 5)]
    pairs = [(a, b) for a, b in combinations(nodes, 2) if rng.random() < 0.6]
    if hub_like:
        pairs = [(end, mid) for mid in nodes[2:] for end in "XY"] + [p for p in combinations(nodes[2:], 2) if rng.random() < 0.1]
    edges = []
    for a, b in pairs:
        for _ in range(rng.choice([1, 1, 2, 3] if hub_like else [1, 1, 2, 3, 4])):
            src, dst = (a, b) if rng.random() < 0.6 else (b, a)
            other = rng.random() < 0.15
            edges.append(edge(
                src, dst, None if other else rng.choice([None, 0.0, 2.0, 9.99, 10, 10.0, 26.13, 39.72, 60]),
                conf=rng.choice([0.5, 0.7, 0.9, 0.9, 1.0]), kind=rng.choice(["GUARANTEES", "SUPPLIES_TO"]) if other else "HOLDS_SHARES",
                cls=rng.choice([None, "COMMON", "PREFERRED"]), holder=rng.choice([None, None, "본인"]),
                basis=rng.choice([None, D1, D2]), disclosed=rng.choice([None, D1, D2])))
    rng.shuffle(edges)
    return numbered(edges), 2 if hub_like and seed % 2 else rng.randint(1, 3), rng.choice([0.0, 0.0, 0.6])


SEEDS = range(240)


def test_reference_matches_on_random_graphs():
    seen, compared = Counter(), 0
    for seed in SEEDS:
        edges, hops, min_conf = random_graph(seed)
        svc = FakeService(edges, hops)
        for share, sides in product((None, 10), SUBSETS):
            f = PathFinder(svc, hub_ids=[])
            got = f.exposure("X", max_hops=hops, min_confidence=min_conf, min_share_ratio=share, sides=sides, limit=500)
            want = reference(edges, "X", hops, min_conf=min_conf, share=share, sides=sides, seen=seen)
            assert as_reference(got) == without_count(want), (seed, share, sides)
            assert f.last_query_info["result_candidates"] == len(want)
            assert f.last_query_info["result_limited"] is False
            check_consistency(got, share, sides)
            compared += bool(want)
            seen[f"hops{hops}"] += 1
            if share and sides:
                before = LegacyFinder(svc, hub_ids=[]).exposure("X", max_hops=hops, min_confidence=min_conf,
                                                                min_share_ratio=share, sides=sides, limit=500)
                seen["dropped_with_both"] += len(ids(before) - ids(got))
    assert compared > 1000
    print(dict(seen), "compared", compared)
    for case in ("mixed_swap", "third_replaced", "dropped_with_both", "four_or_more", "hops1", "hops2", "hops3"):
        assert seen[case] >= 1, (case, seen)


def ids(items):
    return {i.entity.entity_id for i in items}


def check_consistency(items, share, sides):
    """F-12 완료 조건 "응답 일관성"."""
    sides = [] if len(set(sides)) == 3 else sides          # 세 방향 전부 = 방향 조건 없음
    if not share and not sides:
        return
    for i in items:
        dirs = {e.traversed for p in i.paths for e in p.edges}
        assert i.hops == i.paths[0].hops == min(p.hops for p in i.paths)
        if sides:
            assert i.side in sides
            if i.side != MIX:
                assert dirs == {"BACKWARD" if i.side == UP else "FORWARD"}
        if i.side == MIX:
            assert dirs == {"BACKWARD", "FORWARD"}
        if share:
            assert all(e.props["share_ratio"] >= share for p in i.paths for e in p.edges if e.rel_type == "HOLDS_SHARES")


def test_union_subset_single_condition_and_pages():
    pages = 0
    for seed in SEEDS:
        edges, hops, min_conf = random_graph(seed)
        svc = FakeService(edges, hops)

        def run(cls=PathFinder, **kw):
            f = cls(svc, hub_ids=[])
            return f.exposure("X", max_hops=hops, min_confidence=min_conf, **{"limit": 500, **kw}), f.last_query_info

        everything = ids(run()[0])
        for share in (None, 10):
            single = {s: ids(run(min_share_ratio=share, sides=[s])[0]) for s in ALL_SIDES}
            for sides in SUBSETS:
                full, info = run(min_share_ratio=share, sides=sides)
                assert ids(full) <= everything
                if sides:
                    assert ids(full) == set().union(*(single[s] for s in sides))
                if not (share and sides):               # 조건이 하나면 전에 나오던 기업이 빠지지 않는다(sides=[]는 조건 없음)
                    assert ids(run(LegacyFinder, min_share_ratio=share, sides=sides or None)[0]) <= ids(full)
                stitched = []
                for offset in range(0, len(full) + 1, 2):
                    page, pinfo = run(min_share_ratio=share, sides=sides, limit=2, offset=offset)
                    assert pinfo["result_candidates"] == info["result_candidates"] == len(full)
                    assert pinfo["result_limited"] is (len(full) > offset + 2)
                    stitched += page
                    pages += bool(page)
                assert dump(stitched) == dump(full)
    assert pages > 1000


def test_unfiltered_equals_before_on_random_graphs():
    nonempty = 0
    for seed in SEEDS:
        edges, hops, min_conf = random_graph(seed)
        svc = FakeService(edges, hops)
        for kw in ({}, {"min_share_ratio": 0}, {"sides": ALL_SIDES}, {"limit": 1, "offset": 1}):
            new, old = PathFinder(svc, hub_ids=[]), LegacyFinder(svc, hub_ids=[])
            got = new.exposure("X", max_hops=hops, min_confidence=min_conf, **kw)
            assert dump(got) == dump(old.exposure("X", max_hops=hops, min_confidence=min_conf, **kw))
            assert new.last_query_info == old.last_query_info
            nonempty += bool(got)
        new, old = PathFinder(svc, hub_ids=[]), LegacyFinder(svc, hub_ids=[])
        assert dump(new.find_paths("X", "Y", max_hops=hops, min_confidence=min_conf, limit=3)) == \
            dump(old.find_paths("X", "Y", max_hops=hops, min_confidence=min_conf, limit=3))
        assert new.last_query_info == old.last_query_info
    assert nonempty > 500


# ====================================================================== 7688 mini_graph: 무필터 = 변경 전
LATEST, OLD = date(2026, 12, 1), date(2023, 12, 27)
NODES = ["99990001", "99990002", "99990003", "99990004", "99990005", "99990007", "99990008", "99990009",
         "99990010", "PER:a1a1a1a1a1a1", "GRP:G9001", "UNR:9a1b2c3d4e5f"]
# test_paths_t106.py EXPOSURE_CASES 중 거르기가 없는 것 + 조건 없음의 다른 표현
EXPOSURE_CASES = [
    {}, {"as_of": LATEST}, {"as_of": OLD},
    {"rel_types": ["HOLDS_SHARES"], "as_of": LATEST},
    {"rel_types": ["HOLDS_SHARES", "MEMBER_OF_GROUP"], "as_of": LATEST},
    {"rel_types": list(get_args(RelType)), "as_of": LATEST, "max_hops": 6},
    {"min_confidence": 0.9, "as_of": LATEST},
    {"limit": 1, "offset": 1, "as_of": LATEST},
    {"limit": MAX_EXPOSURE_LIMIT, "offset": MAX_PATH_ROWS, "as_of": LATEST},
    {"exclude_persons": False, "listed_only": False, "as_of": LATEST, "max_hops": 4},
    {"max_hops": 1, "as_of": LATEST},
    {"max_hops": 6, "as_of": LATEST, "listed_only": False, "exclude_persons": False},
    {"as_of": LATEST, "listed_only": False, "min_share_ratio": 0, "sides": ALL_SIDES},
]
PATH_CASES = [
    {}, {"as_of": LATEST}, {"as_of": OLD},
    {"rel_types": ["HOLDS_SHARES"], "as_of": LATEST},
    {"rel_types": ["HOLDS_SHARES", "MEMBER_OF_GROUP"], "as_of": LATEST},
    {"rel_types": list(get_args(RelType)), "as_of": LATEST, "max_hops": 6},
    {"min_confidence": 0.9, "as_of": LATEST},
    {"limit": 1, "offset": 1, "as_of": LATEST},
    {"limit": MAX_PATH_LIMIT, "offset": MAX_PATH_ROWS, "as_of": LATEST},
    {"exclude_persons": False, "as_of": LATEST},
    {"max_hops": 1, "as_of": LATEST}, {"max_hops": 2, "as_of": LATEST},
    {"max_hops": 3, "as_of": LATEST, "exclude_persons": False},
    {"max_hops": 5, "as_of": LATEST, "rel_types": ["HOLDS_SHARES", "MEMBER_OF_GROUP", "GUARANTEES"]},
    {"max_hops": 6, "as_of": LATEST, "exclude_persons": False},
]


def _same(svc, hub_ids, call):
    new, old = PathFinder(svc, hub_ids=hub_ids), LegacyFinder(svc, hub_ids=hub_ids)
    got = call(new)
    assert dump(got) == dump(call(old))
    assert new.last_query_info == old.last_query_info
    return bool(got)


@pytest.mark.neo4j
@pytest.mark.parametrize("hub_ids", [[], ["99990002"]])
def test_unfiltered_exposure_equals_before(svc, hub_ids):
    for kw in EXPOSURE_CASES:
        nonempty = sum(_same(svc, hub_ids, lambda f, x=x: f.exposure(x, **kw)) for x in [*NODES, "NO_SUCH_ID"])
        assert nonempty or kw.get("offset") or kw.get("max_hops") == 1, kw


@pytest.mark.neo4j
@pytest.mark.parametrize("hub_ids", [[], ["99990002"]])
def test_find_paths_equals_before(svc, hub_ids):
    for kw in PATH_CASES:
        nonempty = sum(_same(svc, hub_ids, lambda f, a=a, b=b: f.find_paths(a, b, **kw)) for a, b in permutations(NODES, 2))
        assert nonempty or kw.get("offset"), kw


@pytest.mark.neo4j
def test_filtered_fixture_results_are_consistent(svc):
    shown = 0
    for x, share, sides in product(NODES, (None, 10), SUBSETS):
        got = PathFinder(svc, hub_ids=[]).exposure(x, as_of=LATEST, listed_only=False, min_share_ratio=share, sides=sides)
        check_consistency(got, share, sides)
        shown += len(got)
    assert shown > 0
