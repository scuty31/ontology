"""T-108 QA: F-12 "거르기 규칙"만 보고 쓴 독립 기준 구현과의 비교 (DB 없음).

기준 구현은 위치별 후보를 전부 조합한다. `paths.py` 에서는 `PathFinder` 를 호출 대상으로만 쓰고,
선택·정렬 함수는 부르지 않는다. 그래프 행은 가짜 `GraphService._run` 이 돌려준다.
"""
from __future__ import annotations

import itertools
import math
import random
from collections import Counter
from datetime import date

import pytest

from kgraph.common.ids import make_path_id
from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

ALL_DIRS = ("UPSTREAM", "DOWNSTREAM", "MIXED")
AS_OF = date(2026, 1, 1)
SIDE_ARGS = [None, [], ["UPSTREAM"], ["DOWNSTREAM"], ["MIXED"], ["UPSTREAM", "DOWNSTREAM"],
             ["MIXED", "UPSTREAM"], ["DOWNSTREAM", "MIXED"], ["MIXED", "DOWNSTREAM", "UPSTREAM", "MIXED"]]
SHARE_ARGS = [None, 0, 1, 10, 50]


# ------------------------------------------------------------------ 그래프와 가짜 서비스
class FakeService(GraphService):
    def __init__(self, rels, listed, compact):        # 드라이버를 만들지 않는다
        self.rels, self.listed, self.compact = rels, listed, compact

    def _run(self, query, **params):
        if "$ids" in query:
            return [{"p": {"entity_id": i, "kind": "ORG", "name_ko": i}} for i in params["ids"]]
        seqs = _sequences(self.rels, params["x"], self.max_hops, self.listed)
        if not self.compact:
            return [{"path_ids": list(ns), "edges": list(combo)}
                    for ns, slots in seqs.items() for combo in itertools.product(*slots)]
        used, groups = {}, []
        for ns, slots in seqs.items():
            for slot in slots:
                for r in slot:
                    used[r["props"]["relation_id"]] = r
            groups.append({"path_ids": list(ns), "n": math.prod(len(s) for s in slots),
                           "slots": [[r["props"]["relation_id"] for r in s] for s in slots]})
        return [{"groups": groups, "rels": [dict(r, key=k) for k, r in used.items()]}] if groups else []


def _sequences(rels, x, max_hops, listed):
    """X 에서 시작하는 단순 노드열 -> 위치별 관계(방향 무시). `listed` 가 있으면 끝점을 그 안으로."""
    pairs = {}
    for r in rels:
        pairs.setdefault(frozenset((r["src_id"], r["dst_id"])), []).append(r)
    adj = {}
    for p in pairs:
        a, b = sorted(p)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    out = {}

    def walk(ns):
        if len(ns) > 1 and (listed is None or ns[-1] in listed):
            out[tuple(ns)] = [pairs[frozenset((ns[i], ns[i + 1]))] for i in range(len(ns) - 1)]
        if len(ns) - 1 < max_hops:
            for n in sorted(adj.get(ns[-1], ())):
                if n not in ns:
                    walk(ns + [n])

    walk([x])
    return out


def rel(rid, src, dst, conf=1.0, ratio=None, cls=None, role=False, rtype="HOLDS_SHARES",
        basis=date(2024, 12, 31), disclosed=date(2025, 3, 31), shares=None):
    props = {"relation_id": rid, "confidence": conf, "method": "STRUCTURED_API", "evidence_ids": ["ev:" + rid],
             "basis_date": basis, "disclosed_at": disclosed}
    if ratio is not None:
        props["share_ratio"] = ratio
    if cls:
        props["share_class"] = cls
    if role:
        props["holder_role"] = "RELATED_PARTY"
    if shares is not None:
        props["share_count"] = shares
    return {"rel_type": rtype, "src_id": src, "dst_id": dst, "props": props}


