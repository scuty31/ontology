"""경로·노출 탐색 (F-12). `GraphService`(F-11)를 통해서만 Neo4j에 접근한다.

- 질의와 집계의 분리(neo4j_mapping.md 5.3~5.4): Cypher 는 **경로 단위 행**(노드열 + 엣지 목록)만 낸다.
  가시성(0.5절)은 경로의 모든 관계에 적용, 중간 노드의 개인(:Person)·허브 제외, 노드 중복 금지.
  최소 홉·대표 경로·side·평행 관계 대표 엣지 선택은 모두 여기(Python)에서 한다.
- `max_hops` 는 Cypher 파라미터가 될 수 없어 정수·상한(6) 검사 후 질의 문자열에 삽입한다. APOC 미사용(D-55).
- 평행 관계: 같은 노드열의 같은 위치에 후보 엣지가 여럿이면 (1) 0.5절 스냅샷 키 (rel_type, src, dst, share_class|UNSPECIFIED,
  출처 구분 holder_role IS NOT NULL — CR-11/D-75) 별로 basis_date DESC, disclosed_at DESC, confidence DESC, relation_id ASC
  첫 건만 남기고 (2) `min_confidence` 를 적용한 뒤 (3) 그중 confidence 최대(동률은 같은 스냅샷 순서)를 대표 엣지로 고른다
  (confidence 곱 최대화). 나머지 후보는 대표 엣지 props 의 `alt_relation_ids` / `alt_evidence_ids` 로 붙는다.
- 허브·개인 제외 사실은 반환 타입에 필드가 없어 `PathFinder.last_query_info` 에 남긴다.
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


def _passes_share_filter(path: Path, minimum: float) -> bool:
    for edge in path.edges:
        if edge.rel_type == "HOLDS_SHARES":
            ratio = edge.props.get("share_ratio")
            if not isinstance(ratio, (int, float)) or not ratio >= minimum:
                return False
    return True
_HUB_FILE_ENV = "KGRAPH_HUB_FILE"
_DEFAULT_HUB_FILE = FsPath(__file__).resolve().parents[3] / "config" / "hub_nodes.yaml"
MAX_REPR_PATHS = 3             # ExposureItem 대표 경로 수

_ROW_RETURN = (
    "RETURN [n IN nodes(p) | n.entity_id] AS path_ids, "
    "[r IN relationships(p) | {rel_type: type(r), src_id: startNode(r).entity_id, "
    "dst_id: endNode(r).entity_id, props: properties(r)}] AS edges "
    "LIMIT $row_cap"
)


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

    # ------------------------------------------------------------------ 공통
    def _fetch_rows(self, match: str, extra_where: str, params: dict[str, Any], exclude_persons: bool,
                    as_of: date) -> list[dict[str, Any]]:
        """경로 단위 행. match 는 `p` 를 바인딩하는 MATCH 절. 가시성·개인/허브 제외·노드 중복 금지를 모두 여기서 건다."""
        person = "NOT n:Person AND " if exclude_persons else ""
        query = (
            f"{match} WHERE {extra_where}all(r IN relationships(p) WHERE {_VISIBLE}) "
            f"AND all(n IN nodes(p)[1..-1] WHERE {person}NOT n.entity_id IN $hub_ids) "
            "AND all(i IN range(0, length(p) - 1) WHERE NOT nodes(p)[i] IN nodes(p)[i + 1..]) "
            f"{_ROW_RETURN}")
        rows = self._svc._run(query, as_of=as_of, hub_ids=self.hub_ids, row_cap=MAX_PATH_ROWS + 1, **params)
        truncated = len(rows) > MAX_PATH_ROWS
        if truncated:
            log.warning("경로 행이 상한(%d)을 넘어 잘렸다", MAX_PATH_ROWS)
            rows = rows[:MAX_PATH_ROWS]
        self.last_query_info = {
            "hub_ids_excluded": list(self.hub_ids), "persons_excluded_as_intermediate": exclude_persons,
            "as_of": as_of, "rows": len(rows), "truncated": truncated,
        }
        return rows

    def _group_by_nodes(self, rows: list[dict[str, Any]]) -> dict[tuple[str, ...], list[list[list[PathEdge]]]]:
        """노드열 -> 위치별 후보 엣지 목록(relation_id 중복 제거). traversed 는 노드열 방향 기준으로 계산."""
        grouped: dict[tuple[str, ...], list[dict[str, PathEdge]]] = {}
        for row in rows:
            ns = tuple(row["path_ids"])
            slots = grouped.setdefault(ns, [{} for _ in range(len(ns) - 1)])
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
        rows = self._fetch_rows(match, "", {"src": src_id, "dst": dst_id}, exclude_persons, _as_date(as_of))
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
        rows = self._fetch_rows(match, "y <> x AND ", {"x": entity_id}, exclude_persons, _as_date(as_of))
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

    # ------------------------------------------------------------------ 내부
    def _entities(self, ids: list[str]):
        rows = self._svc._run("MATCH (n:Entity) WHERE n.entity_id IN $ids RETURN properties(n) AS p", ids=ids)
        return [self._svc._entity(r["p"]) for r in rows]
