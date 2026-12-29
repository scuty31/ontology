"""T-119 R3-2, R6, R9: table classes and row reading. All tables and names are made up."""
import hashlib

import pytest
import yaml
from pydantic import ValidationError

from kgraph.extract import rules as r
from kgraph.extract.sections import Chunk

FILER = "가상전자㈜"
ALL = ["GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO"]
TITLES = {"II.4": "4. 매출 및 수주상황", "II.3": "3. 원재료 및 생산설비", "XI.2": "2. 우발부채 등에 관한 사항",
          "XI.1": "1. 공시내용 진행 및 변경사항", "X": "X. 대주주 등과의 거래내용", "III.3": "3. 연결재무제표 주석"}


def table(header, *rows):
    """Header rows separated by a newline, in the serialized form of F-15 chunks."""
    lines = [line.strip() for line in header.strip().splitlines()]
    ruler = "|" + "---|" * (lines[0].count("|") - 1)
    return "\n".join([lines[0], ruler, *lines[1:], *rows])


def chunk(text, section="XI.2", types=ALL):
    return Chunk(chunk_id=f"c:{section}", rcept_no="20260331000001", section_id=section,
                 section_title=TITLES[section], text=text, char_start=0, char_end=len(text),
                 target_rel_types=types, text_sha1=hashlib.sha1(text.encode()).hexdigest())


def run(text, section="XI.2", types=ALL):
    out = r.extract_rules(chunk(text, section, types), filer_name=FILER)
    assert sum(out.table_counts.values()) == len(r.split_tables(text))
    return out


def one(out):
    assert len(out.result.relations) == 1, out
    return out.result.relations[0]


def reasons(out):
    return [row["reason"] for row in out.skipped_rows]


def kind(out):
    return [name for name, count in out.table_counts.items() for _ in range(count)]


GIVEN = "당사가 특수관계자에게 제공한 지급보증 내역은 다음과 같습니다.\n(단위 : 백만원)\n"
G_HEAD = "|피보증처|채권자|보증금액|보증기간|"


def guarantee(*rows, before=GIVEN, header=G_HEAD, **kwargs):
    return run(before + table(header, *rows), **kwargs)


# ----- version, dictionary
def test_rules_version_must_match_the_code(tmp_path):
    raw = yaml.safe_load(r.RULES_CONFIG.read_text(encoding="utf-8"))
    assert r.load_rulebook().rules_version == r.RULES_VERSION == raw["rules_version"]
    raw["rules_version"] = "rules-9.9.9"
    path = tmp_path / "rules.yaml"
    path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValidationError, match="RULES_VERSION"):
        r.load_rulebook(path)


def test_a_name_belongs_to_one_category(tmp_path):
    raw = yaml.safe_load(r.RULES_CONFIG.read_text(encoding="utf-8"))
    raw["ambiguous"]["피보증처"] = {"roles": ["OBJECT"]}
    path = tmp_path / "rules.yaml"
    path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValidationError, match="one category"):
        r.load_rulebook(path)


@pytest.mark.parametrize("name", ["법인명", "회사명", "기업명", "특수관계자명", "특수관계자", "성명", "금융기관"])
def test_names_the_canvas_calls_ambiguous(name):
    assert name in r.load_rulebook().ambiguous


# ----- tables (T-104 2.1, 2.2)
def test_header_name_and_candidates():
    assert r.header_name(" 보증 금액(주1) [천원] ※*") == "보증금액"
    text = table("|구분|금액|\n|구분|당기|\n|구분|주석|\n|네째|줄|", "|가|1,000|")
    assert [row[1] for row in r.header_candidates(r.split_tables(text)[0])] == ["금액", "당기", "주석"]
    assert r.header_candidates(r.split_tables(table("|가|1,000|", "|나|2|"))[0]) == []


def test_unit_table_above_belongs_to_the_next_table():
    text = "제공한 지급보증\n" + table("|(단위 : 천원)|") + "\n" + table(G_HEAD, "|가나㈜|다라은행|5|-|")
    out = run(text)
    assert kind(out) == ["READ", "IRRELEVANT"]
    assert (one(out)["amount"], one(out)["amount_unit_raw"]) == (5.0, "천원")


# ----- R6 four classes
def test_read_guarantee_row():
    out = guarantee("|가나㈜|다라은행|1,500|2025.01.02 ~ 2026.01.01|")
    row = one(out)
    assert kind(out) == ["READ"] and not out.pending and not out.skipped_rows
    assert row == {
        "rel_type": "GUARANTEES", "subject_name": FILER, "object_name": "가나㈜", "is_anonymous": False,
        "creditor_name": "다라은행", "amount": 1500.0, "amount_unit_raw": "백만원", "currency": "KRW",
        "amount_basis": "UNSPECIFIED", "ratio_pct": None, "product": None, "enhancement_type": "채무보증",
        "start_date": "2025-01-02", "end_date": "2026-01-01", "basis_date": None,
        "evidence_text": "|가나㈜|다라은행|1,500|2025.01.02 ~ 2026.01.01|", "confidence": 1.0}
    assert (out.result.rule_version, out.result.model, out.result.prompt_version) == (r.RULES_VERSION, None, None)


