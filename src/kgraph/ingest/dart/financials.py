"""F-04 annual key accounts from the DART multi-company endpoint."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import get_args

import yaml

from kgraph.common.config import MissingSettingError, get_settings
from kgraph.common.ids import make_fact_id
from kgraph.common.models import Evidence, FinAccount, FinancialFact
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartError, DartRedirectError
from kgraph.ingest.dart.ownership import (
    CacheOnlyClient,
    _load_universe,
    _make_evidence,
    _read_usage_file,
    cache_json_path,
    config_dir,
    disclosed_at_from_rcept_no,
    parse_date,
    parse_number,
)

ENDPOINT = "fnlttMultiAcnt"
REDIRECT_BATCH_LIMIT = 3
REPORT_CODE = "11011"
CORP, STOCK, YEAR, REPORT = "corp_code", "stock_code", "bsns_year", "reprt_code"
RECEIPT, SCOPE, STATEMENT = "rcept_no", "fs_div", "sj_div"
NAME, AMOUNT, PERIOD, CURRENCY = "account_nm", "thstrm_amount", "thstrm_dt", "currency"
REQUIRED = {RECEIPT, SCOPE, STATEMENT, NAME, AMOUNT}
ACCOUNTS = get_args(FinAccount)
BALANCE_ACCOUNTS = ("TOTAL_ASSETS", "TOTAL_LIABILITIES", "TOTAL_EQUITY")
DATE_PATTERN = re.compile(r"(?<!\d)\d{4}[-./]?\d{2}[-./]?\d{2}(?!\d)")
RECEIPT_PATTERN = re.compile(r"[0-9]{14}")
KST = timezone(timedelta(hours=9))


def _text(value) -> str:
    return "" if value is None else str(value).strip()


def _name(value) -> str:
    return "".join(_text(value).split())


@dataclass(frozen=True)
class AccountMap:
    names: Mapping[FinAccount, tuple[str, ...]]

    @classmethod
    def load(cls, path: Path | None = None) -> AccountMap:
        with (path or config_dir() / "account_map.yaml").open(encoding="utf-8") as stream:
            raw = yaml.safe_load(stream)
        return cls({account: tuple(_name(name) for name in raw[account]) for account in ACCOUNTS})


@dataclass
class KeyAccountResult:
    facts: list[FinancialFact]
    evidence: list[Evidence]
    manifest: list[dict]
    report: dict


def _batch_params(corp_codes: list[str], year: int, batch_size: int) -> Iterator[dict]:
    if not 2021 <= year <= 2025 or batch_size < 1:
        raise ValueError("expected FY2021–FY2025 and a positive batch size")
    targets = sorted(set(corp_codes))
    for offset in range(0, len(targets), batch_size):
        yield {CORP: ",".join(targets[offset:offset + batch_size]), YEAR: year, REPORT: REPORT_CODE}


def _split_batch(params: dict) -> tuple[dict, dict] | None:
    corps = params[CORP].split(",")
    middle = len(corps) // 2
    if not middle:
        return None
    return ({**params, CORP: ",".join(corps[:middle])},
            {**params, CORP: ",".join(corps[middle:])})


def _cache_plan(cache: Path, params: dict) -> tuple[bool, list[tuple[dict, bool]]]:
    """Prefer a full hit, or reconstruct a split from any cached descendant."""
    if cache_json_path(cache, ENDPOINT, params).is_file():
        return True, [(params, True)]
    split = _split_batch(params)
    if split:
        left_hit, left = _cache_plan(cache, split[0])
        right_hit, right = _cache_plan(cache, split[1])
        if left_hit or right_hit:
            return True, left + right
    return False, [(params, False)]


class _BatchFetcher:
    def __init__(self, client):
        self.client = client
        self.cache = getattr(client, "cache_dir", None)
        self.calls = 0
        self.split_batches = 0
        self.additional_calls = 0
        self.root_302s = 0

    def _read(self, params: dict, *, root: bool) -> Iterator[tuple[dict, dict]]:
        try:
            try:
                response = self.client.get_json(ENDPOINT, params)
            finally:
                call = getattr(self.client, "last_call", None)
                self.calls += call.attempts if call is not None else 0
        except DartRedirectError as exc:
            if root and exc.http_status == 302:
                self.root_302s += 1
                if self.root_302s >= REDIRECT_BATCH_LIMIT:
                    raise DartRedirectError(
                        f"{exc}; stopped after {REDIRECT_BATCH_LIMIT} original batches returned HTTP 302",
                        exc.http_status,
                    ) from exc
            split = _split_batch(params)
            if split is None:
                raise
            if root:
                self.split_batches += 1
            for part in split:
                yield from self._read(part, root=False)
        else:
            yield params, response

    def read_batch(self, params: dict) -> Iterator[tuple[dict, dict]]:
        plan = [(params, False)] if self.cache is None else _cache_plan(self.cache, params)[1]
        calls_before, splits_before = self.calls, self.split_batches
        already_split = len(plan) > 1
        if already_split:
            self.split_batches += 1
        for part, _ in plan:
            yield from self._read(part, root=not already_split)
        if self.split_batches > splits_before:
            self.additional_calls += max(0, self.calls - calls_before - 1)


def _closing_date(rows: list[dict]) -> date | None:
    dates = []
    for row in rows:
        matches = DATE_PATTERN.findall(_text(row.get(PERIOD)))
        if matches and (closing := parse_date(matches[-1])) is not None:
            dates.append(closing)
    return max(dates, default=None)


def _select_accounts(rows: list[dict], account_map: AccountMap) -> tuple[dict, dict]:
    amounts: dict[tuple[str, str], set[int]] = defaultdict(set)
    for row in rows:
        value = parse_number(row[AMOUNT])
        if value is not None and math.isfinite(value) and value.is_integer():
            amounts[(_text(row[STATEMENT]), _name(row[NAME]))].add(int(value))

    values, missing = {}, {}
    for account in ACCOUNTS:
        statements = ("BS",) if account in BALANCE_ACCOUNTS else ("IS", "CIS")
        candidates = account_map.names[account]
        missing[account] = "MISSING_ACCOUNT"
        for name in candidates:
            distinct = set().union(*(amounts[statement, name] for statement in statements))
            if len(distinct) == 1:
                values[account] = distinct.pop()
                del missing[account]
                break
            if distinct:
                missing[account] = "AMBIGUOUS"
                break
        else:
            matching = [row for row in rows if _text(row[STATEMENT]) in statements
                        and _name(row[NAME]) in candidates]
            if matching:
                missing[account] = "MISSING_VALUE"
    return values, missing


def _reason_missing(missing: dict, rejected_rows: list[dict], account_map: AccountMap) -> None:
    for account in missing:
        if missing[account] != "MISSING_ACCOUNT":
            continue
        statements = ("BS",) if account in BALANCE_ACCOUNTS else ("IS", "CIS")
        if any(_text(row[STATEMENT]) in statements and _name(row[NAME]) in account_map.names[account]
               for row in rejected_rows):
            missing[account] = "FOREIGN_CURRENCY"


def collect_key_accounts(client, corp_codes: list[str], bsns_year: int, *,
                         stock_to_corp: Mapping[str, str] | None = None,
                         account_map: AccountMap | None = None,
                         batch_size: int = 100) -> KeyAccountResult:
    started = datetime.now(KST)
    account_map = account_map if account_map is not None else AccountMap.load()
    stock_to_corp = stock_to_corp or {}
    batches = list(_batch_params(corp_codes, bsns_year, batch_size))
    grouped: dict[str, list[dict]] = defaultdict(list)
    reasons: Counter[str] = Counter()
    fetcher = _BatchFetcher(client)
    for params, response in (item for batch in batches for item in fetcher.read_batch(batch)):
        requested = set(params[CORP].split(","))
        if response.get("status") == "013":
            continue
        rows = response.get("list")
        if not isinstance(rows, list):
            raise ValueError(f"{ENDPOINT}: missing or invalid list")
        unknown_corps = 0
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"{ENDPOINT}: expected an object in list")
            absent = REQUIRED - row.keys()
            if absent:
                raise ValueError(f"{ENDPOINT}: missing fields {', '.join(sorted(absent))}")
            if CORP not in row and STOCK not in row:
                raise ValueError(f"{ENDPOINT}: missing company fields {CORP} and {STOCK}")
            corp = _text(row.get(CORP)) or stock_to_corp.get(_text(row.get(STOCK)))
            if corp not in requested:
                unknown_corps += 1
                continue
            if any(field in row and _text(row[field]) != str(params[field]) for field in (YEAR, REPORT)):
                reasons["ROW_MISMATCH"] += 1
                continue
            if _text(row[SCOPE]) not in ("CFS", "OFS"):
                reasons["UNKNOWN_FS_DIV"] += 1
            grouped[corp].append(row)
        if rows and unknown_corps == len(rows):
            raise ValueError(f"{ENDPOINT}: all {unknown_corps} rows in batch are UNKNOWN_CORP")
        if unknown_corps:
            reasons["UNKNOWN_CORP"] += unknown_corps

    facts, manifest = [], []
    evidence: dict[str, Evidence] = {}
    unmapped: Counter[tuple[str, str]] = Counter()
    scopes: Counter[str] = Counter()
    equation_failures, non_december = [], []
    currency_missing = 0
    known_names = {(statement, name) for account, names in account_map.names.items()
                   for statement in (("BS",) if account in BALANCE_ACCOUNTS else ("IS", "CIS"))
                   for name in names}
    for corp in sorted(set(corp_codes)):
        rows = grouped.get(corp, [])
        receipts: dict[str, date] = {}
        for row in rows:
            number = _text(row[RECEIPT])
            if RECEIPT_PATTERN.fullmatch(number) and (received := disclosed_at_from_rcept_no(number)):
                receipts[number] = received
            else:
                reasons["INVALID_RCEPT_NO"] += 1
        if len(receipts) > 1:
            reasons["MULTI_RCEPT"] += 1
        receipt = max(receipts, default=None)
        disclosed = receipts.get(receipt) if receipt is not None else None
        values, missing, scope = {}, {}, None
        if not rows or disclosed is None:
            reason = "NO_VALID_RCEPT_NO" if rows else "NO_DATA"
            reasons[reason] += 1
            missing = dict.fromkeys(ACCOUNTS, reason)
        else:
            selected = [row for row in rows if _text(row[RECEIPT]) == receipt]
            domestic: dict[str, list[dict]] = defaultdict(list)
            foreign: dict[str, list[dict]] = defaultdict(list)
            for row in selected:
                currency = _text(row.get(CURRENCY))
                currency_missing += not currency
                statement, name = _text(row[STATEMENT]), _name(row[NAME])
                if name and (statement, name) not in known_names:
                    unmapped[statement, _text(row[NAME])] += 1
                value = parse_number(row[AMOUNT])
                if value is None or not math.isfinite(value) or not value.is_integer():
                    reasons["MISSING_VALUE"] += 1
                target = domestic
                if currency and currency != "KRW":
                    reasons["FOREIGN_CURRENCY"] += 1
                    target = foreign
                target[_text(row[SCOPE])].append(row)

            cfs_values, cfs_missing = _select_accounts(domestic["CFS"], account_map)
            if cfs_values:
                scope, values, missing = "CFS", cfs_values, cfs_missing
                _reason_missing(missing, foreign["CFS"], account_map)
            else:
                values, missing = _select_accounts(domestic["OFS"], account_map)
                _reason_missing(missing, foreign["OFS"], account_map)
                if values:
                    scope = "OFS"
                else:
                    _reason_missing(cfs_missing, foreign["CFS"], account_map)
                    for account, reason in cfs_missing.items():
                        if missing[account] == "MISSING_ACCOUNT":
                            missing[account] = reason
            for reason in missing.values():
                if reason in ("AMBIGUOUS", "MISSING_ACCOUNT"):
                    reasons[reason] += 1

            period_rows = [row for row in selected if _text(row[SCOPE]) == scope] if scope else selected
            closing = _closing_date(period_rows)
            if closing and (closing.month != 12 or closing.year != bsns_year):
                non_december.append({CORP: corp, "closing_date": closing.isoformat()})
            if values:
                scopes[scope] += 1
                ev = _make_evidence(receipt, ENDPOINT, corp, bsns_year, REPORT_CODE, closing or disclosed)
                if closing is None:
                    ev.report_name = "사업보고서"
                evidence[ev.evidence_id] = ev
                for account, value in sorted(values.items()):
                    facts.append(FinancialFact(
                        fact_id=make_fact_id(corp, bsns_year, account, scope),
                        entity_id=corp, fiscal_year=bsns_year, account=account, value_krw=value,
                        fs_div=scope, disclosed_at=disclosed, evidence_ids=[ev.evidence_id],
                    ))
                if all(account in values for account in BALANCE_ACCOUNTS):
                    assets, liabilities, equity = (values[account] for account in BALANCE_ACCOUNTS)
                    if abs(assets - liabilities - equity) * 1000 > abs(assets):
                        equation_failures.append({CORP: corp, "assets": assets, "liabilities": liabilities,
                                                  "equity": equity, SCOPE: scope})

        status = ("NO_DATA" if not rows else "NO_FACT" if not values
                  else "OK" if len(values) == len(ACCOUNTS) else "PARTIAL")
        manifest.append({CORP: corp, YEAR: bsns_year, "status": status, SCOPE: scope, RECEIPT: receipt,
                         "accounts": sorted(values), "missing_accounts": missing})
    report = {
        "targets": len(manifest), "batches": len(batches), "calls": fetcher.calls,
        "split_batches": fetcher.split_batches, "additional_calls": fetcher.additional_calls,
        "status_counts": dict(Counter(row["status"] for row in manifest)),
        "scope_counts": dict(scopes), "account_counts": dict(Counter(fact.account for fact in facts)),
        "reason_counts": dict(reasons),
        "unmapped_accounts": [{STATEMENT: statement, NAME: name, "count": count}
                              for (statement, name), count in sorted(unmapped.items())],
        "equation_failures": equation_failures,
        "non_december_count": len(non_december), "non_december": non_december,
        "currency_missing": currency_missing, "started_at": started.isoformat(),
        "finished_at": datetime.now(KST).isoformat(),
    }
    return KeyAccountResult(facts, [evidence[key] for key in sorted(evidence)], manifest, report)


def fetch_key_accounts(client, corp_codes: list[str], bsns_year: int) -> Iterator[FinancialFact]:
    yield from collect_key_accounts(client, corp_codes, bsns_year).facts


def _usage_today(path: Path) -> int:
    usage = _read_usage_file(path) or {}
    count = usage.get("count")
    if usage.get("date") == date.today().isoformat() and type(count) is int and count >= 0:
        return count
    return 0


def _write_result(result: KeyAccountResult, root: Path, year: int) -> None:
    files = {
        root / "financials" / f"key_accounts_{year}.jsonl":
            "".join(fact.model_dump_json() + "\n" for fact in result.facts),
        root / "evidence" / f"key_accounts_{year}.jsonl":
            "".join(item.model_dump_json() + "\n" for item in result.evidence),
        root / "manifests" / f"financials_{year}.manifest.jsonl":
            "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in result.manifest),
        root / "manifests" / f"financials_{year}.report.json":
            json.dumps(result.report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
    }
    staged = {}
    try:
        for path, contents in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                    dir=path.parent, delete=False) as stream:
                staged[path] = Path(stream.name)
                stream.write(contents)
        for path, temp in staged.items():
            temp.replace(path)
    finally:
        for temp in staged.values():
            temp.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Collect annual DART key accounts")
    parser.add_argument("--year", required=True, type=int, choices=range(2021, 2026))
    parser.add_argument("--corp", action="append")
    parser.add_argument("--master", type=Path)
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--daily-cap", type=int, default=18000)
    parser.add_argument("--max-calls", type=int)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--from-cache", action="store_true")
    args = parser.parse_args(argv)
    if args.batch_size < 1 or args.daily_cap < 0 or (args.max_calls is not None and args.max_calls < 0):
        parser.error("batch size must be positive and call limits must be nonnegative")

    settings = get_settings(env_file=None) if args.dry_run or args.from_cache else get_settings()
    data_dir = settings.data_dir
    master = args.master or data_dir / "normalized" / "entities" / "dart_master.jsonl"
    cache = data_dir / "raw" / "dart"
    usage_path = data_dir / "cache" / "dart_usage.json"
    used = _usage_today(usage_path)
    try:
        universe = _load_universe(master)
        stock_to_corp = {row[STOCK]: row["entity_id"] for row in universe}
        corps = args.corp or [row["entity_id"] for row in universe]
        if args.dry_run:
            batches = list(_batch_params(corps, args.year, args.batch_size))
            plan = [part for params in batches for part in _cache_plan(cache, params)[1]]
            hits = sum(hit for _, hit in plan)
            print(json.dumps({"targets": len(set(corps)), "batches": len(batches),
                              "cache_hits_expected": hits, "calls_expected": len(plan) - hits,
                              "usage_today": used}))
            return 0

        kwargs = {"stock_to_corp": stock_to_corp, "batch_size": args.batch_size}
        if args.from_cache:
            result = collect_key_accounts(CacheOnlyClient(cache), corps, args.year, **kwargs)
        else:
            cap = args.daily_cap if args.max_calls is None else min(args.daily_cap, used + args.max_calls)
            with DartClient(settings, cache, daily_limit=cap, usage_path=usage_path) as client:
                result = collect_key_accounts(client, corps, args.year, **kwargs)
        _write_result(result, args.out_dir or data_dir / "normalized", args.year)
    except (DartError, MissingSettingError, ValueError, OSError) as exc:
        print(f"{parser.prog}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
