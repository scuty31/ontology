"""T-25 QA: F-22 API cross-checks."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kgraph.api.main import app, create_app
from kgraph.common.config import Settings
from kgraph.common.models import Entity, Evidence, ExposureItem, Path as PathModel, PathEdge
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader

P = "/api/v1"
ROOT = Path(__file__).resolve().parents[2]


def test_openapi_component_schemas_equal_models():
    schemas = app.openapi()["components"]["schemas"]
    for model in (Entity, Evidence, ExposureItem, PathModel, PathEdge):
        got = schemas[model.__name__]
        want = model.model_json_schema(ref_template="#/components/schemas/{model}")
        assert set(got["properties"]) == set(want["properties"]), model.__name__
        assert set(got.get("required", [])) == set(want.get("required", [])), model.__name__


def test_openapi_documents_404_and_params():
    paths = app.openapi()["paths"]
    for p in ("/entities/{id}", "/entities/{id}/relations", "/paths", "/entities/{id}/exposure", "/evidence/{id}"):
        assert "404" in paths[P + p]["get"]["responses"], p
    names = {x["name"] for x in paths[P + "/paths"]["get"]["parameters"]}
    assert names == {"src", "dst", "max_hops", "rel_types", "as_of", "limit", "offset"}
    names = {x["name"] for x in paths[P + "/entities/{id}/exposure"]["get"]["parameters"]}
    assert names == {"id", "max_hops", "rel_types", "as_of", "listed_only", "sides", "min_share_ratio", "limit", "offset"}
    names = {x["name"] for x in paths[P + "/entities/{id}/relations"]["get"]["parameters"]}
    assert names == {"id", "rel_types", "direction", "as_of", "min_confidence"}
    names = {x["name"] for x in paths[P + "/entities"]["get"]["parameters"]}
    assert names == {"q", "limit", "listed_only"}


def test_per_request_pathfinder_in_source():
    src = (ROOT / "src/kgraph/api/main.py").read_text(encoding="utf-8")
    assert src.count("PathFinder(graph)") == 2 and "app.state.finder" not in src


def test_no_hardcoded_secret_in_api_source():
    src = (ROOT / "src/kgraph/api/main.py").read_text(encoding="utf-8").lower()
    for bad in ("password=", "api_key", "crtfc_key", "bolt://"):
        assert bad not in src.replace("neo4j_password", "")


@pytest.mark.neo4j
def test_api_qa_full(neo4j_empty_db, neo4j_settings):
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    with GraphLoader(settings) as loader:
        run_all(loader, ROOT / "tests/fixtures/mini_graph", hub_file=None)
    secrets = [neo4j_settings.password, "crtfc_key", "DART_API_KEY", "ANTHROPIC_API_KEY", "bolt://"]
    bodies = []
    with TestClient(create_app(settings), raise_server_exceptions=False) as c:
        def get(path, **params):
            r = c.get(P + path, params=params or None)
            bodies.append(r.text)
            return r

        # ---- 8 endpoints, normal
        assert get("/health").status_code == 200
        r = get("/entities", q="가온")
        assert r.status_code == 200 and all(Entity.model_validate(x) for x in r.json()) and r.json()
        assert get("/entities", q="가온", limit=1).json().__len__() == 1
        assert get("/entities", q="가온", limit=100).status_code == 200
        assert get("/entities", q="가온", limit=101).status_code == 422
        listed = get("/entities", q="가온", listed_only="true").json()
        assert all(e["market"] in {"KOSPI", "KOSDAQ", "KONEX"} for e in listed)
        assert get("/entities", q="zzzz-no-match").json() == []
        Entity.model_validate(get("/entities/99990002").json())
        rels = get("/entities/99990001/relations")
        assert rels.status_code == 200
        [PathEdge.model_validate(x) for x in rels.json()]
        Evidence.model_validate(get("/evidence/ev:f012025100000000").json())
        cov = get("/meta/coverage")
        assert cov.status_code == 200 and isinstance(cov.json(), dict) and cov.json()

        # ---- ISO dates in output
        e0 = get("/entities/99990001/relations", direction="OUT").json()[0]
        for k in ("basis_date", "disclosed_at"):
            assert len(e0["props"][k]) == 10 and e0["props"][k][4] == "-"

        # ---- as_of forwarded: past date hides later snapshot, today shows it
        old = get("/entities/99990001/relations", direction="OUT", as_of="2023-12-27").json()
        new = get("/entities/99990001/relations", direction="OUT", as_of="2026-12-01").json()
        assert [e["relation_id"] for e in old] == ["rel:0102202210000001"]
        assert [e["relation_id"] for e in new] != [e["relation_id"] for e in old]
        assert get("/entities/99990001/relations", direction="OUT", as_of="1999-01-01").json() == []
        # paths / exposure as_of
        assert get("/paths", src="99990005", dst="99990001", as_of="1999-01-01", rel_types="HOLDS_SHARES").json() == []
        assert get("/entities/99990008/exposure", as_of="1999-01-01").json() == []
        assert get("/entities/99990008/exposure", as_of="2026-12-01").json() != []

        # ---- min_confidence boundaries
        assert get("/entities/99990001/relations", min_confidence=1).status_code == 200
        assert get("/entities/99990001/relations", min_confidence=1.01).status_code == 422
        assert get("/entities/99990001/relations", min_confidence=-0.1).status_code == 422

        # ---- 404 / 422 envelope
        for path in ("/entities/nope", "/entities/nope/relations", "/entities/nope/exposure",
                     "/evidence/nope", "/paths?src=nope&dst=99990001", "/paths?src=99990001&dst=nope"):
            r = c.get(P + path)
            bodies.append(r.text)
            assert r.status_code == 404 and r.json() == {"error": {"code": "NOT_FOUND", "message": "Resource not found"}}
        for path in ("/entities", "/entities?q=", "/entities?q=%20%20", "/entities?q=a&limit=abc",
                     "/entities/99990001/relations?direction=SIDEWAYS",
                     "/entities/99990001/relations?as_of=20231227",
                     "/entities/99990001/relations?as_of=2023-13-45",
                     "/entities/99990001/relations?as_of=2023-1-5",
                     "/entities/99990001/relations?as_of=2023-12-27T00:00:00",
                     "/paths?src=a&dst=b&max_hops=0", "/paths?src=a&dst=b&max_hops=7", "/paths?dst=b", "/paths?src=a",
                     "/paths?src=99990001&dst=99990002&rel_types=BOGUS",
                     "/entities/99990001/exposure?max_hops=7", "/entities/99990001/exposure?max_hops=0"):
            r = c.get(P + path)
            bodies.append(r.text)
            assert r.status_code == 422, path
            assert r.json()["error"]["code"] == "INVALID_ARG", path
        # boundary OK
        assert get("/paths", src="99990001", dst="99990002", max_hops=1).status_code == 200
        assert get("/paths", src="99990001", dst="99990002", max_hops=6).status_code == 200
        # unknown route / wrong method use the same envelope
        r = c.post(P + "/entities")
        assert r.status_code == 405 and "error" in r.json()
        r = c.get("/nope")
        assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"

        # ---- T-22 recommendation 1: default rel_types policy (None mixes types)
        paths = get("/paths", src="99990005", dst="99990001").json()
        types_default = {e["rel_type"] for p in paths for e in p["edges"]}
        paths_hs = get("/paths", src="99990005", dst="99990001", rel_types="HOLDS_SHARES").json()
        rec1_default_filtered = (types_default <= {"HOLDS_SHARES"})
        print("REC1 default rel_types types:", types_default, "hs-only paths:", len(paths_hs), "default:", len(paths))
        # ---- T-22 recommendation 2: truncated surfaced?
        expo = get("/entities/99990008/exposure")
        print("REC2 truncated keys in exposure response:", "truncated" in expo.text,
              "| header:", {k: v for k, v in expo.headers.items() if "trunc" in k.lower()})
        # ---- secrets
        blob = "\n".join(bodies)
        for s in secrets:
            if s:
                assert s not in blob, s
        for r in bodies:
            assert "Traceback" not in r

    # ---- 503 on unreachable graph: no secret/URI leak
    dead = Settings(_env_file=None, neo4j_uri="bolt://127.0.0.1:1", neo4j_user="neo4j",
                    neo4j_password="s3cr3t-pw-xyz")
    with TestClient(create_app(dead), raise_server_exceptions=False) as c2:
        r = c2.get(P + "/entities/1")
        assert r.status_code == 503 and r.json()["error"]["code"] == "UPSTREAM"
        h = c2.get(P + "/health")
        assert h.status_code == 503
        assert "s3cr3t-pw-xyz" not in r.text + h.text and "127.0.0.1" not in r.text + h.text
