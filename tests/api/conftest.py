"""T-96: tests/api 전용 Windows 소켓 간헐 오류(WinError 10014) 완화.

- open_client: 앱당 TestClient를 컨텍스트로 한 번만 열어 이벤트 루프(portal)를 재사용한다.
  with TestClient(app)은 앱 lifespan(Neo4j 설정 요구, app.state 덮어쓰기)을 실행하므로
  lifespan_context를 no-op으로 바꾼 뒤 연다(테스트가 넣은 Mock 유지).
- _retry_socketpair_10014: Windows에서 socketpair가 WinError 10014로 실패할 때만 최대 3회 재시도(대기 50·100·200ms, D-349).
"""
import socket
import sys
import time
from contextlib import ExitStack, asynccontextmanager

import pytest
from fastapi.testclient import TestClient

SOCKETPAIR_RETRIES = 0
MAX_CONSECUTIVE_RETRIES = 0
_BACKOFF = (0.05, 0.1, 0.2)


def _wrap_socketpair(original):
    def socketpair(*args, **kwargs):
        global SOCKETPAIR_RETRIES, MAX_CONSECUTIVE_RETRIES
        used = 0
        while True:
            try:
                return original(*args, **kwargs)
            except OSError as exc:
                if (
                    sys.platform == "win32"
                    and getattr(exc, "winerror", None) == 10014
                    and used < len(_BACKOFF)
                ):
                    time.sleep(_BACKOFF[used])
                    used += 1
                    SOCKETPAIR_RETRIES += 1
                    MAX_CONSECUTIVE_RETRIES = max(MAX_CONSECUTIVE_RETRIES, used)
                    continue
                raise
    return socketpair


@pytest.fixture(autouse=True)
def _retry_socketpair_10014(monkeypatch):
    monkeypatch.setattr(socket, "socketpair", _wrap_socketpair(socket.socketpair))


@asynccontextmanager
async def _noop_lifespan(app):
    yield


@pytest.fixture
def open_client():
    stack = ExitStack()

    def open_(app):
        app.router.lifespan_context = _noop_lifespan
        return stack.enter_context(TestClient(app))

    with stack:
        yield open_


def pytest_terminal_summary(terminalreporter):
    terminalreporter.write_line(
        f"tests/api socketpair 재시도 {SOCKETPAIR_RETRIES}회, 최대 연속 재시도 {MAX_CONSECUTIVE_RETRIES}회"
    )
