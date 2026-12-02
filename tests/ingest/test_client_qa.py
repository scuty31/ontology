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
def _redact_filters(name):
    return [f for f in logging.getLogger(name).filters if isinstance(f, client_mod._RedactFilter)]


def test_filter_not_accumulated_for_same_key_and_one_per_distinct_key(settings, tmp_path, caplog):
    DartClient(settings, tmp_path / "raw").close()  # 최소 1개 등록된 상태에서 측정
    before = {n: len(_redact_filters(n)) for n in ("httpx", "httpcore")}
    for _ in range(1000):
        DartClient(settings, tmp_path / "raw").close()
    assert {n: len(_redact_filters(n)) for n in before} == before  # 같은 키: 누적 0
    k2 = Settings(_env_file=None, dart_api_key="OTHERKEY-123", data_dir=tmp_path / "d2")
    for _ in range(5):
        DartClient(k2, tmp_path / "raw").close()
    for n in before:
        assert len(_redact_filters(n)) == before[n] + 1  # 다른 키: 키별 1개
    caplog.set_level(logging.INFO)
    logging.getLogger("httpx").info('GET https://x/api?crtfc_key=%s "200" %s', KEY, "OTHERKEY-123")
    assert KEY not in caplog.text and "OTHERKEY-123" not in caplog.text
    for n in before:  # 정리
        for f in _redact_filters(n):
            if f._key == "OTHERKEY-123":
                logging.getLogger(n).removeFilter(f)


def test_mask_variants():
    key = "ab+cd/ef=gh&ij k"
    from urllib.parse import quote, quote_plus

    for variant in (key, quote(key, safe=""), quote_plus(key)):
        out = client_mod._mask(f"x {variant} y", key)
        assert variant not in out
    assert client_mod._mask("u?crtfc_key=anything&a=1", "") == "u?crtfc_key=***&a=1"
    assert client_mod._mask("plain", "") == "plain"


@respx.mock
def test_encoded_key_masked_in_exception_repr_meta_and_files(tmp_path):
    from urllib.parse import quote

    key = "ab+cd/ef=gh&ij"
    s = Settings(_env_file=None, dart_api_key=key, data_dir=tmp_path / "data")
    respx.get(URL).mock(
        side_effect=[
            httpx.Response(200, json={"status": "010", "message": f"bad {key} / {quote(key, safe='')} crtfc_key={key}"}),
            httpx.Response(200, json=OK),
        ]
    )
    with DartClient(s, tmp_path / "raw", min_interval_s=0, sleep=lambda x: None) as c:
        with pytest.raises(DartAuthError) as ei:
            c.get_json("company", {"corp_code": "1"})
        c.get_json("company", {"corp_code": "2"})
        assert key not in repr(c)
    for bad in (key, quote(key, safe="")):
        assert bad not in str(ei.value) and bad not in repr(ei.value)
        blob = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in tmp_path.rglob("*") if p.is_file())
        assert bad not in blob


# ---- 사용량 파일 손상 복구 (T-07a) --------------------------------------------------
@respx.mock
@pytest.mark.parametrize(
    "bad",
    [
        "[1,2]",
        '"str"',
        "null",
        '{"date": "TODAY", "count": "abc"}',
        '{"date": "TODAY", "count": true}',
        '{"date": "TODAY", "count": -5}',
        '{"date": "TODAY", "count": 1.5}',
        '{"date": "TODAY", "count": null}',
        '{"date": "TODAY"}',
        '{"date": 123, "count": 5}',
    ],
)
def test_malformed_usage_recovers_and_rewrites(settings, tmp_path, bad, caplog):
    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    p = settings.data_dir / "cache" / "dart_usage.json"
    p.parent.mkdir(parents=True)
    p.write_text(bad.replace("TODAY", real_date.today().isoformat()), encoding="utf-8")
    with _mk(settings, tmp_path, []) as c:
        assert c.usage_today() == 0
        c.get_json("company", {"corp_code": "1"})
        assert c.usage_today() == 1
    assert json.loads(p.read_text(encoding="utf-8")) == {"date": real_date.today().isoformat(), "count": 1}


