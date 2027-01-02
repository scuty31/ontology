"""T-125: units, currencies, brackets, footnotes and periods read by the rules. All tables and names are made up."""
import pytest

from kgraph.extract import rules as r
from kgraph.extract.postprocess import load_policy
from tests.extract.test_rules import FILER, GIVEN, chunk, kind, one, reasons, run, table

TITLE = "당사가 특수관계자에게 제공한 지급보증 내역은 다음과 같습니다.\n"
BLANK = (None, None, None)


def money(row):
    return row["amount"], row["amount_unit_raw"], row["currency"]


def amounts(out):
    return [money(row) for row in out.result.relations]


def coded(unit, *rows, before=TITLE):
    """A table with a currency column; each row is (currency, amount)."""
    body = [f"|가나㈜|{code}|{amount}|" for code, amount in rows]
    return amounts(run(f"{before}{unit}\n" + table("|피보증처|통화|보증금액|", *body)))


def in_cell(unit, *cells):
    return amounts(run(f"{TITLE}{unit}\n" + table("|피보증처|보증금액|", *(f"|가나㈜|{cell}|" for cell in cells))))


# ----- A. unit table at the end of the previous chunk
OPEN = table("|피보증처|보증금액|", "|가나㈜|5|")
NOTE = "|(단위 : 백만원)|\n|---|"


def after(previous, text=OPEN, **change):
    first = chunk(previous).model_copy(update={"chunk_id": "a", **change})
    second = chunk(text).model_copy(update={"chunk_id": "b"})
    return r.extract_rules(second, filer_name=FILER, section_chunks=[first, second])


@pytest.mark.parametrize("previous", [
    NOTE, "앞 글\n" + NOTE + "\n", "|(기준일 : 2025.12.31)|(단위 : 백만원)|\n|---|---|", "|제목|\n|---|\n|(단위 : 백만원)|"])
def test_a_unit_table_that_ends_the_previous_chunk(previous):
    assert money(one(after(previous))) == (5.0, "백만원", "KRW")


@pytest.mark.parametrize("previous", [
    NOTE + "\n뒤에 글이 있다.", "(단위 : 백만원)", "|(단위 : 백만원)|\n|---|\n|가|\n|나|", "|비고|\n|---|\n|없음|",
    NOTE + "\n글\n|비고|\n|---|"])
def test_a_other_endings_give_no_unit(previous):
    assert money(one(after(previous))) == BLANK


def test_a_only_the_chunk_right_before_and_only_the_first_table():
    parts = [chunk(text).model_copy(update={"chunk_id": name}) for name, text in (
        ("a", NOTE), ("b", "가운데 글"), ("c", OPEN), ("d", NOTE), ("e", f"표 위의 글\n{OPEN}"), ("f", NOTE),
        ("g", f"{OPEN}\n글\n{OPEN}"))]
    got = {item.chunk_id: amounts(r.extract_rules(item, filer_name=FILER, section_chunks=parts)) for item in parts}
    assert got["c"] == got["e"] == [BLANK]
    assert got["g"] == [(5.0, "백만원", "KRW"), BLANK]


def test_a_a_chunk_of_another_section_is_refused_and_never_used():
    first, second = chunk(NOTE, "X"), chunk(OPEN)
    with pytest.raises(ValueError):
        r.extract_rules(second, filer_name=FILER, section_chunks=[first, second])
    assert r._unit_note_before([first, second], second, r.split_tables(OPEN)) == []
    same = first.model_copy(update={"section_id": second.section_id})
    assert r._unit_note_before([same, second], second, r.split_tables(OPEN)) == ["(단위 : 백만원)"]


@pytest.mark.parametrize("header, expected", [
    ("보증금액(천원)", (5.0, "천원", "KRW")), ("보증금액(단위: 억원)", (5.0, "억원", "KRW"))])
def test_a_the_unit_of_the_table_itself_comes_first(header, expected):
    assert money(one(after(NOTE, table(f"|피보증처|{header}|", "|가나㈜|5|")))) == expected


def test_a_a_unit_column_comes_first():
    text = table("|피보증처|단위|보증금액|", "|가나㈜|천원|5|", "|다라㈜|-|6|")
    assert amounts(after(NOTE, text)) == [(5.0, "천원", "KRW"), (6.0, "백만원", "KRW")]