@pytest.mark.parametrize("text, reason", [
    (GIVEN + table("|법인명|보증금액|", "|가나㈜|5|"), "AMBIGUOUS"),  # role unknown
    (table("|거래상대방|금액|기간|", "|가나㈜|5|-|"), "AMBIGUOUS"),  # type unknown
    (table("|1|가나㈜|", "|2|다라㈜|"), "UNSUPPORTED_SHAPE"),  # no header
    (table("|항목|내용|", "|피보증처|가나㈜|", "|보증금액|5|"), "UNSUPPORTED_SHAPE"),  # vertical
])
def test_tables_not_read_are_pending(text, reason):
    out = run(text)
    assert kind(out) == [reason] and not out.result.relations
    assert [(p.reason, p.table_index, p.chunk_id) for p in out.pending] == [(reason, 0, "c:XI.2")]


def test_ambiguous_candidate_is_recorded_but_not_read():
    out = run(GIVEN + table("|법인명|보증금액|", "|가나㈜|5|"))
    pending = out.pending[0]
    assert pending.ambiguous_names == ["법인명"] and pending.row_count == 1
    assert pending.candidate.rel_type == "GUARANTEES" and pending.candidate.counterparty_col == 0
    assert not out.result.relations


def test_irrelevant_tables_are_only_counted():
    out = run(table("|구분|당기|전기|", "|재고자산|5|6|"))
    assert kind(out) == ["IRRELEVANT"] and not out.pending and not out.skipped_rows


def test_type_outside_the_chunk_targets_is_not_made():
    text = table("|품목|주요매출처|매출액|", "|철판|가나㈜|5|")
    assert kind(run(text, "III.3", ["GUARANTEES", "CREDIT_ENHANCEMENT"])) == ["AMBIGUOUS"]


# ----- direction
def test_direction_from_the_column_name():
    out = run("당사가 제공받은 지급보증 내역은 다음과 같습니다.\n(단위 : 천원)\n"
              + table("|보증기관|보증내용|보증금액|", "|가나은행|차입금 지급보증|7|"))
    row = one(out)
    assert (row["subject_name"], row["object_name"], row["enhancement_type"]) == ("가나은행", FILER, "채무보증")


def test_title_against_the_column_name_is_ambiguous():
    out = guarantee("|가나㈜|다라은행|5|-|", before="당사가 타인으로부터 제공받은 지급보증 내역입니다.\n(단위 : 백만원)\n")
    assert kind(out) == ["AMBIGUOUS"] and not out.result.relations


def test_both_sides_in_the_table():
    out = run(GIVEN + table("|보증회사|피보증처|보증금액|", "|가나㈜|다라㈜|5|"))
    assert (one(out)["subject_name"], one(out)["object_name"]) == ("가나㈜", "다라㈜")


def test_self_reference_becomes_the_filer():
    out = run(GIVEN + table("|보증회사|피보증처|보증금액|", "|당 사|다라㈜|5|", "|가나㈜|당사(주1)|6|", "|당사 임원|다라㈜|7|"))
    first, second = out.result.relations
    assert (first["subject_name"], first["object_name"]) == (FILER, "다라㈜")
    assert (second["subject_name"], second["object_name"]) == ("가나㈜", FILER)
    assert first["evidence_text"].startswith("|당 사|") and reasons(out) == ["PERSON"]


# ----- R3-2 several names in a cell
SALES = "(단위 : 백만원)\n"
S_HEAD = "|품목|주요매출처|매출액|비중|"


def test_sales_customers_are_split_at_every_comma():
    out = run(SALES + table(S_HEAD, "|철판|가나전자, 다라건설|500|12.5%|"), "II.4")
    rows = out.result.relations
    assert [row["object_name"] for row in rows] == ["가나전자", "다라건설"]
    assert all(row["amount"] is None and row["ratio_pct"] is None and row["product"] == "철판" for row in rows)
    assert {row["subject_name"] for row in rows} == {FILER} and not out.skipped_rows


@pytest.mark.parametrize("name", ["ABC Co., Ltd.", "ABC Sales, Inc.", "ABC(서울, 부산)", "ABC ASSET NV/SA"])
def test_commas_that_do_not_separate_names(name):
    out = run(SALES + table(S_HEAD, f"|철판|{name}|500|12.5%|"), "II.4")
    row = one(out)
    assert (row["object_name"], row["amount"], row["ratio_pct"]) == (name, 500.0, 12.5)


@pytest.mark.parametrize("cell", ["가나전자, 다라건설", "㈜가나다라㈜"])
def test_unsplittable_names_outside_the_sales_table(cell):
    out = guarantee(f"|{cell}|다라은행|5|-|")
    assert not out.result.relations and reasons(out) == ["MULTI_NAME_UNSPLIT"]


def test_joined_names_are_skipped_in_the_sales_table_too():
    out = run(SALES + table(S_HEAD, "|철판|㈜가나다라㈜|500|1%|"), "II.4")
    assert not out.result.relations and reasons(out) == ["MULTI_NAME_UNSPLIT"]


def test_names_with_company_forms_are_split_anywhere():
    out = guarantee("|㈜가나, 다라 주식회사|마바은행|5|-|")
    assert [row["object_name"] for row in out.result.relations] == ["㈜가나", "다라 주식회사"]
    assert all(row["amount"] is None for row in out.result.relations)
    assert out.blanked_values["amount_combined"] == 1