def test_valid_count_zero_and_large_int_ok(settings, tmp_path):
    p = settings.data_dir / "cache" / "dart_usage.json"
    p.parent.mkdir(parents=True)
    with _mk(settings, tmp_path, []) as c:
        for n in (0, 18999, 19000, 10**9):
            p.write_text(json.dumps({"date": real_date.today().isoformat(), "count": n}), encoding="utf-8")
            assert c.usage_today() == n


def test_malformed_usage_logs_warning(settings, tmp_path, caplog):
    p = settings.data_dir / "cache" / "dart_usage.json"
    p.parent.mkdir(parents=True)
    p.write_text("[1]", encoding="utf-8")
    caplog.set_level(logging.WARNING)
    with _mk(settings, tmp_path, []) as c:
        c.usage_today()
    assert any("usage" in r.getMessage().lower() for r in caplog.records)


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


# ---- T-07b 재검증: Windows 잠금 재시도·메모리 카운터 ---------------------------------------
def _fail_replace(real, plan, calls):
    """plan: 호출 순번(1부터)마다 던질 예외 팩토리 또는 None(정상)."""
    def fake(src, dst):
        calls.append(str(dst))
        i = len(calls)
        exc = plan(i) if callable(plan) else None
        if exc is not None:
            raise exc
        return real(src, dst)
    return fake


def _winerr(code, cls=PermissionError):
    e = cls(13 if cls is PermissionError else 22, "locked")  # OSError(13)는 자동으로 PermissionError 가 되므로 errno 구분
    e.winerror = code
    return e


@pytest.fixture
def naps(monkeypatch):
    out: list[float] = []
    monkeypatch.setattr(client_mod.time, "sleep", out.append)
    return out


def test_atomic_write_4_failures_then_success(tmp_path, monkeypatch, naps):
    import os
    calls: list = []
    monkeypatch.setattr(client_mod.os, "replace", _fail_replace(os.replace, lambda i: _winerr(32) if i <= 4 else None, calls))
    DartClient._atomic_write(tmp_path / "f.bin", b"abc")
    assert (tmp_path / "f.bin").read_bytes() == b"abc" and len(calls) == 5
    assert naps == [0.05, 0.1, 0.2, 0.4]
    assert not list(tmp_path.glob("*.tmp"))


def test_atomic_write_5_failures_raises_original_and_cleans(tmp_path, monkeypatch, naps):
    import os
    calls: list = []
    monkeypatch.setattr(client_mod.os, "replace", _fail_replace(os.replace, lambda i: _winerr(5), calls))
    (tmp_path / "f.bin").write_bytes(b"old")
    with pytest.raises(PermissionError):
        DartClient._atomic_write(tmp_path / "f.bin", b"new")
    assert len(calls) == 5 and naps == [0.05, 0.1, 0.2, 0.4]   # 마지막 실패 후에는 sleep 없음
    assert (tmp_path / "f.bin").read_bytes() == b"old"          # 기존 파일 보존
    assert not list(tmp_path.glob("*.tmp"))


@pytest.mark.parametrize("exc", [
    OSError(28, "No space left"), FileNotFoundError(2, "gone"), _winerr(1224, OSError), _winerr(87, OSError),
])
def test_atomic_write_other_oserror_immediate(tmp_path, monkeypatch, naps, exc):
    import os
    calls: list = []
    monkeypatch.setattr(client_mod.os, "replace", _fail_replace(os.replace, lambda i: exc, calls))
    with pytest.raises(OSError):
        DartClient._atomic_write(tmp_path / "f.bin", b"x")
    assert len(calls) == 1 and naps == [] and not list(tmp_path.glob("*.tmp"))


def test_atomic_write_non_permission_oserror_with_winerror_32_retries(tmp_path, monkeypatch, naps):
    """PermissionError 가 아니어도 winerror 5/32 면 재시도."""
    import os
    calls: list = []
    monkeypatch.setattr(client_mod.os, "replace", _fail_replace(os.replace, lambda i: _winerr(32, OSError) if i == 1 else None, calls))
    DartClient._atomic_write(tmp_path / "f.bin", b"x")
    assert len(calls) == 2 and naps == [0.05]


