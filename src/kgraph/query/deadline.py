"""Track the shared time budget for a group of graph queries."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from time import monotonic
from uuid import uuid4


class RequestTimeout(Exception):
    """No query time remains, or the database enforced a transaction timeout."""


@dataclass
class RequestBudget:
    started: float
    limit_s: float | None
    request_id: str
    query_count: int = 0
    last_query_ms: float | None = None
    last_query_text: str = ""


_budget: ContextVar[RequestBudget | None] = ContextVar("graph_request_budget", default=None)


@contextmanager
def request_deadline(seconds: float | None) -> Iterator[RequestBudget]:
    """Scope a graph deadline to this context and its worker threads."""
    budget = RequestBudget(monotonic(), seconds, uuid4().hex)
    token = _budget.set(budget)
    try:
        yield budget
    finally:
        _budget.reset(token)


def current_budget() -> RequestBudget | None:
    return _budget.get()


def remaining() -> float | None:
    budget = current_budget()
    if budget is None or budget.limit_s is None:
        return None
    return budget.limit_s - (monotonic() - budget.started)


def is_database_timeout(error: BaseException) -> bool:
    code = getattr(error, "code", "") or ""
    if "TransactionTimedOut" in code:
        return True
    left = remaining()
    return code.endswith("Transaction.Terminated") and left is not None and left <= 0
