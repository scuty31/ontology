"""Offline regression coverage for the structured M2 golden runner."""

from contextlib import nullcontext
from datetime import date
from types import SimpleNamespace

import pytest

from eval.cq_golden import run
from eval.cq_golden.queries import query
from kgraph.common.models import Entity, Evidence, FinancialFact, PathEdge

RECEIPT = "20260316001415"
LOCATOR = "numOfRows=1000&pageNo=1&presentnYear=202605&unityGrupCode=K3000135"
AS_OF = "2026-12-01"


def edge():
    return PathEdge(relation_id="rel", rel_type="MEMBER_OF_GROUP", src_id="member", dst_id="group",
                    traversed="FORWARD", props={"basis_date": date(2026, 5, 1)}, confidence=1,
                    method="STRUCTURED_API", evidence_ids=["evidence"])


def evidence(source_type, receipt=None):
    return Evidence(evidence_id="evidence", source_type=source_type, rcept_no=receipt,
                    report_name=None, rcept_dt=None, bsns_year=None, api_endpoint="affiliationCompSttusList",
                    doc_locator=LOCATOR, snippet=None, url=None)


def fact(year, amount=123):
    return FinancialFact(fact_id="fact", entity_id="member", fiscal_year=year, account="REVENUE",
                         value_krw=amount, fs_div="CFS", disclosed_at=date(2022, 4, 1),
                         evidence_ids=["evidence"])


def case(cq, inputs, **expect):
    return run.GoldenCase(cq=cq, input=inputs, expect=expect, verified_by="fixture")


def records(m2_failures=()):
    m1 = [f"CQ-01_{i}.yaml" for i in range(20)]
    m2 = [f"CQ-{name}.yaml" for name in ("13_1", "13_2", "13_3", "15_1", "15_2", "16_1", "16_2")]
    return [(name, ["failure"] if name in m2_failures else [], 1, 2) for name in m1 + m2]


def test_threshold_and_mandatory_cases(tmp_path):
    result = records(("CQ-13_1.yaml",))
    assert run.m2_summary(result) == (26, 27, 26, True)
    assert run.m2_summary(records(("CQ-13_1.yaml", "CQ-15_1.yaml"))) == (25, 27, 26, False)
    assert run.m2_summary(records(("CQ-16_2.yaml",)))[3] is False
    assert run.m2_summary(records(("CQ-01_0.yaml",)))[3] is False
    report = tmp_path / "report.md"
    run.write_report(report, result, False, "M2")
    text = report.read_text(encoding="utf-8")
    assert "26/27 passed" in text and "96.30%" in text and "ceil(0.95 × 27) = 26" in text


def test_m1_ignores_m2_yaml(tmp_path):
    (tmp_path / "CQ-07_1.yaml").write_text("cq: CQ-07\ninput: {}\nexpect: {type: rows, rows: []}\nverified_by: test")
    (tmp_path / "CQ-13_1.yaml").write_text("invalid: [")
    assert [name for name, _ in run.load_cases(tmp_path, "M1")] == ["CQ-07_1.yaml"]
    with pytest.raises(ValueError, match="CQ-13_1"):
        run.load_cases(tmp_path, "M2")


@pytest.mark.parametrize("cq,expect,input_extra", [
    ("CQ-13", {"type": "rows", "rows": []}, {}),
    ("CQ-16", {"type": "no_data", "control_years": [2021]}, {"year": 2025}),
])
def test_empty_case_rejects_missing_entity(cq, expect, input_extra):
    golden = case(cq, {"entity_id": "member", "as_of": AS_OF, **input_extra}, **expect)
    svc = SimpleNamespace(get_entity=lambda _: None, get_relations=lambda *a, **kw: [],
                          get_financials=lambda *a, **kw: [])
    issues, *_ = run.evaluate(svc, None, golden, set(), samples=1)
    assert "entity missing" in issues


