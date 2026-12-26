"""경로·노출 탐색 (F-12). `GraphService`(F-11)를 통해서만 Neo4j에 접근한다.

- 질의와 집계의 분리(neo4j_mapping.md 5.3~5.4): Cypher 는 **경로 단위 행**(노드열 + 엣지 목록)만 낸다.
  가시성(0.5절)은 경로의 모든 관계에 적용, 중간 노드의 개인(:Person)·허브 제외, 노드 중복 금지.
  최소 홉·대표 경로·side·평행 관계 대표 엣지 선택은 모두 여기(Python)에서 한다.
- `max_hops` 는 Cypher 파라미터가 될 수 없어 정수·상한(6) 검사 후 질의 문자열에 삽입한다. APOC 미사용(D-55).
- 평행 관계: 같은 노드열의 같은 위치에 후보 엣지가 여럿이면 (1) 0.5절 스냅샷 키 (rel_type, src, dst, share_class|UNSPECIFIED,
  출처 구분 holder_role IS NOT NULL — CR-11/D-75) 별로 basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC
  첫 건만 남기고 (2) `min_confidence` 를 적용한 뒤 (3) 그중 confidence 최대(동률은 같은 스냅샷 순서)를 대표 엣지로 고른다
  (confidence 곱 최대화). 나머지 후보는 대표 엣지 props 의 `alt_relation_ids` / `alt_evidence_ids` 로 붙는다.
- 노출 거르기(F-12 "거르기 규칙", T-108): `exposure` 에 `sides`·`min_share_ratio` 를 주면 위 (2)까지 끝난 후보 엣지에 조건을 먼저 걸고
  대표를 나중에 고른다. hops·side·대표 경로·alt_*·정렬·건수는 모두 조건을 만족한 경로만으로 계산한다(`_filtered`).
  조건이 없으면 거르기 코드를 거치지 않는다.
- 허브·개인 제외 사실은 반환 타입에 필드가 없어 `PathFinder.last_query_info` 에 남긴다.
- T-106: 기본 질의는 노드열 단위로 묶은 압축 질의(`_exposure_query`·`_paths_query`, 아래 설명)이고 결과·`last_query_info` 는
  구 질의(`_legacy_query`)와 같다. 관계 단위 행 수가 MAX_PATH_ROWS 를 넘으면 구 질의로 다시 받는다.
"""
from __future__ import annotations

import logging
import math
import os
from datetime import date
from pathlib import Path as FsPath
from typing import Any, Literal, get_args

from kgraph.common.ids import make_path_id
from kgraph.common.models import ExposureItem, Path, PathEdge, RelType
from kgraph.query.service import GraphService, _as_date, _VISIBLE

log = logging.getLogger(__name__)

MAX_HOPS_LIMIT = 6
DEFAULT_PATH_LIMIT = 10
DEFAULT_EXPOSURE_LIMIT = 100
MAX_PATH_ROWS = 20000          # Cypher 행 안전 상한(초과 시 경고, last_query_info["truncated"])
MAX_PATH_LIMIT = 50
MAX_EXPOSURE_LIMIT = 500
Side = Literal["UPSTREAM", "DOWNSTREAM", "MIXED"]
DEFAULT_TRAVERSAL_TYPES = [kind for kind in get_args(RelType) if kind != "MEMBER_OF_GROUP"]


def _check_page(limit: int, offset: int, maximum: int) -> None:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= maximum:
        raise ValueError(f"limit must be 1..{maximum}")
    if isinstance(offset, bool) or not isinstance(offset, int) or not 0 <= offset <= MAX_PATH_ROWS:
        raise ValueError(f"offset must be 0..{MAX_PATH_ROWS}")


def _edge_passes_share(edge: PathEdge, minimum: float) -> bool:
    """지분율 조건(minimum > 0). HOLDS_SHARES 만 보고(None·"-"는 탈락, 같은 값은 통과) 다른 유형은 통과한다."""
    if edge.rel_type != "HOLDS_SHARES":
        return True
    ratio = edge.props.get("share_ratio")
    return isinstance(ratio, (int, float)) and ratio >= minimum


def _passes_share_filter(path: Path, minimum: float) -> bool:
    """경로의 모든 HOLDS_SHARES 엣지가 지분율 조건을 통과하는지."""
    return all(_edge_passes_share(edge, minimum) for edge in path.edges)


