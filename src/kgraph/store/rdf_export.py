"""Export the Neo4j graph using the F-10 IRI and datatype mapping."""
from __future__ import annotations

import argparse
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SH, SKOS, XSD

from kgraph.query.service import GraphService

ROOT = Path(__file__).resolve().parents[3]
ONTOLOGY = ROOT / "ontology/kgraph.ttl"
SHAPES = ROOT / "ontology/shapes.ttl"
BASE = "https://w3id.org/kgraph/"
KG = Namespace(BASE + "ontology/")
SECTOR = URIRef("https://spec.edmcouncil.org/fibo/ontology/FND/Arrangements/ClassificationSchemes/IndustrySectorClassifier")
LISTED_MARKETS = {"KOSPI", "KOSDAQ", "KONEX"}
ENTITY_TYPES = {"ORG": KG.Organization, "PERSON": KG.Person, "GROUP": KG.BusinessGroup,
                "ANONYMOUS": KG.AnonymousCounterparty}
RELATION_TYPES = {
    "HOLDS_SHARES": (KG.ShareholdingRelation, KG.shareholder, KG.investee),
    "MEMBER_OF_GROUP": (KG.GroupMembership, KG.groupMember, KG.group),
    "GUARANTEES": (KG.GuaranteeRelation, KG.guarantor, KG.guaranteedParty),
    "CREDIT_ENHANCEMENT": (KG.CreditEnhancementRelation, KG.enhancementProvider, KG.enhancementBeneficiary),
    "SUPPLIES_TO": (KG.SupplyRelation, KG.supplier, KG.customer),
}
ENTITY_FIELDS = ("entity_id", "name_ko", "name_en", "stock_code", "corp_reg_no", "biz_reg_no",
                 "is_resolved", "controlling_person_name", "group_category")
RELATION_DATES = ("basis_date", "disclosed_at", "valid_to", "start_date", "end_date")
RELATION_DECIMALS = ("confidence", "share_ratio", "sales_ratio", "purchase_ratio")
RELATION_INTEGERS = ("share_count", "book_value_krw", "source_row_count", "amount_krw")
RELATION_TEXT = ("relation_id", "share_class", "holder_role", "holder_relation_raw", "acquisition_purpose",
                 "currency", "amount_basis", "creditor_name", "enhancement_type", "product")
EVIDENCE_FIELDS = ("evidence_id", "rcept_no", "report_name", "bsns_year", "api_endpoint",
                   "doc_locator", "snippet", "section_id", "source_text_sha1")


@dataclass(frozen=True)
class ShaclFinding:
    severity: str
    focus: str | None
    path: str | None
    message: str


@dataclass(frozen=True)
class ShaclReport:
    conforms: bool
    violations: tuple[ShaclFinding, ...]
    warnings: tuple[ShaclFinding, ...]
    information: tuple[ShaclFinding, ...]


def _iri(kind: str, value: str) -> URIRef:
    prefix = {"relation": "rel:", "evidence": "ev:", "financial-fact": "fin:", "extraction": "ext:"}
    suffix = value.replace(":", "-") if kind == "entity" else value.removeprefix(prefix[kind])
    return URIRef(f"{BASE}id/{kind}/{quote(suffix, safe='')}")


def _code(kind: str, value: str) -> URIRef:
    return URIRef(f"{BASE}code/{kind}/{quote(value, safe='')}")


def _write_fields(graph: Graph, subject: URIRef, row: dict, keys: Iterable[str], datatype=None) -> None:
    for key in keys:
        value = row.get(key)
        if value is None:
            continue
        name, *tail = key.split("_")
        predicate = KG[name + "".join(word.capitalize() for word in tail)]
        _write_literal(graph, subject, predicate, value, datatype)


def _write_literal(graph: Graph, subject: URIRef, predicate: URIRef, value, datatype=None) -> None:
    if value is None:
        return
    if datatype in (XSD.decimal, XSD.integer):
        number = Decimal(str(value))
        if not number.is_finite():
            raise ValueError(f"Non-finite numeric value at {subject}, {predicate}")
        if datatype == XSD.integer and number != number.to_integral_value():
            raise ValueError(f"Non-integral numeric value at {subject}, {predicate}")
        value = int(number) if datatype == XSD.integer else number
    elif datatype == XSD.date and hasattr(value, "to_native"):
        value = value.to_native()
    graph.add((subject, predicate, Literal(value, datatype=datatype)))


def _links(graph: Graph, subject: URIRef, row: dict) -> None:
    for ident in row.get("evidence_ids") or []:
        graph.add((subject, KG.hasEvidence, _iri("evidence", ident)))


