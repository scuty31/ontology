"""tests/store 공용 픽스처 (F-09). Neo4j 테스트 인스턴스는 루트 conftest의 neo4j_* 픽스처를 쓴다."""
from __future__ import annotations

from pathlib import Path

import pytest

from kgraph.common.config import Settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Event, Evidence, ExtractionActivity, FinancialFact, Relation
from kgraph.store.loader import GraphLoader

ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "mini_graph"
EXAMPLES_TTL = ROOT / "ontology" / "examples.ttl"


@pytest.fixture(scope="session")
def mini() -> dict:
    """픽스처 JSONL 전체(읽기 전용으로 사용: 테스트에서 수정하려면 model_copy)."""
    return {
        "entities": list(read_jsonl(FIXTURE_DIR / "entities.jsonl", Entity)),
        "evidence": list(read_jsonl(FIXTURE_DIR / "evidence.jsonl", Evidence)),
        "extraction_activities": list(read_jsonl(FIXTURE_DIR / "extraction_activities.jsonl", ExtractionActivity)),
        "relations": list(read_jsonl(FIXTURE_DIR / "relations.jsonl", Relation)),
        "events": list(read_jsonl(FIXTURE_DIR / "events.jsonl", Event)),
        "financials": list(read_jsonl(FIXTURE_DIR / "financials.jsonl", FinancialFact)),
    }


@pytest.fixture
def fixture_dir() -> Path:
    return FIXTURE_DIR


@pytest.fixture
def examples_ttl() -> Path:
    return EXAMPLES_TTL


@pytest.fixture
def loader(neo4j_empty_db, neo4j_settings):
    """빈 테스트 DB(제약·인덱스 없음)에 연결된 GraphLoader. 스키마는 각 테스트가 ensure_schema로 만든다."""
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    ld = GraphLoader(settings)
    yield ld
    ld.close()


@pytest.fixture
def loaded(loader, mini):
    """ensure_schema + 픽스처 전체 적재 + compute_valid_to 까지 끝난 loader."""
    loader.ensure_schema()
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    loader.load_extraction_activities(mini["extraction_activities"])
    loader.load_relations(mini["relations"])
    loader.compute_valid_to()
    return loader
