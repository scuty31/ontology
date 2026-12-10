"""F-09 GraphLoader 통합 테스트 (테스트 Neo4j 인스턴스, 마커 neo4j). Acceptance Criteria별 최소 1개."""
from __future__ import annotations

import json
from datetime import date

import pytest
from rdflib import Graph, Namespace

from kgraph.common.models import Evidence, Relation
from kgraph.store import schema
from kgraph.store.load import run_all

pytestmark = pytest.mark.neo4j

KG = Namespace("https://w3id.org/kgraph/ontology/")


def q(driver, query: str, **params):
    with driver.session() as s:
        return [r.data() for r in s.run(query, **params)]


def counts(driver) -> dict:
    return {
        "nodes": q(driver, "MATCH (n) RETURN count(n) AS n")[0]["n"],
        "rels": q(driver, "MATCH ()-[r]->() RETURN count(r) AS n")[0]["n"],
    }


# --- AC: ensure_schema -------------------------------------------------------
def test_ensure_schema_twice_and_matches_doc(loader, neo4j_driver):
    q(neo4j_driver, "CREATE INDEX holds_shares_relation_id FOR ()-[r:HOLDS_SHARES]-() ON (r.relation_id)")
    q(neo4j_driver, "CREATE INDEX guarantees_relation_id FOR ()-[r:GUARANTEES]-() ON (r.relation_id)")
    loader.ensure_schema()
    loader.ensure_schema()
    cons = {r["name"] for r in q(neo4j_driver, "SHOW CONSTRAINTS YIELD name RETURN name")}
    idx = {r["name"] for r in q(neo4j_driver, "SHOW INDEXES YIELD name, type WHERE type <> 'LOOKUP' RETURN name")}
    assert cons == schema.EXPECTED_CONSTRAINTS
    # 제약은 유니크 인덱스를 함께 만든다
    assert schema.EXPECTED_INDEXES <= idx
    assert idx - schema.EXPECTED_INDEXES == cons  # 그 외 인덱스는 제약 부속뿐
    ft = q(neo4j_driver, "SHOW INDEXES YIELD name, options WHERE name = 'entity_name_ft' RETURN options")[0]
    assert ft["options"]["indexConfig"]["fulltext.analyzer"] in ("cjk", schema.FULLTEXT_FALLBACK_ANALYZER)


def test_fulltext_search_korean(loaded, neo4j_driver):
    rows = q(neo4j_driver, "CALL db.index.fulltext.queryNodes('entity_name_ft', '가온전자') YIELD node RETURN node.entity_id AS id")
    assert "99990002" in {r["id"] for r in rows}


# --- AC: 멱등 -----------------------------------------------------------------
def test_idempotent_double_load(loader, mini, neo4j_driver):
    loader.ensure_schema()

    def load_all():
        loader.load_extraction_activities(mini["extraction_activities"])
        return (loader.load_entities(mini["entities"]), loader.load_evidence(mini["evidence"]),
                loader.load_relations(mini["relations"]), loader.load_events(mini["events"]),
                loader.load_financials(mini["financials"]))

    first = load_all()
    loader.compute_valid_to()
    c1 = counts(neo4j_driver)
    assert [s.rejected for s in first] == [0, 0, 0, 0, 0]
    assert (first[0].inserted, first[1].inserted, first[2].inserted) == (18, 32, 33)
    assert (first[3].inserted, first[4].inserted) == (2, 18)
    second = load_all()
    loader.compute_valid_to()
    assert counts(neo4j_driver) == c1
    assert [s.inserted for s in second] == [0, 0, 0, 0, 0]
    assert [s.updated for s in second] == [18, 32, 33, 2, 18]
    # 관계 relation_id 중복 없음
    dup = q(neo4j_driver, "MATCH ()-[r]->() WITH r.relation_id AS id, count(*) AS c WHERE id IS NOT NULL AND c > 1 RETURN id")
    assert dup == []


