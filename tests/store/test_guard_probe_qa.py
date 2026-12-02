"""conftest 7687 가드 검증용 프로브(T-10). test_loader_qa.py 가 NEO4J_TEST_URI 를 7687 등으로 바꿔 서브프로세스로 실행(가드가 막아야 함). 정상 실행 시에는 no-op 통과.
neo4j 마커 테스트 1개만 있고 DB를 건드리는 픽스처는 쓰지 않는다."""
import pytest


@pytest.mark.neo4j
def test_probe_noop():
    assert True
