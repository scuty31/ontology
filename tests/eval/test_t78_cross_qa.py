"""T-78 Claude cross QA: independent hand-computed expectations (2026-12-14). Offline only."""
import json
import random
from dataclasses import replace
from pathlib import Path

import pytest

from eval.extraction import run
from eval.extraction.metrics import Endpoint, GoldNormalized, ScoredRelation, evaluate, norm_name
from kgraph.common.models import Evidence
from kgraph.extract.sections import rebuild_section_chunks, select_chunks
from kgraph.ingest.dart.document import ParsedDoc

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/extraction_eval/parsed.json"
RCPT = "20260331000001"


def rel(ident, kind="GUARANTEES", src="S", dst="D", props=None, receipt=RCPT, gold_id=None, in_chunk=True):
    return ScoredRelation(ident, receipt, kind, Endpoint(src, src), Endpoint(dst, dst),
                          props if props is not None else {}, "ev", gold_id, in_chunk)


def docs(n=1, stratum="construction"):
    d = {RCPT: stratum}
    for i in range(n - 1):
        d[f"2026033100{i + 2:04d}"] = stratum
    return d


# ---------------------------------------------------------------- matching
def test_duplicate_gold_one_pred_denominators():
    g = [rel("a", gold_id="G1"), rel("a", gold_id="G2")]
    r = evaluate(GoldNormalized(g, []), [rel("p")], docs=docs())
    s = r.by_type["GUARANTEES"]
    assert (s["tp"], s["fp"], s["fn"]) == (1, 0, 1)
    assert (s["precision"], s["recall"]) == (1.0, 0.5)
    assert s["f1"] == pytest.approx(2 / 3)


def test_two_preds_one_gold():
    r = evaluate(GoldNormalized([rel("a", gold_id="G1")], []), [rel("p1"), rel("p2")], docs=docs())
    s = r.by_type["GUARANTEES"]
    assert (s["tp"], s["fp"], s["fn"], s["precision"], s["recall"]) == (1, 1, 0, 0.5, 1.0)


def test_tie_picks_lexicographically_smallest_prediction_id():
    r = evaluate(GoldNormalized([rel("a", gold_id="G1")], []), [rel("p2"), rel("p1")], docs=docs())
    assert [x.relation_id for x in r.false_positives] == ["p2"]


def test_kind_and_receipt_mismatch_do_not_match():
    g = GoldNormalized([rel("a", gold_id="G1")], [])
    r = evaluate(g, [rel("p", kind="CREDIT_ENHANCEMENT")], docs=docs())
    assert r.by_type["GUARANTEES"]["tp"] == 0 and r.by_type["GUARANTEES"]["fn"] == 1
    assert r.by_type["CREDIT_ENHANCEMENT"]["fp"] == 1
    other = "20260331000002"
    r = evaluate(g, [rel("p", receipt=other)], docs=docs(2))
    assert r.by_type["GUARANTEES"]["tp"] == 0 and r.by_type["GUARANTEES"]["fp"] == 1
    # receipt outside the gold docs is excluded, not an FP
    r = evaluate(g, [rel("p", receipt="29990101000001")], docs=docs())
    assert r.outside_gold == 1 and r.by_type["GUARANTEES"]["fp"] == 0 and r.prediction_count == 1


@pytest.mark.parametrize(("gold_props", "pred_props", "tp"), [
    ({}, {"amount_orig": 5, "currency": "USD"}, 1),                       # gold no amount -> ignore
    ({"amount_orig": 100, "currency": "KRW"}, {}, 0),                     # pred missing amount
    ({"amount_orig": 100, "currency": "KRW"}, {"amount_orig": 100}, 0),   # pred currency missing
    ({"amount_orig": 100, "currency": "KRW"}, {"amount_orig": 100, "currency": "krw"}, 0),
    ({"amount_orig": 0, "currency": "KRW"}, {"amount_orig": 0, "currency": "KRW"}, 1),
    ({"amount_orig": 0, "currency": "KRW"}, {"amount_orig": 0.001, "currency": "KRW"}, 0),
    ({"amount_orig": 3, "currency": "KRW"}, {"amount_orig": 3.03, "currency": "KRW"}, 1),   # exactly +1%
    ({"amount_orig": 3, "currency": "KRW"}, {"amount_orig": 3.0301, "currency": "KRW"}, 0),
    ({"amount_orig": 3, "currency": "KRW"}, {"amount_orig": 2.97, "currency": "KRW"}, 1),   # exactly -1%
    ({"amount_orig": 3, "currency": "KRW"}, {"amount_orig": 2.9699, "currency": "KRW"}, 0),
    ({"amount_orig": 1e15, "currency": "KRW"}, {"amount_orig": 1.01e15, "currency": "KRW"}, 1),
    ({"amount_orig": 1e15, "currency": "KRW"}, {"amount_orig": 1.0100001e15, "currency": "KRW"}, 0),
    ({"amount_orig": 123456789012, "currency": "KRW"}, {"amount_orig": 123456789012, "currency": "KRW"}, 1),
    ({"amount_orig": -100, "currency": "KRW"}, {"amount_orig": -101, "currency": "KRW"}, 1),
])
def test_amount_rules(gold_props, pred_props, tp):
    r = evaluate(GoldNormalized([rel("a", props=gold_props, gold_id="G")], []),
                 [rel("p", props=pred_props)], docs=docs())
    assert r.by_type["GUARANTEES"]["tp"] == tp


