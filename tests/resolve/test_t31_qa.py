"""T-31 QA (qa-tester): F-08 보강 테스트.

- 합성 데이터: 규칙 우선순위, 동명이인, 해외명, PERSON, FUZZY confidence, 중복 중단, SC-03 시트/채점(가짜 검수 결과).
- 실데이터(data/normalized, eval/sc03): 파일이 없으면 skip. DART·Neo4j 미사용, 읽기만 한다.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from kgraph.common.ids import make_unresolved_id
from kgraph.resolve import sc03
from kgraph.resolve.relations import _confidence, resolve_relations
from kgraph.resolve.resolver import FuzzyParams, Resolution, Resolver
from kgraph.ingest.dart.ownership import EntityRef

ROOT = Path(__file__).resolve().parents[2]
NORM = ROOT / "data" / "normalized"
SHEET = ROOT / "eval" / "sc03" / "sc03_sheet_20261202.csv"
SHEET_META = SHEET.with_suffix(".meta.json")
ALIAS = ROOT / "config" / "alias_overrides.csv"


# ---------------------------------------------------------------- 합성: 규칙 우선순위
def _write_alias(tmp_path: Path, rows: list[tuple[str, str, str]]) -> Path:
    p = tmp_path / "alias.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name_raw", "entity_id", "filer_id", "note"])
        for name, eid, filer in rows:
            w.writerow([name, eid, filer, "qa test row"])
    return p


def test_corp_code_beats_override(tmp_path, master):
    alias = _write_alias(tmp_path, [("삼성전자", "00149655", "")])
    r = Resolver(master, alias)
    res = r.resolve(EntityRef(corp_code="126380", name_raw="삼성전자", kind_hint="ORG"))
    assert (res.method, res.entity_id) == ("CORP_CODE", "00126380")   # zfill(8)


def test_filer_scoped_override_beats_global(tmp_path, master):
    alias = _write_alias(tmp_path, [("대원", "00148540", ""), ("대원", "00266961", "00999999")])
    r = Resolver(master, alias)
    ref = EntityRef(corp_code=None, name_raw="대원", kind_hint="ORG")
    assert r.resolve(ref, "00999999").entity_id == "00266961"
    assert r.resolve(ref, "00999999").detail == "override_filer"
    assert r.resolve(ref, "00111111").entity_id == "00148540"
    assert r.resolve(ref, "00111111").detail == "override"


def test_override_beats_exact_and_force_unresolved(tmp_path, master):
    alias = _write_alias(tmp_path, [("삼성전자(주)", "UNRESOLVED", "")])
    r = Resolver(master, alias)
    res = r.resolve(EntityRef(corp_code=None, name_raw="삼성전자(주)", kind_hint="ORG"))
    assert res.method == "UNRESOLVED" and res.entity_id.startswith("UNR:") and res.detail == "override_unresolved"


def test_exact_beats_fuzzy(master):
    r = Resolver(master)
    res = r.resolve(EntityRef(corp_code=None, name_raw="(주)삼성전자", kind_hint="ORG"))
    assert res.method == "EXACT" and res.score == 1.0


def test_empty_and_whitespace_name_does_not_crash(master):
    r = Resolver(master)
    for raw in ("", "   ", "-"):
        res = r.resolve(EntityRef(corp_code=None, name_raw=raw, kind_hint="ORG"))
        assert res.method in ("UNRESOLVED", "PERSON")
        assert res.entity_id


def test_homonym_directory_two_unlisted_unresolved_with_candidates(master, directory):
    r = Resolver(master, directory=directory)
    res = r.resolve(EntityRef(corp_code=None, name_raw="(주)대원", kind_hint="ORG"))
    assert res.method == "UNRESOLVED"
    assert {c[0] for c in res.candidates} >= {"01000002", "01000003"}


def test_foreign_name_unresolved_even_if_similar(master, directory):
    r = Resolver(master, directory=directory)
    res = r.resolve(EntityRef(corp_code=None, name_raw="Samsung Electronics America, Inc.", kind_hint="ORG"))
    assert res.method == "UNRESOLVED" and res.foreign_like


def test_person_same_name_same_filer_same_id_other_filer_other_id(master):
    r = Resolver(master)
    ref = EntityRef(corp_code=None, name_raw="홍길동", kind_hint="PERSON")
    a, b, c = r.resolve(ref, "00000001"), r.resolve(ref, "00000001"), r.resolve(ref, "00000002")
    assert a.entity_id == b.entity_id and a.entity_id != c.entity_id
    assert a.entity_id.startswith("PER:") and a.method == "PERSON"


# ---------------------------------------------------------------- 합성: FUZZY
def _res(method: str, score: float) -> Resolution:
    return Resolution(entity_id="00000001", method=method, score=score, candidates=[], detail="",
                      name_clean="x", kind="ORG")


@pytest.mark.parametrize("pair,expected", [
    (("EXACT", 1.0, "EXACT", 1.0), 1.0),
    (("FUZZY", 0.93, "EXACT", 1.0), 0.93),
    (("EXACT", 1.0, "FUZZY", 0.91), 0.91),
    (("FUZZY", 0.93, "FUZZY", 0.91), 0.91),
    (("UNRESOLVED", 0.0, "EXACT", 1.0), 1.0),   # 미해소 끝점은 confidence를 0으로 끌어내리지 않음(CR-08)
])
def test_confidence_rule(pair, expected):
    assert _confidence(_res(pair[0], pair[1]), _res(pair[2], pair[3])) == pytest.approx(expected)


def test_fuzzy_pool_master_never_returns_directory_entity(master, mk):
    # 이름표에만 있는 이름의 오타 -> master 풀이면 FUZZY 불가
    dir_only = [mk.ent("01999999", "가나다라마바사아자", market="UNLISTED")]
    r = Resolver(master, directory=dir_only)
    assert r.fuzzy.pool == "master"
    res = r.resolve(EntityRef(corp_code=None, name_raw="가나다라마바사아차", kind_hint="ORG"))
    assert res.method != "FUZZY"
    r_all = Resolver(master, directory=dir_only, fuzzy=FuzzyParams(pool="all"))
    res_all = r_all.resolve(EntityRef(corp_code=None, name_raw="가나다라마바사아차", kind_hint="ORG"))
    # pool=all 옵션에서는 후보가 될 수 있다(옵션 동작 차이 확인)
    assert res_all.method in ("FUZZY", "UNRESOLVED")


# ---------------------------------------------------------------- 합성: 중복 중단
def test_dup_rule_error_cli_exit_2(tmp_path, master, mk, monkeypatch):
    from kgraph.common.io import write_jsonl
    from kgraph.resolve.__main__ import main as resolve_main
    raw = tmp_path / "raw"
    raw.mkdir()
    rows = [mk.inv("00126380", "삼성전자(주)", "CJ(주)", ratio=1.0), mk.inv("00126380", "삼성전자(주)", "CJ(주)", ratio=2.0)]
    write_jsonl(raw / "ownership_2025.jsonl", rows)
    mpath = tmp_path / "master.jsonl"
    write_jsonl(mpath, master)
    out = tmp_path / "out"
    code = resolve_main(["--in", str(raw), "--out", str(out), "--master", str(mpath), "--no-directory",
                         "--alias-file", str(tmp_path / "none.csv"), "--dup-rule", "error"])
    assert code == 2
    assert not (out / "relations" / "ownership_2025.jsonl").exists()
    code = resolve_main(["--in", str(raw), "--out", str(tmp_path / "out2"), "--master", str(mpath), "--no-directory",
                         "--alias-file", str(tmp_path / "none.csv")])
    assert code == 0


# ---------------------------------------------------------------- 합성: SC-03 시트·채점
def _report_rows(n_dir: int, n_mas: int, n_unr: int, version: str = "v-qa") -> list[dict]:
    rows = []
    for i in range(n_dir + n_mas + n_unr):
        src = "DIRECTORY" if i < n_dir else ("MASTER" if i < n_dir + n_mas else "")
        rows.append({"role": "dst", "endpoint": "otrCprInvstmntSttus", "filer_id": f"{i % 7:08d}",
                     "filer_name": "f", "name_raw": f"n{i}", "name_clean": f"n{i}",
                     "entity_id": f"{i:08d}" if src else f"UNR:{i:012x}",
                     "entity_name": "e", "entity_market": "UNLISTED", "candidate_source": src,
                     "method": "EXACT" if src else "UNRESOLVED", "detail": "", "score": "1.0",
                     "foreign_like": "N", "candidates": "", "relation_count": "1", "evidence_url": "u",
                     "resolver_version": version})
    # 모집단 밖 행(최대주주 src)은 시트에 들어가면 안 됨
    rows.append(dict(rows[0], role="src", endpoint="hyslrSttus", name_raw="outside"))
    return rows


def test_sc03_make_population_filter_and_ratio(tmp_path):
    rows, meta = sc03.make_sheet(_report_rows(300, 100, 600), n=200, seed=1, generated_at="2026-12-02T00:00:00+00:00")
    assert len(rows) == 200 and meta["population_size"] == 1000
    assert all(r["name_raw"] != "outside" for r in rows)
    assert meta["sheet_sources"] == {"DIRECTORY": 60, "MASTER": 20, "": 120}
    assert meta["population_directory_ratio"] == 0.3 and meta["sheet_directory_ratio"] == 0.3
    assert len({(r["filer_id"], r["name_raw"]) for r in rows}) == 200
    assert all(r["resolved_entity_id"] == "" for r in rows if r["method"] == "UNRESOLVED")
    p = sc03.write_sheet(rows, meta, tmp_path, "s")
    assert p.read_bytes()[:3] == b"\xef\xbb\xbf"
    with pytest.raises(FileExistsError):
        sc03.write_sheet(rows, meta, tmp_path, "s")


def test_sc03_small_population_n_greater_than_pop():
    rows, meta = sc03.make_sheet(_report_rows(2, 1, 2), n=200, seed=1)
    assert len(rows) == 5 and meta["n_sheet"] == 5


def test_sc03_empty_population():
    rows, meta = sc03.make_sheet([], n=200)
    assert rows == [] and meta["population_size"] == 0


def test_sc03_score_fake_verdicts_hand_computed():
    rows, _ = sc03.make_sheet(_report_rows(30, 10, 60), n=100, seed=3)
    # 해소 행 40: O 38 X 2 / 미해소 행 60: O 57 X 1 ? 2  -> 정확도 95/98
    res_i = [r for r in rows if r["method"] != "UNRESOLVED"]
    unr_i = [r for r in rows if r["method"] == "UNRESOLVED"]
    for i, r in enumerate(res_i):
        r["verdict"] = "X" if i < 2 else "o"
    for i, r in enumerate(unr_i):
        r["verdict"] = "x" if i < 1 else ("?" if i < 3 else "O")
    s = sc03.score_sheet(rows)
    assert (s["judged"], s["correct"], s["wrong"], s["skipped"], s["unreviewed"]) == (98, 95, 3, 2, 0)
    assert s["accuracy"] == round(95 / 98, 4)
    assert s["precision_resolved"] == round(38 / 40, 4)
    assert s["correct_rate_unresolved"] == round(57 / 58, 4)
    assert s["resolution_rate_sheet"] == 0.4
    assert s["pass"] is True and len(s["errors"]) == 3
    assert s["accuracy_wilson95_lower"] < s["accuracy"]
    rows[-1]["verdict"] = ""
    assert sc03.score_sheet(rows)["pass"] is False          # 미검수가 있으면 PASS 아님


def test_sc03_score_cli_writes_md_json(tmp_path):
    rows, meta = sc03.make_sheet(_report_rows(3, 1, 6), n=10, seed=1)
    for r in rows:
        r["verdict"] = "O"
    p = sc03.write_sheet(rows, meta, tmp_path, "s")
    assert sc03.main(["score", "--sheet", str(p)]) == 0
    out = json.loads(p.with_name("s_result.json").read_text(encoding="utf-8"))
    assert out["accuracy"] == 1.0 and out["rows"] == 10
    assert p.with_name("s_result.md").exists()


# ---------------------------------------------------------------- 실데이터 (있으면)
def _jsonl(p: Path):
    with open(p, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


need_real = pytest.mark.skipif(not (NORM / "relations" / "ownership_2025.jsonl").exists()
                               or not (NORM / "entities" / "dart_master.jsonl").exists(),
                               reason="실데이터 산출물 없음")


@pytest.fixture(scope="module")
def real():
    master = {e["entity_id"]: e for e in _jsonl(NORM / "entities" / "dart_master.jsonl")}
    directory = {e["entity_id"]: e for e in _jsonl(NORM / "entities" / "dart_directory.jsonl")}
    unr = {e["entity_id"]: e for e in _jsonl(NORM / "entities" / "unresolved.jsonl")}
    # T-86: T-54 R7 승격으로 해소 산출물이 5개 연도(2021~2025)다. 해소 리포트·그룹 CSV 는 5개 연도 합이므로 전부 읽는다.
    years = ("2021", "2022", "2023", "2024", "2025")
    rels = {fy: list(_jsonl(NORM / "relations" / f"ownership_{fy}.jsonl")) for fy in years}
    evid = {}
    for fy in years:
        for e in _jsonl(NORM / "evidence" / f"ownership_{fy}.jsonl"):
            evid[e["evidence_id"]] = e
    with open(NORM / "resolve_report.csv", encoding="utf-8-sig", newline="") as f:
        report = list(csv.DictReader(f))
    summary = json.loads((NORM / "resolve_summary.json").read_text(encoding="utf-8"))
    return dict(master=master, directory=directory, unr=unr, rels=rels, evid=evid, report=report, summary=summary)


@need_real
def test_real_relation_counts_and_unique_ids(real):
    n = {fy: len(v) for fy, v in real["rels"].items()}
    # 0.2.2(D-87): 박상준 FY2022 1 -> 2. T-86: 5개 연도 승격본(T-54 R7), 연도별 줄 수 = 파일 직접 계산, FY2022 50,243 불변
    assert n == {"2021": 47475, "2022": 50243, "2023": 52515, "2024": 54551, "2025": 55907}
    assert sum(n.values()) == 260691
    ids = Counter(r["relation_id"] for v in real["rels"].values() for r in v)
    assert max(ids.values()) == 1


@need_real
def test_real_all_endpoints_and_evidence_exist(real):
    ents = set(real["master"]) | set(real["directory"]) | set(real["unr"])
    bad = [r["relation_id"] for v in real["rels"].values() for r in v
           if r["src_id"] not in ents or r["dst_id"] not in ents]
    assert bad == []
    assert all(ev in real["evid"] for v in real["rels"].values() for r in v for ev in r["evidence_ids"])
    assert all(r["valid_to"] is None and r["src_id"] != r["dst_id"] for v in real["rels"].values() for r in v)


@need_real
def test_real_directory_disjoint_from_master_and_unlisted(real):
    assert not set(real["directory"]) & set(real["master"])
    assert {e["market"] for e in real["directory"].values()} == {"UNLISTED"}
    assert all(i.startswith(("UNR:", "PER:")) for i in real["unr"])


@need_real
def test_real_fuzzy_master_only_and_confidence(real):
    fz = [r for r in real["report"] if r["method"] == "FUZZY"]
    # T-86: 5개 연도 리포트 — FUZZY 그룹 행 6개(MASTER 한정), 관계 신뢰도 < 1.0 은 11개(= 6개 행의 relation_count 합)
    assert len(fz) == 6 and all(r["entity_id"] in real["master"] for r in fz)
    assert all(r["candidate_source"] == "MASTER" for r in fz)
    confs = sorted(r["confidence"] for v in real["rels"].values() for r in v if r["confidence"] < 1.0)
    assert len(confs) == 11 == sum(int(r["relation_count"]) for r in fz) and all(0.9 <= c < 1.0 for c in confs)


@need_real
def test_real_investment_dst_rate(real):
    agg, src = Counter(), Counter()
    for r in real["report"]:
        if r["role"] == "dst" and r["endpoint"] == "otrCprInvstmntSttus" and r["method"] != "PERSON":
            c = int(r["relation_count"])
            agg[r["method"]] += c
            if r["method"] != "UNRESOLVED":
                src[r["candidate_source"] or "OTHER"] += c
    tot = sum(agg.values())
    # T-86: 5개 연도 합. tot = 원천 raw_relations 5개 파일의 otrCprInvstmntSttus 168,029줄 - 정확 중복 제거 24줄(resolve_exact_duplicates.csv)
    assert tot == 168029 - 24 == 168005
    assert tot - agg["UNRESOLVED"] == 57204
    assert src == {"MASTER": 13906, "DIRECTORY": 43285, "OTHER": 13}


def _person_groups():
    with open(NORM / "resolve_person_groups.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


@need_real
def test_real_same_person_indistinct_by_year(real):
    with open(NORM / "resolve_person_groups.csv", encoding="utf-8-sig", newline="") as f:
        g = [r for r in csv.DictReader(f) if r["decision"] == "same_person_indistinct"]
    by_year = Counter(real["evid"][r["evidence_id"]]["bsns_year"] for r in g)
    # 0.2.2(D-87): 박상준(72년생/60년생) split. T-86: 5개 연도(FY2022 4 불변), 근거 파일 직접 집계
    assert by_year == {2021: 2, 2022: 4, 2023: 2, 2024: 1, 2025: 1}
    assert any(r["decision"] == "split" and r["filer_id"] == "01199727" for r in _person_groups())


@need_real
def test_real_overrides_cited_stock_codes_match_master(real):
    with open(ALIAS, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    checked = 0
    for r in rows:
        codes = re.findall(r"종목코드 (\d{6})", r["note"])
        if codes:
            e = real["master"].get(r["entity_id"])
            assert e is not None and e["stock_code"] in codes, r
            checked += 1
        elif r["entity_id"] not in ("UNRESOLVED", "PERSON"):
            assert r["entity_id"] in real["master"] or r["entity_id"] in real["directory"] \
                or r["entity_id"] in real["unr"], r
    assert checked == 21   # 구상호·약칭 21행(종목코드 근거), 이름표 2행, UNRESOLVED 7행, UNR 1행, T-20 KT&G 1행


@need_real
def test_real_foreign_subsidiary_overrides_stay_unresolved(real):
    names = {"강남제비스코(곤산)", "STX(대련)엔진", "에스디생명공학(일본법인)", "OJC(해외,종속회사)",
             "USC(해외,종속회사)", "UHC(해외,종속회사)"}
    hit = [r for r in real["report"] if r["name_raw"] in names]
    assert hit, "보정 대상 원문이 리포트에 없음"
    assert all(r["method"] == "UNRESOLVED" and r["detail"] == "override_unresolved" for r in hit)
    assert make_unresolved_id("한국비즈니스금융대부") == "UNR:a19a7a1576e7"
    assert "UNR:a19a7a1576e7" in real["unr"]


SHEET_V022 = ROOT / "eval" / "sc03" / "sc03_sheet_20261202_v022.csv"
SHEETS = [p for p in (SHEET, SHEET_V022) if p.exists()]
need_sheet = pytest.mark.skipif(not SHEETS or not (NORM / "resolve_report.csv").exists(), reason="SC-03 시트 없음")


def _read_sheet(path: Path) -> tuple[list[str], list[dict], dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        rows = list(rd)
    return list(rd.fieldnames or []), rows, json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))


@need_sheet
@pytest.mark.parametrize("path", SHEETS, ids=lambda p: p.stem)
def test_real_sheet_format(path):
    assert path.read_bytes()[:3] == "﻿".encode("utf-8")
    cols, rows, meta = _read_sheet(path)
    assert cols == sc03.SHEET_COLUMNS
    assert len(rows) == 200 and meta["n_sheet"] == 200
    # 버전 열 = 생성 시점 해소기. 현재 리포트 버전과 다를 수 있으나 시트 안에서는 하나, meta와 같아야 함
    assert len({r["resolver_version"] for r in rows}) == 1
    assert {r["resolver_version"] for r in rows} == {meta["resolver_version"]}
    assert {r["generated_at"] for r in rows} == {meta["generated_at"]}
    assert all(r["verdict"] in {"", "O", "X", "?"} for r in rows)
    assert abs(meta["population_directory_ratio"] - meta["sheet_directory_ratio"]) <= 0.05
    # 리포트 행 키에 보고서(rcept_no)가 들어 있어 (제출회사, 원문명)은 유일하지 않다(실데이터 1쌍: 00164742
    # "Beijing HYUNDAI TRANSYS Transmission" 2024/2026 접수 보고서). (제출회사, 원문명, 보고서)는 유일
    assert len({(r["filer_id"], r["name_raw"], r["dart_report_url"]) for r in rows}) == 200


@need_sheet
def test_real_sheet_reproducible_same_report_same_seed(real):
    """(a) 재현성: 같은 리포트·같은 시드로 두 번 뽑으면 같은 200행(현재 리포트 기준, 과거 시트와 비교하지 않음)."""
    meta = _read_sheet(SHEETS[-1])[2]
    a, ma = sc03.make_sheet(real["report"], n=200, seed=meta["seed"], generated_at="2026-12-02T00:00:00+00:00")
    b, mb = sc03.make_sheet(real["report"], n=200, seed=meta["seed"], generated_at="2026-12-02T00:00:00+00:00")
    assert len(a) == 200 and a == b and ma == mb
    assert all(r["verdict"] == "" and r["correct_entity_id"] == "" for r in a)
    assert abs(ma["population_directory_ratio"] - ma["sheet_directory_ratio"]) <= 0.05


@need_sheet
@pytest.mark.skipif(not SHEET_V022.exists(), reason="v022 시트 없음")
def test_real_v022_sheet_rows_preserved_in_current_report(real):
    """D-140: 기존 O의 결과를 보존하고 사용자 재확인 X는 확정 별칭으로 해소한다."""
    _cols, rows, _meta = _read_sheet(SHEET_V022)
    assert Counter(r["verdict"] for r in rows) == {"O": 188, "X": 12}
    pop = {(r["filer_id"], r["name_raw"], r["evidence_url"]): r for r in real["report"]
           if r["endpoint"] == "otrCprInvstmntSttus" and r["role"] == "dst"}
    changed = []
    for s in rows:
        cur = pop.get((s["filer_id"], s["name_raw"], s["dart_report_url"]))
        if cur is None:
            changed.append((s["sheet_no"], s["name_raw"], "missing"))
            continue
        cur_eid = "" if cur["method"] == "UNRESOLVED" else cur["entity_id"]
        expected = (s["method"], s["resolved_entity_id"])
        if s["verdict"] == "X":
            assert re.fullmatch(r"\d{8}", s["correct_entity_id"])
            expected = ("ALIAS", s["correct_entity_id"])
        if (cur["method"], cur_eid) != expected:
            changed.append((s["sheet_no"], s["name_raw"], s["method"], s["resolved_entity_id"], cur["method"], cur_eid))
    assert changed == []
