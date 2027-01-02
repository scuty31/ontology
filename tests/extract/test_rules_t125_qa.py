"""T-125 QA: boundary, empty and wrong inputs for 2.2 A~I. All tables and names are made up."""
import hashlib

import pytest

from kgraph.extract import rules as r
from kgraph.extract.sections import Chunk

FILER = "가상전자㈜"
HEAD = "|피보증처|채권자|통화|보증금액|"


def table(header, *rows):
    lines = [line.strip() for line in header.strip().splitlines()]
    ruler = "|" + "---|" * (lines[0].count("|") - 1)
    return "\n".join([lines[0], ruler, *lines[1:], *rows])


def chunk(text, name="c1", section="XI.2"):
    return Chunk(chunk_id=name, rcept_no="20260331000001", section_id=section, section_title="2. 우발부채 등에 관한 사항",
                 text=text, char_start=0, char_end=len(text),
                 target_rel_types=["GUARANTEES", "CREDIT_ENHANCEMENT", "SUPPLIES_TO"],
                 text_sha1=hashlib.sha1(text.encode()).hexdigest())


GIVEN = "당사가 특수관계자에게 제공한 지급보증 내역은 다음과 같습니다.\n"


def values(text, around=None):
    current = chunk(text)
    out = r.extract_rules(current, filer_name=FILER, section_chunks=None if around is None else [*around, current])
    return [(x["amount"], x["amount_unit_raw"], x["currency"]) for x in out.result.relations]


def one(unit, row, head=HEAD):
    got = values(f"{GIVEN}{unit}\n" + table(head, row))
    assert len(got) == 1, got
    return got[0]


EMPTY = (None, None, None)


# --------------------------------------------------------------------------- A
def _previous(tail, section="XI.2"):
    return chunk(f"{GIVEN}{tail}", name="c0", section=section)


BARE = table(HEAD, "|가나|국민은행|KRW|100|")


def test_a_borrows_only_from_a_unit_table_that_ends_the_previous_chunk():
    unit = table("||(단위 : 백만원)|")
    assert values(BARE, [_previous(unit)]) == [(100, "백만원", "KRW")]
    assert values(BARE, [_previous(unit + "\n뒤에 글이 있다.")]) == [EMPTY]
    assert values(BARE, [_previous(table("|a|(단위 : 백만원)|", "|1|2|", "|3|4|"))]) == [EMPTY]
    assert values("표 위에 글이 있다.\n" + BARE, [_previous(unit)]) == [EMPTY]
    assert values(BARE, [_previous(unit), chunk("다른 글", name="mid")]) == [EMPTY]


def test_a_does_not_cross_sections_and_needs_the_argument():
    unit = table("||(단위 : 백만원)|")
    current = chunk(BARE)
    other = chunk(unit, name="c0", section="III.3")
    with pytest.raises(ValueError):
        r.extract_rules(current, filer_name=FILER, section_chunks=[other, current])
    assert values(BARE) == [EMPTY]


# --------------------------------------------------------------------------- B, F
@pytest.mark.parametrize("unit, row, want", [
    ("(단위 : 천USD, 백만원)", "|가나|국민은행|USD|7|", (7, "천USD", "USD")),
    ("(단위 : 천USD, 백만원)", "|가나|국민은행|KRW|7|", (7, "백만원", "KRW")),
    ("(단위 : 천USD, 천원)", "|가나|국민은행||30,979|", EMPTY),
    ("(단위 : 천USD, 백만USD)", "|가나|국민은행|USD|7|", EMPTY),
    ("(단위 : 천USD, 백만원)", "|가나|국민은행|EUR|7|", EMPTY),
    ("(단위 : 천USD, 백만원)", "|가나|국민은행|USD|EUR 7|", EMPTY),
    ("(외화단위 : 천)", "|가나|국민은행|USD|7|", (7, "천USD", "USD")),
    ("(외화단위 : 천)", "|가나|국민은행|KRW|7|", EMPTY),
    ("(외화단위 : 천)", "|가나|국민은행||7|", EMPTY),
    ("(단위 : 백만)", "|가나|국민은행|KRW|7|", (7, "백만원", "KRW")),
    ("(단위 : 천)", "|가나|국민은행|CAD|7|", EMPTY),
    ("(단위 : 백만원, 외화단위 : 천)", "|가나|국민은행||7|", (7, "백만원", "KRW")),
    ("(단위 : 천, USD)", "|가나|국민은행||7|", (7, "천USD", "USD")),
    ("(단위 : USD, 천)", "|가나|국민은행||7|", (7, "천USD", "USD")),
    ("(단위 : 천MYR)", "|가나|국민은행|MYR|7|", (7, "천외화", "MYR")),
    ("(단위 : 백만USD)", "|가나|국민은행|USD|7|", (7, "백만외화", "USD")),
    ("(단위 : 천CAD)", "|가나|국민은행|CAD|7|", EMPTY),
])
def test_b_and_f_choose_one_unit_or_nothing(unit, row, want):
    assert one(unit, row) == want


