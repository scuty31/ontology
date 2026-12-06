"""kgraph 온톨로지 검증 스크립트 (ontology-architect 소유).

실행:  .venv/Scripts/python ontology/tools/validate.py      (프로젝트 루트에서)
검사 항목 (v0.2.0: 예시 데이터 = examples.ttl + examples_m2.ttl 합본)
  1. kgraph.ttl / shapes.ttl / examples.ttl / examples_m2.ttl 구문 파싱
  2. 어휘 폐쇄성: examples·shapes·CQ 질의에 쓰인 kg: 용어가 모두 kgraph.ttl에 선언되어 있는지
  3. SHACL: 예시 합본이 shapes.ttl을 위반 0건으로 통과하는지(경고는 집계만)
  4. SHACL 음성 테스트: 일부러 망가뜨린 데이터가 기대한 노드에서 위반을 내는지 (M1 + M2)
  5. CQ: cq_queries/CQ-*.rq를 예시 합본 위에서 실행해 *.expected.json과 일치하는지(행 순서 무관, 다중집합 비교)
     + 회귀: 출처 구분 키(CQ-01), M2 보고서 단위 스냅샷(CQ-10)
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
FF_NS = "https://w3id.org/kgraph/id/financial-fact/"
X_NS = "https://w3id.org/kgraph/id/extraction/"
MTH = Namespace("https://w3id.org/kgraph/code/method/")
ACCT = Namespace("https://w3id.org/kgraph/code/account/")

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
data_m1 = load("examples.ttl")
data_m2 = load("examples_m2.ttl")
data = Graph()
for t in data_m1:
    data.add(t)
for t in data_m2:
    data.add(t)
print(f"  kgraph.ttl {len(ont)} triples, shapes.ttl {len(shapes)} triples, "
      f"examples.ttl {len(data_m1)} triples, examples_m2.ttl {len(data_m2)} triples (합본 {len(data)})")
check(len(ont) > 0 and len(shapes) > 0 and len(data_m1) > 0 and len(data_m2) > 0, "네 파일 모두 파싱")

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


for name, g in (("examples.ttl", data_m1), ("examples_m2.ttl", data_m2), ("shapes.ttl", shapes)):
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
print("3. SHACL 검증: examples.ttl + examples_m2.ttl")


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
check(conforms and not viol, f"예시 합본 위반 0건 (위반 {len(viol)}, 경고 {len(warn)})")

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
# ---- M2 (v0.2.0) ----
R_GU22 = URIRef(REL_NS + "0508202260000001")   # 다솜건설 → 사랑개발PFV FY2022 (LLM)
R_GUUSD = URIRef(REL_NS + "0511202560000001")  # USD 보증
R_GU02 = URIRef(REL_NS + "0207202560000001")   # 가온전자 → 아라테크
R_CE = URIRef(REL_NS + "0511202570000001")     # 자금보충
R_SUP = URIRef(REL_NS + "0302202580000001")    # 마루소재 → 가온전자
R_MEM = URIRef(REL_NS + "01c1202640000001")    # 공정위 2026-05 소속
EV_GU = URIRef(EV_NS + "f052025300000001")
EV_USD = URIRef(EV_NS + "f052025300000003")
EV_FTC = URIRef(EV_NS + "fc12026500000000")
FF = URIRef(FF_NS + "02f2025000000002")
XA = URIRef(X_NS + "9e0000000000a001")
negatives += [
    ("[M2] LLM 관계에 extractedBy 없음", {R_GU22}, mutate(remove=[(R_GU22, KG.extractedBy, None)])),
    ("[M2] 정형 API 관계에 extractedBy", {R3}, mutate(add=[(R3, KG.extractedBy, XA)])),
    ("[M2] LLM 근거에 sectionId 없음", {R_GU, EV_GU}, mutate(remove=[(EV_GU, KG.sectionId, None)])),
    ("[M2] sourceTextSha1 형식 오류", {EV_USD}, mutate(remove=[(EV_USD, KG.sourceTextSha1, None)],
                                                   add=[(EV_USD, KG.sourceTextSha1, Literal("XYZ"))])),
    ("[M2] USD인데 amountKrw", {R_GUUSD}, mutate(add=[(R_GUUSD, KG.amountKrw, Literal(13000000000))])),
    ("[M2] amountOriginal만 있고 currency 없음", {R_GU02}, mutate(remove=[(R_GU02, KG.currency, None)])),
    ("[M2] amountKrw ≠ amountOriginal (KRW)", {R_GU02}, mutate(remove=[(R_GU02, KG.amountKrw, None)],
                                                          add=[(R_GU02, KG.amountKrw, Literal(1))])),
    ("[M2] startDate > endDate", {R_GUUSD}, mutate(remove=[(R_GUUSD, KG.endDate, None)],
                                                 add=[(R_GUUSD, KG.endDate, Literal("2024-01-01", datatype=XSD.date))])),
    ("[M2] amountBasis 목록 밖", {R_GU02}, mutate(remove=[(R_GU02, KG.amountBasis, None)],
                                               add=[(R_GU02, KG.amountBasis, Literal("한도"))])),
    ("[M2] 보증인 = 피보증인", {R_GU02}, mutate(remove=[(R_GU02, KG.guaranteedParty, None)],
                                              add=[(R_GU02, KG.guaranteedParty, URIRef(ENTITY_NS + "99990002"))])),
    ("[M2] 신용보강 enhancementType 없음", {R_CE}, mutate(remove=[(R_CE, KG.enhancementType, None)])),
    ("[M2] enhancementType '채무보증'(경계 위반)", {R_CE}, mutate(remove=[(R_CE, KG.enhancementType, None)],
                                                           add=[(R_CE, KG.enhancementType, Literal("채무보증"))])),
    ("[M2] salesRatio 120", {R_SUP}, mutate(remove=[(R_SUP, KG.salesRatio, None)],
                                          add=[(R_SUP, KG.salesRatio, Literal(Decimal("120.0")))])),
    ("[M2] 소속 관계 method=RULE", {R_MEM}, mutate(remove=[(R_MEM, KG.method, None)], add=[(R_MEM, KG.method, MTH.RULE)])),
    ("[M2] 공정위 근거에 apiEndpoint 없음", {EV_FTC}, mutate(remove=[(EV_FTC, KG.apiEndpoint, None)])),
    ("[M2] extractionId 형식 오류", {XA}, mutate(remove=[(XA, KG.extractionId, None)],
                                             add=[(XA, KG.extractionId, Literal("ext:abc"))])),
    ("[M2] 추출 활동 modelId 없음", {XA}, mutate(remove=[(XA, KG.modelId, None)])),
    ("[M2] 재무 fsDiv 목록 밖", {FF}, mutate(remove=[(FF, KG.fsDiv, None)], add=[(FF, KG.fsDiv, Literal("XYZ"))])),
    ("[M2] 재무 사실에 basisDate", {FF}, mutate(add=[(FF, KG.basisDate, Literal("2025-12-31", datatype=XSD.date))])),
    ("[M2] 재무 계정 6개 밖", {FF}, mutate(remove=[(FF, KG.account, None)],
                                        add=[(FF, KG.account, URIRef(str(ACCT) + "EBITDA"))])),
    ("[M2] factId 형식 오류", {FF}, mutate(remove=[(FF, KG.factId, None)], add=[(FF, KG.factId, Literal("fin:1"))])),
]
for label, focus, g in negatives:
    foci = focus if isinstance(focus, set) else {focus}
    ok, res = run_shacl(g)
    hit = [r for r in res if r["severity"] == SH.Violation and r["focus"] in foci]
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

# v0.2.0: 경고 전용 도형(SPARQL 경고는 도형 심각도를 따름)이 위반이 아니라 경고만 내는지
for wlabel, wfocus, wg in [
    ("KRW인데 amountKrw 없음", R_GU02, mutate(remove=[(R_GU02, KG.amountKrw, None)])),
    ("금액 있는데 amountBasis 없음", R_GU02, mutate(remove=[(R_GU02, KG.amountBasis, None)])),
    ("FTC 근거 docLocator 없음", EV_FTC, mutate(remove=[(EV_FTC, KG.docLocator, None)])),
    ("정형 API 관계에 API 근거 없음", R3, mutate(remove=[(R3, KG.hasEvidence, None)],
                                              add=[(R3, KG.hasEvidence, URIRef(EV_NS + "f052025300000001"))])),
]:
    ok_w, res_w = run_shacl(wg)
    v_w = [r for r in res_w if r["severity"] == SH.Violation and r["focus"] == wfocus]
    w_w = [r for r in res_w if r["severity"] == SH.Warning and r["focus"] == wfocus]
    check(not v_w and bool(w_w), f"[M2] {wlabel} → 위반 없음, 경고만")

# ---------------------------------------------------------------------------
# 5. CQ 질의
# ---------------------------------------------------------------------------
print("5. CQ SPARQL 질의 (examples.ttl + examples_m2.ttl + kgraph.ttl)")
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

# v0.2.0 회귀: M2 보고서 단위 스냅샷 — 같은 공시회사(다솜건설)의 더 오래된 보고서(FY2024)에서 온 열린 보증은
# 최신 보고서(FY2025)가 있으면 숨는다(valid_to를 아직 못 닫은 상태에서도 CQ-10이 중복을 내지 않아야 함).
R_OLD = URIRef(REL_NS + "0508202460000001")
EV_OLD = URIRef(EV_NS + "f052024300000001")
mg2 = Graph()
for t in qg:
    mg2.add(t)
for t in [
    (R_OLD, RDF.type, KG.GuaranteeRelation), (R_OLD, KG.relationId, Literal("rel:0508202460000001")),
    (R_OLD, KG.guarantor, URIRef(ENTITY_NS + "99990005")), (R_OLD, KG.guaranteedParty, URIRef(ENTITY_NS + "99990008")),
    (R_OLD, KG.amountOriginal, Literal(Decimal("25000000000.0"))), (R_OLD, KG.currency, Literal("KRW")),
    (R_OLD, KG.amountKrw, Literal(25000000000)),
    (R_OLD, KG.basisDate, Literal("2024-12-31", datatype=XSD.date)),
    (R_OLD, KG.disclosedAt, Literal("2025-03-20", datatype=XSD.date)),
    (R_OLD, KG.method, MTH.LLM), (R_OLD, KG.confidence, Literal(Decimal("0.9"))),
    (R_OLD, KG.extractedBy, XA), (R_OLD, KG.hasEvidence, EV_OLD),
    (EV_OLD, RDF.type, KG.Evidence), (EV_OLD, KG.sourceType, URIRef("https://w3id.org/kgraph/code/source-type/DART_DOC")),
    (EV_OLD, KG.filer, URIRef(ENTITY_NS + "99990005")),
]:
    mg2.add(t)
q10 = (ROOT / "cq_queries" / "CQ-10.rq").read_text(encoding="utf-8")
ids_new = sorted(str(row.relationId) for row in mg2.query(q10, initBindings=bind({"x": "99990005", "asOf": "2026-12-01"})))
ids_mid = sorted(str(row.relationId) for row in mg2.query(q10, initBindings=bind({"x": "99990005", "asOf": "2025-12-31"})))
check(ids_new == ["rel:0508202560000001", "rel:0511202560000001"],
      f"CQ-10 보고서 단위 스냅샷: 열린 FY2024 보증은 FY2025 보고서에 가려짐 (got {ids_new})")
check(ids_mid == ["rel:0508202460000001"],
      f"CQ-10 보고서 단위 스냅샷: as_of 2025-12-31에는 FY2024 보증이 최신 (got {ids_mid})")

print(f"\nCQ 케이스 {cq_pass}/{cq_total} 통과")
print(f"전체 실패 {len(failures)}건")
sys.exit(1 if failures else 0)
