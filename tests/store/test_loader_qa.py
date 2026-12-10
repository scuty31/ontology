"""T-10 QA 보강 테스트 (F-09). 테스트 인스턴스(7688)만 사용. 성능 측정은 KGRAPH_QA_PERF=1 일 때만."""
from __future__ import annotations

import logging
import os
import subprocess
import sys
import time
import traceback
from datetime import date
from pathlib import Path

import pytest

from kgraph.common.config import Settings
from kgraph.common.models import Entity, Evidence, Relation
from kgraph.store.loader import GraphLoader

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.neo4j


def q(driver, query: str, **params):
    with driver.session() as s:
        return [r.data() for r in s.run(query, **params)]


def vt_map(driver) -> dict:
    rows = q(driver, "MATCH ()-[r]->() WHERE r.relation_id IS NOT NULL RETURN r.relation_id AS id, r.valid_to AS vt")
    return {r["id"]: (r["vt"].to_native() if r["vt"] is not None else None) for r in rows}


def ev(eid, rcept_dt, filer="99990001", api="otrCprInvstmntSttus", year=2025) -> Evidence:
    return Evidence(evidence_id=eid, source_type="DART_API", rcept_no=eid.replace("ev:", "9") + "000000",
                    report_name="x", rcept_dt=rcept_dt, bsns_year=year, api_endpoint=api, filer_id=filer,
                    doc_locator=None, snippet=None, url=None)


def rel(rid, evid, basis, rcept, src="99990001", dst="99990002", rel_type="HOLDS_SHARES", method="STRUCTURED_API",
        props=None) -> Relation:
    return Relation(relation_id=rid, rel_type=rel_type, src_id=src, dst_id=dst, props=props or {},
                    basis_date=basis, disclosed_at=rcept, method=method, confidence=1.0, evidence_ids=[evid])


@pytest.fixture
def base(loader, mini):
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    return loader


# ---------------------------------------------------------------- valid_to 엣지 케이스
@pytest.mark.parametrize("reverse", [False, True])
def test_same_basis_date_later_rcept_closes_earlier_report(base, neo4j_driver, reverse):
    """같은 기준일 보고서 2개(원본 25a + 나중 접수본 25b, v0.1.3 6장): 보고서 순서 (basis_date, rcept_no)에서 22 -> 25a -> 25b.
    22는 25a 접수일, 25a는 같은 기준일의 더 늦은 접수본 25b 접수일에 닫히고, 마지막 25b만 열려 있다."""
    evs = [ev("ev:r22", date(2023, 3, 20), year=2022), ev("ev:r25a", date(2026, 3, 18)), ev("ev:r25b", date(2026, 4, 10))]
    rels = [rel("rel:22", "ev:r22", date(2022, 12, 31), date(2023, 3, 20)),
            rel("rel:25a", "ev:r25a", date(2025, 12, 31), date(2026, 3, 18)),
            rel("rel:25b", "ev:r25b", date(2025, 12, 31), date(2026, 4, 10), dst="99990003")]
    if reverse:
        evs, rels = evs[::-1], rels[::-1]
    base.load_evidence(evs)
    base.load_relations(rels)
    base.compute_valid_to()
    assert vt_map(neo4j_driver) == {"rel:22": date(2026, 3, 18), "rel:25a": date(2026, 4, 10), "rel:25b": None}


def test_disposal_then_reacquire(base, neo4j_driver):
    """FY22 A->B, FY23 (B 없음, 다른 행), FY24 A->B 재취득: FY22는 FY23 접수일, FY23은 FY24 접수일에 닫힘."""
    base.load_evidence([ev("ev:y22", date(2023, 3, 20), year=2022), ev("ev:y23", date(2024, 3, 20), year=2023),
                        ev("ev:y24", date(2025, 3, 20), year=2024)])
    base.load_relations([
        rel("rel:b22", "ev:y22", date(2022, 12, 31), date(2023, 3, 20)),
        rel("rel:c23", "ev:y23", date(2023, 12, 31), date(2024, 3, 20), dst="99990003"),
        rel("rel:b24", "ev:y24", date(2024, 12, 31), date(2025, 3, 20)),
    ])
    st = base.compute_valid_to()
    assert vt_map(neo4j_driver) == {"rel:b22": date(2024, 3, 20), "rel:c23": date(2025, 3, 20), "rel:b24": None}
    assert st.closed == 2 and st.unchanged == 1


