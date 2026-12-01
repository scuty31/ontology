"""T-12 QA 추가: F-02 경계/결정론/증거 필드. 외부 호출 없음."""
from __future__ import annotations

import random

from kgraph.common.models import Entity
from kgraph.ingest.dart import corp_master as cm

C = {"corp_code": "00000001", "corp_name": "가나", "corp_eng_name": None, "stock_code": "0010V0", "modify_date": "20200101"}


def test_build_entities_input_order_independent():
    rows = [{**C, "corp_code": f"0000000{i}", "stock_code": f"00000{i}"} for i in range(1, 6)]
    shuffled = rows[:]
    random.Random(3).shuffle(shuffled)
    a = [e.model_dump_json() for e in cm.build_entities(rows, [])]
    b = [e.model_dump_json() for e in cm.build_entities(shuffled, [])]
    assert a == b and a == sorted(a, key=lambda s: s)


def test_alphanumeric_stock_code_accepted():
    (e,) = cm.build_entities([C], [])
    assert e.stock_code == "0010V0" and e.market == "UNKNOWN"  # 개황 없으면 UNKNOWN


def test_unlisted_no_profile_is_unlisted_and_no_evidence():
    (e,) = cm.build_entities([{**C, "stock_code": None}], [])
    assert e.market == "UNLISTED" and e.evidence_ids == [] and e.stock_code is None


def test_unknown_corp_cls_value_falls_back_unknown():
    (e,) = cm.build_entities([C], [{"corp_code": "00000001", "corp_cls": "Z", "corp_name": "가나"}])
    assert e.market == "UNKNOWN" and len(e.evidence_ids) == 1


def test_alias_added_when_names_differ_and_no_duplicates():
    prof = {"corp_code": "00000001", "corp_cls": "Y", "corp_name": "가나(주)", "stock_name": "가나"}
    (e,) = cm.build_entities([C], [prof])
    assert e.name_ko == "가나(주)" and e.aliases == ["가나"]


def test_blank_induty_and_reg_numbers_become_none():
    prof = {"corp_code": "00000001", "corp_cls": "K", "corp_name": "가나", "induty_code": " ", "jurir_no": "", "bizr_no": None}
    (e,) = cm.build_entities([C], [prof])
    assert e.induty_code is None and e.corp_reg_no is None and e.biz_reg_no is None


def test_evidence_fields_and_no_key_in_url():
    ev = cm.build_evidence({"corp_code": "00000001", "corp_cls": "Y"})
    assert (ev.source_type, ev.api_endpoint, ev.filer_id, ev.rcept_no) == ("DART_API", "company", "00000001", None)
    assert "crtfc_key" not in ev.url and "crtfc_key" not in ev.snippet
    assert ev.evidence_id == cm.build_evidence({"corp_code": "00000001", "corp_cls": "Y"}).evidence_id


def test_empty_corp_list():
    assert list(cm.build_entities([], [])) == []
