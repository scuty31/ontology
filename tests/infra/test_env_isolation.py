"""루트 conftest autouse 격리 확인 (F-32): 테스트는 프로젝트 .env·비밀 환경변수를 읽지 않는다."""
from __future__ import annotations

import os

import pytest

SECRET_NAMES = ("DART_API_KEY", "ANTHROPIC_API_KEY", "NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD")


def test_secret_env_vars_removed_and_env_file_disabled():
    for name in SECRET_NAMES:
        assert name not in os.environ, name
    assert os.environ.get("KGRAPH_ENV_FILE") == ""


def test_settings_do_not_read_project_dotenv():
    cfg = pytest.importorskip("kgraph.common.config")
    # cwd = 프로젝트 루트. 기본 env_file(".env")로 직접 생성해도 프로젝트 .env를 읽지 않아야 한다.
    for s in (cfg.get_settings(), cfg.Settings()):
        assert s.dart_api_key is None
        assert s.anthropic_api_key is None
        assert s.neo4j_uri is None
        assert s.neo4j_user is None
        assert s.neo4j_password is None


def test_explicit_env_file_still_works(tmp_path):
    """격리는 기본값만 바꾼다. 테스트가 명시한 env 파일은 읽힌다."""
    cfg = pytest.importorskip("kgraph.common.config")
    f = tmp_path / "t.env"
    f.write_text("NEO4J_URI=bolt://example:1\n", encoding="utf-8")
    assert cfg.Settings(_env_file=f).neo4j_uri == "bolt://example:1"


@pytest.mark.live
def test_live_marker_opts_out_of_isolation():
    """live 테스트는 격리 제외: 기본 env_file 설정이 살아 있어 get_settings()가 .env를 읽을 수 있다.
    (DART를 호출하지 않으므로 `-m live tests/infra`로 비용 없이 확인 가능)"""
    cfg = pytest.importorskip("kgraph.common.config")
    assert cfg.Settings.model_config.get("env_file") == cfg.DEFAULT_ENV_FILE
    assert os.environ.get(cfg.ENV_FILE_VAR) != ""
