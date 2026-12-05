"""실데이터 초기화의 대상 검사와 확인 옵션. Docker 명령은 모의 실행한다."""
from unittest.mock import Mock

import pytest

from scripts import neo4j as cli


def test_reset_data_requires_confirmation(monkeypatch):
    reset = Mock()
    monkeypatch.setattr(cli, "cmd_reset_data", reset)
    with pytest.raises(SystemExit):
        cli.main(["reset-data"])
    reset.assert_not_called()


@pytest.mark.parametrize("port,volume,expected", [
    ("127.0.0.1:7688", "kgraph_neo4j_data", 2),
    ("127.0.0.1:7687", "kgraph_neo4j_test_data", 2),
    ("127.0.0.1:7687", "kgraph_neo4j_data", 0),
])
def test_reset_data_is_scoped(monkeypatch, port, volume, expected):
    monkeypatch.setattr(cli, "_data_password_ok", lambda: (True, "test"))
    monkeypatch.setattr(cli, "_container_state", lambda service: {"Name": "kgraph-neo4j"})
    run = Mock(side_effect=[Mock(stdout=port),
                            Mock(stdout='[{"Destination":"/data","Name":"' + volume + '"}]'), Mock()])
    compose = Mock()
    up = Mock(return_value=0)
    monkeypatch.setattr(cli, "_run", run)
    monkeypatch.setattr(cli, "_compose", compose)
    monkeypatch.setattr(cli, "cmd_up", up)
    assert cli.main(["reset-data", "--yes"]) == expected
    if expected:
        compose.assert_not_called()
        up.assert_not_called()
        assert run.call_count == 2
    else:
        compose.assert_called_once_with("rm", "--stop", "--force", "neo4j")
        assert run.call_args.args == (["docker", "volume", "rm", "kgraph_neo4j_data"],)
        up.assert_called_once_with("data", 180)