_HUB_FILE_ENV = "KGRAPH_HUB_FILE"
_DEFAULT_HUB_FILE = FsPath(__file__).resolve().parents[3] / "config" / "hub_nodes.yaml"
MAX_REPR_PATHS = 3             # ExposureItem 대표 경로 수

_ROW_RETURN = (
    "RETURN [n IN nodes(p) | n.entity_id] AS path_ids, "
    "[r IN relationships(p) | {rel_type: type(r), src_id: startNode(r).entity_id, "
    "dst_id: endNode(r).entity_id, props: properties(r)}] AS edges "
    "LIMIT $row_cap"
)


# ---------------------------------------------------------------------- T-106 압축 질의
# 구 질의(`_legacy_query`)는 관계 단위 경로 행마다 노드열과 엣지 속성 전체를 실어 보냈다. 평행 관계가 있으면 같은 노드열이
# 조합 수만큼 반복되고(SC-05 노출 표본 3: 9,545행 = 노드열 5,037), 드라이버 해석 비용이 질의 시간 대부분을 차지했다.
# 또 노드 조건(개인·허브 중간 제외)이 경로 전개 뒤에 걸려 허브를 지나는 경로까지 모두 펼쳤다(경로 표본: db hits 1,600만~3,800만).
# 압축 질의는 같은 조건을 그대로 쓰되 (1) 중간 노드 조건을 양화 경로 패턴(QPP) 안에 넣어 전개 중에 거르고
# (2) find_paths 는 양 끝에서 반씩 전개해 가운데 노드에서 잇고(노드열을 길이 h1 지점에서 유일하게 나눔)
# (3) 결과를 노드열마다 묶어(위치별 서로 다른 관계, 관계 단위 행 수 n) 레코드 1건 + 서로 다른 관계 속성 1벌로 돌려준다.
# 관계 단위 행 수 합이 MAX_PATH_ROWS 를 넘으면 구 질의를 그대로 다시 돌려 구 동작(LIMIT·truncated)을 따른다.

def _mid_ok(var: str, exclude_persons: bool) -> str:
    """중간 노드 조건 — 구 질의 `all(n IN nodes(p)[1..-1] WHERE ...)` 의 술어와 같은 식."""
    person = f"NOT {var}:Person AND " if exclude_persons else ""
    return f"{person}NOT {var}.entity_id IN $hub_ids"


def _visible(var: str) -> str:
    return _VISIBLE.replace("r.", f"{var}.")


def _legacy_query(match: str, extra_where: str, exclude_persons: bool) -> str:
    """T-106 이전 질의(관계 단위 경로 행). 압축 질의 결과가 행 상한을 넘을 때만 쓴다."""
    person = "NOT n:Person AND " if exclude_persons else ""
    return (
        f"{match} WHERE {extra_where}all(r IN relationships(p) WHERE {_VISIBLE}) "
        f"AND all(n IN nodes(p)[1..-1] WHERE {person}NOT n.entity_id IN $hub_ids) "
        "AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..]) "
        f"{_ROW_RETURN}")


def _step(types: str, s: str, r: str, t: str, exclude_persons: bool) -> str:
    """QPP 한 걸음: 가시 관계 + 도착 노드가 중간 노드 조건을 만족."""
    return f"(({s})-[{r}:{types}]-({t}) WHERE {_visible(r)} AND {_mid_ok(t, exclude_persons)})"


def _head(start: str, types: str, hi: int, end: str, exclude_persons: bool) -> str:
    """`(start)` 에서 0..hi 걸음(QPP) 뒤 `(end)`. Neo4j 는 `{0,0}` 수량자를 허용하지 않으므로 hi = 0 이면
    걸음 없이 `(start)` 만 쓴다(이때 호출 쪽에서 end 를 start 로 둔다)."""
    if hi == 0:
        return f"({start})"
    return f"({start}) {_step(types, 's', 'r', 't', exclude_persons)}{{0,{hi}}} ({end})"


_UNIQUE_NS = "all(i IN range(0, size(ns) - 2) WHERE NOT ns[i] IN ns[i + 1..])"

