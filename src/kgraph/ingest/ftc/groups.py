"""FTC designation and group membership collection."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
import json
import logging
from pathlib import Path
import re
from typing import Iterable, Literal, get_args
from urllib.parse import urlencode

import httpx
import yaml
from pydantic import BaseModel

from kgraph.common.config import get_settings
from kgraph.common.ids import make_evidence_id, make_group_id, make_relation_id
from kgraph.common.io import read_jsonl, write_jsonl
from kgraph.common.models import Entity, Evidence, GroupCategory, Relation
from kgraph.ingest.dart.ownership import EntityRef, RawRelation, config_dir
from kgraph.ingest.ftc.client import (
    KST, TIMEOUT_S, FtcApiError, FtcCallCapError, FtcClient, parse_response,
)
from kgraph.resolve.directory import find_corpcode_zip, load_corpcode_directory
from kgraph.resolve.relations import _confidence, _new_entity
from kgraph.resolve.resolver import Resolver

GROUPS = "appnGroupSttusList"
MEMBERS = "affiliationCompSttusList"
PUBLIC_YM = "publicYmList"
logger = logging.getLogger(__name__)


class ManifestRow(BaseModel):
    manifest_version: int = 1
    endpoint: Literal["appnGroupSttusList", "affiliationCompSttusList"]
    presentn_ym: str
    group_code: str | None = None
    status: Literal["OK", "EMPTY", "NOT_TARGET", "SKIPPED", "FAILED"] = "SKIPPED"
    result_code: str | None = None
    error_kind: str | None = None
    error_message: str | None = None
    attempts: int = 0
    pages: int = 0
    total_count: int | None = None
    rows: int = 0
    expected_rows: int | None = None
    called_at: str | None = None
    from_cache: bool = False


class TotalChangedError(ValueError):
    """The upstream result set changed during pagination."""


def _pages(client: FtcClient, endpoint: str, params: dict[str, str], page_size: int,
           manifest: ManifestRow | None = None):
    if page_size < 1:
        raise ValueError("num_of_rows must be positive")
    total = None
    page = 1
    while True:
        request = {**params, "pageNo": str(page), "numOfRows": str(page_size)}
        usage_before = client.usage_count()
        client.last_call = None
        try:
            payload = client.get(endpoint, endpoint + "Api", request)
        finally:
            call = client.last_call or {}
            # A transport failure or cap during retry may leave last_call unset.
            attempts = call.get("attempts")
            if attempts is None:
                attempts = max(0, client.usage_count() - usage_before)
            logger.info("%s %s attempts=%d", endpoint, urlencode(sorted(request.items())), attempts)
            if manifest is not None:
                manifest.attempts += attempts
                manifest.called_at = datetime.now(KST).isoformat(timespec="seconds")
                manifest.from_cache = bool(call.get("cached")) and manifest.attempts == 0
        header, rows = parse_response(payload)
        reported = int(header["totalCount"])
        if manifest is not None:
            manifest.pages += 1
            manifest.result_code = header.get("resultCode")
            manifest.total_count = reported
        if total is not None and reported != total:
            raise TotalChangedError(f"{endpoint}: totalCount changed from {total} to {reported}")
        total = reported
        yield request, total, rows
        if page * page_size >= total or not rows:
            break
        page += 1


def ym_to_date(ym: str) -> date:
    """Convert an exact YYYYMM designation to the first day of that month."""
    if re.fullmatch(r"[0-9]{6}", ym) is None:
        raise ValueError(f"Expected a designation in YYYYMM format: {ym!r}")
    return date(int(ym[:4]), int(ym[4:]), 1)


def designated_yms(client: FtcClient, since_year: int = 2021) -> list[str]:
    """Return publication months for designated groups in chronological order."""
    months, _ = _designation_months(client, since_year)
    return months


def _designation_months(client: FtcClient, since_year: int) -> tuple[list[str], int]:
    months = set()
    skipped_years = 0
    for _, _, rows in _pages(client, PUBLIC_YM, {}, 100):
        for row in rows:
            if row.get("jobSeCode") != "0001":
                continue
            ym = row["othbcYm"]
            if re.fullmatch(r"[0-9]{4}", ym) and int(ym) < since_year:
                skipped_years += 1
            elif ym_to_date(ym).year >= since_year:
                months.add(ym)
    return sorted(months), skipped_years


@dataclass
class GroupRow:
    entity: Entity
    code: str | None
    expected_rows: int | None
    source_category: str


class MemberRow(RawRelation):
    group_id: str
    jurirno: str | None


def load_category_map(path: Path) -> dict[str, GroupCategory]:
    mapping = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(mapping, dict) or any(
        not isinstance(key, str) or value not in get_args(GroupCategory)
        for key, value in mapping.items()
    ):
        raise ValueError("Invalid FTC group category mapping")
    return mapping


def fetch_groups(client: FtcClient, presentn_ym: str, *, num_of_rows: int = 1000,
                 categories: dict[str, GroupCategory] | None = None,
                 manifest: ManifestRow | None = None) -> Iterable[GroupRow]:
    ym_to_date(presentn_ym)
    if categories is None:
        categories = load_category_map(config_dir() / "ftc_group_category_map.yaml")
    for _, total, rows in _pages(client, GROUPS, {"presentnYear": presentn_ym}, num_of_rows, manifest):
        if total == 0:
            break
        for row in rows:
            code = row.get("unityGrupCode") or None
            name = row["unityGrupNm"]
            category = row.get("invstmntLmtt", "")
            count = row.get("sumCmpnyCo")
            entity = Entity(
                entity_id=make_group_id(code, name), kind="GROUP", name_ko=name,
                controlling_person_name=(row.get("smerNm") or "").strip() or None,
                group_category=categories.get(category, "UNKNOWN"),
            )
            yield GroupRow(entity, code, int(count) if count else None, category)


def _registration_number(value: str | None) -> str | None:
    digits = (value or "").replace("-", "").strip()
    return digits if re.fullmatch(r"[0-9]{13}", digits) else None


def fetch_group_members(client: FtcClient, group_code: str, presentn_ym: str, *,
                        num_of_rows: int = 1000, group_name: str | None = None,
                        manifest: ManifestRow | None = None) -> Iterable[MemberRow]:
    basis = ym_to_date(presentn_ym)
    group_id = make_group_id(group_code)
    params = {"presentnYear": presentn_ym, "unityGrupCode": group_code}
    for request, total, rows in _pages(client, MEMBERS, params, num_of_rows, manifest):
        if total == 0:
            break
        locator = urlencode(sorted(request.items()))
        for row in rows:
            name = row["entrprsNm"]
            jurirno = _registration_number(row.get("jurirno"))
            snippet = f"entrprsNm={name};jurirno={jurirno or ''}"[:500]
            evidence = Evidence(
                evidence_id=make_evidence_id("FTC_API", None, MEMBERS, locator, snippet),
                source_type="FTC_API", api_endpoint=MEMBERS, doc_locator=locator,
                snippet=snippet, rcept_no=None, report_name=None, rcept_dt=None,
                bsns_year=None, url=None, filer_id=None,
            )
            yield MemberRow(
                group_id=group_id, jurirno=jurirno, rel_type="MEMBER_OF_GROUP",
                src_ref=EntityRef(corp_code=None, name_raw=name, kind_hint="ORG"),
                dst_ref=EntityRef(corp_code=None, name_raw=group_name or group_code, kind_hint="GROUP"),
                props={}, basis_date=basis, disclosed_at=basis, evidence=evidence,
            )


@dataclass
class ResolvedMembers:
    relations: list[Relation]
    entities: list[Entity]
    report: dict


def resolve_members(raws: Iterable[MemberRow], master: Iterable[Entity],
                    resolver: Resolver) -> ResolvedMembers:
    registrations: dict[str, dict[str, Entity]] = defaultdict(dict)
    for entity in master:
        number = _registration_number(entity.corp_reg_no)
        if number:
            registrations[number][entity.entity_id] = entity

    relations = {}
    entities = {}
    methods = Counter()
    listed = duplicate_registrations = 0
    for raw in raws:
        candidates = registrations.get(raw.jurirno, {})
        if len(candidates) == 1:
            entity = next(iter(candidates.values()))
            src_id, method, confidence = entity.entity_id, "CORP_REG_NO", 1.0
            raw.src_ref.corp_code = src_id
        else:
            duplicate_registrations += len(candidates) > 1
            resolution = resolver.resolve(raw.src_ref)
            src_id = resolution.entity_id
            method = "UNR" if src_id.startswith("UNR:") else resolution.method
            confidence = _confidence(resolution)
            entity = resolver.get_entity(src_id)
            new_entity = _new_entity(resolution, resolver, {raw.src_ref.name_raw})
            if new_entity is not None:
                previous = entities.get(src_id)
                if previous is not None:
                    new_entity = new_entity.model_copy(update={
                        "aliases": sorted(set(previous.aliases + new_entity.aliases))[:5],
                    })
                entities[src_id] = new_entity
        listed += bool(entity and entity.stock_code)
        methods[method] += 1
        evidence_id = raw.evidence.evidence_id
        relation_id = make_relation_id("MEMBER_OF_GROUP", src_id, raw.group_id,
                                       raw.basis_date, None, evidence_id)
        relations[relation_id] = Relation(
            relation_id=relation_id, rel_type="MEMBER_OF_GROUP", src_id=src_id, dst_id=raw.group_id,
            basis_date=raw.basis_date, disclosed_at=raw.disclosed_at, confidence=confidence,
            method="STRUCTURED_API", evidence_ids=[evidence_id],
        )
    return ResolvedMembers(list(relations.values()), list(entities.values()), {
        "total": sum(methods.values()), "methods": dict(methods), "resolved_listed": listed,
        "duplicate_corp_reg_no": duplicate_registrations,
    })


def summarize_manifest(rows: Iterable[ManifestRow]) -> dict:
    status_counts = dict.fromkeys(get_args(ManifestRow.model_fields["status"].annotation), 0)
    failed_by_month = {}
    mismatches = []
    for row in rows:
        status_counts[row.status] += 1
        counts = failed_by_month.setdefault(row.presentn_ym, {GROUPS: 0, MEMBERS: 0})
        counts[row.endpoint] += row.status == "FAILED"
        if row.status in ("OK", "EMPTY") and row.expected_rows is not None and row.rows != row.expected_rows:
            mismatches.append({"presentn_ym": row.presentn_ym, "group_code": row.group_code,
                               "rows": row.rows, "expected_rows": row.expected_rows})
    return {"status_counts": status_counts, "failed_by_month": failed_by_month,
            "row_count_mismatches": mismatches}


def collect(client: FtcClient, months: list[str], master: list[Entity], resolver: Resolver,
            out_dir: Path, *, num_of_rows: int = 1000, skipped_years: int = 0,
            discovery_capped: bool = False) -> int:
    """Process known units in order and preserve completed units when the cap stops collection."""
    units = [(ManifestRow(endpoint=GROUPS, presentn_ym=ym), None) for ym in months]
    manifest = []
    group_entities = {}
    raw_members = []
    unknown_categories = Counter()
    missing_code = missing_person = 0
    capped = discovery_capped
    categories = load_category_map(config_dir() / "ftc_group_category_map.yaml")
    for unit, group in units:
        manifest.append(unit)
        if capped:
            unit.error_kind = "CALL_CAP"
            continue
        if group is not None and group.code is None:
            unit.status = "NOT_TARGET"
            unit.error_kind = "MISSING_GROUP_CODE"
            continue
        try:
            if group is None:
                rows = list(fetch_groups(client, unit.presentn_ym, num_of_rows=num_of_rows,
                                         categories=categories, manifest=unit))
                for item in rows:
                    group_entities[item.entity.entity_id] = item.entity
                    missing_code += item.code is None
                    missing_person += item.entity.controlling_person_name is None
                    if item.entity.group_category == "UNKNOWN":
                        unknown_categories[item.source_category] += 1
                    units.append((ManifestRow(endpoint=MEMBERS, presentn_ym=unit.presentn_ym,
                                              group_code=item.code, expected_rows=item.expected_rows), item))
            else:
                rows = list(fetch_group_members(client, group.code, unit.presentn_ym,
                                                num_of_rows=num_of_rows, group_name=group.entity.name_ko,
                                                manifest=unit))
                raw_members.extend(rows)
            unit.rows = len(rows)
            unit.status = "EMPTY" if unit.total_count == 0 else "OK"
        except FtcCallCapError:
            capped = True
            unit.error_kind = "CALL_CAP"
        except FtcApiError as error:
            unit.status = "FAILED"
            unit.result_code = error.result_code
            unit.error_kind = "API_ERROR"
            unit.error_message = error.result_msg
        except (ValueError, KeyError) as error:
            unit.status = "FAILED"
            unit.error_kind = "TOTAL_CHANGED" if isinstance(error, TotalChangedError) else "INVALID_RESPONSE"
            unit.error_message = str(error) if isinstance(error, TotalChangedError) else type(error).__name__

    resolved = resolve_members(raw_members, master, resolver)
    evidence = {raw.evidence.evidence_id: raw.evidence for raw in raw_members}
    report = {"designation_months": months, "skipped_year_only_values": skipped_years,
              "unknown_categories": dict(unknown_categories), "missing_group_codes": missing_code,
              "missing_controlling_person_names": missing_person, "resolution": resolved.report}
    write_jsonl(out_dir / "entities" / "ftc.jsonl", [*group_entities.values(), *resolved.entities])
    write_jsonl(out_dir / "relations" / "ftc.jsonl", resolved.relations)
    write_jsonl(out_dir / "evidence" / "ftc.jsonl", evidence.values())
    write_jsonl(out_dir / "manifests" / "ftc.jsonl", manifest)
    for name, payload in (("summary", summarize_manifest(manifest)), ("report", report)):
        (out_dir / f"{name}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")
    return 2 if capped else int(any(row.status == "FAILED" for row in manifest))


def load_resolution_inputs(data_dir: Path) -> tuple[list[Entity], Resolver]:
    master = list(read_jsonl(data_dir / "normalized" / "entities" / "dart_master.jsonl", Entity))
    zip_path = find_corpcode_zip(data_dir)
    if zip_path is None:
        raise FileNotFoundError("corpCode ZIP is required for FTC name resolution")
    directory = load_corpcode_directory(zip_path)
    return master, Resolver(master, config_dir() / "alias_overrides.csv", directory=directory)


def _dry_run(cache_dir: Path, months: list[str], since_year: int, page_size: int) -> dict:
    # Assume one designation per year when no specific months are supplied.
    years = max(0, datetime.now(KST).year - since_year + 1)
    month_count = len(months) or years
    group_upper_bound, members_upper_bound = 200, 1000
    pages = (members_upper_bound + page_size - 1) // page_size
    group_pages = (group_upper_bound + page_size - 1) // page_size
    hits = 0
    for endpoint in (GROUPS, MEMBERS):
        for path in (cache_dir / (endpoint + "Api")).glob("*.meta.json"):
            params = json.loads(path.read_text(encoding="utf-8")).get("params", {})
            ym = params.get("presentnYear", "")
            if (params.get("numOfRows") == str(page_size)
                    and ym[:4].isdigit() and int(ym[:4]) >= since_year
                    and (not months or ym in months)
                    and (endpoint == GROUPS or params.get("unityGrupCode"))
                    and path.with_name(path.name.removesuffix(".meta.json") + ".xml").is_file()):
                hits += 1
    estimated_requests = 1 + month_count * (group_pages + group_upper_bound * pages)
    return {"estimated_requests": estimated_requests, "estimated_attempt_upper_bound": 2 * estimated_requests,
            "assumed_months": month_count, "assumed_groups_per_month": group_upper_bound,
            "assumed_members_per_group": members_upper_bound, "estimated_cached_group_and_member_pages": hits}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Collect FTC designated groups and membership.")
    parser.add_argument("--since-year", type=int, default=2021)
    parser.add_argument("--max-calls", type=int, required=True,
                        help="Absolute KST daily cap including existing ftc_usage.json count and retries.")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--yms", help="Comma-separated YYYYMM filter on the designation list.")
    parser.add_argument("--num-of-rows", type=int, default=1000)
    parser.add_argument("--dry-run", action="store_true", help="Estimate requests and cache hits offline.")
    args = parser.parse_args(argv)
    if args.num_of_rows < 1 or args.max_calls < 0 or not 1 <= args.since_year <= 9999:
        parser.error("Invalid page size, daily cap or start year.")
    months = sorted(set(args.yms.split(","))) if args.yms else []
    try:
        for ym in months:
            if ym_to_date(ym).year < args.since_year:
                parser.error("Requested months must be in or after --since-year.")
    except ValueError as error:
        parser.error(str(error))

    if args.dry_run:
        data_dir = Path(get_settings(env_file=None).data_dir)
        print(json.dumps(_dry_run(data_dir / "raw" / "ftc", months, args.since_year, args.num_of_rows)))
        return 0
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    settings = get_settings()
    master, resolver = load_resolution_inputs(Path(settings.data_dir))
    with httpx.Client(timeout=TIMEOUT_S, follow_redirects=False) as http:
        client = FtcClient(settings, http=http, max_calls=args.max_calls)
        try:
            designations, skipped_years = _designation_months(client, args.since_year)
        except FtcCallCapError:
            logger.error("Daily FTC call cap reached during designation discovery")
            return collect(client, months, master, resolver, args.out_dir, discovery_capped=True)
        except (FtcApiError, ValueError, KeyError) as error:
            logger.error("Designation discovery failed (%s)", type(error).__name__)
            return 1
        if months and not set(months).issubset(designations):
            parser.error("--yms includes a month missing from the designation list.")
        return collect(client, months or designations, master, resolver, args.out_dir,
                       num_of_rows=args.num_of_rows, skipped_years=skipped_years)


if __name__ == "__main__":
    raise SystemExit(main())

