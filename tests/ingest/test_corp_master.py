"""T-11 F-02 단위 테스트: DartClient 모킹, 가상 픽스처(실제 기업명 없음)."""
from __future__ import annotations

import json
import zipfile
from io import BytesIO
from pathlib import Path

import httpx
import pytest
import respx

from kgraph.common.config import Settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Evidence
from kgraph.ingest.dart import corp_master as cm
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartApiError, DartRateLimitError

FX = Path(__file__).resolve().parents[1] / "fixtures" / "dart"


def _zip_bytes() -> bytes:
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.write(FX / "corpCode" / "CORPCODE.xml", "CORPCODE.xml")
    return buf.getvalue()


def _company_body(code: str) -> bytes:
    p = FX / "company" / f"{code}.json"
    return p.read_bytes() if p.exists() else b'{"status":"013","message":"none"}'


class FakeClient:
    """DartClient 대역. get_json 호출 기록 + 선택적 오류 주입."""

    def __init__(self, raise_for: dict[str, Exception] | None = None):
        self.calls: list[str] = []
        self.raise_for = raise_for or {}

    def get_binary(self, endpoint, params, use_cache=True):
        assert endpoint == "corpCode"
        return _zip_bytes()

    def get_json(self, endpoint, params, use_cache=True):
        assert endpoint == "company"
        code = params["corp_code"]
        self.calls.append(code)
        if code in self.raise_for:
            raise self.raise_for[code]
        data = json.loads(_company_body(code))
        if data["status"] == "013":
            return {"status": "013", "list": []}
        return data

    def usage_today(self):
        return len(self.calls)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return None


def test_fetch_corp_codes_parses_and_dedupes():
    rows = cm.fetch_corp_codes(FakeClient())
    assert [r["corp_code"] for r in rows] == [f"0090000{i}" for i in range(1, 7)]
    assert rows[0]["corp_name"] == "가상코스피"  # 중복 행은 첫 항목 유지
    assert rows[4]["stock_code"] is None  # 공백 종목코드
    assert rows[0]["stock_code"] == "900001"


def test_profiles_only_requested_and_013_skipped():
    c = FakeClient()
    fails: list[dict] = []
    profs = list(cm.fetch_company_profiles(c, ["00900001", "00900006"], fails))
    assert [p["corp_code"] for p in profs] == ["00900001"]
    assert fails == [{"corp_code": "00900006", "reason": "013"}]
    assert c.calls == ["00900001", "00900006"]


def test_profile_error_recorded_and_continues():
    c = FakeClient({"00900001": DartApiError("x", status="800")})
    fails: list[dict] = []
    profs = list(cm.fetch_company_profiles(c, ["00900001", "00900002"], fails))
    assert [p["corp_code"] for p in profs] == ["00900002"]
    assert fails[0] == {"corp_code": "00900001", "reason": "800"}


def test_rate_limit_propagates():
    c = FakeClient({"00900002": DartRateLimitError("limit", status="020")})
    with pytest.raises(DartRateLimitError):
        list(cm.fetch_company_profiles(c, ["00900001", "00900002"]))


def _entities():
    c = FakeClient()
    corps = cm.fetch_corp_codes(c)
    listed = [r["corp_code"] for r in corps if r["stock_code"]]
    profs = list(cm.fetch_company_profiles(c, listed))
    return corps, profs, {e.entity_id: e for e in cm.build_entities(corps, profs)}


def test_market_mapping_and_unlisted():
    _, _, ents = _entities()
    assert ents["00900001"].market == "KOSPI"
    assert ents["00900002"].market == "KOSDAQ"
    assert ents["00900003"].market == "KONEX"
    assert ents["00900004"].market == "UNKNOWN"  # corp_cls E
    assert ents["00900005"].market == "UNLISTED"
    assert ents["00900005"].evidence_ids == []
    assert ents["00900005"].stock_code is None


def test_all_stock_code_holders_become_entities_even_without_profile():
    corps, _, ents = _entities()
    holders = {r["corp_code"] for r in corps if r["stock_code"]}
    assert holders <= set(ents)
    e = ents["00900006"]  # 개황 없음
    assert e.stock_code == "900006" and e.market == "UNKNOWN" and e.evidence_ids == []