def test_013_in_the_middle_is_skipped(base, neo4j_driver):
    """중간 연도 보고서가 013(관계 없음, Evidence 도 없음)이면 건너뛰고 그다음 실데이터 보고서 접수일에 닫힌다."""
    base.load_evidence([ev("ev:y22", date(2023, 3, 20), year=2022), ev("ev:y24", date(2025, 3, 20), year=2024)])
    base.load_relations([rel("rel:b22", "ev:y22", date(2022, 12, 31), date(2023, 3, 20)),
                         rel("rel:b24", "ev:y24", date(2024, 12, 31), date(2025, 3, 20))])
    base.compute_valid_to()
    assert vt_map(neo4j_driver)["rel:b22"] == date(2025, 3, 20)


def test_other_filer_endpoint_or_type_does_not_close(base, neo4j_driver):
    base.load_evidence([ev("ev:old", date(2023, 3, 20), year=2022),
                        ev("ev:otherfiler", date(2026, 3, 18), filer="99990002"),
                        ev("ev:otherapi", date(2026, 3, 18), api="hyslrSttus")])
    base.load_relations([rel("rel:old", "ev:old", date(2022, 12, 31), date(2023, 3, 20)),
                         rel("rel:f", "ev:otherfiler", date(2025, 12, 31), date(2026, 3, 18), src="99990002", dst="99990003"),
                         rel("rel:a", "ev:otherapi", date(2025, 12, 31), date(2026, 3, 18))])
    base.compute_valid_to()
    assert vt_map(neo4j_driver)["rel:old"] is None


def test_older_report_loaded_later_still_recomputed(base, neo4j_driver):
    """최신 연도를 먼저 적재한 뒤 과거 연도를 추가해도(역순) 재계산으로 일치."""
    base.load_evidence([ev("ev:y25", date(2026, 3, 18))])
    base.load_relations([rel("rel:b25", "ev:y25", date(2025, 12, 31), date(2026, 3, 18))])
    base.compute_valid_to()
    base.load_evidence([ev("ev:y22", date(2023, 3, 20), year=2022)])
    base.load_relations([rel("rel:b22", "ev:y22", date(2022, 12, 31), date(2023, 3, 20))])
    s = base.compute_valid_to()
    assert vt_map(neo4j_driver) == {"rel:b25": None, "rel:b22": date(2026, 3, 18)} and s.closed == 1


def test_evidence_without_rcept_dt_is_ignored_not_crash(base, neo4j_driver):
    e = ev("ev:nodate", date(2026, 3, 18)).model_copy(update={"rcept_dt": None})
    base.load_evidence([ev("ev:y22", date(2023, 3, 20), year=2022), e])
    base.load_relations([rel("rel:b22", "ev:y22", date(2022, 12, 31), date(2023, 3, 20)),
                         rel("rel:b25", "ev:nodate", date(2025, 12, 31), date(2026, 3, 18))])
    base.compute_valid_to()
    assert vt_map(neo4j_driver) == {"rel:b22": None, "rel:b25": None}


def test_dart_doc_relation_valid_to_recomputed(loaded, neo4j_driver):
    before = vt_map(neo4j_driver)
    expected = {
        "rel:0508202260000001": date(2026, 3, 25),
        "rel:0508202560000001": None,
        "rel:0511202560000001": None,
        "rel:0207202560000001": None,
    }
    assert {row["id"] for row in q(neo4j_driver, "MATCH ()-[r:GUARANTEES]->() RETURN r.relation_id AS id")} == set(expected)
    q(neo4j_driver, "MATCH ()-[r:GUARANTEES]->() SET r.valid_to = date('2030-01-01')")
    s = loaded.compute_valid_to()
    assert (s.closed, s.opened) == (1, 3)
    after = vt_map(neo4j_driver)
    assert {key: after[key] for key in expected} == expected
    assert {k: v for k, v in after.items() if k not in expected} == {k: v for k, v in before.items() if k not in expected}


def test_non_structured_relation_valid_to_untouched(loaded, neo4j_driver):
    before = vt_map(neo4j_driver)
    ids = ["rel:01c1202540000001", "rel:01c1202640000001", "rel:02c1202540000001",
           "rel:02c1202640000001", "rel:ac11202640000001"]
    q(neo4j_driver, "MATCH ()-[r]->() WHERE r.relation_id IN $ids SET r.valid_to = date('2030-01-01')", ids=ids)
    stats = loaded.compute_valid_to()
    assert (stats.closed, stats.opened) == (0, 0)
    after = vt_map(neo4j_driver)
    assert {key: after[key] for key in ids} == dict.fromkeys(ids, date(2030, 1, 1))
    assert {k: v for k, v in after.items() if k not in ids} == {k: v for k, v in before.items() if k not in ids}