def test_others_after_a_name_empty_the_amount():
    row = one(guarantee("|가나㈜ 외 3개사|다라은행|5|-|"))
    assert row["object_name"] == "가나㈜" and row["amount"] is None


# ----- skipped rows
@pytest.mark.parametrize("line, reason", [
    ("|합 계|-|5|-|", "TOTAL"), ("|소계|-|5|-|", "TOTAL"), ("|||||", "BLANK_ROW"),
    ("|-|다라은행|5|-|", "BLANK_PARTY"), ("|가나㈜|다라은행|-|-|", "TERMINATED"), ("|가나㈜|다라은행|0|-|", "TERMINATED"),
    ("|고객|다라은행|5|-|", "UNIDENTIFIED_NAME"), ("|임직원|다라은행|5|-|", "PERSON"),
    ("|피보증처|채권자|보증금액|보증기간|", "REPEATED_HEADER")])
def test_skipped_rows(line, reason):
    out = guarantee("|나다㈜|다라은행|9|-|", line)
    assert one(out)["object_name"] == "나다㈜"
    assert out.skipped_rows == [{"chunk_id": "c:XI.2", "table_index": 0, "row_index": 2, "reason": reason}]


def test_a_merged_note_is_not_a_company():
    out = run(GIVEN + table("|사업지역|종류|피보증처|신용보강종류|보증금액|",
                            "|가시|본PF|가나㈜|자금보충|5|", "|가시|" + "책임준공 미이행시 채무인수|" * 4))
    assert one(out)["object_name"] == "가나㈜" and reasons(out) == ["SECTION_ROW"]


@pytest.mark.parametrize("name", ["기타", "Other", "대리점 및 특약점", "제조회사", "조선 산업"])
def test_customer_groups_are_not_companies(name):
    out = run(SALES + table(S_HEAD, f"|철판|{name}|500|1%|"), "II.4")
    assert not out.result.relations and reasons(out) == ["UNIDENTIFIED_NAME"]


@pytest.mark.parametrize("name", ["A사", "고객1"])
def test_distinguishable_anonymous_customer(name):
    row = one(run(SALES + table(S_HEAD, f"|철판|{name}|500|1%|"), "II.4"))
    assert row["object_name"] == name and row["is_anonymous"] is True


@pytest.mark.parametrize("what", ["계약이행보증", "하자보수보증", "입찰보증", "인허가보증", "주택분양보증"])
def test_performance_guarantees_are_not_made(what):
    out = run(GIVEN + table("|피보증처|보증내용|보증금액|", f"|가나㈜|{what}|5|"))
    assert not out.result.relations and reasons(out) == ["PERFORMANCE_GUARANTEE"]


# ----- enhancement types
@pytest.mark.parametrize("what, expected", [
    ("자금보충", [("CREDIT_ENHANCEMENT", "자금보충")]), ("연대보증", [("GUARANTEES", "채무보증")]),
    ("채무인수, 자금보충", [("CREDIT_ENHANCEMENT", "채무인수"), ("CREDIT_ENHANCEMENT", "자금보충")]),
    ("책임준공 미이행시 채무인수", [("CREDIT_ENHANCEMENT", "채무인수"), ("CREDIT_ENHANCEMENT", "책임준공")])])
def test_type_follows_the_kind_of_each_row(what, expected):
    out = run(GIVEN + table("|피보증처|신용보강종류|보증금액|", f"|가나㈜|{what}|5|"))
    assert [(row["rel_type"], row["enhancement_type"]) for row in out.result.relations] == expected


def test_unknown_enhancement_is_skipped():
    out = run(GIVEN + table("|피보증처|신용보강종류|보증금액|", "|가나㈜|기타|5|"))
    assert not out.result.relations and reasons(out) == ["UNKNOWN_GUARANTEE_KIND"]


# ----- amounts and units
def test_closing_guarantee_amount_before_the_limit():
    out = run(GIVEN + table("|피보증처|보증한도|보증금액|보증금액|\n|피보증처|보증한도|전기말|당기말|",
                            "|가나㈜|90|70|80|", "|다라㈜|90|70|-|"))
    assert (one(out)["amount"], one(out)["amount_basis"]) == (80.0, "UNSPECIFIED")
    assert reasons(out) == ["TERMINATED"]


def test_limit_is_used_when_there_is_no_guarantee_amount():
    out = run(GIVEN + table("|피보증처|보증한도|보증금액|", "|가나㈜|90|-|"))
    assert (one(out)["amount"], one(out)["amount_basis"]) == (90.0, "LIMIT")


def test_loan_balance_is_never_the_amount():
    row = one(run(GIVEN + table("|피보증처|보증내용|대출잔액|", "|가나㈜|지급보증|5|")))
    assert row["amount"] is None


@pytest.mark.parametrize("before, header, cell, expected, reason", [
    ("제공한 지급보증\n", "보증금액", "5", None, "amount_unit_missing"),
    ("제공한 지급보증\n(단위 : 천원, 천USD)\n", "보증금액", "5", None, "amount_unit_several"),
    ("제공한 지급보증\n(단위 : 만냥원)\n", "보증금액", "5", None, "amount_unit_unknown"),
    ("제공한 지급보증\n(단위 : 백만원)\n", "보증금액", "약 5 정도", None, "amount_unreadable"),
    ("제공한 지급보증\n(단위 : 백만원)\n", "보증금액(천원)", "5", (5.0, "천원", "KRW"), None),
    ("제공한 지급보증\n(외화단위 : USD)\n", "보증금액", "5", (5.0, "USD", "USD"), None),
    ("제공한 지급보증\n(단위 : 외화단위)\n", "보증금액", "USD 5,000", (5000.0, "USD", "USD"), None)])
