"""tests/query 공용 픽스처 (F-11). 테스트 인스턴스(7688)에 mini_graph 픽스처를 적재하고 GraphService를 연결한다."""
from __future__ import annotations

from pathlib import Path

import pytest

from kgraph.common.config import Settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Event, Evidence, ExtractionActivity, FinancialFact, Relation
from kgraph.query.service import GraphService
from kgraph.store.loader import GraphLoader

ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "mini_graph"
CQ_DIR = ROOT / "ontology" / "cq_queries"


@pytest.fixture(scope="session")
def mini() -> dict:
    return {
        "entities": list(read_jsonl(FIXTURE_DIR / "entities.jsonl", Entity)),
        "evidence": list(read_jsonl(FIXTURE_DIR / "evidence.jsonl", Evidence)),
        "extraction_activities": list(read_jsonl(FIXTURE_DIR / "extraction_activities.jsonl", ExtractionActivity)),
        "relations": list(read_jsonl(FIXTURE_DIR / "relations.jsonl", Relation)),
        "events": list(read_jsonl(FIXTURE_DIR / "events.jsonl", Event)),
        "financials": list(read_jsonl(FIXTURE_DIR / "financials.jsonl", FinancialFact)),
    }


@pytest.fixture
def cq_dir() -> Path:
    return CQ_DIR


@pytest.fixture
def settings(neo4j_settings) -> Settings:
    return Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                    neo4j_password=neo4j_settings.password)


@pytest.fixture
def loader(neo4j_empty_db, settings):
    ld = GraphLoader(settings)
    yield ld
    ld.close()


@pytest.fixture
def loaded(loader, mini):
    """스키마 + 픽스처 전체(엔터티·근거·관계·이벤트·재무) 적재 + valid_to 계산."""
    loader.ensure_schema(include_m2=True)
    loader.load_entities(mini["entities"])
    loader.load_evidence(mini["evidence"])
    loader.load_extraction_activities(mini["extraction_activities"])
    loader.load_relations(mini["relations"])
    loader.compute_valid_to()
    loader.load_events(mini["events"])
    loader.load_financials(mini["financials"])
    return loader


@pytest.fixture
def svc(loaded, settings):
    s = GraphService(settings)
    yield s
    s.close()


@pytest.fixture
def run_cypher(neo4j_driver):
    def _run(query: str, **params):
        with neo4j_driver.session() as s:
            return [r.data() for r in s.run(query, **params)]
    return _run
