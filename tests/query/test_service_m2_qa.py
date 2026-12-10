"""Independent acceptance of F-11 source separation and exposure aggregation."""
from datetime import date

import pytest


@pytest.mark.neo4j
def test_parallel_disclosures_remain_visible_but_exposure_uses_only_self_filed_guarantees(svc, loaded, mini):
    original = next(row for row in mini["relations"] if row.relation_id == "rel:0207202560000001")
    proof = next(row for row in mini["evidence"] if row.evidence_id == original.evidence_ids[0])
    outside = proof.model_copy(update={"evidence_id": "ev:test-m2-other", "filer_id": original.dst_id})
    assert loaded.load_evidence([outside]).inserted == 1
    self_filed = original.model_copy(update={
        "relation_id": "rel:test-m2-self",
        "props": {**original.props, "amount_orig": 15_000_000_000,
                  "amount_krw": 15_000_000_000, "amount_basis": "BALANCE"},
    })
    other_filed = original.model_copy(update={
        "relation_id": "rel:test-m2-other", "evidence_ids": [outside.evidence_id],
    })
    assert loaded.load_relations([self_filed, other_filed]).inserted == 2
    as_of = date(2026, 12, 1)
    rows = svc.get_relations(original.src_id, ["GUARANTEES"], direction="OUT", as_of=as_of)
    assert {row.relation_id for row in rows if row.dst_id == original.dst_id} == {
        original.relation_id, self_filed.relation_id, other_filed.relation_id,
    }
    result = svc.get_exposure_ratio(original.src_id, original.dst_id, as_of=as_of)
    assert result.guarantee_krw_by_basis == {"LIMIT": 50_000_000_000, "BALANCE": 15_000_000_000, "UNSPECIFIED": 0}
    assert result.guarantee_krw == 65_000_000_000
    assert result.exposure_krw == 95_000_000_000
    assert result.ratio == 95_000_000_000 / 800_000_000_000