def test_a_several_borrowed_units_need_a_currency():
    text = table("|피보증처|통화|보증금액|", "|가나㈜|USD|5|", "|가나㈜|KRW|6|", "|가나㈜||7|")
    assert amounts(after("|(단위 : 백만원, 천USD)|\n|---|", text)) == [
        (5.0, "천USD", "USD"), (6.0, "백만원", "KRW"), BLANK]
    # F 4: a bare scale counts as a unit of the borrowed note
    assert amounts(after("|(원화단위: 백만원, 외화단위: 천단위)|\n|---|", text)) == [
        (5.0, "천USD", "USD"), (6.0, "백만원", "KRW"), BLANK]


def test_a_nothing_but_the_unit_is_taken():
    previous = "당사가 가나은행으로부터 제공받은 보증입니다.\n" + NOTE
    row = one(after(previous))
    assert (row["subject_name"], row["object_name"], row["rel_type"]) == (FILER, "가나㈜", "GUARANTEES")


def test_a_read_rows_takes_the_section():
    first = chunk(NOTE).model_copy(update={"chunk_id": "a"})
    here = chunk(OPEN).model_copy(update={"chunk_id": "b"})
    reading = r.ColumnReading(rel_type="GUARANTEES", counterparty_col=0, counterparty_role="OBJECT",
                              attr_cols={"amount": 1})
    assert money(r.read_rows(here, 0, reading, filer_name=FILER)[0]) == BLANK
    assert money(r.read_rows(here, 0, reading, filer_name=FILER, section_chunks=[first, here])[0]) == (
        5.0, "백만원", "KRW")
    with pytest.raises(ValueError):
        r.read_rows(here, 0, reading, filer_name=FILER, section_chunks=[first])


# ----- B. several units
def test_b_the_currency_of_the_row_chooses_the_unit():
    assert in_cell("(단위 : 천USD, 천EUR, 백만원)", "USD 5", "EUR 6", "7", "JPY 8") == [
        (5.0, "천USD", "USD"), (6.0, "천EUR", "EUR"), BLANK, BLANK]
    assert coded("(단위 : 천USD, 백만원)", ("USD", "5"), ("KRW", "6"), ("원", "7"), ("", "8"), ("CNY", "9")) == [
        (5.0, "천USD", "USD"), (6.0, "백만원", "KRW"), (7.0, "백만원", "KRW"), BLANK, BLANK]


@pytest.mark.parametrize("unit", ["(단위 : 천USD, 천원)", "(단위 : 천원, 천USD)", "|(단위 : 천USD, 천원)|\n|---|"])
def test_b_no_currency_means_no_amount(unit):
    """Neither the first unit nor the unit of another row is used."""
    assert in_cell(unit, "USD 5", "30,979") == [(5.0, "천USD", "USD"), BLANK]


def test_b_two_units_of_one_currency_stay_empty():
    assert in_cell("(단위 : USD, 천USD, 원)", "USD 5") == [BLANK]
    assert in_cell("(단위 : 천외화, 천USD, 원)", "USD 5") == [BLANK]


def test_b_foreign_unit_counts_for_the_currencies_of_the_policy():
    assert in_cell("(단위 : 백만원, 천외화)", "USD 5", "JPY 6") == [(5.0, "천외화", "USD"), BLANK]


def test_b_cell_and_column_disagree():
    out = run(TITLE + "(단위 : 천USD, 천EUR)\n" + table("|피보증처|통화|보증금액|", "|가나㈜|EUR|USD 5|"))
    assert amounts(out) == [BLANK] and out.blanked_values == {"amount_currency_conflict": 1}


def test_b_a_won_header_tells_the_currency():
    out = run(TITLE + "(단위 : 천USD, 백만원)\n" + table("|피보증처|보증금액|\n|피보증처|원화금액|", "|가나㈜|5|"))
    assert amounts(out) == [(5.0, "백만원", "KRW")]


# ----- C. foreign and won side by side
PAIR = "|피보증처|보증한도|보증한도|보증한도|실행금액|\n|피보증처|외화|외화|원화금액|실행금액|"


