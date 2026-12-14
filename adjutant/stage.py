"""Stage inference.

A stage is not a funnel step and is not chosen by the user. It is the set of
decisions that are live given the prerequisites that currently exist.
"""

from __future__ import annotations

from .model import Post, Record, Stage


def observed_flags(post: Post, record: Record) -> dict[str, bool]:
    """The prerequisites the adjutant can actually observe.

    Never ask the user which stage they are in; look at what exists.
    The post declares what counts as a complete subject, so nothing here
    knows what industry the subject belongs to.
    """
    required = post.subject_required or ["label"]
    flags = {
        "subject.profile_complete": all(record.subject.get(field) for field in required),
        "target.market_selected": bool(record.market),
        "market.qualified": bool(record.flags.get("market.qualified")),
        "channel.exists": bool(record.flags.get("channel.exists")),
        "order.exists": bool(record.flags.get("order.exists")),
    }
    flags.update({k: bool(v) for k, v in record.flags.items()})
    return flags


def infer(post: Post, record: Record) -> Stage:
    flags = observed_flags(post, record)
    chosen = post.stages[0]
    for stage in post.stages:
        if all(flags.get(req, False) for req in stage.requires):
            chosen = stage
    return chosen


def requirements_gap(post: Post, record: Record) -> list[str]:
    """What is missing before the *next* stage opens. Shown, not asked."""
    stage = infer(post, record)
    flags = observed_flags(post, record)
    idx = [s.id for s in post.stages].index(stage.id)
    if idx + 1 >= len(post.stages):
        return []
    nxt = post.stages[idx + 1]
    return [req for req in nxt.requires if not flags.get(req, False)]