def test_units_are_never_guessed(before, header, cell, expected, reason):
    out = run(before + table(f"|피보증처|채권자|{header}|", f"|가나㈜|다라은행|{cell}|"))
    row = one(out)
    assert (row["amount"], row["amount_unit_raw"], row["currency"]) == (expected or (None, None, None))
    assert out.blanked_values == ({reason: 1} if reason else {})


@pytest.mark.parametrize("cell, dates", [
    ("2025-01-02 ~ 2026-01-01", ("2025-01-02", "2026-01-01")), ("25.01.02~26.01.01", ("2025-01-02", "2026-01-01")),
    ("착공일 ~ 2026.01.01", (None, "2026-01-01")), ("2026.01.01 ~ 2025.01.01", (None, None)),
    ("2025.13.40 ~ 2026.01.01", (None, "2026-01-01")), ("약 30개월", (None, None))])
def test_periods(cell, dates):
    out = guarantee(f"|가나㈜|다라은행|5|{cell}|")
    assert (one(out)["start_date"], one(out)["end_date"]) == dates
    assert out.blanked_values or None not in dates


def test_ratio_out_of_range_is_emptied():
    out = run(SALES + table(S_HEAD, "|철판|가나㈜|500|130%|"), "II.4")
    assert one(out)["ratio_pct"] is None and one(out)["amount"] == 500.0
    assert out.blanked_values == {"ratio_unreadable": 1}


# ----- R9 supply contracts
def test_order_backlog_makes_no_supply_relation():
    text = SALES + table("|발주처|공사명|기본도급액|완성공사액|계약잔액|", "|가나㈜|다리 공사|50|20|30|")
    out = run(text, "II.4")
    assert not out.result.relations and reasons(out) == ["ORDER_BACKLOG"]


XI1 = "|신고일자|계약내역|계약금액총액|판매·공급금액|판매·공급금액|\n|신고일자|계약내역|계약금액총액|당기|누적|"


def contract(amount):
    return (f"|2025.01.02|1) 계약명 : 다리 공사 2) 계약상대방 : 가나 주식회사 3) 계약기간 : 2025-01-02 ~ 2026-01-01|900|{amount}|400|")


def test_disclosed_contract_uses_the_current_amount_and_labels():
    row = one(run("(단위 : 백만원)\n" + table(XI1, contract("300")), "XI.1"))
    assert (row["rel_type"], row["subject_name"], row["object_name"]) == ("SUPPLIES_TO", FILER, "가나 주식회사")
    assert (row["amount"], row["product"], row["start_date"], row["end_date"]) == (
        300.0, "다리 공사", "2025-01-02", "2026-01-01")


@pytest.mark.parametrize("amount", ["-", "0", ""])
def test_contract_without_a_current_amount_is_not_made(amount):
    out = run("(단위 : 백만원)\n" + table(XI1, contract(amount)), "XI.1")
    assert not out.result.relations and reasons(out) == ["NO_CURRENT_AMOUNT"]


@pytest.mark.parametrize("cell, product, end", [
    ("계약명 : 창고 공사(5001)계약상대방 : 가나 주식회사 계약기간 : 2025-01-02 ~ 2026-01-014) 계약일자 : 2024-12-01",
     "창고 공사(5001)", "2026-01-01"),
    ("창고 공사 - 계약상대방 : 가나 주식회사 - 계약기간 : 2025-01-02 ~ 2026-01-01", "창고 공사", "2026-01-01")])
def test_labels_inside_one_cell(cell, product, end):
    row = one(run("(단위 : 백만원)\n" + table(XI1, f"|2025.01.02|{cell}|900|300|400|"), "XI.1"))
    assert (row["object_name"], row["product"], row["end_date"]) == ("가나 주식회사", product, end)


def test_purchases_make_the_supplier_the_subject():
    row = one(run(SALES + table("|품목|주요매입처|매입액|", "|철광석|가나㈜|5|"), "II.3"))
    assert (row["subject_name"], row["object_name"], row["product"]) == ("가나㈜", FILER, "철광석")


# ----- interface
def test_read_rows_works_from_a_reading_alone():
    text = GIVEN + table("|법인명|보증금액|", "|가나㈜|5|")
    reading = r.ColumnReading(rel_type="GUARANTEES", counterparty_col=0, counterparty_role="OBJECT",
                              attr_cols={"amount": 1})
    rows = r.read_rows(chunk(text), 0, reading, filer_name=FILER)
    assert [(row["object_name"], row["amount"]) for row in rows] == [("가나㈜", 5.0)]