def paired(unit, *rows, header=PAIR):
    return amounts(run(f"{TITLE}{unit}\n" + table(header, *rows)))


def test_c_foreign_amount_first_then_won():
    assert paired("(단위 : 천USD, 천MYR, 천원)", "|가나㈜|USD|5|6,000|1|", "|가나㈜|MYR|7|8,000|1|", "|가나㈜|-|-|9,000|1|",
                  "|가나㈜|USD|0|9,100|1|", "|가나㈜|||9,200|1|") == [
        (5.0, "천USD", "USD"), (7.0, "천외화", "MYR"), (9000.0, "천원", "KRW"), (9100.0, "천원", "KRW"),
        (9200.0, "천원", "KRW")]


def test_c_code_inside_the_amount_cell():
    header = "|피보증처|보증한도|보증한도|\n|피보증처|외화|원화|"
    assert paired("(단위 : 천USD, 천원)", "|가나㈜|USD 5|6,000|", header=header) == [(5.0, "천USD", "USD")]


@pytest.mark.parametrize("unit, foreign", [
    ("(단위 : 천USD, 천원)", "||5|"), ("(단위 : 천USD, 천원)", "|GBP|5|"), ("(단위 : 천원)", "|USD|5|"),
    ("(단위 : 천CAD, 천원)", "|CAD|5|"), ("(단위 : 천USD, 천원)", "|USD|약 5|")])
def test_c_won_is_kept_when_currency_or_unit_is_unknown(unit, foreign):
    assert paired(unit, f"|가나㈜{foreign}6,000|1|") == [(6000.0, "천원", "KRW")]


def test_c_end_of_a_guarantee_is_judged_by_the_won_column():
    out = run(TITLE + "(단위 : 천USD, 천원)\n" + table(PAIR, "|가나㈜|USD|5|-|1|"))
    assert not out.result.relations and reasons(out) == ["TERMINATED"]


def test_c_columns_under_different_heads_are_not_a_pair():
    header = "|피보증처|실행금액|실행금액|보증한도|\n|피보증처|외화|외화|원화금액|"
    assert paired("(단위 : 천USD, 천원)", "|가나㈜|USD|5|6,000|", header=header) == [(6000.0, "천원", "KRW")]


# ----- D. bracket with the relation to the filer
@pytest.mark.parametrize("role", ["종속기업", "종속회사", "관계기업", "관계회사", "계열회사", "계열사", "자회사", "손자회사", "공동기업",
                                  "지배기업", "지배회사", "모회사", "종속 기업"])
def test_d_role_bracket_is_removed(role):
    line = f"|가나 Ltd. ({role})|5|"
    row = one(run(GIVEN + table("|피보증처|보증금액|", line)))
    assert row["object_name"] == "가나 Ltd." and row["evidence_text"] == line


@pytest.mark.parametrize("name", ["가나 Ltd.(미국현지법인)", "가나 Co., Ltd.(Jiaxing)", "가나(주)", "가나(유)", "가나㈜(주1)",
                                  "가나㈜(KT&G 카자흐스탄 법인)", "가나(종속기업)㈜", "가나㈜(해외종속기업)"])
def test_d_other_brackets_stay(name):
    assert one(run(GIVEN + table("|피보증처|보증금액|", f"|{name}|5|")))["object_name"] == name


def test_d_both_party_columns_and_the_filer():
    header = "|보증회사|피보증처|보증금액|"
    out = run(GIVEN + table(header, "|가나㈜(자회사)|다라㈜(관계기업)|5|", "|당사(지배기업)|다라㈜|5|"))
    assert [(row["subject_name"], row["object_name"]) for row in out.result.relations] == [
        ("가나㈜", "다라㈜"), (FILER, "다라㈜")]
    out = run(GIVEN + table(header, f"|{FILER}|{FILER}(지배기업)|5|"))
    assert not out.result.relations and reasons(out) == ["SELF_PAIR"]


def test_d_a_cell_with_nothing_else_is_left_alone():
    assert r._without_role("(종속기업)") == "(종속기업)" and r._without_role("㈜(종속기업)") == "㈜(종속기업)"