# ------------------------------------------------------------------ 기준 구현 (F-12 거르기 규칙 0~7)
def _snapshot_rank(r):
    p = r["props"]
    return (-p["basis_date"].toordinal(), -p["disclosed_at"].toordinal(), -p["confidence"], p["relation_id"])


def _candidates(slot, min_conf):
    """1번: 스냅샷 그룹별 첫 건 -> min_confidence -> (confidence 내림차순, 스냅샷 순서)."""
    first = {}
    for r in sorted(slot, key=_snapshot_rank):
        p = r["props"]
        first.setdefault((r["rel_type"], r["src_id"], r["dst_id"], p.get("share_class", "UNSPECIFIED"),
                          "holder_role" in p), r)
    kept = [r for r in first.values() if r["props"]["confidence"] >= min_conf]
    return sorted(kept, key=lambda r: (-r["props"]["confidence"], _snapshot_rank(r)))


def _share_ok(r, share):
    if share is None or r["rel_type"] != "HOLDS_SHARES":
        return True
    v = r["props"].get("share_ratio")
    return isinstance(v, (int, float)) and v >= share


def _way(r, ns, i):
    return "FORWARD" if r["src_id"] == ns[i] else "BACKWARD"


def _side_of(paths):
    ways = {w for p in paths for w in p["ways"]}
    return {frozenset(["BACKWARD"]): "UPSTREAM", frozenset(["FORWARD"]): "DOWNSTREAM"}.get(frozenset(ways), "MIXED")


def _best_combo(ns, slots, accept):
    """전 조합 중 accept 를 만족하는 것: score 최대, 동률은 위치별 후보 순위를 앞에서부터 비교."""
    best = None
    for ranks in itertools.product(*[range(len(s)) for s in slots]):
        ways = [_way(slots[i][k], ns, i) for i, k in enumerate(ranks)]
        if not accept(ways):
            continue
        score = math.prod(slots[i][k]["props"]["confidence"] for i, k in enumerate(ranks))
        if best is None or (-score, ranks) < (-best[0], best[1]):
            best = (score, ranks, ways)
    return best


def _make_path(ns, slots, combo):
    score, ranks, ways = combo
    edges = [slots[i][k] for i, k in enumerate(ranks)]
    alts = [[r for j, r in enumerate(slots[i]) if j != k] for i, k in enumerate(ranks)]
    return {"ns": ns, "hops": len(edges), "score": score, "ways": ways, "edges": edges, "alts": alts}


def _order(paths):
    return sorted(paths, key=lambda p: (p["hops"], -p["score"], list(p["ns"])))