# --- AC: 거부 집계 ------------------------------------------------------------
def test_reject_relations(loader, mini, neo4j_driver):
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    base = mini["relations"][0]
    ok = base.model_copy(update={"relation_id": "rel:ok"})
    no_ev = Relation.model_construct(**{**base.model_dump(), "relation_id": "rel:noev", "evidence_ids": []})
    ev_missing = base.model_copy(update={"relation_id": "rel:evmiss", "evidence_ids": ["ev:does-not-exist"]})
    ev_partial = base.model_copy(update={"relation_id": "rel:evpart",
                                         "evidence_ids": [base.evidence_ids[0], "ev:does-not-exist"]})
    bad_src = base.model_copy(update={"relation_id": "rel:badsrc", "src_id": "NOPE"})
    bad_dst = base.model_copy(update={"relation_id": "rel:baddst", "dst_id": "NOPE"})
    bad_props = base.model_copy(update={"relation_id": "rel:badprops", "props": {"shares": 1.5}})
    st = loader.load_relations([ok, no_ev, ev_missing, ev_partial, bad_src, bad_dst, bad_props])
    assert st.inserted == 1 and st.updated == 0 and st.rejected == 6
    assert st.reject_reasons == {"no_evidence": 1, "evidence_not_found": 2, "src_not_found": 1,
                                 "dst_not_found": 1, "invalid_props": 1}
    assert st.reject_examples["evidence_not_found"] == ["rel:evmiss", "rel:evpart"]
    assert q(neo4j_driver, "MATCH ()-[r]->() RETURN count(r) AS n")[0]["n"] == 1


def test_reject_events_and_financials(loader, mini, neo4j_driver):
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    ev = mini["events"][0].model_copy(update={"event_id": "e-bad", "entity_id": "NOPE"})
    ev2 = mini["events"][0].model_copy(update={"event_id": "e-noev", "evidence_ids": []})
    st = loader.load_events([ev, ev2, *mini["events"]])
    assert st.rejected == 2 and st.reject_reasons == {"entity_not_found": 1, "no_evidence": 1} and st.inserted == 2
    f = mini["financials"][0].model_copy(update={"evidence_ids": ["ev:none"]})
    st = loader.load_financials([f, *mini["financials"]])
    assert st.rejected == 1 and st.reject_reasons == {"evidence_not_found": 1} and st.inserted == 18


def test_duplicate_in_same_call_counted_once(loader, mini):
    loader.ensure_schema()
    e = mini["entities"][0]
    st = loader.load_entities([e, e])
    assert (st.inserted, st.updated) == (1, 0)


# --- AC: 레이블·파생 속성 ------------------------------------------------------
def test_labels_consistent_with_market(loaded, mini, neo4j_driver):
    rows = q(neo4j_driver, "MATCH (n:Entity) RETURN n.entity_id AS id, n.kind AS kind, n.market AS market, labels(n) AS labels")
    assert len(rows) == 18
    for r in rows:
        labels = set(r["labels"])
        assert "Entity" in labels
        should_list = r["kind"] == "ORG" and r["market"] in ("KOSPI", "KOSDAQ", "KONEX")
        assert ("Listed" in labels) == should_list, r
        kind_label = {"ORG": "Organization", "PERSON": "Person", "GROUP": "BusinessGroup",
                      "ANONYMOUS": "AnonymousCounterparty"}[r["kind"]]
        assert kind_label in labels
        assert labels <= {"Entity", "Listed", kind_label}
    listed = {r["id"] for r in rows if "Listed" in r["labels"]}
    assert listed == {"99990001", "99990002", "99990003", "99990004", "99990005", "99990006", "99990009"}


def test_label_updates_on_reload(loaded, mini, neo4j_driver):
    e = next(x for x in mini["entities"] if x.entity_id == "99990002")
    loaded.load_entities([e.model_copy(update={"market": "UNLISTED"})])
    assert q(neo4j_driver, "MATCH (n:Listed {entity_id:'99990002'}) RETURN n")== []
    loaded.load_entities([e])
    assert len(q(neo4j_driver, "MATCH (n:Listed {entity_id:'99990002'}) RETURN n")) == 1


