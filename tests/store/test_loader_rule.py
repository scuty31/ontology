"""T-119 R4, R12: loading rule-extracted relations and their activities (F-09 CR-22, spec 17.7)."""
from datetime import date
from unittest.mock import Mock

import pytest

from eval.cq_golden.queries import _provenance_rows
from kgraph.common.config import Settings
from kgraph.common.ids import make_extraction_id
from kgraph.common.models import Entity, Evidence, ExtractionActivity, Relation
from kgraph.query.service import GraphService
from kgraph.store.loader import GraphLoader, _m2_reject_reason
from kgraph.store.rdf_export import build_graph, validate_shacl, write_turtle

PIPE = "f16-0.2.0"
A = make_extraction_id(None, None, PIPE, "rules-0.1.0")
B = make_extraction_id("m", "columns", PIPE, "rules-0.1.0")
C = make_extraction_id("m", "v4", PIPE)
ACTIVITIES = [
    ExtractionActivity(extraction_id=A, pipeline_version=PIPE, rule_version="rules-0.1.0"),
    ExtractionActivity(extraction_id=B, model_id="m", prompt_version="columns", pipeline_version=PIPE,
                       rule_version="rules-0.1.0"),
    ExtractionActivity(extraction_id=C, model_id="m", prompt_version="v4", pipeline_version=PIPE),
]
VERSIONS = {item.extraction_id: item.rule_version for item in ACTIVITIES}
SOURCES = {"doc": "ev:0000000000000001", "doc2": "ev:0000000000000002", "api": "ev:0000000000000003",
           "derived": "ev:0000000000000004", "user": "ev:0000000000000005"}
KINDS = {"doc": "DART_DOC", "doc2": "DART_DOC", "api": "DART_API", "derived": "DERIVED", "user": "USER"}
MISSING = "ext:ffffffffffffffff"
SRC, DST = "99990001", "99990002"

# (method, extraction_id, evidence) -> reason
CASES = [
    ("RULE", A, ["doc"], None),
    ("RULE", B, ["doc", "doc2"], None),
    ("LLM", C, ["doc"], None),
    ("RULE", None, ["derived"], None),
    ("RULE", None, ["user", "doc"], None),
    ("STRUCTURED_API", None, ["api"], None),
    ("RULE", None, ["doc"], "extraction_id_rule"),
    ("RULE", A, ["derived"], "extraction_id_rule"),
    ("RULE", A, ["user"], "extraction_id_rule"),
    ("RULE", A, ["doc", "derived"], "extraction_id_rule"),       # D-421 (3) case 1
    ("STRUCTURED_API", A, ["api"], "extraction_id_rule"),
    ("LLM", None, ["doc"], "extraction_id_rule"),
    ("RULE", A, ["doc", "api"], "rule_evidence_source"),         # D-421 (3) case 2
    ("RULE", MISSING, ["api"], "rule_evidence_source"),          # checked before the activity lookup
    ("RULE", MISSING, ["doc"], "extraction_not_found"),
    ("LLM", A, ["doc"], "extraction_activity_mismatch"),
    ("LLM", B, ["doc"], "extraction_activity_mismatch"),
    ("RULE", C, ["doc"], "extraction_activity_mismatch"),
]


def relation(number, method, extraction_id, evidence, **props):
    if extraction_id:
        props["extraction_id"] = extraction_id
    return Relation(relation_id=f"rel:{number:016x}", rel_type="GUARANTEES", src_id=SRC, dst_id=DST, props=props,
                    basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 31), method=method, confidence=1,
                    evidence_ids=[SOURCES[key] for key in evidence])


@pytest.mark.parametrize(("method", "extraction_id", "evidence", "reason"), CASES)
def test_reject_reason(method, extraction_id, evidence, reason):
    sources = {SOURCES[key]: KINDS[key] for key in SOURCES}
    assert _m2_reject_reason(relation(1, method, extraction_id, evidence), VERSIONS, sources) == reason


def test_pair_mismatch_precedes_amount_check():
    bad = relation(1, "RULE", C, ["doc"], amount_krw=1, currency="USD")
    assert _m2_reject_reason(bad, VERSIONS, {SOURCES["doc"]: "DART_DOC"}) == "extraction_activity_mismatch"
    bad = relation(1, "RULE", A, ["doc"], amount_krw=1, currency="USD")
    assert _m2_reject_reason(bad, VERSIONS, {SOURCES["doc"]: "DART_DOC"}) == "amount_krw_non_krw"


