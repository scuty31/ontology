"""T-112 QA: 캔버스 2.2의 표와 F-22 2번에서 구현 시험이 보지 않은 만든 입력."""
import json
import logging
from datetime import date

import pytest

from kgraph.api import main
from kgraph.query.foreign_currency import load_foreign_currency_years

ACCOUNTS = ["NET_INCOME", "OPERATING_INCOME", "REVENUE", "TOTAL_ASSETS", "TOTAL_EQUITY", "TOTAL_LIABILITIES"]
FOREIGN = dict.fromkeys(ACCOUNTS, "FOREIGN_CURRENCY")


def line(corp="00000001", year=2023, **changes):
    return json.dumps({"corp_code": corp, "bsns_year": year, "status": "NO_FACT", "missing_accounts": FOREIGN,
                       "rcept_no": f"{year + 1}0321000872", **changes})


def load(tmp_path, content: bytes):
    (tmp_path / "financials_2023.manifest.jsonl").write_bytes(content)
    return load_foreign_currency_years(tmp_path, [2023])


def warnings(caplog):
    return [r for r in caplog.records if r.name == "kgraph.api" and r.levelname == "WARNING"]


@pytest.mark.parametrize("content", [
    (line() + "\r\n" + line("00000002") + "\r\n").encode(),
    (line() + "\n" + line("00000002")).encode(),
])
def test_line_endings_are_not_broken(tmp_path, caplog, content):
    assert set(load(tmp_path, content)) == {"00000001", "00000002"}
    assert warnings(caplog) == []


@pytest.mark.parametrize("bad", [
    line("00000002", bsns_year="2023"),
    line("00000002", corp_code=2),
    line(),  # 같은 회사가 두 번: 같은 내용
    line(status="NO_DATA"),  # 같은 회사가 두 번: 외화가 아닌 줄
    "null",
    "   ",
    line("00000002")[:-5],  # 쓰다 끊긴 마지막 줄
])
def test_bad_last_line_drops_the_file_with_one_warning(tmp_path, caplog, bad):
    assert load(tmp_path, (line() + "\n" + bad + "\n").encode()) == {}
    assert len(warnings(caplog)) == 1


def test_duplicate_company_after_non_foreign_line_drops_the_file(tmp_path, caplog):
    assert load(tmp_path, (line(status="OK") + "\n" + line() + "\n").encode()) == {}
    assert len(warnings(caplog)) == 1


def test_extra_account_with_other_reason_is_not_foreign(tmp_path, caplog):
    mixed = line(missing_accounts={**FOREIGN, "EXTRA": "NO_DATA"})
    more = line("00000002", missing_accounts={**FOREIGN, "EXTRA": "FOREIGN_CURRENCY"})
    assert set(load(tmp_path, (mixed + "\n" + more + "\n").encode())) == {"00000002"}
    assert warnings(caplog) == []


@pytest.mark.parametrize("rcept_no", ["00000101000001", "20241301000001", "２０２４０３２１０００８７２", "", "20240321000872\n"])
def test_impossible_receipt_numbers_are_silent(tmp_path, caplog, rcept_no):
    assert load(tmp_path, (line(rcept_no=rcept_no) + "\n").encode()) == {}
    assert warnings(caplog) == []


def test_log_has_no_path_line_or_company(tmp_path, caplog):
    caplog.set_level(logging.DEBUG, logger="kgraph.api")
    load(tmp_path, (line("99999999") + "\n{secret-content\n").encode())
    text = "\n".join(r.getMessage() for r in caplog.records)
    for hidden in (str(tmp_path), "99999999", "secret-content", "FOREIGN"):
        assert hidden not in text


def test_priority_on_filing_day_and_duplicate_request_years():
    filed = {2023: date(2024, 3, 29)}
    assert main.missing_financials([], [2023, 2023], date(2024, 3, 28), filed) == "2023=NO_DATA"
    assert main.missing_financials([], [2023, 2023], date(2024, 3, 29), filed) == "2023=FOREIGN_CURRENCY"
    assert main.missing_financials([], None, date(2027, 1, 2), filed) == (
        "2021=NO_DATA,2022=NO_DATA,2023=FOREIGN_CURRENCY,2024=NO_DATA,2025=NO_DATA")
