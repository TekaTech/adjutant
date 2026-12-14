"""The inquiry track.

Questions run concurrent with the work track. They are never a gate.
Each question is attached to the decision it would change, and carries the
reason it is being asked — because a question whose answer changes nothing
is a form field, not a question.
"""

from __future__ import annotations

from .gate import BLOCK, DEGRADED, REFUSE, Verdict
from .model import Post, Record

BLOCKING = "blocking"
ENRICHING = "enriching"

_FALLBACK = "provide {role}"


def questions(
    post: Post,
    record: Record,
    verdicts: list[Verdict],
    answered: set[str] | None = None,
) -> list[dict]:
    """Blocking first, then enriching. Deduplicated by role. Asked once only."""
    answered = answered or set()
    stage = post.stage(record.stage) if record.stage else post.stages[0]
    live = set(stage.live)

    by_role: dict[str, dict] = {}
    for verdict in verdicts:
        if verdict.decision not in live:
            continue
        decision = post.decision(verdict.decision)
        for role in verdict.missing + verdict.stale:
            if role in answered:
                continue
            kind = BLOCKING if verdict.status in (BLOCK, REFUSE) else ENRICHING
            text = post.question_hints.get(role, _FALLBACK.format(role=role))
            existing = by_role.get(role)
            if existing and existing["kind"] == BLOCKING:
                continue
            by_role[role] = {
                "role": role,
                "kind": kind,
                "text": text,
                "decision": decision.id,
                "decision_name": decision.name,
                "why": f"{decision.id} {verdict.status.lower()} without it",
            }

    order = {BLOCKING: 0, ENRICHING: 1}
    return sorted(by_role.values(), key=lambda q: order[q["kind"]])
