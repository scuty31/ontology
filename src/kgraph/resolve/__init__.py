"""F-08 엔터티 해소. 공개 인터페이스: Resolver, Resolution, resolve_relations (+ merge_duplicate_relations, MergeRule)."""
from kgraph.resolve.relations import (
    DuplicateRelationError,
    MergeRule,
    ResolveLog,
    merge_duplicate_relations,
    resolve_relations,
)
from kgraph.resolve.resolver import RESOLVER_VERSION, FuzzyParams, Resolution, Resolver

__all__ = [
    "Resolver", "Resolution", "FuzzyParams", "RESOLVER_VERSION", "resolve_relations", "merge_duplicate_relations",
    "MergeRule", "DuplicateRelationError", "ResolveLog",
]
