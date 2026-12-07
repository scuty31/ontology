"""T-62 U2·U3: FtcClient (네트워크 없이 httpx.MockTransport)."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import MissingSettingError, Settings
from kgraph.ingest.ftc.client import FtcApiError, FtcCallCapError, FtcClient, parse_error, parse_response

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "ftc"
KEY = "FAKE-ftc-KEY-1234"


def _settings(key=KEY):
    return Settings(_env_file=None, data_api_key=key)


def _client(tmp_path, handler, **kw):
    http = httpx.Client(transport=httpx.MockTransport(handler))
    return FtcClient(_settings(), cache_dir=tmp_path / "ftc", http=http, **kw)


def _ok(name):
    body = (FIX / name).read_bytes()
    return lambda req: httpx.Response(200, content=body)


def test_requires_key(tmp_path):
    with pytest.raises(MissingSettingError, match="DATA_API_KEY"):
        FtcClient(Settings(_env_file=None), cache_dir=tmp_path)


def test_parse_ok_fixtures():
    head, items = parse_response((FIX / "members.xml").read_bytes())
    assert head["totalCount"] == "2" and len(items) == 2
    assert items[0]["jurirno"] == "1101110189955" and items[1]["jurirno"] == ""
    head, items = parse_response((FIX / "groups.xml").read_bytes())
    assert [g["invstmntLmtt"] for g in items] == ["상호출자제한집단", "공시대상기업집단"]
    assert parse_error((FIX / "groups.xml").read_bytes()) is None
    assert parse_error((FIX / "public_ym.xml").read_bytes()) is None


def test_parse_error_fixtures():
    code, msg = parse_error((FIX / "error_gateway_key.xml").read_bytes())
    assert code == "SERVICE_KEY_IS_NOT_REGISTERED_ERROR" and "30" in msg
    assert parse_error((FIX / "error_param.xml").read_bytes())[0] == "97"


def test_cache_reuse_and_usage(tmp_path):
    calls = []

    def h(req):
        calls.append(req)
        return httpx.Response(200, content=(FIX / "members.xml").read_bytes())

    c = _client(tmp_path, h)
    p = {"pageNo": "1", "numOfRows": "100", "presentnYear": "202605"}
    a = c.get("affiliationCompSttusList", "affiliationCompSttusListApi", p)
    b = c.get("affiliationCompSttusList", "affiliationCompSttusListApi", dict(reversed(list(p.items()))))
    assert a == b and len(calls) == 1 and c.last_call["cached"] is True
    usage = json.loads((tmp_path / "ftc" / "ftc_usage.json").read_text())
    assert usage["count"] == 1 and len(usage["date"]) == 10
    meta = list((tmp_path / "ftc" / "affiliationCompSttusListApi").glob("*.meta.json"))
    assert len(meta) == 1
    m = json.loads(meta[0].read_text(encoding="utf-8"))
    assert m["params"] == p and m["result_code"] == "00" and m["bytes"] == len(a)
    assert "ServiceKey" in str(calls[0].url) and KEY in str(calls[0].url)  # 요청에는 키가 가지만


def test_max_calls_stops_before_call(tmp_path):
    calls = []
    c = _client(tmp_path, lambda r: (calls.append(1), httpx.Response(200, content=(FIX / "groups.xml").read_bytes()))[1],
                max_calls=2)
    c.get("a", "op", {"pageNo": "1"})
    c.get("a", "op", {"pageNo": "2"})
    with pytest.raises(FtcCallCapError):
        c.get("a", "op", {"pageNo": "3"})
    assert len(calls) == 2


def test_api_error_not_cached_and_masked(tmp_path, caplog):
    c = _client(tmp_path, lambda r: httpx.Response(403, content=(FIX / "error_gateway_key.xml").read_bytes()))
    with caplog.at_level(logging.DEBUG):
        with pytest.raises(FtcApiError) as ei:
            c.get("publicYmList", "publicYmListApi", {"pageNo": "1"})
    e = ei.value
    assert e.result_code == "SERVICE_KEY_IS_NOT_REGISTERED_ERROR" and e.api == "publicYmList"
    assert not list((tmp_path / "ftc").rglob("*.xml"))
    assert KEY not in str(e) and KEY not in caplog.text and KEY not in repr(c)


def test_network_error_retries_once(tmp_path):
    n = []

    def h(req):
        n.append(1)
        if len(n) == 1:
            raise httpx.ConnectError("boom", request=req)
        return httpx.Response(200, content=(FIX / "public_ym.xml").read_bytes())

    c = _client(tmp_path, h)
    c.get("publicYmList", "publicYmListApi", {"pageNo": "1"})
    assert len(n) == 2 and c.last_call["attempts"] == 2
    assert json.loads((tmp_path / "ftc" / "ftc_usage.json").read_text())["count"] == 2


def test_network_error_twice_raises_masked(tmp_path):
    def h(req):
        raise httpx.ConnectError("boom " + str(req.url), request=req)

    c = _client(tmp_path, h)
    with pytest.raises(FtcApiError) as ei:
        c.get("publicYmList", "publicYmListApi", {"pageNo": "1"})
    assert KEY not in str(ei.value) and ei.value.__cause__ is None


def test_files_have_no_key(tmp_path):
    c = _client(tmp_path, _ok("groups.xml"))
    c.get("appnGroupSttusList", "appnGroupSttusListApi", {"pageNo": "1", "presentnYear": "202605"})
    for f in (tmp_path / "ftc").rglob("*"):
        if f.is_file():
            assert KEY not in f.read_text(encoding="utf-8")
