"""T-24a QA: D-94 headers and D-98 rel_types docs."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kgraph.api.main import app, create_app
from kgraph.common.config import Settings
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader

P = "/api/v1"
ROOT = Path(__file__).resolve().parents[2]


def test_openapi_header_types_and_rel_types_docs():
    paths = app.openapi()["paths"]
    for route in ("/paths", "/entities/{id}/exposure"):
        op = paths[P + route]["get"]
        headers = op["responses"]["200"]["headers"]
        assert headers["X-KGraph-Truncated"]["schema"]["type"] == "boolean"
        assert headers["X-KGraph-Rows"]["schema"]["type"] == "integer"
        assert "20,000" in headers["X-KGraph-Truncated"]["description"]
        desc = next(p for p in op["parameters"] if p["name"] == "rel_types")["description"]
        assert "alt_relation_ids" in desc and "alt_evidence_ids" in desc and "미지정" in desc
        assert "404" in op["responses"]
    rel = next(p for p in paths[P + "/entities/{id}/relations"]["get"]["parameters"] if p["name"] == "rel_types")
    assert rel.get("description")
    # relations endpoint documents its own five headers, without the Cypher row count
    relation_headers = paths[P + "/entities/{id}/relations"]["get"]["responses"]["200"]["headers"]
    assert set(relation_headers) == {"X-KGraph-Result-Total", "X-KGraph-Result-Limit", "X-KGraph-Result-Limited",
                                     "X-KGraph-Truncated", "X-KGraph-Missing"}
    assert "X-KGraph-Rows" not in relation_headers


@pytest.mark.neo4j
def test_headers_paths_capped_errors_and_default_rel_types(neo4j_empty_db, neo4j_settings, monkeypatch):
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    with GraphLoader(settings) as loader:
        run_all(loader, ROOT / "tests/fixtures/mini_graph", hub_file=None)
    with TestClient(create_app(settings)) as c:
        def get(path, **params):
            return c.get(P + path, params=params or None)

        q = dict(src="99990005", dst="99990001", as_of="2026-12-01")
        base = get("/paths", **q)
        assert base.status_code == 200
        assert base.headers["X-KGraph-Truncated"] == "false"
        assert base.headers["X-KGraph-Rows"].isdigit()
        # default rel_types (None) must equal explicit all-types behavior of no filter: not smaller than HOLDS_SHARES-only
        only = get("/paths", rel_types="HOLDS_SHARES", **q)
        assert len(base.json()) >= len(only.json())
        # header values do not leak between requests (per-request finder)
        with monkeypatch.context() as m:
            m.setattr("kgraph.query.paths.MAX_PATH_ROWS", 1)
            capped = get("/paths", **q)
            assert capped.headers["X-KGraph-Truncated"] == "true"
            assert capped.headers["X-KGraph-Rows"] == "1"
            assert isinstance(capped.json(), list)
        again = get("/paths", **q)
        assert again.headers["X-KGraph-Truncated"] == "false"
        assert again.headers["X-KGraph-Rows"] == base.headers["X-KGraph-Rows"]
        # errors: 404/422 carry no path headers, body shape intact
        for r in (get("/paths", src="0000", dst="99990001"), get("/entities/0000/exposure")):
            assert r.status_code == 404
            assert "X-KGraph-Truncated" not in r.headers
        bad = get("/paths", max_hops="9", **q)
        assert bad.status_code == 422 and "X-KGraph-Truncated" not in bad.headers
        bad = get("/paths", rel_types="NOPE", **q)
        assert bad.status_code == 422
        # src == dst: header present, rows 0
        same = get("/paths", src="99990001", dst="99990001")
        assert same.status_code == 200
        assert same.headers["X-KGraph-Rows"] == "0" and same.headers["X-KGraph-Truncated"] == "false"
