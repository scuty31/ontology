"""T-56 stage A cross QA (independent). All data is synthetic; no DART, Neo4j or LLM calls."""
import json
import random
from datetime import date

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.common.models import Evidence, FinancialFact
from kgraph.ingest.dart import financials
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.errors import DartApiError
from kgraph.ingest.dart.ownership import cache_json_path
from kgraph.store.load import read_kind

A, B, C = "99000001", "99000002", "99000003"
RCEPT = "20260401000001"


def row(name, amount, *, corp=A, sj="IS", fs="CFS", rcept=RCEPT, **extra):
    return {"corp_code": corp, "rcept_no": rcept, "fs_div": fs, "sj_div": sj,
            "account_nm": name, "thstrm_amount": amount, "currency": "KRW", **extra}


class Fake:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests = []

    def get_json(self, endpoint, params):
        self.requests.append(params)
        item = self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]
        if isinstance(item, Exception):
            raise item
        return item


def run(rows, corps=(A,), **kw):
    return financials.collect_key_accounts(Fake({"status": "000", "list": rows}), list(corps), 2025, **kw)


def facts(result, corp=A):
    return {f.account: f.value_krw for f in result.facts if f.entity_id == corp}


# ---- prior-period contamination -------------------------------------------------
def test_prior_period_values_never_used():
    r = run([row("매출액", "", frmtrm_amount="500", bfefrmtrm_amount="600"),
             row("영업이익", "-", frmtrm_amount="7", frmtrm_dt="2024.12.31"),
             row("당기순이익", "5", frmtrm_amount="9", bfefrmtrm_amount="8")])
    assert facts(r) == {"NET_INCOME": 5}
    assert r.manifest[0]["missing_accounts"]["REVENUE"] == "MISSING_VALUE"
    assert r.manifest[0]["missing_accounts"]["OPERATING_INCOME"] == "MISSING_VALUE"


def test_prior_period_only_row_keeps_missing_key_error():
    bad = row("매출액", "1")
    del bad["thstrm_amount"]
    bad["frmtrm_amount"] = "1"
    with pytest.raises(ValueError, match="thstrm_amount"):
        run([bad])


def test_closing_date_not_taken_from_prior_period_fields():
    r = run([row("매출액", "1", thstrm_dt="2025.01.01 ~ 2025.12.31", frmtrm_dt="2024.01.01 ~ 2024.06.30")])
    assert r.evidence[0].report_name == "사업보고서 (2025.12)"
    assert r.report["non_december_count"] == 0
    r = run([row("자산총계", "1", sj="BS", thstrm_dt="2025.12.31 현재")])
    assert r.evidence[0].report_name == "사업보고서 (2025.12)"


# ---- CFS / OFS -----------------------------------------------------------------
def test_cfs_partial_never_filled_from_ofs():
    rows = [row("매출액", "10", fs="CFS")] + [
        row(n, "1", fs="OFS", sj=sj) for n, sj in
        (("영업이익", "IS"), ("당기순이익", "IS"), ("자산총계", "BS"), ("부채총계", "BS"), ("자본총계", "BS"))]
    r = run(rows)
    assert facts(r) == {"REVENUE": 10}
    assert {f.fs_div for f in r.facts} == {"CFS"}
    assert r.manifest[0]["status"] == "PARTIAL"


def test_ofs_used_only_when_cfs_yields_nothing():
    r = run([row("매출액", "-", fs="CFS"), row("매출액", "3", fs="OFS")])
    assert {(f.fs_div, f.value_krw) for f in r.facts} == {("OFS", 3)}


def test_cfs_foreign_only_does_not_block_ofs_and_nothing_mixed():
    r = run([row("매출액", "100", fs="CFS", currency="USD"), row("매출액", "3", fs="OFS")])
    assert {(f.fs_div, f.value_krw) for f in r.facts} == {("OFS", 3)}


# ---- value parsing -----------------------------------------------------------------
@pytest.mark.parametrize(("raw", "expected"), [
    ("1,234,567", 1234567), ("(1,234)", -1234), ("-1,234", -1234), (" 12 ", 12), ("0", 0), ("-0", 0),
    (5, 5), (5.0, 5), ("1 234", 1234), ("-", None), ("--", None), ("", None), ("  ", None), (None, None),
    ("abc", None), ("1.5", None), ("N/A", None), ("해당없음", None), ("+5", None), ("1e3", None),
])
def test_amount_parsing(raw, expected):
    r = run([row("매출액", raw)])
    if expected is None:
        assert r.facts == []
        assert r.report["reason_counts"]["MISSING_VALUE"] == 1
    else:
        assert facts(r) == {"REVENUE": expected}


@pytest.mark.xfail(strict=True, reason="QA-3 minor: shared parse_number flips (-5) to +5")
def test_parenthesized_negative_sign_is_not_flipped():
    # parse_number("(-5)") returns +5.0 (shared helper); a negative in parentheses must not become positive.
    r = run([row("당기순이익", "(-5)")])
    assert facts(r).get("NET_INCOME") in (None, -5)


