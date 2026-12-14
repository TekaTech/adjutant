"""Gate evaluation: what a decision is allowed to do right now.

Gate *shape* follows consequence, never confidence.

    deterministic  -> missing or stale evidence means BLOCK. No judgment.
    human          -> always ASK before commitment, whatever the evidence says.
    judgment       -> proceed, but degrade: say what is assumed.

Authority then caps the gate:

    act     -> may complete without a human
    ask     -> a human must confirm before the decision has effect
    refuse  -> will not assert when evidence is missing, stale, or contested
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .model import Decision
from .pantry import ABSENT, CURRENT, Pantry

PASS = "PASS"
DEGRADED = "DEGRADED"
BLOCK = "BLOCK"
ASK = "ASK"
REFUSE = "REFUSE"


@dataclass
class Verdict:
    decision: str
    status: str
    missing: list = field(default_factory=list)
    stale: list = field(default_factory=list)
    reasons: list = field(default_factory=list)

    @property
    def blocked(self) -> bool:
        return self.status in (BLOCK, REFUSE)


def evaluate(decision: Decision, market: str, pantry: Pantry) -> Verdict:
    missing, stale = [], []
    for role in decision.needs:
        resolved = pantry.resolve(market, role)
        if resolved.status == ABSENT:
            missing.append(role)
        elif resolved.status != CURRENT:
            stale.append(role)

    reasons = []
    for role in missing:
        reasons.append(f"no source for {role}")
    for role in stale:
        reasons.append(f"{role} is past its freshness window")

    # --- authority refuses first: evidence discipline outranks eagerness ---
    if decision.authority == "refuse" and (missing or stale):
        return Verdict(decision.id, REFUSE, missing, stale, reasons)

    # --- deterministic gate: all or nothing ---
    if decision.gate == "deterministic":
        status = BLOCK if (missing or stale) else PASS
        return Verdict(decision.id, status, missing, stale, reasons)

    # --- human gate: never self-clearing ---
    if decision.gate == "human":
        extra = reasons + ["requires human confirmation before commitment"]
        return Verdict(decision.id, ASK, missing, stale, extra)

    # --- judgment gate: proceed, but say what is assumed ---
    status = DEGRADED if (missing or stale) else PASS
    return Verdict(decision.id, status, missing, stale, reasons)


def evaluate_all(decision_ids: list[str], market: str, post, pantry: Pantry) -> list[Verdict]:
    return [evaluate(post.decision(d), market, pantry) for d in decision_ids]


# Domain arithmetic deliberately does not live here. A duty per bottle, a landed
# cost, a margin floor — those belong to the post that needs them, because another
# industry will want a different formula over different units. The runtime only
# knows how to say "usable", "stale", and "absent".
