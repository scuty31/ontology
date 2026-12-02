"""F-08 RawRelation -> Relation 변환, 같은 relation_id 행 합산(U-06, D-68), 해소 로그.

- relation_id 는 해소된 src/dst로 ids.make_relation_id 로만 만든다(D-29/D-46). valid_to 는 쓰지 않는다(F-09 계산).
- confidence(CR-08): 정형 API 관계는 1.0, 끝점 중 FUZZY가 있으면 그 점수(둘 다면 작은 값).
- 자기 루프(보유자와 피출자가 같은 엔터티로 해소)는 버리고 리포트한다(D-68).
- relation_id 입력 6요소가 같은 행은 해소 뒤 별도 단계 `merge_duplicate_relations(relations, MergeRule)` 로
  1건으로 합산한다(D-68, ontology/neo4j_mapping.md 2.5). 규칙은 MergeRule 인자로 바꿀 수 있다.
  합산 후에도 relation_id 가 겹치면 DuplicateRelationError 로 중단하고 행을 리포트한다(F-08 완료 조건).
"""
from __future__ import annotations

from collections import OrderedDict, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Literal

from kgraph.common.ids import make_relation_id
from kgraph.common.models import Entity, Evidence, Relation
from kgraph.ingest.dart.ownership import EntityRef, RawRelation
from kgraph.resolve.names import clean_name, foreign_like, person_like
from kgraph.resolve.resolver import Resolution, Resolver

EP_INVESTMENT = "otrCprInvstmntSttus"
EP_MAJOR = "hyslrSttus"
_METHOD_BY_SOURCE = {"DART_API": "STRUCTURED_API", "FTC_API": "STRUCTURED_API", "DART_DOC": "LLM",
                     "DERIVED": "RULE", "USER": "RULE"}


class DuplicateRelationError(ValueError):
    """relation_id 중복. groups = {relation_id: [(입력 순번, Relation, src 원문명, dst 원문명), ...]}"""

    def __init__(self, groups: dict[str, list[tuple[int, Relation, str, str]]]):
        self.groups = groups
        n = sum(len(v) for v in groups.values())
        super().__init__(f"duplicate relation_id: {len(groups)} ids, {n} rows "
                         f"(예: {next(iter(groups))})")

    def rows(self) -> list[dict]:
        out = []
        for rid, items in self.groups.items():
            for seq, r, s_raw, d_raw in items:
                out.append({"relation_id": rid, "input_seq": seq, "src_id": r.src_id, "src_name_raw": s_raw,
                            "dst_id": r.dst_id, "dst_name_raw": d_raw, "basis_date": r.basis_date.isoformat(),
                            "share_class": r.props.get("share_class") or "", "evidence_id": r.evidence_ids[0],
                            "props": dict(r.props)})
        return out


# --------------------------------------------------------------------------- 해소 로그
@dataclass
class LogRow:
    role: str                 # src | dst
    endpoint: str
    filer_id: str
    name_raw: str
    kind_hint: str
    resolution: Resolution
    count: int = 0
    evidence_url: str = ""
    rcept_no: str = ""


@dataclass
class ResolveLog:
    """해소 결과를 (역할, API, 제출회사, 원문명, 힌트) 단위로 모은다 -> resolve_report.csv·해소율.
    self_loop_rows: 버린 자기 루프 행, merge_groups: 합산 그룹 요약, anomalies: 합산 이상치(지분율 상한 등)."""
    rows: "OrderedDict[tuple, LogRow]" = field(default_factory=OrderedDict)
    relation_count: int = 0
    self_loop_rows: list[dict] = field(default_factory=list)
    merge_groups: list[dict] = field(default_factory=list)
    anomalies: list[dict] = field(default_factory=list)

    @property
    def self_loops(self) -> int:
        return len(self.self_loop_rows)

    def add(self, role: str, ref: EntityRef, ev: Evidence, res: Resolution) -> None:
        key = (role, ev.api_endpoint or "", ev.filer_id or "", ref.name_raw, ref.kind_hint or "")
        row = self.rows.get(key)
        if row is None:
            row = LogRow(role=role, endpoint=ev.api_endpoint or "", filer_id=ev.filer_id or "",
                         name_raw=ref.name_raw, kind_hint=ref.kind_hint or "", resolution=res,
                         evidence_url=ev.url or "", rcept_no=ev.rcept_no or "")
            self.rows[key] = row
        row.count += 1