def test_greedy_prefers_closest_amount_per_gold():
    k = {"currency": "KRW"}
    gold = [rel("a1", props={"amount_orig": 100, **k}, gold_id="G1"),
            rel("a2", props={"amount_orig": 100.4, **k}, gold_id="G2")]
    preds = [rel("p1", props={"amount_orig": 100.4, **k}), rel("p2", props={"amount_orig": 100, **k})]
    r = evaluate(GoldNormalized(gold, []), preds, docs=docs())
    assert (r.by_type["GUARANTEES"]["tp"], r.by_type["GUARANTEES"]["fp"], r.by_type["GUARANTEES"]["fn"]) == (2, 0, 0)


def test_input_order_does_not_change_result():
    k = {"currency": "KRW"}
    gold = [rel(f"a{i}", dst=f"D{i % 2}", props={"amount_orig": 100 + i, **k}, gold_id=f"G{i}") for i in range(6)]
    preds = [rel(f"p{i}", dst=f"D{i % 2}", props={"amount_orig": 100 + (i * 7 % 5), **k}) for i in range(8)]
    base = evaluate(GoldNormalized(gold, []), preds, docs=docs())
    for seed in range(5):
        g, p = gold[:], preds[:]
        random.Random(seed).shuffle(g)
        random.Random(seed + 9).shuffle(p)
        other = evaluate(GoldNormalized(g, []), p, docs=docs())
        assert other.by_type == base.by_type
        assert sorted(x.relation_id for x in other.false_positives) == sorted(x.relation_id for x in base.false_positives)


@pytest.mark.parametrize(("a", "b"), [
    ("주식회사 가나다", "가나다(주)"), ("㈜가나다", "(주) 가나다"), ("( 주 )가 나 다", "가나다"),
    ("유한회사 ABC", "abc (유)"), ("ＡＢＣ", "abc"),
])
def test_norm_name_equivalences(a, b):
    assert norm_name(a) == norm_name(b)


def test_endpoint_key_kinds_do_not_cross_match():
    named = Endpoint("UNR:1", "가나")
    anon = Endpoint("ANO:1", "가나")
    ident = Endpoint("00000001", "가나")
    assert len({named.key, anon.key, ident.key}) == 3
    assert Endpoint("X", "가나(주)", resolved=False).key == named.key


# ---------------------------------------------------------------- SC thresholds
def _scenario(kind, tp, fp, fn, n_docs=50, dropped=0):
    gold = [rel(f"a{i}", kind=kind, dst=f"D{i}", gold_id=f"G{i}") for i in range(tp + fn)]
    preds = [rel(f"p{i}", kind=kind, dst=f"D{i}") for i in range(tp)] + \
            [rel(f"f{i}", kind=kind, dst=f"F{i}") for i in range(fp)]
    return evaluate(GoldNormalized(gold, [{"x": 1}] * dropped), preds, docs=docs(n_docs)).decisions


@pytest.mark.parametrize(("tp", "fp", "fn", "expected"), [
    (18, 2, 6, "PASS"),    # P=.90 R=.75 exactly
    (18, 3, 6, "FAIL"),    # P=.857
    (17, 1, 7, "FAIL"),    # P=.944 R=.708
    (18, 2, 7, "FAIL"),    # R=.72
    (27, 3, 9, "PASS"),    # P=.90 R=.75
])
def test_sc07_boundaries(tp, fp, fn, expected):
    assert _scenario("GUARANTEES", tp, fp, fn)["SC-07"] == expected


@pytest.mark.parametrize(("tp", "fp", "fn", "expected"), [
    (17, 3, 7, "PASS"),    # P=.85 R=.708
    (17, 4, 7, "FAIL"),    # P=.8095
    (21, 3, 9, "PASS"),    # R=.70 exactly
    (20, 2, 9, "FAIL"),    # R=.6897
    (7, 0, 3, "PASS"),     # R=.7, P=1
])
def test_sc08_boundaries(tp, fp, fn, expected):
    assert _scenario("SUPPLIES_TO", tp, fp, fn)["SC-08"] == expected


