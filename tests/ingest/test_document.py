"""T-70 F-05 fetch_document·parse_document·save_parsed·표본 실행 단위 테스트 (네트워크는 MockTransport만)."""
from __future__ import annotations

import hashlib
import io
import json
import logging
import zipfile
from datetime import date
from pathlib import Path

import httpx
import pytest

from kgraph.common.config import Settings
from kgraph.ingest.dart import document as D
from kgraph.ingest.dart.client import DartClient
from kgraph.ingest.dart.document import (
    ParsedDoc,
    build_grid,
    cache_path,
    fetch_document,
    inspect_zip,
    is_fallback,
    parse_document,
    plain_text,
    save_parsed,
    title_token,
)
from kgraph.ingest.dart.errors import DartApiError

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "dart" / "document"
KEY = "FAKEKEY-t70-document-do-not-leak"
RNO = "20990315000001"
BODY = f"{RNO}.xml"
ATT = f"{RNO}_00760.xml"


def _fix(name: str) -> bytes:
    return (FIX / name).read_bytes()


def make_zip(members: list[tuple[str, bytes]], when=(2024, 3, 15, 9, 0, 0)) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in members:
            z.writestr(zipfile.ZipInfo(name, date_time=when), data)
    return buf.getvalue()


def sample_zip(**kw) -> bytes:
    return make_zip([(BODY, _fix(BODY)), (ATT, _fix(ATT))], **kw)


def wrap(body: str) -> bytes:
    return f'<?xml version="1.0" encoding="utf-8"?><DOCUMENT><BODY>{body}</BODY></DOCUMENT>'.encode("utf-8")


def _client(tmp_path: Path, handler, daily_limit: int = 100) -> DartClient:
    s = Settings(_env_file=None, dart_api_key=KEY, data_dir=tmp_path / "data")
    return DartClient(s, tmp_path / "raw", daily_limit=daily_limit, min_interval_s=0,
                      transport=httpx.MockTransport(handler), sleep=lambda _: None)


def _all_text(root: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in root.rglob("*") if p.is_file())


@pytest.fixture(scope="module")
def doc() -> ParsedDoc:
    return parse_document(sample_zip(), RNO)


def _sec(doc: ParsedDoc, sid: str):
    return next(s for s in doc.sections if s.section_id == sid)


# ---- fetch_document --------------------------------------------------------
def test_fetch_document_cache_reuse(tmp_path):
    calls: list[httpx.Request] = []
    raw = sample_zip()

    def handler(req: httpx.Request) -> httpx.Response:
        calls.append(req)
        return httpx.Response(200, content=raw)

    with _client(tmp_path, handler) as c:
        a = fetch_document(c, RNO)
        b = fetch_document(c, RNO)
        assert c.usage_today() == 1
    assert a == b == raw and len(calls) == 1
    assert calls[0].url.path.endswith("/document.xml") and calls[0].url.params["rcept_no"] == RNO
    cp = cache_path(tmp_path / "raw", "document", {"rcept_no": RNO}, ".zip")
    assert cp.read_bytes() == raw and cp.with_suffix(".meta.json").exists()
    # {rcept_no}.zip 복사본은 만들지 않는다(D-194 (7))
    assert not list(tmp_path.rglob(f"{RNO}.zip"))
    meta = json.loads(cp.with_suffix(".meta.json").read_text(encoding="utf-8"))
    assert meta["params"] == {"rcept_no": RNO}
    assert KEY not in _all_text(tmp_path)


def test_fetch_document_error_body_no_key(tmp_path):
    def handler(req):
        return httpx.Response(200, content=b'{"status":"014","message":"file not found"}')

    with _client(tmp_path, handler) as c:
        with pytest.raises(DartApiError) as ei:
            fetch_document(c, RNO)
    assert ei.value.status == "014"
    assert KEY not in str(ei.value) and KEY not in _all_text(tmp_path)
    assert not list((tmp_path / "raw").rglob("*.zip"))  # 오류 응답은 캐시하지 않음