def reference(rels, x, max_hops, listed, share_arg, sides, min_conf, stats=None):
    """대상 기업 -> (hops, 경로 수, side, 보이는 경로)."""
    share = share_arg or None
    want = None if not sides or set(sides) == set(ALL_DIRS) else set(sides)
    by_target = {}
    for ns, raw in _sequences(rels, x, max_hops, listed).items():
        slots = [_candidates(s, min_conf) for s in raw]
        slots = [[r for r in s if _share_ok(r, share)] for s in slots]
        if all(slots):
            by_target.setdefault(ns[-1], []).append((ns, slots))
    result = {}
    for target, seqs in by_target.items():
        base = _order(_make_path(ns, s, _best_combo(ns, s, lambda w: True)) for ns, s in seqs)
        base_side = _side_of([p for p in base if p["hops"] == base[0]["hops"]])
        if want is None:
            chosen, paths = base_side, base
        else:
            found = {}
            for d in want:
                if d == "MIXED":
                    pool = []
                    for ns, s in seqs:
                        mixed = _best_combo(ns, s, lambda w: len(set(w)) == 2)
                        pool.append(_make_path(ns, s, mixed or _best_combo(ns, s, lambda w: True)))
                    lengths = [h for h in sorted({p["hops"] for p in pool})
                               if _side_of([p for p in pool if p["hops"] == h]) == "MIXED"]
                    if lengths:
                        found[d] = _order(p for p in pool if p["hops"] >= lengths[0])
                        if stats is not None:
                            for p in found[d]:
                                if len(set(p["ways"])) == 2 and _side_of([_make_path(
                                        p["ns"], dict(seqs)[p["ns"]],
                                        _best_combo(p["ns"], dict(seqs)[p["ns"]], lambda w: True))]) != "MIXED":
                                    stats["mixed_swapped_position"] += 1
                else:
                    need = "BACKWARD" if d == "UPSTREAM" else "FORWARD"
                    got = []
                    for ns, s in seqs:
                        only = [[r for r in slot if _way(r, ns, i) == need] for i, slot in enumerate(s)]
                        if all(only):
                            got.append(_make_path(ns, only, _best_combo(ns, only, lambda w: True)))
                    if got:
                        found[d] = _order(got)
            if not found:
                continue
            chosen = min(found, key=lambda d: (found[d][0]["hops"], d != base_side, -found[d][0]["score"],
                                               ALL_DIRS.index(d)))
            paths = found[chosen]
            if stats is not None and len(found) > 1:
                stats["multi_direction_choice"] += 1
        top = list(paths[:3])
        if (share is not None or want is not None) and chosen == "MIXED" and len({w for p in top for w in p["ways"]}) == 1:
            have = top[0]["ways"][0]
            swap = next(p for p in paths[3:] if p["hops"] == paths[0]["hops"] and any(w != have for w in p["ways"]))
            top[2] = swap
            if stats is not None:
                stats["third_replaced"] += 1
        if stats is not None and len(paths) >= 4:
            stats["four_or_more"] += 1
        result[target] = (paths[0]["hops"], len(paths), chosen, top)
    return result


def expected_view(result, offset=0, limit=500):
    order = sorted(result, key=lambda t: (result[t][0], -result[t][1], t))
    view = []
    for t in order[offset:offset + limit]:
        hops, _n, side, top = result[t]
        paths = []
        for p in top:
            edges = []
            for r, way, alts in zip(p["edges"], p["ways"], p["alts"]):
                edges.append((r["props"]["relation_id"], way,
                              tuple(a["props"]["relation_id"] for a in alts) or None,
                              tuple(dict.fromkeys(e for a in alts for e in a["props"]["evidence_ids"])) or None))
            paths.append((make_path_id([e[0] for e in edges]), tuple(p["ns"]), p["hops"], p["score"], tuple(edges)))
        view.append((t, hops, side, tuple(paths)))
    return view


def actual_view(items):
    view = []
    for it in items:
        paths = []
        for p in it.paths:
            edges = []
            for e in p.edges:
                ids, ev = e.props.get("alt_relation_ids"), e.props.get("alt_evidence_ids")
                edges.append((e.relation_id, e.traversed, None if ids is None else tuple(ids),
                              None if ev is None else tuple(ev)))
            paths.append((p.path_id, tuple(p.node_ids), p.hops, p.score, tuple(edges)))
        view.append((it.entity.entity_id, it.hops, it.side, tuple(paths)))
    return view


def run(rels, x="c0", max_hops=3, listed=None, compact=False, **kw):
    svc = FakeService(rels, listed, compact)
    svc.max_hops = max_hops
    finder = PathFinder(svc, hub_ids=[])
    items = finder.exposure(x, max_hops=max_hops, as_of=AS_OF, listed_only=listed is not None, **kw)
    return items, finder.last_query_info