def test_no_data_requires_nonempty_nonzero_control():
    golden = case("CQ-16", {"entity_id": "member", "year": 2025, "as_of": AS_OF},
                  type="no_data", control_years=[2021])
    svc = SimpleNamespace(get_entity=lambda _: object(), get_financials=lambda *a, **kw: [],
                          get_evidence=lambda _: [evidence("DART_API", RECEIPT)])
    assert "control years missing financial facts" in run.evaluate(svc, None, golden, {RECEIPT}, samples=1)[0]
    svc.get_financials = lambda entity_id, years, as_of: [fact(2021, 0)] if years == [2021] else []
    assert "zero-valued control fact" in run.evaluate(svc, None, golden, {RECEIPT}, samples=1)[0]
    svc.get_financials = lambda entity_id, years, as_of: [fact(2021)] if years == [2021] else []
    assert run.evaluate(svc, None, golden, {RECEIPT}, samples=1)[0] == []


def test_ftc_locator_and_dart_receipt_validation():
    svc = SimpleNamespace(get_evidence=lambda _: [evidence("FTC_API")])
    manifest = {("affiliationCompSttusList", "202605", "K3000135"): 1}
    assert run.audit_evidence(svc, [edge()], set(), ftc_locators=[LOCATOR])[1] == []
    assert run.audit_evidence(svc, [edge()], set(), ftc_locators=[], manifest=manifest)[1] == []
    assert run.audit_evidence(svc, [edge()], set(), ftc_locators=[])[1] == ["evidence: invalid FTC evidence locator"]
    svc.get_evidence = lambda _: [evidence("DART_API", RECEIPT)]
    assert run.audit_evidence(svc, [edge()], set(), ftc_locators=[LOCATOR])[1] == [
        "evidence: receipt absent from reference"]


def test_cli_merges_receipt_files(monkeypatch, tmp_path):
    files = [tmp_path / "a.txt", tmp_path / "b.txt"]
    second = "20250317000929"
    for path, receipt in zip(files, [RECEIPT, second]):
        path.write_text(receipt + "\n")
    monkeypatch.setattr(run, "load_cases", lambda *_: [(name, None) for name, *_ in records()])
    monkeypatch.setattr(run, "_ftc_manifest", dict)
    monkeypatch.setattr(run, "real_service", lambda: nullcontext(object()))
    monkeypatch.setattr(run, "PathFinder", lambda *a, **kw: None)

    def evaluate(svc, finder, case, receipts, **kw):
        assert receipts == {RECEIPT, second}
        return [], 1, 2

    monkeypatch.setattr(run, "evaluate", evaluate)
    assert run.main(["--milestone", "M2", "--report", str(tmp_path / "report.md"),
                     "--verified-receipts", str(files[0]), "--verified-receipts", str(files[1])]) == 0


def test_structured_projection_column_values():
    group = Entity(entity_id="group", kind="GROUP", name_ko="Group", controlling_person_name="Owner",
                   group_category="DISCLOSURE_SUBJECT")
    member = Entity(entity_id="member", kind="ORG", name_ko="Member", market="KOSPI")
    svc = SimpleNamespace(get_entity={"group": group, "member": member}.get,
                          get_relations=lambda *a, **kw: [edge()],
                          get_relation=lambda _: edge(), get_evidence=lambda _: [evidence("FTC_API")],
                          get_financials=lambda **kw: [fact(2025)])
    common = {"entity_id": "member", "as_of": AS_OF}
    assert query(svc, None, "CQ-13", common)[0] == [
        ["group", "Group", "Owner", "DISCLOSURE_SUBJECT", "member", "Member", "KOSPI", True, "STRUCTURED_API",
         "FTC_API", "2026-05-01", "rel"]]
    assert query(svc, None, "CQ-15", {"relation_id": "rel", "as_of": AS_OF})[0] == [
        ["MEMBER_OF_GROUP", "STRUCTURED_API", 1, None, None, None, None, "evidence", "FTC_API",
         None, None, "affiliationCompSttusList", None, LOCATOR, None, None, None]]
    assert query(svc, None, "CQ-16", {**common, "year": 2025})[0] == [
        [2025, "REVENUE", 123, "CFS", "2022-04-01", "fact"]]
