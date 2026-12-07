"""T-62 QA 보강: FtcClient 경계·오류 케이스 (네트워크 없음, MockTransport)."""
from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.ingest.ftc import client as ftc_mod
from kgraph.ingest.ftc.client import FtcApiError, FtcCallCapError, FtcClient, parse_error, parse_response

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "ftc"
KEY = "FAKE-ftc-KEY-1234"
OK = (FIX / "groups.xml").read_bytes()


def _c(tmp_path, handler, key=KEY, **kw):
    http = httpx.Client(transport=httpx.MockTransport(handler))
    return FtcClient(Settings(_env_file=None, data_api_key=key), cache_dir=tmp_path / "ftc", http=http, **kw)


def test_usage_resets_on_date_change(tmp_path):
    c = _c(tmp_path, lambda r: httpx.Response(200, content=OK))
    up = tmp_path / "ftc" / "ftc_usage.json"
    up.parent.mkdir(parents=True)
    up.write_text(json.dumps({"date": "2000-01-01", "count": 39}))
    assert c.usage_count() == 0
    c.get("a", "op", {"pageNo": "1"})
    d = json.loads(up.read_text())
    assert d["count"] == 1 and d["date"] != "2000-01-01"


def test_corrupt_usage_file_counts_zero(tmp_path):
    c = _c(tmp_path, lambda r: httpx.Response(200, content=OK))
    up = tmp_path / "ftc" / "ftc_usage.json"
    up.parent.mkdir(parents=True)
    up.write_text("not json")
    assert c.usage_count() == 0


def test_max_calls_zero_blocks_first_call(tmp_path):
    calls = []
    c = _c(tmp_path, lambda r: (calls.append(1), httpx.Response(200, content=OK))[1], max_calls=0)
    with pytest.raises(FtcCallCapError):
        c.get("a", "op", {"pageNo": "1"})
    assert calls == []


def test_retry_counts_toward_cap(tmp_path):
    calls = []

    def h(req):
        calls.append(1)
        raise httpx.ConnectError("x", request=req)

    c = _c(tmp_path, h, max_calls=1)
    with pytest.raises(FtcCallCapError):
        c.get("a", "op", {"pageNo": "1"})
    assert len(calls) == 1


def test_cache_hit_not_blocked_by_cap(tmp_path):
    c = _c(tmp_path, lambda r: httpx.Response(200, content=OK), max_calls=1)
    c.get("a", "op", {"pageNo": "1"})
    assert c.get("a", "op", {"pageNo": "1"}) == OK  # 캐시 적중은 상한과 무관


def test_cache_key_ignores_servicekey_param_and_differs_by_params(tmp_path):
    c = _c(tmp_path, lambda r: httpx.Response(200, content=OK))
    p1 = c._cache_paths("op", {"pageNo": "1", "ServiceKey": "zzz"})
    p2 = c._cache_paths("op", {"pageNo": "1"})
    p3 = c._cache_paths("op", {"pageNo": "2"})
    assert p1 == p2 and p1 != p3


def test_invalid_xml_is_parse_error_not_cached(tmp_path):
    c = _c(tmp_path, lambda r: httpx.Response(200, content=b"<html>not xml"))
    with pytest.raises(FtcApiError) as ei:
        c.get("a", "op", {"pageNo": "1"})
    assert ei.value.result_code == "PARSE_ERROR"
    assert not list((tmp_path / "ftc").rglob("*.xml"))


def test_http_500_valid_xml_without_error_header_is_error(tmp_path):
    c = _c(tmp_path, lambda r: httpx.Response(500, content=OK))
    with pytest.raises(FtcApiError) as ei:
        c.get("a", "op", {"pageNo": "1"})
    assert ei.value.result_code == "HTTP_500"
    assert not list((tmp_path / "ftc").rglob("*.xml"))


def test_error_message_echoing_key_is_masked(tmp_path):
    body = f"<response><resultCode>99</resultCode><resultMsg>bad {KEY} here</resultMsg></response>".encode()
    c = _c(tmp_path, lambda r: httpx.Response(200, content=body))
    with pytest.raises(FtcApiError) as ei:
        c.get("a", "op", {"pageNo": "1"})
    assert KEY not in str(ei.value) and "***" in ei.value.result_msg


def test_key_encoding_rules(tmp_path):
    seen = []
    c = _c(tmp_path, lambda r: (seen.append(str(r.url)), httpx.Response(200, content=OK))[1], key="a+b/c=")
    c.get("a", "op", {"pageNo": "1"})
    assert "ServiceKey=a%2Bb%2Fc%3D" in seen[0]
    seen.clear()
    c2 = _c(tmp_path / "x", lambda r: (seen.append(str(r.url)), httpx.Response(200, content=OK))[1], key="a%2Bb%2Fc%3D")
    c2.get("a", "op", {"pageNo": "1"})
    assert "ServiceKey=a%2Bb%2Fc%3D" in seen[0]  # 이미 인코딩된 키는 이중 인코딩하지 않음


def test_whitespace_key_is_stripped(tmp_path):
    seen = []
    c = _c(tmp_path, lambda r: (seen.append(str(r.url)), httpx.Response(200, content=OK))[1], key="  K1  ")
    c.get("a", "op", {"pageNo": "1"})
    assert "ServiceKey=K1&" in seen[0]


def test_empty_key_rejected(tmp_path):
    from kgraph.common.config import MissingSettingError
    with pytest.raises(MissingSettingError):
        FtcClient(Settings(_env_file=None, data_api_key=""), cache_dir=tmp_path)


def test_parse_response_empty_list():
    xml = b"<r><resultCode>00</resultCode><resultMsg>SUCCESS</resultMsg><totalCount>0</totalCount></r>"
    head, items = parse_response(xml)
    assert head["totalCount"] == "0" and items == []
    assert parse_error(xml) is None


def test_log_has_no_key_on_success(tmp_path, caplog):
    import logging
    c = _c(tmp_path, lambda r: httpx.Response(200, content=OK))
    with caplog.at_level(logging.DEBUG):
        c.get("a", "op", {"pageNo": "1"})
    assert KEY not in caplog.text
    assert ftc_mod.KEY_PARAM == "ServiceKey"
