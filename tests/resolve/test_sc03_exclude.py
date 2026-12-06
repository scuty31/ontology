"""T-48: sc03 make --exclude-sheet (이전 표본 제외, 추출 전 적용)."""
import csv
import hashlib
import json

from kgraph.resolve import sc03

VER = "0.2.3+test"


def _pop(n=300):
    rows = []
    for i in range(n):
        src = "DIRECTORY" if i % 3 == 0 else ("MASTER" if i % 3 == 1 else "")
        rows.append({
            "filer_id": f"F{i % 40:03d}", "filer_name": "제출", "endpoint": "otrCprInvstmntSttus", "role": "dst",
            "name_raw": f"(주)회사{i}", "name_clean": f"회사{i % 250}", "method": "NAME_EXACT" if src else "UNRESOLVED",
            "detail": "", "score": "1", "foreign_like": "", "entity_id": f"E{i}", "entity_name": f"회사{i}",
            "entity_market": "", "candidate_source": src, "candidates": "", "relation_count": "1",
            "evidence_url": "", "resolver_version": VER,
        })
    return rows


def _prev(rows, idx):
    return [rows[i] for i in idx]


def test_exclude_by_key_and_name_clean_before_sampling():
    pop = _pop()
    prev = _prev(pop, [0, 1, 2, 3])
    rows, meta = sc03.make_sheet(pop, n=50, seed=1, exclude_rows=prev)
    keys = {(r["filer_id"], r["name_raw"]) for r in prev}
    names = {r["name_clean"] for r in prev}
    assert all((r["filer_id"], r["name_raw"]) not in keys for r in rows)
    assert all(r["name_clean"] not in names for r in rows)
    # name_clean i%250: 회사0..3 은 i=250..253 행에도 있다 -> name_clean 쪽 4건
    assert meta["excluded_by_key"] == 4
    assert meta["excluded_by_name_clean"] == 4
    assert meta["population_size_before_exclude"] == 300
    assert meta["population_size"] == 292
    assert meta["unmatched_exclude_keys"] == 0


def test_overlap_counted_once_and_unmatched():
    pop = _pop()
    prev = _prev(pop, [5]) + [{"filer_id": "ZZZ", "name_raw": "없는회사", "name_clean": ""}]
    _, meta = sc03.make_sheet(pop, n=20, seed=1, exclude_rows=prev)
    assert meta["excluded_by_key"] == 1
    assert meta["excluded_by_name_clean"] == 1   # i=255(같은 name_clean 회사5)만. 5번 행은 key 로 한 번만 셈
    assert meta["unmatched_exclude_keys"] == 1
    assert meta["population_size"] == 298


def test_excluded_applied_before_stratification_keeps_directory_ratio():
    pop = _pop(600)
    prev = [r for r in pop if r["candidate_source"] == "DIRECTORY"][:100]
    rows, meta = sc03.make_sheet(pop, n=100, seed=2, exclude_rows=prev)
    assert abs(meta["population_directory_ratio"] - meta["sheet_directory_ratio"]) <= 0.05
    assert meta["sheet_sources"] == dict(sorted(meta["sheet_sources"].items()))
    assert len(rows) == 100


def test_no_option_unchanged():
    pop = _pop()
    a, ma = sc03.make_sheet(pop, n=50, seed=9, generated_at="x")
    b, mb = sc03.make_sheet(pop, n=50, seed=9, generated_at="x", exclude_rows=None)
    assert a == b and ma == mb
    for k in ("excluded_sheets", "excluded_by_key", "population_size_before_exclude", "unmatched_exclude_keys"):
        assert k not in ma
    assert ma["population_size"] == 300


def test_empty_exclude_equals_no_exclude_rows():
    pop = _pop()
    a, _ = sc03.make_sheet(pop, n=50, seed=9, generated_at="x")
    b, mb = sc03.make_sheet(pop, n=50, seed=9, generated_at="x", exclude_rows=[])
    assert a == b and mb["excluded_by_key"] == 0


def test_cli_multiple_exclude_sheets(tmp_path):
    pop = _pop()
    rep = tmp_path / "rep.csv"
    with open(rep, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pop[0]))
        w.writeheader()
        w.writerows(pop)
    sheets = []
    for name, idx in (("a.csv", [0, 1]), ("b.csv", [10, 11])):
        p = tmp_path / name
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["filer_id", "name_raw", "name_clean"])
            w.writeheader()
            for i in idx:
                w.writerow({k: pop[i][k] for k in ("filer_id", "name_raw", "name_clean")})
        sheets.append(p)
    out = tmp_path / "out"
    rc = sc03.main(["make", "--report", str(rep), "--out", str(out), "--n", "30", "--seed", "5", "--stem", "s",
                    "--exclude-sheet", str(sheets[0]), "--exclude-sheet", str(sheets[1])])
    assert rc == 0
    meta = json.loads((out / "s.meta.json").read_text(encoding="utf-8"))
    assert [e["md5"] for e in meta["excluded_sheets"]] == [hashlib.md5(p.read_bytes()).hexdigest() for p in sheets]
    assert meta["excluded_by_key"] == 4
    assert meta["population_size"] == 300 - 4 - meta["excluded_by_name_clean"]
    got = list(csv.DictReader(open(out / "s.csv", encoding="utf-8-sig")))
    assert len(got) == 30 and all(r["verdict"] == "" for r in got)
