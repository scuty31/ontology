"""M2 structured reload (T-81a) against the real-data graph: API on port 8010 + 7687 READ session.

Expected values are computed from the normalized files loaded by T-81a (no numeric literals):
FTC groups/affiliations (`data/normalized/ftc/`) and key accounts (`data/normalized/financials/`).
A test skips only when its input file is missing. The module needs `KGRAPH_E2E=1` like the other e2e files.

LLM relation types are pinned to zero here (D-367 (2) Q-2: M2 closes on structured data).
T-81b updates these assertions when LLM relations are loaded.
"""

import json
import os
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import urlopen

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("KGRAPH_E2E") != "1", reason="requires the real-data API on port 8010"
)

API = "http://127.0.0.1:8010/api/v1"
ROOT = Path(__file__).resolve().parents[2]
NORMALIZED = ROOT / "data" / "normalized"
FTC = NORMALIZED / "ftc"
FTC_ENTITIES = FTC / "entities" / "ftc.jsonl"
FTC_MANIFEST = FTC / "manifests" / "ftc.jsonl"
FINANCIALS = NORMALIZED / "financials"
UNIVERSE = NORMALIZED / "universe" / "m2_universe.json"
LLM_TYPES = ("GUARANTEES", "SUPPLIES_TO", "CREDIT_ENHANCEMENT")
SAMSUNG_GROUP = "GRP:K1000032"
SAMSUNG_ELEC = "00126380"
DOOSAN_BOBCAT = "01032486"  # D-320 (3): FY2025 key accounts not available


def get(path, **params):
    query = f"?{urlencode(params)}" if params else ""
    with urlopen(f"{API}{path}{query}", timeout=60) as response:
        assert response.status == 200
        return json.load(response)


def read_jsonl(paths):
    rows = []
    for p in paths:
        with p.open(encoding="utf-8") as f:
            rows.extend(json.loads(line) for line in f if line.strip())
    return rows


def need(*paths):
    missing = [str(p.relative_to(ROOT)) for p in paths if not p.exists()]
    if missing:
        pytest.skip("input file missing: " + ", ".join(missing))


def ftc_relation_files():
    files = sorted((FTC / "relations").glob("*.jsonl"))
    if not files:
        pytest.skip("input file missing: data/normalized/ftc/relations/*.jsonl")
    return files


def financial_files():
    files = sorted(FINANCIALS.glob("*.jsonl"))
    if not files:
        pytest.skip("input file missing: data/normalized/financials/*.jsonl")
    return files


class _ReadDriver:
    def __init__(self, driver):
        self.driver = driver

    def session(self, **kwargs):
        from neo4j import READ_ACCESS  # noqa: PLC0415
        return self.driver.session(default_access_mode=READ_ACCESS, **kwargs)


@pytest.fixture(scope="module")
def graph():
    """GraphService on 7687 through `kgraph.common.config` settings (READ sessions only).

    The project conftest removes NEO4J_* variables and disables `.env` for every test, so the settings
    are built from the project `.env` file explicitly; the URI must point at port 7687.
    """
    from neo4j import GraphDatabase  # noqa: PLC0415
    from kgraph.common.config import Settings  # noqa: PLC0415
    from kgraph.query.service import GraphService  # noqa: PLC0415

    settings = Settings(_env_file=str(ROOT / ".env"))  # type: ignore[call-arg]
    settings.require("neo4j_uri", "neo4j_user", "neo4j_password")
    assert str(settings.neo4j_uri).rstrip("/").endswith(":7687"), "e2e reads the real-data instance only"
    driver = GraphDatabase.driver(settings.neo4j_uri,
                                  auth=(settings.neo4j_user, settings.neo4j_password.get_secret_value()))
    service = GraphService(settings, driver=_ReadDriver(driver))
    try:
        yield service
    finally:
        driver.close()


@pytest.fixture(scope="module")
def coverage():
    return get("/meta/coverage")


# ① counts loaded by T-81a
def test_coverage_member_of_group_matches_ftc_relations(coverage):
    relations = read_jsonl(ftc_relation_files())
    assert {r["rel_type"] for r in relations} == {"MEMBER_OF_GROUP"}
    assert coverage["relations"]["by_type"].get("MEMBER_OF_GROUP") == len(relations)


def test_coverage_group_entities_match_ftc_file(coverage):
    need(FTC_ENTITIES)
    groups = sum(1 for e in read_jsonl([FTC_ENTITIES]) if e["kind"] == "GROUP")
    assert groups > 0
    assert coverage["entities"]["by_kind"].get("GROUP") == groups


def test_coverage_financial_facts_match_files(coverage):
    facts = read_jsonl(financial_files())
    assert coverage["financial_facts"] == len(facts)


# ② LLM relation types pinned to zero (D-367 (2) Q-2; T-81b updates this)
def test_no_llm_relations_yet(coverage):
    by_type = coverage["relations"]["by_type"]
    for rel_type in LLM_TYPES:
        assert by_type.get(rel_type, 0) == 0, rel_type
    assert not [k for k in coverage["relations"]["by_method"] if k.endswith("/LLM")]


