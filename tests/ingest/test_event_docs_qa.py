"""T-115 QA 보강: 상한(R8)·멈춤(R9)·선택 경계. 네트워크는 MockTransport만, 가짜 키."""
from __future__ import annotations

import json
from datetime import date

import httpx
import pytest

from kgraph.common import config
from kgraph.ingest.dart import client as client_mod
from kgraph.ingest.dart import event_docs as ed
from kgraph.ingest.dart.filings import FilingMeta

from .test_event_docs import (LISTS, WINIA, Net, item, jl, make_data, many, run_once, settings)


def _fail014() -> httpx.Response:
    return httpx.Response(200, json={"status": "014", "message": "no file"})


def _write_prior_summary(paths: ed.Paths, calls: int) -> None:
    paths.summary.write_text(json.dumps({"runs": [{"calls": calls}]}), encoding="utf-8")


# ---- R8: 상한 -------------------------------------------------------------
@pytest.mark.parametrize("prior", [470, 471, 5000])
def test_r8_budget_used_up_makes_no_network_call(tmp_path, prior):
    paths = make_data(tmp_path)
    _write_prior_summary(paths, prior)
    net = Net()
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and net.requests == [] and run.cc.calls == 0


def test_r8_prior_is_max_of_log_and_summary(tmp_path):
    paths = make_data(tmp_path)
    paths.work_dir.mkdir(parents=True)
    (paths.work_dir / "run_x.log").write_text(json.dumps({"attempts": 7}) + "\n", encoding="utf-8")
    _write_prior_summary(paths, 3)
    assert ed.prior_calls(paths) == 7
    _write_prior_summary(paths, 11)
    assert ed.prior_calls(paths) == 11


def test_r8_exact_budget_completes_one_less_stops_before_docs(tmp_path, monkeypatch):
    # 위니아 목록 1 + 원문 4 = 5
    monkeypatch.setattr(ed, "BUDGET", 5)
    paths = make_data(tmp_path / "eq")
    net = Net()
    run, code = run_once(tmp_path / "eq", paths, net)
    assert code == 0 and run.cc.calls == 5 == len(net.requests)
    monkeypatch.setattr(ed, "BUDGET", 4)
    paths = make_data(tmp_path / "lt")
    net = Net()
    run, code = run_once(tmp_path / "lt", paths, net)
    assert code == 2 and net.docs() == [] and len(net.requests) == 1


@pytest.mark.parametrize("budget", [6, 7, 9])
def test_r8_retries_count_against_budget(tmp_path, monkeypatch, budget):
    monkeypatch.setattr(ed, "BUDGET", budget)
    paths = make_data(tmp_path)
    net = Net(doc=lambda q: httpx.Response(500))
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and len(net.requests) <= budget
    assert run.cc.calls == len(net.requests) == ed.read_usage(paths.usage_path)
    again = Net(doc=lambda q: httpx.Response(500))
    run_once(tmp_path, paths, again, "b")
    assert len(net.requests) + len(again.requests) <= budget


def test_r8_budget_check_after_call_when_client_has_no_daily_limit(tmp_path, monkeypatch):
    """클라이언트 상한이 없어도(날짜가 바뀐 경우의 2차 방어선) 누계 초과 시 멈춘다."""
    monkeypatch.setattr(ed, "BUDGET", 7)
    paths = make_data(tmp_path)

    class Greedy:
        cache_dir = paths.cache_dir
        n = 0

        def usage_today(self):
            return self.n

        def get_json(self, endpoint, params, use_cache=True):
            self.n += 1
            return {"status": "013", "list": []}

        def get_binary(self, endpoint, params, use_cache=True):
            self.n += 3
            return Net().zip

    fake = Greedy()
    run = ed.EventDocsRun(paths, fake, stamp="a")
    assert run.run() == 2 and run.stopped.startswith("budget_exceeded")
    assert fake.n == 10  # 1 + 3 + 3 + 3 에서 멈춘다(남은 원문 0건 호출)


@pytest.mark.parametrize("cap_arg,expected", [(None, 465), ("99999", 465), ("7", 7)])
def test_r8_main_passes_capped_daily_limit(tmp_path, monkeypatch, cap_arg, expected):
    paths = make_data(tmp_path)
    _write_prior_summary(paths, 5)
    picked = ["20230320000001", "20230321000001", "20240821000001"]
    monkeypatch.setattr(config, "get_settings", lambda: settings(tmp_path))
    monkeypatch.setattr(ed, "EXPECTED_SELECTED", 3)
    monkeypatch.setattr(ed, "EXPECTED_SHA16", ed.sha16(picked))
    real, seen, net = client_mod.DartClient, [], Net()

    def factory(s, cache_dir, **kw):
        seen.append(kw["daily_limit"])
        return real(s, cache_dir, min_interval_s=0, transport=httpx.MockTransport(net),
                    sleep=lambda _: None, **kw)

    monkeypatch.setattr(client_mod, "DartClient", factory)
    code = ed.main([] if cap_arg is None else ["--daily-cap", cap_arg])
    assert seen == [expected] and code == 0