# --------------------------------------------------------------------------- 합산 규칙 (U-06, D-68)
@dataclass(frozen=True)
class MergeRule:
    """같은 relation_id 행 합산 규칙. 기본값 = D-68 / ontology/neo4j_mapping.md 2.5.

    ratio_mode_by_endpoint: API별 share_ratio 규칙. same_or_sum = 소수 ratio_round 자리 반올림 값이 모두 같으면 그 값
    (합산 지분율을 행마다 반복한 공시), 다르면 합. sum = 합(행마다 각자 보유분). 목록에 없는 API는 default_ratio_mode.
    """
    sum_keys: tuple[str, ...] = ("shares", "book_value_krw")
    ratio_key: str = "share_ratio"
    ratio_mode_by_endpoint: tuple[tuple[str, str], ...] = ((EP_INVESTMENT, "same_or_sum"), (EP_MAJOR, "sum"))
    default_ratio_mode: Literal["same_or_sum", "sum", "max", "first"] = "same_or_sum"
    ratio_round: int = 2
    ratio_cap: float = 100.0
    text_join: str = " / "            # 서로 다른 문자열 값을 원천 행 순서대로 연결(acquisition_purpose, holder_relation_raw)
    priority: tuple[tuple[str, str], ...] = (("holder_role", "LARGEST_SHAREHOLDER"),)   # 하나라도 이 값이면 이 값
    count_key: str | None = "source_row_count"   # n >= 2 일 때만 기록

    def ratio_mode(self, endpoint: str | None) -> str:
        return dict(self.ratio_mode_by_endpoint).get(endpoint or "", self.default_ratio_mode)


DEFAULT_MERGE_RULE = MergeRule()


def _merge_ratio(values: list[float], mode: str, rule: MergeRule) -> tuple[float | None, bool]:
    """(합산 지분율, 상한 적용 여부)"""
    if not values:
        return None, False
    if mode == "first":
        return values[0], False
    if mode == "max":
        return max(values), False
    if mode == "same_or_sum" and len({round(v, rule.ratio_round) for v in values}) == 1:
        return values[0], False
    total = round(sum(values), 6)
    if total > rule.ratio_cap:
        return rule.ratio_cap, True
    return total, False


def merge_duplicate_relations(relations: list[Relation], rule: MergeRule | None = None, *,
                              endpoints: Mapping[str, str] | None = None,
                              log: ResolveLog | None = None) -> list[Relation]:
    """같은 relation_id(= 입력 6요소 동일) 그룹을 1건으로 합친다. 첫 등장 위치 유지(결정론). 단일 행은 그대로.

    endpoints: evidence_id -> api_endpoint (share_ratio 규칙 선택용). 없으면 default_ratio_mode.
    log: 주면 합산 그룹·이상치(지분율 상한)를 기록한다.
    """
    rule = rule or DEFAULT_MERGE_RULE
    endpoints = endpoints or {}
    groups: "OrderedDict[str, list[Relation]]" = OrderedDict()
    for r in relations:
        groups.setdefault(r.relation_id, []).append(r)
    priority = dict(rule.priority)
    out: list[Relation] = []
    for rid, items in groups.items():
        if len(items) == 1:
            out.append(items[0])
            continue
        first = items[0]
        endpoint = endpoints.get(first.evidence_ids[0])
        keys: list[str] = []
        for r in items:
            for k in r.props:
                if k not in keys and k != rule.count_key:
                    keys.append(k)
        props: dict = {}
        capped = False
        for k in keys:
            present = [r.props.get(k) for r in items if r.props.get(k) is not None]
            if k in rule.sum_keys:
                props[k] = sum(present) if present else None
            elif k == rule.ratio_key:
                props[k], capped = _merge_ratio([float(v) for v in present], rule.ratio_mode(endpoint), rule)
            elif k in priority:
                props[k] = priority[k] if priority[k] in present else (present[0] if present else None)
            elif present and all(isinstance(v, str) for v in present):
                uniq = list(dict.fromkeys(present))
                props[k] = uniq[0] if len(uniq) == 1 else rule.text_join.join(uniq)
            else:
                props[k] = present[0] if present else None
        if rule.count_key:
            props[rule.count_key] = sum(int(r.props.get(rule.count_key) or 1) for r in items)
        out.append(first.model_copy(update={"props": props, "confidence": min(r.confidence for r in items)}))
        if log is not None:
            ratios = [r.props.get(rule.ratio_key) for r in items]
            log.merge_groups.append({"relation_id": rid, "endpoint": endpoint or "", "src_id": first.src_id,
                                     "dst_id": first.dst_id, "rows": len(items), "share_ratio_in": ratios,
                                     "share_ratio_out": props.get(rule.ratio_key)})
            if capped:
                log.anomalies.append({"type": "share_ratio_capped", "relation_id": rid, "src_id": first.src_id,
                                      "dst_id": first.dst_id, "values": ratios})
    return out


