"""T-08 QA 추가 테스트: F-01 DartClient 경계·적대 케이스 (네트워크·실제 .env 미사용)."""
from __future__ import annotations

import json
import logging
import time
from datetime import date as real_date
from pathlib import Path

import httpx
import pytest
import respx

from kgraph.common.config import Settings
from kgraph.ingest.dart import client as client_mod
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartApiError, DartAuthError, DartRateLimitError

KEY = "QAKEY-zz9911-do-not-leak"
URL = "https://opendart.fss.or.kr/api/company.json"
OK = {"status": "000", "message": "ok", "corp_name": "x"}


@pytest.fixture
def settings(tmp_path):
    return Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")


def _mk(settings, tmp_path, sleeps, **kw):
    kw.setdefault("min_interval_s", 0)
    return DartClient(settings, tmp_path / "raw", sleep=sleeps.append, **kw)


def _write_usage(settings, d, n):
    p = settings.data_dir / "cache" / "dart_usage.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"date": d, "count": n}), encoding="utf-8")


# ---- 한도 경계 ----------------------------------------------------------------
@respx.mock
def test_limit_boundary_just_below_allows_exactly_one(settings, tmp_path):
    sleeps = []
    _write_usage(settings, real_date.today().isoformat(), 18999)
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with _mk(settings, tmp_path, sleeps) as c:
        c.get_json("company", {"corp_code": "1"})
        assert c.usage_today() == 19000
        with pytest.raises(DartRateLimitError) as ei:
            c.get_json("company", {"corp_code": "2"})
    assert route.call_count == 1  # 도달 후에는 네트워크 호출 없음
    assert ei.value.status == "020"


@respx.mock
def test_limit_already_reached_blocks_before_request(settings, tmp_path):
    _write_usage(settings, real_date.today().isoformat(), 19000)
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartRateLimitError):
            c.get_json("company", {"corp_code": "1"})
    assert route.call_count == 0


@respx.mock
def test_every_retry_attempt_counts_toward_usage(settings, tmp_path):
    respx.get(URL).mock(return_value=httpx.Response(503))
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartApiError):
            c.get_json("company", {"corp_code": "1"})
        assert c.usage_today() == 4


@respx.mock
def test_limit_hit_mid_retry_stops_retrying(settings, tmp_path):
    route = respx.get(URL).mock(return_value=httpx.Response(503))
    with _mk(settings, tmp_path, [], daily_limit=2) as c:
        with pytest.raises(DartRateLimitError):
            c.get_json("company", {"corp_code": "1"})
    assert route.call_count == 2


@respx.mock
def test_daily_limit_zero_blocks_everything(settings, tmp_path):
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with _mk(settings, tmp_path, [], daily_limit=0) as c:
        with pytest.raises(DartRateLimitError):
            c.get_json("company", {"corp_code": "1"})
    assert route.call_count == 0


# ---- 날짜 경계 ----------------------------------------------------------------
@respx.mock
def test_usage_rolls_over_at_date_change(settings, tmp_path, monkeypatch):
    class D1(real_date):
        @classmethod
        def today(cls):
            return cls(2030, 1, 1)

    class D2(real_date):
        @classmethod
        def today(cls):
            return cls(2030, 1, 2)

    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    monkeypatch.setattr(client_mod, "date", D1)
    with _mk(settings, tmp_path, [], daily_limit=1) as c:
        c.get_json("company", {"corp_code": "1"})
        with pytest.raises(DartRateLimitError):
            c.get_json("company", {"corp_code": "2"})
        monkeypatch.setattr(client_mod, "date", D2)
        assert c.usage_today() == 0
        c.get_json("company", {"corp_code": "2"})
        assert c.usage_today() == 1
    u = json.loads((settings.data_dir / "cache" / "dart_usage.json").read_text(encoding="utf-8"))
    assert u == {"date": "2030-01-02", "count": 1}


# ---- 사용량 파일 손상 -----------------------------------------------------------
@pytest.mark.parametrize("content", ["", "not json", "{broken"])
def test_corrupt_usage_file_treated_as_zero(settings, tmp_path, content):
    p = settings.data_dir / "cache" / "dart_usage.json"
    p.parent.mkdir(parents=True)
    p.write_text(content, encoding="utf-8")
    with _mk(settings, tmp_path, []) as c:
        assert c.usage_today() == 0


@pytest.mark.xfail(reason="QA 이슈(경미): 사용량 파일 타입 손상 시 예외", strict=True)
def test_usage_file_wrong_types_do_not_crash(settings, tmp_path):
    """수동 편집/손상으로 count가 문자열이거나 JSON이 리스트인 경우."""
    p = settings.data_dir / "cache" / "dart_usage.json"
    p.parent.mkdir(parents=True)
    with _mk(settings, tmp_path, []) as c:
        for bad in ('[1,2]', json.dumps({"date": real_date.today().isoformat(), "count": "abc"})):
            p.write_text(bad, encoding="utf-8")
            c.usage_today()