@pytest.mark.parametrize("change", [{"counterparty_col": 9}, {"other_party_col": -1}, {"attr_cols": {"amount": 2}}])
def test_columns_outside_the_table_are_errors(change):
    base = {"rel_type": "GUARANTEES", "counterparty_col": 0, "counterparty_role": "OBJECT"}
    text = GIVEN + table("|법인명|보증금액|", "|가나㈜|5|")
    with pytest.raises(ValueError):
        r.read_rows(chunk(text), 0, r.ColumnReading(**base | change), filer_name=FILER)
    with pytest.raises(ValueError):
        r.read_rows(chunk(text), 1, r.ColumnReading(**base), filer_name=FILER)


def test_evidence_is_the_source_line():
    text = GIVEN + table(G_HEAD, "|가나㈜ |다라은행| 5 |-|")
    row = one(run(text))
    assert row["evidence_text"] == "|가나㈜ |다라은행| 5 |-|" and row["evidence_text"] in text


def test_a_row_of_dashes_is_a_blank_row():
    """R17: the rows before and after it are read."""
    text = GIVEN + table(G_HEAD, "|가나㈜|다라은행|5|-|", "|마바㈜|다라은행|6|-|", "|-|-|-|-|", "|사아㈜|다라은행|7|-|")
    out = run(text)
    assert [len(t.rows) for t in r.split_tables(text)] == [5]
    assert [row["object_name"] for row in out.result.relations] == ["가나㈜", "마바㈜", "사아㈜"]
    assert reasons(out) == ["BLANK_ROW"]


def test_ruler_with_colons():
    assert len(r.split_tables("|가|나|\n|:---|---:|\n|1|2|")) == 1
    assert not r.split_tables("|가|나|\n|--|--|\n|1|2|")


# ----- R14 the company on the other side (canvas 2.8 1)
SELL = "(단위 : %)\n" + table("|주요매출처|매출 비중|", "|가나㈜|10|")
DEBT = "(단위 : 백만원)\n" + table(G_HEAD, "|가나㈜|다라은행|5|-|")


def owner(text, section="II.4", before=(), after=()):
    """The other side of the first table of a chunk, given the other chunks of its section."""
    parts = [chunk(part, section).model_copy(update={"chunk_id": f"c:{i}"})
             for i, part in enumerate([*before, text, *after])]
    out = r.extract_rules(parts[len(before)], filer_name=FILER, section_chunks=parts)
    names = {name for row in out.result.relations for name in (row["subject_name"], row["object_name"])}
    names -= {"가나㈜"}
    if not names:
        notes = [p.note for p in out.pending if p.note]
        assert len(notes) == 1 and out.table_counts["READ"] == 0
        return notes[0]
    assert all(p.note is None for p in out.pending)
    return names.pop()


@pytest.mark.parametrize("heading", [
    "[마바 유한공사]", "【㈜마바】", "<마바㈜>", "□ 마바 주식회사", "ㅇ Maba Co., Ltd.", "[Maba America, Inc.]"])
def test_company_heading_names_the_other_side(heading):
    name = heading.strip("[]【】<>□ㅇ ")
    assert owner(f"{heading}\n1) 주요 매출처\n{SELL}") == name
    assert owner(f"{heading} 1) 판매경로 ① 직판 ② 대리점 2) 판매전략 ① 확대 3) 주요 매출처\n{SELL}") == name


def test_numbered_heading_is_a_heading_only_if_it_is_a_company_name():
    assert owner(f"1) 가상전자㈜\n가. 매출처\n{SELL}\n2) 마바㈜ (종속기업)") == FILER
    assert owner(f"2) 마바㈜ (종속기업)\n가. 매출처\n{SELL}") == "마바㈜"
    assert owner(f"[마바㈜]\n1) 주요 매출처\n{SELL}") == "마바㈜"
    assert owner(f"[마바㈜]\n1) 다라㈜의 매출처\n{SELL}") == "OWNER_UNCLEAR: 앞 문장 다라㈜"  # canvas 2.9


def test_company_heading_when_the_named_side_is_the_buyer():
    text = "[마바㈜]\n(단위 : 백만원)\n" + table("|품목|주요매입처|매입액|", "|철광석|가나㈜|5|")
    assert owner(text, "II.3") == "마바㈜"


@pytest.mark.parametrize("heading, shown", [
    ("[마바전선]", "마바전선"), ("□ 전선사업부문", "전선사업부문"), ("[수출 제품]", "수출 제품"),
    ("[㈜마바 매출 현황]", "㈜마바 매출 현황"), ("[㈜마바, 사아㈜]", "㈜마바, 사아㈜"), ("[고객 AS]", "고객 AS")])
def test_heading_without_a_single_company_name(heading, shown):
    text = f"[다라㈜]\n1) 매출처\n{table('|구분|비고|', '|가|나|')}\n{heading}\n1) 주요 매출처\n{SELL}"
    assert owner(text) == f"OWNER_UNCLEAR: {shown}"


def test_heading_is_carried_over_from_the_previous_chunk():
    assert owner(f"나. 진행 현황\n{SELL}", before=["[마바㈜]\n가. 공시"]) == "마바㈜"
    assert owner(SELL, before=["[마바㈜]"]) == "마바㈜"
    assert owner(f"나. 진행 현황\n{SELL}", before=["가. 공시\n[마바㈜]"]) == "OWNER_UNCLEAR: 마바㈜"