def test_zero_is_a_fact_not_missing():
    r = run([row("매출액", "0")])
    assert facts(r) == {"REVENUE": 0}
    assert "MISSING_VALUE" not in r.report["reason_counts"]


def test_large_value_exact():
    r = run([row("자산총계", "512,345,678,901,234", sj="BS")])
    assert facts(r) == {"TOTAL_ASSETS": 512345678901234}


# ---- duplicate names / priority -------------------------------------------------------
def test_priority_and_fallback():
    assert facts(run([row("수익(매출액)", "2"), row("매출액", "1")])) == {"REVENUE": 1}
    assert facts(run([row("영업수익", "3"), row("매출액", "-")])) == {"REVENUE": 3}
    assert facts(run([row("영업수익", "3"), row("수익(매출액)", "2")])) == {"REVENUE": 2}


def test_same_name_same_value_across_is_cis_and_exact_repeat_is_one_fact():
    r = run([row("매출액", "5", sj="IS"), row("매출액", "5", sj="CIS"), row("매출액", "5", sj="IS")])
    assert facts(r) == {"REVENUE": 5} and len(r.facts) == 1


def test_same_name_different_value_is_ambiguous_and_no_fallback_to_lower_priority():
    r = run([row("매출액", "5", sj="IS"), row("매출액", "6", sj="CIS"), row("영업수익", "9")])
    assert r.facts == []
    assert r.manifest[0]["missing_accounts"]["REVENUE"] == "AMBIGUOUS"


def test_whitespace_normalised_but_partial_names_rejected():
    assert facts(run([row(" 매 출 액 ", "1")])) == {"REVENUE": 1}
    r = run([row("매출액(별도)", "1"), row("총매출액", "1"), row("당기순이익 (지배)", "1"), row("자산총계", "1", sj="IS")])
    assert r.facts == []
    names = {u["account_nm"] for u in r.report["unmapped_accounts"]}
    assert {"매출액(별도)", "총매출액", "당기순이익 (지배)"} <= names


def test_bs_account_in_is_and_is_account_in_bs_rejected():
    r = run([row("자산총계", "1", sj="IS"), row("매출액", "1", sj="BS"), row("자본총계", "1", sj="CIS")])
    assert r.facts == []


# ---- rcept_no ------------------------------------------------------------------------------
def test_multiple_receipts_use_latest_only_and_disclosure_date():
    r = run([row("매출액", "1", rcept="20260301000001"), row("영업이익", "2", rcept="20260301000001"),
             row("매출액", "10", rcept="20260415000009")])
    assert facts(r) == {"REVENUE": 10}
    assert {f.disclosed_at for f in r.facts} == {date(2026, 4, 15)}
    assert r.report["reason_counts"]["MULTI_RCEPT"] == 1
    assert r.manifest[0]["rcept_no"] == "20260415000009"


@pytest.mark.parametrize("rcept", ["", "   ", "abc", "2026", "20261301000001", "20260230000001", "2026-04-01"])
def test_unparsable_receipt_makes_no_fact(rcept):
    r = run([row("매출액", "1", rcept=rcept)])
    assert r.facts == [] and r.evidence == []
    assert r.report["reason_counts"].get("NO_VALID_RCEPT_NO", 0) + r.report["reason_counts"].get("NO_DATA", 0) >= 1


def test_malformed_length_receipt_does_not_win_over_valid_one():
    # 13-digit and 15-digit numbers are not DART receipt numbers (14 digits).
    r = run([row("매출액", "1", rcept=RCEPT), row("매출액", "2", rcept="2026040100001")])
    assert facts(r) == {"REVENUE": 1}


def test_malformed_length_receipt_alone_is_not_accepted():
    r = run([row("매출액", "1", rcept="2026040100000123")])
    assert r.facts == []


def test_garbage_receipt_does_not_discard_valid_filing():
    r = run([row("매출액", "1", rcept=RCEPT), row("매출액", "2", rcept="X")])
    assert facts(r) == {"REVENUE": 1}


# ---- silent wrong-assumption detection -------------------------------------------------
def test_renamed_company_key_must_not_silently_yield_empty_output():
    rows = [{k.replace("corp_code", "corp_cd"): v for k, v in row("매출액", "1").items()}]
    try:
        r = run(rows)
    except ValueError:
        return
    assert r.report["reason_counts"].get("UNKNOWN_CORP") == 1  # at least visible
    assert r.manifest[0]["status"] == "NO_DATA"


def test_all_rows_unknown_corp_stops():
    with pytest.raises(ValueError):
        run([{k.replace("corp_code", "corp_cd"): v for k, v in row("매출액", "1").items()}])


def test_unknown_fs_div_value_is_reported():
    r = run([row("매출액", "1", fs="연결")])
    assert r.facts == []
    assert r.report["reason_counts"], "rows with unknown fs_div vanish without any trace"


