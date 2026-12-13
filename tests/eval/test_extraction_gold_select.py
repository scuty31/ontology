import hashlib
import json
from datetime import date
from pathlib import Path

import pytest

from eval.extraction import gold_select, gold_tools


@pytest.fixture
def inputs(tmp_path, monkeypatch):
    monkeypatch.setattr(gold_select, "ALLOCATION", {
        "construction": (1, 0, 0), "battery": (1, 0, 0), "group": (1, 0, 0),
    })
    source = Path(__file__).resolve().parents[1] / "fixtures/extraction_gold/parsed.json"
    doc = json.loads(source.read_text(encoding="utf-8"))
    docs = tmp_path / "docs"
    docs.mkdir()
    receipt_order = sorted(
        (f"2024033100000{i}" for i in range(1, 8)),
        key=lambda receipt: hashlib.sha1(f"T-74|{receipt}".encode()).hexdigest(),
    )
    rows = []
    for i, (stratum, company) in enumerate([
        ("battery", "00000001"), ("battery", "00000002"), ("construction", "00000002"),
        ("construction", "00000003"), ("construction", "00000004"), ("group", "00000005"),
        ("group", "00000006"),
    ]):
        receipt = receipt_order[i]
        row = dict(rcept_no=receipt, status="OK", corp_code=company, corp_name=f"가상 회사 {i}",
                   stratum=stratum, fiscal_year=2023, report_nm=doc["report_nm"],
                   rcept_dt="2024-03-31", is_correction=False)
        rows.append(row)
        payload = dict(doc, rcept_no=receipt)
        if i == 0:
            payload["sections"] = doc["sections"][-1:]
        else:
            payload["sections"] = doc["sections"] + [{
                "section_id": "X", "title": "가상 기타", "level": 1, "char_offset": 0,
                "text": "앞 문맥\n가상 거래처\n뒤 문맥\n\n[TABLE:0]",
                "tables": [[["매출처", "금액"], ["가상 상대", "20"]]],
            }]
        (docs / f"{receipt}.json").write_text(json.dumps(payload), encoding="utf-8")
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text("\n".join(json.dumps(row) for row in reversed(rows)), encoding="utf-8")
    receipts = tmp_path / "rcept_list.txt"
    receipts.write_text("\n".join(receipt_order[:-1]), encoding="utf-8")
    return manifest, receipts, docs, receipt_order


def test_selection_is_reproducible_and_respects_manifest_and_company(inputs):
    manifest, receipts, docs, order = inputs
    selection = gold_select.select_gold_docs(manifest, receipts, docs)
    assert [(row.doc_key, row.rcept_no) for row in selection.selected] == [
        ("D01", order[3]), ("D02", order[1]), ("D03", order[5]),
    ]
    assert len({row.corp_code for row in selection.selected}) == 3
    assert selection.population == {"construction": 3, "battery": 2, "group": 1}
    assert selection.skipped == [
        {"rcept_no": order[0], "reason": "no_selected_chunks"},
        {"rcept_no": order[2], "reason": "duplicate_company"},
    ]
    assert selection.to_json().encode() == gold_select.select_gold_docs(manifest, receipts, docs).to_json().encode()


def test_insufficient_candidates_fail_without_folder_fallback(inputs):
    manifest, receipts, docs, order = inputs
    receipts.write_text("\n".join(order[:5]), encoding="utf-8")
    with pytest.raises(ValueError, match="group 2023: selected 0 of 1"):
        gold_select.select_gold_docs(manifest, receipts, docs)


def test_packet_and_gold_cli(inputs, tmp_path, capsys):
    manifest, receipts, docs, order = inputs
    gold_dir = tmp_path / "gold"
    selection = gold_dir / "selection.json"
    packets = tmp_path / "packets"
    assert gold_select.main([
        "select", "--manifest", str(manifest), "--rcept-list", str(receipts), "--docs-dir", str(docs),
        "--out", str(selection),
    ]) == 0
    assert json.loads(capsys.readouterr().out) == {"selected": 3, "skipped": 2}
    assert gold_select.main([
        "packets", "--selection", str(selection), "--docs-dir", str(docs), "--out-dir", str(packets),
    ]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert len(summary) == 3 and all(row["keyword_hits"] == 2 for row in summary)
    packet = (packets / f"D01_{order[3]}.md").read_text(encoding="utf-8")
    assert "공시 본문 발췌" in packet
    assert "앞 문맥\n가상 거래처\n뒤 문맥" in packet
    assert "|가상 상대|20|" in packet
    assert gold_select.main([
        "init", "--selection", str(selection), "--gold", str(gold_dir),
        "--drafted-by", "GPT", "--drafted-at", "2026-12-10",
    ]) == 0
    assert not gold_tools.validate_gold(gold_dir, docs_dir=docs, rcept_list=receipts).errors
    record = gold_tools.read_index(gold_dir)[0]
    assert (record.drafted_at, record.doc_status) == (date(2026, 12, 10), "DRAFT")
    relation_file = gold_dir / f"{record.rcept_no}.jsonl"
    assert relation_file.read_bytes() == b""
    relation_file.write_bytes(b"existing relations\n")
    with pytest.raises(ValueError, match="Refusing to reset"):
        gold_select.init_gold(gold_select.Selection.read(selection), gold_dir,
                              drafted_by="GPT", drafted_at=date(2026, 12, 10))
    assert relation_file.read_bytes() == b"existing relations\n"