def find_duplicate_ids(relations: list[Relation], src_raw: list[str] | None = None,
                       dst_raw: list[str] | None = None) -> dict[str, list[tuple[int, Relation, str, str]]]:
    seen: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(relations):
        seen[r.relation_id].append(i)
    return {rid: [(i, relations[i], (src_raw or [""] * len(relations))[i], (dst_raw or [""] * len(relations))[i])
                  for i in idxs]
            for rid, idxs in seen.items() if len(idxs) > 1}


# --------------------------------------------------------------------------- 변환
def refine_ref(ref: EntityRef, endpoint: str, role: str) -> EntityRef:
    """최대주주현황 주주(src)의 힌트 보강: 힌트 없음 + 정리명이 인명 모양(각주 달린 개인·영문 이름) -> PERSON.
    (F-03 guess_kind_hint는 "김현모 (주1)"·"Eugene M. Ohr" 등을 None으로 둔다 — T-16 9번)"""
    if ref.corp_code or ref.kind_hint is not None or endpoint != EP_MAJOR or role != "src":
        return ref
    cn = clean_name(ref.name_raw)
    _fl, strong = foreign_like(cn)
    if not strong and person_like(cn.core):
        return ref.model_copy(update={"kind_hint": "PERSON"})
    return ref


def _confidence(*res: Resolution) -> float:
    fz = [r.score for r in res if r.method == "FUZZY"]
    return min(fz) if fz else 1.0


def _new_entity(res: Resolution, resolver: Resolver, raw_names: set[str]) -> Entity | None:
    if resolver.is_master(res.entity_id):
        return None
    ent = resolver.get_entity(res.entity_id)
    if ent is not None:                              # corpCode 이름표 엔터티(비상장 등)
        return ent
    aliases = sorted(n for n in raw_names if n != res.name_clean)[:5]
    if res.method == "PERSON" or res.entity_id.startswith("PER:"):
        return Entity(entity_id=res.entity_id, kind="PERSON", name_ko=res.name_clean or res.entity_id,
                      aliases=aliases, is_resolved=False)
    if res.entity_id.startswith("UNR:"):
        return Entity(entity_id=res.entity_id, kind="ORG", name_ko=res.name_clean or res.entity_id,
                      aliases=aliases, is_resolved=False)
    # corp_code 직접 제공이지만 이름표에 없는 법인: 최소 Entity(F-09 끝점 누락 거부 방지)
    return Entity(entity_id=res.entity_id, kind="ORG", name_ko=res.name_clean or res.entity_id,
                  aliases=aliases, is_resolved=True)