def test_atomic_write_tmp_write_failure_is_retried_too(tmp_path, monkeypatch, naps):
    """tmp.write_bytes 자체의 PermissionError(백신 등)도 재시도 범위."""
    real = Path.write_bytes
    n = {"c": 0}

    def flaky(self, data):
        if self.name.endswith(".tmp"):
            n["c"] += 1
            if n["c"] <= 2:
                raise _winerr(32)
        return real(self, data)
    monkeypatch.setattr(Path, "write_bytes", flaky)
    DartClient._atomic_write(tmp_path / "f.bin", b"x")
    assert (tmp_path / "f.bin").read_bytes() == b"x" and len(naps) == 2


@respx.mock
def test_memory_counter_blocks_limit_when_usage_file_never_writable(settings, tmp_path, monkeypatch, naps, caplog):
    """사용량 파일 쓰기가 영구 실패해도 daily_limit 에서 호출이 차단된다(네트워크 호출 수 = limit)."""
    import os
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    usage = str(settings.data_dir / "cache" / "dart_usage.json")

    real = os.replace

    def fake(src, dst):
        if str(dst) == usage:
            raise _winerr(5)
        return real(src, dst)
    monkeypatch.setattr(client_mod.os, "replace", fake)
    with _mk(settings, tmp_path, [], daily_limit=3) as c:
        with caplog.at_level(logging.WARNING):
            for i in range(3):
                c.get_json("company", {"corp_code": str(i)})
            with pytest.raises(DartRateLimitError):
                c.get_json("company", {"corp_code": "9"})
        assert c.usage_today() == 3
    assert route.call_count == 3
    assert "in-memory counter" in caplog.text
    assert not list((settings.data_dir / "cache").glob("*.tmp"))


@respx.mock
def test_usage_uses_max_of_file_and_memory(settings, tmp_path):
    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    today = real_date.today().isoformat()
    with _mk(settings, tmp_path, [], daily_limit=100) as c:
        c._mem_usage = (today, 7)
        assert c.usage_today() == 7                      # 파일 없음 -> 메모리
        _write_usage(settings, today, 50)
        assert c.usage_today() == 50                     # 파일이 크면 파일(다른 프로세스 사용분)
        c._mem_usage = ("2000-01-01", 999)
        assert c.usage_today() == 50                     # 지난 날짜 메모리 무시
        c._mem_usage = (today, 7)
        c.get_json("company", {"corp_code": "1"})
        assert c.usage_today() == 51


@respx.mock
def test_cache_write_failure_leaves_no_partial_state(settings, tmp_path, monkeypatch, naps):
    """데이터 쓰기 영구 실패: 예외 전파, 데이터·메타·tmp 모두 없음 -> 다음 호출은 재요청."""
    import os
    respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    real = os.replace

    def fake(src, dst):
        if str(dst).startswith(str(tmp_path / "raw")):
            raise _winerr(5)
        return real(src, dst)
    monkeypatch.setattr(client_mod.os, "replace", fake)
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(PermissionError):
            c.get_json("company", {"corp_code": "1"})
    files = [p.name for p in (tmp_path / "raw").rglob("*") if p.is_file()]
    assert files == []


@respx.mock
def test_meta_write_failure_data_without_meta(settings, tmp_path, monkeypatch, naps):
    """메타만 영구 실패: 데이터 파일은 남고 메타 없음(불일치). 다음 호출은 캐시 적중으로 정상 반환해야 한다."""
    import os
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=OK))
    real = os.replace

    def fake(src, dst):
        if str(dst).endswith(".meta.json"):
            raise _winerr(5)
        return real(src, dst)
    monkeypatch.setattr(client_mod.os, "replace", fake)
    with _mk(settings, tmp_path, []) as c:
        with pytest.raises(PermissionError):
            c.get_json("company", {"corp_code": "1"})
        files = sorted(p.name for p in (tmp_path / "raw").rglob("*") if p.is_file())
        assert len(files) == 1 and files[0].endswith(".json") and not files[0].endswith(".meta.json")
        assert c.get_json("company", {"corp_code": "1"})["status"] == "000"   # 캐시 적중
    assert route.call_count == 1
