"""Bounded, order-preserving fan-out for independent provider calls.

Used only for work that does not depend on another result (e.g. separate chunks of chickens in the
same stage). Dependent stages (reasoning -> verification) are never run through this.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")
R = TypeVar("R")


def map_bounded(fn: Callable[[T], R], items: Iterable[T], limit: int) -> list[R]:
    """fn(item) for each item, at most `limit` at a time, results in input order.

    limit <= 1 (or a single item) runs inline: no thread is created. An exception raised by `fn`
    propagates to the caller exactly as in a plain loop.
    """
    items = list(items)
    if limit <= 1 or len(items) <= 1:
        return [fn(i) for i in items]
    with ThreadPoolExecutor(max_workers=min(limit, len(items)), thread_name_prefix="ai") as pool:
        return list(pool.map(fn, items))
