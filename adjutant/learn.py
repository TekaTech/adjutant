"""Growth: how an adjutant gets better without becoming unpredictable.

A colleague improves because they keep a filing cabinet, write post-mortems,
build checklists, and stop repeating a mistake. Four mechanisms, in order of
how much they are allowed to change:

    pantry growth     facts accumulate            additive, always safe
    clause memory     learned constraints         additive, reviewable, reversible
    precedent         resolved records as cases   retrieval, never rules
    post evolution    the decision set changes    rare, proposed, human-ratified

Rules that keep it honest:

    * every clause carries the evidence that created it
    * confidence is Laplace-smoothed: one case is a hypothesis, not a truth
    * every clause names what would retire it
    * a clause can be contradicted, and contradiction decays it
    * clauses are scoped to a post and a subject class, never global

The last one matters most. One client's quirk must not become everyone's rule.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

ACTIVE = "active"
RETIRED = "retired"

PENALISE = "penalise"
PREFER = "prefer"
BLOCK = "block"
NOTE = "note"


# --------------------------------------------------------------------------
# condition evaluation — a small declarative DSL, never eval()
# --------------------------------------------------------------------------

def _compare(left, op: str, right) -> bool:
    if op == "eq":
        return left == right
    if op == "ne":
        return left != right
    if op == "lt":
        return left is not None and left < right
    if op == "lte":
        return left is not None and left <= right
    if op == "gt":
        return left is not None and left > right
    if op == "gte":
        return left is not None and left >= right
    if op == "in":
        return left in right
    if op == "not_in":
        return left not in right
    raise ValueError(f"unknown operator: {op}")


def matches(when: dict, context: dict) -> bool:
    """`all` must all hold; `any` must hold at least one, if given."""
    for predicate in when.get("all", []):
        if not _compare(context.get(predicate["field"]), predicate["op"], predicate["value"]):
            return False
    any_of = when.get("any", [])
    if any_of and not any(
        _compare(context.get(p.get("field")), p["op"], p["value"]) for p in any_of
    ):
        return False
    return True


# --------------------------------------------------------------------------
# clause
# --------------------------------------------------------------------------

@dataclass
class Clause:
    id: str
    claim: str
    when: dict
    effect: dict
    evidence: list = field(default_factory=list)   # record ids this came from
    support: int = 0                               # times it was right
    contradict: int = 0                            # times it was wrong
    fires: int = 0                                 # times its condition matched
    created: str = ""
    retire_if: str = ""
    status: str = ACTIVE
    scope: dict = field(default_factory=dict)

    @property
    def confidence(self) -> float:
        """Laplace-smoothed. One observation is a hypothesis, not a finding."""
        return round((self.support + 1) / (self.support + self.contradict + 2), 2)

    @property
    def precision(self) -> float | None:
        total = self.support + self.contradict
        return round(self.support / total, 2) if total else None

    @property
    def provisional(self) -> bool:
        return self.support < 3


def load_clauses(path: str | Path, post_id: str) -> list[Clause]:
    path = Path(path)
    if not path.exists():
        return []
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    clauses = []
    for item in raw:
        clause = Clause(**item)
        if clause.scope.get("post") and clause.scope["post"] != post_id:
            continue
        clauses.append(clause)
    return clauses


def applicable(clauses: list[Clause], context: dict) -> list[Clause]:
    return [c for c in clauses if c.status == ACTIVE and matches(c.when, context)]


# --------------------------------------------------------------------------
# applying clauses
# --------------------------------------------------------------------------

def apply_to_score(base: float, fired: list[Clause]) -> tuple[float, list[str]]:
    score = base
    notes = []
    for clause in fired:
        action = clause.effect.get("action")
        if action == PENALISE:
            score -= abs(float(clause.effect.get("weight", 0)))
            notes.append(clause.id)
        elif action == PREFER:
            score += abs(float(clause.effect.get("weight", 0)))
            notes.append(clause.id)
    return round(score, 1), notes


def blockers_from(fired: list[Clause]) -> list[dict]:
    out = []
    for clause in fired:
        if clause.effect.get("action") == BLOCK:
            out.append({
                "role": f"lesson:{clause.id}",
                "label": clause.effect.get("reason", clause.claim),
                "owner": "adjutant",
                "lesson": clause.id,
            })
    return out


def notes_from(fired: list[Clause]) -> list[str]:
    return [c.claim for c in fired if c.effect.get("action") == NOTE]


# --------------------------------------------------------------------------
# recording outcomes — the loop that makes a clause trustworthy or not
# --------------------------------------------------------------------------

def record_outcome(clause: Clause, correct: bool) -> Clause:
    """One observation. Never deletes; only moves confidence."""
    clause.fires += 1
    if correct:
        clause.support += 1
    else:
        clause.contradict += 1
    if clause.contradict >= 2 and clause.precision is not None and clause.precision < 0.5:
        clause.status = RETIRED
    return clause


# --------------------------------------------------------------------------
# reporting
# --------------------------------------------------------------------------

def growth_report(clauses: list[Clause], coverage: list[tuple[str, int, int]]) -> str:
    lines = ["GROWTH — what this adjutant has learned, and how sure it is", ""]

    active = [c for c in clauses if c.status == ACTIVE]
    retired = [c for c in clauses if c.status == RETIRED]

    if active:
        for clause in sorted(active, key=lambda c: -c.confidence):
            state = "hypothesis" if clause.provisional else "adopted"
            prec = f"{clause.precision:.2f}" if clause.precision is not None else "—"
            lines.append(f"  {clause.id}  {state:<10} confidence {clause.confidence:.2f}  precision {prec}")
            lines.append(f"        {clause.claim}")
            if clause.retire_if:
                lines.append(f"        retires if: {clause.retire_if}")
    else:
        lines.append("  nothing learned yet")

    if retired:
        lines.append("")
        for clause in retired:
            lines.append(f"  {clause.id}  RETIRED    precision {clause.precision} — kept as a warning, not a rule")
            lines.append(f"        {clause.claim}")

    lines.append("")
    lines.append("  pantry coverage (share of decision roles this adjutant can answer):")
    for name, known, required in coverage:
        pct = (known / required * 100) if required else 0
        bar = "#" * int(pct / 5)
        lines.append(f"    {name:<12} {known:>2}/{required}  {bar}")

    return "\n".join(lines)
