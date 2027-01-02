from unittest.mock import Mock

import pytest

from kgraph.api import main


def test_exposure_pagination_headers_and_cors(monkeypatch, open_client):
    app = main.create_app()
    app.state.graph = Mock()
    finder = Mock(last_query_info={"result_candidates": 7, "result_limited": True})
    finder.exposure.return_value = []
    monkeypatch.setattr(main, "PathFinder", lambda graph: finder)
    client = open_client(app)
    url = "/api/v1/entities/company/exposure"
    origin = "http://localhost:5173"
    result = client.get(url, params={"sides": "UPSTREAM", "min_share_ratio": 5, "offset": 2, "limit": 3},
                        headers={"Origin": origin})
    assert result.status_code == 200
    assert result.headers["X-KGraph-Result-Total"] == "7"
    assert result.headers["X-KGraph-Result-Limit"] == "3"
    assert result.headers["Access-Control-Allow-Origin"] == origin
    assert set(result.headers["Access-Control-Expose-Headers"].split(", ")) == set(main.PATH_HEADERS) | {"X-KGraph-Missing"}
    assert finder.exposure.call_args.kwargs == {
        "limit": 3, "offset": 2, "sides": ["UPSTREAM"], "min_share_ratio": 5,
    }
    assert client.options(url, headers={"Origin": origin, "Access-Control-Request-Method": "GET"}).status_code == 200
    assert "Access-Control-Allow-Origin" not in client.get(url, headers={"Origin": "http://localhost:5174"}).headers


@pytest.mark.parametrize("params", [
    {"limit": 0}, {"limit": 501}, {"offset": -1}, {"offset": 20001},
    {"min_share_ratio": -1}, {"min_share_ratio": 101}, {"sides": "OUT"},
])
def test_invalid_exposure_parameters(params, open_client):
    response = open_client(main.create_app()).get("/api/v1/entities/company/exposure", params=params)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_ARG"
    assert "X-KGraph-Result-Total" not in response.headers

def test_openapi_describes_requested_limit_and_next_page():
    path = main.create_app().openapi()["paths"]["/api/v1/paths"]["get"]
    headers = path["responses"]["200"]["headers"]
    limit = headers["X-KGraph-Result-Limit"]["description"]
    assert "limit" in limit and "50" in limit and "500" in limit
    assert "offset + limit" in headers["X-KGraph-Result-Limited"]["description"]
    assert "경로는 10개, 노출 기업은 100개까지" not in limit