# --------------------------------------------------------------------------- C
C_HEAD = "|피보증처|채권자|보증금액|보증금액|보증금액|\n|피보증처|채권자|외화|외화|원화금액|"


@pytest.mark.parametrize("cells, want", [
    ("USD|500|700", (500, "천USD", "USD")),
    ("USD|-|700", (700, "천원", "KRW")),
    ("USD|0|700", (700, "천원", "KRW")),
    ("|500|700", (700, "천원", "KRW")),
    ("CAD|500|700", (700, "천원", "KRW")),
])
def test_c_takes_the_foreign_cell_only_when_certain(cells, want):
    assert one("(단위 : 천USD, 천원)", f"|가나|국민은행|{cells}|", C_HEAD) == want


# --------------------------------------------------------------------------- D
@pytest.mark.parametrize("name, want", [
    ("가나 Ltd.(종속기업)", "가나 Ltd."),
    ("가나 Ltd. ( 손자 회사 )", "가나 Ltd."),
    ("가나 Ltd.(미국현지법인)", "가나 Ltd.(미국현지법인)"),
    ("가나 Ltd.(Jiaxing)", "가나 Ltd.(Jiaxing)"),
    ("가나(종속기업, 주1)", "가나(종속기업, 주1)"),
])
def test_d_strips_only_the_listed_roles(name, want):
    out = r.extract_rules(chunk(GIVEN + "(단위 : 원)\n" + table(HEAD, f"|{name}|국민은행|KRW|1|")), filer_name=FILER)
    assert [x["object_name"] for x in out.result.relations] == [want]


# --------------------------------------------------------------------------- E
E_HEAD = "|피보증처|채권자|거래내역|거래내역|{x}|\n|피보증처|채권자|기초|기말|{x}|"


@pytest.mark.parametrize("other, want", [
    ("비고", (20, "백만원", "KRW")),
    ("채무금액", (20, "백만원", "KRW")),
    ("보증한도", (99, "백만원", "KRW")),
])
def test_e_uses_the_closing_cell_only_without_a_guarantee_amount(other, want):
    assert one("(단위 : 백만원)", "|가나|국민은행|10|20|99|", E_HEAD.format(x=other)) == want


def test_e_never_takes_a_debt_closing_balance():
    head = "|피보증처|채권자|채무금액|채무금액|\n|피보증처|채권자|기초|기말|"
    assert one("(단위 : 백만원)", "|가나|국민은행|10|20|", head) == EMPTY


# --------------------------------------------------------------------------- G
@pytest.mark.parametrize("mark", ["는(*1)", "는(주1)", "는주1)", "는*", "도"])
def test_g_sees_the_other_company_behind_a_footnote_or_do(mark):
    text = f"주식회사 다라산업{mark} 아래와 같이 지급보증을 제공하고 있습니다.\n(단위 : 백만원)\n"
    out = r.extract_rules(chunk(text + table(HEAD, "|가나|국민은행|KRW|1|")), filer_name=FILER)
    assert out.result.relations == [] and out.table_counts["AMBIGUOUS"] == 1


# --------------------------------------------------------------------------- H
@pytest.mark.parametrize("period, want", [
    ("2023.01.01-2024.12.31", ("2023-01-01", "2024-12-31")),
    ("2023.01.01-2024.12", (None, None)),
    ("2023.01-2024.12.31", (None, None)),
    ("2024.12.31-2023.01.01", (None, None)),
    ("2023.02.30-2024.12.31", (None, None)),
])
def test_h_splits_only_two_full_dates(period, want):
    head = "|피보증처|채권자|보증금액|보증기간|"
    out = r.extract_rules(chunk(GIVEN + "(단위 : 원)\n" + table(head, f"|가나|국민은행|1|{period}|")), filer_name=FILER)
    got = out.result.relations[0]
    assert (got["start_date"], got["end_date"]) == want


# --------------------------------------------------------------------------- I
def _wide(text):
    return "|" + "|".join([text] * 4) + "|"


def under(row_text, head_unit="(단위 : 백만USD)", row="|나다|국민은행|USD|5|"):
    return values(f"{GIVEN}{head_unit}\n" + table(HEAD, "|가나|국민은행|USD|1|", _wide(row_text), row))