def test_bad_list_shapes_stop():
    for resp in ({"status": "000"}, {"status": "000", "list": {}}, {"status": "000", "list": ["x"]}):
        with pytest.raises(ValueError):
            financials.collect_key_accounts(Fake(resp), [A], 2025)


# ---- equation boundary -----------------------------------------------------------------
@pytest.mark.parametrize(("assets", "liab", "eq", "fails"), [
    (1000, 400, 599, False), (1000, 400, 601, False), (1000, 400, 598, True), (1000, 400, 602, True),
    (0, 0, 0, False), (0, 1, 0, True), (-1000, -400, -599, False), (-1000, -400, -598, True),
])
def test_equation_boundary(assets, liab, eq, fails):
    r = run([row("자산총계", str(assets), sj="BS"), row("부채총계", str(liab), sj="BS"),
             row("자본총계", str(eq), sj="BS")])
    assert len(r.facts) == 3
    assert bool(r.report["equation_failures"]) is fails


def test_equation_not_checked_when_account_missing():
    r = run([row("자산총계", "1000", sj="BS"), row("부채총계", "1", sj="BS")])
    assert r.report["equation_failures"] == []


# ---- determinism ------------------------------------------------------------------------------
def _bundle(result, tmp_path, name):
    financials._write_result(result, tmp_path / name, 2025)
    return {p.relative_to(tmp_path / name).as_posix(): p.read_bytes()
            for p in (tmp_path / name).rglob("*") if p.is_file()}


def test_row_and_corp_order_do_not_change_bytes(tmp_path):
    rows = [row(n, v, corp=c, sj=sj) for c in (A, B) for n, v, sj in
            (("매출액", "10", "IS"), ("자산총계", "50", "BS"), ("부채총계", "20", "BS"),
             ("자본총계", "30", "BS"), ("매출액", "10", "CIS"))]
    first = _bundle(run(rows, [A, B]), tmp_path, "one")
    shuffled = rows[:]
    random.Random(1).shuffle(shuffled)
    second = _bundle(run(shuffled, [B, A, B]), tmp_path, "two")
    for key in first:
        if key.endswith(".report.json"):
            a, b = json.loads(first[key]), json.loads(second[key])
            for volatile in ("started_at", "finished_at"):
                a.pop(volatile), b.pop(volatile)
            assert a == b
        else:
            assert first[key] == second[key], key
    third = _bundle(run(rows, [A, B]), tmp_path, "three")
    assert {k: v for k, v in first.items() if k.endswith(".jsonl")} == \
           {k: v for k, v in third.items() if k.endswith(".jsonl")}


