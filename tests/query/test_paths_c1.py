from unittest.mock import Mock

import pytest

from kgraph.common.models import Entity, Path
from kgraph.query import paths


@pytest.mark.parametrize("operation", ["paths", "exposure"])
@pytest.mark.parametrize("limit", [1, 2, 3])
@pytest.mark.parametrize("row_cap", [2, 3])
def test_candidate_limit_after_grouping(monkeypatch, operation, limit, row_cap):
    rows = [{"path_ids": ["start", target]} for target in ("a", "b", "a")]
    svc = Mock()
    svc._run.return_value = rows
    finder = paths.PathFinder(svc, hub_ids=[])
    monkeypatch.setattr(paths, "MAX_PATH_ROWS", row_cap)

    def representative_paths(group, confidence):
        targets = sorted({row["path_ids"][-1] for row in group})
        return [Path(path_id=t, node_ids=["start", t], hops=1, edges=[]) for t in targets]

    monkeypatch.setattr(finder, "_paths", representative_paths)
    monkeypatch.setattr(finder, "_entities", lambda ids: [
        Entity.model_construct(entity_id=t, name_ko=t) for t in ids
    ])
    result = (finder.find_paths("start", "end", limit=limit) if operation == "paths"
              else finder.exposure("start", limit=limit))
    assert len(result) == min(2, limit)
    assert finder.last_query_info["result_candidates"] == 2
    assert finder.last_query_info["result_limited"] is (2 > limit)
    assert finder.last_query_info["truncated"] is (len(rows) > row_cap)