# ----- E. closing column of 거래내역
def closing(head, last="기말", extra="비고"):
    return run(GIVEN + table(f"|채무자|보증기간|{head}|{head}|{head}|{extra}|\n|채무자|보증기간|기초|감소|{last}|{extra}|",
                             "|가나㈜|-|10|2|8|1|"))


@pytest.mark.parametrize("last", ["기말", "당기말", "기말잔액", "기말금액"])
def test_e_closing_amount_of_the_history(last):
    row = one(closing("거래 내역", last))
    assert money(row) == (8.0, "백만원", "KRW") and row["amount_basis"] == "UNSPECIFIED"


@pytest.mark.parametrize("head, last, extra", [
    ("채무금액", "기말", "비고"), ("대출잔액", "기말", "비고"), ("거래내역", "잔액", "비고"), ("거래내역", "기말", "채무보증한도"),
    ("거래내역", "기말", "지급보증 잔액"), ("거래내역", "기말", "거래내역")])
def test_e_not_used(head, last, extra):
    if extra == "거래내역":  # two closing columns
        out = run(GIVEN + table("|채무자|보증기간|거래내역|거래내역|\n|채무자|보증기간|기말|당기말|", "|가나㈜|-|7|8|"))
    else:
        out = closing(head, last, extra)
    assert money(one(out)) == BLANK


def test_e_another_guarantee_amount_comes_first():
    text = table("|채무자|보증한도|거래내역|거래내역|\n|채무자|보증한도|기초|기말|", "|가나㈜|90|10|8|")
    assert amounts(run(GIVEN + text)) == [(90.0, "백만원", "KRW")]


def test_e_does_not_make_a_table_readable():
    out = run(TITLE + "(단위 : 백만원)\n" + table("|채무자|거래내역|거래내역|\n|채무자|기초|기말|", "|가나㈜|10|8|"))
    assert not out.result.relations and kind(out) != ["READ"]


def test_e_the_currency_column_of_the_history_counts():
    text = table("|채무자|보증기간|거래내역|거래내역|거래내역|\n|채무자|보증기간|통화|기초|기말|", "|가나㈜|-|JPY|1|5|", "|가나㈜|-|KRW|1|5|")
    assert amounts(run(TITLE + "(단위 : 천JPY)\n" + text)) == [(5.0, "천JPY", "JPY"), BLANK]


# ----- F. bare scales and foreign units outside the policy
@pytest.mark.parametrize("unit, scale", [
    ("(단위 : 천)", "천"), ("(단위 : 백만)", "백만"), ("(외화단위 : 천)", "천"), ("(외화 단위: 천단위)", "천"),
    ("(단위 : 백만원, 외화 : 천)", "천"), ("(원화단위: 백만원, 외화단위: 백만단위)", "백만"), ("|(외화단위: 천단위)|\n|---|", "천")])
def test_f_bare_scale_with_the_currency_of_the_row(unit, scale):
    usd = "천USD" if scale == "천" else "백만외화"
    assert in_cell(unit, "USD 5") == coded(unit, ("USD", "5")) == [(5.0, usd, "USD")]


def test_f_won_rows_of_a_bare_scale():
    assert coded("(단위 : 천)", ("KRW", "5")) == [(5.0, "천원", "KRW")]
    assert coded("(단위 : 백만)", ("KRW", "5")) == [(5.0, "백만원", "KRW")]
    assert coded("(외화단위 : 천)", ("KRW", "5")) == [BLANK]
    assert coded("(단위 : 백만원, 외화단위: 천)", ("KRW", "5")) == [(5.0, "백만원", "KRW")]


def test_f_unknown_currency_ignores_the_scale():
    assert in_cell("(단위 : 천)", "5") == in_cell("(외화단위 : 천)", "5") == in_cell("(단위 : 백만)", "5") == [BLANK]
    assert coded("(단위 : 천)", ("", "5")) == [BLANK]
    assert in_cell("(단위: 백만원, 외화단위: 천)", "4,000", "USD 5") == [(4000.0, "백만원", "KRW"), (5.0, "천USD", "USD")]


@pytest.mark.parametrize("unit", ["(단위 : 천, USD)", "(단위 : USD, 천)"])
def test_f_scale_and_code_apart_are_one_unit(unit):
    assert in_cell(unit, "5", "USD 6", "EUR 7") == [(5.0, "천USD", "USD"), (6.0, "천USD", "USD"), BLANK]