@pytest.mark.parametrize("sign", ["[마바㈜]", "나. 종속회사의 매출", "□ 주요 자회사 현황", "[종속 기업]"])
def test_a_sign_of_other_companies_counts_wherever_it_is(sign):
    assert owner(f"1) 주요 매출처\n{SELL}\n{sign}") == "OWNER_UNCLEAR: 없음"
    assert owner(f"1) 주요 매출처\n{SELL}", after=[sign]) == "OWNER_UNCLEAR: 없음"
    assert owner(f"1) 주요 매출처\n{SELL}") == FILER


def test_words_in_running_text_or_tables_are_no_sign():
    long = "□ 당사와 종속회사는 여러 나라에서 전선과 통신선을 만들어 파는 사업을 하고 있으며 매출이 늘고 있습니다"
    assert owner(f"당사는 자회사인 마바㈜와 함께 판다.\n{long}\n1) 매출처\n{SELL}\n끝\n"
                 + table("|[마바㈜]|비고|", "|가|나|")) == FILER


def test_heading_ends_when_an_earlier_numbering_goes_on():
    assert owner(f"(2) 종속기업\n[마바㈜]\n(3) 주요 매출처\n{SELL}") == "OWNER_UNCLEAR: 마바㈜"
    assert owner(f"[마바㈜]\n(1) 경로\n(2) 주요 매출처\n{SELL}") == "마바㈜"


@pytest.mark.parametrize("text, expected", [
    ("(1) 종속기업 현황\n(2) 당사가 제공한 지급보증 내역\n", FILER),
    ("(1) 종속기업 현황\n(2) 지배기업이 제공한 지급보증 내역\n", FILER),
    ("(1) 종속기업 현황\n(2) 다른 회사에 제공한 지급보증 내역\n", "OWNER_UNCLEAR: 없음"),
    ("[가상전자㈜]\n(1) 종속기업에 제공한 지급보증 내역\n", FILER),
    ("[가상전자㈜]\n(1) 당사가 종속기업에 제공한 지급보증 내역\n", FILER),
    ("[마바㈜]\n(1) 당사가 제공한 지급보증 내역\n", "OWNER_UNCLEAR: 마바㈜"),
    ("(1) 종속기업 현황\n[마바전선]\n당사가 제공한 지급보증 내역\n", "OWNER_UNCLEAR: 마바전선"),
    ("(2) 종속기업 현황\n[마바㈜]\n(3) 당사가 제공한 지급보증 내역\n", FILER)])
def test_self_reference_in_the_table_title(text, expected):
    assert owner(text + DEBT, "XI.2") == expected


def test_section_chunks_must_belong_together():
    here = chunk(SELL, "II.4")
    with pytest.raises(ValueError):
        r.extract_rules(here, filer_name=FILER, section_chunks=[])
    with pytest.raises(ValueError):
        r.extract_rules(here, filer_name=FILER, section_chunks=[here, chunk(SELL, "II.3")])


def test_read_rows_takes_the_other_side():
    reading = r.ColumnReading(rel_type="GUARANTEES", counterparty_col=0, counterparty_role="OBJECT")
    rows = r.read_rows(chunk(DEBT), 0, reading, filer_name=FILER, other_party_name="마바㈜")
    assert [row["subject_name"] for row in rows] == ["마바㈜"]


# ----- R18 "당사" in a cell, drawn amounts, names joined by a slash
BOTH = table("|보증회사|피보증처|보증금액|", "|당사|가나㈜|5|", "|다라㈜|가나㈜|6|")


@pytest.mark.parametrize("before, kept", [
    ("", [FILER, "다라㈜"]), ("(1) 종속기업 현황\n(2) 당사가 제공한 지급보증\n", [FILER, "다라㈜"]),
    ("[마바㈜]\n(1) 지급보증\n", ["다라㈜"]), ("(1) 종속기업 현황\n(2) 지급보증\n", ["다라㈜"]),
    ("[마바㈜]\n(1) 당사가 제공한 지급보증\n", ["다라㈜"])])
def test_self_reference_in_a_cell(before, kept):
    out = run(before + "(단위 : 백만원)\n" + BOTH)
    assert [row["subject_name"] for row in out.result.relations] == kept
    assert reasons(out) == ([] if FILER in kept else ["SELF_NAME_UNCLEAR"])


def test_self_reference_under_a_subsidiary_heading_with_one_company_column():
    out = run("[마바㈜]\n(단위 : 백만원)\n" + table(G_HEAD, "|당사|다라은행|5|-|", "|가나㈜|다라은행|6|-|"))
    assert (one(out)["subject_name"], one(out)["object_name"]) == ("마바㈜", "가나㈜")
    assert reasons(out) == ["SELF_NAME_UNCLEAR"]


@pytest.mark.parametrize("name", ["당사", "가상전자 주식회사"])
def test_the_filer_on_both_sides(name):
    out = guarantee(f"|{name}|다라은행|5|-|")
    assert not out.result.relations and reasons(out) == ["SELF_PAIR"]


TAKEN = "당사가 제공받은 지급보증 내역은 다음과 같습니다.\n(단위 : 백만원)\n"


def test_drawn_amount_of_a_received_guarantee():
    row = one(run(TAKEN + table("|보증기관|보증내용|실행금액|", "|가나은행|차입금 지급보증|7|")))
    assert (row["amount"], row["amount_basis"]) == (7.0, "UNSPECIFIED")
    row = one(run(TAKEN + table("|보증기관|보증내용|한도|실행금액|", "|가나은행|차입금 지급보증|9|7|")))
    assert (row["amount"], row["amount_basis"]) == (9.0, "LIMIT")


