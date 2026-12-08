"""mini_graph 픽스처 검증 (F-00 완료 조건) + examples.ttl 대응 검증."""
from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

from kgraph.common.ids import make_relation_id
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Event, Evidence, FinancialFact, Relation

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "tests" / "fixtures" / "mini_graph"
TTL = ROOT / "ontology" / "examples.ttl"
TTL_M2 = ROOT / "ontology" / "examples_m2.ttl"
EXTRA_ENTITIES = {"99990009", "99990010"}  # examples.ttl에 없는 추가 고립 노드


@pytest.fixture(scope="module")
def entities():
    return list(read_jsonl(FIX / "entities.jsonl", Entity))


@pytest.fixture(scope="module")
def relations():
    return list(read_jsonl(FIX / "relations.jsonl", Relation))


@pytest.fixture(scope="module")
def evidence():
    return list(read_jsonl(FIX / "evidence.jsonl", Evidence))


@pytest.fixture(scope="module")
def events():
    return list(read_jsonl(FIX / "events.jsonl", Event))


@pytest.fixture(scope="module")
def financials():
    return list(read_jsonl(FIX / "financials.jsonl", FinancialFact))


def test_all_models_validate_and_sizes(entities, relations, evidence, events, financials):
    assert len(entities) == 18
    assert len(relations) == 33 and len(evidence) == 32
    assert len(events) == 2 and len(financials) == 18


def test_files_are_utf8_lf_one_json_per_line():
    for name in ("entities", "relations", "evidence", "events", "financials"):
        raw = (FIX / f"{name}.jsonl").read_bytes()
        assert b"\r" not in raw
        for line in raw.decode("utf-8").splitlines():
            json.loads(line)


def test_ids_unique(entities, relations, evidence, events):
    for items, attr in [(entities, "entity_id"), (relations, "relation_id"),
                        (evidence, "evidence_id"), (events, "event_id")]:
        ids = [getattr(i, attr) for i in items]
        assert len(ids) == len(set(ids)), attr


def test_relation_id_duplicates_zero_and_hash_rule_collision_free(relations):
    """픽스처 ID 중복 0건 + 같은 행에 make_relation_id(CR-02)를 적용해도 충돌 0건."""
    assert len({r.relation_id for r in relations}) == len(relations)
    hashed = [
        make_relation_id(r.rel_type, r.src_id, r.dst_id, r.basis_date,
                         r.props.get("share_class"), r.evidence_ids[0])  # type: ignore[arg-type]
        for r in relations
    ]
    assert len(set(hashed)) == len(relations)


def test_common_preferred_pair_present_and_distinct(relations):
    pair = [r for r in relations if r.src_id == "PER:a1a1a1a1a1a1" and r.dst_id == "99990001"
            and r.basis_date == date(2025, 12, 31)]
    assert {r.props["share_class"] for r in pair} == {"COMMON", "PREFERRED"}
    assert len({r.evidence_ids[0] for r in pair}) == 1  # 같은 근거 공유(충돌 위험 조건)
    assert len({r.relation_id for r in pair}) == 2


def test_all_rel_types_covered(relations):
    assert {r.rel_type for r in relations} == {
        "HOLDS_SHARES", "MEMBER_OF_GROUP", "GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO"}


def test_no_valid_to_in_fixture(relations):
    assert all(r.valid_to is None for r in relations)
    for line in (FIX / "relations.jsonl").read_text(encoding="utf-8").splitlines():
        assert json.loads(line).get("valid_to") is None


def test_every_relation_has_evidence_and_refs_resolve(entities, relations, evidence, events, financials):
    ev_ids = {e.evidence_id for e in evidence}
    ent_ids = {e.entity_id for e in entities}
    for r in relations:
        assert r.evidence_ids and set(r.evidence_ids) <= ev_ids, r.relation_id
        assert r.src_id in ent_ids and r.dst_id in ent_ids, r.relation_id
    for e in entities:
        assert set(e.evidence_ids) <= ev_ids
    for x in [*events, *financials]:
        assert set(x.evidence_ids) <= ev_ids
    for ev in events:
        assert ev.entity_id in ent_ids
    for f in financials:
        assert f.entity_id in ent_ids


def test_dart_evidence_all_have_filer_id(evidence, entities):
    ent_ids = {e.entity_id for e in entities}
    dart = [e for e in evidence if e.source_type in ("DART_API", "DART_DOC")]
    assert dart
    for e in dart:
        assert e.filer_id, e.evidence_id
        assert e.filer_id in ent_ids