def test_props_valid_to_corrected_by_recompute(base, neo4j_driver):
    """props 에 valid_to 가 들어와도 STRUCTURED_API 는 재계산이 바로잡는다."""
    base.load_evidence([ev("ev:y25", date(2026, 3, 18))])
    r = rel("rel:keep", "ev:y25", date(2025, 12, 31), date(2026, 3, 18), props={"valid_to": "2030-01-01"})
    base.load_relations([r])
    base.compute_valid_to()
    assert vt_map(neo4j_driver)["rel:keep"] is None


def test_props_cannot_overwrite_relation_id(base, neo4j_driver):
    base.load_evidence([ev("ev:y25", date(2026, 3, 18))])
    r2 = rel("rel:keep2", "ev:y25", date(2025, 12, 31), date(2026, 3, 18), dst="99990003", props={"relation_id": "rel:evil"})
    base.load_relations([r2])
    ids = {x["id"] for x in q(neo4j_driver, "MATCH ()-[r:HOLDS_SHARES]->() RETURN r.relation_id AS id")}
    assert ids == {"rel:keep2"}


# ---------------------------------------------------------------- 거부·경계값
def test_boundary_values_and_rejects(base, neo4j_driver):
    base.load_evidence([ev("ev:y25", date(2026, 3, 18))])

    def r(i, **props):
        return rel(f"rel:{i}", "ev:y25", date(2025, 12, 31), date(2026, 3, 18), dst="99990003", props=props)
    ok = [r("r0", share_ratio=0), r("r100", share_ratio=100), r("rneg_cnt", shares=-5), r("rstr", shares="1,234")]
    bad = [r("rm", share_ratio=-0.01), r("r101", share_ratio=100.01), r("rnan", share_ratio=float("nan")),
           r("rinf", share_ratio=float("inf")), r("rfloat", shares=1.5)]
    st = base.load_relations(ok + bad)
    assert st.inserted == 4 and st.rejected == 5
    assert st.reject_reasons == {"invalid_share_ratio": 4, "invalid_props": 1}
    vals = {x["id"]: x["c"] for x in q(neo4j_driver, "MATCH ()-[r]->() RETURN r.relation_id AS id, r.share_count AS c")}
    assert vals["rel:rstr"] == 1234 and vals["rel:rneg_cnt"] == -5


def test_empty_batch_and_unknown_inputs(base):
    for fn in (base.load_entities, base.load_evidence, base.load_relations, base.load_events, base.load_financials):
        st = fn([])
        assert (st.inserted, st.updated, st.rejected) == (0, 0, 0)
    bad_e = [Entity.model_construct(entity_id="", kind="ORG", name_ko="x"),
             Entity.model_construct(entity_id="E1", kind="ALIEN", name_ko="x"),
             Entity.model_construct(entity_id="E2", kind="ORG", name_ko="  ")]
    st = base.load_entities(bad_e)
    assert st.rejected == 3 and st.reject_reasons == {"empty_entity_id": 1, "unknown_kind": 1, "empty_name": 1}
    r = Relation.model_construct(relation_id="rel:t", rel_type="OWNS", src_id="a", dst_id="b", props={},
                                 basis_date=date(2025, 1, 1), disclosed_at=date(2025, 1, 1), method="LLM",
                                 confidence=1.0, evidence_ids=["ev:1"])
    assert base.load_relations([r]).reject_reasons == {"unknown_rel_type": 1}
    e = Relation.model_construct(relation_id="", rel_type="HOLDS_SHARES", src_id="a", dst_id="b", props={},
                                 basis_date=date(2025, 1, 1), disclosed_at=date(2025, 1, 1), method="LLM",
                                 confidence=1.0, evidence_ids=["ev:1"])
    assert base.load_relations([e]).reject_reasons == {"empty_relation_id": 1}


def test_rejects_do_not_partially_write(base, neo4j_driver):
    base.load_evidence([ev("ev:y25", date(2026, 3, 18))])
    bad = rel("rel:bad", "ev:y25", date(2025, 12, 31), date(2026, 3, 18), dst="NOPE")
    base.load_relations([bad])
    assert q(neo4j_driver, "MATCH ()-[r]->() RETURN count(r) AS n")[0]["n"] == 0
    assert q(neo4j_driver, "MATCH (n:Entity {entity_id:'NOPE'}) RETURN n") == []   # 끝점 자동 생성 금지