def test_entity_fields_and_evidence_link():
    _, profs, ents = _entities()
    e = ents["00900001"]
    assert e.kind == "ORG" and e.entity_id == "00900001"
    assert e.induty_code == "264" and e.corp_reg_no and e.biz_reg_no
    assert e.name_en == "V00900001"
    ev = cm.build_evidence(profs[0])
    assert e.evidence_ids == [ev.evidence_id]
    assert ev.source_type == "DART_API" and ev.api_endpoint == "company"
    assert ev.filer_id == "00900001" and "crtfc_key" not in (ev.url or "")


def test_run_outputs_and_stats(tmp_path):
    stats = cm.run(FakeClient(), tmp_path, listed_only=True)
    assert stats["corp_codes_total"] == 6 and stats["with_stock_code"] == 5
    assert stats["entities"] == 5 and stats["evidence"] == 4
    assert stats["listed_entity_ratio"] == 1.0
    assert stats["entities_by_market"] == {"KOSPI": 1, "KOSDAQ": 1, "KONEX": 1, "UNKNOWN": 2}
    assert len(stats["profile_failures"]) == 1
    ents = list(read_jsonl(tmp_path / cm.ENTITIES_REL, Entity))
    evs = list(read_jsonl(tmp_path / cm.EVIDENCE_REL, Evidence))
    assert len(ents) == 5 and len(evs) == 4
    ev_ids = {e.evidence_id for e in evs}
    assert all(i in ev_ids for e in ents for i in e.evidence_ids)
    assert all(e.filer_id for e in evs)


def test_run_all_includes_unlisted(tmp_path):
    stats = cm.run(FakeClient(), tmp_path, listed_only=False)
    assert stats["entities"] == 6


def test_deterministic_rerun(tmp_path):
    cm.run(FakeClient(), tmp_path / "a")
    cm.run(FakeClient(), tmp_path / "b")
    for rel in (cm.ENTITIES_REL, cm.EVIDENCE_REL):
        assert (tmp_path / "a" / rel).read_bytes() == (tmp_path / "b" / rel).read_bytes()


def test_incremental_uses_client_cache(tmp_path):
    """실제 DartClient 캐시: 재실행 시 네트워크 0회."""
    st = Settings(_env_file=None, dart_api_key="K-test-0000", data_dir=tmp_path / "data")
    with respx.mock(assert_all_called=False) as m:
        zroute = m.get("https://opendart.fss.or.kr/api/corpCode.xml").mock(
            return_value=httpx.Response(200, content=_zip_bytes()))
        croute = m.get("https://opendart.fss.or.kr/api/company.json").mock(
            side_effect=lambda req: httpx.Response(200, content=_company_body(req.url.params["corp_code"])))
        for _ in range(2):
            with DartClient(st, tmp_path / "raw", min_interval_s=0, sleep=lambda s: None) as client:
                cm.run(client, st.data_dir)
        assert zroute.call_count == 1
        assert croute.call_count == 5  # 상장 5건, 2회차는 캐시


def test_cli_main_runs(tmp_path, monkeypatch, capsys):
    st = Settings(_env_file=None, dart_api_key="K-test-0000", data_dir=tmp_path)
    monkeypatch.setattr(cm, "get_settings", lambda: st)
    monkeypatch.setattr(cm, "DartClient", lambda *a, **k: FakeClient())
    assert cm.main(["--listed-only"]) == 0
    assert "entities: 5" in capsys.readouterr().out
    assert (tmp_path / cm.ENTITIES_REL).exists()


def test_transient_permission_error_retried(monkeypatch):
    monkeypatch.setattr(cm.time, "sleep", lambda s: None)
    c = FakeClient()
    orig = c.get_json
    state = {"n": 0}

    def flaky(endpoint, params, use_cache=True):
        state["n"] += 1
        if state["n"] <= 2:
            raise PermissionError("locked")
        return orig(endpoint, params)

    c.get_json = flaky
    profs = list(cm.fetch_company_profiles(c, ["00900001"]))
    assert len(profs) == 1 and state["n"] == 3
