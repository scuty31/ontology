"""Exercise the opt-in rules with synthetic filing sections."""
import json

import pytest

from kgraph.extract.sections import main, measure_document, rebuild_section_chunks, select_chunks
from kgraph.ingest.dart.document import ParsedDoc, Section, plain_text


def filing(consolidated="", tables=(), investor_title="XI. 그 밖에 투자자 보호를 위하여 필요한 사항"):
    doc = ParsedDoc(rcept_no="20990301000001", report_nm="합성 사업보고서", sections=[], plain_text_sha1="")
    rows = [
        ("III", "III. 재무에 관한 사항", 1, "", []),
        ("III.3", "3. 연결재무제표 주석", 2, consolidated, list(tables)),
        ("III.5", "5. 재무제표 주석", 2, "1. 지급보증\n가상 별도 주석", []),
        ("XI", investor_title, 1, "", []),
        ("XI.1", "1. 공시내용 진행 및 변경사항", 2, "가상 계약의 공시 내용", []),
    ]
    for section_id, title, level, body, grid in rows:
        offset = len(plain_text(doc)) + 2 if doc.sections else 0
        doc.sections.append(Section(section_id=section_id, title=title, level=level, text=body,
                                    tables=grid, char_offset=offset))
    return doc


def test_supply_rule_is_opt_in_and_scoped_to_parent():
    doc = filing()
    assert select_chunks(doc, rules_version="v1") == []
    assert select_chunks(doc) == select_chunks(doc, rules_version="v2")
    chunks = rebuild_section_chunks(doc, "XI.1", rules_version="v2")
    assert len(chunks) == 1
    assert chunks[0].target_rel_types == ["SUPPLIES_TO"]
    assert not rebuild_section_chunks(filing(investor_title="XI. 그 밖의 사항"), "XI.1", rules_version="v2")


@pytest.mark.parametrize(("length", "has_table", "use_standalone"),
                         [(199, False, True), (200, False, False), (199, True, False)])
def test_standalone_fallback_boundary(length, has_table, use_standalone):
    prefix = "1. 지급보증\n" + ("[TABLE:0]\n" if has_table else "")
    consolidated = "  \n" + prefix + "가" * (length - len(prefix)) + "  "
    doc = filing(consolidated, [[["항목", "금액"], ["보증", "1"]]] if has_table else [])
    assert rebuild_section_chunks(doc, "III.5", rules_version="v1") == []
    assert bool(rebuild_section_chunks(doc, "III.5", rules_version="v2")) == use_standalone
    assert bool(rebuild_section_chunks(doc, "III.3", rules_version="v2")) != use_standalone


def test_determinism_rebuild_and_measurement_cli(tmp_path):
    doc = filing()
    chunks = select_chunks(doc, rules_version="v2")
    assert chunks == select_chunks(doc, rules_version="v2")
    assert chunks == [chunk for section_id in ("III.5", "XI.1")
                      for chunk in rebuild_section_chunks(doc, section_id, rules_version="v2")]
    assert measure_document(doc, rules_version="v2")["chunks"] == 2
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "test.json").write_text(doc.model_dump_json(), encoding="utf-8")
    out = tmp_path / "report.json"
    assert main(["--docs", str(docs), "--out", str(out), "--rules", "v2"]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["summary"]["chunks"] == 2


@pytest.mark.parametrize("operation", [select_chunks, rebuild_section_chunks, measure_document])
@pytest.mark.parametrize("version", ["v3", ""])
def test_unknown_version_raises(operation, version):
    args = ("XI.1",) if operation is rebuild_section_chunks else ()
    with pytest.raises(ValueError, match="Unknown extraction section rules version"):
        operation(filing(), *args, rules_version=version)
