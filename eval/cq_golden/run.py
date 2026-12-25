"""Run golden questions against a preloaded graph."""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Literal
from urllib.parse import parse_qs

import yaml
from neo4j import READ_ACCESS, GraphDatabase, NotificationDisabledClassification
from pydantic import BaseModel, Field

from kgraph.common.config import get_settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Evidence
from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

from .queries import path_rows, query

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = 50
RECEIPT = re.compile(r"[0-9]{14}")
M2_CQS = {"CQ-13", "CQ-15", "CQ-16"}
NO_DATA_CASE = "CQ-16_2.yaml"


class Expectation(BaseModel):
    type: Literal["rows", "path_exists", "no_data"]
    rows: list[list] | None = None
    must_include_relation_evidence: list[str] = Field(default_factory=list)
    ftc_locators: list[str] = Field(default_factory=list)
    control_years: list[int] = Field(default_factory=list)


class GoldenCase(BaseModel):
    cq: Literal["CQ-01", "CQ-02", "CQ-03", "CQ-04", "CQ-05", "CQ-06", "CQ-07", "CQ-08", "CQ-09",
                "CQ-13", "CQ-15", "CQ-16"]
    input: dict
    expect: Expectation
    verified_by: str = Field(min_length=1)


def load_cases(directory: Path, milestone="M1"):
    cases = []
    for path in sorted(directory.glob("CQ-??_*.yaml")):
        if milestone == "M1" and not path.name.startswith("CQ-0"):
            continue
        try:
            case = GoldenCase.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
            if not path.stem.startswith(case.cq + "_"):
                raise ValueError("filename CQ does not match")
            if case.expect.type == "rows" and case.expect.rows is None:
                raise ValueError("rows expectation requires rows")
            if case.expect.type == "path_exists" and case.cq != "CQ-04":
                raise ValueError("path_exists requires CQ-04")
            if case.expect.type == "no_data" and (case.cq != "CQ-16" or not case.expect.control_years):
                raise ValueError("no_data requires CQ-16 and control_years")
        except (ValueError, yaml.YAMLError) as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        cases.append((path.name, case))
    if not cases:
        raise ValueError(f"no M1 golden cases in {directory}")
    return cases


def _known_ftc_locator(ev, locators, manifest):
    if not ev.api_endpoint or not ev.doc_locator:
        return False
    if ev.doc_locator in locators:
        return True
    params = parse_qs(ev.doc_locator)
    expected_fields = {"presentnYear", "unityGrupCode", "pageNo", "numOfRows"}
    if params.keys() != expected_fields or any(len(values) != 1 for values in params.values()):
        return False
    page, size = params["pageNo"][0], params["numOfRows"][0]
    key = (ev.api_endpoint, params["presentnYear"][0], params["unityGrupCode"][0])
    return size == "1000" and page.isascii() and page.isdecimal() and 1 <= int(page) <= manifest.get(key, 0)


def audit_evidence(svc, edges, receipts, *, ftc_locators=None, manifest=None):
    ids = set()
    issues = []
    for edge in edges:
        if not edge.evidence_ids:
            identifier = getattr(edge, "relation_id", None) or edge.fact_id
            issues.append(f"{identifier}: no evidence IDs")
        ids.update(edge.evidence_ids)
        ids.update(getattr(edge, "props", {}).get("alt_evidence_ids", []))
    found = {ev.evidence_id: ev for ev in svc.get_evidence(sorted(ids))} if ids else {}
    for eid in sorted(ids):
        ev = found.get(eid)
        if ev is None:
            issues.append(f"{eid}: evidence missing")
        elif ftc_locators is not None and ev.source_type == "FTC_API":
            if not _known_ftc_locator(ev, ftc_locators, manifest or {}):
                issues.append(f"{eid}: invalid FTC evidence locator")
        elif not RECEIPT.fullmatch(ev.rcept_no or ""):
            issues.append(f"{eid}: invalid DART receipt")
        elif ev.rcept_no not in receipts:
            issues.append(f"{eid}: receipt absent from reference")
    return found, issues


def evaluate(svc, finder, case, receipts, samples=SAMPLES, *, manifest=None):
    timings = []
    args = (svc, finder, case.cq, case.input)
    for _ in range(samples):
        start = perf_counter()
        result, edges = query(*args)
        timings.append((perf_counter() - start) * 1000)
    m2 = case.cq in M2_CQS
    evidence, issues = audit_evidence(svc, edges, receipts,
                                      ftc_locators=case.expect.ftc_locators if m2 else None,
                                      manifest=manifest)
    if m2 and (case.expect.rows == [] or case.expect.type == "no_data"):
        entity_id = case.input.get("entity_id")
        if entity_id is None or svc.get_entity(entity_id) is None:
            issues.append("entity missing")
    if case.expect.type == "path_exists":
        if not result:
            issues.append("expected a path")
    elif case.expect.type == "no_data":
        if result:
            issues.append("expected no financial facts for the target years")
        as_of = case.input.get("as_of")
        if isinstance(as_of, str):
            as_of = date.fromisoformat(as_of)
        control = svc.get_financials(case.input["entity_id"], years=case.expect.control_years, as_of=as_of)
        if set(case.expect.control_years) - {fact.fiscal_year for fact in control}:
            issues.append("control years missing financial facts")
        if any(fact.value_krw == 0 for fact in control):
            issues.append("zero-valued control fact")
        control_evidence, control_issues = audit_evidence(svc, control, receipts, ftc_locators=[], manifest=manifest)
        evidence.update(control_evidence)
        issues.extend(control_issues)
    else:
        rows = path_rows(svc, result, evidence) if case.cq == "CQ-04" else result
        if Counter(map(tuple, rows)) != Counter(map(tuple, case.expect.rows)):
            issues.append(f"expected {case.expect.rows!r}, got {rows!r}")
    required = set(case.expect.must_include_relation_evidence)
    if required - {ev.rcept_no for ev in evidence.values()}:
        issues.append("required DART receipts missing from result")
    if set(case.expect.ftc_locators) - {ev.doc_locator for ev in evidence.values() if ev.source_type == "FTC_API"}:
        issues.append("required FTC locators missing from result")
    timings.sort()
    return issues, median(timings), timings[math.ceil(len(timings) * .95) - 1]


