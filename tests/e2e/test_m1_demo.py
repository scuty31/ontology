"""M1 demos against an already running real-data API on port 8010."""

import json
import os
from pathlib import Path
from urllib.parse import parse_qs, quote, urlencode, urlsplit
from urllib.request import urlopen

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("KGRAPH_E2E") != "1", reason="requires the real-data API on port 8010"
)

API = "http://127.0.0.1:8010/api/v1"
HISTORICAL_DATE = "2023-12-27"
TAEYOUNG = "태영건설"
# Listed endpoints of the verified direct path in eval/cq_golden/CQ-04_1.yaml.
PATH_SRC = "00351427"
PATH_DST = "00104856"
# Files loaded into 7687 by `python -m kgraph.store.load --all` (default input).
NORMALIZED = Path(__file__).resolve().parents[2] / "data" / "normalized"
LISTED_MARKETS = {"KOSPI", "KOSDAQ", "KONEX"}


def get(path, **params):
    query = f"?{urlencode(params)}" if params else ""
    with urlopen(f"{API}{path}{query}", timeout=60) as response:
        assert response.status == 200
        return json.load(response)


def assert_path(path, src, dst, max_hops):
    nodes = path["node_ids"]
    edges = path["edges"]
    assert nodes[0] == src
    assert nodes[-1] == dst
    assert 1 <= path["hops"] == len(edges) == len(nodes) - 1 <= max_hops
    for start, edge, end in zip(nodes, edges, nodes[1:]):
        assert {start, end} == {edge["src_id"], edge["dst_id"]}
        assert edge["relation_id"]
        assert edge["evidence_ids"] and all(edge["evidence_ids"])


def assert_exposure(items, src):
    assert items
    for item in items:
        entity = item["entity"]
        assert entity["name_ko"]
        assert entity["stock_code"]
        assert 1 <= item["hops"] <= 3
        assert item["paths"]
        for path in item["paths"]:
            assert_path(path, src, entity["entity_id"], 3)


@pytest.fixture(scope="module")
def search_results():
    return get("/entities", q=TAEYOUNG)


@pytest.fixture(scope="module")
def taeyoung_id(search_results):
    return next(item["entity_id"] for item in search_results if TAEYOUNG in item["name_ko"])


@pytest.fixture(scope="module")
def historical_exposure(taeyoung_id):
    return get(f"/entities/{quote(taeyoung_id, safe='')}/exposure", max_hops=3, as_of=HISTORICAL_DATE)


def expected_coverage():
    """Expected coverage computed from the loaded normalized files (C-5: no fixed counts)."""
    master = NORMALIZED / "entities" / "dart_master.jsonl"
    relation_files = sorted((NORMALIZED / "relations").glob("ownership_*.jsonl"))
    if not master.is_file() or not relation_files:
        pytest.skip(f"normalized files missing: {master} or {NORMALIZED / 'relations'}/ownership_*.jsonl")
    with master.open(encoding="utf-8") as f:
        listed = sum(1 for line in f if line.strip() and json.loads(line).get("market") in LISTED_MARKETS)
    relations = 0
    years = set()
    for path in relation_files:
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    relations += 1
                    years.add(json.loads(line)["basis_date"][:4])
    return listed, relations, years


def test_demo_1_coverage():
    listed, relations, years = expected_coverage()
    coverage = get("/meta/coverage")
    assert coverage["entities"]["listed"] == listed
    assert coverage["relations"]["by_type"]["HOLDS_SHARES"] == relations
    assert years <= coverage["relations"]["by_year"].keys()


def test_demo_2_search(search_results, taeyoung_id):
    assert search_results
    assert taeyoung_id


def test_demo_3_historical_exposure(taeyoung_id, historical_exposure):
    assert_exposure(historical_exposure, taeyoung_id)


def test_demo_4_evidence(historical_exposure):
    evidence_id = historical_exposure[0]["paths"][0]["edges"][0]["evidence_ids"][0]
    evidence = get(f"/evidence/{quote(evidence_id, safe='')}")
    assert evidence["evidence_id"] == evidence_id
    assert evidence["rcept_no"]
    assert evidence["report_name"]
    url = urlsplit(evidence["url"])
    assert (url.scheme, url.netloc, url.path) == ("https", "dart.fss.or.kr", "/dsaf001/main.do")
    assert parse_qs(url.query)["rcpNo"] == [evidence["rcept_no"]]


def test_demo_5_latest_exposure(taeyoung_id):
    items = get(f"/entities/{quote(taeyoung_id, safe='')}/exposure", max_hops=3)
    assert_exposure(items, taeyoung_id)


def test_demo_6_paths():
    paths = get("/paths", src=PATH_SRC, dst=PATH_DST, max_hops=4)
    assert paths
    for path in paths:
        assert_path(path, PATH_SRC, PATH_DST, 4)
