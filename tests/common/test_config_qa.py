"""QA(T-04): Settings 비밀값 비노출(repr/str/dump/예외/로그/pickle) + .env 격리."""
from __future__ import annotations

import copy
import logging
import pickle
from pathlib import Path

import pytest
from pydantic import ValidationError

from kgraph.common.config import MissingSettingError, Settings, get_settings

DART = "QA-dart-KEY-7F3A91"
CLAUDE = "QA-claude-KEY-5C2B88"
NEO = "QA-neo-PW-9D4E10"
SECRETS = (DART, CLAUDE, NEO)
ROOT = Path(__file__).resolve().parents[2]


def _s(**kw):
    base = dict(dart_api_key=DART, anthropic_api_key=CLAUDE, neo4j_uri="bolt://x:7687",
                neo4j_user="neo4j", neo4j_password=NEO)
    base.update(kw)
    return Settings(_env_file=None, **base)


def _assert_clean(text: str):
    for s in SECRETS:
        assert s not in text


def test_all_string_views_hide_secrets():
    s = _s()
    views = [repr(s), str(s), f"{s!r}", format(s), s.model_dump_json(), str(s.model_dump()),
             repr(s.model_dump()), str(s.model_dump(mode="json")), repr(s.dart_api_key),
             str(s.neo4j_password), str(s.anthropic_api_key), repr(type(s).model_fields),
             str(s.__dict__), str(s.model_copy()), repr(list(s)), str(dict(s))]
    for v in views:
        _assert_clean(v)
    assert "**********" in repr(s)


def test_get_secret_value_is_only_access_path():
    s = _s()
    assert s.dart_api_key.get_secret_value() == DART
    assert s.neo4j_password.get_secret_value() == NEO
    assert s.anthropic_api_key.get_secret_value() == CLAUDE


def test_logging_variants_hide_secrets(caplog):
    s = _s()
    lg = logging.getLogger("qa.cfg")
    with caplog.at_level(logging.DEBUG):
        lg.info("%s", s)
        lg.info("%r", s)
        lg.info("cfg=%s", s.model_dump())
        lg.info(f"{s}")
        try:
            raise RuntimeError(f"failed with {s!r}")
        except RuntimeError:
            lg.exception("boom %s", s)
    _assert_clean(caplog.text)


def test_partial_settings_construct_and_require_message_has_no_secret():
    """D-45: 일부만 제공해도 생성되고, require() 예외는 변수 이름만 담는다(제공된 값 비노출)."""
    s = Settings(_env_file=None, dart_api_key=DART, neo4j_password=NEO)
    assert s.neo4j_uri is None and s.neo4j_user is None
    with pytest.raises(MissingSettingError) as ei:
        s.require("dart_api_key", "neo4j_uri", "neo4j_user", "neo4j_password")
    msg = str(ei.value)
    _assert_clean(msg)
    _assert_clean(repr(ei.value))
    assert "NEO4J_URI" in msg and "NEO4J_USER" in msg
    assert "DART_API_KEY" not in msg and "NEO4J_PASSWORD" not in msg  # 있는 항목은 언급 안 함


def test_invalid_type_error_does_not_echo_secret():
    """잘못된 타입의 비밀값 입력 시 pydantic 예외 메시지(input_value)에 값이 실리는지 확인."""
    secret_like = 123456789  # 문자열이 아닌 입력
    with pytest.raises(ValidationError) as ei:
        Settings(_env_file=None, dart_api_key=secret_like, neo4j_uri="u", neo4j_user="n", neo4j_password=NEO)
    msg = str(ei.value)
    assert NEO not in msg
    # 참고: 비밀 후보 값(잘못된 타입)이 input_value로 노출된다면 이슈로 기록
    assert str(secret_like) not in msg, "ValidationError가 비밀 필드 입력값을 echo 함"


def test_dotenv_partial_then_require_does_not_leak(tmp_path):
    env = tmp_path / "bad.env"
    env.write_text("DART_API_KEY=" + DART + chr(10) + "NEO4J_PASSWORD=" + NEO + chr(10), encoding="utf-8")
    s = Settings(_env_file=env)
    with pytest.raises(MissingSettingError) as ei:
        s.require("neo4j_uri", "neo4j_user")
    _assert_clean(str(ei.value))
    _assert_clean(repr(s))


