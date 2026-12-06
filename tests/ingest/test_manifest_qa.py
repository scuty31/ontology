"""T-52 QA 보강: 키 마스킹 경계, CacheOnlyClient CACHE_MISS, --corp partial, 빈 입력. 모의 객체·임시 경로만, DART·.env 미사용."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from kgraph.common import config as cfg
from kgraph.common.config import Settings
from kgraph.ingest.dart import manifest as mf
from kgraph.ingest.dart import ownership as ow
from kgraph.ingest.dart.errors import DartApiError
from kgraph.ingest.dart.ownership import (
    EP_INVESTMENT, EP_MAJOR, CacheOnlyClient, HolderRoleMap, ShareClassMap, collect_ownership,
)

CFG = Path(__file__).resolve().parents[2] / "config"
FAKEKEY = "ABCDEFGHIJ0123456789abcdefghij0123456789"   # 가짜 40자
MAPS = lambda: {"share_class_map": ShareClassMap.load(CFG / "share_class_map.yaml"),   # noqa: E731
                "holder_role_map": HolderRoleMap.load(CFG / "holder_role_map.yaml")}


@pytest.mark.parametrize("raw", [
    f"X https://opendart.fss.or.kr/api/a.json?crtfc_key={FAKEKEY}&corp_code=1",
    f"crtfc_key={FAKEKEY}",
    f"a crtfc_key={FAKEKEY} b",
    f"'crtfc_key={FAKEKEY}'",
])
def test_safe_msg_masks_key_value(raw):
    out = ow._safe_msg(raw)
    assert FAKEKEY not in out and "crtfc_key=***" in out


def test_safe_msg_truncates_300_after_masking():
    out = ow._safe_msg("crtfc_key=" + FAKEKEY + "&" + "x" * 1000)
    assert len(out) <= 300 and FAKEKEY not in out


class _Leaky:
    """DartApiError 메시지에 키가 든 URL 을 싣는 클라이언트(기존 meta.error 노출 경로 재현)."""
    last_call = None

    def get_json(self, endpoint, params, use_cache=True):
        raise DartApiError(f"GET https://x/{endpoint}.json?crtfc_key={FAKEKEY}&corp_code=C1 failed")


def test_meta_error_field_and_manifest_have_no_key(tmp_path):
    out = tmp_path / "o"
    collect_ownership(_Leaky(), ["C1"], 2025, out, **MAPS())
    parts = out / "ownership_2025.parts"
    for p in parts.rglob("*"):
        if p.is_file():
            assert FAKEKEY not in p.read_text(encoding="utf-8")
    uni = [{"entity_id": "C1", "stock_code": "000001", "market": "KOSPI"}]
    rows = list(mf.build_manifest(parts, uni, {"C1"}, 2025, target_set_id="t"))
    assert [r.status for r in rows] == ["FAILED", "FAILED"]
    assert all(FAKEKEY not in r.model_dump_json() for r in rows)


def test_cache_only_client_cache_miss_sets_last_call(tmp_path):
    c = CacheOnlyClient(tmp_path)
    with pytest.raises(DartApiError):
        c.get_json(EP_MAJOR, {"corp_code": "C1", "bsns_year": 2025, "reprt_code": "11011"})
    lc = c.last_call
    assert lc.error_kind == "CACHE_MISS" and lc.from_cache is True and lc.attempts == 0 and c.calls == 0


def test_build_manifest_empty_universe_and_empty_targets(tmp_path):
    assert list(mf.build_manifest(tmp_path, [], set(), 2025, target_set_id="t")) == []
    uni = [{"entity_id": "C1", "stock_code": "000001", "market": "KOSPI"}]
    rows = list(mf.build_manifest(tmp_path, uni, set(), 2025, target_set_id="t"))
    assert [r.status for r in rows] == ["NOT_TARGET", "NOT_TARGET"] and all(r.attempts == 0 for r in rows)


def test_write_manifest_empty_rows(tmp_path):
    m, s = mf.write_manifest([], tmp_path, 2025, {"target_set_id": "t"})
    assert m.read_text(encoding="utf-8") == "" and json.loads(s.read_text(encoding="utf-8"))["rows"] == 0


def test_target_set_id_variants():
    md5 = "1ed68c03a4a06a98ca654d98562eb7fd"
    assert ow.target_set_id(md5, None, None) == "stock_code_all@1ed68c03"
    assert ow.target_set_id(md5, {"KOSPI", "KOSDAQ", "KONEX"}, None) == "markets_YKN@1ed68c03"
    assert ow.target_set_id(md5, {"KOSPI"}, None).startswith("markets_KOSPI@")
    assert ow.target_set_id(md5, None, ["C1"]).startswith("corps_subset@")


def test_corp_run_writes_partial_manifest_to_given_dir_only(tmp_path, monkeypatch):
    """--corp 실행은 partial=true. --manifest-dir 로 분리하면 공식 경로가 건드려지지 않는다."""
    data = tmp_path / "data"
    ent = data / "normalized" / "entities"
    ent.mkdir(parents=True)
    (ent / "dart_master.jsonl").write_text(json.dumps(
        {"entity_id": "C1", "corp_code": "C1", "stock_code": "000001", "market": "KOSPI"}) + "\n", encoding="utf-8")
    monkeypatch.setattr(cfg, "get_settings", lambda: Settings(_env_file=None, data_dir=data))
    # 캐시 없음 -> CACHE_MISS 로 FAILED 행
    rc = ow.main(["--year", "2025", "--from-cache", "--corp", "C1", "--manifest-dir", str(tmp_path / "mf"),
                  "--out-dir", str(tmp_path / "out")])
    assert rc == 0
    s = json.loads((tmp_path / "mf" / "ownership_2025.manifest_summary.json").read_text(encoding="utf-8"))
    assert s["partial"] is True and s["target_set_id"].startswith("corps_subset@")
    assert not (data / "normalized" / "manifests").exists()
    rows = [json.loads(x) for x in (tmp_path / "mf" / "ownership_2025.manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    assert {r["status"] for r in rows} == {"FAILED"} and {r["error_kind"] for r in rows} == {"CACHE_MISS"}