@pytest.mark.parametrize("unit, expected", [
    ("천MYR", ("천외화", "MYR")), ("백만USD", ("백만외화", "USD")), ("백만EUR", ("백만외화", "EUR")), ("천JPY", ("천JPY", "JPY"))])
def test_f_units_are_written_as_the_policy_knows_them(unit, expected):
    assert in_cell(f"(단위 : {unit})", "5") == [(5.0, *expected)]
    assert amounts(run(TITLE + table(f"|피보증처|보증금액({unit})|", "|가나㈜|5|"))) == [(5.0, *expected)]


@pytest.mark.parametrize("unit, code", [
    ("천CAD", "CAD"), ("천GBP", "GBP"), ("천VND", "VND"), ("백만JPY", "JPY"), ("천KRW", "KRW"), ("천", "CAD"), ("외화단위: 천", "GBP"),
    ("천, CAD", "CAD"), ("백만원, 천CAD", "CAD")])
def test_f_a_unit_the_policy_does_not_know_stays_empty(unit, code):
    """The scale is never dropped: CAD and GBP alone are units of the policy."""
    assert in_cell(f"(단위 : {unit})", f"{code} 5") == coded(f"(단위 : {unit})", (code, "5")) == [BLANK]


@pytest.mark.parametrize("unit", ["(원화: 백만원, 외화: 천USD)", "(단위 : 천해당통화)"])
def test_f_shapes_left_as_they_were(unit):
    """D-464: read without the scale before and after."""
    assert in_cell(unit, "USD 5") == [(5.0, "USD", "USD")]


def test_f_every_unit_made_is_known_to_the_policy():
    policy = load_policy()
    for scale in ("천", "백만"):
        for code in r._CURRENCIES:
            if unit := r._scaled(scale, code):
                assert policy.units.get(unit, (None,))[0] == code or code in policy.row_currency_units[unit]


def test_f_a_unit_row_further_down_ends_the_unit_of_the_table():
    """Found in the outside sample: the won part of a table whose first part is in 백만USD."""
    text = table("|(단위 : 백만USD)|(단위 : 백만USD)|\n|피보증처|보증금액|", "|가나㈜|5|", "|(단위: 백만원)|(단위: 백만원)|",
                 "|피보증처|보증금액|", "|다라㈜|6|")
    out = run(TITLE + text)
    assert amounts(out) == [(5.0, "백만외화", "USD"), BLANK] and out.blanked_values == {"amount_unit_changed": 1}
    same = table("|(단위 : 백만원)|(단위 : 백만원)|\n|피보증처|보증금액|", "|가나㈜|5|", "|(단위: 백만원)|(단위: 백만원)|", "|다라㈜|6|")
    assert amounts(run(TITLE + same)) == [(5.0, "백만원", "KRW"), (6.0, "백만원", "KRW")]


# ----- I. a unit row further down the table
def below(head, *rows, header="|피보증처|보증금액|"):
    """A table under a unit note; "(단위…)" rows are spread over all cells, as the filings do."""
    width = header.count("|") - 1
    lines = [f"|{'|'.join([row] * width)}|" if row.startswith("(") else row for row in rows]
    return run(f"{TITLE}{head}\n" + table(header, *lines))


def test_i_an_amount_with_its_own_unit_is_kept():
    out = below("(단위 : 백만원)", "|가나㈜|5|", "(단위: 천원)", "|다라㈜|180억원|", "|마바㈜|7|", "|사아㈜|3천USD|")
    assert amounts(out) == [(5.0, "백만원", "KRW"), (180.0, "억원", "KRW"), BLANK, (3.0, "천USD", "USD")]
    assert out.blanked_values == {"amount_unit_changed": 1}


def test_i_a_currency_code_in_the_cell_is_not_a_unit():
    assert amounts(below("(단위 : 천USD, 백만원)", "|가나㈜|USD 5|", "(단위: 천원)", "|다라㈜|USD 6|", "|마바㈜|7|")) == [
        (5.0, "천USD", "USD"), BLANK, BLANK]
    assert amounts(below("", "|가나㈜|USD 5|", "(단위: 천원)", "|다라㈜|USD 6|")) == [(5.0, "USD", "USD"), BLANK]