def _industry(graph: Graph, code: str) -> URIRef:
    node, division = _code("ksic", code), _code("ksic", code[:2])
    for iri, value in ((node, code), (division, code[:2])):
        graph.add((iri, RDF.type, SKOS.Concept))
        graph.add((iri, RDF.type, SECTOR))
        graph.add((iri, SKOS.inScheme, KG.KsicScheme))
        graph.add((iri, SKOS.notation, Literal(value)))
    if node != division:
        graph.add((node, SKOS.broader, division))
    return node


def build_graph(*, entities, relations, evidence, financials=(), activities=()) -> Graph:
    """Map Neo4j property records or equivalent local records to RDF."""
    graph = Graph()
    graph.bind("kg", KG)
    for row in entities:
        subject = _iri("entity", row["entity_id"])
        kind = row["kind"]
        graph.add((subject, RDF.type, KG.Entity))
        graph.add((subject, RDF.type, ENTITY_TYPES[kind]))
        _write_fields(graph, subject, row, ENTITY_FIELDS)
        for alias in row.get("aliases") or []:
            graph.add((subject, KG.alias, Literal(alias)))
        if kind == "ORG":
            market = row.get("market") or "UNKNOWN"
            graph.add((subject, KG.market, _code("market", market)))
            if market in LISTED_MARKETS:
                graph.add((subject, RDF.type, KG.ListedCompany))
            if row.get("induty_code"):
                graph.add((subject, KG.industry, _industry(graph, row["induty_code"])))
        _links(graph, subject, row)
    for row in evidence:
        subject = _iri("evidence", row["evidence_id"])
        graph.add((subject, RDF.type, KG.Evidence))
        graph.add((subject, KG.sourceType, _code("source-type", row["source_type"])))
        _write_fields(graph, subject, row, EVIDENCE_FIELDS)
        _write_literal(graph, subject, KG.rceptDate, row.get("rcept_dt"), XSD.date)
        _write_literal(graph, subject, KG.viewerUrl, row.get("url"), XSD.anyURI)
        if row.get("filer_id"):
            graph.add((subject, KG.filer, _iri("entity", row["filer_id"])))
    for row in relations:
        subject = _iri("relation", row["relation_id"])
        rel_type, source, target = RELATION_TYPES[row["rel_type"]]
        graph.add((subject, RDF.type, rel_type))
        graph.add((subject, source, _iri("entity", row["src_id"])))
        graph.add((subject, target, _iri("entity", row["dst_id"])))
        graph.add((subject, KG.method, _code("method", row["method"])))
        _write_fields(graph, subject, row, RELATION_TEXT)
        _write_fields(graph, subject, row, RELATION_DATES, XSD.date)
        _write_fields(graph, subject, row, RELATION_DECIMALS, XSD.decimal)
        _write_fields(graph, subject, row, RELATION_INTEGERS, XSD.integer)
        _write_literal(graph, subject, KG.amountOriginal, row.get("amount_orig"), XSD.decimal)
        if row.get("extraction_id"):
            graph.add((subject, KG.extractedBy, _iri("extraction", row["extraction_id"])))
        _links(graph, subject, row)
    for row in financials:
        subject = _iri("financial-fact", row["fact_id"])
        graph.add((subject, RDF.type, KG.FinancialFact))
        graph.add((subject, KG.reportingEntity, _iri("entity", row["entity_id"])))
        graph.add((subject, KG.account, _code("account", row["account"])))
        _write_fields(graph, subject, row, ("fact_id", "fs_div"))
        _write_fields(graph, subject, row, ("fiscal_year", "value_krw"), XSD.integer)
        _write_fields(graph, subject, row, ("disclosed_at",), XSD.date)
        _links(graph, subject, row)
    for row in activities:
        subject = _iri("extraction", row["extraction_id"])
        graph.add((subject, RDF.type, KG.ExtractionActivity))
        _write_fields(graph, subject, row, ("extraction_id", "model_id", "prompt_version", "rule_version",
                                             "pipeline_version"))
    return graph


def _entity_rows(service, ids):
    return [row["p"] for row in service._run(
        "MATCH (n:Entity) WHERE $ids IS NULL OR n.entity_id IN $ids RETURN properties(n) AS p", ids=ids)]


