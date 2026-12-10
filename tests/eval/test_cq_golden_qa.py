"""T-27 QA: F-28 harness cross-checks."""
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from eval.cq_golden import run
from kgraph.common.config import Settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Evidence, ExtractionActivity, Relation
from kgraph.query.service import GraphService
from kgraph.store.loader import GraphLoader

FIX = Path(run.__file__).parent / "fixtures"


def _case(**kw):
    base = {"cq": "CQ-07", "input": {"entity_id": "x"}, "expect": {"type": "rows", "rows": []}, "verified_by": "t"}
    base.update(kw)
    return base


def _dir(tmp_path, name, data):
    d = tmp_path / "g"
    d.mkdir(exist_ok=True)
    (d / name).write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return d


@pytest.mark.parametrize("name,data", [
    ("CQ-07_1.yaml", _case(verified_by="")),
    ("CQ-07_1.yaml", {k: v for k, v in _case().items() if k != "verified_by"}),
    ("CQ-08_1.yaml", _case()),                                       # filename/cq mismatch
    ("CQ-07_1.yaml", _case(cq="CQ-10")),
    ("CQ-07_1.yaml", _case(expect={"type": "rows"})),               # rows missing
    ("CQ-07_1.yaml", _case(expect={"type": "path_exists"})),        # path_exists only CQ-04
    ("CQ-07_1.yaml", _case(expect={"type": "bogus"})),
])
def test_load_cases_rejects_bad_golden(tmp_path, name, data):
    with pytest.raises(ValueError):
        run.load_cases(_dir(tmp_path, name, data))


def test_load_cases_empty_dir_and_bad_yaml(tmp_path):
    with pytest.raises(ValueError):
        run.load_cases(tmp_path)
    (tmp_path / "CQ-01_1.yaml").write_text("a: [", encoding="utf-8")
    with pytest.raises(ValueError):
        run.load_cases(tmp_path)


def test_fixture_cases_all_have_verified_by_and_unique_names():
    cases = run.load_cases(FIX)
    assert len(cases) == 26 and all(c.verified_by for _, c in cases)


def test_latency_stats_known_values(monkeypatch):
    """50 samples of 1..50 ms: p50 = 25.5 (median), p95 = 48 (nearest rank)."""
    case = run.GoldenCase(**_case(expect={"type": "rows", "rows": [["a"]]}))
    monkeypatch.setattr(run, "query", lambda *a: ([["a"]], []))
    ticks = []
    for i in range(1, 51):
        ticks += [0, i / 1000]
    clock = iter(ticks)
    monkeypatch.setattr(run, "perf_counter", lambda: next(clock))
    svc = SimpleNamespace(get_evidence=lambda ids: [])
    issues, p50, p95 = run.evaluate(svc, None, case, set())
    assert run.SAMPLES == 50
    assert issues == []
    assert p50 == pytest.approx(25.5) and p95 == pytest.approx(48)


def test_latency_stats_unsorted_input(monkeypatch):
    case = run.GoldenCase(**_case(expect={"type": "rows", "rows": [["a"]]}))
    monkeypatch.setattr(run, "query", lambda *a: ([["a"]], []))
    vals = [5, 1, 4, 2, 3]
    ticks = [t for v in vals for t in (0, v / 1000)]
    clock = iter(ticks)
    monkeypatch.setattr(run, "perf_counter", lambda: next(clock))
    _, p50, p95 = run.evaluate(SimpleNamespace(get_evidence=lambda ids: []), None, case, set(), samples=5)
    assert p50 == pytest.approx(3) and p95 == pytest.approx(5)


def test_sc06_edge_without_evidence_fails_evaluate(monkeypatch):
    """An edge with no evidence_ids must fail even when rows match."""
    case = run.GoldenCase(**_case(expect={"type": "rows", "rows": [["a"]]}))
    edge = SimpleNamespace(relation_id="r1", evidence_ids=[], props={})
    monkeypatch.setattr(run, "query", lambda *a: ([["a"]], [edge]))
    issues, _, _ = run.evaluate(SimpleNamespace(get_evidence=lambda ids: []), None, case, set(), samples=1)
    assert issues == ["r1: no evidence IDs"]


def test_sc06_receipt_format_boundaries():
    def ev(r):
        return SimpleNamespace(evidence_id="e", rcept_no=r)

    for receipt, ok in [("20260318990101", True), ("2026031899010", False), ("202603189901011", False),
                        ("2026031899010a", False), ("", False), (None, False), ("20260318990101\n", False)]:
        svc = SimpleNamespace(get_evidence=lambda ids, r=receipt: [ev(r)])
        edge = SimpleNamespace(relation_id="r", evidence_ids=["e"], props={})
        _, issues = run.audit_evidence(svc, [edge], {"20260318990101"})
        assert (issues == []) is ok, receipt