# ------------------------------------------------------------------ 무작위 비교
def random_graph(seed):
    rng = random.Random(seed)
    n = rng.choice([4, 5, 6, 6, 7, 8])
    nodes = [f"c{i}" for i in range(n)]
    ratios = [None, "-", 0.0, 0.5, 2.0, 9.99, 10, 10.0, 12.0, 30.0, 55.0]
    both_dirs = rng.random() < 0.6
    rels = []
    density = rng.uniform(0.25, 0.75)
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            if rng.random() > density and not (a == "c0" and b == "c1"):
                continue
            fixed = (a, b) if rng.random() < 0.5 else (b, a)
            for _ in range(rng.choice([1, 1, 2, 3])):
                src, dst = ((a, b) if rng.random() < 0.5 else (b, a)) if both_dirs else fixed
                rtype = rng.choice(["HOLDS_SHARES"] * 6 + ["GUARANTEES", "SUPPLIES_TO"])
                rid = f"rel:{rng.getrandbits(48):012x}"
                rels.append(rel(rid, src, dst, conf=rng.choice([1.0, 1.0, 1.0, 0.9, 0.8]),
                                ratio=rng.choice(ratios) if rtype == "HOLDS_SHARES" else None,
                                cls=rng.choice([None, "COMMON", "PREFERRED"]), role=rng.random() < 0.3, rtype=rtype,
                                basis=rng.choice([date(2023, 12, 31), date(2024, 12, 31)]),
                                disclosed=rng.choice([date(2024, 3, 31), date(2025, 3, 31)])))
    listed = None if rng.random() < 0.6 else set(rng.sample(nodes, rng.randint(2, n)))
    return rels, listed


STATS: Counter = Counter()


def _check_consistency(items, share, sides):
    want = None if not sides or set(sides) == set(ALL_DIRS) else set(sides)
    for it in items:
        assert it.hops == it.paths[0].hops
        ways = {e.traversed for p in it.paths for e in p.edges}
        if want is not None:
            assert it.side in want
        if share and want is None:
            # 지분율만: side 는 통과한 최소 홉 경로로 정한다(F-12 거르기 규칙 5번). 더 긴 경로의 방향은 반영하지
            # 않으므로, 완료 조건 "보이는 엣지가 모두 그 방향"은 최소 홉 경로에 대해서만 확인한다.
            ways = {e.traversed for p in it.paths if p.hops == it.hops for e in p.edges}
            if it.side != "MIXED":
                if ways != ({"BACKWARD"} if it.side == "UPSTREAM" else {"FORWARD"}):
                    raise AssertionError((it.side, ways))
                if {e.traversed for p in it.paths for e in p.edges} != ways:
                    STATS["share_only_longer_path_other_direction"] += 1
            else:
                assert {e.traversed for p in it.paths for e in p.edges} == {"FORWARD", "BACKWARD"}
        elif want is not None:
            if it.side == "UPSTREAM":
                assert ways == {"BACKWARD"}
            elif it.side == "DOWNSTREAM":
                assert ways == {"FORWARD"}
            else:
                assert ways == {"FORWARD", "BACKWARD"}
        if share:
            for p in it.paths:
                for e in p.edges:
                    if e.rel_type == "HOLDS_SHARES":
                        assert isinstance(e.props.get("share_ratio"), (int, float))
                        assert e.props["share_ratio"] >= share