def _fetch(service: GraphService, ids: list[str] | None, as_of: date | None) -> Graph:
    entities = {row["entity_id"]: row for row in _entity_rows(service, ids)}
    relations = [row["p"] | {"rel_type": row["kind"], "src_id": row["src"], "dst_id": row["dst"]}
                 for row in service._run(
                     "MATCH (s:Entity)-[r]->(t:Entity) WHERE type(r) IN $types "
                     "AND ($ids IS NULL OR (s.entity_id IN $ids AND t.entity_id IN $ids)) "
                     "AND ($cutoff IS NULL OR (r.disclosed_at <= $cutoff "
                     "AND (r.valid_to IS NULL OR r.valid_to > $cutoff))) "
                     "RETURN properties(r) AS p, type(r) AS kind, s.entity_id AS src, t.entity_id AS dst",
                     ids=ids, cutoff=as_of, types=list(RELATION_TYPES),
                 )]
    financials = [row["p"] for row in service._run(
        "MATCH (n:FinancialFact) WHERE ($ids IS NULL OR n.entity_id IN $ids) "
        "AND ($cutoff IS NULL OR n.disclosed_at <= $cutoff) RETURN properties(n) AS p",
        ids=ids, cutoff=as_of)]
    activity_ids = sorted({row["extraction_id"] for row in relations if row.get("extraction_id")})
    activities = [row["p"] for row in service._run(
        "MATCH (n:ExtractionActivity) WHERE $ids IS NULL OR n.extraction_id IN $ids RETURN properties(n) AS p",
        ids=None if ids is None else activity_ids)]
    evidence = {}
    if ids is None:
        evidence = {row["p"]["evidence_id"]: row["p"] for row in
                    service._run("MATCH (n:Evidence) RETURN properties(n) AS p")}
    else:
        pending = {ident for row in [*entities.values(), *relations, *financials]
                   for ident in row.get("evidence_ids") or []}
        while pending:
            collected = service.get_evidence(sorted(pending))
            evidence.update({item.evidence_id: item.model_dump() for item in collected})
            filers = sorted({item.filer_id for item in collected if item.filer_id} - entities.keys())
            additions = _entity_rows(service, filers) if filers else []
            entities.update({row["entity_id"]: row for row in additions})
            pending = {ident for row in additions for ident in row.get("evidence_ids") or []} - evidence.keys()
    return build_graph(entities=entities.values(), relations=relations, evidence=evidence.values(),
                       financials=financials, activities=activities)


def write_turtle(graph: Graph, out_path: Path) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=out_path.parent, suffix=".ttl", delete=False) as handle:
        path = Path(handle.name)
    try:
        graph.serialize(destination=path, format="turtle", encoding="utf-8")
        path.replace(out_path)
    finally:
        path.unlink(missing_ok=True)
    return len(graph)


def export_rdf(out_path: Path, entity_ids: list[str] | None = None, as_of: date | None = None,
               *, service: GraphService | None = None) -> int:
    if service is None:
        with GraphService() as connection:
            return export_rdf(out_path, entity_ids, as_of, service=connection)
    graph = _fetch(service, None if entity_ids is None else sorted(set(entity_ids)), as_of)
    return write_turtle(graph, Path(out_path))


def validate_shacl(ttl_path: Path, shapes_path: Path = SHAPES) -> ShaclReport:
    data = Graph().parse(ttl_path, format="turtle")
    data.parse(ONTOLOGY, format="turtle")
    shapes = Graph().parse(shapes_path, format="turtle")
    conforms, report, _ = validate(data, shacl_graph=shapes, inference="none", advanced=True,
                                    allow_warnings=True, allow_infos=True)

    def optional(result, prop):
        value = report.value(result, prop)
        return None if value is None else str(value)

    by_severity = {SH.Violation: [], SH.Warning: [], SH.Info: []}
    for result in report.subjects(RDF.type, SH.ValidationResult):
        severity = report.value(result, SH.resultSeverity)
        by_severity.get(severity, by_severity[SH.Violation]).append(
            ShaclFinding(str(severity), optional(result, SH.focusNode), optional(result, SH.resultPath),
                         optional(result, SH.resultMessage) or ""))
    ordered = [tuple(sorted(findings, key=lambda f: (f.focus or "", f.path or "", f.message)))
               for findings in by_severity.values()]
    return ShaclReport(bool(conforms) and not ordered[0], *ordered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--entity-id", action="append")
    parser.add_argument("--as-of", type=date.fromisoformat)
    parser.add_argument("--validate", action="store_true")
    args = parser.parse_args(argv)
    count = export_rdf(args.out, args.entity_id, args.as_of)
    print(f"Exported {count} triples to {args.out}")
    if args.validate:
        report = validate_shacl(args.out)
        print(f"SHACL violations={len(report.violations)} warnings={len(report.warnings)}")
        for item in (*report.violations, *report.warnings):
            print(f"{item.severity} {item.focus} {item.path} {item.message}")
        return 0 if report.conforms else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
