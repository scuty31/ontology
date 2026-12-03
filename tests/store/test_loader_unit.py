"""F-09 단위 테스트(Neo4j 불필요): 속성 변환, 파생 속성, 설정 검사, 허브 설정, DDL 정책."""
from __future__ import annotations

from datetime import date

import pytest

from kgraph.common.config import MissingSettingError, Settings
from kgraph.common.models import Entity, Relation
from kgraph.store import schema
from kgraph.store.loader import GraphLoader, load_hub_ids


def _rel(**kw) -> Relation:
    base = dict(relation_id="rel:x", rel_type="HOLDS_SHARES", src_id="1", dst_id="2", props={},
                basis_date=date(2025, 12, 31), disclosed_at=date(2026, 3, 18), method="STRUCTURED_API",
                confidence=1.0, evidence_ids=["ev:1"])
    base.update(kw)
    return Relation(**base)


def test_requires_neo4j_settings():
    with pytest.raises(MissingSettingError) as ei:
        GraphLoader(Settings(_env_file=None))
    assert "NEO4J_URI" in str(ei.value) and "NEO4J_PASSWORD" in str(ei.value)


def test_shares_renamed_to_share_count_and_typed():
    p = GraphLoader.relation_props(_rel(props={"shares": 7000000.0, "share_ratio": 35, "is_related_party": True,
                                              "share_class": "COMMON"}))
    assert p["share_count"] == 7000000 and isinstance(p["share_count"], int)
    assert p["share_ratio"] == 35.0 and isinstance(p["share_ratio"], float)
    assert "shares" not in p and "is_related_party" not in p
    assert p["share_class"] == "COMMON"
    assert p["book_value_krw"] is None   # 이전 적재의 값이 남지 않게 명시적 null


@pytest.mark.parametrize("props,reason", [
    ({"shares": 1.5}, "invalid_props"),
    ({"shares": "abc"}, "invalid_props"),
    ({"share_ratio": 120}, "invalid_share_ratio"),
    ({"share_ratio": "x"}, "invalid_props"),
    ({"share_class": "WEIRD"}, "invalid_props"),
    ({"holder_role": "BOSS"}, "invalid_props"),
])
def test_invalid_props_rejected(props, reason):
    with pytest.raises(ValueError) as ei:
        GraphLoader.relation_props(_rel(props=props))
    assert str(ei.value) == reason


def test_m2_date_props_become_dates():
    p = GraphLoader.relation_props(_rel(rel_type="GUARANTEES", props={"start_date": "2025-01-02", "amount_krw": 10}))
    assert p["start_date"] == date(2025, 1, 2) and p["amount_krw"] == 10


def test_entity_derived_props():
    p = GraphLoader.entity_props(Entity(entity_id="1", kind="ORG", name_ko="가온전자", name_en="Gaon", aliases=["가온"],
                                        induty_code="26429", market="KOSPI"))
    assert p["search_text"] == "가온전자 Gaon 가온"
    assert p["ksic_div2"] == "26"
    p2 = GraphLoader.entity_props(Entity(entity_id="2", kind="PERSON", name_ko="김가온"))
    assert p2["ksic_div2"] is None and p2["search_text"] == "김가온"


def test_hub_file_format(tmp_path, ):
    f = tmp_path / "h.yaml"
    f.write_text("hubs:\n  - '00126380'\n  - {entity_id: '00164779', name: x}\n", encoding="utf-8")
    assert load_hub_ids(f) == ["00126380", "00164779"]
    f.write_text("hubs: []\n", encoding="utf-8")
    assert load_hub_ids(f) == []
    assert load_hub_ids(tmp_path / "none.yaml") == []
    f.write_text("hubs:\n  - {name: x}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_hub_ids(f)


def _check_hub_file_well_formed(path) -> None:
    import re

    import yaml

    ids = load_hub_ids(path)
    assert isinstance(ids, list) and all(isinstance(i, str) for i in ids)
    assert len(ids) == len(set(ids)), "duplicate hub entity_id"
    for i in ids:
        assert re.fullmatch(r"\d{8}", i), f"not an 8-digit corp_code: {i!r}"
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for item in raw.get("hubs") or []:
        if isinstance(item, dict):
            assert item.get("entity_id") and item.get("name"), f"missing entity_id/name: {item!r}"


def test_repo_hub_file_is_well_formed(tmp_path):
    from pathlib import Path
    _check_hub_file_well_formed(Path(__file__).resolve().parents[2] / "config" / "hub_nodes.yaml")
    empty = tmp_path / "hub_nodes.yaml"
    empty.write_text("version: 1\nhubs: []\n", encoding="utf-8")
    _check_hub_file_well_formed(empty)


def test_ddl_has_no_enterprise_only_constraints():
    allddl = " ".join([*schema.NODE_CONSTRAINT_DDL, *schema.NODE_INDEX_DDL, *schema.RELATION_DDL,
                       *schema.RELATION_UNIQUE_DDL, schema.fulltext_ddl("cjk")])
    for banned in ("NODE KEY", "RELATIONSHIP KEY", "IS NOT NULL", "IS ::", "apoc"):
        assert banned not in allddl


def test_reserved_relation_props_and_source_row_count():
    props = GraphLoader.relation_props(_rel(props={
        "relation_id": "wrong", "valid_to": "2030-01-01", "confidence": 0, "source_row_count": 3,
    }))
    assert not {"relation_id", "valid_to", "confidence"} & props.keys()
    assert props["source_row_count"] == 3 and type(props["source_row_count"]) is int
    assert GraphLoader.relation_props(_rel())["source_row_count"] is None
    with pytest.raises(ValueError, match="invalid_props"):
        GraphLoader.relation_props(_rel(props={"source_row_count": 1}))


def test_duplicate_relation_id_across_batches(monkeypatch):
    from kgraph.store import loader as loader_module

    loader = object.__new__(GraphLoader)
    existing = {"1", "2", "ev:1"}
    writes = []
    monkeypatch.setattr(loader, "_existing", lambda query, ids: set(ids) & existing)
    monkeypatch.setattr(loader, "_run", lambda query, **params: writes.extend(params["rows"]))
    monkeypatch.setattr(loader_module, "_batches", lambda items: ([item] for item in items))
    stats = loader.load_relations(iter([_rel(), _rel(props={"shares": 999})]))
    assert (stats.inserted, stats.updated, stats.rejected) == (1, 0, 1)
    assert stats.reject_reasons == {"duplicate_relation_id": 1}
    assert len(writes) == 1 and writes[0]["props"]["share_count"] is None
