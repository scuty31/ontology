import json
import os
from urllib.request import urlopen

import pytest


@pytest.mark.skipif(os.getenv("KGRAPH_E2E") != "1", reason="requires the real-data API on port 8010")
@pytest.mark.parametrize("query,limit", [
    ("entities/00153861/exposure?max_hops=3&as_of=2023-12-27", 100),
    ("entities/00153861/exposure?max_hops=3", 100),
    ("paths?src=00351427&dst=00104856&max_hops=4", 10),
])
def test_result_limit(query, limit):
    with urlopen("http://127.0.0.1:8010/api/v1/" + query, timeout=60) as response:
        size = len(json.load(response))
        limited = response.headers["X-KGraph-Result-Limited"]
        assert limited in {"true", "false"}
        assert response.headers["X-KGraph-Result-Limit"] == str(limit)
        assert response.headers["X-KGraph-Truncated"] in {"true", "false"}
        assert int(response.headers["X-KGraph-Rows"]) >= 0
        assert size <= limit
        assert limited == "false" or size == limit