def test_drawn_amount_of_a_given_guarantee_is_not_used():
    assert one(run(GIVEN + table("|피보증처|보증내용|실행금액|", "|가나㈜|지급보증|7|")))["amount"] is None


def test_drawn_amount_alone_does_not_decide_the_type():
    assert kind(run(TAKEN + table("|제공자|실행금액|", "|가나은행|7|"))) == ["AMBIGUOUS"]


@pytest.mark.parametrize("name, made", [("대리점/특약점", 0), ("조선회사/가나", 1), ("가나/다라", 1)])
def test_names_joined_by_a_slash(name, made):
    out = run(SALES + table(S_HEAD, f"|철판|{name}|500|1%|"), "II.4")
    assert len(out.result.relations) == made


# ----- R16 kinds of guarantee
KIND = "|피보증처|보증내용|보증금액|"


@pytest.mark.parametrize("what", ["Performance Bond", "Advance Payment Bond", "P-Bond", "품질보증", "기타"])
def test_unknown_kind_is_skipped(what):
    out = run(GIVEN + table(KIND, f"|가나㈜|{what}|5|"))
    assert not out.result.relations and reasons(out) == ["UNKNOWN_GUARANTEE_KIND"]


@pytest.mark.parametrize("what", ["하도대", "건기대", "임대보증금보증", "Stand by LC", "운전자금대출", "공탁보증", "연대보증"])
def test_duty_to_pay_is_a_debt_guarantee(what):
    out = run(GIVEN + table(KIND, f"|가나㈜|{what}|5|"))
    assert one(out)["enhancement_type"] == "채무보증" and out.guarantee_kind_unstated == 0


@pytest.mark.parametrize("what", ["-", "", "보증", "보증제공"])
def test_blank_kind_is_counted(what):
    out = run(GIVEN + table(KIND, f"|가나㈜|{what}|5|"))
    assert one(out)["enhancement_type"] == "채무보증" and out.guarantee_kind_unstated == 1


def test_no_kind_column():
    out = guarantee("|가나㈜|다라은행|5|-|")
    assert one(out)["enhancement_type"] == "채무보증" and out.guarantee_kind_unstated == 1
    out = guarantee("|가나㈜|다라은행|5|-|", before="당사가 제공한 이행보증 내역입니다.\n(단위 : 백만원)\n")
    assert not out.result.relations and reasons(out) == ["PERFORMANCE_GUARANTEE"]
    out = guarantee("|가나㈜|하자보증|5|-|", header="|피보증처|구분|보증금액|보증기간|")
    assert not out.result.relations and reasons(out) == ["PERFORMANCE_GUARANTEE"]
    assert out.guarantee_kind_unstated == 0


def test_loan_named_beside_an_enhancement_is_not_a_second_kind():
    out = run(GIVEN + table("|피보증처|신용보강종류|보증금액|", "|가나㈜|자금보충(유동화대출)|5|"))
    assert one(out)["enhancement_type"] == "자금보충"


def test_every_duty_word_has_a_written_reason():
    lines = r.RULES_CONFIG.read_text(encoding="utf-8").splitlines()
    start = lines.index("payment_words:") + 1
    words = lines[start:start + len(r.load_rulebook().payment_words)]
    assert all(line.startswith("  - ") and line.partition("  # ")[2].strip() for line in words)


# ----- R20 another company in the text right above the table
UNCLEAR = "OWNER_UNCLEAR: 앞 문장 "


@pytest.mark.parametrize("text, expected", [
    # another company is the subject, with or without a word for the filer
    ("㈜가나가 제공한 지급보증 내역은 다음과 같습니다.", UNCLEAR + "㈜가나"),
    ("(주)가나는 당사를 위하여 지급보증을 제공하고 있습니다.", UNCLEAR + "㈜가나"),
    ("당기말 현재 연결실체의 종속기업인 가나 주식회사가 제공한 지급보증 내역", UNCLEAR + "가나 주식회사"),
    ("㈜가나(종속기업)에서 제공한 지급보증 내역", UNCLEAR + "㈜가나(종속기업)"),
    ("Gana Trading Co., Ltd.가 제공한 지급보증 내역", UNCLEAR + "Gana Trading Co., Ltd"),
    ("당사와 ㈜가나 및 ㈜다라은행이 제공한 지급보증 내역", UNCLEAR + "㈜다라은행"),
    ("가. 당사 현황 나. ㈜가나가 제공한 지급보증 내역", UNCLEAR + "㈜가나"),
    ("㈜가나가 제공한 지급보증 내역은 다음과 같습니다.\n<당기>", UNCLEAR + "㈜가나"),
    # no subject, and nothing that stands for the filer
    ("㈜가나에 제공한 지급보증 내역", UNCLEAR + "㈜가나"),
    ("□ 가나㈜ 지급보증 현황", UNCLEAR + "가나㈜"),
    # no subject, but the filer is there
    ("당사가 ㈜가나를 위하여 제공한 지급보증 내역", FILER),
    ("연결실체가 가나 주식회사에게 제공한 지급보증 내역", FILER),
    ("가상전자㈜가 ㈜가나에게 제공한 지급보증 내역", FILER),
    ("가상전자는 ㈜가나를 위하여 지급보증을 제공하고 있습니다.", FILER),
    # no other company
    ("㈜가상전자가 제공한 지급보증 내역", FILER), ("가상전자 주식회사는 지급보증을 제공하고 있습니다.", FILER),
    ("종속기업에 제공한 지급보증 내역", FILER), ("", FILER),
    # an earlier item is about something else
    ("가. ㈜가나가 제공한 지급보증 나. 제공한 지급보증 내역", FILER)])