def test_i_blanks_below_a_different_unit_row_and_reads_again_after_the_head_unit():
    text = f"{GIVEN}(단위 : 백만USD)\n" + table(
        HEAD, "|가나|국민은행|USD|1|", _wide("(단위 : 백만원)"), "|나다|국민은행|USD|5|",
        _wide("(단위 : 백만USD)"), "|다라|국민은행|USD|6|")
    assert values(text) == [(1, "백만외화", "USD"), EMPTY, (6, "백만외화", "USD")]


def test_i_keeps_a_unit_written_in_the_amount_cell():
    assert under("(단위 : 백만원)", row="|나다|국민은행|KRW|180억원|")[1] == (180, "억원", "KRW")
    assert under("(단위 : 백만원)", row="|나다|국민은행|USD|USD 6|")[1] == EMPTY


@pytest.mark.parametrize("text", ["(단위 : %)", "(단위 : 주)", "(단위 : 백만USD)"])
def test_i_ignores_rows_without_another_money_unit(text):
    assert under(text)[1] == (5, "백만외화", "USD")


@pytest.mark.parametrize("text", ["(주1) 계약 단위로 지원금을 지급합니다.", "※ 사업 단위별 지원 내역입니다."])
def test_i_a_sentence_without_a_money_unit_is_not_a_unit_row(text):
    """2.2 I 1: only a row whose text states a money unit."""
    assert under(text)[1] == (5, "백만외화", "USD")


# --------------------------------------------------------------------------- 2.2 I, shapes fixed by D-467
def _below(note, head="(단위 : 억원)", currency="KRW", spread=True, layout_at=0, plus=""):
    """Amount below a row that holds only `note`: in every cell, or in one cell."""
    cells = [note] * 4 if spread else ["" if i != layout_at else note for i in range(4)]
    body = table(HEAD, f"|마바|신한은행|{currency}|3|", "|" + "|".join(cells) + "|", f"|사아|신한은행|{currency}|47|")
    got = values(f"{GIVEN}{head}\n{body}")
    assert got[0] == (3, got[0][1], "KRW" if currency == "KRW" else currency), got
    return got[-1][0]  # a one-cell note in the name column is also read as a row, as before


BLANKS = [
    "(단위 : 천원)", "[단위: 천원]", "단위 : 천원", "(단위; 천원)",            # Y1
    "(단위 천 원)",                                                          # Y2
    "(기준일 : 2025.12.31, 단위 : 천원)",                                    # Y3
    "(단위 : 천원, %)", "(단위 : 주, 천원)",                                 # Y4
    "(원화단위: 천원, 외화단위: 천USD)",                                     # Y5
    "(단위 : 천원/천USD)",                                                   # Y6
    "(단위 : 천CAD)", "(외화단위 : 천)", "(단위 : USD천)",                   # Y7
    "※ 금액의 단위는 천원임",                                                # Y8
]
KEPT = [
    "(주1) 계약 단위로 지원금을 지급합니다.", "※ 사업 단위별 지원 내역입니다.",  # N1
    "(*) 조기상환 단위는 일억원입니다.", "권면 단위 : 1억원",                   # N2
    "현금창출단위에서 발생하는 원가입니다.",                                   # N3
    "(단위 : 원/톤)", "(단위 : %)", "(단위 : 주)", "(단위 : 천 배럴)",         # N4
    "(단위:억 원)", "(단위 : 한화 억원)", "(단위 : 억원, %)",                   # N5, head 억원
]


@pytest.mark.parametrize("spread, at", [(True, 0), (False, 0), (False, 2)])
@pytest.mark.parametrize("note", BLANKS)
def test_i_shape_blanks(note, spread, at):
    assert _below(note, spread=spread, layout_at=at) is None


@pytest.mark.parametrize("spread, at", [(True, 0), (False, 0), (False, 2)])
@pytest.mark.parametrize("note", KEPT)
def test_i_shape_keeps(note, spread, at):
    assert _below(note, spread=spread, layout_at=at) == 47


@pytest.mark.parametrize("spread", [True, False])
def test_i_shape_n6_order_only(spread):
    assert _below("(단위 : 억원, 천JPY)", head="(단위 : 천JPY, 억원)", currency="JPY", spread=spread) == 47


def test_i_shape_n7_two_texts_is_not_a_unit_row():
    body = table(HEAD, "|해외법인|(단위: 천원)|||", "|사아|신한은행|KRW|47|")
    assert values(f"{GIVEN}(단위 : 억원)\n{body}")[-1] == (47, "억원", "KRW")


def test_i_unit_column_decides_and_rows_above_stay():
    head = "|피보증처|채권자|통화|단위|보증금액|"
    body = table(head, "|가나|국민은행|KRW|억원|1|", "|" + "(단위 : 천원)|" * 5, "|나다|국민은행|KRW|억원|2|")
    assert values(GIVEN + body) == [(1, "억원", "KRW"), (2, "억원", "KRW")]