# ---- 섹션 트리 ---------------------------------------------------------------
def test_section_tree_ids_levels(doc):
    got = [(s.section_id, s.level, s.title) for s in doc.sections]
    assert got == [
        ("COVER", 0, "표지"),
        ("I", 1, "I. 회사의 개요"),
        ("I.1", 2, "1. 회사의 개요"),
        ("I.2", 2, "2. 회사의 연혁"),
        ("II", 1, "II. 사업의 내용"),
        ("II.1", 2, "1. 사업의 개요"),
        ("II.1.가", 3, "가. 주요 제품"),
        ("II.1.가_2", 3, "가. 주요 제품(중복 번호)"),
        ("II.2", 2, "주요 원재료"),
        ("III", 1, "Ⅲ. 재무에 관한 사항"),
        ("XI", 1, "XI. 그 밖에 투자자 보호를 위하여 필요한 사항"),
        ("XI.2", 2, "2. 우발부채 등에 관한 사항"),
        ("5", 1, "【 전문가의 확인 】"),
    ]
    assert doc.report_nm == "사업보고서" and doc.rcept_no == RNO


def test_body_text_rules(doc):
    s = _sec(doc, "I.1")
    assert s.text == ("당사는 건설 & 엔지니어링 회사로서 R&D 센터를 운영합니다.\n"
                      "본점은 서울특별시에 있습니다.\n설립일은 1999년 1월 1일입니다.")
    assert _sec(doc, "I").text == "대목차 꼬리 문단"  # 하위 섹션 뒤 부모 내용은 부모 끝에
    assert _sec(doc, "II").text == ""
    allt = plain_text(doc)
    assert "메타데이터" not in allt and "가상건설" not in allt.split("\n")[0]
    assert "첨부 문서" not in allt  # 첨부 파일은 파싱하지 않음
    assert _sec(doc, "COVER").text == "사 업 보 고 서\n[TABLE:0]"


def test_table_placeholders(doc):
    s = _sec(doc, "II.1")
    assert s.text == "(단위 : 백만원)\n[TABLE:0]\n표 다음 문단"
    assert len(s.tables) == 1
    x = _sec(doc, "XI.2")
    assert x.text == "가. 채무보증 현황\n[TABLE:0]\n[TABLE:1]"
    assert x.tables == [[["채무자", "채권자", "보증금액"], ["가상개발(주)", "가상은행", "50,000"]],
                        [["소송", "없음"]]]


def test_merged_cells_repeat_rule(doc):
    assert _sec(doc, "II.1").tables[0] == [
        ["구 분", "제 25 기", "제 25 기", "제 24 기"],
        ["구 분", "금액", "비율", "금액"],
        ["건축", "1,234,567", "(12.5)", "-"],
        ["건축", "△3,000", "0.1", "2,000"],
        ["토목 플랜트", "합계", "", "5"],
    ]


def test_build_grid_edge_cases():
    # 표 끝을 넘는 rowspan은 버리고, 짧은 행은 ""로 채운다
    assert build_grid([[("a", 5, 1), ("b", 1, 1)], [("c", 1, 1)]]) == [["a", "b"], ["a", "c"]]
    assert build_grid([[("a", 1, 3)], [("b", 1, 1)]]) == [["a", "a", "a"], ["b", "", ""]]
    assert build_grid([]) == []
    assert build_grid([[]]) == [[]]


def test_span_attr_clamp():
    raw = make_zip([(BODY, wrap('<SECTION-1><TITLE>I. 가</TITLE><TABLE><TR>'
                                '<TD COLSPAN="x">a</TD><TD COLSPAN="99999">b</TD></TR></TABLE></SECTION-1>'))])
    t = parse_document(raw, RNO).sections[0].tables[0]
    assert len(t) == 1 and len(t[0]) == 1 + D.MAX_SPAN and t[0][0] == "a"


def test_char_offset_and_sha1(doc):
    pt = plain_text(doc)
    assert doc.plain_text_sha1 == hashlib.sha1(pt.encode("utf-8")).hexdigest()
    assert len(doc.plain_text_sha1) == 40 and doc.plain_text_sha1 == doc.plain_text_sha1.lower()
    for s in doc.sections:
        block = "\n".join(p for p in (s.title, s.text) if p)
        assert pt[s.char_offset:s.char_offset + len(block)] == block
    offs = [s.char_offset for s in doc.sections]
    assert offs == sorted(offs) and offs[0] == 0


# ---- 결정론·저장 -------------------------------------------------------------
def test_deterministic_same_zip_twice():
    raw = sample_zip()
    a = parse_document(raw, RNO).model_dump_json().encode("utf-8")
    b = parse_document(raw, RNO).model_dump_json().encode("utf-8")
    assert a == b


