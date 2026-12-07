"""T-62 U1: Settings.data_api_key (env DATA_API_KEY) 로딩·require·비노출."""
from __future__ import annotations

import pytest

from kgraph.common.config import MissingSettingError, Settings

FAKE = "FAKE-data-KEY-0000"


def test_env_loads_value(monkeypatch):
    monkeypatch.setenv("DATA_API_KEY", FAKE)
    s = Settings(_env_file=None)
    assert s.data_api_key.get_secret_value() == FAKE


def test_unset_is_none(monkeypatch):
    monkeypatch.delenv("DATA_API_KEY", raising=False)
    assert Settings(_env_file=None).data_api_key is None


def test_require_message_is_name_only(monkeypatch):
    monkeypatch.delenv("DATA_API_KEY", raising=False)
    with pytest.raises(MissingSettingError) as ei:
        Settings(_env_file=None).require("data_api_key")
    assert str(ei.value) == "missing settings: DATA_API_KEY"


def test_require_ok_when_set():
    Settings(_env_file=None, data_api_key=FAKE).require("data_api_key")


def test_secret_not_exposed():
    s = Settings(_env_file=None, data_api_key=FAKE)
    for text in (repr(s), str(s), str(s.model_dump()), s.model_dump_json()):
        assert FAKE not in text