def test_dart_evidence_with_rcept_no_complete(evidence):
    for e in evidence:
        if e.rcept_no:
            assert len(e.rcept_no) == 14 and e.rcept_no[:8] == e.rcept_dt.strftime("%Y%m%d")


def test_fixture_contains_no_real_secrets_or_keys():
    text = "".join((FIX / f"{n}.jsonl").read_text(encoding="utf-8")
                   for n in ("entities", "relations", "evidence", "events", "financials"))
    assert "crtfc_key" not in text and "sk-ant" not in text


# ---- 필수 케이스 6종 ----
def _key(r: Relation):
    return (r.src_id, r.dst_id, r.props.get("share_class"))


def test_case1_snapshots_at_different_times(relations):
    holds = [r for r in relations if r.rel_type == "HOLDS_SHARES"]
    by = {}
    for r in holds:
        by.setdefault(_key(r), []).append(r)
    multi = [rs for rs in by.values() if len({r.basis_date for r in rs}) >= 2]
    assert multi
    laon_gaon = by[("99990001", "99990002", None)]
    assert {(r.basis_date, r.props["share_ratio"]) for r in laon_gaon} == {
        (date(2022, 12, 31), 45.0), (date(2025, 12, 31), 40.0)}
    assert {r.disclosed_at for r in laon_gaon} == {date(2023, 3, 20), date(2026, 3, 18)}


def test_case2_parallel_sources(relations):
    rs = [r for r in relations if r.src_id == "99990001" and r.dst_id == "99990002"
          and r.basis_date == date(2025, 12, 31)]
    assert sorted(str(r.props.get("share_class")) for r in rs) == ["COMMON", "None"]


def test_case3_disposed_stake(relations):
    rs = [r for r in relations if r.src_id == "99990004" and r.dst_id == "99990006"]
    assert [r.basis_date for r in rs] == [date(2022, 12, 31)]


def test_case4_fuzzy_confidence(relations):
    fz = [r for r in relations if r.rel_type == "HOLDS_SHARES" and r.confidence < 1.0]
    assert fz and all(r.confidence == 0.93 for r in fz)
    assert all(r.method == "STRUCTURED_API" for r in fz)


def test_case5_common_and_preferred(relations):
    assert {r.props.get("share_class") for r in relations} >= {"COMMON", "PREFERRED"}


def test_case6_roles_unr_and_new_investment(relations, entities):
    roles = {r.props.get("holder_role") for r in relations}
    assert {"LARGEST_SHAREHOLDER", "RELATED_PARTY"} <= roles
    persons = {e.entity_id for e in entities if e.kind == "PERSON"}
    assert {r.src_id for r in relations if r.props.get("holder_role")} >= persons
    unr = [e for e in entities if e.entity_id.startswith("UNR:")]
    assert unr and not unr[0].is_resolved
    assert any(r.dst_id == unr[0].entity_id for r in relations)
    new = [r for r in relations if r.src_id == "99990005" and r.dst_id == "99990008"
           and r.rel_type == "HOLDS_SHARES"]
    assert [r.basis_date for r in new] == [date(2025, 12, 31)]


def test_share_class_only_on_major_shareholder_rows(relations):
    for r in relations:
        if r.rel_type != "HOLDS_SHARES":
            continue
        if "holder_role" in r.props:
            assert r.props.get("share_class") in ("COMMON", "PREFERRED", "OTHER")
            assert r.props.get("holder_relation_raw")
        else:
            assert "share_class" not in r.props and "holder_relation_raw" not in r.props
        assert "is_related_party" not in r.props and "share_count" not in r.props
        assert isinstance(r.props["shares"], int)


def test_m2_events_and_financials(events, financials):
    assert any(e.event_type == "USER_HYPOTHETICAL" and e.evidence_ids == [] for e in events)
    assert any(e.event_type == "CREDITOR_MGMT_START" and e.evidence_ids for e in events)
    by_year = {}
    for fact in financials:
        by_year.setdefault(fact.fiscal_year, {})[fact.account] = fact.value_krw
    assert set(by_year) == {2023, 2024, 2025}
    for accounts in by_year.values():
        assert accounts["TOTAL_ASSETS"] == accounts["TOTAL_LIABILITIES"] + accounts["TOTAL_EQUITY"]
    assert Counter(f.fs_div for f in financials) == {"CFS": len(financials)}


# ---- examples.ttl 대응 ----
@pytest.fixture(scope="module")
def ttl():
    rdflib = pytest.importorskip("rdflib")
    g = rdflib.Graph()
    g.parse(TTL, format="turtle")
    g.parse(TTL_M2, format="turtle")
    return g


KG = "https://w3id.org/kgraph/ontology/"


