from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kgraph.api.main import app, create_app
from kgraph.common.config import Settings
from kgraph.store.load import run_all
from kgraph.store.loader import GraphLoader

PREFIX = "/api/v1"


def test_openapi_matches_models():
    paths = app.openapi()["paths"]
    models = {
        "/entities": ("Entity", True), "/entities/{id}": ("Entity", False),
        "/entities/{id}/relations": ("PathEdge", True), "/paths": ("Path", True),
        "/entities/{id}/exposure": ("ExposureItem", True), "/evidence/{id}": ("Evidence", False),
        "/health": ("Health", False),
    }
    assert set(paths) == {PREFIX + path for path in models} | {PREFIX + "/meta/coverage"}
    for path, (model, array) in models.items():
        response = paths[PREFIX + path]["get"]["responses"]
        schema = response["200"]["content"]["application/json"]["schema"]
        assert (schema["items"] if array else schema)["$ref"] == f"#/components/schemas/{model}"
        assert response["422"]["content"]["application/json"]["schema"]["$ref"].endswith("/ErrorBody")


@pytest.mark.neo4j
def test_fixture_api(neo4j_empty_db, neo4j_settings):
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    root = Path(__file__).resolve().parents[2]
    with GraphLoader(settings) as loader:
        run_all(loader, root / "tests/fixtures/mini_graph", hub_file=None)
    with TestClient(create_app(settings)) as client:
        def get(path, **params):
            return client.get(PREFIX + path, params=params or None)

        assert get("/health").json() == {"status": "ok", "graph": "ok"}
        assert get("/entities", q="가온전자").json()[0]["entity_id"] == "99990002"
        assert get("/entities/99990002").json()["name_ko"] == "가온전자"
        relations = get("/entities/99990001/relations", direction="OUT", as_of="2023-12-27")
        assert [e["relation_id"] for e in relations.json()] == ["rel:0102202210000001"]
        assert relations.json()[0]["props"]["basis_date"] == "2022-12-31"
        paths = get("/paths", src="99990005", dst="99990001", as_of="2026-12-01", rel_types="HOLDS_SHARES")
        assert paths.json()[0]["hops"] == 4
        assert get("/entities/99990008/exposure", as_of="2026-12-01").json()[0]["paths"]
        assert get("/evidence/ev:f012025100000000").json()["rcept_no"] == "20260318990101"
        assert get("/meta/coverage").status_code == 200

        for path in ("/entities/missing", "/entities/missing/relations", "/entities/missing/exposure",
                     "/evidence/missing", "/paths?src=missing&dst=99990001"):
            response = get(path)
            assert response.status_code == 404
            assert response.json()["error"]["code"] == "NOT_FOUND"
        for path in ("/entities", "/entities?q=abc&limit=0",
                     "/entities/99990002/relations?as_of=invalid", "/entities/99990002/relations?as_of=0", "/paths?src=a&dst=b&max_hops=7",
                     "/entities/99990002/exposure?rel_types=invalid"):
            response = get(path)
            assert response.status_code == 422
            assert response.json()["error"]["code"] == "INVALID_ARG"
