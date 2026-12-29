"""T-119 QA: boundary cases and the two defects found in round 1. All tables and names are made up."""
import pytest

from kgraph.extract import rules as r
from tests.extract.test_rules import FILER, GIVEN, chunk, run, table

READING = r.ColumnReading(rel_type="GUARANTEES", counterparty_col=0, counterparty_role="OBJECT")


@pytest.mark.parametrize("text", ["", "문장만 있는 청크다.", "|머리 줄만|"])
def test_chunk_without_a_table(text):
    out = r.extract_rules(chunk(text or " "), filer_name=FILER)
    assert set(out.table_counts.values()) == {0}
    assert not out.result.relations and not out.pending and not out.skipped_rows


@pytest.mark.parametrize("index", [-1, 1])
def test_table_index_outside_the_chunk(index):
    with pytest.raises(ValueError):
        r.read_rows(chunk(table("|피보증처|보증금액|", "|가나㈜|5|")), index, READING, filer_name=FILER)


def test_reading_of_an_unsupported_type_is_an_error():
    with pytest.raises(ValueError):
        r.read_rows(chunk(table("|피보증처|보증금액|", "|가나㈜|5|")), 0,
                    READING.model_copy(update={"rel_type": "HOLDS_SHARES"}), filer_name=FILER)


def test_holding_company_table_of_a_subsidiary():
    text = "[가상자회사]\n3) 주요 매출처 및 매출비중\n(단위 : %)\n" + table("|주요매출처|매출 비중|", "|가나㈜|10|")
    out = run(text, section="II.4")
    # D-427, D-430: a title without a legal form is not read as a company name.
    assert not out.result.relations
    assert out.table_counts["AMBIGUOUS"] == 1
    assert out.pending[0].note.startswith("OWNER_UNCLEAR: ")
    assert "가상자회사" in out.pending[0].note


@pytest.mark.parametrize("what", ["Performance Bond", "품질보증"])
def test_unknown_guarantee_kind_is_skipped(what):
    out = run(GIVEN + table("|피보증처|보증내용|보증금액|", f"|가나㈜|{what}|5|"))
    assert not out.result.relations


# ----- round 2: headings and sentences made up to break canvas 2.8 and 2.9
ONE_SIDE = "(단위 : 백만원)\n" + table("|피보증처|보증금액|", "|마바㈜|5|")


@pytest.mark.parametrize("heading", ["[반도체 장비]", "□ 아시아 지역"])
def test_product_or_region_heading_in_a_section_with_other_companies(heading):
    out = run(f"□ 주요 자회사 현황\n[가나㈜]\n{heading}\n{ONE_SIDE}")
    assert not out.result.relations
    assert out.pending[0].note.startswith("OWNER_UNCLEAR: ")


def test_chunk_split_right_after_a_company_heading():
    first = chunk("[가나㈜]").model_copy(update={"chunk_id": "a"})
    second = chunk(ONE_SIDE).model_copy(update={"chunk_id": "b"})
    out = r.extract_rules(second, filer_name=FILER, section_chunks=[first, second])
    assert [row["subject_name"] for row in out.result.relations] == ["가나㈜"]


@pytest.mark.parametrize("line", ["당기말 현재 당사의 종속회사인 가나㈜에서 제공한 지급보증 내역", "가나㈜의 지급보증 내역"])
def test_another_company_named_in_a_sentence_without_a_heading(line):
    out = run(ONE_SIDE.replace("\n", f"\n{line}\n", 1))
    assert not out.result.relations
