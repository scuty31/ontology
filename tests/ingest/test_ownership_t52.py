"""T-52 R4: --daily-cap(DAILY_CAP 중단·재개)·--dry-run(네트워크 0). 모의 transport·임시 경로만 사용, DART·.env 미사용."""
from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from kgraph.common import config as cfg
from kgraph.common.config import Settings
from kgraph.ingest.dart import manifest as mf
from kgraph.ingest.dart import ownership as ow
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.ownership import EP_INVESTMENT, EP_MAJOR, HolderRoleMap, ShareClassMap, collect_ownership

CFG = Path(__file__).resolve().parents[2] / "config"
KEY = "SECRETKEY-t52b-do-not-leak"
MAPS = lambda: {"share_class_map": ShareClassMap.load(CFG / "share_class_map.yaml"),   # noqa: E731
                "holder_role_map": HolderRoleMap.load(CFG / "holder_role_map.yaml")}


def _handler(counter):
    def h(request):
        counter["n"] += 1
        cc = request.url.params["corp_code"]
        if request.url.path.endswith("hyslrSttus.json"):
            row = {"rcept_no": "20260315000001", "corp_name": "T", "nm": "홍길동", "relate": "본인", "stock_knd": "보통주",
                   "trmend_posesn_stock_co": "1", "trmend_posesn_stock_qota_rt": "10", "stlm_dt": "2025-12-31"}
        else:
            row = {"rcept_no": "20260315000001", "corp_name": "T", "inv_prm": "X(주)", "trmend_blce_qy": "1",
                   "trmend_blce_qota_rt": "1", "trmend_blce_acntbk_amount": "1", "stlm_dt": "2025-12-31"}
        return httpx.Response(200, json={"status": "000", "list": [{**row, "corp_code": cc}]})
    return h


def _client(tmp_path, counter, cap):
    s = Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")
    return DartClient(s, tmp_path / "raw", daily_limit=cap, min_interval_s=0, sleep=lambda _s: None,
                      transport=httpx.MockTransport(_handler(counter)), usage_path=tmp_path / "usage.json")


def test_daily_cap_stops_keeps_progress_and_resume_completes(tmp_path):
    corps = ["C1", "C2", "C3"]
    uni = [{"entity_id": c, "stock_code": "000001", "market": "KOSPI"} for c in corps]
    out = tmp_path / "out"
    n = {"n": 0}
    # 상한 3: C1(2회) 완료, C2 hyslr 1회 후 상한 도달
    rep = collect_ownership(_client(tmp_path, n, 3), corps, 2025, out, **MAPS())
    assert rep["interrupted"] and rep["pending"] == 2 and n["n"] == 3
    parts = out / "ownership_2025.parts"
    assert (parts / "C1.meta.json").exists() and not (out / "ownership_2025.jsonl").exists()
    rows = {(r.corp_code, r.endpoint): r for r in
            mf.build_manifest(parts, uni, set(corps), 2025, target_set_id="t")}
    assert len(rows) == 6 and rows[("C1", EP_MAJOR)].status == "OK"
    for c in ("C2", "C3"):
        for ep in (EP_MAJOR, EP_INVESTMENT):
            assert rows[(c, ep)].status == "FAILED" and rows[(c, ep)].error_kind == "DAILY_CAP"
    # 재실행(상한 상향·같은 usage 파일)으로 이어서 완주. C2 hyslr 는 캐시 적중이라 네트워크 요청이 늘지 않는다.
    rep2 = collect_ownership(_client(tmp_path, n, 100), corps, 2025, out, **MAPS())
    assert not rep2["interrupted"] and rep2["pending"] == 0 and (out / "ownership_2025.jsonl").exists()
    assert n["n"] == 6
    rows = list(mf.build_manifest(parts, uni, set(corps), 2025, target_set_id="t"))
    assert all(r.status == "OK" for r in rows) and not (parts / ow.INTERRUPT_FILE).exists()


def test_dry_run_makes_no_network_and_writes_nothing(tmp_path, monkeypatch, capsys):
    data = tmp_path / "data"
    ent = data / "normalized" / "entities"
    ent.mkdir(parents=True)
    (ent / "dart_master.jsonl").write_text("".join(json.dumps(
        {"entity_id": c, "stock_code": "000001", "market": m}) + "\n" for c, m in
        (("C1", "KOSPI"), ("C2", "UNKNOWN"))), encoding="utf-8")
    monkeypatch.setattr(cfg, "get_settings", lambda: Settings(_env_file=None, data_dir=data))
    def boom(*a, **k):
        raise AssertionError("network/client must not be used in --dry-run")
    monkeypatch.setattr(httpx.Client, "send", boom)
    monkeypatch.setattr("kgraph.ingest.dart.client.DartClient.__init__", boom)
    before = sorted(p.relative_to(data).as_posix() for p in data.rglob("*"))
    assert ow.main(["--year", "2025", "--dry-run", "--daily-cap", "10"]) == 0
    plan = json.loads(capsys.readouterr().out)
    assert plan["targets"] == 2 and plan["universe"] == 2 and plan["network_calls_upper_bound"] == 4
    assert plan["cap_remaining"] == 10 and plan["target_set_id"].startswith("stock_code_all@")
    assert sorted(p.relative_to(data).as_posix() for p in data.rglob("*")) == before