def test_i_the_unit_column_of_the_row_is_kept_if_the_head_has_no_unit():
    header = "|피보증처|단위|보증금액|"
    rows = ("|가나㈜|천원|5|", "(단위: 백만원)", "|다라㈜|천원|6|", "|마바㈜|-|7|", "|사아㈜|천MYR|8|")
    assert amounts(below("", *rows, header=header)) == [
        (5.0, "천원", "KRW"), (6.0, "천원", "KRW"), BLANK, (8.0, "천외화", "MYR")]
    # the head has a unit, so the unit column does not decide and the row is emptied
    assert amounts(below("", *rows[:3], header="|피보증처|단위|보증금액(억원)|")) == [(5.0, "억원", "KRW"), BLANK]


def test_i_the_unit_column_still_comes_before_a_borrowed_unit():
    text = table("|피보증처|단위|보증금액|", "|가나㈜|-|5|", "|(단위: 천원)|(단위: 천원)|(단위: 천원)|", "|다라㈜|억원|6|", "|마바㈜|-|7|")
    assert amounts(after(NOTE, text)) == [(5.0, "백만원", "KRW"), (6.0, "억원", "KRW"), BLANK]


def test_i_a_head_without_a_unit_is_another_unit():
    assert amounts(below("", "|가나㈜|USD|5|", "(단위: 천원)", "|다라㈜|USD|6|", header="|피보증처|통화|보증금액|")) == [
        (5.0, "USD", "USD"), BLANK]


def test_i_the_unit_of_the_head_comes_back():
    out = below("(단위 : 백만원)", "|가나㈜|5|", "(단위: 천원)", "|다라㈜|6|", "(단위: 백만원)", "|마바㈜|7|", "(단위: 억원)", "|사아㈜|8|")
    assert amounts(out) == [(5.0, "백만원", "KRW"), BLANK, (7.0, "백만원", "KRW"), BLANK]


def test_i_order_and_repetition_do_not_matter():
    rows = ("|가나㈜|USD 5|", "(단위: 백만원, 천USD, 백만원)", "|다라㈜|USD 6|")
    assert amounts(below("(단위 : 천USD, 백만원)", *rows)) == [(5.0, "천USD", "USD"), (6.0, "천USD", "USD")]
    scales = ("|가나㈜|USD 5|", "(외화단위: 천단위, 원화단위: 백만원)", "|다라㈜|USD 6|")
    assert amounts(below("(원화단위: 백만원, 외화단위: 천단위)", *scales)) == [(5.0, "천USD", "USD"), (6.0, "천USD", "USD")]


@pytest.mark.parametrize("row", ["(단위: %)", "(단위: 주)", "|(단위: 천원)|소계|"])
def test_i_other_rows_do_not_end_the_unit(row):
    assert amounts(below("(단위 : 백만원)", "|가나㈜|5|", row, "|다라㈜|6|"))[-1] == (6.0, "백만원", "KRW")


def test_i_the_foreign_column_is_compared_with_its_own_head():
    header = "|피보증처|보증금액|보증금액|보증금액|\n|피보증처|외화|외화|원화|"
    rows = ("|가나㈜|USD|5|6,000|", "(단위: 천원)", "|다라㈜|USD|7|8,000|", "|마바㈜|-|-|9,000|")
    assert amounts(below("(단위 : 천USD, 천원)", *rows, header=header)) == [(5.0, "천USD", "USD"), BLANK, BLANK]


def test_i_only_the_amount_is_emptied():
    header, rows = "|피보증처|보증금액|보증기간|", ("|가나㈜|5|2024.01.01~2025.12.31|",)
    full, empty = (one(below("(단위 : 백만원)", *extra, *rows, header=header)) for extra in ((), ("(단위: 천원)",)))
    gone = {"amount", "amount_unit_raw", "currency", "amount_basis"}
    assert {key for key in full if full[key] != empty[key]} == gone and all(empty[key] is None for key in gone)