# 입력: 관계 단위 행 (ns 노드 목록, rs 관계 목록). 행 상한으로 자른 뒤 노드열마다 묶고 서로 다른 관계 속성을 한 번만 싣는다.
_COMPACT_RETURN = (
    "WITH ns, rs LIMIT $row_cap "
    "WITH ns, collect(rs) AS rss "
    "WITH [n IN ns | n.entity_id] AS path_ids, size(rss) AS n, "
    "[i IN range(0, size(ns) - 2) | reduce(acc = [], rs IN rss | "
    "CASE WHEN rs[i] IN acc THEN acc ELSE acc + rs[i] END)] AS slots "
    "WITH collect({path_ids: path_ids, n: n, slots: [s IN slots | [r IN s | elementId(r)]]}) AS groups, "
    "collect(slots) AS all_slots "
    "UNWIND all_slots AS g UNWIND g AS s UNWIND s AS r "
    "WITH groups, collect(DISTINCT r) AS rels "
    "RETURN groups, [r IN rels | {key: elementId(r), rel_type: type(r), src_id: startNode(r).entity_id, "
    "dst_id: endNode(r).entity_id, props: properties(r)}] AS rels"
)


def _exposure_query(types: str, hops: int, label: str, exclude_persons: bool) -> str:
    """노출 압축 질의. 앞부분(0..hops-1 걸음, 도착 노드 m 은 중간 노드)을 m 별로 모은 뒤 마지막 한 걸음을 m 마다 한 번만 편다."""
    return (
        "MATCH (x:Entity {entity_id: $x}) "
        f"MATCH h = {_head('x', types, hops - 1, 'm', exclude_persons)} "
        f"WITH x, {'x AS m' if hops == 1 else 'm'}, collect(h) AS heads "
        f"MATCH (m)-[rl:{types}]-(y:{label}) WHERE {_visible('rl')} AND y <> x "
        "UNWIND heads AS h "
        "WITH nodes(h) + y AS ns, relationships(h) + rl AS rs "
        f"WHERE {_UNIQUE_NS} "
        f"{_COMPACT_RETURN}")


def _paths_query(types: str, hops: int, exclude_persons: bool) -> str:
    """경로 압축 질의. 길이 L <= h1 은 a 쪽에서 b 까지 한 번에, L > h1 은 a 쪽 h1 걸음 + b 쪽 1..h2 걸음을 가운데 m 에서 잇는다
    (h1 = ceil(hops/2), h2 = hops - h1). 나누는 자리가 길이마다 하나뿐이라 같은 경로가 두 번 나오지 않는다."""
    h1 = (hops + 1) // 2
    h2 = hops - h1
    short = (
        f"MATCH p = {_head('a', types, h1 - 1, 'm', exclude_persons)}-[rl:{types}]-(b) "
        f"WHERE {_visible('rl')} "
        "WITH nodes(p) AS ns, relationships(p) AS rs "
        f"WHERE {_UNIQUE_NS} RETURN ns, rs")
    body = short
    if h2:
        body += (
            " UNION ALL "
            f"MATCH pa = (a) {_step(types, 's', 'r', 't', exclude_persons)}{{{h1}}} (m), "
            f"pb = (b) {_step(types, 's2', 'r2', 't2', exclude_persons)}{{1,{h2}}} (m) "
            "USING JOIN ON m "
            "WITH nodes(pa) + reverse(nodes(pb))[1..] AS ns, relationships(pa) + reverse(relationships(pb)) AS rs "
            f"WHERE {_UNIQUE_NS} RETURN ns, rs")
    return (
        "MATCH (a:Entity {entity_id: $src}), (b:Entity {entity_id: $dst}) "
        f"CALL (a, b) {{ {body} }} "
        f"{_COMPACT_RETURN}")


