"""T-31b G2: find_corpcode_zip 가 메타 ISO 시각과 mtime 을 같은 단위(UTC epoch)로 비교한다."""
import json
import os
from datetime import datetime, timezone

from kgraph.resolve.directory import CORPCODE_SUBDIR, find_corpcode_zip


def _mk(d, name, meta_iso=None, mtime_iso=None):
    z = d / f"{name}.zip"
    z.write_bytes(b"x")
    if meta_iso is not None:
        z.with_suffix(".meta.json").write_text(json.dumps({"requested_at": meta_iso}), encoding="utf-8")
    if mtime_iso is not None:
        ts = datetime.fromisoformat(mtime_iso).replace(tzinfo=timezone.utc).timestamp()
        os.utime(z, (ts, ts))
    return z


def _dir(tmp_path):
    d = tmp_path / CORPCODE_SUBDIR
    d.mkdir(parents=True)
    return d


def test_meta_2020_loses_to_no_meta_2026(tmp_path):
    d = _dir(tmp_path)
    _mk(d, "a", meta_iso="2020-01-01T00:00:00+00:00")
    b = _mk(d, "b", mtime_iso="2026-12-01T00:00:00")
    assert find_corpcode_zip(tmp_path) == b


def test_both_with_meta(tmp_path):
    d = _dir(tmp_path)
    _mk(d, "a", meta_iso="2026-12-01T14:23:09.988052+00:00")
    # +09:00 표기로 더 이른 순간(2026-11-30 15:00Z)
    _mk(d, "b", meta_iso="2026-12-01T00:00:00+09:00")
    assert find_corpcode_zip(tmp_path).name == "a.zip"


def test_both_without_meta_uses_mtime(tmp_path):
    d = _dir(tmp_path)
    _mk(d, "a", mtime_iso="2026-01-01T00:00:00")
    b = _mk(d, "b", mtime_iso="2026-06-01T00:00:00")
    assert find_corpcode_zip(tmp_path) == b


def test_broken_meta_falls_back_to_mtime(tmp_path):
    d = _dir(tmp_path)
    a = _mk(d, "a", meta_iso="not-a-date", mtime_iso="2026-12-01T00:00:00")
    _mk(d, "b", meta_iso="2020-01-01T00:00:00+00:00")
    assert find_corpcode_zip(tmp_path) == a