def test_wrong_type_validation_error_hides_input():
    with pytest.raises(ValidationError) as ei:
        Settings(_env_file=None, dart_api_key=123456789, neo4j_password=NEO, neo4j_uri=987654321)
    _assert_clean(str(ei.value))
    assert "123456789" not in str(ei.value) and "987654321" not in str(ei.value)


def test_copy_and_pickle_keep_secret_masked():
    s = _s()
    _assert_clean(repr(copy.deepcopy(s)))
    s2 = pickle.loads(pickle.dumps(s))
    assert s2.dart_api_key.get_secret_value() == DART
    _assert_clean(repr(s2))


def test_env_var_names_exact(monkeypatch):
    for k, v in dict(DART_API_KEY=DART, ANTHROPIC_API_KEY=CLAUDE, NEO4J_URI="bolt://e",
                     NEO4J_USER="u", NEO4J_PASSWORD=NEO).items():
        monkeypatch.setenv(k, v)
    s = Settings(_env_file=None)
    assert s.anthropic_api_key.get_secret_value() == CLAUDE
    assert s.data_dir == Path("data")


def test_env_var_overrides_dotenv(tmp_path, monkeypatch):
    env = tmp_path / "e.env"
    env.write_text(f"DART_API_KEY=from-file\nNEO4J_URI=u\nNEO4J_USER=n\nNEO4J_PASSWORD={NEO}\n", encoding="utf-8")
    monkeypatch.setenv("DART_API_KEY", DART)
    assert Settings(_env_file=env).dart_api_key.get_secret_value() == DART