# the shapes fixed in canvas 2.2 I (D-467)
def unit_row(text, head="(단위 : 백만원)", *, spread=True, header="|피보증처|채권자|보증금액|", row="|다라㈜|나은행|6|"):
    """The amount below a one-text row, written in every cell or in the first one only."""
    width = header.count("|") - 1
    line = f"|{'|'.join([text] * width if spread else [text] + [''] * (width - 1))}|"
    return amounts(run(f"{TITLE}{head}\n" + table(header, line, row)))[-1]


@pytest.mark.parametrize("spread", [True, False])
@pytest.mark.parametrize("text", [
    "(단위 : 천원)", "[단위: 천원]", "단위 : 천원", "(단위; 천원)", "(단위 천 원)", "(기준일 : 2025.12.31, 단위 : 천원)",
    "(단위 : 천원, %)", "(단위 : 주, 천원)", "(원화단위: 천원, 외화단위: 천USD)", "(단위 : 천원/천USD)", "(단위 : 천CAD)",
    "(외화단위 : 천)", "(단위 : USD천)", "※ 금액의 단위는 천원임",
    "(단위천원)", "(단위 : 미화 천달러)", "(단위 : 천원/부가세 별도)", "(단위 : 천)", "(단위 : 천US$)", "단위는 천원입니다.",
    "(기준단위 : 주) 금액단위는 천원임", "(원화단위 백만원, 외화단위 천USD)"])
def test_i_shapes_that_are_unit_rows(text, spread):
    assert unit_row(text, spread=spread) == BLANK


@pytest.mark.parametrize("spread", [True, False])
@pytest.mark.parametrize("text", [
    "(주1) 계약 단위로 지원금을 지급합니다.", "※ 사업 단위별 지원 내역입니다.", "(*) 조기상환 단위는 일억원입니다.",
    "권면 단위 : 1억원", "현금창출단위에서 발생하는 원가입니다.", "(단위 : 원/톤)", "(단위 : %)", "(단위 : 주)",
    "(단위 : 천 배럴)", "(단위:백만 원)", "(단위 : 한화 백만원)", "(단위 : 백만원, %)",
    "권면 단위 : 1,000 원", "(단위 : 원 / 톤)", "(단위 : 1USD)", "(단위 : MVND)", "(단위 : 백만 해당통화)", "금액은 천원으로 적습니다."])
def test_i_shapes_that_are_not_another_unit(text, spread):
    assert unit_row(text, spread=spread) == (6.0, "백만원", "KRW")


def test_i_shapes_with_two_units_and_with_text_in_another_cell():
    coded_row = {"header": "|피보증처|통화|보증금액|", "row": "|다라㈜|USD|6|"}
    assert unit_row("(단위 : 백만원, 천USD)", "(단위 : 천USD, 백만원)", **coded_row) == (6.0, "천USD", "USD")
    assert unit_row("(단위 : 백만원)", "(단위 : 천USD, 백만원)", **coded_row) == BLANK
    assert amounts(below("(단위 : 백만원)", "|해외법인|(단위: 천원)|", "|다라㈜|6|"))[-1] == (6.0, "백만원", "KRW")


@pytest.mark.parametrize("head, text, expected", [
    ("(단위 : 천, USD)", "(단위 : 천USD)", (6.0, "천USD", "USD")),
    ("(단위 : 천단위, USD)", "(단위 : 천USD)", None),
    ("(단위 : 천USD)", "(단위: USD, 천)", (6.0, "천USD", "USD")),
    ("(단위 : 한화백만원)", "(단위 : 백만원)", None),
    ("(외화단위 : 천단위)", "(외화단위: 천)", (6.0, "천USD", "USD")),
    ("(단위 : 천USD)", "(단위 : 백만USD)", BLANK), ("(단위 : 천USD)", "(단위 : 천EUR)", BLANK)])
def test_i_the_same_unit_written_in_another_way(head, text, expected):
    given = {"header": "|피보증처|통화|보증금액|", "row": "|다라㈜|USD|6|"}
    assert r._unit_marks(head) == r._unit_marks(text) or expected == BLANK
    if expected is not None:
        assert unit_row(text, head, **given) == expected


