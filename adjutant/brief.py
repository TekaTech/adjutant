"""The loop surface: a brief that reports *change*, not a dashboard of widgets.

The first thing a client should see on returning is what moved while they were
away. If nothing moved, say so plainly — a null report is a feature.
"""

from __future__ import annotations

from datetime import date

from .gate import Verdict
from .model import Post, Record


def _diff(prev: dict | None, record: Record) -> list[str]:
    if not prev:
        return ["first visit — prep already on the adjutant (see evidence below)"]

    changes = []
    if prev.get("stage") != record.stage:
        changes.append(f"stage {prev.get('stage') or '—'} → {record.stage}")
    if prev.get("market") != record.market:
        changes.append(f"target market {prev.get('market') or '—'} → {record.market or '—'}")

    old_blockers = {b.get("role") for b in prev.get("blockers", [])}
    new_blockers = {b.get("role") for b in record.blockers}
    for role in sorted(new_blockers - old_blockers):
        changes.append(f"new blocker: {role}")
    for role in sorted(old_blockers - new_blockers):
        changes.append(f"cleared: {role}")

    if prev.get("next_action", {}).get("label") != record.next_action.get("label"):
        changes.append("next action changed")

    return changes or ["no change worth your attention"]


def render(
    post: Post,
    record: Record,
    verdicts: list[Verdict],
    open_questions: list[dict],
    prev: dict | None = None,
    today: date | None = None,
) -> str:
    today = today or date.today()
    stage = post.stage(record.stage) if record.stage else post.stages[0]
    subject = record.subject

    lines: list[str] = []
    add = lines.append

    add(f"ADJUTANT  {post.name}  ·  {today.isoformat()}")
    add(f"record  {record.id}")
    add(f"subject {subject.get('label', '—')}")
    add(f"stage   {stage.id} · {stage.name}")
    add(f"market  {record.market or 'not yet chosen'}")
    add("")

    add("WHAT CHANGED")
    for change in _diff(prev, record):
        add(f"  · {change}")
    add("")

    if record.next_action:
        add("NEXT ACTION")
        add(f"  → {record.next_action.get('label', '—')}")
        if record.next_action.get("owner"):
            add(f"    owner: {record.next_action['owner']}   due: {record.next_action.get('due', '—')}")
        add("")

    gated = [v for v in verdicts if v.status != "PASS"]
    if gated:
        add("GATES")
        for verdict in gated:
            decision = post.decision(verdict.decision)
            add(f"  {verdict.status:<8} {decision.id} {decision.name}")
            for reason in verdict.reasons:
                add(f"           - {reason}")
        add("")

    if record.lessons:
        add("LESSONS APPLIED")
        for lesson in record.lessons:
            add(f"  {lesson.get('id')}  {lesson.get('claim', '')}")
            if lesson.get("effect"):
                add(f"           effect: {lesson['effect']}")
        add("")

    if record.blockers:
        add("BLOCKERS")
        for blocker in record.blockers:
            owner = blocker.get("owner", "adjutant")
            add(f"  [{owner}] {blocker.get('label', blocker.get('role'))}")
        add("")

    if record.assumptions:
        add("ASSUMPTIONS (editable)")
        for assumption in record.assumptions:
            add(f"  ~ {assumption}")
        add("")

    if open_questions:
        add("OPEN QUESTIONS")
        for question in open_questions:
            add(f"  ({question['kind']}) {question['text']}")
            add(f"           changes {question['decision']} · {question['why']}")
        add("")

    return "\n".join(lines)
