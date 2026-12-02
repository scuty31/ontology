"""Run M1 golden questions against a preloaded graph."""
from __future__ import annotations

import argparse
import math
import re
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import median
from time import perf_counter
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from kgraph.common.io import read_jsonl
from kgraph.common.models import Evidence
from kgraph.query.paths import PathFinder
from kgraph.query.service import GraphService

from .queries import path_rows, query

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = 50
RECEIPT = re.compile(r"[0-9]{14}")


class Expectation(BaseModel):
    type: Literal["rows", "path_exists"]
    rows: list[list] | None = None
    must_include_relation_evidence: list[str] = Field(default_factory=list)


class GoldenCase(BaseModel):
    cq: Literal["CQ-01", "CQ-02", "CQ-03", "CQ-04", "CQ-05", "CQ-06", "CQ-07", "CQ-08", "CQ-09"]
    input: dict
    expect: Expectation
    verified_by: str = Field(min_length=1)


def load_cases(directory: Path):
    cases = []
    for path in sorted(directory.glob("CQ-??_*.yaml")):
        try:
            case = GoldenCase.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
            if not path.stem.startswith(case.cq + "_"):
                raise ValueError("filename CQ does not match")
            if case.expect.type == "rows" and case.expect.rows is None:
                raise ValueError("rows expectation requires rows")
            if case.expect.type == "path_exists" and case.cq != "CQ-04":
                raise ValueError("path_exists requires CQ-04")
        except (ValueError, yaml.YAMLError) as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        cases.append((path.name, case))
    if not cases:
        raise ValueError(f"no M1 golden cases in {directory}")
    return cases


def audit_evidence(svc, edges, receipts):
    ids = set()
    issues = []
    for edge in edges:
        if not edge.evidence_ids:
            issues.append(f"{edge.relation_id}: no evidence IDs")
        ids.update(edge.evidence_ids)
        ids.update(edge.props.get("alt_evidence_ids", []))
    found = {ev.evidence_id: ev for ev in svc.get_evidence(sorted(ids))} if ids else {}
    for eid in sorted(ids):
        ev = found.get(eid)
        if ev is None:
            issues.append(f"{eid}: evidence missing")
        elif not RECEIPT.fullmatch(ev.rcept_no or ""):
            issues.append(f"{eid}: invalid DART receipt")
        elif ev.rcept_no not in receipts:
            issues.append(f"{eid}: receipt absent from reference")
    return found, issues


def evaluate(svc, finder, case, receipts, samples=SAMPLES):
    timings = []
    args = (svc, finder, case.cq, case.input)
    for _ in range(samples):
        start = perf_counter()
        result, edges = query(*args)
        timings.append((perf_counter() - start) * 1000)
    evidence, issues = audit_evidence(svc, edges, receipts)
    if case.expect.type == "path_exists":
        if not result:
            issues.append("expected a path")
    else:
        rows = path_rows(svc, result, evidence) if case.cq == "CQ-04" else result
        if Counter(map(tuple, rows)) != Counter(map(tuple, case.expect.rows)):
            issues.append(f"expected {case.expect.rows!r}, got {rows!r}")
    required = set(case.expect.must_include_relation_evidence)
    if required - {ev.rcept_no for ev in evidence.values()}:
        issues.append("required DART receipts missing from result")
    timings.sort()
    return issues, median(timings), timings[math.ceil(len(timings) * .95) - 1]


def write_report(path, records, fixture):
    passed = sum(not issues for _, issues, _, _ in records)
    lines = ["# M1 CQ golden report", "", f"{passed}/{len(records)} passed ({SAMPLES} samples per case).",
             "Fixture receipts only. SC-04/05/06 on real data remain unmeasured." if fixture
             else "Receipt verification uses the supplied offline DART reference.",
             "", "| Case | Result | p50 ms | p95 ms |", "| --- | --- | ---: | ---: |"]
    for name, issues, p50, p95 in records:
        lines.append(f"| {name} | {'FAIL' if issues else 'PASS'} | {p50:.2f} | {p95:.2f} |")
    for name, issues, _, _ in records:
        for issue in issues:
            lines.append(f"\n- {name} — {issue}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--milestone", required=True, choices=["M1"])
    parser.add_argument("--fixtures", action="store_true", help="Evaluate an already loaded mini_graph fixture")
    parser.add_argument("--gold", type=Path)
    parser.add_argument("--verified-receipts", type=Path, help="Verified DART receipt numbers, one per line")
    parser.add_argument("--report", type=Path, default=ROOT / "eval" / "reports" / f"cq_{date.today()}.md")
    args = parser.parse_args(argv)
    if not args.fixtures and args.verified_receipts is None:
        parser.error("--verified-receipts is required for real-data evaluation")
    directory = args.gold or Path(__file__).parent
    if args.fixtures and args.gold is None:
        directory /= "fixtures"
    try:
        cases = load_cases(directory)
        if args.fixtures:
            receipts = {ev.rcept_no for ev in read_jsonl(
                ROOT / "tests/fixtures/mini_graph/evidence.jsonl", Evidence)}
        else:
            receipts = set(args.verified_receipts.read_text(encoding="utf-8").split())
            if not receipts or any(not RECEIPT.fullmatch(receipt) for receipt in receipts):
                raise ValueError("invalid or empty DART receipt reference")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    records = []
    with GraphService() as svc:
        finder = PathFinder(svc, hub_ids=[] if args.fixtures else None)
        for name, case in cases:
            records.append((name, *evaluate(svc, finder, case, receipts)))
    write_report(args.report, records, args.fixtures)
    print(args.report)
    return int(any(issues for _, issues, _, _ in records))


if __name__ == "__main__":
    raise SystemExit(main())