@pytest.mark.parametrize("header", ["|피보증처|보증금액(천원)|", "|피보증처|보증금액(단위 : 천 원)|"])
def test_i_the_unit_in_the_header_cell_is_what_counts(header):
    rows = ("|가나㈜|5|", "(단위 : 천원)", "|다라㈜|6|", "(단위 : 백만원)", "|마바㈜|7|")
    assert amounts(below("(단위 : 백만원)", *rows, header=header)) == [(5.0, "천원", "KRW"), (6.0, "천원", "KRW"), BLANK]


def test_i_a_borrowed_unit_is_what_counts():
    for text, expected in (("(단위: 백만 원)", (6.0, "백만원", "KRW")), ("(단위: 천원)", BLANK)):
        assert amounts(after(NOTE, table("|피보증처|보증금액|", f"|{text}|{text}|", "|다라㈜|6|")))[-1] == expected


TWO = "|피보증처|차입금액|차입금액|보증금액|보증금액|\n|피보증처|통화|금액|통화|금액|"


def test_f_currency_column_under_the_same_head():
    out = run(TITLE + "(단위 : 천USD, 백만원)\n" + table(TWO, "|가나㈜|KRW|1|USD|5|", "|가나㈜|USD|1|KRW|6|"))
    assert amounts(out) == [(5.0, "천USD", "USD"), (6.0, "백만원", "KRW")]


def test_f_currency_columns_that_cannot_be_told_apart():
    header = "|피보증처|통화|통화|보증금액|"
    assert amounts(run(TITLE + "(단위 : 천USD, 백만원)\n" + table(
        header, "|가나㈜|KRW|USD|5|", "|가나㈜|USD|USD|6|"))) == [BLANK, BLANK]
    assert amounts(run(TITLE + "(단위 : 천USD, 백만원)\n" + table(
        header, "|가나㈜|KRW|KRW|5|", "|가나㈜|USD|USD|6|"))) == [(5.0, "백만원", "KRW"), (6.0, "천USD", "USD")]


# ----- G. footnote after the particle, and 도
ROWS = "(단위 : 백만원)\n" + OPEN


@pytest.mark.parametrize("name", [
    "㈜마바는(*1)", "㈜마바는(주1)", "㈜마바는주1)", "㈜마바는*", "㈜마바는*1)", "마바㈜는(*1)", "마바㈜가(주1)", "마바㈜는주1)", "마바㈜은*",
    "Maba Ltd.는(*)", "㈜마바도", "마바㈜도", "마바㈜도(*1)", "㈜마바에서도"])
def test_g_another_company_as_the_subject(name):
    out = run(f"{name} 당사의 특수관계자에게 지급보증을 제공하고 있습니다.\n{ROWS}")
    assert kind(out) == ["AMBIGUOUS"] and any(word in out.pending[0].note for word in ("마바", "Maba"))
    assert not out.result.relations


@pytest.mark.parametrize("sentence", [
    "당사가(*1) 마바㈜에 지급보증을 제공하고 있습니다.", "당사는 마바㈜에게도 지급보증을 제공하고 있습니다.",
    "당사는(주1) ㈜마바에도 지급보증을 제공하고 있습니다.", "가상전자㈜는(*1) 지급보증을 제공하고 있습니다."])
def test_g_the_filer_is_still_the_subject(sentence):
    assert one(run(f"{sentence}\n{ROWS}"))["subject_name"] == FILER


# ----- H. "-" between two full dates
@pytest.mark.parametrize("cell, dates", [
    ("2023.01.01-2024.12.31", ("2023-01-01", "2024-12-31")), ("2023-01-01-2024-12-31", ("2023-01-01", "2024-12-31")),
    ("2023/01/01-2024/12/31", ("2023-01-01", "2024-12-31")),
    ("23년 1월 2일-24년 3월 4일", ("2023-01-02", "2024-03-04")),
    ("2023.01-2024.12", (None, None)), ("2023.01.01-2024.12", (None, None)), ("2023.01.01-", (None, None)),
    ("2023.13.01-2024.12.31", (None, None)), ("2023.01.01-2023.06.30-2024.12.31", (None, None)),
    ("2024.12.31-2023.01.01", (None, None)), ("2023-01-01", (None, None))])
def test_h_period_with_a_hyphen(cell, dates):
    row = one(run(GIVEN + table("|피보증처|보증금액|보증기간|", f"|가나㈜|5|{cell}|")))
    assert (row["start_date"], row["end_date"]) == dates
