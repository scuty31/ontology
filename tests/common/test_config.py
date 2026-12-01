from __future__ import annotations

import logging
from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from kgraph.common.config import MissingSettingError, Settings, get_settings

DART = "dart-secret-AAAA1111"
CLAUDE = "claude-secret-BBBB2222"
NEO = "neo-secret-CCCC3333"


def _settings(**kw):
    base = dict(dart_api_key=DART, anthropic_api_key=CLAUDE, neo4j_uri="bolt://x:7687",
                neo4j_user="neo4j", neo4j_password=NEO)
    base.update(kw)
    return Settings(_env_file=None, **base)


def test_repr_str_and_dump_hide_secrets():
    s = _settings()
    for text in (repr(s), str(s), f"{s}", s.model_dump_json(), str(s.model_dump())):
        for secret in (DART, CLAUDE, NEO):
            assert secret not in text
    assert s.dart_api_key.get_secret_value() == DART
    assert isinstance(s.neo4j_password, SecretStr)


def test_log_message_hides_secrets(caplog):
    s = _settings()
    with caplog.at_level(logging.INFO):
        logging.getLogger("t").info("settings=%s %r", s, s)
    assert DART not in caplog.text and NEO not in caplog.text and CLAUDE not in caplog.text


def test_defaults():
    s = _settings(anthropic_api_key=None)
    assert s.anthropic_api_key is None
    assert s.data_dir == Path("data")


def test_reads_environment(monkeypatch):
    monkeypatch.setenv("DART_API_KEY", DART)
    monkeypatch.setenv("NEO4J_URI", "bolt://e:7687")
    monkeypatch.setenv("NEO4J_USER", "u")
    monkeypatch.setenv("NEO4J_PASSWORD", NEO)
    monkeypatch.setenv("DATA_DIR", "somewhere")
    s = Settings(_env_file=None)
    assert s.dart_api_key.get_secret_value() == DART
    assert s.neo4j_uri == "bolt://e:7687" and s.data_dir == Path("somewhere")
    assert s.anthropic_api_key is None


def test_missing_values_allowed_at_load():
    s = Settings(_env_file=None)
    assert s.dart_api_key is None and s.neo4j_uri is None and s.neo4j_password is None


def test_require_ok():
    _settings().require("dart_api_key", "neo4j_uri", "neo4j_user", "neo4j_password")


def test_require_missing_and_empty_names_only():
    s = Settings(_env_file=None, neo4j_uri="", neo4j_password="pw-secret-ZZZ")
    with pytest.raises(MissingSettingError) as ei:
        s.require("dart_api_key", "neo4j_uri", "neo4j_password")
    msg = str(ei.value)
    assert "DART_API_KEY" in msg and "NEO4J_URI" in msg
    assert "NEO4J_PASSWORD" not in msg and "pw-secret-ZZZ" not in msg
    assert isinstance(ei.value, RuntimeError)


def test_validation_error_hides_input_value():
    with pytest.raises(ValidationError) as ei:
        Settings(_env_file=None, dart_api_key=["leak-SECRET-123"])
    assert "leak-SECRET-123" not in str(ei.value)


def test_dotenv_file_loaded_with_extra_keys_ignored(tmp_path):
    env = tmp_path / "t.env"
    env.write_text(
        f"DART_API_KEY={DART}\nNEO4J_URI=bolt://f:7687\nNEO4J_USER=u\nNEO4J_PASSWORD={NEO}\nUNRELATED=1\n",
        encoding="utf-8")
    s = Settings(_env_file=env)
    assert s.dart_api_key.get_secret_value() == DART
    assert DART not in repr(s)


def test_default_env_file_is_cwd_dotenv_not_project():
    """conftest가 cwd를 tmp로 옮기므로 기본 '.env'는 실제 프로젝트 .env를 읽지 않는다."""
    assert not (Path.cwd() / ".env").exists()
    assert Settings().dart_api_key is None


def test_get_settings_uses_env_file_and_caches(tmp_path, monkeypatch):
    env = tmp_path / "x.env"
    env.write_text(f"DART_API_KEY={DART}\nNEO4J_URI=u\nNEO4J_USER=n\nNEO4J_PASSWORD={NEO}\n",
                   encoding="utf-8")
    monkeypatch.setenv("KGRAPH_ENV_FILE", str(env))
    a = get_settings()
    assert a is get_settings()
    assert a.dart_api_key.get_secret_value() == DART


def test_get_settings_env_file_none_ignores_dotenv(tmp_path):
    (tmp_path / ".env").write_text(
        f"DART_API_KEY={DART}\nNEO4J_URI=u\nNEO4J_USER=n\nNEO4J_PASSWORD={NEO}\n", encoding="utf-8")
    assert get_settings(env_file=None).dart_api_key is None
    assert get_settings(env_file=tmp_path / ".env").neo4j_uri == "u"
