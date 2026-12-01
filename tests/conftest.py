"""루트 conftest (F-32, integrator 소유).

1. 수집된 테스트가 0건일 때 pytest 기본 종료 코드 5(NO_TESTS_COLLECTED)를 0으로 바꾼다(T-01).
   부트스트랩 직후나 `-m live`처럼 선택된 테스트가 없을 수 있는 실행을 실패로 보지 않기 위함.
   (수집 오류·테스트 실패 등 다른 종료 코드는 그대로 둔다.)

2. Neo4j 테스트 인스턴스 주입(T-05). 테스트는 **테스트용 인스턴스만** 쓴다(docs/tasks.md 1장 4항).
   접속 정보는 테스트 전용 환경변수로만 받는다(앱용 NEO4J_URI/NEO4J_PASSWORD·.env는 읽지 않는다):
       NEO4J_TEST_URI       기본 bolt://localhost:7688  (docker-compose.yml 서비스 neo4j-test)
       NEO4J_TEST_USER      기본 neo4j
       NEO4J_TEST_PASSWORD  기본 kgraph-test-pw        (로컬 전용 테스트 DB, 비밀 아님)
       KGRAPH_REQUIRE_NEO4J=1  이면 Neo4j 미기동 시 skip 대신 실패(qa-tester·pm 판정 실행용: skip 0건 보장)
   - `@pytest.mark.neo4j` 테스트는 테스트 인스턴스에 접속할 수 없으면 skip된다(세션당 1회만 접속 확인).
   - 동시 실행 방지: neo4j 테스트가 선택된 세션은 .pytest_cache/kgraph-neo4j-test.lock 을 잡는다(다른 세션은 대기).
   - 안전장치: 테스트 URI가 실데이터 포트(7687)이거나 앱용 NEO4J_URI와 같으면 접속하지 않고 오류.
   - 기동: `.venv/Scripts/python scripts/neo4j.py up test`

   픽스처:
       neo4j_settings  -> Neo4jTestSettings(uri, user, password)  (세션)
       neo4j_driver    -> neo4j.Driver  (세션, 테스트 인스턴스. 종료 시 close)
       neo4j_db        -> neo4j.Driver  (함수. 테스트 전에 모든 노드·관계 삭제. 제약·인덱스는 유지)
       neo4j_empty_db  -> neo4j.Driver  (함수. 노드·관계 + 제약·인덱스까지 모두 삭제한 빈 DB)
       neo4j_clear     -> clear_database(driver, drop_schema=False) 함수 (세션)
       (--import-mode=importlib 이라 테스트에서 `from conftest import ...`는 불가. 픽스처로 받는다.)

3. .env·비밀 환경변수 autouse 격리(모든 테스트). 상세는 아래 3절 주석.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse

import pytest

# ---------------------------------------------------------------------------
# 1. 0건 수집 종료 코드 (T-01)
# ---------------------------------------------------------------------------
_no_tests_remapped = False


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    global _no_tests_remapped
    _release_neo4j_lock()
    if exitstatus == pytest.ExitCode.NO_TESTS_COLLECTED:
        session.exitstatus = pytest.ExitCode.OK
        _no_tests_remapped = True


def pytest_terminal_summary(terminalreporter, exitstatus, config) -> None:  # noqa: ANN001
    if _no_tests_remapped:
        terminalreporter.write_line(
            "[kgraph] 수집된 테스트 0건 - 종료 코드 5를 0으로 처리함(tests/conftest.py)"
        )
    if _neo4j_probe.get("checked"):
        if _neo4j_probe.get("ok"):
            terminalreporter.write_line(
                f"[kgraph] Neo4j 테스트 인스턴스: {_neo4j_probe['uri']} ({_neo4j_probe.get('server', '')})"
            )
        else:
            terminalreporter.write_line(
                f"[kgraph] Neo4j 테스트 인스턴스 접속 불가 → neo4j 마커 테스트 skip: {_neo4j_probe.get('reason')}"
            )


# ---------------------------------------------------------------------------
# 2. Neo4j 테스트 인스턴스 (T-05)
# ---------------------------------------------------------------------------
DEFAULT_TEST_URI = "bolt://localhost:7688"
DEFAULT_TEST_USER = "neo4j"
DEFAULT_TEST_PASSWORD = "kgraph-test-pw"  # docker-compose.yml neo4j-test 기본값과 같아야 한다
DATA_INSTANCE_PORT = 7687  # 실데이터 인스턴스 bolt 포트 — 테스트가 절대 쓰면 안 됨
# 앱용 NEO4J_URI는 autouse 격리(3절)가 테스트 중 덮어쓰므로, conftest 로드 시점 값으로 비교한다.
_ORIGINAL_APP_NEO4J_URI = os.environ.get("NEO4J_URI")


@dataclass(frozen=True)
class Neo4jTestSettings:
    uri: str
    user: str
    password: str

    def __repr__(self) -> str:  # 비밀번호 비노출
        return f"Neo4jTestSettings(uri={self.uri!r}, user={self.user!r}, password='***')"


def _load_test_settings() -> Neo4jTestSettings:
    return Neo4jTestSettings(
        uri=os.environ.get("NEO4J_TEST_URI", DEFAULT_TEST_URI),
        user=os.environ.get("NEO4J_TEST_USER", DEFAULT_TEST_USER),
        password=os.environ.get("NEO4J_TEST_PASSWORD", DEFAULT_TEST_PASSWORD),
    )


def _guard_not_data_instance(s: Neo4jTestSettings) -> None:
    """테스트가 실데이터 인스턴스를 지우는 사고 방지."""
    parsed = urlparse(s.uri)
    port = parsed.port or 7687
    if port == DATA_INSTANCE_PORT:
        raise pytest.UsageError(
            f"NEO4J_TEST_URI={s.uri} 는 실데이터 인스턴스 포트({DATA_INSTANCE_PORT})입니다. 테스트는 7688(neo4j-test)만 씁니다."
        )
    app_uri = _ORIGINAL_APP_NEO4J_URI
    if app_uri and app_uri.rstrip("/") == s.uri.rstrip("/"):
        raise pytest.UsageError("NEO4J_TEST_URI 가 앱용 NEO4J_URI 와 같습니다. 테스트 인스턴스를 분리하세요.")


_neo4j_probe: dict = {}


def _probe_neo4j(s: Neo4jTestSettings) -> tuple[bool, str]:
    """세션당 1회 접속 확인. (ok, 사유 또는 서버 정보)"""
    if _neo4j_probe.get("checked"):
        return _neo4j_probe["ok"], _neo4j_probe.get("reason", "")
    _neo4j_probe.update(checked=True, uri=s.uri)
    try:
        from neo4j import GraphDatabase
    except ImportError:
        _neo4j_probe.update(ok=False, reason="neo4j 파이썬 드라이버 미설치(pip install -e .)")
        return False, _neo4j_probe["reason"]
    try:
        with GraphDatabase.driver(s.uri, auth=(s.user, s.password), connection_timeout=3.0,
                                  connection_acquisition_timeout=5.0) as drv:
            info = drv.get_server_info()
        _neo4j_probe.update(ok=True, reason="", server=f"{info.agent}")
        return True, ""
    except Exception as e:  # 미기동(ServiceUnavailable), 인증 실패 등
        reason = f"{type(e).__name__}: {str(e).splitlines()[0][:200] if str(e) else ''}"
        _neo4j_probe.update(ok=False, reason=f"{s.uri} {reason} (기동: .venv/Scripts/python scripts/neo4j.py up test)")
        return False, _neo4j_probe["reason"]


# 동시 실행 방지: neo4j 마커 테스트가 선택된 pytest 세션은 테스트 인스턴스 잠금을 잡는다(1장 4항).
# 다른 세션이 잡고 있으면 KGRAPH_NEO4J_LOCK_TIMEOUT초(기본 900) 기다린 뒤 실패. 프로세스가 죽으면 OS가 잠금을 푼다.
_LOCK_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".pytest_cache",
                          "kgraph-neo4j-test.lock")
_lock_fh = None


def _try_lock(fh) -> bool:  # noqa: ANN001
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _acquire_neo4j_lock(config: pytest.Config) -> None:
    global _lock_fh
    if _lock_fh is not None:
        return
    import time
    os.makedirs(os.path.dirname(_LOCK_PATH), exist_ok=True)
    fh = open(_LOCK_PATH, "a+", encoding="utf-8")
    timeout = float(os.environ.get("KGRAPH_NEO4J_LOCK_TIMEOUT", "900"))
    deadline = time.monotonic() + timeout
    warned = False
    while not _try_lock(fh):
        if not warned:
            tr = config.pluginmanager.get_plugin("terminalreporter")
            msg = "[kgraph] 다른 pytest 세션이 Neo4j 테스트 인스턴스를 사용 중 - 끝날 때까지 대기"
            (tr.write_line(msg) if tr else print(msg))
            warned = True
        if time.monotonic() > deadline:
            fh.close()
            raise pytest.UsageError(f"Neo4j 테스트 잠금 대기 시간 초과({timeout:.0f}s): {_LOCK_PATH}")
        time.sleep(1)
    _lock_fh = fh


def _release_neo4j_lock() -> None:
    global _lock_fh
    if _lock_fh is None:
        return
    try:
        if os.name == "nt":
            import msvcrt
            _lock_fh.seek(0)
            msvcrt.locking(_lock_fh.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(_lock_fh.fileno(), fcntl.LOCK_UN)
    except OSError:
        pass
    _lock_fh.close()
    _lock_fh = None


def _require_neo4j() -> bool:
    return os.environ.get("KGRAPH_REQUIRE_NEO4J", "").strip() not in ("", "0", "false", "False")


@pytest.hookimpl(trylast=True)  # -m 선택·해제가 끝난 뒤 실제 실행될 neo4j 테스트만 본다
def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    neo4j_items = [it for it in items if it.get_closest_marker("neo4j") is not None]
    if not neo4j_items:
        return
    s = _load_test_settings()
    _guard_not_data_instance(s)
    ok, reason = _probe_neo4j(s)
    if ok:
        _acquire_neo4j_lock(config)
        return
    if _require_neo4j():
        raise pytest.UsageError(f"KGRAPH_REQUIRE_NEO4J=1 인데 Neo4j 테스트 인스턴스에 접속할 수 없습니다: {reason}")
    skip = pytest.mark.skip(reason=f"Neo4j 테스트 인스턴스 미기동: {reason}")
    for it in neo4j_items:
        it.add_marker(skip)


def clear_database(driver, drop_schema: bool = False) -> None:  # noqa: ANN001
    """테스트 인스턴스의 모든 노드·관계 삭제(+ 선택: 제약·인덱스 삭제)."""
    with driver.session() as session:
        # 대량 데이터에서도 트랜잭션 메모리를 넘지 않도록 배치 삭제
        session.run("MATCH (n) CALL (n) { DETACH DELETE n } IN TRANSACTIONS OF 10000 ROWS").consume()
        if drop_schema:
            for rec in list(session.run("SHOW CONSTRAINTS YIELD name RETURN name")):
                session.run(f"DROP CONSTRAINT `{rec['name']}` IF EXISTS").consume()
            # LOOKUP 인덱스(레이블·관계 타입 토큰 인덱스)는 기본 제공이라 남긴다.
            for rec in list(session.run("SHOW INDEXES YIELD name, type WHERE type <> 'LOOKUP' RETURN name")):
                session.run(f"DROP INDEX `{rec['name']}` IF EXISTS").consume()


# ---------------------------------------------------------------------------
# 3. .env·비밀 환경변수 격리 (autouse, 모든 테스트)
# ---------------------------------------------------------------------------
# 모든 테스트가 프로젝트 루트 .env와 셸의 비밀 환경변수를 읽지 않게 한다.
#   - KGRAPH_ENV_FILE="" → get_settings()가 .env를 읽지 않음
#   - Settings.model_config["env_file"]=None (monkeypatch, 테스트 후 복원) → Settings() 직접 생성도 cwd/.env 미사용
#     (cwd를 tmp로 옮기는 방식은 상대경로 픽스처를 깨므로 루트에서는 쓰지 않는다. tests/common은 자체 chdir 유지)
#   - _SECRET_ENV_NAMES 제거, get_settings.cache_clear() 전후 호출
# 예외:
#   - `live` 마커: 실제 DART 키가 필요하므로 격리하지 않는다(.env/환경변수 그대로). 캐시만 비운다.
#   - `neo4j` 마커: NEO4J_URI/USER/PASSWORD 를 **테스트 인스턴스 값**으로 주입한다
#     → get_settings()를 쓰는 코드(F-09 등)가 실데이터 인스턴스가 아닌 테스트 인스턴스에 붙는다. (live와 겹쳐도 적용)
#   - 테스트 인스턴스 접속 정보 NEO4J_TEST_* 는 제거하지 않는다.
# kgraph.common.config import가 실패해도(F-00 수정 중 등) conftest는 죽지 않고 환경변수 격리만 한다.
_SECRET_ENV_NAMES = (
    "DART_API_KEY", "ANTHROPIC_API_KEY", "NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD", "DATA_DIR",
)


def _kgraph_config():
    try:
        from kgraph.common import config as cfg  # noqa: PLC0415
        return cfg
    except Exception:  # import 실패·구조 변경에도 conftest는 계속 동작
        return None


def _clear_settings_cache(cfg) -> None:  # noqa: ANN001
    fn = getattr(getattr(cfg, "get_settings", None), "cache_clear", None) if cfg else None
    if callable(fn):
        fn()


@pytest.fixture(autouse=True)
def _isolate_project_env(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch):
    cfg = _kgraph_config()
    is_live = request.node.get_closest_marker("live") is not None
    is_neo4j = request.node.get_closest_marker("neo4j") is not None
    if not is_live:
        env_file_var = getattr(cfg, "ENV_FILE_VAR", "KGRAPH_ENV_FILE")
        monkeypatch.setenv(env_file_var, "")
        for name in _SECRET_ENV_NAMES:
            monkeypatch.delenv(name, raising=False)
        settings_cls = getattr(cfg, "Settings", None)
        model_config = getattr(settings_cls, "model_config", None)
        if isinstance(model_config, dict) and "env_file" in model_config:
            monkeypatch.setitem(model_config, "env_file", None)
    if is_neo4j:
        s = _load_test_settings()
        monkeypatch.setenv("NEO4J_URI", s.uri)
        monkeypatch.setenv("NEO4J_USER", s.user)
        monkeypatch.setenv("NEO4J_PASSWORD", s.password)
    _clear_settings_cache(cfg)
    yield
    _clear_settings_cache(cfg)


@pytest.fixture(scope="session")
def neo4j_settings() -> Neo4jTestSettings:
    s = _load_test_settings()
    _guard_not_data_instance(s)
    return s


@pytest.fixture(scope="session")
def neo4j_driver(neo4j_settings: Neo4jTestSettings):
    ok, reason = _probe_neo4j(neo4j_settings)
    if not ok:
        if _require_neo4j():
            pytest.fail(f"Neo4j 테스트 인스턴스 접속 불가: {reason}")
        pytest.skip(f"Neo4j 테스트 인스턴스 미기동: {reason}")
    from neo4j import GraphDatabase

    driver = GraphDatabase.driver(neo4j_settings.uri, auth=(neo4j_settings.user, neo4j_settings.password))
    try:
        yield driver
    finally:
        driver.close()


@pytest.fixture(scope="session")
def neo4j_clear():
    """clear_database 함수 (importlib 모드라 `from conftest import`가 안 되므로 픽스처로 제공).
    사용: neo4j_clear(driver) / neo4j_clear(driver, drop_schema=True)"""
    return clear_database


@pytest.fixture
def neo4j_db(neo4j_driver):
    """데이터만 비운 테스트 DB(제약·인덱스 유지)."""
    clear_database(neo4j_driver, drop_schema=False)
    yield neo4j_driver


@pytest.fixture
def neo4j_empty_db(neo4j_driver):
    """데이터와 제약·인덱스까지 모두 비운 테스트 DB."""
    clear_database(neo4j_driver, drop_schema=True)
    yield neo4j_driver