def test_deterministic_member_order_and_timestamp():
    a = parse_document(sample_zip(), RNO).model_dump_json()
    other = make_zip([(ATT, _fix(ATT)), (BODY, _fix(BODY))], when=(2030, 1, 1, 0, 0, 0))
    assert parse_document(other, RNO).model_dump_json() == a


def test_save_parsed_byte_identical(tmp_path, doc):
    p1 = save_parsed(doc, tmp_path / "docs")
    b1 = p1.read_bytes()
    p2 = save_parsed(parse_document(sample_zip(), RNO), tmp_path / "docs")
    assert p1 == p2 == tmp_path / "docs" / f"{RNO}.json"
    assert p2.read_bytes() == b1 == doc.model_dump_json().encode("utf-8")
    assert ParsedDoc.model_validate_json(b1) == doc
    with pytest.raises(ValueError):
        save_parsed(doc.model_copy(update={"rcept_no": "../x"}), tmp_path)


# ---- 본문 파일 선택 ----------------------------------------------------------
def test_body_selection_exact_name_beats_larger_attachment():
    assert len(_fix(ATT)) > len(_fix(BODY))
    zi = inspect_zip(sample_zip(), RNO)
    assert zi.ok and zi.body_name == BODY and zi.attachment_names == [ATT] and zi.member_count == 2


def test_body_selection_without_exact_name():
    raw = make_zip([("main.xml", _fix(BODY)), ("main_00760.xml", _fix(ATT)), ("logo.jpg", b"\xff\xd8")])
    zi = inspect_zip(raw, RNO)
    assert zi.body_name == "main.xml" and zi.candidate_count == 2 and zi.member_count == 3
    raw2 = make_zip([("a_1.xml", b"<x/>"), ("b_2.xml", _fix(BODY))])
    assert inspect_zip(raw2, RNO).body_name == "b_2.xml"  # 모두 '_' → 가장 큰 것
    assert parse_document(raw2, RNO).sections[1].section_id == "I"


# ---- 폴백 ---------------------------------------------------------------------
def _assert_fallback(doc: ParsedDoc, caplog, reason: str, text: str | None = None):
    assert is_fallback(doc) and len(doc.sections) == 1
    s = doc.sections[0]
    assert (s.section_id, s.title, s.level, s.char_offset) == ("ALL", "", 0, 0)
    if text is not None:
        assert s.text == text
    recs = [r for r in caplog.records if r.levelno == logging.WARNING and r.name == D.__name__]
    assert recs, "warning expected"
    msg = recs[-1].getMessage()
    assert RNO in msg and f"reason={reason}" in msg
    assert len(msg) < 200  # 원문 대량 출력 금지
    assert doc.plain_text_sha1 == hashlib.sha1(plain_text(doc).encode("utf-8")).hexdigest()


def test_fallback_bad_zip(caplog):
    caplog.set_level(logging.WARNING)
    _assert_fallback(parse_document(_fix("broken.zip"), RNO), caplog, "bad_zip", "")
    caplog.clear()
    _assert_fallback(parse_document(b"", RNO), caplog, "bad_zip", "")


def test_fallback_no_body(caplog):
    caplog.set_level(logging.WARNING)
    raw = make_zip([("image.jpg", b"\xff\xd8\xff"), ("doc.pdf", b"%PDF-1.4")])
    _assert_fallback(parse_document(raw, RNO), caplog, "no_body", "")


def test_fallback_no_sections(caplog):
    caplog.set_level(logging.WARNING)
    doc = parse_document(make_zip([(BODY, _fix("no_sections.xml"))]), RNO)
    _assert_fallback(doc, caplog, "no_sections", "목차 태그가 없는 옛 형식 본문\n[TABLE:0]\n끝")
    assert doc.sections[0].tables == [[["가", "1,000"]]] and doc.report_nm == "사업보고서"


def test_fallback_parse_error(caplog, monkeypatch):
    caplog.set_level(logging.WARNING)

    def boom(self, data):
        raise ValueError("parser broke")

    monkeypatch.setattr(D._DocParser, "feed", boom)
    doc = parse_document(sample_zip(), RNO)
    _assert_fallback(doc, caplog, "parse_error")
    assert "I. 회사의 개요" in doc.sections[0].text and "<" not in doc.sections[0].text
    assert "parser broke" not in caplog.text