@pytest.mark.parametrize("bad", ["0", "-1"])
def test_r8_main_rejects_non_positive_cap(bad):
    with pytest.raises(SystemExit):
        ed.main(["--daily-cap", bad])


# ---- R9: 멈춤 --------------------------------------------------------------
@pytest.mark.parametrize("status", ["020", "010", "011", "012"])
def test_r9_limit_or_auth_on_winia_list_stops(tmp_path, status):
    paths = make_data(tmp_path)
    reqs = []

    def handler(req):
        reqs.append(req)
        return httpx.Response(200, json={"status": status, "message": "x"})

    run, code = run_once(tmp_path, paths, handler)
    assert code == 2 and len(reqs) == 1
    w = [r["status"] for r in jl(paths.selection) if r["corp_code"] == WINIA]
    assert w == ["FAILED"] * 3 and paths.summary.exists()


@pytest.mark.parametrize("pattern,code_exp,stopped,calls", [
    ("FFSFFSS", 0, None, 7),                        # 성공이 연속 카운터를 되돌린다(누적 4)
    ("FFSFFSFSS", 2, "total_failures=5", 7),        # 누적 5건째에서 멈춘다
    ("SSFFFSS", 2, "consecutive_failures=3", 5),
])
def test_r9_counters(tmp_path, pattern, code_exp, stopped, calls):
    paths = make_data(tmp_path, many(len(pattern)))
    seq = iter(pattern)
    net = Net(winia=[], doc=lambda q: _fail014() if next(seq) == "F" else None)
    run, code = run_once(tmp_path, paths, net)
    assert (code, run.stopped, len(net.docs())) == (code_exp, stopped, calls)
    assert [r["status"] for r in jl(paths.manifest)].count("FAILED") == pattern[:calls].count("F")


def test_r9_network_failures_count_toward_consecutive(tmp_path):
    paths = make_data(tmp_path, many(6))

    def doc(q):
        raise httpx.ConnectError("down")

    net = Net(winia=[], doc=doc)
    run, code = run_once(tmp_path, paths, net)
    assert code == 2 and run.stopped == "consecutive_failures=3"
    assert len(set(net.docs())) == 3 and len(net.docs()) == 12  # 원문 3건 x 시도 4회
    failed = [r for r in jl(paths.manifest) if r["status"] == "FAILED"]
    assert [r["error_kind"] for r in failed] == ["NETWORK"] * 3 and [r["attempts"] for r in failed] == [4] * 3


# ---- 선택 경계·빈 입력 ------------------------------------------------------
def _f(rno, d, name="사업보고서 (2022.12)"):
    return FilingMeta(rcept_no=rno, corp_code="x", corp_name="x", report_nm=name, rcept_dt=d)


def test_select_edges():
    cut = date(2023, 10, 3)
    assert ed.select_as_of([], 2022, cut) == (None, None)
    other = [_f("1", cut, "사업보고서 (2021.12)"), _f("2", cut, "반기보고서 (2022.12)"),
             _f("3", cut, "[기재정정][첨부정정]사업보고서 (2022.12)")]
    assert ed.select_as_of(other, 2022, cut)[0] is None
    same_day = [_f("20230320000002", date(2023, 3, 20)), _f("20230320000001", date(2023, 3, 20))]
    assert ed.select_as_of(same_day, 2022, cut)[0].rcept_no == "20230320000002"
    assert ed.select_as_of([_f("9", cut, "[첨부추가]사업보고서 (2022.12)")], 2022, cut)[0].rcept_no == "9"


def test_empty_list_company_is_not_found(tmp_path):
    lists = dict(LISTS)
    lists["00999999"] = []
    paths = make_data(tmp_path, lists)
    run, code = run_once(tmp_path, paths, Net())
    assert code == 0
    assert [r["status"] for r in jl(paths.selection) if r["corp_code"] == "00999999"] == ["NOT_FOUND"] * 3


def test_rerun_keeps_winia_list_from_cache_value(tmp_path):
    paths = make_data(tmp_path)
    run_once(tmp_path, paths, Net(), "a")
    before = paths.manifest.read_bytes()
    run_once(tmp_path, paths, Net(), "b")
    assert paths.manifest.read_bytes() == before
