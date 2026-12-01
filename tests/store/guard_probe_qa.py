"""conftest 7687 가드 검증용 프로브(T-10). 자동 수집되지 않는 파일명이며 test_loader_qa.py 가 서브프로세스로만 실행한다.
neo4j 마커 테스트 1개만 있고 DB를 건드리는 픽스처는 쓰지 않는다."""
import pytest


@pytest.mark.neo4j
def test_probe_noop():
    assert True