def resolve_relations(raw: Iterable[RawRelation], resolver: Resolver, *,
                      log: ResolveLog | None = None,
                      merge: MergeRule | None = DEFAULT_MERGE_RULE,
                      share_class_from_name: bool = False) -> tuple[list[Relation], list[Entity], list[Evidence]]:
    """RawRelation -> (Relation, 신규 Entity, Evidence).

    신규 Entity = 입력 마스터(Resolver entities)에 없는 끝점: UNR:·PER:·corpCode 이름표 법인(인터페이스 확장).
    자기 루프(src == dst)는 버린다(log.self_loop_rows 에 기록, D-68).
    merge(인터페이스 추가): 기본 D-68 규칙으로 같은 relation_id 행을 합산한다. None 이면 합산하지 않는다
        (그때 중복이 있으면 바로 DuplicateRelationError).
    share_class_from_name(인터페이스 추가, 기본 False): share_class 가 없는 행(타법인출자현황)에서 피출자 원문명에
        주식 종류 표기("롯데칠성음료 우선주", "(1종종류주)")가 있으면 props.share_class 로 옮긴다 — 같은 회사의
        보통주·우선주 행이 합산되지 않고 CR-04처럼 별도 스냅샷이 된다(결정 필요, 기본은 명세대로 끔).
    합산 후에도 relation_id 가 중복이면 DuplicateRelationError(행 목록 포함)로 중단한다.
    """
    relations: list[Relation] = []
    src_raw: list[str] = []
    dst_raw: list[str] = []
    evidences: "OrderedDict[str, Evidence]" = OrderedDict()
    endpoints: dict[str, str] = {}
    resolutions: dict[str, Resolution] = {}
    raw_names: dict[str, set[str]] = defaultdict(set)

    for seq, rr in enumerate(raw):
        ev = rr.evidence
        ctx = ev.filer_id
        endpoint = ev.api_endpoint or ""
        ends = []
        for role, ref in (("src", rr.src_ref), ("dst", rr.dst_ref)):
            ref2 = refine_ref(ref, endpoint, role)
            res = resolver.resolve(ref2, context_corp_code=ctx)
            if log is not None:
                log.add(role, ref2, ev, res)
            ends.append(res)
        s, d = ends
        if log is not None:
            log.relation_count += 1
        if s.entity_id == d.entity_id:
            if log is not None:
                log.self_loop_rows.append({
                    "input_seq": seq, "endpoint": endpoint, "filer_id": ctx or "", "entity_id": s.entity_id,
                    "src_name_raw": rr.src_ref.name_raw, "src_method": s.method,
                    "dst_name_raw": rr.dst_ref.name_raw, "dst_method": d.method, "rcept_no": ev.rcept_no or ""})
            continue
        for ref, res in ((rr.src_ref, s), (rr.dst_ref, d)):
            resolutions.setdefault(res.entity_id, res)
            if not ref.corp_code:
                raw_names[res.entity_id].add(" ".join(ref.name_raw.split()))
        props = dict(rr.props)
        if share_class_from_name and props.get("share_class") is None and d.share_class_hint:
            props["share_class"] = d.share_class_hint
        rel = Relation(
            relation_id=make_relation_id(rr.rel_type, s.entity_id, d.entity_id, rr.basis_date,
                                         props.get("share_class"), ev.evidence_id),
            rel_type=rr.rel_type, src_id=s.entity_id, dst_id=d.entity_id, props=props,
            basis_date=rr.basis_date, disclosed_at=rr.disclosed_at, valid_to=None,
            method=_METHOD_BY_SOURCE.get(ev.source_type, "STRUCTURED_API"),   # type: ignore[arg-type]
            confidence=_confidence(s, d), evidence_ids=[ev.evidence_id],
        )
        relations.append(rel)
        src_raw.append(rr.src_ref.name_raw)
        dst_raw.append(rr.dst_ref.name_raw)
        evidences.setdefault(ev.evidence_id, ev)
        endpoints[ev.evidence_id] = endpoint

    if merge is not None:
        relations = merge_duplicate_relations(relations, merge, endpoints=endpoints, log=log)
        dups = find_duplicate_ids(relations)
    else:
        dups = find_duplicate_ids(relations, src_raw, dst_raw)
    if dups:
        raise DuplicateRelationError(dups)

    entities: list[Entity] = []
    for eid, res in resolutions.items():
        ent = _new_entity(res, resolver, raw_names.get(eid, set()))
        if ent is not None:
            entities.append(ent)
    return relations, entities, list(evidences.values())