def test_kind_change_swaps_labels(base, neo4j_driver):
    base.load_entities([Entity(entity_id="K1", kind="ORG", name_ko="가", market="KOSPI")])
    assert set(q(neo4j_driver, "MATCH (n {entity_id:'K1'}) RETURN labels(n) AS l")[0]["l"]) == {"Entity", "Organization", "Listed"}
    base.load_entities([Entity(entity_id="K1", kind="PERSON", name_ko="가", market="KOSPI")])
    assert set(q(neo4j_driver, "MATCH (n {entity_id:'K1'}) RETURN labels(n) AS l")[0]["l"]) == {"Entity", "Person"}


def test_idempotent_ensure_schema_after_data(loaded, neo4j_driver):
    before = q(neo4j_driver, "SHOW INDEXES YIELD name RETURN name ORDER BY name")
    loaded.ensure_schema()
    loaded.ensure_schema(include_m2=True)
    after = {r["name"] for r in q(neo4j_driver, "SHOW INDEXES YIELD name RETURN name")}
    assert {r["name"] for r in before} == after


def test_coverage_empty_db_and_serializable(base):
    import json
    cov = base.coverage()
    json.dumps(cov)
    assert cov["relations"]["total"] == 0 and cov["entities"]["total"] == 18


# ---------------------------------------------------------------- 비밀값
def test_wrong_password_error_does_not_leak(neo4j_empty_db, neo4j_settings, caplog):
    secret = "Zq9-never-print-me-8xK"
    st = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user, neo4j_password=secret)
    caplog.set_level(logging.DEBUG)
    ld = GraphLoader(st)
    try:
        with pytest.raises(Exception) as ei:
            ld.ensure_schema()
        text = str(ei.value) + repr(ei.value) + "".join(traceback.format_exception(ei.value))
        assert secret not in text and secret not in caplog.text
        assert secret not in repr(st) and secret not in str(st)
    finally:
        ld.close()


def test_loadstats_and_logs_have_no_secret(loaded, mini, caplog):
    caplog.set_level(logging.DEBUG)
    st = loaded.load_relations(mini["relations"])
    dump = repr(st.model_dump())
    assert "kgraph-test-pw" not in dump and "kgraph-test-pw" not in caplog.text
    assert "kgraph-test-pw" not in repr(loaded.coverage())


# ---------------------------------------------------------------- 7687 오접속 방지(conftest 가드)
@pytest.mark.parametrize("uri", [
    "bolt://localhost:7687", "neo4j://localhost", "bolt://127.0.0.1:7687", "neo4j+s://localhost:7687",
    "bolt://[::1]:7687",
])
def test_conftest_guard_blocks_data_instance_port(uri):
    probe = ROOT / "tests" / "store" / "test_guard_probe_qa.py"
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "NEO4J_TEST_URI": uri, "KGRAPH_NEO4J_LOCK_TIMEOUT": "1", "KGRAPH_REQUIRE_NEO4J": "1"}
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(probe)],
                       cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    out = p.stdout + p.stderr
    assert p.returncode != 0 and ("7687" in out and "실데이터" in out), out[-1500:]
    assert "passed" not in out


def test_conftest_guard_blocks_same_as_app_uri():
    probe = ROOT / "tests" / "store" / "test_guard_probe_qa.py"
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "NEO4J_TEST_URI": "bolt://localhost:7688", "NEO4J_URI": "bolt://localhost:7688",
           "KGRAPH_NEO4J_LOCK_TIMEOUT": "1", "KGRAPH_REQUIRE_NEO4J": "1"}
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(probe)],
                       cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    assert p.returncode != 0 and "앱용 NEO4J_URI" in (p.stdout + p.stderr)


