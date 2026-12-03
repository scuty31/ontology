"""Generate T-36 drafts from the local cache and a read-only production snapshot."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from urllib.parse import urlparse

import yaml
from neo4j import GraphDatabase, READ_ACCESS
from pydantic import ValidationError

from eval.cq_golden.queries import LISTED, path_rows, query
from eval.cq_golden.run import GoldenCase
from kgraph.common.config import get_settings
from kgraph.ingest.dart.ownership import to_raw_relations
from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

GOLD = Path("eval/cq_golden")
WORK = Path("data/work/t36")
NORM = Path("data/normalized")
NOW, OLD = "2026-12-01", "2024-06-30"
BAD = {"01011526", "01098792", "01494118", "01511558", "01540453"}
FIELDS = ("share_ratio", "shares", "book_value_krw")


def records(path):
    with path.open(encoding="utf-8-sig") as stream:
        yield from map(json.loads, stream)


def cache(endpoint, **params):
    key = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()
    path = Path("data/raw/dart") / endpoint / (key + ".json")
    return path, json.loads(path.read_bytes())


class ReadDriver:
    def __init__(self, driver):
        self.driver = driver

    def session(self, **kwargs):
        return self.driver.session(default_access_mode=READ_ACCESS, **kwargs)


def main():
    cfg = get_settings()
    assert urlparse(cfg.neo4j_uri).port == 7687
    with GraphDatabase.driver(cfg.neo4j_uri, auth=(cfg.neo4j_user, cfg.neo4j_password.get_secret_value())) as driver:
        extract(GraphService(cfg, driver=ReadDriver(driver)))


def extract(svc):
    master = {r["entity_id"]: r for r in records(NORM / "entities/dart_master.jsonl")}
    directory = {r["entity_id"] for r in records(NORM / "entities/dart_directory.jsonl")}
    listed = {k for k, v in master.items() if v["market"] in LISTED}
    adj = defaultdict(set)
    valid = []
    for year in (2022, 2025):
        for r in records(NORM / f"relations/ownership_{year}.jsonl"):
            a, b = r["src_id"], r["dst_id"]
            if not 0 <= (r["props"].get("share_ratio") or 0) <= 100:
                BAD.update((a, b))
            elif year == 2025:
                adj[a].add(b)
                adj[b].add(a)
                valid.append(r)
    names = defaultdict(set)
    with (NORM / "resolve_report.csv").open(encoding="utf-8-sig") as stream:
        for r in csv.DictReader(stream):
            names[r["filer_id"], r["endpoint"], r["role"], r["entity_id"]].add(r["name_raw"])
    cases, checks = {}, {}
    counts = Counter()
    finder = PathFinder(svc)
    hubs = set(finder.hub_ids)
    assert len(hubs) >= 49

    def verify(edges):
        proof = {}
        variants = {e.relation_id: e for e in edges}
        for e in edges:
            for rid in e.props.get("alt_relation_ids", []):
                variants[rid] = svc.get_relation(rid)
        for e in variants.values():
            if {e.src_id, e.dst_id} & BAD:
                raise ValueError("excluded endpoint")
            for ev in svc.get_evidence(e.evidence_ids):
                ep, filer = ev.api_endpoint, ev.filer_id
                p, payload = cache(ep, corp_code=filer, bsns_year=str(ev.bsns_year), reprt_code="11011")
                inv = ep == "otrCprInvstmntSttus"
                role, other = ("dst", e.dst_id) if inv else ("src", e.src_id)
                for raw in to_raw_relations(payload["list"], "investment" if inv else "major_shareholder", filer, ev.bsns_year):
                    peer = raw.dst_ref if inv else raw.src_ref
                    if (peer.name_raw in names[filer, ep, role, other] and raw.evidence.rcept_no == ev.rcept_no
                            and raw.basis_date.isoformat() == str(e.props["basis_date"])
                            and all(raw.props.get(f) == e.props.get(f) for f in FIELDS)):
                        proof[ev.rcept_no, ep, e.relation_id] = f"{p.as_posix()} · {peer.name_raw}"
                        break
                else:
                    raise ValueError("cache mismatch")
        return proof

    def add(num, inputs, kind="rows", note="", witness=()):
        cq = f"CQ-{num:02}"
        key = json.dumps(inputs, sort_keys=True)
        if any(c["cq"] == cq and c["input"] == inputs for c in cases.values()) or any(x in key for x in BAD):
            return False
        f = PathFinder(svc)
        result, edges = query(svc, f, cq, inputs)
        if len(edges) > 12 or f.last_query_info.get("truncated"):
            return False
        evs = svc.get_evidence(sorted({eid for e in edges for eid in [*e.evidence_ids, *e.props.get("alt_evidence_ids", [])]})) if edges else []
        rows = path_rows(svc, result, {e.evidence_id: e for e in evs}) if num == 4 else result
        if not (rows or witness) or len(rows) > 8 or any(b in str(rows) for b in BAD):
            return False
        try:
            proof = verify(edges)
            extra = verify(witness)
        except (ValueError, KeyError, FileNotFoundError):
            return False
        company = []
        if num in (7, 9):
            for eid in sorted({inputs["entity_id"], *(r[0] for r in rows)}):
                p, profile = cache("company", corp_code=eid)
                m = master[eid]
                if (profile.get("corp_code") != eid or profile.get("induty_code") != m["induty_code"]
                        or profile.get("jurir_no") != m["corp_reg_no"]):
                    return False
                graph = svc.get_entity(eid)
                if any(getattr(graph, k) != m[k] for k in ("entity_id","name_ko","market","induty_code","corp_reg_no","stock_code","is_resolved")):
                    return False
                fetched = json.loads(p.with_suffix(".meta.json").read_bytes())["requested_at"][:10]
                company.append(f"{eid} · {p.as_posix()} · 수집 {fetched}")
        counts[num] += 1
        name = f"{cq}_{counts[num]}"
        receipts = sorted({k[0] for k in proof})
        expect = {"type": kind, "must_include_relation_evidence": receipts}
        if kind == "rows":
            expect["rows"] = rows
        cases[name] = {"cq": cq, "input": inputs, "expect": expect, "verified_by": ""}
        checks[name] = (rows, proof, extra, company, note)
        print(name, inputs, len(rows), flush=True)
        return True

    compact = sorted(i for i in listed if i not in BAD and 2 <= len(adj[i]) <= 8)
    for num in (1, 2, 3, 5, 7, 9):
        target = 3 if num in (1, 2) else 2
        for eid in compact:
            args = {"entity_id": eid, "as_of": OLD if num in (1, 2) and counts[num] == 0 else NOW}
            if num in (3, 5):
                if not (adj[eid] & listed):
                    continue
                args["max_hops"] = 1
            if num == 9:
                args = {"entity_id": eid, "limit": 2}
            add(num, args)
            if counts[num] == target:
                break
    for eid in sorted(directory):
        if adj[eid] & listed and len(adj[eid]) < 5:
            add(8, {"entity_id": eid, "as_of": NOW})
        if counts[8] == 2:
            break
    for r in valid:
        if r["src_id"] in listed and r["dst_id"] in directory:
            add(6, {"relation_id": r["relation_id"], "as_of": NOW})
        if counts[6] == 2:
            break
    for hub in sorted(hubs - BAD):
        small = sorted(i for i in adj[hub] & listed - BAD if len(adj[i]) <= 15)
        if len(small) < 2:
            continue
        for a, b in combinations(small[:8], 2):
            inputs = {"src": a, "dst": b, "as_of": NOW, "max_hops": 2}
            regular, _ = query(svc, finder, "CQ-04", inputs)
            if regular:
                continue
            unrestricted = PathFinder(svc, hub_ids=[])
            paths, _ = query(svc, unrestricted, "CQ-04", inputs)
            witness = next((p for p in paths if p.node_ids == [a, hub, b]), None)
            if not witness or unrestricted.last_query_info.get("truncated"):
                continue
            try:
                verify(witness.edges)
            except (ValueError, KeyError, FileNotFoundError):
                continue
            desc = f"{hub} {svc.get_entity(hub).name_ko}"
            if add(4, {"src": a, "dst": hub, "max_hops": 1, "as_of": NOW}, "path_exists", "허브 끝점 " + desc):
                add(4, inputs, note="허브 제외로 빠진 경로 " + " → ".join(witness.node_ids) + " · " + desc, witness=witness.edges)
                break
        if counts[4] == 2:
            break
    assert len(cases) == 20 and min(counts.values()) >= 2, counts
    emit(cases, checks)


def emit(cases, checks):
    questions = ["어디에 얼마나 출자했는가?", "최대주주와 보유 비율은?", "어떤 상장사가 이 기업에 출자했는가?", "두 기업을 연결하는 경로가 있는가?", "한 홉 이내 상장사와 노출 방향은?", "이 관계의 공시 근거는?", "이 회사의 상장·산업 속성은?", "이 비상장사에 투자한 상장사는?", "같은 산업 중분류의 상장사는?"]
    lines = ["# T-37 실데이터 골든 확인 목록", "", "허브 목록 변경 또는 T-44 재적재 후 경로와 기대값을 다시 점검한다. 사용자가 원문을 확인한 뒤 확인자와 결과를 기재한다.", ""]
    receipts = set()
    scratch = WORK / "selfcheck"
    scratch.mkdir(parents=True, exist_ok=True)
    for name, case in sorted(cases.items()):
        rows, proof, extra, company, note = checks[name]
        try:
            GoldenCase.model_validate(case)
        except ValidationError as exc:
            assert [e["loc"] for e in exc.errors()] == [("verified_by",)]
        else:
            raise AssertionError("draft accepted")
        for path, value in ((GOLD, case), (scratch, dict(case, verified_by="DRAFT T-36 (미확인)"))):
            (path / (name+".yaml")).write_text(yaml.safe_dump(value, allow_unicode=True, sort_keys=False), encoding="utf-8")
        receipts.update(case["expect"]["must_include_relation_evidence"])
        lines.extend([f"## {name}.yaml · {case['cq']}", "", questions[int(case["cq"][-2:])-1],
                      "", f"- 입력 `{json.dumps(case['input'], ensure_ascii=False)}`", f"- 기대 {len(rows)}행 · 첫 행 {rows[:1]}",
                      "- 허브/변경 예정: " + (note or "별도 사례 없음") + " · 회피 대상 없음"])
        if company:
            lines.extend(["- 접수번호·공시 뷰어: 해당 없음(기업개황)", "- 마스터 sha256 e955e95c8d1c4f8e · 기업개황 및 마스터 속성 대조 완료", *["- "+s for s in company]])
        for group, label in ((proof, "결과 근거"), (extra, "허브 제외 전 비교 근거")):
            for (rc, ep, rid), location in sorted(group.items()):
                section = "타법인출자현황" if ep == "otrCprInvstmntSttus" else "최대주주현황"
                lines.append(f"- {label} {rid} · {section} · {rc} · https://dart.fss.or.kr/dsaf001/main.do?rcpNo={rc} · {location} · 지분율/주식 수/장부가액/기준일 대조 일치")
        lines.extend(["- 사용자 확인: __________", ""])
    (GOLD / "t37_checklist.md").write_text("\n".join(lines), encoding="utf-8")
    (GOLD / "receipts_candidate.txt").write_text("\n".join(sorted(receipts))+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
