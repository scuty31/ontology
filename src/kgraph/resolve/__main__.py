"""CLI: python -m kgraph.resolve --in data/normalized/raw_relations --out data/normalized

출력({out} 아래)
  relations/{입력 파일명}.jsonl   Relation (valid_to 없음)
  evidence/{입력 파일명}.jsonl    RawRelation이 싣고 온 Evidence(중복 제거)
  entities/unresolved.jsonl      UNR:·PER: 신규 엔터티 (is_resolved=false)
  entities/dart_directory.jsonl  corpCode 이름표로 해소된 비마스터 법인(비상장 등)
  resolve_report.csv             (역할, API, 제출회사, 원문명)별 해소 결과 — utf-8-sig
  resolve_summary.json / .md     방법별 해소율
  resolve_merged.csv             D-68 합산 그룹(같은 relation_id 원천 행 n>=2)과 이상치(지분율 상한 등)
  resolve_self_loops.csv         버린 자기 루프 행(보유자 = 피출자, D-68)
  resolve_exact_duplicates.csv   1회만 쓴 완전 중복 원천 행(D-79)
  resolve_person_groups.csv      한 보고서 안 같은 정리명 개인 그룹과 분리/합산 판정(D-78)
  resolve_duplicates.csv         합산 후에도 relation_id 중복이면(버그) — 종료 코드 2
"""
from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

from kgraph.common.config import get_settings
from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Entity, Evidence, Relation
from kgraph.ingest.dart.ownership import RawRelation, config_dir
from kgraph.resolve.directory import find_corpcode_zip, load_corpcode_directory
from kgraph.resolve.relations import (
    DuplicateRelationError,
    MergeRule,
    ResolveLog,
    find_duplicate_ids,
    resolve_relations,
)
from kgraph.resolve.report import render_summary_md, report_rows, summarize, write_report_csv
from kgraph.resolve.resolver import FuzzyParams, Resolver

log = logging.getLogger("kgraph.resolve")


def input_files(in_dirs: list[Path], recursive: bool) -> list[tuple[str, Path]]:
    """(출력 이름, 경로). 하위 폴더 파일은 'sub__name'. *.parts 폴더(F-03 진행 상태)는 제외."""
    out: list[tuple[str, Path]] = []
    for d in in_dirs:
        d = Path(d)
        if d.is_file():
            out.append((d.stem, d))
            continue
        files = d.rglob("*.jsonl") if recursive else d.glob("*.jsonl")
        for f in sorted(files):
            rel = f.relative_to(d)
            if any(p.endswith(".parts") for p in rel.parts[:-1]):
                continue
            out.append(("__".join([*rel.parts[:-1], f.stem]), f))
    names = [n for n, _ in out]
    if len(set(names)) != len(names):
        raise SystemExit(f"입력 파일 이름 충돌: {names}")
    return out


