"""T-55 QA: F-22 P-1 확장 OpenAPI·헤더·오류·CORS 보강(DB 불필요)."""
from unittest.mock import Mock

import pytest

from kgraph.api import main

URL = "/api/v1/entities/company/exposure"
PURL = "/api/v1/paths"


def _client(monkeypatch, open_client, info, ret=None):
    app = main.create_app()
    app.state.graph = Mock()
    finder = Mock(last_query_info=info)
    finder.exposure.return_value = ret or []
    finder.find_paths.return_value = ret or []
    monkeypatch.setattr(main, "PathFinder", lambda graph: finder)
    monkeypatch.setattr(main, "get_entity_or_404", lambda g, i: None)
    return open_client(app), finder


def test_openapi_headers_params_text(open_client):
    spec = open_client(main.create_app()).get("/openapi.json").json()
    for path in ("/api/v1/paths", "/api/v1/entities/{id}/exposure"):
        op = spec["paths"][path]["get"]
        h = op["responses"]["200"]["headers"]
        assert len(h) == 5
        total = h["X-KGraph-Result-Total"]
        assert total["schema"]["type"] == "integer" and "하한" in total["description"]
        d = op["description"]
        assert "X-KGraph-Result-Total" in d and "건수는 제공하지 않습니다. " not in d and "전체 건수는 제공하지 않습니다." not in d.replace("정확한 전체 건수는 제공하지 않습니다.", "")
        assert "모두 false" in d and "X-KGraph-Truncated" in d and "X-KGraph-Result-Limited" in d
        rel = next(p for p in op["parameters"] if p["name"] == "rel_types")
        assert "MEMBER_OF_GROUP을 뺀" in rel["description"]
    ex = spec["paths"]["/api/v1/entities/{id}/exposure"]["get"]["parameters"]
    msr = next(p for p in ex if p["name"] == "min_share_ratio")
    assert "웹 UI 기본 숨김" in msr["description"] and "'-'" in msr["description"]


def test_total_header_fallback_to_body_length(monkeypatch, open_client):
    c, _ = _client(monkeypatch, open_client, {"rows": 0, "truncated": False})
    r = c.get(URL)
    assert r.headers["X-KGraph-Result-Total"] == "0" and r.headers["X-KGraph-Result-Limit"] == "100"
    assert r.headers["X-KGraph-Result-Limited"] == "false"


def test_limit_header_equals_finder_limit(monkeypatch, open_client):
    c, f = _client(monkeypatch, open_client, {"result_candidates": 3, "result_limited": False, "rows": 1, "truncated": False})
    r = c.get(URL, params={"limit": 250})
    assert r.headers["X-KGraph-Result-Limit"] == "250" and f.exposure.call_args.kwargs["limit"] == 250
    r = c.get(PURL, params={"src": "a", "dst": "b", "limit": 7, "offset": 4})
    assert r.headers["X-KGraph-Result-Limit"] == "7" and r.headers["X-KGraph-Result-Total"] == "3"
    assert f.find_paths.call_args.kwargs["limit"] == 7 and f.find_paths.call_args.kwargs["offset"] == 4
    r = c.get(PURL, params={"src": "a", "dst": "b"})
    assert r.headers["X-KGraph-Result-Limit"] == "10"
    assert c.get(URL, params={"limit": 500}).status_code == 200


@pytest.mark.parametrize("url,params", [
    (PURL, {"src": "a", "dst": "b", "limit": 0}), (PURL, {"src": "a", "dst": "b", "limit": 51}),
    (PURL, {"src": "a", "dst": "b", "offset": -1}), (PURL, {"src": "a", "dst": "b", "offset": 20001}),
    (URL, {"limit": "x"}), (URL, {"min_share_ratio": "nan"}),
])
def test_invalid_args_422_no_new_headers(monkeypatch, open_client, url, params):
    c, _ = _client(monkeypatch, open_client, {})
    r = c.get(url, params=params)
    assert r.status_code == 422 and r.json()["error"]["code"] == "INVALID_ARG"
    assert not any(k.lower().startswith("x-kgraph-") for k in r.headers)


def test_cors_allowed_both_origins_and_denied(monkeypatch, open_client):
    c, _ = _client(monkeypatch, open_client, {"result_candidates": 0})
    for o in ("http://localhost:5173", "http://127.0.0.1:5173"):
        r = c.get(URL, headers={"Origin": o})
        assert r.headers["Access-Control-Allow-Origin"] == o
        assert "Access-Control-Allow-Credentials" not in r.headers
        exp = {x.strip() for x in r.headers["Access-Control-Expose-Headers"].split(",")}
        assert exp == {"X-KGraph-Truncated", "X-KGraph-Rows", "X-KGraph-Result-Limited",
                       "X-KGraph-Result-Limit", "X-KGraph-Result-Total", "X-KGraph-Missing"}
    for o in ("http://evil.example", "http://localhost:3000"):
        assert "Access-Control-Allow-Origin" not in c.get(URL, headers={"Origin": o}).headers
    pre = c.options(URL, headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"})
    assert pre.status_code == 400