def test_derived_props(loaded, neo4j_driver):
    r = q(neo4j_driver, "MATCH (n:Entity {entity_id:'99990002'}) RETURN n.ksic_div2 AS d, n.search_text AS s, n.induty_code AS c")[0]
    assert r["c"] == "26429" and r["d"] == "26" and "가온전자" in r["s"]
    assert q(neo4j_driver, "MATCH (n:Entity {entity_id:'PER:a1a1a1a1a1a1'}) RETURN n.ksic_div2 AS d")[0]["d"] is None


# --- AC: 타입 -----------------------------------------------------------------
def test_property_types(loaded, neo4j_driver):
    assert q(neo4j_driver, "MATCH ()-[r:HOLDS_SHARES]->() WHERE r.shares IS NOT NULL OR r.is_related_party IS NOT NULL RETURN r") == []
    bad = q(neo4j_driver, """MATCH ()-[r:HOLDS_SHARES]->()
        WHERE NOT (r.basis_date IS :: DATE) OR NOT (r.disclosed_at IS :: DATE)
           OR (r.valid_to IS NOT NULL AND NOT (r.valid_to IS :: DATE))
           OR (r.share_count IS NOT NULL AND NOT (r.share_count IS :: INTEGER))
           OR (r.share_ratio IS NOT NULL AND NOT (r.share_ratio IS :: FLOAT))
           OR NOT (r.confidence IS :: FLOAT) OR NOT (r.evidence_ids IS :: LIST<STRING>)
        RETURN r.relation_id AS id""")
    assert bad == []
    assert q(neo4j_driver, "MATCH ()-[r:HOLDS_SHARES]->() WHERE r.share_count IS NOT NULL RETURN count(r) AS n")[0]["n"] >= 1
    bad_ev = q(neo4j_driver, "MATCH (e:Evidence) WHERE e.rcept_dt IS NOT NULL AND NOT (e.rcept_dt IS :: DATE) RETURN e")
    assert bad_ev == []
    assert q(neo4j_driver, "MATCH (e:Evidence {evidence_id:'ev:f012025200000000'}) RETURN e.bsns_year AS y, e.filer_id AS f")[0] \
        == {"y": 2025, "f": "99990001"}
    r = q(neo4j_driver, "MATCH ()-[r:HOLDS_SHARES {relation_id:'rel:a101202520000001'}]->() RETURN r.share_count AS c, r.share_class AS sc, r.holder_role AS hr")[0]
    assert r == {"c": 7000000, "sc": "COMMON", "hr": "LARGEST_SHAREHOLDER"}
    # null 속성은 만들지 않는다
    assert "name_en" not in q(neo4j_driver, "MATCH (n:Entity {entity_id:'PER:a1a1a1a1a1a1'}) RETURN keys(n) AS k")[0]["k"]


# --- AC: valid_to --------------------------------------------------------------
def _ttl_valid_to(path) -> dict[str, date]:
    g = Graph().parse(path, format="turtle")
    out = {}
    for rel, vt in g.subject_objects(KG.validTo):
        rid = str(g.value(rel, KG.relationId))
        out[rid] = vt.toPython()
    return out


def _valid_to_map(driver) -> dict[str, date | None]:
    rows = q(driver, "MATCH ()-[r]->() WHERE r.relation_id IS NOT NULL RETURN r.relation_id AS id, r.valid_to AS vt")
    return {r["id"]: (r["vt"].to_native() if r["vt"] is not None else None) for r in rows}


def test_valid_to_matches_examples_ttl(loaded, neo4j_driver, examples_ttl):
    expected = _ttl_valid_to(examples_ttl)
    assert len(expected) == 7
    actual = _valid_to_map(neo4j_driver)
    assert len(actual) == 33
    assert {k: v for k, v in actual.items() if v is not None} == {
        **expected, "rel:0508202260000001": date(2026, 3, 25),
    }
    # 최신 스냅샷(FY2025)은 비어 있다
    latest = q(neo4j_driver, "MATCH ()-[r:HOLDS_SHARES]->() WHERE r.basis_date = date('2025-12-31') AND r.valid_to IS NOT NULL RETURN r")
    assert latest == []
    # 값이 없으면 속성 자체가 없다
    assert q(neo4j_driver, "MATCH ()-[r]->() WHERE 'valid_to' IN keys(r) AND r.valid_to IS NULL RETURN r") == []


