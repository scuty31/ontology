from unittest.mock import Mock

import pytest
from fastapi import Response

from kgraph.api.main import create_app, set_path_headers


@pytest.mark.parametrize("path,limit", [("/paths", 10), ("/entities/{id}/exposure", 100),
                                        ("/entities/{id}/relations", None)])
def test_documented_limits_and_dates(path, limit):
    operation = create_app().openapi()["paths"]["/api/v1" + path]["get"]
    desc = next(p["description"] for p in operation["parameters"] if p["name"] == "as_of")
    assert all(word in desc for word in ("2021-05-10", "FY2021~FY2025", "2021-05~2026-05", "valid_to"))
    assert not any(word in desc for word in ("2022-04-26", "FY2022", "미적재"))
    assert "2023-" + "03" not in desc
    if limit:
        headers = operation["responses"]["200"]["headers"]
        assert headers["X-KGraph-Result-Limit"]["schema"]["type"] == "integer"
        assert headers["X-KGraph-Result-Limited"]["schema"]["type"] == "boolean"
        assert "20,000" in headers["X-KGraph-Truncated"]["description"]
        assert all(word in operation["description"] for word in
                   (str(limit), "X-KGraph-Result-Limited", "X-KGraph-Truncated", "모두 false"))


@pytest.mark.parametrize("info,expected", [({}, "false"), ({"result_limited": True}, "true")])
def test_header_mapping(info, expected):
    response = Response()
    set_path_headers(response, Mock(last_query_info=info), 10)
    assert response.headers["X-KGraph-Result-Limited"] == expected
    assert response.headers["X-KGraph-Result-Limit"] == "10"


def test_same_entity_and_missing_entity(open_client):
    app = create_app()
    app.state.graph = Mock()
    client = open_client(app)
    params = {"src": "same", "dst": "same"}
    result = client.get("/api/v1/paths", params=params)
    assert result.status_code == 200 and result.json() == []
    assert result.headers["X-KGraph-Result-Limited"] == "false"
    app.state.graph.get_entity.return_value = None
    error = client.get("/api/v1/paths", params=params)
    assert error.status_code == 404
    assert "X-KGraph-Result-Limit" not in error.headers
    assert "X-KGraph-Result-Limited" not in error.headers
