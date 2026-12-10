"""CLI: python -m kgraph.store.load --all [--input-dir data/normalized]

순서: ensure_schema -> entities -> evidence -> extraction_activities -> relations
      -> financials -> compute_valid_to -> events -> hubs -> resample -> coverage.

입력 파일 탐색(둘 다 지원): `{input_dir}/{kind}/*.jsonl`(F-00 교환 포맷) 또는 `{input_dir}/{kind}.jsonl`(픽스처).
kind = entities, evidence, extraction_activities, relations, events, financials.
접속 정보는 환경변수/.env(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)에서만 읽는다.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel

from kgraph.common.config import get_settings
from kgraph.common.io import read_jsonl
from kgraph.common.models import Entity, Event, Evidence, ExtractionActivity, FinancialFact, Relation

from .loader import GraphLoader, load_ftc_completeness, load_hub_ids

DEFAULT_HUB_FILE = Path("config/hub_nodes.yaml")
T = TypeVar("T", bound=BaseModel)


def find_files(input_dir: Path, kind: str) -> list[Path]:
    files = sorted((input_dir / kind).glob("*.jsonl")) if (input_dir / kind).is_dir() else []
    flat = input_dir / f"{kind}.jsonl"
    if flat.is_file():
        files.append(flat)
    return files


def read_kind(input_dir: Path, kind: str, model: type[T]) -> Iterator[T]:
    for f in find_files(input_dir, kind):
        yield from read_jsonl(f, model)


def run_all(loader: GraphLoader, input_dir: Path, hub_file: Path | None = DEFAULT_HUB_FILE, *,
            ftc_manifest: Path | None = None) -> dict:
    completeness = load_ftc_completeness(ftc_manifest) if ftc_manifest is not None else None
    out: dict = {}
    loader.ensure_schema()
    out["entities"] = loader.load_entities(read_kind(input_dir, "entities", Entity)).model_dump()
    out["evidence"] = loader.load_evidence(read_kind(input_dir, "evidence", Evidence)).model_dump()
    out["extraction_activities"] = loader.load_extraction_activities(
        read_kind(input_dir, "extraction_activities", ExtractionActivity)).model_dump()
    out["relations"] = loader.load_relations(read_kind(input_dir, "relations", Relation)).model_dump()
    if find_files(input_dir, "financials"):
        out["financials"] = loader.load_financials(read_kind(input_dir, "financials", FinancialFact)).model_dump()
    out["valid_to"] = loader.compute_valid_to(ftc_completeness=completeness).model_dump()
    if find_files(input_dir, "events"):
        out["events"] = loader.load_events(read_kind(input_dir, "events", Event)).model_dump()
    if hub_file is not None:
        out["hubs"] = loader.apply_hubs(load_hub_ids(hub_file))
    loader.resample_indexes()
    out["coverage"] = loader.coverage()
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m kgraph.store.load", description="정규화 JSONL을 Neo4j에 적재")
    p.add_argument("--all", action="store_true", help="전체 순서 실행(필수)")
    p.add_argument("--input-dir", type=Path, default=None, help="기본: {DATA_DIR}/normalized")
    p.add_argument("--hub-file", type=Path, default=DEFAULT_HUB_FILE)
    p.add_argument("--no-hubs", action="store_true", help=":Hub 부여 단계 건너뛰기")
    p.add_argument("--ftc-manifest", type=Path, help="공정위 지정년월 완전 수집 판정용 JSONL")
    args = p.parse_args(argv)
    if not args.all:
        p.error("--all 이 필요합니다")
    settings = get_settings()
    input_dir = args.input_dir or (settings.data_dir / "normalized")
    with GraphLoader(settings) as loader:
        result = run_all(loader, input_dir, None if args.no_hubs else args.hub_file,
                         ftc_manifest=args.ftc_manifest)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2, default=str)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