def test_compute_valid_to_stats_and_idempotent(loader, mini, neo4j_driver):
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    loader.load_extraction_activities(mini["extraction_activities"])
    loader.load_relations(mini["relations"])
    s1 = loader.compute_valid_to()
    assert (s1.closed, s1.opened) == (8, 0)
    s2 = loader.compute_valid_to()
    assert (s2.closed, s2.opened) == (0, 0) and s2.unchanged == s1.unchanged + 8
    # 이전 값이 지워진 경우 opened
    q(neo4j_driver, "MATCH ()-[r {relation_id:'rel:0102202510000001'}]->() SET r.valid_to = date('2030-01-01')")
    s3 = loader.compute_valid_to()
    assert (s3.closed, s3.opened) == (0, 1)
    assert _valid_to_map(neo4j_driver)["rel:0102202510000001"] is None


def test_next_report_013_does_not_close(loader, mini, neo4j_driver):
    """다음 보고서가 013(데이터 없음)이면 관계도 근거 소비도 없다 -> 닫지 않는다.
    (013 응답은 관계를 만들지 않으므로, 같은 범위 키의 더 늦은 Evidence만 있고 관계가 없는 상태로 재현)"""
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    fy22 = [r for r in mini["relations"] if r.basis_date.year == 2022]
    loader.load_extraction_activities(mini["extraction_activities"])
    loader.load_relations(fy22)
    ghost = Evidence(evidence_id="ev:ghost-013", source_type="DART_API", rcept_no="20260330990999",
                     report_name="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 30), bsns_year=2025,
                     api_endpoint="otrCprInvstmntSttus", doc_locator=None, snippet=None, url=None, filer_id="99990001")
    loader.load_evidence([ghost])
    stats = loader.compute_valid_to()
    assert stats.closed == 0
    assert all(v is None for v in _valid_to_map(neo4j_driver).values())


def test_year_split_equals_bulk(loader, mini, neo4j_driver, neo4j_clear):
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    loader.load_extraction_activities(mini["extraction_activities"])
    loader.load_relations([r for r in mini["relations"] if r.basis_date.year == 2022])
    s = loader.compute_valid_to()
    assert s.closed == 0 and all(v is None for v in _valid_to_map(neo4j_driver).values())
    loader.load_relations([r for r in mini["relations"] if r.basis_date.year != 2022])
    loader.compute_valid_to()
    split = _valid_to_map(neo4j_driver)

    neo4j_clear(neo4j_driver)  # 데이터만 비우고(스키마 유지) 일괄 적재
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    loader.load_extraction_activities(mini["extraction_activities"])
    loader.load_relations(mini["relations"])
    loader.compute_valid_to()
    assert _valid_to_map(neo4j_driver) == split
    assert sum(v is not None for v in split.values()) == 8


def test_input_valid_to_ignored(loader, mini, neo4j_driver):
    """수집 단계가 valid_to를 실어 보내도 적재기는 쓰지 않는다(D-30)."""
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    r = mini["relations"][0].model_copy(update={"valid_to": date(2030, 1, 1)})
    loader.load_relations([r])
    assert _valid_to_map(neo4j_driver)[r.relation_id] is None


