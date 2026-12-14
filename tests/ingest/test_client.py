"""F-01 DartClient 단위 테스트 (HTTP는 respx로 모킹, 실제 .env·네트워크 미사용)."""
from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path

import httpx
import pytest
import respx

from kgraph.common.config import MissingSettingError, Settings
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError, DartRedirectError

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "dart" / "_client"
KEY = "SECRETKEY-abc123-do-not-leak"
URL = "https://opendart.fss.or.kr/api/company.json"


def _read(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


@pytest.fixture
def settings(tmp_path):
    return Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")


@pytest.fixture
def sleeps():
    return []


@pytest.fixture
def client(settings, tmp_path, sleeps):
    c = DartClient(settings, tmp_path / "raw", min_interval_s=0, sleep=sleeps.append)
    yield c
    c.close()


def _all_text(root: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in root.rglob("*") if p.is_file())


# ---- 생성자 ----------------------------------------------------------------
def test_missing_key_raises(tmp_path):
    s = Settings(_env_file=None)
    with pytest.raises(MissingSettingError) as ei:
        DartClient(s, tmp_path)
    assert "DART_API_KEY" in str(ei.value)


def test_repr_has_no_key(client):
    assert KEY not in repr(client) and KEY not in str(client)


# ---- 상태코드 분기 -----------------------------------------------------------
@respx.mock
def test_status_000_returns_dict(client):
    route = respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    data = client.get_json("company", {"corp_code": "99999999"})
    assert data["status"] == "000" and data["corp_name"] == "가상전자"
    assert route.call_count == 1
    req = route.calls[0].request
    assert req.url.params["crtfc_key"] == KEY and req.url.params["corp_code"] == "99999999"


@respx.mock
def test_status_013_returns_empty_list(client):
    respx.get(URL).mock(return_value=httpx.Response(200, text=_read("status_013.json")))
    assert client.get_json("company", {"corp_code": "1"}) == {"status": "013", "list": []}


@pytest.mark.parametrize(("location", "destination"), [
    (f"https://opendart.fss.or.kr/error1.html?crtfc_key={KEY}", "opendart.fss.or.kr/error1.html"),
    (f"/error1.html?key={KEY}", "/error1.html"),
    (None, ""),
])
@respx.mock
def test_redirect_is_counted_without_retries_or_cache(client, caplog, sleeps, location, destination):
    headers = {"Location": location} if location else {}
    route = respx.get(URL).mock(return_value=httpx.Response(302, headers=headers))
    with caplog.at_level(logging.DEBUG), pytest.raises(DartRedirectError) as error:
        client.get_json("company", {"corp_code": "1"})
    assert str(error.value) == "company.json: HTTP 302" + (f" to {destination}" if destination else "")
    assert error.value.http_status == 302 and isinstance(error.value, DartApiError)
    assert KEY not in caplog.text
    assert route.call_count == client.usage_today() == client.last_call.attempts == 1
    assert not sleeps and not list(client.cache_dir.rglob("*.json"))


@respx.mock
def test_status_020_rate_limit(client):
    respx.get(URL).mock(return_value=httpx.Response(200, json={"status": "020", "message": "limit"}))
    with pytest.raises(DartRateLimitError):
        client.get_json("company", {"corp_code": "1"})


@respx.mock
@pytest.mark.parametrize("code", ["010", "011", "012"])
def test_auth_errors(client, code):
    respx.get(URL).mock(return_value=httpx.Response(200, json={"status": code, "message": "x"}))
    with pytest.raises(DartAuthError) as ei:
        client.get_json("company", {"corp_code": "1"})
    assert ei.value.status == code


@respx.mock
def test_other_status_is_api_error(client):
    respx.get(URL).mock(return_value=httpx.Response(200, json={"status": "100", "message": "bad field"}))
    with pytest.raises(DartApiError) as ei:
        client.get_json("company", {"corp_code": "1"})
    assert ei.value.status == "100"
    assert not isinstance(ei.value, (DartAuthError, DartRateLimitError))


@respx.mock
def test_non_json_body_is_api_error(client):
    respx.get(URL).mock(return_value=httpx.Response(200, text="<html>oops</html>"))
    with pytest.raises(DartApiError):
        client.get_json("company", {"corp_code": "1"})


@respx.mock
def test_http_4xx_no_retry(client):
    route = respx.get(URL).mock(return_value=httpx.Response(404))
    with pytest.raises(DartApiError):
        client.get_json("company", {"corp_code": "1"})
    assert route.call_count == 1


# ---- 재시도 ------------------------------------------------------------------
@respx.mock
def test_5xx_retries_then_succeeds_with_exponential_backoff(client, sleeps):
    route = respx.get(URL).mock(
        side_effect=[httpx.Response(503), httpx.Response(500), httpx.Response(200, text=_read("company_000.json"))]
    )
    assert client.get_json("company", {"corp_code": "1"})["status"] == "000"
    assert route.call_count == 3
    assert sleeps == [1.0, 2.0]


@respx.mock
def test_5xx_gives_up_after_3_retries(client, sleeps):
    route = respx.get(URL).mock(return_value=httpx.Response(502))
    with pytest.raises(DartApiError) as ei:
        client.get_json("company", {"corp_code": "1"})
    assert route.call_count == 4  # 최초 1회 + 재시도 3회
    assert sleeps == [1.0, 2.0, 4.0]
    assert KEY not in str(ei.value)


@respx.mock
def test_timeout_retries_and_message_has_no_key(client, sleeps):
    route = respx.get(URL).mock(side_effect=httpx.ConnectTimeout("timed out", request=httpx.Request("GET", URL)))
    with pytest.raises(DartApiError) as ei:
        client.get_json("company", {"corp_code": "1"})
    assert route.call_count == 4
    assert KEY not in str(ei.value) and KEY not in repr(ei.value)
    assert ei.value.__cause__ is None


# ---- 캐시 --------------------------------------------------------------------
@respx.mock
def test_cache_hit_makes_no_network_call(client, tmp_path):
    route = respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    a = client.get_json("company", {"corp_code": "1", "x": "2"})
    b = client.get_json("company", {"x": 2, "corp_code": "1"})  # 순서·타입 무관 같은 캐시 키
    assert a == b and route.call_count == 1
    assert client.usage_today() == 1


@respx.mock
def test_cache_key_excludes_crtfc_key_and_layout(client, tmp_path):
    respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    client.get_json("company", {"corp_code": "1", "crtfc_key": "other"})
    files = sorted((tmp_path / "raw" / "company").iterdir())
    assert [f.suffix for f in files] == [".json", ".json"]  # 본문 + .meta.json
    body = next(f for f in files if not f.name.endswith(".meta.json"))
    assert len(body.stem) == 40
    meta = json.loads(next(f for f in files if f.name.endswith(".meta.json")).read_text(encoding="utf-8"))
    assert meta["status"] == "000" and meta["requested_at"] and meta["params"] == {"corp_code": "1"}


@respx.mock
def test_013_is_cached_but_errors_are_not(client):
    r13 = respx.get(URL).mock(return_value=httpx.Response(200, text=_read("status_013.json")))
    client.get_json("company", {"corp_code": "1"})
    client.get_json("company", {"corp_code": "1"})
    assert r13.call_count == 1
    respx.get(URL).mock(return_value=httpx.Response(200, json={"status": "020", "message": "x"}))
    for _ in range(2):
        with pytest.raises(DartRateLimitError):
            client.get_json("company", {"corp_code": "2"})


@respx.mock
def test_use_cache_false_refetches(client):
    route = respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    client.get_json("company", {"corp_code": "1"})
    client.get_json("company", {"corp_code": "1"}, use_cache=False)
    assert route.call_count == 2


# ---- 사용량·한도 ----------------------------------------------------------------
@respx.mock
def test_usage_file_and_daily_limit(settings, tmp_path, sleeps):
    respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    with DartClient(settings, tmp_path / "raw", daily_limit=2, min_interval_s=0, sleep=sleeps.append) as c:
        assert c.usage_today() == 0
        c.get_json("company", {"corp_code": "1"})
        c.get_json("company", {"corp_code": "2"})
        assert c.usage_today() == 2
        usage = json.loads((settings.data_dir / "cache" / "dart_usage.json").read_text(encoding="utf-8"))
        assert usage == {"date": date.today().isoformat(), "count": 2}
        with pytest.raises(DartRateLimitError):
            c.get_json("company", {"corp_code": "3"})
        c.get_json("company", {"corp_code": "1"})  # 캐시 적중은 한도와 무관


def test_usage_resets_on_new_day(settings, tmp_path):
    up = settings.data_dir / "cache" / "dart_usage.json"
    up.parent.mkdir(parents=True)
    up.write_text(json.dumps({"date": "2000-01-01", "count": 18999}), encoding="utf-8")
    with DartClient(settings, tmp_path / "raw") as c:
        assert c.usage_today() == 0


@respx.mock
def test_min_interval_throttles(settings, tmp_path, sleeps):
    respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    with DartClient(settings, tmp_path / "raw", min_interval_s=5.0, sleep=sleeps.append) as c:
        c.get_json("company", {"corp_code": "1"})
        c.get_json("company", {"corp_code": "2"})
    assert len(sleeps) == 1 and 0 < sleeps[0] <= 5.0


# ---- get_binary -----------------------------------------------------------------
@respx.mock
def test_get_binary_zip_cached(client, tmp_path):
    zip_bytes = b"PK\x03\x04fake-zip-payload"
    route = respx.get("https://opendart.fss.or.kr/api/corpCode.xml").mock(
        return_value=httpx.Response(200, content=zip_bytes)
    )
    assert client.get_binary("corpCode", {}) == zip_bytes
    assert client.get_binary("corpCode.xml", {}) == zip_bytes
    assert route.call_count == 1
    assert len(list((tmp_path / "raw" / "corpCode").glob("*.zip"))) == 1


@respx.mock
def test_get_binary_error_body_xml(client, tmp_path):
    respx.get("https://opendart.fss.or.kr/api/corpCode.xml").mock(
        return_value=httpx.Response(200, text=_read("error_body.xml"))
    )
    with pytest.raises(DartAuthError):
        client.get_binary("corpCode", {})
    assert not list((tmp_path / "raw").rglob("*.zip"))


@respx.mock
def test_get_binary_error_body_json_rate_limit(client):
    respx.get("https://opendart.fss.or.kr/api/document.xml").mock(
        return_value=httpx.Response(200, json={"status": "020", "message": "x"})
    )
    with pytest.raises(DartRateLimitError):
        client.get_binary("document", {"rcept_no": "20260101000001"})


# ---- 키 비노출 --------------------------------------------------------------------
@respx.mock
def test_key_never_in_logs_cache_meta_or_exceptions(client, tmp_path, caplog):
    caplog.set_level(logging.DEBUG)
    respx.get(URL).mock(
        side_effect=[
            httpx.Response(200, text=_read("company_000.json")),
            httpx.Response(200, json={"status": "010", "message": f"bad key {KEY} crtfc_key={KEY}"}),
            httpx.Response(503),
            httpx.Response(503),
            httpx.Response(503),
            httpx.Response(503),
        ]
    )
    client.get_json("company", {"corp_code": "1"})
    errors = []
    with pytest.raises(DartAuthError) as e1:
        client.get_json("company", {"corp_code": "2"})
    errors.append(e1.value)
    with pytest.raises(DartApiError) as e2:
        client.get_json("company", {"corp_code": "3"})
    errors.append(e2.value)
    for e in errors:
        assert KEY not in str(e) and KEY not in repr(e)
    assert KEY not in caplog.text
    assert KEY not in _all_text(tmp_path)


# ---- live (수동, 실제 .env 키 사용) ---------------------------------------------------
@pytest.mark.live
def test_live_company_json(tmp_path_factory):
    """실제 company.json 1건 호출(삼성전자 corp_code 00126380). 키는 출력하지 않는다."""
    from kgraph.common.config import get_settings

    get_settings.cache_clear()
    settings = get_settings()
    # 캐시는 프로젝트 data/ 아래(재실행 시 재사용), 사용량도 settings.data_dir 기준
    cache_dir = Path(settings.data_dir) / "raw" / "dart"
    with DartClient(settings, cache_dir) as c:
        before = c.usage_today()
        data = c.get_json("company", {"corp_code": "00126380"})
        after = c.usage_today()
    assert data["status"] == "000"
    assert data["corp_code"] == "00126380" and data["stock_code"]
    print(f"\nLIVE OK corp_name={data['corp_name']} stock_code={data['stock_code']} usage {before}->{after}")


# ---- Windows 파일 잠금 재시도 (T-07b) -----------------------------------------------
def _locked_replace(real, fail_times, calls):
    def fake(src, dst):
        calls.append(1)
        if len(calls) <= fail_times:
            err = PermissionError(13, "locked")
            err.winerror = 5
            raise err
        return real(src, dst)

    return fake


def test_atomic_write_retries_then_succeeds(tmp_path, monkeypatch):
    import os

    calls: list[int] = []
    naps: list[float] = []
    monkeypatch.setattr("kgraph.ingest.dart.client.os.replace", _locked_replace(os.replace, 3, calls))
    monkeypatch.setattr("kgraph.ingest.dart.client.time.sleep", naps.append)
    target = tmp_path / "f.json"
    DartClient._atomic_write(target, b"hello")
    assert target.read_bytes() == b"hello"
    assert len(calls) == 4
    assert naps == [0.05, 0.1, 0.2]
    assert not (tmp_path / "f.json.tmp").exists()


def test_atomic_write_exhausted_raises_and_cleans_tmp(tmp_path, monkeypatch):
    import os

    calls: list[int] = []
    monkeypatch.setattr("kgraph.ingest.dart.client.os.replace", _locked_replace(os.replace, 99, calls))
    monkeypatch.setattr("kgraph.ingest.dart.client.time.sleep", lambda s: None)
    with pytest.raises(PermissionError):
        DartClient._atomic_write(tmp_path / "f.json", b"x")
    assert len(calls) == 5
    assert not (tmp_path / "f.json.tmp").exists()
    assert not (tmp_path / "f.json").exists()


@respx.mock
def test_usage_write_failure_keeps_memory_counter(settings, tmp_path, sleeps, monkeypatch, caplog):
    import os

    respx.get(URL).mock(return_value=httpx.Response(200, text=_read("company_000.json")))
    monkeypatch.setattr("kgraph.ingest.dart.client.os.replace", _locked_replace(os.replace, 10**6, []))
    monkeypatch.setattr("kgraph.ingest.dart.client.time.sleep", lambda s: None)
    with DartClient(settings, tmp_path / "raw", daily_limit=2, min_interval_s=0, sleep=sleeps.append) as c:
        with caplog.at_level(logging.WARNING):
            # 캐시 쓰기도 잠겨 있으므로 사용량 경고만 검증: _bump_usage를 직접 호출
            c._bump_usage()
            c._bump_usage()
        assert c.usage_today() == 2  # 파일 유실에도 메모리 카운트 유지
        assert "in-memory counter" in caplog.text
        assert not list((settings.data_dir / "cache").glob("*.tmp"))