def test_another_company_in_the_sentence_above(text, expected):
    assert owner(f"{text}\n{DEBT}", "XI.2") == expected


def test_a_name_that_only_starts_like_the_filer_is_another_company():
    assert owner(f"㈜가상전자서비스가 제공한 지급보증 내역\n{DEBT}", "XI.2") == UNCLEAR + "㈜가상전자서비스"


SAID = "㈜가나가 제공한 지급보증 내역은 다음과 같습니다.\n"
FIRST = table("|구분|비고|", "|1|-|") + "\n"


def test_text_further_up_is_used_when_nothing_is_written_above_the_table():
    assert owner(SAID + FIRST + DEBT, "XI.2") == UNCLEAR + "㈜가나"
    assert owner(SAID + FIRST + "<전기>\n" + DEBT, "XI.2") == UNCLEAR + "㈜가나"
    assert owner(DEBT, "XI.2", before=[SAID]) == UNCLEAR + "㈜가나"
    assert owner(DEBT, "XI.2", before=[SAID + FIRST]) == UNCLEAR + "㈜가나"
    assert owner(SAID + FIRST + "당사가 제공한 지급보증 내역\n" + DEBT, "XI.2") == FILER
    assert owner(DEBT, "XI.2", after=[SAID]) == FILER


def test_text_further_up_never_gives_direction_unit_or_kind():
    said = "당사가 제공받은 이행보증 내역은 다음과 같습니다.\n(단위 : 백만원)\n"
    out = run(said + FIRST + table(G_HEAD, "|가나㈜|다라은행|5|-|"))
    row = one(out)  # the title alone would make it AMBIGUOUS or a performance guarantee
    assert (row["subject_name"], row["enhancement_type"], row["amount"]) == (FILER, "채무보증", None)
    assert out.blanked_values == {"amount_unit_missing": 1}


@pytest.mark.parametrize("text", [
    "[㈜가나]\n", "[㈜가나]\n㈜가나가 제공한 지급보증 내역\n", "1) ㈜가나\n㈜가나는 지급보증을 제공하고 있습니다.\n",
    "㈜다라가 제공한 지급보증 내역\n[㈜가나]\n", "㈜다라가 제공한 지급보증 내역\n" + FIRST + "[㈜가나]\n"])
def test_tables_under_a_company_heading_stay_with_that_company(text):
    assert owner(text + DEBT, "XI.2") in {"㈜가나"}


def test_another_company_under_a_company_heading():
    assert owner("[㈜가나]\n㈜다라가 제공한 지급보증 내역\n" + DEBT, "XI.2") == UNCLEAR + "㈜다라"


def test_another_company_above_a_table_with_both_sides():
    out = run(SAID + "(단위 : 백만원)\n" + BOTH)
    assert [row["subject_name"] for row in out.result.relations] == ["다라㈜"]
    assert reasons(out) == ["SELF_NAME_UNCLEAR"] and not out.pending


# ----- R21 blank kinds of credit enhancement, disclosures that are not supply contracts
@pytest.mark.parametrize("what", ["-", "", "보증"])
def test_blank_kind_in_an_enhancement_table_is_not_a_debt_guarantee(what):
    out = run(GIVEN + table("|피보증처|신용보강종류|보증금액|비고|", f"|가나㈜|{what}|5|-|", f"|다라㈜|{what}|6|자금보충|"))
    assert (one(out)["object_name"], one(out)["enhancement_type"]) == ("다라㈜", "자금보충")
    assert reasons(out) == ["UNKNOWN_GUARANTEE_KIND"]


@pytest.mark.parametrize("what, made", [
    ("우선협상대상자 선정", 0), ("기본 협약 체결", 0), ("소송 등의 제기", 0), ("신규 시설투자", 0), ("타인에 대한 채무보증 결정", 0),
    ("단일판매ㆍ공급계약 체결", 1), ("소송 관련 단일판매ㆍ공급계약 정정", 1), ("철도 차량 납품", 1)])
def test_disclosures_other_than_supply_contracts(what, made):
    text = "(단위 : 백만원)\n" + table("|제목|계약상대방|매출액|", f"|{what}|가나㈜|5|")
    out = run(text, "XI.1")
    assert len(out.result.relations) == made and reasons(out) == ([] if made else ["NOT_SUPPLY_CONTRACT"])
    assert len(run(text, "X").result.relations) == 1  # only in XI.1


def test_not_supply_words_in_a_company_name_do_not_count():
    text = "(단위 : 백만원)\n" + table("|계약명|계약상대방|매출액|", "|철판 납품|소송금융㈜|5|")
    assert one(run(text, "XI.1"))["object_name"] == "소송금융㈜"
