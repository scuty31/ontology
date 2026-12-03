"""kgraph 온톨로지 검증 스크립트 (ontology-architect 소유).

실행:  .venv/Scripts/python ontology/tools/validate.py      (프로젝트 루트에서)
검사 항목
  1. kgraph.ttl / shapes.ttl / examples.ttl 구문 파싱
  2. 어휘 폐쇄성: examples·shapes·CQ 질의에 쓰인 kg: 용어가 모두 kgraph.ttl에 선언되어 있는지
  3. SHACL: examples.ttl이 shapes.ttl을 위반 0건으로 통과하는지(경고는 집계만)
  4. SHACL 음성 테스트: 일부러 망가뜨린 데이터가 기대한 노드에서 위반을 내는지
  5. CQ: cq_queries/CQ-*.rq를 examples 위에서 실행해 *.expected.json과 일치하는지(행 순서 무관, 다중집합 비교)
종료 코드: 실패가 하나라도 있으면 1.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD

ROOT = Path(__file__).resolve().parents[1]          # ontology/
KG = Namespace("https://w3id.org/kgraph/ontology/")
ENTITY_NS = "https://w3id.org/kgraph/id/entity/"
REL_NS = "https://w3id.org/kgraph/id/relation/"
EV_NS = "https://w3id.org/kgraph/id/evidence/"

failures: list[str] = []


def check(ok: bool, label: str) -> None:
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    if not ok:
        failures.append(label)


def load(name: str) -> Graph:
    g = Graph()
    g.parse(ROOT / name, format="turtle")
    return g


# ---------------------------------------------------------------------------
# 1. 파싱
# ---------------------------------------------------------------------------
print("1. 구문 파싱")
ont = load("kgraph.ttl")
shapes = load("shapes.ttl")
data = load("examples.ttl")
print(f"  kgraph.ttl {len(ont)} triples, shapes.ttl {len(shapes)} triples, examples.ttl {len(data)} triples")
check(len(ont) > 0 and len(shapes) > 0 and len(data) > 0, "세 파일 모두 파싱")

# ---------------------------------------------------------------------------
# 2. 어휘 폐쇄성
# ---------------------------------------------------------------------------
print("2. 어휘 폐쇄성 (kg: 용어 선언 여부)")
declared = {s for s in ont.subjects() if isinstance(s, URIRef) and str(s).startswith(str(KG))}


def kg_terms(g: Graph) -> set[URIRef]:
    out = set()
    for t in g:
        for x in t:
            if isinstance(x, URIRef) and str(x).startswith(str(KG)):
                out.add(x)
    return out


for name, g in (("examples.ttl", data), ("shapes.ttl", shapes)):
    missing = sorted(str(t) for t in kg_terms(g) - declared)
    check(not missing, f"{name}: 미선언 kg: 용어 없음 {missing if missing else ''}")

query_terms = set()
for rq in sorted((ROOT / "cq_queries").glob("CQ-*.rq")):
    for local in re.findall(r"\bkg:([A-Za-z][A-Za-z0-9_]*)", rq.read_text(encoding="utf-8")):
        query_terms.add(KG[local])
missing = sorted(str(t) for t in query_terms - declared)
check(not missing, f"CQ 질의(.rq): 미선언 kg: 용어 없음 {missing if missing else ''}")

# ---------------------------------------------------------------------------
# 3. SHACL (양성)
# ---------------------------------------------------------------------------
print("3. SHACL 검증: examples.ttl")


def run_shacl(dg: Graph):
    # 주의: pyshacl의 ont_graph는 inference="none"일 때 데이터 그래프에 섞이지 않는다(0.40.2에서 확인).
    # 코드 개념(kg:isListedMarket)·클래스 계층(rdfs:subClassOf*)을 쓰는 제약이 있으므로 온톨로지를 직접 합쳐서 검증한다.
    merged = Graph()
    for t in dg:
        merged.add(t)
    for t in ont:
        merged.add(t)
    conforms, rg, _ = validate(merged, shacl_graph=shapes, inference="none",
                               advanced=True, allow_warnings=True)
    res = []
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        res.append({
            "severity": rg.value(r, SH.resultSeverity),
            "focus": rg.value(r, SH.focusNode),
            "path": rg.value(r, SH.resultPath),
            "message": str(rg.value(r, SH.resultMessage)),
        })
    return conforms, res


conforms, results = run_shacl(data)
viol = [r for r in results if r["severity"] == SH.Violation]
warn = [r for r in results if r["severity"] == SH.Warning]
for r in viol:
    print(f"    VIOLATION {r['focus']} {r['path']} :: {r['message']}")
for r in warn:
    print(f"    warning   {r['focus']} {r['path']} :: {r['message']}")
check(conforms and not viol, f"examples.ttl 위반 0건 (위반 {len(viol)}, 경고 {len(warn)})")

# ---------------------------------------------------------------------------
# 4. SHACL 음성 테스트
# ---------------------------------------------------------------------------
print("4. SHACL 음성 테스트 (망가뜨린 데이터가 위반을 내야 함)")
R3 = URIRef(REL_NS + "0102202510000001")
R_GU = URIRef(REL_NS + "0508202560000001")
EV_R3 = URIRef(EV_NS + "f012025100000000")
R_HY = URIRef(REL_NS + "a101202520000001")


def mutate(remove=(), add=()):
    g = Graph()
    for t in data:
        g.add(t)
    for t in remove:
        g.remove(t)
    for t in add:
        g.add(t)
    return g


NEW_ORG = URIRef(ENTITY_NS + "99990099")
negatives = [
    ("근거 없는 관계 (D-04)", R3, mutate(remove=[(R3, KG.hasEvidence, None)])),
    ("지분율 150%", R3, mutate(remove=[(R3, KG.shareRatio, None)],
                              add=[(R3, KG.shareRatio, Literal(Decimal("150.0")))])),
    ("basisDate 누락", R3, mutate(remove=[(R3, KG.basisDate, None)])),
    ("validTo < disclosedAt", R3, mutate(add=[(R3, KG.validTo, Literal("2026-03-01", datatype=XSD.date))])),
    ("disclosedAt < basisDate", R3, mutate(remove=[(R3, KG.disclosedAt, None)],
                                           add=[(R3, KG.disclosedAt, Literal("2025-06-30", datatype=XSD.date))])),
    ("신뢰도 1.5", R3, mutate(remove=[(R3, KG.confidence, None)],
                            add=[(R3, KG.confidence, Literal(Decimal("1.5")))])),
    ("보유자 = 피출자", R3, mutate(remove=[(R3, KG.shareholder, None)],
                                add=[(R3, KG.shareholder, URIRef(ENTITY_NS + "99990002"))])),
    ("상장시장인데 ListedCompany 타입 없음", NEW_ORG, mutate(add=[
        (NEW_ORG, RDF.type, KG.Organization), (NEW_ORG, KG.entityId, Literal("99990099")),
        (NEW_ORG, KG.nameKo, Literal("가상상장사")),
        (NEW_ORG, KG.market, URIRef("https://w3id.org/kgraph/code/market/KOSPI"))])),
    ("LLM 관계 근거에 snippet 없음", R_GU, mutate(
        remove=[(URIRef(EV_NS + "f052025300000001"), KG.snippet, None)])),
    ("관계 인용 DART 근거에 filer 없음", EV_R3, mutate(remove=[(EV_R3, KG.filer, None)])),
    ("rceptDate와 접수번호 앞 8자리 불일치", EV_R3, mutate(
        remove=[(EV_R3, KG.rceptDate, None)], add=[(EV_R3, KG.rceptDate, Literal("2026-03-17", datatype=XSD.date))])),
    ("최대주주현황 행인데 shareClass 없음", R_HY, mutate(remove=[(R_HY, KG.shareClass, None)])),
    ("범용 hasSource 직접 사용", R3, mutate(add=[(R3, KG.hasSource, URIRef(ENTITY_NS + "99990001"))])),
    ("sourceRowCount 1 (v0.1.1)", R3, mutate(remove=[(R3, KG.sourceRowCount, None)],
                                           add=[(R3, KG.sourceRowCount, Literal(1))])),
]
for label, focus, g in negatives:
    ok, res = run_shacl(g)
    hit = [r for r in res if r["severity"] == SH.Violation and r["focus"] == focus]
    check((not ok) and bool(hit), f"{label} → 위반 검출" + (f" ({hit[0]['message'][:50]})" if hit else ""))

# v0.1.1 (T-17): 음수 장부가액은 위반이 아니라 경고만 (실데이터 공시값 보존)
ok_neg, res_neg = run_shacl(mutate(remove=[(R3, KG.bookValueKrw, None)],
                                   add=[(R3, KG.bookValueKrw, Literal(-10043000000))]))
viol_neg = [r for r in res_neg if r["severity"] == SH.Violation]
warn_neg = [r for r in res_neg if r["severity"] == SH.Warning and r["focus"] == R3]
check(ok_neg and not viol_neg and bool(warn_neg), "음수 장부가액 → 위반 없음, 경고만 (v0.1.1)")

# v0.1.3 (T-35): validTo = disclosedAt(공시 시점에 이미 대체된 스냅샷)은 위반이 아니다
ok_eq, res_eq = run_shacl(mutate(add=[(R3, KG.validTo, Literal("2026-03-18", datatype=XSD.date))]))
viol_eq = [r for r in res_eq if r["severity"] == SH.Violation]
check(ok_eq and not viol_eq, "validTo = disclosedAt → 위반 없음 (v0.1.3)")

# ---------------------------------------------------------------------------
# 5. CQ 질의
# ---------------------------------------------------------------------------
print("5. CQ SPARQL 질의 (examples.ttl + kgraph.ttl)")
qg = Graph()
for t in data:
    qg.add(t)
for t in ont:
    qg.add(t)


def bind(params: dict) -> dict:
    b = {}
    for k, v in params.items():
        if k == "asOf":
            b[k] = Literal(v, datatype=XSD.date)
        elif k in ("x", "y", "z"):
            b[k] = URIRef(ENTITY_NS + v.replace(":", "-"))
        else:
            b[k] = Literal(v)
    return b


def norm(v):
    if v is None:
        return None
    if isinstance(v, Literal):
        p = v.toPython()
        if isinstance(p, bool):
            return p
        if isinstance(p, (int, float, Decimal)):
            return round(float(p), 9)
        if hasattr(p, "isoformat"):
            return p.isoformat()
        return str(p)
    return str(v)


def norm_exp(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (int, float)):
        return round(float(v), 9)
    return v


cq_total = cq_pass = 0
for ej in sorted((ROOT / "cq_queries").glob("CQ-*.expected.json")):
    spec = json.loads(ej.read_text(encoding="utf-8"))
    q = (ROOT / "cq_queries" / spec["sparql"]).read_text(encoding="utf-8")
    cols = spec["columns"]
    for case in spec["cases"]:
        cq_total += 1
        res = qg.query(q, initBindings=bind(case["params"]))
        got_vars = [str(v) for v in res.vars]
        if got_vars != cols:
            check(False, f"{spec['cq']} [{case['name']}] 컬럼 불일치 got={got_vars}")
            continue
        got = Counter(tuple(norm(row[i]) for i in range(len(cols))) for row in res)
        exp = Counter(tuple(norm_exp(x) for x in r) for r in case["expected"])
        ok = got == exp
        if ok:
            cq_pass += 1
        check(ok, f"{spec['cq']} [{case['name']}] {sum(got.values())}행")
        if not ok:
            for r in sorted(got - exp, key=str):
                print(f"      + unexpected {r}")
            for r in sorted(exp - got, key=str):
                print(f"      - missing    {r}")

# v0.1.2 (D-75) 회귀: 타법인출자현황 행에 이름 유래 shareClass(COMMON)가 붙어도
# 같은 쌍의 최대주주현황 행(COMMON)과 스냅샷 그룹이 섞이지 않아야 함(출처 구분 키) -> 라온홀딩스 최신 2행 유지
R_OTR = URIRef(REL_NS + "0102202510000001")
mg = Graph()
for t in qg:
    mg.add(t)
mg.add((R_OTR, KG.shareClass, Literal("COMMON")))
q01 = (ROOT / "cq_queries" / "CQ-01.rq").read_text(encoding="utf-8")
ids = sorted(str(row.relationId) for row in mg.query(q01, initBindings=bind({"x": "99990001", "asOf": "2026-12-01"})))
check(ids == ["rel:0102202510000001", "rel:0102202520000002"],
      f"CQ-01 출처 구분 키: 타법인출자 COMMON + 최대주주현황 COMMON → 2행 유지 (got {ids})")

print(f"\nCQ 케이스 {cq_pass}/{cq_total} 통과")
print(f"전체 실패 {len(failures)}건")
sys.exit(1 if failures else 0)
