"""The six objects an Adjutant post is made of.

Post, Decision, Fact, Stage, Record, Authority.
Nothing here knows an industry — no product, no jurisdiction, no unit of trade.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Any


# --------------------------------------------------------------------------
# Fact
# --------------------------------------------------------------------------

# Cognitive types. A fact is not just a value; it is a claim with a shelf life.
CONSTITUTIVE = "constitutive"    # slow-moving, must be authoritative, versioned
OBSERVATIONAL = "observational"  # a snapshot; always decaying
DERIVED = "derived"              # computed; inherits the uncertainty of its inputs
ABSENT = "absent"                # known to be unknown; must be representable
CONTESTED = "contested"          # two sources disagree; must surface, never averaged


@dataclass
class Fact:
    """A single dated claim, addressable by role."""

    role: str
    value: Any = None
    unit: str = ""
    kind: str = OBSERVATIONAL
    source: str = ""
    source_name: str = ""
    as_of: str = ""
    ttl_days: int = 365
    authority: str = "unknown"   # official | industry | client | estimate
    note: str = ""

    def age_days(self, today: date) -> int:
        return (today - date.fromisoformat(self.as_of)).days

    def is_stale(self, today: date) -> bool:
        if not self.as_of:
            return True
        return self.age_days(today) > self.ttl_days

    def is_assertable(self, today: date) -> bool:
        """A fact may be *shown* long after it stops being *used*."""
        return self.authority != "estimate" and not self.is_stale(today)


# --------------------------------------------------------------------------
# Decision
# --------------------------------------------------------------------------

@dataclass
class Decision:
    """The axiom. Everything else in a post is derived from these."""

    id: str
    name: str
    question: str
    stakes: dict = field(default_factory=dict)   # {"reversibility": low, "cost": high}
    failure_modes: list = field(default_factory=list)
    needs: list = field(default_factory=list)    # fact roles required to decide well
    gate: str = "judgment"                       # deterministic | judgment | human
    authority: str = "act"                       # act | ask | refuse

    def live_at(self, stage_id: str, stages: list) -> bool:
        for stage in stages:
            if stage.id == stage_id:
                return self.id in stage.live
        return False


# --------------------------------------------------------------------------
# Stage
# --------------------------------------------------------------------------

@dataclass
class Stage:
    """A set of decisions that are live given the prerequisites that exist.

    Stage is *inferred* from prerequisites, never declared by the user.
    """

    id: str
    name: str
    requires: list = field(default_factory=list)  # flags that must be true
    live: list = field(default_factory=list)      # decision ids
    exit_note: str = ""


# --------------------------------------------------------------------------
# Record
# --------------------------------------------------------------------------

@dataclass
class Record:
    """The durable unit of work. One record per opportunity, case, or account."""

    id: str
    post: str
    subject: dict = field(default_factory=dict)
    flags: dict = field(default_factory=dict)      # prerequisites observed, not asserted
    market: str = ""
    stage: str = ""
    evidence: list = field(default_factory=list)   # fact roles cited, with status
    blockers: list = field(default_factory=list)
    assumptions: list = field(default_factory=list)
    lessons: list = field(default_factory=list)    # learned clauses applied to this record
    next_action: dict = field(default_factory=dict)
    history: list = field(default_factory=list)

    def touch(self, note: str, today: date) -> None:
        self.history.append({"date": today.isoformat(), "note": note})

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Record":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


# --------------------------------------------------------------------------
# Post
# --------------------------------------------------------------------------

@dataclass
class Post:
    """The role definition: a mandate expressed as decisions."""

    id: str
    name: str
    version: str
    mandate: str
    subject_type: str
    decisions: list = field(default_factory=list)
    stages: list = field(default_factory=list)
    cadence: dict = field(default_factory=dict)
    metrics: list = field(default_factory=list)
    question_hints: dict = field(default_factory=dict)
    role_labels: dict = field(default_factory=dict)
    # subject fields that must be present before the profile counts as complete
    subject_required: list = field(default_factory=list)
    # condition field -> fact role, so learned clauses stay domain-free
    context_fields: dict = field(default_factory=dict)
    # subject keys copied into the clause context, e.g. a boolean the client stated
    context_subject: list = field(default_factory=list)

    def decision(self, decision_id: str) -> Decision:
        for d in self.decisions:
            if d.id == decision_id:
                return d
        raise KeyError(f"unknown decision: {decision_id}")

    def stage(self, stage_id: str) -> Stage:
        for s in self.stages:
            if s.id == stage_id:
                return s
        raise KeyError(f"unknown stage: {stage_id}")