# ---- 상태코드·재시도 ------------------------------------------------------------
@respx.mock
def test_timeout_then_success_backoff(settings, tmp_path):
    sleeps = []
    req = httpx.Request("GET", URL)
    respx.get(URL).mock(side_effect=[httpx.ReadTimeout("t", request=req), httpx.Response(200, json=OK)])
    with _mk(settings, tmp_path, sleeps) as c:
        assert c.get_json("company", {"corp_code": "1"})["status"] == "000"
    assert sleeps == [1.0]


@respx.mock
def test_custom_backoff_base(settings, tmp_path):
    sleeps = []
    respx.get(URL).mock(return_value=httpx.Response(500))
    with _mk(settings, tmp_path, sleeps, backoff_base_s=0.5) as c:
        with pytest.raises(DartApiError):
            c.get_json("company", {"corp_code": "1"})
    assert sleeps == [0.5, 1.0, 2.0]


@respx.mock
def test_api_error_not_cached_and_not_retried(settings, tmp_path):
    route = respx.get(URL).mock(return_value=httpx.Response(200, json={"status": "800", "message": "m"}))
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartApiError):
            c.get_json("company", {"corp_code": "1"})
    assert route.call_count == 1
    assert not list((tmp_path / "raw").rglob("*.json"))


@respx.mock
def test_json_list_body_and_missing_status(settings, tmp_path):
    respx.get(URL).mock(side_effect=[httpx.Response(200, text="[1]"), httpx.Response(200, json={"x": 1})])
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartApiError):
            c.get_json("company", {"corp_code": "1"})
        with pytest.raises(DartApiError):
            c.get_json("company", {"corp_code": "2"})


@respx.mock
def test_013_cache_hit_no_usage_and_no_network(settings, tmp_path):
    route = respx.get(URL).mock(return_value=httpx.Response(200, json={"status": "013", "message": "none"}))
    with _mk(settings, tmp_path, []) as c:
        assert c.get_json("company", {"corp_code": "1"}) == {"status": "013", "list": []}
        assert c.get_json("company", {"corp_code": "1"}) == {"status": "013", "list": []}
        assert c.usage_today() == 1
    assert route.call_count == 1


@respx.mock
def test_corrupt_cache_file_raises_api_error_but_use_cache_false_recovers(settings, tmp_path):
    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with _mk(settings, tmp_path, []) as c:
        c.get_json("company", {"corp_code": "1"})
        body = next(p for p in (tmp_path / "raw" / "company").glob("*.json") if not p.name.endswith(".meta.json"))
        body.write_text("garbage", encoding="utf-8")
        with pytest.raises(DartApiError):
            c.get_json("company", {"corp_code": "1"})
        assert c.get_json("company", {"corp_code": "1"}, use_cache=False)["status"] == "000"


# ---- get_binary -------------------------------------------------------------------
@respx.mock
def test_get_binary_error_body_not_cached_and_status_preserved(settings, tmp_path):
    respx.get("https://opendart.fss.or.kr/api/corpCode.xml").mock(
        return_value=httpx.Response(200, text=f"<result><status>013</status><message>no {KEY}</message></result>")
    )
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartApiError) as ei:
            c.get_binary("corpCode", {})
    assert ei.value.status == "013" and KEY not in str(ei.value)
    assert not list((tmp_path / "raw").rglob("*.zip"))


@respx.mock
def test_get_binary_garbage_and_empty_body(settings, tmp_path):
    respx.get("https://opendart.fss.or.kr/api/corpCode.xml").mock(
        side_effect=[httpx.Response(200, content=b""), httpx.Response(200, content=b"\xff\xfe junk")]
    )
    with _mk(settings, tmp_path, []) as c:
        for _ in range(2):
            with pytest.raises(DartApiError):
                c.get_binary("corpCode", {})


@respx.mock
def test_get_binary_5xx_retries(settings, tmp_path):
    route = respx.get("https://opendart.fss.or.kr/api/document.xml").mock(return_value=httpx.Response(500))
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartApiError):
            c.get_binary("document", {"rcept_no": "1"})
    assert route.call_count == 4


# ---- 키 비노출 --------------------------------------------------------------------
@respx.mock
def test_httpx_info_url_log_is_masked(settings, tmp_path, caplog):
    caplog.set_level(logging.DEBUG)
    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with _mk(settings, tmp_path, []) as c:
        c.get_json("company", {"corp_code": "1"})
    assert any("HTTP Request" in r.getMessage() for r in caplog.records), "httpx INFO 로그가 발생해야 검증 의미 있음"
    assert KEY not in caplog.text
    assert all(KEY not in r.getMessage() for r in caplog.records)