def _merge_entity(a: Entity, b: Entity) -> Entity:
    if a.is_resolved or not b.aliases:
        return a
    aliases = sorted(set(a.aliases) | set(b.aliases))[:5]
    return a.model_copy(update={"aliases": aliases})


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m kgraph.resolve", description="F-08 엔터티 해소")
    p.add_argument("--in", dest="in_dirs", type=Path, action="append", required=True,
                   help="RawRelation JSONL 폴더 또는 파일(여러 번 가능)")
    p.add_argument("--out", type=Path, required=True, help="출력 루트(예: data/normalized)")
    p.add_argument("--recursive", action="store_true", help="하위 폴더 JSONL도 읽기(*.parts 제외)")
    p.add_argument("--master", type=Path, default=None,
                   help="마스터 Entity JSONL(기본 {DATA_DIR}/normalized/entities/dart_master.jsonl)")
    p.add_argument("--corpcode-zip", type=Path, default=None,
                   help="corpCode ZIP 캐시(기본 {DATA_DIR}/raw/dart/corpCode/ 최신)")
    p.add_argument("--no-directory", action="store_true", help="corpCode 이름표를 쓰지 않음(마스터만)")
    p.add_argument("--alias-file", type=Path, default=None, help="기본 config/alias_overrides.csv")
    p.add_argument("--dup-rule", choices=["sum", "error"], default="sum",
                   help="같은 relation_id 행: sum(기본, D-68 합산) | error(합산 없이 중복이면 중단 — 진단용)")
    p.add_argument("--share-class-from-name", action=argparse.BooleanOptionalAction, default=True,
                   help="타법인출자 피출자명의 주식 종류 표기(보통주/우선주/종류주)를 props.share_class로(기본 켬, D-75; "
                        "--no-share-class-from-name 으로 끔)")
    p.add_argument("--fuzzy-pool", choices=["master", "all"], default=FuzzyParams.pool,
                   help="FUZZY 후보 풀(기본 master, D-76 — 이름표 후보는 EXACT·ALIAS만)")
    p.add_argument("--fuzzy-threshold", type=float, default=FuzzyParams.threshold)
    p.add_argument("--fuzzy-gap", type=float, default=FuzzyParams.gap)
    return p


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    data_dir = Path(get_settings().data_dir)
    master_path = args.master or data_dir / "normalized" / "entities" / "dart_master.jsonl"
    master = list(read_jsonl(master_path, Entity))
    directory: list[Entity] = []
    zip_path = None
    if not args.no_directory:
        zip_path = args.corpcode_zip or find_corpcode_zip(data_dir)
        if zip_path is None:
            log.warning("corpCode ZIP 캐시 없음 -> 마스터만 사용")
        else:
            directory = load_corpcode_directory(zip_path)
    alias_file = args.alias_file or (config_dir() / "alias_overrides.csv")
    # --no-directory: 이름표 ID를 가리키는 보정 행은 후보 풀에 없으므로 건너뛰고 메타에 기록(T-30)
    resolver = Resolver(master, alias_file if alias_file.exists() else None, directory=directory,
                        fuzzy=FuzzyParams(threshold=args.fuzzy_threshold, gap=args.fuzzy_gap, pool=args.fuzzy_pool),
                        unknown_override="skip" if args.no_directory else "error")
    for sk in resolver.skipped_overrides:
        log.warning("보정 파일 %d행 건너뜀(후보 풀에 없는 ID %s): %s", sk["line"], sk["entity_id"], sk["name_raw"])
    merge = MergeRule() if args.dup_rule == "sum" else None

    rlog = ResolveLog()
    out = Path(args.out)
    all_rel: list[Relation] = []
    entities: "OrderedDict[str, Entity]" = OrderedDict()
    per_file: dict[str, dict] = {}
    pending: list[tuple[str, list[Relation], list[Evidence]]] = []
    for name, path in input_files(args.in_dirs, args.recursive):
        try:
            rels, ents, evs = resolve_relations(read_jsonl(path, RawRelation), resolver, log=rlog, merge=merge,
                                               share_class_from_name=args.share_class_from_name)
        except DuplicateRelationError as e:
            dup_path = out / "resolve_duplicates.csv"
            _write_dups(dup_path, e, name)
            log.error("%s: %s -> %s", name, e, dup_path)
            return 2
        pending.append((name, rels, evs))
        all_rel.extend(rels)
        for ent in ents:
            entities[ent.entity_id] = _merge_entity(entities[ent.entity_id], ent) \
                if ent.entity_id in entities else ent
        per_file[name] = {"input": str(path), "relations": len(rels), "evidence": len(evs)}
    cross = find_duplicate_ids(all_rel)
    if cross:
        e = DuplicateRelationError(cross)
        _write_dups(out / "resolve_duplicates.csv", e, "(files)")
        log.error("파일 간 relation_id 중복: %s", e)
        return 2
    for name, rels, evs in pending:
        write_jsonl(out / "relations" / f"{name}.jsonl", rels)
        write_jsonl(out / "evidence" / f"{name}.jsonl", evs)
    unresolved = [e for e in entities.values() if not e.is_resolved]
    dir_ents = [e for e in entities.values() if e.is_resolved]
    write_jsonl(out / "entities" / "unresolved.jsonl", sorted(unresolved, key=lambda e: e.entity_id))
    write_jsonl(out / "entities" / "dart_directory.jsonl", sorted(dir_ents, key=lambda e: e.entity_id))

    _write_csv(out / "resolve_merged.csv",
               ["kind", "relation_id", "endpoint", "src_id", "dst_id", "rows", "share_ratio_in", "share_ratio_out"],
               [{"kind": "merge", **g} for g in rlog.merge_groups]
               + [{"kind": a["type"], "relation_id": a["relation_id"], "endpoint": a.get("endpoint", ""),
                   "src_id": a["src_id"], "dst_id": a["dst_id"],
                   "share_ratio_in": a["values"], "share_ratio_out": a.get("share_ratio_out")}
                  for a in rlog.anomalies])
    _write_csv(out / "resolve_exact_duplicates.csv",
               ["input_seq", "first_seq", "endpoint", "filer_id", "rcept_no", "src_name_raw", "dst_name_raw", "props"],
               rlog.exact_duplicate_rows)
    _write_csv(out / "resolve_person_groups.csv",
               ["evidence_id", "filer_id", "rcept_no", "name_clean", "rows", "decision", "combos", "share_classes",
                "entity_ids", "names_raw"], rlog.person_groups)
    _write_csv(out / "resolve_self_loops.csv",
               ["input_seq", "endpoint", "filer_id", "entity_id", "src_name_raw", "src_method", "dst_name_raw",
                "dst_method", "rcept_no"], rlog.self_loop_rows)
    rows = report_rows(rlog, resolver)
    write_report_csv(out / "resolve_report.csv", rows)
    summary = summarize(rows)
    meta = {
        "resolver_version": resolver.version, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "master": str(master_path), "master_entities": len(master),
        "corpcode_zip": str(zip_path) if zip_path else None, "directory_entities": len(directory),
        "alias_file": str(alias_file) if alias_file.exists() else None, "dup_rule": args.dup_rule,
        "share_class_from_name": args.share_class_from_name,
        "relations": len(all_rel), "raw_rows": rlog.relation_count, "self_loops_dropped": rlog.self_loops,
        "merge_groups": len(rlog.merge_groups),
        "merged_rows": sum(g["rows"] for g in rlog.merge_groups), "merge_anomalies": len(rlog.anomalies),
        "exact_duplicate_rows_dropped": len(rlog.exact_duplicate_rows),
        "person_groups": {d: sum(1 for g in rlog.person_groups if g["decision"] == d)
                          for d in ("split", "same_person", "same_person_indistinct")},
        "fuzzy_pool": args.fuzzy_pool, "no_directory": args.no_directory,
        "skipped_overrides": resolver.skipped_overrides,
        "new_entities": {"unresolved_or_person": len(unresolved), "directory": len(dir_ents)},
        "files": per_file,
    }
    (out / "resolve_summary.json").write_text(json.dumps({"meta": meta, "summary": summary}, ensure_ascii=False,
                                                         indent=2), encoding="utf-8")
    (out / "resolve_summary.md").write_text(render_summary_md(summary, {k: v for k, v in meta.items()
                                                                        if k != "files"}), encoding="utf-8")
    log.info("relations=%d new_entities=%d report_rows=%d", len(all_rel), len(entities), len(rows))
    return 0


def _write_csv(path: Path, cols: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v)
                        for k, v in r.items()})


def _write_dups(path: Path, e: DuplicateRelationError, source: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = e.rows()
    cols = ["source", "relation_id", "input_seq", "src_id", "src_name_raw", "dst_id", "dst_name_raw", "basis_date",
            "share_class", "evidence_id", "props"]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({"source": source, **{k: (json.dumps(v, ensure_ascii=False) if k == "props" else v)
                                             for k, v in r.items()}})


if __name__ == "__main__":
    sys.exit(main())
