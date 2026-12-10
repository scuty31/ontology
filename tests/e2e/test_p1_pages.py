import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen

import pytest

pytestmark = pytest.mark.skipif(os.getenv("KGRAPH_E2E") != "1", reason="requires the real-data API on port 8010")


def get(path, **params):
    with urlopen("http://127.0.0.1:8010/api/v1/" + path + "?" + urlencode(params), timeout=60) as response:
        return json.load(response), response.headers


def test_exposure_pages_and_share_filter():
    path = "entities/00153861/exposure"
    query = {"max_hops": 3, "as_of": "2023-12-27"}
    full, headers = get(path, **query, limit=500)
    total = int(headers["X-KGraph-Result-Total"])
    ids = []
    for offset in range(0, total, 100):
        page, headers = get(path, **query, limit=100, offset=offset)
        assert int(headers["X-KGraph-Result-Total"]) == total
        assert headers["X-KGraph-Result-Limited"] == str(total > offset + 100).lower()
        ids.extend(item["entity"]["entity_id"] for item in page)
    assert ids == [item["entity"]["entity_id"] for item in full]
    assert len(ids) == len(set(ids))
    assert get(path, **query, limit=100, offset=total)[0] == []
    filtered, headers = get(path, **query, min_share_ratio=5, limit=500)
    assert int(headers["X-KGraph-Result-Total"]) <= total
    assert filtered
    for item in filtered:
        for route in item["paths"]:
            for edge in route["edges"]:
                if edge["rel_type"] == "HOLDS_SHARES":
                    ratio = edge["props"].get("share_ratio")
                    assert isinstance(ratio, (int, float)) and ratio >= 5


def test_path_pages_match_default_prefix():
    query = {"src": "00351427", "dst": "00104856", "max_hops": 4}
    full, headers = get("paths", **query)
    ids = []
    for offset in (0, 1):
        page, page_headers = get("paths", **query, limit=1, offset=offset)
        assert page_headers["X-KGraph-Result-Total"] == headers["X-KGraph-Result-Total"]
        ids.extend(route["path_id"] for route in page)
    assert ids == [route["path_id"] for route in full[:2]]