def _val(g, s, p):
    from rdflib import URIRef
    vals = list(g.objects(s, URIRef(KG + p)))
    return vals[0] if vals else None


def test_matches_examples_ttl_relations(ttl, relations):
    from rdflib import RDF, URIRef
    by_id = {r.relation_id: r for r in relations}
    rel_nodes = {s: str(_val(ttl, s, "relationId")) for s in ttl.subjects(RDF.type, URIRef(KG + "ShareholdingRelation"))}
    ttl_ids = set(rel_nodes.values())
    assert ttl_ids <= set(by_id)
    # M1 HOLDS_SHARES 전부 ttl에 존재
    assert {r.relation_id for r in relations if r.rel_type == "HOLDS_SHARES"} == ttl_ids
    for node, rid in rel_nodes.items():
        r = by_id[rid]
        eid = lambda n: str(_val(ttl, n, "entityId"))
        assert r.src_id == eid(_val(ttl, node, "shareholder"))
        assert r.dst_id == eid(_val(ttl, node, "investee"))
        assert r.basis_date == date.fromisoformat(str(_val(ttl, node, "basisDate")))
        assert r.disclosed_at == date.fromisoformat(str(_val(ttl, node, "disclosedAt")))
        assert r.confidence == float(_val(ttl, node, "confidence"))
        assert r.props["share_ratio"] == float(_val(ttl, node, "shareRatio"))
        assert r.props["shares"] == int(_val(ttl, node, "shareCount"))
        sc = _val(ttl, node, "shareClass")
        assert r.props.get("share_class") == (str(sc) if sc is not None else None)
        hr = _val(ttl, node, "holderRole")
        assert r.props.get("holder_role") == (str(hr) if hr is not None else None)
        ev = [str(_val(ttl, e, "evidenceId")) for e in ttl.objects(node, URIRef(KG + "hasEvidence"))]
        assert r.evidence_ids == ev


def test_ttl_valid_to_set_recorded_in_readme(ttl):
    """F-09 기대값: ttl kg:validTo가 있는 관계 id 집합(README 표와 동일해야 함)."""
    from rdflib import RDF, URIRef
    got = {}
    for s in ttl.subjects(RDF.type, URIRef(KG + "ShareholdingRelation")):
        v = _val(ttl, s, "validTo")
        if v is not None:
            got[str(_val(ttl, s, "relationId"))] = str(v)
    assert got == {
        "rel:a101202220000001": "2026-03-18", "rel:0102202210000001": "2026-03-18",
        "rel:0302202210000001": "2026-03-24", "rel:0207202210000001": "2026-03-19",
        "rel:0708202210000001": "2026-03-30", "rel:0408202210000001": "2026-03-20",
        "rel:0406202210000001": "2026-03-20",
    }
    readme = (FIX / "README.md").read_text(encoding="utf-8")
    for rid, dt in got.items():
        row = next(l for l in readme.splitlines() if l.startswith(f"| {rid} "))
        assert dt in row


def test_matches_examples_ttl_entities_and_evidence(ttl, entities, evidence, relations):
    from rdflib import URIRef
    ttl_entity_ids = {str(o) for s, o in ttl.subject_objects(URIRef(KG + "entityId"))}
    assert {e.entity_id for e in entities} == ttl_entity_ids | EXTRA_ENTITIES
    ttl_ev = {str(o) for s, o in ttl.subject_objects(URIRef(KG + "evidenceId"))}
    assert {e.evidence_id for e in evidence} == ttl_ev
    for s, eid in ttl.subject_objects(URIRef(KG + "entityId")):
        fx = next(e for e in entities if e.entity_id == str(eid))
        assert fx.name_ko == str(_val(ttl, s, "nameKo"))
        resolved = _val(ttl, s, "isResolved")  # ttl이 명시한 경우만 비교(GRP/ANO는 미명시)
        if resolved is not None:
            assert fx.is_resolved == (str(resolved).lower() == "true")
    cq06 = json.loads((ROOT / "ontology" / "cq_queries" / "CQ-06.expected.json").read_text(encoding="utf-8"))
    for case in cq06["cases"]:
        row = dict(zip(cq06["columns"], case["expected"][0]))
        rel = next(r for r in relations if r.relation_id == case["params"]["relationId"])
        ev = next(e for e in evidence if e.evidence_id == row["evidenceId"])
        assert rel.evidence_ids[0] == ev.evidence_id
        assert ev.rcept_no == row["rceptNo"] and ev.filer_id == row["filerId"]
        assert ev.url == row["viewerUrl"] and ev.doc_locator == row["docLocator"]
        assert ev.snippet == row["snippet"] and ev.api_endpoint == row["apiEndpoint"]
