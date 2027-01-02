"""T-112 (F-22): X-KGraph-Missing의 FOREIGN_CURRENCY."""
import json
from datetime import date
from unittest.mock import MagicMock, Mock

import pytest
from fastapi.testclient import TestClient

from kgraph.api import main
from kgraph.common.config import Settings
from kgraph.common.models import Entity, FinancialFact

FIN = "/api/v1/entities/E1/financials"
ENTITY = Entity(entity_id="E1", kind="ORG", name_ko="회사")
ACCOUNTS = ["NET_INCOME", "OPERATING_INCOME", "REVENUE", "TOTAL_ASSETS", "TOTAL_EQUITY", "TOTAL_LIABILITIES"]
FILED = {2023: date(2024, 3, 29), 2024: date(2025, 3, 18), 2025: date(2026, 3, 19)}
YEARS = [2023, 2024, 2025]


def fact(year):
    return FinancialFact(fact_id=f"f{year}", entity_id="E1", fiscal_year=year, account="REVENUE", value_krw=1,
                         fs_div="CFS", disclosed_at=date(year + 1, 3, 20), evidence_ids=["ev"])


def graph_mock(present=()):
    graph = Mock()
    graph.get_entity.return_value = ENTITY
    graph.get_financials.return_value = [fact(year) for year in present]
    return graph


def test_app_starts_with_empty_years():
    assert main.create_app().state.foreign_currency_years == {}


@pytest.mark.parametrize(("years", "present", "as_of", "expected"), [
    (YEARS, [], "2027-01-02", "2023=FOREIGN_CURRENCY,2024=FOREIGN_CURRENCY,2025=FOREIGN_CURRENCY"),
    (YEARS, [], "2025-03-17", "2023=FOREIGN_CURRENCY,2024=NO_DATA,2025=NO_DATA"),
    (YEARS, [], "2025-03-18", "2023=FOREIGN_CURRENCY,2024=FOREIGN_CURRENCY,2025=NO_DATA"),
    (None, [2021, 2022], "2027-01-02", "2023=FOREIGN_CURRENCY,2024=FOREIGN_CURRENCY,2025=FOREIGN_CURRENCY"),
    (YEARS, [2023], "2027-01-02", "2024=FOREIGN_CURRENCY,2025=FOREIGN_CURRENCY"),
    ([2020, 2023, 2026], [], "2027-01-02", "2020=OUT_OF_RANGE,2023=FOREIGN_CURRENCY,2026=OUT_OF_RANGE"),
    ([2022, 2023], [], "2027-01-02", "2022=NO_DATA,2023=FOREIGN_CURRENCY"),
    (YEARS, [], "2021-06-09", "2023=OUT_OF_RANGE,2024=OUT_OF_RANGE,2025=OUT_OF_RANGE"),
    (YEARS, YEARS, "2027-01-02", "none"),
])
def test_financials_foreign_reason(open_client, years, present, as_of, expected):
    graph = graph_mock(present)
    app = main.create_app()
    app.state.graph = graph
    app.state.foreign_currency_years = {"E1": FILED}
    params = {"as_of": as_of, **({"years": years} if years else {})}
    result = open_client(app).get(FIN, params=params)
    assert result.headers["X-KGraph-Missing"] == expected
    assert [item["fiscal_year"] for item in result.json()] == present
    graph.get_financials.assert_called_once_with("E1", years, date.fromisoformat(as_of))
    assert [name for name, *_ in graph.method_calls] == ["get_entity", "get_financials"]


def test_range_wins_over_foreign_filed_before_start():
    foreign = {2021: date(2021, 3, 1), 2020: date(2021, 3, 1)}
    assert main.missing_financials([], [2020, 2021], date(2021, 6, 9), foreign) == (
        "2020=OUT_OF_RANGE,2021=OUT_OF_RANGE")
    assert main.missing_financials([], [2020, 2021], date(2021, 6, 10), foreign) == (
        "2020=OUT_OF_RANGE,2021=FOREIGN_CURRENCY")
    assert main.missing_financials([], [2021], date(2027, 1, 2)) == "2021=NO_DATA"


def test_other_company_is_unaffected(open_client):
    app = main.create_app()
    app.state.graph = graph_mock()
    app.state.foreign_currency_years = {"E2": FILED}
    result = open_client(app).get(FIN, params={"as_of": "2027-01-02", "years": YEARS})
    assert result.headers["X-KGraph-Missing"] == "2023=NO_DATA,2024=NO_DATA,2025=NO_DATA"


@pytest.mark.parametrize("state", ["ok", "no_files", "broken"])
def test_lifespan_reads_manifests_once(tmp_path, monkeypatch, caplog, state):
    folder = tmp_path / "normalized" / "manifests"
    if state != "no_files":
        folder.mkdir(parents=True)
        for year in main.FINANCIAL_LOADED_YEARS:
            line = json.dumps({"corp_code": "E1", "bsns_year": year, "status": "NO_FACT",
                               "missing_accounts": dict.fromkeys(ACCOUNTS, "FOREIGN_CURRENCY"),
                               "rcept_no": f"{year + 1}0315000001"})
            (folder / f"financials_{year}.manifest.jsonl").write_text(
                "{broken\n" if state == "broken" else line + "\n", encoding="utf-8")
    monkeypatch.setattr(main.GraphDatabase, "driver", MagicMock())
    monkeypatch.setattr(main, "GraphService", Mock(return_value=graph_mock()))
    monkeypatch.setattr(main, "GraphLoader", Mock())
    loader = Mock(side_effect=main.load_foreign_currency_years)
    monkeypatch.setattr(main, "load_foreign_currency_years", loader)
    settings = Settings(_env_file=None, neo4j_uri="bolt://unused", neo4j_user="u", neo4j_password="p",
                        data_dir=tmp_path)
    with TestClient(main.create_app(settings)) as http:
        headers = [http.get(FIN, params={"as_of": "2027-01-02", "years": [2025]}).headers["X-KGraph-Missing"]
                   for _ in range(2)]
    loader.assert_called_once_with(folder, main.FINANCIAL_LOADED_YEARS)
    assert headers == ["2025=FOREIGN_CURRENCY" if state == "ok" else "2025=NO_DATA"] * 2
    warnings = [r for r in caplog.records if r.name == "kgraph.api" and r.levelname == "WARNING"]
    assert len(warnings) == (0 if state == "ok" else 5)


def test_openapi_financial_texts():
    operation = main.app.openapi()["paths"]["/api/v1/entities/{id}/financials"]["get"]
    assert operation["description"].endswith(
        "없는 기업만 404입니다. (5) 원화로 공시한 값만 싣습니다. 외화로 공시한 연도는 환산하지 않고 빼며 "
        "이유는 FOREIGN_CURRENCY입니다.")
    assert operation["responses"]["200"]["headers"]["X-KGraph-Missing"]["description"].endswith(
        "키는 사업연도입니다. OUT_OF_RANGE는 적재하지 않음, FOREIGN_CURRENCY는 외화로 공시한 연도라 싣지 않음(환산한 값도 없음), "
        "NO_DATA는 자료 없음(이유는 모르며 공시가 없다는 뜻이 아님)입니다.")