def _compare(seed, stats):
    rels, listed = random_graph(seed)
    rng = random.Random(seed * 31 + 7)
    max_hops = rng.choice([1, 2, 3, 3, 3])
    min_conf = rng.choice([0.0, 0.0, 0.0, 0.85])
    share_pos = rng.choice([1, 10, 10, 50])
    mismatches, calls = [], 0
    for share in (None, share_pos, rng.choice(SHARE_ARGS)):
        for sides in SIDE_ARGS:
            ref = reference(rels, "c0", max_hops, listed, share, sides, min_conf, stats)
            items, info = run(rels, max_hops=max_hops, listed=listed, compact=bool(seed % 2),
                              sides=sides, min_share_ratio=share, min_confidence=min_conf, limit=500)
            calls += 1
            if actual_view(items) != expected_view(ref) or info["result_candidates"] != len(ref) \
                    or info["result_limited"] is not False:
                mismatches.append((seed, max_hops, share, sides, min_conf))
                continue
            _check_consistency(items, share, sides)
            offset, limit = rng.randint(0, 3), rng.randint(1, 3)
            page, pinfo = run(rels, max_hops=max_hops, listed=listed, sides=sides, min_share_ratio=share,
                              min_confidence=min_conf, offset=offset, limit=limit)
            assert actual_view(page) == expected_view(ref, offset, limit), (seed, share, sides, offset, limit)
            assert pinfo["result_candidates"] == len(ref)
            assert pinfo["result_limited"] == (len(ref) > offset + limit)
        # 합집합과 부분집합 (F-12 3번·9번)
        single = {d: {i.entity.entity_id for i in run(rels, max_hops=max_hops, listed=listed, sides=[d],
                                                      min_share_ratio=share, min_confidence=min_conf,
                                                      limit=500)[0]} for d in ALL_DIRS}
        for combo in (["UPSTREAM", "DOWNSTREAM"], ["UPSTREAM", "MIXED"], ["DOWNSTREAM", "MIXED"]):
            got = {i.entity.entity_id for i in run(rels, max_hops=max_hops, listed=listed, sides=combo,
                                                   min_share_ratio=share, min_confidence=min_conf, limit=500)[0]}
            assert got == set().union(*(single[d] for d in combo)), (seed, share, combo)
        unfiltered = {i.entity.entity_id for i in run(rels, max_hops=max_hops, listed=listed,
                                                      min_confidence=min_conf, limit=500)[0]}
        everything = set().union(*single.values())
        assert everything <= unfiltered
        if share:
            both = single["DOWNSTREAM"]
            share_only = {i.entity.entity_id for i in run(rels, max_hops=max_hops, listed=listed,
                                                          min_share_ratio=share, min_confidence=min_conf,
                                                          limit=500)[0]}
            downstream_only = {i.entity.entity_id for i in run(rels, max_hops=max_hops, listed=listed,
                                                               sides=["DOWNSTREAM"], min_confidence=min_conf,
                                                               limit=500)[0]}
            if (share_only & downstream_only) - both:
                stats["both_conditions_drop"] += 1
    return mismatches, calls


@pytest.mark.parametrize("block", range(8))
def test_random_graphs_match_reference(block):
    mismatches = []
    for seed in range(880000 + block * 100, 880000 + (block + 1) * 100):
        found, calls = _compare(seed, STATS)
        STATS["graphs"] += 1
        STATS["calls"] += calls
        mismatches += found
    assert not mismatches, (len(mismatches), mismatches[:5])


def test_random_comparison_really_covered_the_hard_cases():
    print(dict(STATS))
    assert STATS["graphs"] >= 200
    for key in ("mixed_swapped_position", "third_replaced", "both_conditions_drop", "four_or_more",
                "multi_direction_choice"):
        assert STATS[key] >= 1, (key, dict(STATS))


# ------------------------------------------------------------------ 누락 보강: 경계·잘못된 입력
@pytest.mark.parametrize("ratio,passes", [(10, True), (10.0, True), (9.999999, False), (None, False),
                                          ("-", False), (0.0, False), ("12", False)])
def test_share_boundary(ratio, passes):
    items, _ = run([rel("rel:a", "c0", "c1", ratio=ratio)], min_share_ratio=10)
    assert bool(items) is passes


@pytest.mark.parametrize("kw", [{"sides": ["SIDEWAYS"]}, {"sides": ["UPSTREAM", "x"]}, {"min_share_ratio": -0.1},
                                {"min_share_ratio": 100.1}, {"min_share_ratio": True},
                                {"min_share_ratio": float("nan")}, {"offset": -1}, {"limit": 0}, {"limit": 501}])
def test_invalid_input(kw):
    with pytest.raises(ValueError):
        run([rel("rel:a", "c0", "c1", ratio=10)], **kw)


@pytest.mark.parametrize("kw", [{"sides": []}, {"min_share_ratio": 10}, {"sides": ["MIXED"]}])
def test_empty_graph(kw):
    items, info = run([], **kw)
    assert items == [] and info["result_candidates"] == 0 and info["result_limited"] is False