# ---- 견고성 ---------------------------------------------------------------------
def test_cp949_declared_encoding():
    xml = ('<?xml version="1.0" encoding="euc-kr"?><DOCUMENT><BODY><SECTION-1><TITLE>I. 회사의 개요</TITLE>'
           '<P>한글 본문</P></SECTION-1></BODY></DOCUMENT>').encode("cp949")
    d = parse_document(make_zip([(BODY, xml)]), RNO)
    assert d.sections[0].title == "I. 회사의 개요" and d.sections[0].text == "한글 본문"


def test_unclosed_cells_rows_and_sections():
    body = ('<SECTION-1><TITLE>I. 가</TITLE><TABLE><TR><TD>a<TD>b<TR><TD>c<TD>d</TABLE>'
            '<SECTION-2><TITLE>1. 나</TITLE><P>x'
            '<SECTION-1><TITLE>II. 다</TITLE><P>y</P>')
    d = parse_document(make_zip([(BODY, wrap(body))]), RNO)
    assert [(s.section_id, s.level) for s in d.sections] == [("I", 1), ("I.1", 2), ("II", 1)]
    assert d.sections[0].tables == [[["a", "b"], ["c", "d"]]]
    assert d.sections[1].text == "x" and d.sections[2].text == "y"


def test_nested_table_flattened_into_cell():
    body = ('<SECTION-1><TITLE>I. 가</TITLE><TABLE><TR><TD>바깥<TABLE><TR><TD>안1</TD><TD>안2</TD></TR>'
            '</TABLE></TD><TD>z</TD></TR></TABLE><P>after</P></SECTION-1>')
    s = parse_document(make_zip([(BODY, wrap(body))]), RNO).sections[0]
    assert s.tables == [[["바깥 안1 안2", "z"]]] and s.text == "[TABLE:0]\nafter"


def test_section_without_title_and_cdata():
    body = '<SECTION-1><P>무제</P></SECTION-1><SECTION-1><TITLE>  II .  나 </TITLE><![CDATA[c&d]]></SECTION-1>'
    d = parse_document(make_zip([(BODY, wrap(body))]), RNO)
    assert [(s.section_id, s.title) for s in d.sections] == [("1", ""), ("II", "II . 나")]
    assert d.sections[0].text == "무제" and d.sections[1].text == "c&d"


@pytest.mark.parametrize("title,tok", [
    ("I. 회사의 개요", "I"), ("XII. 상세표", "XII"), ("Ⅳ. 이사의 경영진단", "IV"), ("ⅱ. 소문자", "II"),
    ("3. 자본금 변동", "3"), ("3) 하위", "3"), ("(2) 괄호", "2"), ("② 원문자", "2"),
    ("가. 채무보증", "가"), ("(나) 괄호", "나"), ("【 전문가의 확인 】", None), ("IT 사업", None), ("", None),
])
def test_title_token(title, tok):
    assert title_token(title) == tok


# ---- 표본 실행(R8) — MockTransport로 끝까지 -------------------------------------
def _plan(tmp_path: Path) -> Path:
    plan = {"version": 1, "pblntf_ty": "A", "list_bgn_de": "2022-01-01", "list_end_de": "2024-12-31",
            "samples": [{"corp_code": "99999999", "corp_name": "가상건설", "corp_cls": "Y", "fiscal_year": 2023},
                        {"corp_code": "99999999", "corp_name": "가상건설", "corp_cls": "Y", "fiscal_year": 2022},
                        {"corp_code": "99999999", "corp_name": "가상건설", "corp_cls": "Y", "fiscal_year": 2021}]}
    p = tmp_path / "sample_plan.json"
    p.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    return p


