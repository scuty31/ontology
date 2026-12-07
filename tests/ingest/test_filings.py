"""T-70 F-05 list_filings·pick_annual_report 단위 테스트 (네트워크는 httpx.MockTransport만)."""
from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartRateLimitError
from kgraph.ingest.dart.filings import (
    FilingMeta,
    annual_report_period,
    list_filings,
    pick_annual_report,
    report_prefixes,
)

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "dart" / "document"
KEY = "FAKEKEY-t70-filings-do-not-leak"


def _fix(name: str) -> bytes:
    return (FIX / name).read_bytes()


class Net:
    """URL 경로·page_no로 픽스처를 돌려주는 MockTransport 핸들러."""

    def __init__(self, pages: dict[str, bytes]):
        self.pages = pages
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        body = self.pages[request.url.params.get("page_no", "1")]
        return httpx.Response(200, content=body)


def _client(tmp_path: Path, net: Net, daily_limit: int = 100) -> DartClient:
    s = Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")
    return DartClient(s, tmp_path / "raw", daily_limit=daily_limit, min_interval_s=0,
                      transport=httpx.MockTransport(net), sleep=lambda _: None)


def _all_text(root: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in root.rglob("*") if p.is_file())


# ---- list_filings ----------------------------------------------------------
def test_list_filings_multi_page(tmp_path):
    net = Net({"1": _fix("list_p1.json"), "2": _fix("list_p2.json")})
    with _client(tmp_path, net) as c:
        out = list_filings(c, "99999999", date(2022, 1, 1), date(2024, 12, 31), "A")
    assert [f.rcept_no for f in out] == [
        "20240520000123", "20230814000456", "20240315000789", "20230320000111", "20230320000222"]
    assert len(net.requests) == 2
    p1, p2 = (r.url.params for r in net.requests)
    assert p1["page_no"] == "1" and p2["page_no"] == "2"
    assert p1["page_count"] == "100" and p1["corp_code"] == "99999999" and p1["pblntf_ty"] == "A"
    assert p1["bgn_de"] == "20220101" and p1["end_de"] == "20241231"
    assert all(r.url.path.endswith("/list.json") for r in net.requests)
    f0 = out[0]
    assert f0 == FilingMeta(rcept_no="20240520000123", corp_code="99999999", corp_name="가상건설",
                            report_nm="[기재정정]사업보고서 (2023.12)", rcept_dt=date(2024, 5, 20), pblntf_ty="A")
    assert out[4].report_nm == "[첨부정정] 사업보고서 (2022.12)"  # 앞뒤 공백만 제거


def test_list_filings_single_page_without_type(tmp_path):
    p = json.loads(_fix("list_p1.json"))
    p["total_page"] = 1
    net = Net({"1": json.dumps(p).encode("utf-8")})
    with _client(tmp_path, net) as c:
        out = list_filings(c, "99999999", date(2022, 1, 1), date(2024, 12, 31))
    assert len(out) == 3 and len(net.requests) == 1
    assert "pblntf_ty" not in net.requests[0].url.params
    assert all(f.pblntf_ty is None for f in out)


def test_list_filings_013_empty(tmp_path):
    net = Net({"1": _fix("list_013.json")})
    with _client(tmp_path, net) as c:
        assert list_filings(c, "99999999", date(2022, 1, 1), date(2024, 12, 31), "A") == []
    assert len(net.requests) == 1


def test_list_filings_cache_reuse_no_network(tmp_path):
    net = Net({"1": _fix("list_p1.json"), "2": _fix("list_p2.json")})
    with _client(tmp_path, net) as c:
        a = list_filings(c, "99999999", date(2022, 1, 1), date(2024, 12, 31), "A")
        used = c.usage_today()
        b = list_filings(c, "99999999", date(2022, 1, 1), date(2024, 12, 31), "A")
        assert c.usage_today() == used == 2
    assert a == b and len(net.requests) == 2
    assert len(list((tmp_path / "raw" / "list").glob("*.meta.json"))) == 2


def test_list_filings_dedup_and_bad_range(tmp_path):
    p = json.loads(_fix("list_p1.json"))
    p["total_page"] = 1
    p["list"].append(dict(p["list"][0]))
    net = Net({"1": json.dumps(p).encode("utf-8")})
    with _client(tmp_path, net) as c:
        assert len(list_filings(c, None, date(2024, 1, 1), date(2024, 3, 31))) == 3
        assert "corp_code" not in net.requests[0].url.params
        with pytest.raises(ValueError):
            list_filings(c, None, date(2024, 2, 1), date(2024, 1, 1))


def test_key_not_leaked(tmp_path, caplog):
    caplog.set_level(logging.DEBUG)
    net = Net({"1": _fix("list_p1.json"), "2": _fix("list_p2.json")})
    with _client(tmp_path, net) as c:
        list_filings(c, "99999999", date(2022, 1, 1), date(2024, 12, 31), "A")
    assert KEY not in _all_text(tmp_path) and KEY not in caplog.text
    # 오류 경로: 한도 초과 예외 문자열에도 키 없음
    net2 = Net({"1": _fix("list_p1.json")})
    with _client(tmp_path / "b", net2, daily_limit=0) as c2:
        with pytest.raises(DartRateLimitError) as ei:
            list_filings(c2, "99999999", date(2022, 1, 1), date(2024, 12, 31), "A")
    assert KEY not in str(ei.value) and KEY not in repr(ei.value)
    assert net2.requests == []


# ---- pick_annual_report -----------------------------------------------------
def _filings() -> list[FilingMeta]:
    raw = json.loads(_fix("list_p1.json"))["list"] + json.loads(_fix("list_p2.json"))["list"]
    return [FilingMeta(rcept_no=i["rcept_no"], corp_code=i["corp_code"], corp_name=i["corp_name"],
                       report_nm=i["report_nm"].strip(), rcept_dt=date.fromisoformat(
                           f'{i["rcept_dt"][:4]}-{i["rcept_dt"][4:6]}-{i["rcept_dt"][6:]}'), pblntf_ty="A")
            for i in raw]


def test_pick_latest_correction():
    got = pick_annual_report(_filings(), 2023)
    assert got is not None and got.rcept_no == "20240520000123"  # [기재정정]이 원본(0315)보다 늦음


def test_pick_same_day_tiebreak_by_rcept_no():
    got = pick_annual_report(_filings(), 2022)
    assert got is not None and got.rcept_no == "20230320000222"


def test_pick_order_independent_and_none():
    fs = _filings()
    assert pick_annual_report(list(reversed(fs)), 2023).rcept_no == "20240520000123"
    assert pick_annual_report(fs, 2021) is None
    assert pick_annual_report([f for f in fs if "반기" in f.report_nm], 2023) is None


def test_period_and_prefix_parsing():
    assert annual_report_period("사업보고서 (2023.12)") == (2023, 12)
    assert annual_report_period("[기재정정]사업보고서 (2023.12)") == (2023, 12)
    assert annual_report_period("[기재정정][첨부추가] 사업보고서(2024.03)") == (2024, 3)
    assert annual_report_period("반기보고서 (2023.06)") is None
    assert annual_report_period("분기보고서 (2023.09)") is None
    assert annual_report_period("투자설명서(사업보고서 첨부)") is None
    assert report_prefixes("[기재정정][첨부추가] 사업보고서(2024.03)") == ["기재정정", "첨부추가"]
    assert report_prefixes("사업보고서 (2023.12)") == []
