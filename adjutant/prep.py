"""Preparation: what is on the bench before a number is computed.

Every agent framework is now a list of tools. Calling a tool is not the hard
part and it is not where the quality comes from. The hard part is knowing
whether the answer that came back may be used at all: a rate with no date, a
rule nobody sourced, two official sources that disagree by 12%.

So preparation is its own object. For each market the bench is enumerated —
which ingredients exist, which are past their freshness window, which are
recorded as absent, which are contested — and each one is stamped with the
decision it unlocks. An ingredient that unlocks no decision is not prepared
for; it is clutter, and :func:`orphans` will say so.

The states are deliberately not a percentage. "78% complete" invites a model to
proceed at 78%. "absent, and it blocks D5" does not.
"""

from __future__ import annotations

from dataclasses import dataclass

from .model import Decision, Post
from .pantry import ABSENT, CURRENT, Pantry

HAVE = "have"
STALE = "stale"
ABSENT_STATE = "absent"
CONTESTED = "contested"

# Worst first: a bench is read to find what is missing, not to admire what is there.
_ORDER = {HAVE: 0, CONTESTED: 1, STALE: 2, ABSENT_STATE: 3}


@dataclass
class Ingredient:
    """One fact role, its readiness, and the decisions it unlocks."""

    role: str
    label: str
    state: str
    scope: str                        # market | subject
    unlocks: tuple[str, ...]          # decision ids
    unlocks_by_name: tuple[str, ...]
    as_of: str
    authority: str
    fill: str                          # the cheapest honest way to close the gap
    note: str

    @property
    def ready(self) -> bool:
        return self.state == HAVE

    @property
    def market_scoped(self) -> bool:
        return self.scope == "market"


def index(post: Post) -> dict[str, list[Decision]]:
    """The reverse map that makes rule 02 mechanical: role -> decisions."""
    out: dict[str, list[Decision]] = {}
    for decision in post.decisions:
        for role in decision.needs:
            out.setdefault(role, []).append(decision)
    return out


def _state(resolved) -> str:
    fact = resolved.fact
    if fact is not None and fact.kind == "contested":
        return CONTESTED
    if resolved.status == ABSENT:
        return ABSENT_STATE
    if resolved.status == CURRENT:
        return HAVE
    return STALE


def _fill(resolved, label: str) -> str:
    fact = resolved.fact
    if fact is not None:
        if fact.note:
            return fact.note
        if fact.source_name:
            return f"re-source from {fact.source_name}"
    return f"no source on file for {label}"


def bench(post: Post, market: str, pantry: Pantry) -> list[Ingredient]:
    """Everything a live decision in this market needs, worst state first."""
    reverse = index(post)
    rows: list[Ingredient] = []
    for role in sorted(reverse):
        resolved = pantry.resolve(market, role)
        label = post.role_labels.get(role, role)
        rows.append(
            Ingredient(
                role=role,
                label=label,
                state=_state(resolved),
                scope="subject" if resolved.market == "subject" else "market",
                unlocks=tuple(d.id for d in reverse[role]),
                unlocks_by_name=tuple(d.name for d in reverse[role]),
                as_of=resolved.fact.as_of if resolved.fact else "",
                authority=resolved.fact.authority if resolved.fact else "unknown",
                fill=_fill(resolved, label),
                note=resolved.fact.note if resolved.fact else "",
            )
        )
    rows.sort(key=lambda i: (_ORDER[i.state], i.role))
    return rows


def summary(post: Post, market: str, pantry: Pantry) -> dict:
    """The bench, counted. Counts are honest; there is no weighted score.

    Only market-scoped ingredients are counted. The client's own facts are held
    by the record, and counting them here would flatter every row by exactly the
    same amount — the mistake `Pantry.coverage` already refuses to make.
    """
    rows = bench(post, market, pantry)
    counts = {state: 0 for state in _ORDER}
    client_held = 0
    for row in rows:
        if not row.market_scoped:
            client_held += 1
            continue
        counts[row.state] += 1
    market_rows = [row for row in rows if row.market_scoped]
    blocked = sorted({d for row in market_rows if not row.ready for d in row.unlocks})
    return {
        "market": market,
        "total": len(market_rows),
        "has": counts[HAVE],
        "stale": counts[STALE],
        "absent": counts[ABSENT_STATE],
        "contested": counts[CONTESTED],
        "client_held": client_held,
        "gaps": [row for row in market_rows if not row.ready],
        "blocked_decisions": blocked,
        "ready": counts[HAVE] == len(market_rows) and bool(market_rows),
    }


def orphans(post: Post, pantry: Pantry) -> list[tuple[str, str]]:
    """Pantry rows no decision asks for.

    Rule 02, enforced rather than promised: if nothing breaks without a fact,
    it should not be in the pantry. Collecting is not preparing.
    """
    needed = set(index(post))
    out: list[tuple[str, str]] = []
    for market in pantry.markets():
        for role in pantry.roles(market):
            if role not in needed:
                out.append((market, role))
    return out


def render(post: Post, market: str, pantry: Pantry, width: int = 34) -> str:
    """A bench as a human reads it: counts first, then what is missing."""

    def _clip(text: str, limit: int = 74) -> str:
        text = " ".join(text.split())
        return text if len(text) <= limit else text[: limit - 1] + "…"

    stats = summary(post, market, pantry)
    name = pantry.market_name(market)
    head = (
        f"{name:<12} {stats['has']}/{stats['total']} usable"
        f"   stale {stats['stale']}   absent {stats['absent']}"
        f"   contested {stats['contested']}"
        + (f"   (+{stats['client_held']} held by the client)" if stats["client_held"] else "")
    )
    lines = [head]
    for row in stats["gaps"]:
        unlock = ",".join(row.unlocks) or "—"
        lines.append(f"   {row.role[:width]:<{width}} unlocks {unlock:<10} {_clip(row.fill)}")
    if not stats["gaps"]:
        lines.append(f"   {'':<{width}} every ingredient on the bench is usable")
    return "\n".join(lines)