# ③ compute_valid_to M2 rule: next designation month (manifest OK/EMPTY), per basis date
def expected_ftc_valid_to():
    need(FTC_MANIFEST)
    months = defaultdict(dict)
    for row in read_jsonl([FTC_MANIFEST]):
        m = months[row["endpoint"]]
        m[row["presentn_ym"]] = m.get(row["presentn_ym"], True) and row["status"] in {"OK", "EMPTY"}
    return months


def test_member_of_group_valid_to_is_next_designation_month(graph):
    relations = read_jsonl(ftc_relation_files())
    evidence = {e["evidence_id"]: e for e in read_jsonl(sorted((FTC / "evidence").glob("*.jsonl")))}
    months = expected_ftc_valid_to()
    expected = defaultdict(Counter)  # basis_date -> Counter(valid_to or None)
    for r in relations:
        basis = date.fromisoformat(r["basis_date"])
        endpoint_months = months.get(evidence[r["evidence_ids"][0]]["api_endpoint"], {})
        current = f"{basis.year:04d}{basis.month:02d}"
        following = min((m for m in endpoint_months if m > current), default=None)
        vt = None
        if following is not None and endpoint_months[following] is True:
            vt = date(int(following[:4]), int(following[4:]), 1).isoformat()
        expected[basis.isoformat()][vt] += 1
    rows = graph._run(
        "MATCH ()-[r:MEMBER_OF_GROUP]->() "
        "RETURN toString(r.basis_date) AS d, toString(r.valid_to) AS vt, count(*) AS n")
    actual = defaultdict(Counter)
    for row in rows:
        actual[row["d"]][row["vt"]] += row["n"]
    assert {d: dict(c) for d, c in actual.items()} == {d: dict(c) for d, c in expected.items()}
    # Both closed and open relations exist (latest designation month stays open).
    assert any(None in c for c in expected.values())
    assert any(k is not None for c in expected.values() for k in c)


# ④ business group through the API
def test_business_group_entity_matches_ftc_file():
    need(FTC_ENTITIES)
    row = next(e for e in read_jsonl([FTC_ENTITIES]) if e["entity_id"] == SAMSUNG_GROUP)
    body = get(f"/entities/{quote(SAMSUNG_GROUP, safe='')}")
    assert body["kind"] == "GROUP"
    assert body["group_category"] == row["group_category"]
    assert body["controlling_person_name"] == row["controlling_person_name"]
    assert body["name_ko"] == row["name_ko"]


def test_member_of_group_relation_for_samsung_electronics():
    relations = read_jsonl(ftc_relation_files())
    assert any(r["src_id"] == SAMSUNG_ELEC and r["dst_id"] == SAMSUNG_GROUP for r in relations)
    edges = get(f"/entities/{SAMSUNG_ELEC}/relations", rel_types="MEMBER_OF_GROUP")
    hits = [e for e in edges if e["rel_type"] == "MEMBER_OF_GROUP"
            and {e["src_id"], e["dst_id"]} == {SAMSUNG_ELEC, SAMSUNG_GROUP}]
    assert hits
    assert all(e["evidence_ids"] and all(e["evidence_ids"]) for e in hits)


# ⑤ "no data" vs. data (D-320 (3)); there is no financial REST endpoint, so the service function is used
def test_financials_missing_year_is_empty_not_zero(graph):
    facts = read_jsonl(financial_files())
    years = {f["fiscal_year"] for f in facts if f["entity_id"] == DOOSAN_BOBCAT}
    all_years = {f["fiscal_year"] for f in facts}
    missing_year, present_year = max(all_years), min(all_years)
    assert missing_year not in years and present_year in years  # precondition from the files
    assert graph.get_entity(DOOSAN_BOBCAT) is not None
    assert graph.get_financials(DOOSAN_BOBCAT, years=[missing_year]) == []
    present = graph.get_financials(DOOSAN_BOBCAT, years=[present_year])
    assert present
    assert {f.fiscal_year for f in present} == {present_year}


# ⑥ positive case: a universe company with the last three fiscal years (CQ-16 shape)
def test_financials_three_years_for_universe_company(graph):
    need(UNIVERSE)
    universe = {c["corp_code"] for c in json.loads(UNIVERSE.read_text(encoding="utf-8"))["companies"]}
    assert SAMSUNG_ELEC in universe
    facts = read_jsonl(financial_files())
    last3 = sorted({f["fiscal_year"] for f in facts})[-3:]
    expected = {y: {f["account"] for f in facts if f["entity_id"] == SAMSUNG_ELEC and f["fiscal_year"] == y}
                for y in last3}
    for year in last3:
        got = graph.get_financials(SAMSUNG_ELEC, years=[year])
        assert got, year
        assert {f.account for f in got} == expected[year]
        assert all(f.evidence_ids for f in got)
