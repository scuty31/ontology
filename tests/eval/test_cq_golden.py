from pathlib import Path
from types import SimpleNamespace

import pytest

from eval.cq_golden import run
from kgraph.common.config import Settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Evidence, ExtractionActivity, Relation
from kgraph.query.service import GraphService
from kgraph.store.loader import GraphLoader


def test_wrong_expected_and_latency(monkeypatch):
    case = run.GoldenCase(cq="CQ-07", input={"entity_id": "x"},
                          expect={"type": "rows", "rows": [["wrong"]]}, verified_by="test")
    monkeypatch.setattr(run, "query", lambda *args: ([["right"]], []))
    clock = iter([0, .001, 0, .002, 0, .003])
    monkeypatch.setattr(run, "perf_counter", lambda: next(clock))
    issues, p50, p95 = run.evaluate(None, None, case, set(), samples=3)
    assert issues and (p50, p95) == (2, 3)


def test_evidence_requires_ids_and_reference():
    def edge(rid, ids, alt=()):
        return SimpleNamespace(relation_id=rid, evidence_ids=ids, props={"alt_evidence_ids": alt})

    def evidence(eid, receipt):
        return SimpleNamespace(evidence_id=eid, rcept_no=receipt)

    svc = SimpleNamespace(get_evidence=lambda ids: [evidence("wrong", "bad"),
                                                     evidence("unknown", "20261202123456")])
    _, issues = run.audit_evidence(svc, [edge("empty", []), edge("edge", ["wrong", "unknown"], ["missing"])], set())
    assert issues == ["empty: no evidence IDs", "missing: evidence missing",
                      "unknown: receipt absent from reference", "wrong: invalid DART receipt"]


def test_fixture_cases_cover_m1():
    cases = run.load_cases(Path(run.__file__).parent / "fixtures")
    assert len(cases) == 26
    assert {case.cq for _, case in cases} == {f"CQ-{n:02}" for n in range(1, 10)}


@pytest.mark.neo4j
def test_fixture_cli(neo4j_empty_db, neo4j_settings, monkeypatch, tmp_path):
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    fixture = run.ROOT / "tests/fixtures/mini_graph"
    with GraphLoader(settings) as loader:
        loader.ensure_schema(include_m2=True)
        loader.load_entities(read_jsonl(fixture / "entities.jsonl", Entity))
        loader.load_evidence(read_jsonl(fixture / "evidence.jsonl", Evidence))
        loader.load_extraction_activities(read_jsonl(fixture / "extraction_activities.jsonl", ExtractionActivity))
        loader.load_relations(read_jsonl(fixture / "relations.jsonl", Relation))
        loader.compute_valid_to()
    monkeypatch.setattr(run, "GraphService", lambda: GraphService(settings))
    report = tmp_path / "report.md"
    code = run.main(["--milestone", "M1", "--fixtures", "--report", str(report)])
    content = report.read_text(encoding="utf-8")
    assert code == 0, content
    assert "26/26 passed (50 samples per case)" in content