def test_sc_gates():
    assert _scenario("GUARANTEES", 18, 2, 6, n_docs=49)["SC-07"] == "판정 불가: 정답셋 49건"
    assert _scenario("GUARANTEES", 18, 2, 6, n_docs=50)["SC-07"] == "PASS"
    d = _scenario("GUARANTEES", 18, 2, 6, dropped=2)
    assert d == {"SC-07": "보류(정답 결함 2건)", "SC-08": "보류(정답 결함 2건)"}
    d = _scenario("GUARANTEES", 18, 2, 6)
    assert d["SC-08"] == "판정 불가: 유형 정답 0건"
    # gold exists but no predictions at all: precision None -> FAIL, no crash
    r = evaluate(GoldNormalized([rel(f"a{i}", gold_id=f"G{i}", dst=f"D{i}") for i in range(4)], []), [], docs=docs(50))
    assert r.decisions["SC-07"] == "FAIL" and r.by_type["GUARANTEES"]["precision"] is None
    assert r.by_type["GUARANTEES"]["recall"] == 0.0


def test_credit_enhancement_has_no_judgement_and_combined_is_reference():
    gold = [rel("a", kind="GUARANTEES", gold_id="G1"), rel("b", kind="CREDIT_ENHANCEMENT", gold_id="G2")]
    preds = [rel("p")]
    r = evaluate(GoldNormalized(gold, []), preds, docs=docs(50))
    assert set(r.decisions) == {"SC-07", "SC-08"}
    c = r.combined_guarantees
    assert (c["tp"], c["fp"], c["fn"], c["recall"]) == (1, 0, 1, 0.5)


def test_in_chunk_recall_vs_full_recall_and_strata():
    gold = [rel("a", gold_id="G1", dst="D1"), rel("b", gold_id="G2", dst="D2", in_chunk=False),
            rel("c", gold_id="G3", dst="D3", in_chunk=False, receipt="20260331000002")]
    d = {RCPT: "battery", "20260331000002": "group"}
    r = evaluate(GoldNormalized(gold, []), [rel("p", dst="D1")], docs=d)
    s = r.by_type["GUARANTEES"]
    assert s["recall"] == pytest.approx(1 / 3) and s["in_chunk_recall"] == 1.0
    assert r.by_stratum["battery"]["GUARANTEES"]["recall"] == 0.5
    assert r.by_stratum["group"]["GUARANTEES"]["tp"] == 0 and r.by_stratum["group"]["GUARANTEES"]["fn"] == 1
    assert r.by_stratum["construction"]["GUARANTEES"]["precision"] is None


# ---------------------------------------------------------------- field agreement
def test_field_agreement_counts():
    g = [rel("a", gold_id="G1", dst="D1", props={"amount_basis": "LIMIT", "creditor_name": "(주)은행", "start_date": "2025-01-01",
                                                 "enhancement_type": "OTHER", "sales_ratio": 10.0}),
         rel("b", gold_id="G2", dst="D2", props={"amount_basis": "LIMIT", "sales_ratio": 10.0}),
         rel("c", gold_id="G3", dst="D3", props={"sales_ratio": 10.0}),
         rel("d", gold_id="G4", dst="D4", props={"purchase_ratio": 5.0})]
    p = [rel("p1", dst="D1", props={"amount_basis": "LIMIT", "creditor_name": "은행", "start_date": "2025-01-02",
                                    "enhancement_type": "OTHER", "sales_ratio": 10.1}),
         rel("p2", dst="D2", props={"amount_basis": "BALANCE", "sales_ratio": 10.11}),
         rel("p3", dst="D3", props={}),
         rel("p4", dst="D4", props={"purchase_ratio": 5.0})]
    f = evaluate(GoldNormalized(g, []), p, docs=docs()).fields
    assert f["amount_basis"] == {"match": 1, "both": 2, "one_side": 0, "agreement": 0.5}
    assert f["creditor_name"]["match"] == 1 and f["creditor_name"]["both"] == 1
    assert f["start_date"]["match"] == 0 and f["start_date"]["both"] == 1
    assert f["ratio"] == {"match": 2, "both": 3, "one_side": 1, "agreement": pytest.approx(2 / 3)}
    assert f["product"] == {"match": 0, "both": 0, "one_side": 0, "agreement": None}


# ---------------------------------------------------------------- SC-09
@pytest.fixture
def sc09(tmp_path):
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    (docs_dir / f"{RCPT}.json").write_bytes(FIXTURE.read_bytes())
    doc = ParsedDoc.model_validate_json(FIXTURE.read_bytes())
    chunk = select_chunks(doc)[0]
    ev = Evidence(evidence_id="E1", source_type="DART_DOC", rcept_no=RCPT, report_name=None, rcept_dt=None, bsns_year=None,
                  api_endpoint=None, doc_locator=None, snippet=chunk.text[:80], url=None, section_id=chunk.section_id,
                  source_text_sha1=chunk.text_sha1)
    return docs_dir, doc, chunk, ev


