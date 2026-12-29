"""T-119 R5: the header-name inventory check and its guard. Uses made-up filings only."""
import csv
import subprocess
import sys
from pathlib import Path

import pytest

from eval.extraction import header_names as h
from kgraph.extract.rules import load_rulebook

LOCAL = pytest.mark.skipif(not h.RCEPT_LIST.is_file(), reason="T-79 local list absent")


@pytest.fixture
def inventory():
    """A classified inventory that agrees with the rule dictionary."""
    book = load_rulebook()
    expected = h.dictionary_rows(book)
    seen = {name: {"20260331000001"} for name in [*expected, "본문"]}
    rows = [dict(zip(h.COLUMNS, (name, "1", "20260331000001", *expected[name], ""))) for name in expected]
    rows.append(dict(zip(h.COLUMNS, ("본문", "1", "20260331000001", "EXCLUDED", "", "", "BODY_TEXT"))))
    return rows, seen, book


def test_complete_inventory_has_no_problem(inventory):
    assert h.check(*inventory) == []


@pytest.mark.parametrize("change, problem", [
    (lambda rows: rows.pop(), "missing name"), (lambda rows: rows.append(rows[0] | {"name": "없는이름"}), "extra name"),
    (lambda rows: rows[-1].update(category=""), "unclassified"), (lambda rows: rows[-1].update(reason=""), "reason"),
    (lambda rows: rows[-1].update(reason="OTHER"), "reason"), (lambda rows: rows[-1].update(doc_count="2"), "count"),
    (lambda rows: rows[0].update(role_or_field="amount"), "dictionary and CSV differ"),
    (lambda rows: rows[0].update(category="EXCLUDED", reason="OTHER_TOPIC"), "dictionary and CSV differ"),
    (lambda rows: rows.append(dict(rows[0])), "duplicate")])
def test_every_defect_is_reported(inventory, change, problem):
    rows, seen, book = inventory
    change(rows)
    assert any(problem in line for line in h.check(rows, seen, book))


def test_write_keeps_judgements_and_leaves_new_names_blank(tmp_path):
    path = tmp_path / "names.csv"
    assert h.write_csv(path, {"가": {"1"}}) == 1
    rows = h.read_csv(path)
    rows[0].update(category="EXCLUDED", reason="BODY_TEXT")
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, h.COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    assert h.write_csv(path, {"가": {"1", "2"}, "나": {"2"}}) == 1
    assert [(row["name"], row["doc_count"], row["category"]) for row in h.read_csv(path)] == [
        ("가", "2", "EXCLUDED"), ("나", "1", "")]


def test_guard_blocks_before_opening(tmp_path):
    docs, gold = tmp_path / "docs", tmp_path / "gold"
    guard = h.make_guard([docs / "a.json"], docs, gold)
    guard("open", (str(docs / "a.json"), "r", 0))
    guard("open", (str(tmp_path / "other.txt"), "r", 0))
    guard("open", (3, "r", 0))
    for event, target in (("open", docs / "b.json"), ("open", gold / "a.jsonl"), ("os.listdir", docs),
                          ("os.scandir", gold), ("glob.glob", docs / "*.json")):
        with pytest.raises(h.BlockedOpen):
            guard(event, (str(target),))


def test_guard_works_as_an_audit_hook(tmp_path):
    """In a separate process, because audit hooks cannot be removed."""
    docs = tmp_path / "docs"
    docs.mkdir()
    for name in ("a", "b"):
        (docs / f"{name}.json").write_text("{}")
    code = ("import sys, pathlib; from eval.extraction import header_names as h; d = pathlib.Path(sys.argv[1]);"
            "sys.addaudithook(h.make_guard([d / 'a.json'], d)); (d / 'a.json').read_text();\n"
            "try: (d / 'b.json').read_text()\nexcept h.BlockedOpen: print('blocked')")
    done = subprocess.run([sys.executable, "-c", code, str(docs)], capture_output=True, text=True, cwd=h.ROOT)
    assert done.stdout.strip() == "blocked", done.stderr


def _check(path: Path) -> int:
    return subprocess.run([sys.executable, "-X", "utf8", "-m", "eval.extraction.header_names", "--check", "--csv",
                           str(path)], cwd=h.ROOT, capture_output=True).returncode


@LOCAL
def test_check_exit_codes_on_the_development_filings(tmp_path):
    lines = h.CSV_PATH.read_text(encoding="utf-8").splitlines(keepends=True)
    assert _check(h.CSV_PATH) == 0
    short = tmp_path / "short.csv"
    short.write_text("".join(lines[:-1]), encoding="utf-8")
    assert _check(short) == 1
    rows = h.read_csv(h.CSV_PATH)
    rows[-1]["category"] = ""
    blank = tmp_path / "blank.csv"
    with blank.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, h.COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    assert _check(blank) == 1
