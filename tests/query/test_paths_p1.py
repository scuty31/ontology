from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from kgraph.query.paths import PathFinder, _passes_share_filter


@pytest.mark.parametrize("kind,ratios,expected", [
    ("HOLDS_SHARES", [None], False), ("HOLDS_SHARES", ["-"], False),
    ("HOLDS_SHARES", [5.0], True), ("HOLDS_SHARES", [4.99], False),
    ("HOLDS_SHARES", [10, 4.99], False), ("GUARANTEES", [None], True),
])
def test_share_filter(kind, ratios, expected):
    path = SimpleNamespace(edges=[
        SimpleNamespace(rel_type=kind, props={"share_ratio": ratio}) for ratio in ratios
    ])
    assert _passes_share_filter(path, 5) is expected


@pytest.mark.parametrize("method,args", [("find_paths", ("a", "b")), ("exposure", ("a",))])
@pytest.mark.parametrize("params", [{"limit": True}, {"limit": False}, {"offset": True}])
def test_boolean_page_rejected(method, args, params):
    finder = PathFinder(Mock(), hub_ids=[])
    with pytest.raises(ValueError):
        getattr(finder, method)(*args, **params)


@pytest.mark.parametrize("ratio", [True, "5"])
def test_invalid_share_ratio_type(ratio):
    with pytest.raises(ValueError):
        PathFinder(Mock(), hub_ids=[]).exposure("a", min_share_ratio=ratio)