def test_empty_kgraph_env_file_disables_dotenv(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(
        chr(10).join(["DART_API_KEY=" + DART, "NEO4J_URI=u", "NEO4J_USER=n", "NEO4J_PASSWORD=" + NEO, ""]),
        encoding="utf-8")
    monkeypatch.setenv("KGRAPH_ENV_FILE", "")
    get_settings.cache_clear()
    s = get_settings()
    assert s.dart_api_key is None and s.neo4j_uri is None and s.neo4j_password is None


def test_get_settings_cache_clear_reloads(tmp_path, monkeypatch):
    f = tmp_path / "c.env"
    f.write_text(f"DART_API_KEY={DART}\nNEO4J_URI=one\nNEO4J_USER=n\nNEO4J_PASSWORD={NEO}\n", encoding="utf-8")
    monkeypatch.setenv("KGRAPH_ENV_FILE", str(f))
    assert get_settings().neo4j_uri == "one"
    f.write_text(f"DART_API_KEY={DART}\nNEO4J_URI=two\nNEO4J_USER=n\nNEO4J_PASSWORD={NEO}\n", encoding="utf-8")
    assert get_settings().neo4j_uri == "one"      # 캐시
    get_settings.cache_clear()
    assert get_settings().neo4j_uri == "two"


def test_cwd_is_isolated_from_project_env():
    """conftest 격리 확인: cwd가 프로젝트 루트가 아니며 기본 설정 로드 시 값이 모두 None이어야 한다."""
    assert Path.cwd().resolve() != ROOT
    s = Settings()
    assert s.dart_api_key is None and s.anthropic_api_key is None
    assert s.neo4j_uri is None and s.neo4j_user is None and s.neo4j_password is None


def test_env_example_has_names_only():
    lines = [l for l in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.lstrip().startswith("#")]
    names = {l.split("=", 1)[0].strip() for l in lines}
    assert names == {"DART_API_KEY", "ANTHROPIC_API_KEY", "NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD", "DATA_API_KEY"}
    for l in lines:
        assert l.split("=", 1)[1].strip() == "", f"값이 들어 있음: {l.split('=')[0]}"


# 40hex(DART 키 형태)는 잡되, 바로 뒤에 .json/.meta.json 이 붙은 캐시 파일 이름(요청 해시)만 예외
import re as _re
_SECRET_PAT = _re.compile(
    r"(crtfc_key\s*=\s*[0-9a-f]{20,}|sk-ant-[A-Za-z0-9_-]{10,}|\b[0-9a-f]{40}\b(?!(?:\.meta)?\.json\b))")


@pytest.mark.parametrize("text,hit", [
    ("data/raw/dart/list/" + "ab" * 20 + ".json", False),
    ("data/raw/dart/list/" + "ab" * 20 + ".meta.json", False),
    ("x " + "ab" * 20 + " y", True),
    ("crtfc_key=" + "ab" * 20, True),
    ("sk-ant-" + "api03-abcdefghij", True),
    ("commit " + "ab" * 20 + ".jsonx", True),
    ("short sha 1cc30e1", False),
])
def test_secret_pattern_units(text, hit):
    assert bool(_SECRET_PAT.search(text)) is hit


# ---- T-61a (D-226): tests/ 아래 *_sha1 필드 값 예외(좁게) + data.go.kr serviceKey 검출 ----
# 예외: 경로가 tests/ 아래 + 필드 이름 [a-z_]*sha1(key/token/secret/password 미포함) + 40hex 가 필드에 바로 붙음
_SHA1_FIELD_PAT = _re.compile(
    r"(?<![A-Za-z0-9_])([a-z_]*sha1)([\"']?\s*[:=]\s*[\"']?)[0-9a-f]{40}\b(?!(?:\.meta)?\.json\b)")
_SHA1_DENY = ("key", "token", "secret", "password")
_SERVICEKEY_PAT = _re.compile(r"servicekey[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9%+/=]{40,}", _re.IGNORECASE)


def _mask_sha1_fields(m):
    return "SHA1FIELD" if not any(w in m.group(1) for w in _SHA1_DENY) else m.group(0)


def _has_secret(rel_path: str, text: str) -> bool:
    """(상대 경로, 텍스트) -> 비밀값 적중 여부. 실제 스캔과 단위 사례가 같은 함수를 쓴다."""
    if rel_path.replace("\\", "/").startswith("tests/"):
        text = _SHA1_FIELD_PAT.sub(_mask_sha1_fields, text)
    return bool(_SECRET_PAT.search(text) or _SERVICEKEY_PAT.search(text))


_H = "0a" * 19 + "01"      # 가짜 40hex (코드로 조립)
_H2 = "1b" * 19 + "02"
_T = "tests/fixtures/x.jsonl"


@pytest.mark.parametrize("path,text,hit", [
    (_T, '{"source_text_sha1": "' + _H + '"}', False),
    (_T, '{"text_sha1": "' + _H + '"}', False),
    ("tests/a.yaml", "text_sha1: " + _H, False),
    ("tests/a.py", 'text_sha1="' + _H + '"', False),
    ("tests/a.py", 'text_sha1 = "' + _H + '"', False),
    (_T, "ServiceKey=a%2Bb%2Fc%3D", False),
    (_T, "x " + _H + " y", True),
    (_T, "crtfc_key=" + _H, True),
    (_T, '{"crtfc_key": "' + _H + '"}', True),
    (_T, '{"api_key_sha1": "' + _H + '"}', True),
    (_T, '{"source_text_sha1": "' + _H + '", "note": "' + _H2 + '"}', True),
    ("src/kgraph/a.py", '{"source_text_sha1": "' + _H + '"}', True),
    ("docs/a.md", '{"source_text_sha1": "' + _H + '"}', True),
    (_T, "serviceKey=" + "a%2B" * 14, True),
    (_T, 'serviceKey: "' + "Ab+/" * 22 + '=="', True),
    (_T, '{"source_text_sha1_note": "x ' + _H + '"}', True),
    (_T, '{"text_sha1": "' + _H + '.json"}', False),   # 기존 .json 파일명 예외는 유지
])
def test_secret_scan_units_sha1_and_servicekey(path, text, hit):
    assert _has_secret(path, text) is hit


def test_real_evidence_jsonl_line_allowed_and_key_detected(tmp_path):
    from datetime import date
    from kgraph.common.io import write_jsonl
    from kgraph.common.models import Evidence
    ev = Evidence(evidence_id="ev:fake0001", source_type="DART_DOC", rcept_no=None, report_name=None,
                  rcept_dt=None, bsns_year=None, api_endpoint=None, doc_locator=None, snippet=None,
                  url=None, section_id="sec:fake", source_text_sha1=_H)
    out = tmp_path / "ev.jsonl"
    assert write_jsonl(out, [ev]) == 1
    line = out.read_text(encoding="utf-8").strip()
    assert _H in line                                  # 실제 직렬화에 40hex 가 들어 있음
    assert _has_secret(_T, line) is False
    assert _has_secret(_T, line + ' {"crtfc_key": "' + _H2 + '"}') is True
    assert _has_secret("docs/ev.jsonl", line) is True


def test_no_secret_literals_in_src_and_tests():
    hits = []
    for base in (ROOT / "src", ROOT / "tests", ROOT / "docs"):
        for p in base.rglob("*"):
            if p.suffix in {".py", ".jsonl", ".md", ".yaml", ".yml", ".json"} and p.is_file():
                text = p.read_text(encoding="utf-8", errors="ignore")
                if _has_secret(p.relative_to(ROOT).as_posix(), text):
                    hits.append(p.relative_to(ROOT).as_posix())
    assert hits == [], hits


# ---- D-45: Optional 필드 + require() 경계값 ----
def test_all_secret_fields_default_none_and_data_dir_default():
    s = Settings(_env_file=None)
    assert (s.dart_api_key, s.anthropic_api_key, s.neo4j_uri, s.neo4j_user, s.neo4j_password) == (None,) * 5
    assert s.data_dir == Path("data")


def test_require_passes_when_all_present_and_no_args():
    s = _s()
    s.require("dart_api_key", "neo4j_uri", "neo4j_user", "neo4j_password", "anthropic_api_key")
    s.require()  # 인자 없음 = 통과


@pytest.mark.parametrize("val", ["", " ", "   ", chr(9), chr(10), chr(0x3000)])
def test_require_rejects_blank_strings(val):
    for field in ("neo4j_uri", "neo4j_user", "dart_api_key", "neo4j_password"):
        s = Settings(_env_file=None, **{field: val})
        with pytest.raises(MissingSettingError) as ei:
            s.require(field)
        assert field.upper() in str(ei.value)
        assert repr(val) not in str(ei.value) or val.strip() == ""


def test_require_blank_from_env_var(monkeypatch):
    monkeypatch.setenv("DART_API_KEY", "")
    s = Settings(_env_file=None)
    with pytest.raises(MissingSettingError):
        s.require("dart_api_key")


def test_require_lists_all_missing_in_order_with_env_names():
    s = Settings(_env_file=None)
    with pytest.raises(MissingSettingError) as ei:
        s.require("neo4j_user", "dart_api_key", "neo4j_uri")
    assert str(ei.value) == "missing settings: NEO4J_USER, DART_API_KEY, NEO4J_URI"


def test_require_unknown_field_is_value_error_not_missing():
    s = _s()
    with pytest.raises(ValueError) as ei:
        s.require("nope")
    assert not isinstance(ei.value, MissingSettingError)
    with pytest.raises(ValueError):
        s.require("dart_api_key", "nope")


def test_require_data_dir_always_present():
    Settings(_env_file=None).require("data_dir")


def test_require_does_not_mutate_or_leak_on_success():
    s = _s()
    before = repr(s)
    s.require("dart_api_key")
    assert repr(s) == before


def test_missing_setting_error_is_runtime_error():
    assert issubclass(MissingSettingError, RuntimeError)


def test_get_settings_without_any_source_returns_all_none_and_require_fails(monkeypatch):
    get_settings.cache_clear()
    s = get_settings()
    with pytest.raises(MissingSettingError):
        s.require("dart_api_key")


def test_hide_input_in_errors_enabled():
    assert Settings.model_config.get("hide_input_in_errors") is True