def test_run_sample_end_to_end(tmp_path, caplog):
    caplog.set_level(logging.DEBUG)
    reqs: list[httpx.Request] = []
    raw = sample_zip()

    def handler(req: httpx.Request) -> httpx.Response:
        reqs.append(req)
        if req.url.path.endswith("/list.json"):
            return httpx.Response(200, content=_fix(f"list_p{req.url.params['page_no']}.json"))
        return httpx.Response(200, content=raw)

    plan = D.load_plan(_plan(tmp_path))
    assert D.plan_calls(plan, tmp_path / "raw") == {
        "companies": 1, "list_calls_min": 1, "document_calls_max": 3, "expected_total": 4}
    log = tmp_path / "work" / "run.log"
    with _client(tmp_path, handler) as c:
        res = D.run_sample(plan, c, tmp_path / "docs", log)
    st = [r["status"] for r in res["results"]]
    assert st == ["ok", "ok", "no_annual_report"]
    assert [r.get("rcept_no") for r in res["results"][:2]] == ["20240520000123", "20230320000222"]
    # 목록은 회사당 1회(2쪽) + 원문 2건 = 4회 = usage 증가분 = 로그 합
    assert len(reqs) == 4 and res["summary"]["network_calls"] == 4
    lines = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert sum(x.get("calls", 0) for x in lines) == 4
    assert lines[0]["event"] == "start" and lines[-1]["event"] == "end"
    assert sorted(p.name for p in (tmp_path / "docs").glob("*.json")) == [
        "20230320000222.json", "20240520000123.json"]
    s0 = res["results"][0]["stats"]
    assert s0["attachments"] == 1 and s0["sections_by_level"] == {"0": 1, "1": 5, "2": 5, "3": 2}
    assert s0["tables"] == 4 and s0["fallback"] is False
    # 다시 실행하면 모두 캐시 → 네트워크 0
    assert D.plan_calls(plan, tmp_path / "raw")["list_calls_min"] == 0
    with _client(tmp_path, handler) as c:
        res2 = D.run_sample(plan, c, tmp_path / "docs", log)
    assert res2["summary"]["network_calls"] == 0 and len(reqs) == 4
    assert KEY not in _all_text(tmp_path) and KEY not in caplog.text


def test_run_sample_stops_on_daily_cap(tmp_path):
    def handler(req):
        return httpx.Response(200, content=_fix("list_p1.json"))

    plan = D.load_plan(_plan(tmp_path))
    with _client(tmp_path, handler, daily_limit=0) as c:
        res = D.run_sample(plan, c, tmp_path / "docs", tmp_path / "run.log")
    assert res["summary"]["stopped"] == "rate_limit" and res["summary"]["network_calls"] == 0
    assert len(res["results"]) == 1


def test_load_plan_validation_and_window(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"samples": [{"corp_code": "123", "fiscal_year": 2023}]}), encoding="utf-8")
    with pytest.raises(ValueError):
        D.load_plan(bad)
    bad.write_text(json.dumps({"samples": []}), encoding="utf-8")
    with pytest.raises(ValueError):
        D.load_plan(bad)
    plan = {"samples": [{"corp_code": "00000001", "fiscal_year": 2021}, {"corp_code": "00000001", "fiscal_year": 2024}]}
    assert D.plan_list_window(plan, "00000001") == (date(2022, 1, 1), date(2025, 12, 31))


def test_cli_parse_zip_offline(tmp_path, capsys):
    z = tmp_path / f"{RNO}.zip"
    z.write_bytes(sample_zip())
    assert D.main(["--parse-zip", str(z)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["rcept_no"] == RNO and out["fallback"] is False and out["tables"] == 4


# ---- 실물에서 확인한 구조(T-70 DART 단계): CORRECTION·LIBRARY·TABLE-GROUP TITLE ---------
def test_correction_block_and_library_sections():
    d = parse_document(make_zip([(BODY, _fix("correction.xml"))]), RNO)
    got = [(s.section_id, s.level, s.title) for s in d.sections]
    assert got == [
        ("COVER", 0, "표지"),
        ("CORRECTION", 0, "정 정 신 고 (보고)"),
        ("1", 1, "【 대표이사 등의 확인 】"),
        ("2", 1, "【 대표이사 등의 확인 】"),
        ("I", 1, "I. 회사의 개요"),
        ("I.1", 2, "1. 회사의 개요"),
        ("III", 1, "III. 재무에 관한 사항"),
        ("III.2", 2, "2. 연결재무제표"),
    ]
    c = _sec(d, "CORRECTION")
    assert c.text == "1. 정정대상 공시서류 : 제25기 사업보고서\n[TABLE:0]"
    assert c.tables == [[["항목", "정정전", "정정후"], ["매출액", "1,000", "1,100"]]]
    assert _sec(d, "COVER").text == "사 업 보 고 서\n목 차"
    s = _sec(d, "III.2")
    assert s.text == "2-1. 연결 재무상태표\n[TABLE:0]" and s.tables == [[["자산총계", "5,000"]]]
    assert [s.section_id for s in d.sections if s.level == 1] == ["1", "2", "I", "III"]
