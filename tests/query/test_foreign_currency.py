"""T-112 (F-22): 재무 수집 기록에서 외화 공시 연도를 읽는 로더. DB를 쓰지 않는다."""
import json
import logging
from datetime import date

import pytest

from kgraph.query.foreign_currency import load_foreign_currency_years

ACCOUNTS = ["NET_INCOME", "OPERATING_INCOME", "REVENUE", "TOTAL_ASSETS", "TOTAL_EQUITY", "TOTAL_LIABILITIES"]
FOREIGN = dict.fromkeys(ACCOUNTS, "FOREIGN_CURRENCY")


def row(year=2023, corp="00000001", **changes):
    return {"accounts": [], "bsns_year": year, "corp_code": corp, "fs_div": None, "missing_accounts": FOREIGN,
            "rcept_no": f"{year + 1}0321000872", "status": "NO_FACT", **changes}


def write(folder, year, *rows):
    path = folder / f"financials_{year}.manifest.jsonl"
    path.write_text("".join((r if isinstance(r, str) else json.dumps(r)) + "\n" for r in rows), encoding="utf-8")
    return path


def test_foreign_years_by_company_without_logs(tmp_path, caplog):
    write(tmp_path, 2023, row(), row(corp="00000002"))
    write(tmp_path, 2024, row(2024))
    with caplog.at_level(logging.DEBUG, logger="kgraph.api"):
        result = load_foreign_currency_years(tmp_path, range(2023, 2025))
    assert result == {"00000001": {2023: date(2024, 3, 21), 2024: date(2025, 3, 21)},
                      "00000002": {2023: date(2024, 3, 21)}}
    assert caplog.records == []


@pytest.mark.parametrize("changes", [
    {"missing_accounts": {**FOREIGN, "REVENUE": "NO_DATA"}},
    {"missing_accounts": {k: v for k, v in FOREIGN.items() if k != "REVENUE"}},
    {"missing_accounts": {}},
    {"status": "NO_DATA"},
    {"status": "OK"},
    {"rcept_no": None},
    {"rcept_no": "2024032100087"},
    {"rcept_no": "202403210008720"},
    {"rcept_no": "2024032100087x"},
    {"rcept_no": "20240230000872"},
    {"rcept_no": 20240321000872},
])
def test_not_foreign_rows_are_not_broken(tmp_path, caplog, changes):
    write(tmp_path, 2023, row(**changes), row(corp="00000002"))
    assert list(load_foreign_currency_years(tmp_path, [2023])) == ["00000002"]
    assert caplog.records == []


def without(key):
    return {k: v for k, v in row(corp="00000009").items() if k != key}


@pytest.mark.parametrize("bad", [
    "{broken", "[]", '"text"', "",
    without("corp_code"), without("bsns_year"), without("status"), without("missing_accounts"), without("rcept_no"),
    row(2022, corp="00000009"), row(), row(corp=["x"]), row(corp="00000009", missing_accounts=None),
])
def test_one_bad_line_drops_only_that_file(tmp_path, caplog, bad):
    write(tmp_path, 2023, row(), bad, row(corp="00000002"))
    write(tmp_path, 2024, row(2024))
    result = load_foreign_currency_years(tmp_path, [2023, 2024])
    assert result == {"00000001": {2024: date(2025, 3, 21)}}
    (record,) = caplog.records
    assert (record.name, record.levelname) == ("kgraph.api", "WARNING")
    message = record.getMessage()
    assert "financials_2023.manifest.jsonl" in message and "bad line 2" in message
    for hidden in (str(tmp_path), "00000001", "00000009", "broken", "FOREIGN_CURRENCY"):
        assert hidden not in message


@pytest.mark.parametrize(("content", "reason"), [
    (None, "file not found"), (b"", "empty file"), (b"\xff\xfe\x00", "not UTF-8"), ("dir", "cannot read"),
])
def test_unreadable_file(tmp_path, caplog, content, reason):
    path = tmp_path / "financials_2023.manifest.jsonl"
    if content == "dir":  # 읽기 권한 없음과 같은 OSError 경로
        path.mkdir()
    elif content is not None:
        path.write_bytes(content)
    write(tmp_path, 2024, row(2024))
    assert load_foreign_currency_years(tmp_path, [2023, 2024]) == {"00000001": {2024: date(2025, 3, 21)}}
    (record,) = caplog.records
    message = record.getMessage()
    assert path.name in message and reason in message and str(tmp_path) not in message


def test_missing_folder_warns_once_per_file(tmp_path, caplog):
    assert load_foreign_currency_years(tmp_path / "none", range(2021, 2026)) == {}
    assert len(caplog.records) == 5
