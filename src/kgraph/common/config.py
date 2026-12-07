"""설정 로딩 (F-00). 비밀값은 SecretStr이라 repr/str/로그에 노출되지 않는다.

- 환경변수 또는 .env(프로젝트 루트에서 실행 시 ./.env)에서 읽는다. 환경변수가 우선.
- 테스트는 실제 .env를 읽지 않도록 `Settings(_env_file=None, ...)` 로 직접 생성하거나
  `get_settings(env_file=None)` / 환경변수 `KGRAPH_ENV_FILE`(빈 값이면 .env 미사용)을 쓴다.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_ENV_FILE = ".env"
ENV_FILE_VAR = "KGRAPH_ENV_FILE"


class MissingSettingError(RuntimeError):
    """필수 설정(환경변수) 누락. 메시지에는 변수 이름만 포함."""


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=DEFAULT_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,   # 검증 오류 메시지에 입력값(비밀) 비노출
    )

    dart_api_key: SecretStr | None = None       # env DART_API_KEY
    anthropic_api_key: SecretStr | None = None   # env ANTHROPIC_API_KEY
    data_api_key: SecretStr | None = None        # env DATA_API_KEY (data.go.kr 공정위 OpenAPI)
    neo4j_uri: str | None = None                # env NEO4J_URI
    neo4j_user: str | None = None               # env NEO4J_USER
    neo4j_password: SecretStr | None = None     # env NEO4J_PASSWORD
    data_dir: Path = Path("data")                # env DATA_DIR

    def require(self, *fields: str) -> None:
        """지정 필드가 None/빈 문자열이면 MissingSettingError. 메시지에는 환경변수 이름만 넣는다."""
        missing = []
        for name in fields:
            if name not in type(self).model_fields:
                raise ValueError(f"unknown setting: {name}")
            value = getattr(self, name)
            if isinstance(value, SecretStr):
                value = value.get_secret_value()
            if value is None or (isinstance(value, str) and not value.strip()):
                missing.append(name.upper())
        if missing:
            raise MissingSettingError("missing settings: " + ", ".join(missing))


_UNSET = object()


@lru_cache(maxsize=8)
def _load(env_file: str | None) -> Settings:
    return Settings(_env_file=env_file)  # type: ignore[call-arg]


def get_settings(env_file: str | os.PathLike | None | object = _UNSET) -> Settings:
    """Settings를 캐시해 반환한다.

    env_file 미지정: 환경변수 KGRAPH_ENV_FILE(없으면 ".env"). 빈 문자열/None이면 .env를 읽지 않는다.
    테스트에서 값을 바꾼 뒤에는 `get_settings.cache_clear()`.
    """
    if env_file is _UNSET:
        env_file = os.environ.get(ENV_FILE_VAR, DEFAULT_ENV_FILE)
    path = str(env_file) if env_file else None
    return _load(path)


get_settings.cache_clear = _load.cache_clear  # type: ignore[attr-defined]
