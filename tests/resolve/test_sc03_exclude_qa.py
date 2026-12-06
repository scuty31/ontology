"""T-48 QA 보강: 빈 name_clean 비제외, 결정성, 제외 행이 표본에 없음."""
from kgraph.resolve import sc03


def _pop(n=200):
    return [{
        "filer_id": f"F{i % 20:03d}", "filer_name": "x", "endpoint": "otrCprInvstmntSttus", "role": "dst",
        "name_raw": f"회사{i}", "name_clean": "" if i % 10 == 0 else f"c{i}", "method": "UNRESOLVED",
        "detail": "", "score": "0", "foreign_like": "", "entity_id": "", "entity_name": "", "entity_market": "",
        "candidate_source": "", "candidates": "", "relation_count": "1", "evidence_url": "",
        "resolver_version": "v",
    } for i in range(n)]


def test_empty_name_clean_not_used_for_exclusion():
    pop = _pop()
    prev = [pop[0]]  # name_clean == ""
    _, meta = sc03.make_sheet(pop, n=20, seed=1, exclude_rows=prev)
    assert meta["excluded_by_key"] == 1 and meta["excluded_by_name_clean"] == 0
    assert meta["population_size"] == 199


def test_deterministic_with_exclusion():
    pop, prev = _pop(), _pop()[:7]
    a, ma = sc03.make_sheet(pop, n=30, seed=3, generated_at="t", exclude_rows=prev)
    b, mb = sc03.make_sheet(list(reversed(pop)), n=30, seed=3, generated_at="t", exclude_rows=prev)
    assert a == b and ma == mb


def test_exclude_more_than_population_gives_empty_or_small():
    pop = _pop(10)
    rows, meta = sc03.make_sheet(pop, n=5, seed=1, exclude_rows=pop)
    assert rows == [] and meta["population_size"] == 0