@pytest.mark.xfail(reason="QA 이슈(경미): URL 인코딩된 키는 마스킹 안 됨(실제 DART 키는 40자 hex라 영향 낮음)", strict=True)
@respx.mock
def test_key_with_url_encoding_special_chars_masked(tmp_path, caplog):
    """키에 URL 인코딩이 필요한 문자가 있으면 로그 URL은 인코딩된 형태라 평문 치환이 빗나갈 수 있다."""
    key = "ab+cd/ef=gh&ij"
    s = Settings(_env_file=None, dart_api_key=key, data_dir=tmp_path / "data")
    caplog.set_level(logging.DEBUG)
    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with DartClient(s, tmp_path / "raw", min_interval_s=0) as c:
        c.get_json("company", {"corp_code": "1"})
    from urllib.parse import quote

    assert quote(key, safe="") not in caplog.text and key not in caplog.text


@respx.mock
def test_exception_chain_and_all_files_free_of_key(settings, tmp_path):
    respx.get(URL).mock(
        side_effect=[
            httpx.Response(200, json={"status": "011", "message": f"crtfc_key={KEY}&x=1"}),
            httpx.ConnectError(f"boom {KEY}", request=httpx.Request("GET", f"{URL}?crtfc_key={KEY}")),
            httpx.ConnectError(f"boom {KEY}", request=httpx.Request("GET", f"{URL}?crtfc_key={KEY}")),
            httpx.ConnectError(f"boom {KEY}", request=httpx.Request("GET", f"{URL}?crtfc_key={KEY}")),
            httpx.ConnectError(f"boom {KEY}", request=httpx.Request("GET", f"{URL}?crtfc_key={KEY}")),
            httpx.Response(200, json=OK),
        ]
    )
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(DartAuthError) as e1:
            c.get_json("company", {"corp_code": "1"})
        with pytest.raises(DartApiError) as e2:
            c.get_json("company", {"corp_code": "2"})
        c.get_json("company", {"corp_code": "3"})
    import traceback

    for e in (e1.value, e2.value):
        tb = "".join(traceback.format_exception(e))
        assert KEY not in tb
    blob = "\n".join(
        p.read_text(encoding="utf-8", errors="ignore") for p in tmp_path.rglob("*") if p.is_file()
    )
    assert KEY not in blob and "crtfc_key" not in blob


# ---- 로그 필터 누적 -----------------------------------------------------------------
def test_filter_accumulation_with_many_clients(settings, tmp_path, caplog):
    n_before = len(logging.getLogger("httpx").filters)
    for _ in range(1000):
        DartClient(settings, tmp_path / "raw").close()
    n_after = len(logging.getLogger("httpx").filters)
    assert n_after - n_before == 1000  # 한계 문서화: 누적됨
    # 누적돼도 로그 호출이 실사용 가능한 시간 안에 끝나고 마스킹은 유지되는지
    lg = logging.getLogger("httpx")
    caplog.set_level(logging.INFO)
    t = time.perf_counter()
    for _ in range(200):
        lg.info('HTTP Request: GET https://x/api?crtfc_key=%s "200"', KEY)
    elapsed = time.perf_counter() - t
    assert KEY not in caplog.text
    assert elapsed < 2.0, f"200 log calls took {elapsed:.2f}s with 1000 filters"
    for f in list(lg.filters)[n_before:]:
        lg.removeFilter(f)
        logging.getLogger("httpcore").removeFilter(f)
    for f in list(logging.getLogger("httpcore").filters):
        if isinstance(f, client_mod._RedactFilter):
            logging.getLogger("httpcore").removeFilter(f)


# ---- 캐시 키 ------------------------------------------------------------------------
@respx.mock
def test_cache_key_distinguishes_endpoints_and_params_and_ignores_none(settings, tmp_path):
    route = respx.get(url__regex=r"https://opendart\.fss\.or\.kr/api/.*\.json").mock(
        return_value=httpx.Response(200, json=OK)
    )
    with _mk(settings, tmp_path, []) as c:
        c.get_json("company", {"corp_code": "1"})
        c.get_json("company", {"corp_code": "1", "bsns_year": None})  # None 제외 -> 동일 키
        c.get_json("company", {"corp_code": "2"})
        c.get_json("other", {"corp_code": "1"})
    assert route.call_count == 3


@respx.mock
def test_endpoint_with_json_suffix_same_cache(settings, tmp_path):
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    with _mk(settings, tmp_path, []) as c:
        c.get_json("company", {"corp_code": "1"})
        c.get_json("company.json", {"corp_code": "1"})
    assert route.call_count == 1
