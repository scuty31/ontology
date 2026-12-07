from __future__ import annotations

from datetime import date, datetime

import pytest
from pydantic import ValidationError

from kgraph.common.models import (
    Entity, Event, Evidence, ExposureItem, FinancialFact, ImpactItem, ImpactResult,
    Path, PathEdge, Relation,
)


def _entity():
    return Entity(entity_id="99990001", kind="ORG", name_ko="라온홀딩스", name_en="Raon",
                  aliases=["라온지주"], stock_code="X00010", market="KOSPI", induty_code="64992",
                  corp_reg_no="1", biz_reg_no="2", evidence_ids=["ev:1"])


def _evidence():
    return Evidence(evidence_id="ev:1", source_type="DART_API", rcept_no="20260318990101",
                    report_name="사업보고서 (2025.12)", rcept_dt=date(2026, 3, 18), bsns_year=2025,
                    api_endpoint="otrCprInvstmntSttus", doc_locator=None, snippet=None,
                    url="https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260318990101",
                    filer_id="99990001")


def _relation(**kw):
    base = dict(relation_id="rel:1", rel_type="HOLDS_SHARES", src_id="a", dst_id="b",
                props={"share_ratio": 40.0, "shares": 8000000, "share_class": "COMMON", "x": None},
                basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18),
                method="STRUCTURED_API", confidence=0.93, evidence_ids=["ev:1"])
    base.update(kw)
    return Relation(**base)


def _event():
    return Event(event_id="e1", event_type="CREDITOR_MGMT_START", entity_id="99990005",
                 event_date=date(2026, 11, 2), disclosed_at=date(2026, 11, 2), summary="요약",
                 evidence_ids=["ev:1"])


def _edge():
    return PathEdge(relation_id="rel:1", rel_type="HOLDS_SHARES", src_id="a", dst_id="b",
                    traversed="BACKWARD", props={"share_ratio": 40.0}, confidence=1.0,
                    method="STRUCTURED_API", evidence_ids=["ev:1"])


def _path():
    return Path(path_id="path:1", node_ids=["a", "b"], edges=[_edge()], hops=1, score=0.5)


def _impact_item():
    return ImpactItem(entity=_entity(), direction="NEGATIVE", score=0.7, hops=1, best_path=_path(),
                      contributions=[{"rel_type": "HOLDS_SHARES", "amount_krw": None,
                                      "ratio_to_equity": 0.1, "path_id": "path:1"}],
                      rationale=["문장"])


MODELS = {
    "Entity": _entity,
    "Evidence": _evidence,
    "Relation": _relation,
    "Event": _event,
    "FinancialFact": lambda: FinancialFact(fact_id="fin:1", entity_id="99990002", fiscal_year=2025,
                                           account="REVENUE", value_krw=1.5e12, fs_div="CFS",
                                           disclosed_at=date(2026, 3, 19), evidence_ids=["ev:1"]),
    "PathEdge": _edge,
    "Path": _path,
    "ExposureItem": lambda: ExposureItem(entity=_entity(), hops=1, paths=[_path()], side="UPSTREAM"),
    "ImpactItem": _impact_item,
    "ImpactResult": lambda: ImpactResult(event=_event(), as_of=date(2026, 12, 1), params={"k": 1},
                                         items=[_impact_item()], limitations=["한계"],
                                         computed_at=datetime(2026, 12, 1, 9, 30, 0)),
}


@pytest.mark.parametrize("name", list(MODELS))
def test_json_roundtrip(name):
    obj = MODELS[name]()
    js = obj.model_dump_json()
    again = type(obj).model_validate_json(js)
    assert again == obj
    assert again.model_dump_json() == js


@pytest.mark.parametrize("name", list(MODELS))
def test_dict_roundtrip(name):
    obj = MODELS[name]()
    assert type(obj).model_validate(obj.model_dump(mode="json")) == obj


def test_relation_empty_evidence_rejected():
    with pytest.raises(ValidationError):
        _relation(evidence_ids=[])


def test_financial_fact_empty_evidence_rejected():
    with pytest.raises(ValidationError):
        FinancialFact(fact_id="fin:1", entity_id="x", fiscal_year=2025, account="REVENUE", value_krw=1,
                      fs_div="CFS", disclosed_at=date(2026, 1, 1), evidence_ids=[])


def test_event_hypothetical_allows_empty_evidence():
    e = Event(event_id="h", event_type="USER_HYPOTHETICAL", entity_id="x",
              event_date=date(2026, 1, 1), disclosed_at=None)
    assert e.evidence_ids == []


@pytest.mark.parametrize("conf", [-0.01, 1.01])
def test_relation_confidence_range(conf):
    with pytest.raises(ValidationError):
        _relation(confidence=conf)


@pytest.mark.parametrize("conf", [0, 1, 0.93])
def test_relation_confidence_ok(conf):
    assert _relation(confidence=conf).confidence == conf


def test_relation_valid_to_default_none():
    assert _relation().valid_to is None


@pytest.mark.parametrize("field,value", [("rel_type", "OWNS"), ("method", "GUESS")])
def test_relation_literal_rejected(field, value):
    with pytest.raises(ValidationError):
        _relation(**{field: value})


def test_entity_defaults():
    e = Entity(entity_id="UNR:1", kind="ORG", name_ko="X")
    assert e.market == "UNKNOWN" and e.is_resolved is True and e.aliases == [] and e.evidence_ids == []


def test_entity_kind_and_market_literals():
    with pytest.raises(ValidationError):
        Entity(entity_id="1", kind="COMPANY", name_ko="X")
    with pytest.raises(ValidationError):
        Entity(entity_id="1", kind="ORG", name_ko="X", market="NASDAQ")


def test_evidence_filer_id_optional_and_snippet_limit():
    kw = dict(evidence_id="ev:1", source_type="DART_DOC", rcept_no=None, report_name=None,
              rcept_dt=None, bsns_year=None, api_endpoint=None, doc_locator=None, url=None)
    assert Evidence(snippet=None, **kw).filer_id is None
    assert Evidence(snippet="가" * 500, **kw)
    with pytest.raises(ValidationError):
        Evidence(snippet="가" * 501, **kw)


def test_relation_props_types_preserved_through_json():
    r = _relation()
    again = Relation.model_validate_json(r.model_dump_json())
    assert isinstance(again.props["shares"], int)
    assert isinstance(again.props["share_ratio"], float)
    assert again.props["share_class"] == "COMMON"
    assert again.props["x"] is None


def test_mutable_defaults_not_shared():
    a = Entity(entity_id="1", kind="ORG", name_ko="a")
    b = Entity(entity_id="2", kind="ORG", name_ko="b")
    a.aliases.append("z")
    assert b.aliases == []