def test_required_receipts_missing_detected(monkeypatch):
    case = run.GoldenCase(**_case(expect={"type": "rows", "rows": [], "must_include_relation_evidence": ["20260101000000"]}))
    monkeypatch.setattr(run, "query", lambda *a: ([], []))
    issues, _, _ = run.evaluate(SimpleNamespace(get_evidence=lambda ids: []), None, case, set(), samples=1)
    assert issues == ["required DART receipts missing from result"]


def test_path_exists_empty_fails(monkeypatch):
    case = run.GoldenCase(cq="CQ-04", input={}, expect={"type": "path_exists"}, verified_by="t")
    monkeypatch.setattr(run, "query", lambda *a: ([], []))
    issues, _, _ = run.evaluate(SimpleNamespace(get_evidence=lambda ids: []), None, case, set(), samples=1)
    assert issues == ["expected a path"]


def test_cli_real_mode_requires_receipts_and_validates(tmp_path):
    with pytest.raises(SystemExit) as e:
        run.main(["--milestone", "M1", "--report", str(tmp_path / "r.md")])
    assert e.value.code == 2
    bad = tmp_path / "rc.txt"
    bad.write_text("123\n", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        run.main(["--milestone", "M1", "--gold", str(FIX), "--verified-receipts", str(bad),
                  "--report", str(tmp_path / "r.md")])
    assert e.value.code == 2
    bad.write_text("", encoding="utf-8")
    with pytest.raises(SystemExit):
        run.main(["--milestone", "M1", "--gold", str(FIX), "--verified-receipts", str(bad),
                  "--report", str(tmp_path / "r.md")])


def test_write_report_marks_fail_and_fixture_disclaimer(tmp_path):
    p = tmp_path / "x" / "r.md"
    run.write_report(p, [("a", [], 1.0, 2.0), ("b", ["boom"], 3.0, 4.0)], True)
    t = p.read_text(encoding="utf-8")
    assert "1/2 passed" in t and "| b | FAIL |" in t and "boom" in t and "unmeasured" in t


@pytest.mark.neo4j
def test_fixture_wrong_golden_and_missing_evidence(neo4j_empty_db, neo4j_settings, monkeypatch, tmp_path):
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

    # 1) every case, when corrupted, must be flagged (26 wrong goldens -> 26 FAIL, exit 1)
    bad_dir = tmp_path / "bad"
    shutil.copytree(FIX, bad_dir)
    for f in bad_dir.glob("CQ-*.yaml"):
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        if d["expect"]["type"] == "path_exists":
            d["expect"] = {"type": "rows", "rows": [["bogus"]]}
        else:
            d["expect"]["rows"] = d["expect"]["rows"] + [["bogus-row"]]
        f.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
    rep = tmp_path / "bad.md"
    assert run.main(["--milestone", "M1", "--fixtures", "--gold", str(bad_dir), "--report", str(rep)]) == 1
    text = rep.read_text(encoding="utf-8")
    assert "0/26 passed" in text and text.count("| FAIL |") == 26

    # 2) a single wrong golden among good ones: only that one fails
    one = tmp_path / "one"
    shutil.copytree(FIX, one)
    f = one / "CQ-07_1.yaml"
    d = yaml.safe_load(f.read_text(encoding="utf-8"))
    d["expect"]["rows"][0][1] = "WRONG-NAME"
    f.write_text(yaml.safe_dump(d, allow_unicode=True), encoding="utf-8")
    rep = tmp_path / "one.md"
    assert run.main(["--milestone", "M1", "--fixtures", "--gold", str(one), "--report", str(rep)]) == 1
    text = rep.read_text(encoding="utf-8")
    assert "25/26 passed" in text and "| CQ-07_1.yaml | FAIL |" in text

    # 3) SC-06 on the real graph: delete Evidence nodes -> relation cases must fail
    neo4j_empty_db.execute_query("MATCH (e:Evidence) DETACH DELETE e")
    rep = tmp_path / "noev.md"
    assert run.main(["--milestone", "M1", "--fixtures", "--report", str(rep)]) == 1
    text = rep.read_text(encoding="utf-8")
    assert "evidence missing" in text or "no evidence IDs" in text
    assert "26/26 passed" not in text