@pytest.mark.parametrize("update", [
    {"rule_version": None}, {"rule_version": " "}, {"model_id": "m"}, {"prompt_version": "p"},
    {"rule_version": "a|b"}])
def test_activity_combinations_are_checked(update):
    stats = GraphLoader.load_extraction_activities(Mock(), [ACTIVITIES[0].model_copy(update=update)])
    assert stats.reject_reasons == {"invalid_props": 1}


def entities():
    return [Entity(entity_id=ident, kind="ORG", name_ko=f"가상 {ident}") for ident in (SRC, DST)]


def evidence():
    rows = []
    for key, ident in SOURCES.items():
        text = KINDS[key] == "DART_DOC"
        rows.append(Evidence(evidence_id=ident, source_type=KINDS[key], rcept_no="20260331990001",
                             report_name="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 31), bsns_year=2025,
                             api_endpoint="otrCprInvstmntSttus" if key == "api" else None,
                             doc_locator="XI.2 우발부채/c" if text else None, snippet=f"|행 {key}|" if text else None,
                             url=None, filer_id=SRC, section_id="XI.2" if text else None,
                             source_text_sha1="a" * 40 if text else None))
    return rows


def test_rule_relation_rdf_conforms(tmp_path):
    relations = [relation(1, "RULE", A, ["doc"]), relation(2, "RULE", B, ["doc2", "doc"]),
                 relation(3, "LLM", C, ["doc"])]
    graph = build_graph(
        entities=[item.model_dump() for item in entities()],
        relations=[item.model_dump(exclude={"props"}) | item.props for item in relations],
        evidence=[item.model_dump() for item in evidence() if item.source_type == "DART_DOC"],
        activities=[item.model_dump() for item in ACTIVITIES])
    write_turtle(graph, tmp_path / "rule.ttl")
    report = validate_shacl(tmp_path / "rule.ttl")
    assert report.conforms and not report.violations
    text = (tmp_path / "rule.ttl").read_text(encoding="utf-8")
    assert text.count("ruleVersion") == 2
    # without rule_version in the export the same graph must fail
    broken = build_graph(
        entities=[item.model_dump() for item in entities()],
        relations=[item.model_dump(exclude={"props"}) | item.props for item in relations],
        evidence=[item.model_dump() for item in evidence() if item.source_type == "DART_DOC"],
        activities=[item.model_dump() | {"rule_version": None} for item in ACTIVITIES])
    write_turtle(broken, tmp_path / "broken.ttl")
    assert not validate_shacl(tmp_path / "broken.ttl").conforms


@pytest.mark.neo4j
def test_load_rule_relations(loader, neo4j_settings):
    loader.ensure_schema()
    loader.load_entities(entities())
    loader.load_evidence(evidence())
    assert loader.load_extraction_activities(ACTIVITIES).inserted == 3
    rows = [relation(number, *case[:3]) for number, case in enumerate(CASES, 1)]
    stats = loader.load_relations(rows)
    expected = {}
    for *_, reason in CASES:
        if reason:
            expected[reason] = expected.get(reason, 0) + 1
    assert stats.reject_reasons == expected
    accepted = [row.relation_id for row, case in zip(rows, CASES) if case[3] is None]
    assert stats.inserted == len(accepted)
    assert {row["id"] for row in loader._run("MATCH ()-[r]->() RETURN r.relation_id AS id")} == set(accepted)
    again = loader.load_relations(rows)
    assert (again.inserted, again.updated) == (0, len(accepted))
    keys = {row["id"]: set(row["keys"]) for row in loader._run(
        "MATCH (n:ExtractionActivity) RETURN n.extraction_id AS id, keys(n) AS keys")}
    assert "rule_version" in keys[A] and "model_id" not in keys[A] and "rule_version" not in keys[C]
    settings = Settings(_env_file=None, neo4j_uri=neo4j_settings.uri, neo4j_user=neo4j_settings.user,
                        neo4j_password=neo4j_settings.password)
    with GraphService(settings) as service:
        assert service.get_extraction_activity(A) == ACTIVITIES[0]
        provenance, _ = _provenance_rows(service, rows[0].relation_id)
        assert provenance[0][1] == "RULE" and provenance[0][3:7] == [A, None, None, PIPE]