def _decode_compact(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """압축 질의 레코드 -> 행 목록. 묶음 행은 {"path_ids", "slots"(위치별 관계 레코드), "n"(관계 단위 행 수)}.
    `groups` 키가 없는 레코드는 구 질의 경로 행(path_ids, edges)으로 보고 그대로 둔다."""
    rows: list[dict[str, Any]] = []
    for rec in records:
        if "groups" not in rec:
            rows.append(rec)
            continue
        rels = {r["key"]: r for r in rec["rels"]}
        for g in rec["groups"]:
            rows.append({"path_ids": g["path_ids"], "n": g["n"],
                         "slots": [[rels[k] for k in slot] for slot in g["slots"]]})
    return rows


def _row_weight(row: dict[str, Any]) -> int:
    """행이 나타내는 관계 단위 경로 행 수(구 질의 기준). 묶음 행은 n, 구 경로 행은 1."""
    return row["n"] if "slots" in row else 1


def _check_max_hops(max_hops: int) -> int:
    if isinstance(max_hops, bool) or not isinstance(max_hops, int):
        raise ValueError(f"max_hops must be int: {max_hops!r}")
    if not 1 <= max_hops <= MAX_HOPS_LIMIT:
        raise ValueError(f"max_hops must be 1..{MAX_HOPS_LIMIT}: {max_hops}")
    return max_hops


def _snap_order(e: PathEdge) -> tuple:
    """0.5절 스냅샷 정렬 키(작을수록 우선): basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC."""
    b = e.props.get("basis_date") or date.min
    d = e.props.get("disclosed_at") or date.min
    return (-b.toordinal(), -d.toordinal(), -e.confidence, e.relation_id)


def _snap_key(e: PathEdge) -> tuple:
    return (e.rel_type, e.src_id, e.dst_id, e.props.get("share_class", "UNSPECIFIED"), "holder_role" in e.props)


def load_hub_ids_default(hub_file: str | os.PathLike | None = None) -> list[str]:
    """`config/hub_nodes.yaml`(또는 환경변수 KGRAPH_HUB_FILE) 의 허브 entity_id 목록. 파일이 없으면 []."""
    from kgraph.store.loader import load_hub_ids   # noqa: PLC0415 (지연 import)

    path = FsPath(hub_file or os.environ.get(_HUB_FILE_ENV) or _DEFAULT_HUB_FILE)
    return load_hub_ids(path)


class PathFinder:
    def __init__(self, svc: GraphService, hub_ids: list[str] | None = None,
                 hub_file: str | os.PathLike | None = None):
        """hub_ids 를 주면 그것을, 아니면 hub_file/KGRAPH_HUB_FILE/config/hub_nodes.yaml 에서 읽는다."""
        self._svc = svc
        self.hub_ids: list[str] = sorted(set(hub_ids if hub_ids is not None else load_hub_ids_default(hub_file)))
        self.last_query_info: dict[str, Any] = {}
        self._edge_memo: dict[tuple[str, str], PathEdge] = {}   # 질의 1회 안에서만 쓰는 (관계, 방향) -> PathEdge

    # ------------------------------------------------------------------ 공통
    def _fetch_rows(self, compact_query: str, legacy: tuple[str, str], params: dict[str, Any],
                    exclude_persons: bool, as_of: date) -> list[dict[str, Any]]:
        """경로 행(묶음 행 또는 구 경로 행). 가시성·개인/허브 제외·노드 중복 금지는 두 질의 모두 Cypher 에서 건다.
        압축 질의의 관계 단위 행 수 합이 MAX_PATH_ROWS 를 넘으면 구 질의(legacy = (match, extra_where))로 다시 받아
        구 동작대로 자른다(truncated)."""
        kw = dict(as_of=as_of, hub_ids=self.hub_ids, row_cap=MAX_PATH_ROWS + 1, **params)
        self._edge_memo = {}   # 질의마다 비운다(호출 사이에 결과를 기억하지 않음)
        rows = _decode_compact(self._svc._run(compact_query, **kw))
        n_rows = sum(_row_weight(r) for r in rows)
        truncated = False
        if n_rows > MAX_PATH_ROWS:
            rows = self._svc._run(_legacy_query(legacy[0], legacy[1], exclude_persons), **kw)
            truncated = len(rows) > MAX_PATH_ROWS
            if truncated:
                log.warning("경로 행이 상한(%d)을 넘어 잘렸다", MAX_PATH_ROWS)
                rows = rows[:MAX_PATH_ROWS]
            n_rows = len(rows)
        self.last_query_info = {
            "hub_ids_excluded": list(self.hub_ids), "persons_excluded_as_intermediate": exclude_persons,
            "as_of": as_of, "rows": n_rows, "truncated": truncated,
        }
        return rows

    def _slot_edge(self, er: dict[str, Any], trav: str) -> PathEdge:
        """묶음 행의 관계 레코드 -> PathEdge. 같은 질의에서 같은 관계·방향은 한 번만 만든다(`_edge` 와 같은 값)."""
        key = (er["key"], trav)
        edge = self._edge_memo.get(key)
        if edge is None:
            edge = self._edge_memo[key] = self._svc._edge(er, trav)
        return edge

    def _group_by_nodes(self, rows: list[dict[str, Any]]) -> dict[tuple[str, ...], list[list[list[PathEdge]]]]:
        """노드열 -> 위치별 후보 엣지 목록(relation_id 중복 제거). traversed 는 노드열 방향 기준으로 계산.
        묶음 행(slots)은 위치별 후보 관계를 이미 모아 온 것이고, 구 경로 행(edges)은 위치마다 관계 1개다."""
        grouped: dict[tuple[str, ...], list[dict[str, PathEdge]]] = {}
        for row in rows:
            ns = tuple(row["path_ids"])
            slots = grouped.setdefault(ns, [{} for _ in range(len(ns) - 1)])
            if "slots" in row:
                for i, cands in enumerate(row["slots"]):
                    for er in cands:
                        trav = "FORWARD" if er["src_id"] == ns[i] else "BACKWARD"
                        edge = self._slot_edge(er, trav)
                        slots[i].setdefault(edge.relation_id, edge)
                continue
            for i, er in enumerate(row["edges"]):
                trav = "FORWARD" if er["src_id"] == ns[i] else "BACKWARD"
                edge = self._svc._edge(er, trav)
                slots[i].setdefault(edge.relation_id, edge)
        return {ns: [list(s.values()) for s in slots] for ns, slots in grouped.items()}   # type: ignore[return-value]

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

    # ------------------------------------------------------------------ 노출 거르기 (F-12 "거르기 규칙")
    @staticmethod
    def _survivors(cands: list[PathEdge], min_confidence: float) -> list[PathEdge]:
        """한 위치의 후보: 스냅샷 그룹별 첫 건 -> min_confidence -> (confidence 내림차순, 스냅샷 순서).
        `_represent` 의 앞부분과 같은 규칙이다. 거르지 않는 경로를 건드리지 않으려고 따로 둔다."""
        best_by_key: dict[tuple, PathEdge] = {}
        for e in sorted(cands, key=_snap_order):
            best_by_key.setdefault(_snap_key(e), e)
        return sorted((e for e in best_by_key.values() if e.confidence >= min_confidence),
                      key=lambda e: (-e.confidence, _snap_order(e)))

    @staticmethod
    def _combine(ns: tuple[str, ...], pool: list[list[PathEdge]], picks: list[PathEdge]) -> Path:
        """위치별로 고른 엣지(picks)로 경로를 만든다. 같은 위치에 남은 후보(pool)는 alt_* 로 붙인다."""
        edges: list[PathEdge] = []
        for cands, pick in zip(pool, picks):
            alts = [e for e in cands if e.relation_id != pick.relation_id]
            if alts:
                pick = pick.model_copy(update={"props": {
                    **pick.props, "alt_relation_ids": [a.relation_id for a in alts],
                    "alt_evidence_ids": list(dict.fromkeys(x for a in alts for x in a.evidence_ids))}})
            edges.append(pick)
        return Path(path_id=make_path_id([e.relation_id for e in edges]), node_ids=list(ns), edges=edges,
                    hops=len(edges), score=math.prod(e.confidence for e in edges))

    @staticmethod
    def _mixed_picks(pool: list[list[PathEdge]]) -> list[PathEdge]:
        """두 방향이 섞인 조합 중 score 최대. 섞을 수 없으면 위치별 첫 건.
        첫 건들이 한 방향뿐이면 한 위치만 그 위치의 첫 반대 후보로 바꾼다(score 동률이면 가장 뒤 위치)."""
        first = [cands[0] for cands in pool]
        if len(first) < 2 or len({e.traversed for e in first}) > 1:
            return first
        best: tuple[float, int] | None = None
        picks = first
        for i, cands in enumerate(pool):
            other = next((e for e in cands if e.traversed != first[i].traversed), None)
            if other is None:
                continue
            swapped = [*first[:i], other, *first[i + 1:]]
            rank = (math.prod(e.confidence for e in swapped), i)
            if best is None or rank > best:
                best, picks = rank, swapped
        return picks

    def _filtered(self, rows: list[dict[str, Any]], min_confidence: float, share: float | None,
                  want: set[str] | None) -> tuple[str, list[Path]] | None:
        """대상 기업 하나의 행 -> (side, 조건을 만족한 경로 전부). 만족하는 경로가 없으면 None.
        share None = 지분율 조건 없음, want None = 방향 조건 없음. 지분율로 후보를 줄인 뒤 남은 엣지로 방향을 판정한다."""
        seqs: list[tuple[tuple[str, ...], list[list[PathEdge]]]] = []
        for ns, slots in self._group_by_nodes(rows).items():
            pool = [[e for e in self._survivors(cands, min_confidence)
                     if share is None or _edge_passes_share(e, share)] for cands in slots]
            if all(pool):
                seqs.append((ns, pool))
        if not seqs:
            return None

        def build(items, pick) -> list[Path]:
            out = [self._combine(ns, pool, pick(pool)) for ns, pool in items]
            out.sort(key=lambda p: (p.hops, -(p.score or 0.0), p.node_ids))
            return out

        def firsts(pool):
            return [cands[0] for cands in pool]

        min_hops = min(len(pool) for _, pool in seqs)
        base_side = self._side(build([s for s in seqs if len(s[1]) == min_hops], firsts))   # 지분율만 적용했을 때
        if want is None:
            return base_side, build(seqs, firsts)

        found: dict[str, list[Path]] = {}
        for side, traversed in (("UPSTREAM", "BACKWARD"), ("DOWNSTREAM", "FORWARD")):
            if side in want:
                one_way = [(ns, [[e for e in cands if e.traversed == traversed] for cands in pool]) for ns, pool in seqs]
                paths = build([s for s in one_way if all(s[1])], firsts)
                if paths:
                    found[side] = paths
        if "MIXED" in want:
            paths = build(seqs, self._mixed_picks)
            for h in sorted({p.hops for p in paths}):
                if self._side([p for p in paths if p.hops == h]) == "MIXED":
                    found["MIXED"] = [p for p in paths if p.hops >= h]
                    break
        if not found:
            return None
        order = get_args(Side)
        chosen = min(found, key=lambda s: (found[s][0].hops, s != base_side, -(found[s][0].score or 0.0), order.index(s)))
        return chosen, found[chosen]

    @staticmethod
    def _shown(paths: list[Path], side: str) -> list[Path]:
        """보여 줄 상위 경로. MIXED 인데 상위 경로가 한 방향뿐이면 마지막을 같은 길이의 반대 방향 포함 첫 경로로 바꾼다."""
        shown = paths[:MAX_REPR_PATHS]
        dirs = {e.traversed for p in shown for e in p.edges}
        if side == "MIXED" and len(dirs) == 1:
            other = next((p for p in paths[MAX_REPR_PATHS:] if p.hops == paths[0].hops
                          and any(e.traversed not in dirs for e in p.edges)), None)
            if other is not None:
                shown[-1] = other
        return shown

    # ------------------------------------------------------------------ 공개 API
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
        대표 경로는 (홉, 점수 내림차순) 상위 3개.

        sides·min_share_ratio 를 주면 두 조건을 모두 만족하는 경로가 max_hops 안에 하나라도 있는 기업을 찾고, hops·side·paths·
        alt_*·정렬·result_candidates 를 그런 경로만으로 계산한다. 지분율은 경로의 모든 HOLDS_SHARES 엣지에 걸고(같은 값 통과,
        None·"-" 탈락) 다른 유형은 통과한다. sides 는 방향별 결과의 합집합이며 기업마다 한 방향으로만 나온다.
        sides 가 None·빈 목록·세 방향 전부이고 min_share_ratio 가 None·0 이면 거르지 않는다."""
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
        share = min_share_ratio or None
        want: set[str] | None = set(sides or ())
        if not want or want == set(get_args(Side)):
            want = None
        by_target: dict[str, list[dict[str, Any]]] = {}
        for r in rows:
            by_target.setdefault(r["path_ids"][-1], []).append(r)
        items: list[tuple[int, int, str, str, list[Path]]] = []
        for tid, trows in by_target.items():
            if share is not None or want is not None:
                picked = self._filtered(trows, float(min_confidence), share, want)
                if picked is not None:
                    side, paths = picked
                    items.append((paths[0].hops, -len(paths), tid, side, self._shown(paths, side)))
                continue
            paths = self._paths(trows, float(min_confidence))
            if not paths:
                continue
            hops = paths[0].hops
            side = self._side([path for path in paths if path.hops == hops])
            items.append((hops, -len(paths), tid, side, paths))
        items.sort(key=lambda t: (t[0], t[1], t[2]))
        end = offset + limit
        self.last_query_info.update(result_candidates=len(items), result_limited=len(items) > end)
        items = items[offset:end]
        ents = {e.entity_id: e for e in self._entities([t[2] for t in items])}
        return [ExposureItem(entity=ents[tid], hops=h, paths=paths[:MAX_REPR_PATHS], side=side)  # type: ignore[arg-type]
                for h, _, tid, side, paths in items if tid in ents]

    # ------------------------------------------------------------------ 내부
    def _entities(self, ids: list[str]):
        rows = self._svc._run("MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN properties(n) AS p", ids=ids)
        return [self._svc._entity(r["p"]) for r in rows]
