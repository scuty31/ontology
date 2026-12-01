"""tests/common 공통: 실제 .env와 환경 비밀값을 읽지 않도록 격리한다."""
from __future__ import annotations

import pytest

from kgraph.common.config import ENV_FILE_VAR, get_settings

_ENV_NAMES = [
    "DART_API_KEY", "ANTHROPIC_API_KEY", "NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD",
    "DATA_DIR", ENV_FILE_VAR,
]


@pytest.fixture(autouse=True)
def _isolated_env(monkeypatch, tmp_path):
    for name in _ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.chdir(tmp_path)  # 기본 ".env" 상대경로가 프로젝트 .env를 가리키지 않게
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