# --- :Hub / coverage / CLI -------------------------------------------------------
def test_apply_hubs(loaded, neo4j_driver):
    res = loaded.apply_hubs(["99990001", "NOPE"])
    assert res == {"hubs": 1, "missing": ["NOPE"]}
    assert [r["id"] for r in q(neo4j_driver, "MATCH (n:Hub) RETURN n.entity_id AS id")] == ["99990001"]
    loaded.apply_hubs([])
    assert q(neo4j_driver, "MATCH (n:Hub) RETURN n") == []
    # 엔터티 재적재가 :Hub를 지우지 않는다
    loaded.apply_hubs(["99990001"])
    from kgraph.common.models import Entity
    loaded.load_entities([Entity(entity_id="99990001", kind="ORG", name_ko="라온홀딩스", market="KOSPI")])
    assert len(q(neo4j_driver, "MATCH (n:Hub:Listed) RETURN n")) == 1


def test_coverage_shape(loaded):
    cov = loaded.coverage()
    json.dumps(cov, ensure_ascii=False)  # F-22로 그대로 직렬화 가능
    assert cov["entities"]["total"] == 18
    assert cov["entities"]["by_market"]["KOSPI"] == 4 and cov["entities"]["by_market"]["KONEX"] == 1
    assert cov["entities"]["listed"] == 7
    assert cov["relations"]["total"] == 33
    assert cov["relations"]["by_type"]["HOLDS_SHARES"] == 18
    assert cov["relations"]["by_method"]["HOLDS_SHARES/STRUCTURED_API"] == 18
    assert cov["relations"]["by_method"]["GUARANTEES/LLM"] == 4
    assert cov["relations"]["by_year"]["2022"] == 8 and cov["relations"]["by_year"]["2025"] == 22
    assert cov["relations"]["valid_to"] == {"closed": 8, "open": 25}
    assert cov["evidence"] == 32


def test_cli_run_all_on_fixture(loader, fixture_dir, examples_ttl, neo4j_driver, tmp_path):
    hub = tmp_path / "hubs.yaml"
    hub.write_text("hubs:\n  - '99990001'\n", encoding="utf-8")
    out = run_all(loader, fixture_dir, hub)
    assert out["entities"]["inserted"] == 18 and out["relations"]["inserted"] == 33
    assert out["valid_to"]["closed"] == 8
    assert out["events"]["inserted"] == 2 and out["financials"]["inserted"] == 18
    assert out["hubs"] == {"hubs": 1, "missing": []}
    again = run_all(loader, fixture_dir, hub)
    assert again["entities"]["inserted"] == 0 and again["valid_to"]["closed"] == 0
    assert again["coverage"] == out["coverage"]
    assert {k: v for k, v in _valid_to_map(neo4j_driver).items() if v} == {
        **_ttl_valid_to(examples_ttl), "rel:0508202260000001": date(2026, 3, 25),
    }
    json.dumps(out, default=str)


def test_cli_main_with_env(neo4j_empty_db, neo4j_settings, fixture_dir, monkeypatch, capsys, tmp_path):
    from kgraph.common.config import get_settings
    from kgraph.store.load import main

    monkeypatch.setenv("NEO4J_URI", neo4j_settings.uri)   # 테스트 인스턴스(7688)
    monkeypatch.setenv("NEO4J_USER", neo4j_settings.user)
    monkeypatch.setenv("NEO4J_PASSWORD", neo4j_settings.password)
    get_settings.cache_clear()
    assert main(["--all", "--input-dir", str(fixture_dir), "--no-hubs"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["relations"]["inserted"] == 33 and out["coverage"]["entities"]["total"] == 18


def test_relation_unique_constraint_surfaces_and_source_count_is_stored(loaded, mini, neo4j_driver):
    from neo4j.exceptions import ConstraintError

    relation = mini["relations"][0]
    loaded.load_relations([relation.model_copy(update={"props": {**relation.props, "source_row_count": 3}})])
    query = "MATCH ()-[r {relation_id: $id}]->() RETURN r.source_row_count AS value"
    assert q(neo4j_driver, query, id=relation.relation_id) == [{"value": 3}]
    conflicting = relation.model_copy(update={"dst_id": "99990007"})
    assert conflicting.dst_id != relation.dst_id
    with pytest.raises(ConstraintError):
        loaded.load_relations([conflicting])
    loaded.load_relations([relation])
    assert q(neo4j_driver, query, id=relation.relation_id) == [{"value": None}]