def test_output_loadable_and_references_consistent(tmp_path):
    rows = [row("매출액", "10"), row("자산총계", "5", sj="BS"), row("매출액", "7", corp=B, fs="OFS")]
    r = run(rows, [A, B, C])
    financials._write_result(r, tmp_path, 2025)
    f = list(read_kind(tmp_path, "financials", FinancialFact))
    e = list(read_kind(tmp_path, "evidence", Evidence))
    assert len(f) == 3 and len({x.fact_id for x in f}) == 3
    assert {ref for x in f for ref in x.evidence_ids} == {x.evidence_id for x in e}
    assert all(x.disclosed_at and x.evidence_ids for x in f)
    raw = (tmp_path / "financials" / "key_accounts_2025.jsonl").read_text(encoding="utf-8")
    assert "frmtrm" not in raw
    manifest = [json.loads(line) for line in
                (tmp_path / "manifests" / "financials_2025.manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [m["corp_code"] for m in manifest] == [A, B, C]
    # only model JSONL in the loader directories
    assert [p.name for p in (tmp_path / "financials").iterdir()] == ["key_accounts_2025.jsonl"]
    assert [p.name for p in (tmp_path / "evidence").iterdir()] == ["key_accounts_2025.jsonl"]


# ---- CLI ---------------------------------------------------------------------------------------
@pytest.fixture
def env(tmp_path, monkeypatch):
    settings = Settings(_env_file=None, data_dir=tmp_path, dart_api_key="SECRETKEY123")
    monkeypatch.setattr(financials, "get_settings", lambda **kw: settings)
    master = tmp_path / "master.jsonl"
    master.write_text("\n".join(json.dumps({"entity_id": c, "stock_code": s})
                                for c, s in ((A, "999991"), (B, "999992"), (C, "999993"))), encoding="utf-8")
    args = ["--year", "2025", "--master", str(master), "--out-dir", str(tmp_path / "out"),
            "--batch-size", "1"]
    return tmp_path, args


def _client_factory(monkeypatch, handler, sleeps=None):
    def make(*a, **kw):
        return DartClient(*a, **kw, transport=httpx.MockTransport(handler), sleep=lambda _: None)
    monkeypatch.setattr(financials, "DartClient", make)


def _ok(request):
    corp = request.url.params["corp_code"]
    return httpx.Response(200, json={"status": "000", "list": [row("매출액", "1", corp=corp)]})


def test_max_calls_stops_then_resumes_from_cache(env, monkeypatch):
    tmp, args = env
    seen = []
    _client_factory(monkeypatch, lambda r: (seen.append(r.url.params["corp_code"]), _ok(r))[1])
    assert financials.main([*args, "--max-calls", "2"]) == 2
    assert seen == [A, B]
    assert not (tmp / "out").exists()
    assert financials.main([*args, "--max-calls", "1"]) == 0
    assert seen == [A, B, C]  # cached batches were not re-requested
    assert len(list(read_kind(tmp / "out", "financials", FinancialFact))) == 3
    assert json.loads((tmp / "cache" / "dart_usage.json").read_text())["count"] == 3


def test_max_calls_zero_makes_no_request(env, monkeypatch):
    tmp, args = env
    seen = []
    _client_factory(monkeypatch, lambda r: (seen.append(1), _ok(r))[1])
    assert financials.main([*args, "--max-calls", "0"]) == 2
    assert seen == [] and not (tmp / "out").exists()


def test_daily_cap_blocks_even_without_max_calls(env, monkeypatch):
    tmp, args = env
    seen = []
    _client_factory(monkeypatch, lambda r: (seen.append(1), _ok(r))[1])
    assert financials.main([*args, "--daily-cap", "1"]) == 2
    assert len(seen) == 1


def test_mid_batch_failure_keeps_existing_output_and_leaves_no_temp(env, monkeypatch):
    tmp, args = env
    old = financials.KeyAccountResult([], [], [], {"old": True})
    financials._write_result(old, tmp / "out", 2025)
    before = {p: p.read_bytes() for p in (tmp / "out").rglob("*") if p.is_file()}

    def handler(request):
        if request.url.params["corp_code"] == B:
            return httpx.Response(200, json={"status": "800", "message": "boom"})
        return _ok(request)

    _client_factory(monkeypatch, handler)
    assert financials.main(args) == 2
    assert {p: p.read_bytes() for p in (tmp / "out").rglob("*") if p.is_file()} == before
    assert not list((tmp / "out").rglob("*.tmp")) and len(before) == 4


def test_schema_error_in_late_batch_keeps_existing_output(env, monkeypatch):
    tmp, args = env
    financials._write_result(financials.KeyAccountResult([], [], [], {"old": True}), tmp / "out", 2025)
    before = {p: p.read_bytes() for p in (tmp / "out").rglob("*") if p.is_file()}

    def handler(request):
        if request.url.params["corp_code"] == C:
            bad = row("매출액", "1", corp=C)
            del bad["fs_div"]
            return httpx.Response(200, json={"status": "000", "list": [bad]})
        return _ok(request)

    _client_factory(monkeypatch, handler)
    assert financials.main(args) == 2
    assert {p: p.read_bytes() for p in (tmp / "out").rglob("*") if p.is_file()} == before


def test_staging_failure_keeps_existing_output(env, monkeypatch):
    tmp, args = env
    out = tmp / "out"
    financials._write_result(financials.KeyAccountResult([], [], [], {"old": True}), out, 2025)
    before = {p: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    real = financials.NamedTemporaryFile
    count = {"n": 0}

    def flaky(*a, **kw):
        count["n"] += 1
        if count["n"] == 4:
            raise OSError("disk full")
        return real(*a, **kw)

    monkeypatch.setattr(financials, "NamedTemporaryFile", flaky)
    _client_factory(monkeypatch, _ok)
    assert financials.main(args) == 2
    assert {p: p.read_bytes() for p in out.rglob("*") if p.is_file()} == before
    assert not list(out.rglob("tmp*"))


def test_key_not_in_stdout_stderr_cache_or_outputs(env, monkeypatch, capsys):
    tmp, args = env
    _client_factory(monkeypatch, _ok)
    assert financials.main(args) == 0
    # error path: transport failure and API failure messages
    for handler in (lambda r: (_ for _ in ()).throw(httpx.ConnectError("x " + str(r.url))),
                    lambda r: httpx.Response(200, json={"status": "800", "message": str(r.url)})):
        _client_factory(monkeypatch, handler)
        (tmp / "raw").rename(tmp / "raw_old") if (tmp / "raw").exists() else None
        assert financials.main(args) == 2
        (tmp / "raw_old").rename(tmp / "raw") if (tmp / "raw_old").exists() else None
        # restore cache dir for next loop is irrelevant: only secrecy matters
    cap = capsys.readouterr()
    assert "SECRETKEY123" not in cap.out + cap.err
    for p in tmp.rglob("*"):
        if p.is_file():
            assert b"SECRETKEY123" not in p.read_bytes(), p


def test_dry_run_real_settings_no_key_no_network_no_writes(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("DART_API_KEY", raising=False)
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("KGRAPH_ENV_FILE", "")
    from kgraph.common.config import get_settings
    get_settings.cache_clear()
    master = tmp_path / "m.jsonl"
    master.write_text("\n".join(json.dumps({"entity_id": f"9900000{i}", "stock_code": f"99999{i}"})
                                for i in range(1, 6)), encoding="utf-8")

    def boom(*a, **k):
        pytest.fail("network client created")

    monkeypatch.setattr(financials, "DartClient", boom)
    monkeypatch.setattr(httpx.Client, "send", boom)
    before = sorted(tmp_path.rglob("*"))
    assert financials.main(["--year", "2023", "--master", str(master), "--batch-size", "2", "--dry-run"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out == {"targets": 5, "batches": 3, "cache_hits_expected": 0, "calls_expected": 3, "usage_today": 0}
    assert sorted(tmp_path.rglob("*")) == before
    get_settings.cache_clear()


def test_dry_run_and_from_cache_are_exclusive(env):
    _, args = env
    with pytest.raises(SystemExit) as exc:
        financials.main([*args, "--dry-run", "--from-cache"])
    assert exc.value.code == 2


@pytest.mark.parametrize("bad", [["--year", "2020"], ["--year", "2026"], ["--batch-size", "0"],
                                 ["--max-calls", "-1"], ["--daily-cap", "-1"]])
def test_invalid_arguments_rejected(env, bad):
    _, args = env
    with pytest.raises(SystemExit) as exc:
        financials.main([*[a for a in args if a not in ("2025",)][:0], "--year", "2025", *bad])
    assert exc.value.code == 2


def test_from_cache_miss_fails_cleanly_without_output(env):
    tmp, args = env
    assert financials.main([*args, "--from-cache"]) == 2
    assert not (tmp / "out").exists()


def test_from_cache_equals_live_run_bytes(env, monkeypatch):
    tmp, args = env
    _client_factory(monkeypatch, _ok)
    assert financials.main(args) == 0
    live = {p.name: p.read_bytes() for p in (tmp / "out").rglob("*.jsonl")}
    import shutil
    shutil.rmtree(tmp / "out")
    assert financials.main([*args, "--from-cache"]) == 0
    assert live == {p.name: p.read_bytes() for p in (tmp / "out").rglob("*.jsonl")}


def test_corp_option_restricts_targets(env, monkeypatch):
    tmp, args = env
    seen = []
    _client_factory(monkeypatch, lambda r: (seen.append(r.url.params["corp_code"]), _ok(r))[1])
    assert financials.main([*args, "--corp", B]) == 0
    assert seen == [B]


def test_missing_account_map_key_is_clean_error(tmp_path):
    p = tmp_path / "m.yaml"
    p.write_text("REVENUE: [매출액]\n", encoding="utf-8")
    with pytest.raises((KeyError, ValueError)):
        financials.AccountMap.load(p)


def test_api_error_class_is_stop(env, monkeypatch):
    # sanity: DartError from client maps to exit 2 and not to a traceback
    tmp, args = env
    monkeypatch.setattr(financials, "collect_key_accounts",
                        lambda *a, **k: (_ for _ in ()).throw(DartApiError("x")))
    _client_factory(monkeypatch, _ok)
    assert financials.main(args) == 2


# ---- re-verification (round 2) ---------------------------------------------------------
@pytest.mark.parametrize("rcept", ["20261399000001", "20260431000001", "00000000000000", "2026040100000a"])
def test_14_digit_non_date_receipt_is_invalid_and_loses(rcept):
    r = run([row("매출액", "1", rcept=RCEPT), row("영업이익", "9", rcept=rcept)])
    assert facts(r) == {"REVENUE": 1}
    assert r.report["reason_counts"]["INVALID_RCEPT_NO"] == 1
    r = run([row("매출액", "1", rcept=rcept)])
    assert r.facts == [] and r.report["reason_counts"]["NO_VALID_RCEPT_NO"] == 1
    assert r.manifest[0]["status"] == "NO_FACT"


def test_empty_company_values_with_keys_present_are_unknown_corp_and_stop_when_all():
    both_empty = row("매출액", "1", corp="")
    both_empty["stock_code"] = ""
    with pytest.raises(ValueError, match="UNKNOWN_CORP"):
        run([both_empty])
    r = run([both_empty, row("매출액", "2")])  # partial: counted only
    assert facts(r) == {"REVENUE": 2} and r.report["reason_counts"]["UNKNOWN_CORP"] == 1


def test_stock_code_only_rows_do_not_trigger_missing_company_error():
    r = run([dict({k: v for k, v in row("매출액", "4").items() if k != "corp_code"}, stock_code="999991")],
            stock_to_corp={"999991": A})
    assert facts(r) == {"REVENUE": 4}


def test_row_without_both_company_keys_stops_even_if_others_fine():
    bad = {k: v for k, v in row("매출액", "1").items() if k != "corp_code"}
    with pytest.raises(ValueError, match="company"):
        run([row("매출액", "2"), bad])


def test_unknown_corp_check_is_per_batch_and_empty_batches_are_fine():
    ok = {"status": "000", "list": [row("매출액", "1", corp=B)]}
    empty0 = {"status": "000", "list": []}
    r = financials.collect_key_accounts(Fake(empty0, ok), [A, B], 2025, batch_size=1)
    assert r.report["status_counts"] == {"NO_DATA": 1, "PARTIAL": 1}
    ok_a = {"status": "000", "list": [row("매출액", "1", corp=A)]}
    bad_second = {"status": "000", "list": [row("매출액", "1", corp="99009999")]}
    with pytest.raises(ValueError):
        financials.collect_key_accounts(Fake(ok_a, bad_second), [A, B], 2025, batch_size=1)


def test_unknown_fs_div_counted_valid_rows_kept_and_not_in_scope_choice():
    r = run([row("매출액", "1", fs="연결"), row("매출액", "2", fs="CFS"), row("매출액", "3", fs="")])
    assert facts(r) == {"REVENUE": 2}
    assert r.report["reason_counts"]["UNKNOWN_FS_DIV"] == 2


def test_cli_company_identity_abort_preserves_existing_four_files(env, monkeypatch):
    tmp, args = env
    out = tmp / "out"
    financials._write_result(financials.KeyAccountResult([], [], [], {"old": True}), out, 2025)
    before = {p: p.read_bytes() for p in out.rglob("*") if p.is_file()}

    def handler(request):
        if request.url.params["corp_code"] == B:
            return httpx.Response(200, json={"status": "000", "list": [row("매출액", "1", corp="99009999")]})
        return _ok(request)

    _client_factory(monkeypatch, handler)
    assert financials.main(args) == 2
    assert len(before) == 4
    assert {p: p.read_bytes() for p in out.rglob("*") if p.is_file()} == before


# ---- revision 1: HTTP 302 handling and cache-based split (R21-R25) ---------------------------
import logging  # noqa: E402

from kgraph.ingest.dart.errors import DartApiError as _ApiErr, DartError, DartRedirectError  # noqa: E402

KEY = "SYNTHKEY9f8e7d"
CORPS8 = [f"9900{i:04d}" for i in range(1, 9)]


def _settings(tmp):
    return Settings(_env_file=None, data_dir=tmp, dart_api_key=KEY)


def _mk_client(tmp, handler, *, limit=1000):
    return DartClient(_settings(tmp), tmp / "raw" / "dart", daily_limit=limit,
                      usage_path=tmp / "cache" / "dart_usage.json",
                      transport=httpx.MockTransport(handler), sleep=lambda _: None)


def _usage(tmp):
    p = tmp / "cache" / "dart_usage.json"
    return json.loads(p.read_text())["count"] if p.exists() else 0


def _serve(log, *, max_size=None, always=None, status=302, location=None):
    """302 for lists longer than max_size (or in `always`), else rows for each requested corp."""
    def handler(request):
        corps = request.url.params["corp_code"].split(",")
        log.append(corps)
        if (max_size is not None and len(corps) > max_size) or (always and tuple(corps) in always):
            headers = {"Location": location} if location else {}
            return httpx.Response(status, headers=headers)
        return httpx.Response(200, json={"status": "000", "list": [
            row("매출액", str(100 + int(c[-2:])), corp=c) for c in corps]})
    return handler


def test_redirect_error_no_retry_no_cache_no_key_leak(tmp_path, caplog):
    caplog.set_level(logging.DEBUG)
    for loc in (f"https://opendart.fss.or.kr/error1.html?crtfc_key={KEY}&x=1", f"/error1.html?k={KEY}", None,
                f"https://u:{KEY}@opendart.fss.or.kr/err/{KEY}"):
        log = []
        with _mk_client(tmp_path, _serve(log, max_size=0, location=loc)) as c:
            with pytest.raises(DartRedirectError) as exc:
                c.get_json("fnlttMultiAcnt", {"corp_code": A, "bsns_year": 2025, "reprt_code": "11011"})
            assert isinstance(exc.value, _ApiErr)
            assert c.last_call.attempts == 1 and c.last_call.error_kind == "API"
        assert len(log) == 1
        text = str(exc.value) + repr(exc.value) + caplog.text
        assert KEY not in text and "x=1" not in text and "crtfc_key" not in str(exc.value)
    assert not list((tmp_path / "raw").rglob("*.json")) if (tmp_path / "raw").exists() else True
    assert _usage(tmp_path) == 4


@pytest.mark.parametrize("status", [301, 303, 307, 308])
def test_other_3xx_also_not_followed_or_cached(tmp_path, status):
    log = []
    with _mk_client(tmp_path, _serve(log, max_size=0, status=status, location="https://x.example/a")) as c:
        with pytest.raises(DartRedirectError) as exc:
            c.get_json("fnlttMultiAcnt", {"corp_code": A})
    assert exc.value.http_status == status and len(log) == 1


def test_non_redirect_http_errors_unchanged(tmp_path):
    for status, n in ((404, 1), (400, 1), (503, 4)):
        log = []
        with _mk_client(tmp_path, _serve(log, max_size=0, status=status)) as c:
            with pytest.raises(_ApiErr) as exc:
                c.get_json("fnlttMultiAcnt", {"corp_code": f"{A}{status}"})
        assert not isinstance(exc.value, DartRedirectError) and len(log) == n


def collect_real(tmp, handler, corps=CORPS8, **kw):
    with _mk_client(tmp, handler, **kw.pop("client", {})) as c:
        return financials.collect_key_accounts(c, corps, 2025, batch_size=8, **kw)


def _jsonl(result, tmp, name):
    b = _bundle(result, tmp, name)
    return {k: v for k, v in b.items() if k.endswith(".jsonl")}


def test_split_only_on_redirect_and_output_equals_bulk(tmp_path):
    bulk_log, split_log = [], []
    bulk = collect_real(tmp_path / "a", _serve(bulk_log))
    split = collect_real(tmp_path / "b", _serve(split_log, max_size=4))
    assert bulk_log == [CORPS8]
    assert split_log[0] == CORPS8 and split_log[1:3] == [CORPS8[:4], CORPS8[4:]]  # halves, front first
    assert len(split.facts) == 8
    assert _jsonl(bulk, tmp_path, "x") == _jsonl(split, tmp_path, "y")
    assert split.report["split_batches"] >= 1 and split.report["additional_calls"] >= 1
    assert split.report["calls"] == len(split_log) == _usage(tmp_path / "b")


def test_odd_split_front_is_smaller():
    assert financials._split_batch({"corp_code": "a,b,c", "bsns_year": 2025, "reprt_code": "11011"})[0]["corp_code"] == "a"
    assert financials._split_batch({"corp_code": "a", "bsns_year": 2025, "reprt_code": "11011"}) is None


@pytest.mark.parametrize("kind", ["400", "503", "json", "schema", "api800"])
def test_no_split_on_non_redirect_failures(tmp_path, kind):
    log = []

    def handler(request):
        log.append(request.url.params["corp_code"])
        if kind in ("400", "503"):
            return httpx.Response(int(kind))
        if kind == "json":
            return httpx.Response(200, content=b"<html>")
        if kind == "api800":
            return httpx.Response(200, json={"status": "800", "message": "x"})
        bad = row("매출액", "1")
        del bad["fs_div"]
        return httpx.Response(200, json={"status": "000", "list": [bad]})

    with pytest.raises((_ApiErr, ValueError)):
        collect_real(tmp_path, handler)
    assert set(log) == {",".join(CORPS8)}


def test_single_corp_302_aborts_and_cli_preserves_outputs(tmp_path, monkeypatch):
    settings = _settings(tmp_path)
    monkeypatch.setattr(financials, "get_settings", lambda **kw: settings)
    master = tmp_path / "m.jsonl"
    master.write_text("\n".join(json.dumps({"entity_id": c, "stock_code": f"9{c}"}) for c in CORPS8[:4]),
                      encoding="utf-8")
    out = tmp_path / "out"
    financials._write_result(financials.KeyAccountResult([], [], [], {"old": 1}), out, 2025)
    before = {p: p.read_bytes() for p in out.rglob("*") if p.is_file()}
    log = []
    handler = _serve(log, always={(CORPS8[2],)}, max_size=1)
    monkeypatch.setattr(financials, "DartClient", lambda *a, **k: DartClient(
        *a, **k, transport=httpx.MockTransport(handler), sleep=lambda _: None))
    args = ["--year", "2025", "--master", str(master), "--out-dir", str(out), "--batch-size", "4"]
    assert financials.main(args) == 2
    assert {p: p.read_bytes() for p in out.rglob("*") if p.is_file()} == before
    assert [CORPS8[2]] in log


def test_third_original_batch_302_stops_without_splitting(tmp_path):
    corps = [f"9900{i:04d}" for i in range(1, 7)]
    log = []
    with _mk_client(tmp_path, _serve(log, max_size=1)) as c:
        with pytest.raises(DartRedirectError, match="3 original"):
            financials.collect_key_accounts(c, corps, 2025, batch_size=2)
    # batches 1,2 split into singles (1 + 2 calls each); the third is requested once and not split
    assert log[-1] == corps[4:6] and log.count(corps[4:6]) == 1
    assert [corps[4]] not in log
    assert _usage(tmp_path) == len(log)


def test_cached_split_does_not_count_toward_limit_and_original_not_rerequested(tmp_path):
    corps = [f"9900{i:04d}" for i in range(1, 9)]
    # seed: halves of 3 batches cached by a first (successful) split run
    log1 = []
    with _mk_client(tmp_path, _serve(log1, max_size=1)) as c:
        with pytest.raises(DartRedirectError):
            financials.collect_key_accounts(c, corps, 2025, batch_size=2)
    cached_before = len(list((tmp_path / "raw").rglob("*.json")))
    log2 = []
    # second run: batches 1,2 already split in cache -> original never re-requested; batch 3 pieces cached? no
    with _mk_client(tmp_path, _serve(log2, max_size=1)) as c:  # batches 1,2 cached; only 3,4 are new 302s
        r = financials.collect_key_accounts(c, corps, 2025, batch_size=2)
    assert len(r.facts) == 8
    assert corps[0:2] and ",".join(corps[0:2]) not in {",".join(x) for x in log2}
    assert ",".join(corps[2:4]) not in {",".join(x) for x in log2}
    assert len(list((tmp_path / "raw").rglob("*.json"))) >= cached_before


def test_partial_cache_piece_prevents_original_request_and_fetches_missing(tmp_path):
    log = []
    with _mk_client(tmp_path, _serve([])) as c:  # cache only the left half
        c.get_json("fnlttMultiAcnt", {"corp_code": ",".join(CORPS8[:4]), "bsns_year": 2025, "reprt_code": "11011"})
    with _mk_client(tmp_path, _serve(log, max_size=4)) as c:
        r = financials.collect_key_accounts(c, CORPS8, 2025, batch_size=8)
    assert log == [CORPS8[4:]]
    assert len(r.facts) == 8
    # deeper cached descendant (a quarter) also counts
    tmp2 = tmp_path / "t2"
    with _mk_client(tmp2, _serve([])) as c:
        c.get_json("fnlttMultiAcnt", {"corp_code": ",".join(CORPS8[:2]), "bsns_year": 2025, "reprt_code": "11011"})
    log = []
    with _mk_client(tmp2, _serve(log, max_size=4)) as c:
        financials.collect_key_accounts(c, CORPS8, 2025, batch_size=8)
    assert ",".join(CORPS8) not in {",".join(x) for x in log}
    assert CORPS8[:2] not in log


def test_cap_hit_mid_split_then_resume_exact_usage_and_same_bytes(tmp_path):
    log = []
    with pytest.raises(DartError):  # 1 (302) + 1 (left) then cap
        collect_real(tmp_path, _serve(log, max_size=4), client={"limit": 2})
    assert len(log) == 2 and _usage(tmp_path) == 2
    with pytest.raises(DartError):
        collect_real(tmp_path, _serve(log, max_size=4), client={"limit": 2})  # cap is absolute today
    assert _usage(tmp_path) == 2 and len(log) == 2
    log2 = []
    r = collect_real(tmp_path, _serve(log2, max_size=4), client={"limit": 10})
    assert log2 == [CORPS8[4:]] and _usage(tmp_path) == 3
    ref = collect_real(tmp_path / "ref", _serve([]))
    assert _jsonl(r, tmp_path, "r1") == _jsonl(ref, tmp_path, "r2")


def test_from_cache_and_dry_run_with_split_cache(tmp_path, monkeypatch, capsys):
    settings = _settings(tmp_path)
    monkeypatch.setattr(financials, "get_settings", lambda **kw: settings)
    master = tmp_path / "m.jsonl"
    master.write_text("\n".join(json.dumps({"entity_id": c, "stock_code": f"9{c}"}) for c in CORPS8), encoding="utf-8")
    base = ["--year", "2025", "--master", str(master), "--batch-size", "8"]
    # one cached half only
    with _mk_client(tmp_path, _serve([])) as c:
        c.get_json("fnlttMultiAcnt", {"corp_code": ",".join(CORPS8[:4]), "bsns_year": 2025, "reprt_code": "11011"})
    usage_before = (tmp_path / "cache" / "dart_usage.json").read_bytes()
    assert financials.main([*base, "--dry-run"]) == 0
    assert json.loads(capsys.readouterr().out) == {"targets": 8, "batches": 1, "cache_hits_expected": 1,
                                                    "calls_expected": 1, "usage_today": 1}
    assert financials.main([*base, "--from-cache", "--out-dir", str(tmp_path / "o")]) == 2  # missing half
    assert not (tmp_path / "o").exists()
    with _mk_client(tmp_path, _serve([])) as c:
        c.get_json("fnlttMultiAcnt", {"corp_code": ",".join(CORPS8[4:]), "bsns_year": 2025, "reprt_code": "11011"})
    assert financials.main([*base, "--from-cache", "--out-dir", str(tmp_path / "o")]) == 0
    ref = collect_real(tmp_path / "ref", _serve([]))
    got = {p.relative_to(tmp_path / "o").as_posix(): p.read_bytes() for p in (tmp_path / "o").rglob("*.jsonl")}
    assert got == _jsonl(ref, tmp_path, "z")
    assert usage_before  # dry-run/from-cache never touched usage file beyond our own seeding calls
    assert _usage(tmp_path) == 2