def _check(docs_dir, evs, listed=(RCPT,), max_chars=12000):
    pr = run.PredRun(("m", "v", "p"), evidence={e.evidence_id: e for e in evs})
    return run.check_sc09(pr, docs_dir, set(listed), max_chars)


def test_sc09_outcomes_and_whitespace_tolerance(sc09):
    docs_dir, doc, chunk, ev = sc09
    words = chunk.text[:80].split()
    spaced = ev.model_copy(update={"evidence_id": "E2", "snippet": "  \t".join(words)})
    r = _check(docs_dir, [ev, spaced])
    assert (r.passed, r.failed, r.unverifiable, r.decision) == (2, 0, 0, "PASS")
    bad = ev.model_copy(update={"evidence_id": "E3", "snippet": chunk.text[:60] + "XXXX변조"})
    r = _check(docs_dir, [ev, bad])
    assert (r.passed, r.failed, r.unverifiable, r.decision) == (1, 1, 0, "FAIL")
    assert r.issues[0]["evidence_id"] == "E3"


@pytest.mark.parametrize("update", [
    {"source_text_sha1": None}, {"section_id": None}, {"snippet": None}, {"snippet": ""},
    {"source_text_sha1": "0" * 40}, {"section_id": "NOPE"}, {"rcept_no": "20260331000009"},
])
def test_sc09_unverifiable_variants(sc09, update):
    docs_dir, _, _, ev = sc09
    r = _check(docs_dir, [ev.model_copy(update=update)], listed=(RCPT, "20260331000009"))
    assert (r.passed, r.failed, r.unverifiable) == (0, 0, 1) and r.decision == "FAIL"


def test_sc09_receipt_not_listed_missing_doc_and_regeneration_with_other_max_chars(sc09, tmp_path):
    docs_dir, doc, chunk, ev = sc09
    assert _check(docs_dir, [ev], listed=()).unverifiable == 1
    (docs_dir / f"{RCPT}.json").unlink()
    assert _check(docs_dir, [ev]).unverifiable == 1
    (docs_dir / f"{RCPT}.json").write_bytes(FIXTURE.read_bytes())
    # different max_chars regenerates different chunking when the section splits; sha may no longer exist
    small = max(50, len(chunk.text) // 3)
    rebuilt = {c.text_sha1 for c in rebuild_section_chunks(doc, chunk.section_id, small)}
    r = _check(docs_dir, [ev], max_chars=small)
    assert (r.unverifiable == 1) == (chunk.text_sha1 not in rebuilt)
    # corrupt json -> UNVERIFIABLE, not a crash
    (docs_dir / f"{RCPT}.json").write_text("{not json", encoding="utf-8")
    assert _check(docs_dir, [ev]).unverifiable == 1


def test_sc09_rcept_list_path_equals_set(sc09, tmp_path):
    docs_dir, _, _, ev = sc09
    lst = tmp_path / "l.txt"
    lst.write_text("﻿" + RCPT + "\r\n", encoding="utf-8")
    pr = run.PredRun(("m", "v", "p"), evidence={"E1": ev})
    assert run.check_sc09(pr, docs_dir, lst, 12000).passed == 1


def test_sc09_empty_run_is_vacuous_pass_documented(sc09):
    """Observation (minor): a run with zero DART_DOC evidence reports PASS with rate None."""
    docs_dir, *_ = sc09
    r = _check(docs_dir, [])
    assert r.total == 0 and r.decision == "PASS"


def test_sc09_path_traversal_receipt_rejected(sc09):
    docs_dir, _, _, ev = sc09
    r = _check(docs_dir, [ev.model_copy(update={"rcept_no": "../x"})], listed=("../x",))
    assert r.unverifiable == 1


# ---------------------------------------------------------------- CLI invalid input
def test_cli_rejects_bad_label_and_max_chars(tmp_path):
    base = ["--gold", str(tmp_path), "--docs-dir", str(tmp_path), "--rcept-list", str(tmp_path / "x"),
            "--manifest", str(tmp_path / "m"), "--out", str(tmp_path / "o"), "--pred", str(tmp_path / "p")]
    for extra in (["--label", "a/b"], ["--label", " "], ["--label", "ok", "--max-chars", "0"]):
        with pytest.raises(SystemExit) as e:
            run.main(base + (extra if "--label" in extra else extra + ["--label", "ok"]))
        assert e.value.code == 2
    with pytest.raises(SystemExit) as e:  # missing gold index -> input error 2, not traceback
        run.main(base + ["--label", "ok"])
    assert e.value.code == 2
