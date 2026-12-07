"""QA(T-04): 0.4절 코드블록과 models.py 필드 단위 대조 + 경계값."""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest
from pydantic import BaseModel, ValidationError

from kgraph.common import models as M

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs" / "02_features.md"


def _doc_models():
    text = DOC.read_text(encoding="utf-8")
    sec = text.split("### 0.4", 1)[1].split("### 0.5", 1)[0]
    code = re.search(r"```python\n(.*?)```", sec, re.S).group(1)
    ns: dict = {}
    exec(compile(code, "doc_0.4", "exec", dont_inherit=True), ns)  # 문서 코드블록을 그대로 실행
    return ns


DOC_NS = _doc_models()
DOC_CLASSES = [n for n, v in DOC_NS.items()
               if isinstance(v, type) and issubclass(v, BaseModel) and v is not BaseModel]


def test_doc_declares_expected_classes():
    assert set(DOC_CLASSES) == {"Entity", "Evidence", "Relation", "Event", "FinancialFact", "PathEdge",
                                "Path", "ExposureItem", "ImpactItem", "ImpactResult", "ExtractionActivity"}


def _norm(a):
    t = re.sub(r"<class '([\w.]+)'>", r"\1", repr(a))
    return re.sub(r"(?:\w+\.)+(\w+)", r"\1", t)


@pytest.mark.parametrize("name", DOC_CLASSES)
def test_fields_match_doc(name):
    doc, impl = DOC_NS[name], getattr(M, name)
    assert list(impl.model_fields) == list(doc.model_fields), "필드 누락/초과/순서"
    for f, dinfo in doc.model_fields.items():
        iinfo = impl.model_fields[f]
        assert iinfo.is_required() == dinfo.is_required(), f"{name}.{f} required"
        if not dinfo.is_required():
            assert (iinfo.get_default(call_default_factory=True)
                    == dinfo.get_default(call_default_factory=True))
        assert _norm(iinfo.annotation) == _norm(dinfo.annotation), f"{name}.{f} annotation"
        if (name, f) == ("Evidence", "snippet"):  # 문서 주석 "최대 500자"를 구현이 max_length=500으로 강제(허용)
            assert [m.max_length for m in iinfo.metadata] == [500]
            continue
        assert list(iinfo.metadata) == list(dinfo.metadata), f"{name}.{f} constraint"


@pytest.mark.parametrize("lit", ["EntityKind", "Market", "SourceType", "RelType", "Method", "ShareClass",
                                 "HolderRole", "EventType", "FinAccount"])
def test_literal_values_match_doc(lit):
    assert getattr(M, lit) == DOC_NS[lit]


# ---- 경계값 ----
def _rel(**kw):
    base = dict(relation_id="rel:1", rel_type="HOLDS_SHARES", src_id="a", dst_id="b",
                basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18),
                method="STRUCTURED_API", confidence=1.0, evidence_ids=["ev:1"])
    base.update(kw)
    return M.Relation(**base)


@pytest.mark.parametrize("c", [0, 0.0, 1, 1.0, 0.5])
def test_confidence_ok(c):
    assert _rel(confidence=c).confidence == c


@pytest.mark.parametrize("c", [-0.0001, 1.0001, 2, float("nan")])
def test_confidence_bad(c):
    with pytest.raises(ValidationError):
        _rel(confidence=c)


def test_relation_empty_evidence_and_missing_evidence():
    with pytest.raises(ValidationError):
        _rel(evidence_ids=[])
    with pytest.raises(ValidationError):
        M.Relation(relation_id="r", rel_type="HOLDS_SHARES", src_id="a", dst_id="b",
                   basis_date=date(2025, 1, 1), disclosed_at=date(2025, 1, 2),
                   method="LLM", confidence=0.5)


@pytest.mark.parametrize("kw", [dict(rel_type="OWNS"), dict(method="MANUAL")])
def test_relation_bad_literals(kw):
    with pytest.raises(ValidationError):
        _rel(**kw)


def test_financial_fact_requires_evidence():
    with pytest.raises(ValidationError):
        M.FinancialFact(fact_id="fin:1", entity_id="x", fiscal_year=2025, account="REVENUE", value_krw=1,
                        fs_div="CFS", disclosed_at=date(2026, 3, 1), evidence_ids=[])


def test_event_allows_empty_evidence():
    e = M.Event(event_id="h", event_type="USER_HYPOTHETICAL", entity_id="x",
                event_date=date(2026, 1, 1), disclosed_at=None)
    assert e.evidence_ids == []


def _ev(**kw):
    base = dict(evidence_id="ev:1", source_type="DART_API", rcept_no=None, report_name=None, rcept_dt=None,
                bsns_year=None, api_endpoint=None, doc_locator=None, snippet=None, url=None)
    base.update(kw)
    return M.Evidence(**base)


def test_snippet_length_boundary():
    assert _ev(snippet="가" * 500).snippet
    with pytest.raises(ValidationError):
        _ev(snippet="가" * 501)


def test_evidence_filer_id_optional_and_required_fields():
    assert _ev().filer_id is None
    with pytest.raises(ValidationError):
        M.Evidence(evidence_id="ev:1", source_type="DART_API")


def test_default_lists_not_shared_between_instances():
    a = M.Entity(entity_id="1", kind="ORG", name_ko="a")
    b = M.Entity(entity_id="2", kind="ORG", name_ko="b")
    a.aliases.append("x")
    a.evidence_ids.append("e")
    assert b.aliases == [] and b.evidence_ids == []
    r1, r2 = _rel(), _rel()
    r1.props["k"] = 1
    assert r2.props == {}


def test_props_rejects_nested_values():
    with pytest.raises(ValidationError):
        _rel(props={"x": [1, 2]})


def test_json_roundtrip_is_stable():
    r = _rel(props={"share_ratio": 40.0, "shares": 8, "share_class": None})
    again = M.Relation.model_validate_json(r.model_dump_json())
    assert again == r and again.model_dump_json() == r.model_dump_json()
