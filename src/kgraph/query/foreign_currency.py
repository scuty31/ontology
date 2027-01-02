"""F-22 외화 공시 이유 (T-112): F-04 재무 수집 기록에서 외화 공시 연도를 읽는다. DB는 쓰지 않는다."""
from __future__ import annotations

import json
import logging
import re
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from typing import get_args

from kgraph.common.models import FinAccount

_LOG = logging.getLogger("kgraph.api")
_ACCOUNTS = frozenset(get_args(FinAccount))
_KEYS = ("corp_code", "bsns_year", "status", "missing_accounts", "rcept_no")


def _filing_date(rcept_no: object) -> date | None:
    if not isinstance(rcept_no, str) or not re.fullmatch(r"[0-9]{14}", rcept_no):
        return None
    try:
        return date(int(rcept_no[:4]), int(rcept_no[4:6]), int(rcept_no[6:8]))
    except ValueError:
        return None


def _read_manifest(path: Path, year: int) -> dict[str, date]:
    """한 연도 파일의 외화 공시 회사와 접수일. 쓸 수 없는 파일은 ValueError(짧은 이유)."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ValueError("file not found") from None
    except UnicodeDecodeError:
        raise ValueError("not UTF-8") from None
    except OSError as exc:
        raise ValueError(f"cannot read ({type(exc).__name__})") from None
    if not text:
        raise ValueError("empty file")

    seen: set[str] = set()
    found: dict[str, date] = {}
    for number, line in enumerate(text.removesuffix("\n").split("\n"), 1):
        try:
            row = json.loads(line)
        except (ValueError, RecursionError):
            row = None
        if not (
            isinstance(row, dict)
            and all(key in row for key in _KEYS)
            and isinstance(row["corp_code"], str)
            and isinstance(row["missing_accounts"], dict)
            and row["bsns_year"] == year
            and row["corp_code"] not in seen
        ):
            raise ValueError(f"bad line {number}")
        seen.add(row["corp_code"])
        missing = row["missing_accounts"]
        filed = _filing_date(row["rcept_no"])
        if (row["status"] == "NO_FACT" and filed is not None and _ACCOUNTS <= missing.keys()
                and all(reason == "FOREIGN_CURRENCY" for reason in missing.values())):
            found[row["corp_code"]] = filed
    return found


def load_foreign_currency_years(manifest_dir: Path, years: Iterable[int]) -> dict[str, dict[int, date]]:
    """entity_id → {사업연도: 접수일}. 읽지 못하거나 깨진 파일은 통째로 건너뛰고 경고 한 줄을 남긴다."""
    result: dict[str, dict[int, date]] = {}
    for year in years:
        path = Path(manifest_dir) / f"financials_{year}.manifest.jsonl"
        try:
            found = _read_manifest(path, year)
        except ValueError as exc:
            _LOG.warning("foreign currency years not loaded from %s: %s", path.name, exc)
            continue
        for entity_id, filed in found.items():
            result.setdefault(entity_id, {})[year] = filed
    return result
