"""corpCode 전체 이름표(약 12만 법인) -> 해소 후보 Entity.

근거: F-02는 --listed-only로 상장 관련 4,023개만 Entity로 만든다. 타법인출자 상대방의 다수는 비상장 계열사·SPC이고
이들 중 상당수는 외감·공시 대상이라 corpCode에 있다. 이미 받아 둔 corpCode ZIP 캐시(data/raw/dart/corpCode/)를
읽기만 하므로 DART 호출이 없다. 파싱·Entity 생성은 F-02 함수(fetch_corp_codes/build_entities)를 그대로 써서
F-02가 비상장까지 적재했을 때와 같은 Entity가 나오게 한다.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from kgraph.common.models import Entity
from kgraph.ingest.dart.corp_master import build_entities, fetch_corp_codes

CORPCODE_SUBDIR = Path("raw/dart/corpCode")


class _CachedZip:
    """fetch_corp_codes 가 기대하는 client.get_binary 를 캐시 파일로 대신한다(네트워크 없음)."""

    def __init__(self, path: Path):
        self.path = Path(path)

    def get_binary(self, endpoint: str, params: dict) -> bytes:   # noqa: ARG002
        return self.path.read_bytes()


def find_corpcode_zip(data_dir: Path) -> Path | None:
    """data_dir/raw/dart/corpCode/*.zip 중 가장 최근 것(메타 requested_at, 없으면 수정 시각)."""
    d = Path(data_dir) / CORPCODE_SUBDIR
    zips = sorted(d.glob("*.zip")) if d.is_dir() else []
    if not zips:
        return None

    def _when(p: Path) -> float:
        """UTC epoch 초. 메타 requested_at(ISO, tz 없으면 UTC로 간주) 우선, 없거나 깨지면 mtime."""
        meta = p.with_suffix(".meta.json")
        if meta.exists():
            try:
                raw = json.loads(meta.read_text(encoding="utf-8")).get("requested_at")
                if raw:
                    dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    return dt.timestamp()
            except (OSError, ValueError, AttributeError):
                pass
        return p.stat().st_mtime

    return max(zips, key=lambda p: (_when(p), p.name))


def load_corpcode_directory(zip_path: Path) -> list[Entity]:
    rows = fetch_corp_codes(_CachedZip(zip_path))       # type: ignore[arg-type]
    return list(build_entities(rows, []))