def m2_summary(records):
    passed = sum(not issues for _, issues, _, _ in records)
    total = len(records)
    minimum = math.ceil(0.95 * total)
    m1 = [(name, issues) for name, issues, _, _ in records if name[:5] not in M2_CQS]
    no_data_passed = any(name == NO_DATA_CASE and not issues for name, issues, _, _ in records)
    success = (len(m1) == 20 and total - len(m1) >= 7 and all(not issues for _, issues in m1)
               and passed >= minimum and no_data_passed)
    return passed, total, minimum, success


def write_report(path, records, fixture, milestone="M1"):
    passed = sum(not issues for _, issues, _, _ in records)
    lines = ["# M1 CQ golden report", "", f"{passed}/{len(records)} passed ({SAMPLES} samples per case).",
             "Fixture receipts only. SC-04/05/06 on real data remain unmeasured." if fixture
             else "Receipt verification uses the supplied offline DART reference.",
             "", "| Case | Result | p50 ms | p95 ms |", "| --- | --- | ---: | ---: |"]
    if milestone == "M2":
        passed, total, minimum, success = m2_summary(records)
        lines[0] = "# M2 CQ golden report"
        lines[2] += f" Rate: {passed / total:.2%}."
        lines[3:3] = [f"Threshold: ceil(0.95 × {total}) = {minimum}, M1 20/20 and CQ-16_2 PASS.",
                      f"Verdict: {'PASS' if success else 'FAIL'}."]
    for name, issues, p50, p95 in records:
        lines.append(f"| {name} | {'FAIL' if issues else 'PASS'} | {p50:.2f} | {p95:.2f} |")
    for name, issues, _, _ in records:
        for issue in issues:
            lines.append(f"\n- {name} — {issue}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class _ReadDriver:
    def __init__(self, driver):
        self.driver = driver

    def session(self, **kwargs):
        return self.driver.session(default_access_mode=READ_ACCESS, **kwargs)


@contextmanager
def real_service():
    settings = get_settings()
    settings.require("neo4j_uri", "neo4j_user", "neo4j_password")
    if not str(settings.neo4j_uri).rstrip("/").endswith(":7687"):
        raise ValueError("real-data evaluation requires Neo4j on port 7687")
    with GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_user, settings.neo4j_password.get_secret_value()),
        notifications_disabled_classifications=[NotificationDisabledClassification.UNRECOGNIZED],
    ) as driver:
        yield GraphService(settings, driver=_ReadDriver(driver))


def _ftc_manifest():
    path = ROOT / "data/normalized/ftc/manifests/ftc.jsonl"
    with path.open(encoding="utf-8") as source:
        return {(row["endpoint"].removesuffix("Api"), row["presentn_ym"], row["group_code"]): row["pages"]
                for row in map(json.loads, source) if row["status"] == "OK"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--milestone", required=True, choices=["M1", "M2"])
    parser.add_argument("--fixtures", action="store_true", help="Evaluate an already loaded mini_graph fixture")
    parser.add_argument("--gold", type=Path)
    parser.add_argument("--verified-receipts", type=Path, action="append",
                        help="Verified DART receipt numbers, one per line (repeatable)")
    parser.add_argument("--report", type=Path, default=ROOT / "eval" / "reports" / f"cq_{date.today()}.md")
    args = parser.parse_args(argv)
    if args.fixtures and args.milestone == "M2":
        parser.error("--fixtures is only available for M1")
    if not args.fixtures and args.verified_receipts is None:
        parser.error("--verified-receipts is required for real-data evaluation")
    directory = args.gold or Path(__file__).parent
    if args.fixtures and args.gold is None:
        directory /= "fixtures"
    try:
        cases = load_cases(directory, args.milestone)
        if args.fixtures:
            receipts = {ev.rcept_no for ev in read_jsonl(
                ROOT / "tests/fixtures/mini_graph/evidence.jsonl", Evidence)}
        else:
            receipts = {receipt for path in args.verified_receipts
                        for receipt in path.read_text(encoding="utf-8").split()}
            if not receipts or any(not RECEIPT.fullmatch(receipt) for receipt in receipts):
                raise ValueError("invalid or empty DART receipt reference")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    records = []
    manifest = _ftc_manifest() if args.milestone == "M2" else None
    with (GraphService() if args.fixtures else real_service()) as svc:
        finder = PathFinder(svc, hub_ids=[] if args.fixtures else None)
        for name, case in cases:
            records.append((name, *evaluate(svc, finder, case, receipts, manifest=manifest)))
    write_report(args.report, records, args.fixtures, args.milestone)
    print(args.report)
    if args.milestone == "M2":
        return int(not m2_summary(records)[3])
    return int(any(issues for _, issues, _, _ in records))


if __name__ == "__main__":
    raise SystemExit(main())