# ---------------------------------------------------------------- 성능 (KGRAPH_QA_PERF=1 에서만)
@pytest.mark.skipif(os.environ.get("KGRAPH_QA_PERF") != "1", reason="성능 측정은 KGRAPH_QA_PERF=1 에서만")
@pytest.mark.parametrize("n_rel", [10_000, 20_000])
def test_perf_synthetic(loader, neo4j_driver, n_rel, capsys):
    n_ent = 3000
    loader.ensure_schema()
    ents = [Entity(entity_id=f"S{i:05d}", kind="ORG", name_ko=f"합성기업{i}", market="KOSPI" if i % 3 else "UNLISTED",
                   induty_code="26429") for i in range(n_ent)]
    evs = [ev(f"ev:s{y}-{i:05d}", date(2023 + (y - 2022), 3, 20), filer=f"S{i:05d}", year=y)
           for y in (2022, 2025) for i in range(n_ent)]
    rels = []
    for k in range(n_rel):
        y = 2022 if k % 2 == 0 else 2025
        src = k % n_ent
        dst = (k * 7 + 1) % n_ent
        rels.append(rel(f"rel:s{k:06d}", f"ev:s{y}-{src:05d}", date(y, 12, 31), date(2023 + (y - 2022), 3, 20),
                        src=f"S{src:05d}", dst=f"S{dst:05d}", props={"share_ratio": 5.0, "shares": 1000 + k}))
    t = {}
    t0 = time.perf_counter(); s1 = loader.load_entities(ents); t["entities"] = time.perf_counter() - t0
    t0 = time.perf_counter(); loader.load_evidence(evs); t["evidence"] = time.perf_counter() - t0
    t0 = time.perf_counter(); s3 = loader.load_relations(rels); t["relations"] = time.perf_counter() - t0
    t0 = time.perf_counter(); vs = loader.compute_valid_to(); t["valid_to"] = time.perf_counter() - t0
    t0 = time.perf_counter(); s4 = loader.load_relations(rels); t["relations_reload"] = time.perf_counter() - t0
    t0 = time.perf_counter(); loader.coverage(); t["coverage"] = time.perf_counter() - t0
    def walk(p, ops):
        ops.append((p["operatorType"].split("@")[0], p["dbHits"]))
        for c in p.get("children", []):
            walk(c, ops)
    plans = {}
    for name, query in {
        "in_lookup": "PROFILE MATCH ()-[r:HOLDS_SHARES]->() WHERE r.relation_id IN ['rel:s000010','rel:s000012'] RETURN r.relation_id",
        "merge": "PROFILE UNWIND [{rid:'rel:s000010', s:'S00010', t:'S00071'}] AS row "
                 "MATCH (s:Entity {entity_id: row.s}), (t:Entity {entity_id: row.t}) "
                 "MERGE (s)-[r:HOLDS_SHARES {relation_id: row.rid}]->(t) SET r.confidence = 1.0",
    }.items():
        with neo4j_driver.session() as sess:
            summ = sess.run(query).consume()
        ops = []
        walk(summ.profile, ops)
        plans[name] = ops
    plan = plans
    with capsys.disabled():
        print(f"\n[PERF n_rel={n_rel}] " + " ".join(f"{k}={v:.1f}s" for k, v in t.items()) +
              f" | inserted={s3.inserted} reload_updated={s4.updated} rejected={s3.rejected} closed={vs.closed}"
              f" | plans={plans}")
    assert s3.inserted == n_rel and s3.rejected == 0 and s4.inserted == 0 and s4.updated == n_rel
    assert s1.inserted == n_ent and plan is not None
    dup = q(neo4j_driver, "MATCH ()-[r]->() WITH r.relation_id AS id, count(*) AS c WHERE c > 1 RETURN count(*) AS n")
    assert dup[0]["n"] == 0


# ---- T-09a 재검증 (2026-12-02) ----
def test_t09a_ddl_twice_counts_match_mapping_v011(base, neo4j_driver):
    base.ensure_schema()
    base.ensure_schema()
    cons = q(neo4j_driver, "SHOW CONSTRAINTS YIELD name RETURN name")
    idx = q(neo4j_driver, "SHOW INDEXES YIELD name, type WHERE type <> 'LOOKUP' RETURN name")
    assert len(cons) == 9
    assert len(idx) == 16
    assert all(i["name"] != "holds_shares_relation_id" for i in idx)  # v0.1.0 일반 인덱스 제거
    assert {"holds_shares_relation_id_unique"} <= {c["name"] for c in cons}


@pytest.mark.parametrize("key", ["relation_id", "valid_to", "evidence_id"])
def test_t09a_reserved_props_do_not_override(base, neo4j_driver, key):
    r = rel("rr1", "ev:1", date(2025, 3, 31), date(2025, 4, 1), props={key: "HACK"})
    base.load_evidence([ev("ev:1", date(2025, 4, 1))])
    base.load_relations([r])
    rows = q(neo4j_driver, "MATCH ()-[x]->() WHERE x.relation_id IS NOT NULL RETURN x.relation_id AS id")
    assert [x["id"] for x in rows] == ["rr1"]
