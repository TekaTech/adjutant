"""Adjutant — an agent is an adjutant, not a prompt.

    adjutant/

        post      the mandate, expressed as decisions
        pantry    dated claims, addressed by role
        gate      what a decision may do, given its consequence
        stage     which decisions are live, inferred from prerequisites
        record    the durable unit of work
        ask       questions attached to the decisions they would change
        brief     what changed since the last visit

Nothing in this package knows the industry. The industry lives in posts/ and
pantry/.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date
from pathlib import Path
from typing import Optional

import yaml

from .ask import BLOCKING, ENRICHING, questions
from .brief import render
from .gate import ASK, BLOCK, DEGRADED, PASS, REFUSE, Verdict, evaluate, evaluate_all
from .learn import (
    ACTIVE as CLAUSE_ACTIVE,
    RETIRED as CLAUSE_RETIRED,
    Clause,
    applicable,
    apply_to_score,
    blockers_from,
    growth_report,
    load_clauses,
    matches,
    notes_from,
    record_outcome,
)
from .model import (
    ABSENT,
    CONSTITUTIVE,
    CONTESTED,
    DERIVED,
    OBSERVATIONAL,
    Decision,
    Fact,
    Post,
    Record,
    Stage,
)
from .pantry import ABSENT as P_ABSENT, CURRENT, STALE, Pantry, Resolved
from .prep import Ingredient, bench as prep_bench, orphans as prep_orphans, render as render_bench, summary as prep_summary
from .stage import infer, observed_flags, requirements_gap

__all__ = [
    "Adjutant", "Post", "Decision", "Fact", "Stage", "Record", "Pantry",
    "Verdict", "evaluate", "evaluate_all", "infer", "questions", "render",
    "load_post", "load_record", "save_record",
    "Ingredient", "prep_bench", "prep_summary", "prep_orphans", "render_bench",
    "PASS", "DEGRADED", "BLOCK", "ASK", "REFUSE", "BLOCKING", "ENRICHING",
    "CONSTITUTIVE", "OBSERVATIONAL", "DERIVED", "CONTESTED", "ABSENT",
    "CURRENT", "STALE",
]


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------

def load_post(post_dir: str | Path) -> Post:
    post_dir = Path(post_dir)
    meta = yaml.safe_load((post_dir / "post.yaml").read_text(encoding="utf-8")) or {}
    decisions_raw = yaml.safe_load((post_dir / "decisions.yaml").read_text(encoding="utf-8")) or []
    stages_raw = yaml.safe_load((post_dir / "stages.yaml").read_text(encoding="utf-8")) or []

    decisions = [Decision(**d) for d in decisions_raw]
    stages = [Stage(**s) for s in stages_raw]

    return Post(
        id=meta["id"],
        name=meta["name"],
        version=str(meta.get("version", "0.1.0")),
        mandate=meta.get("mandate", ""),
        subject_type=meta.get("subject_type", "account"),
        decisions=decisions,
        stages=stages,
        cadence=meta.get("cadence", {}),
        metrics=meta.get("metrics", []),
        question_hints=meta.get("question_hints", {}),
        role_labels=meta.get("role_labels", {}),
        subject_required=meta.get("subject_required", []),
        context_fields=meta.get("context_fields", {}),
        context_subject=meta.get("context_subject", []),
    )


# --------------------------------------------------------------------------
# record persistence
# --------------------------------------------------------------------------

def save_record(record: Record, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")


def load_record(path: str | Path) -> Optional[dict]:
    path = Path(path)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# the adjutant
# --------------------------------------------------------------------------

class Adjutant:
    """Ties a post to a pantry and answers the four questions a role must answer."""

    def __init__(
        self,
        post_dir: str | Path,
        pantry_dir: str | Path,
        learned_dir: str | Path | None = None,
        today: Optional[date] = None,
    ):
        self.post = load_post(post_dir)
        self.pantry = Pantry(pantry_dir, today=today)
        self.today = self.pantry.today
        learned_root = Path(learned_dir) if learned_dir else Path(pantry_dir).parent / "learned"
        self.learned_path = Path(learned_root) / f"{self.post.id}.yaml"
        self.clauses = load_clauses(self.learned_path, self.post.id)

    # -- growth ------------------------------------------------------------

    def lesson_context(self, market: str, record: Record) -> dict:
        """The facts a learned condition may be evaluated against.

        Fields come from the post, so a clause can be written about cases or
        litres or pallets without the runtime knowing the difference.
        """
        context = {"market": market}
        for field in self.post.context_subject:
            context[field] = record.subject.get(field)
        for field, role in self.post.context_fields.items():
            context[field] = self.pantry.resolve(market, role).value(None)
        return context

    def lessons_for(self, market: str, record: Record) -> list[Clause]:
        return applicable(self.clauses, self.lesson_context(market, record))

    # -- preparation -------------------------------------------------------

    def bench(self, market: str) -> list[Ingredient]:
        """Every ingredient a live decision needs here, worst state first."""
        return prep_bench(self.post, market, self.pantry)

    def prep(self, market: str) -> dict:
        """The bench, counted. Counts, never a percentage — see prep.py."""
        return prep_summary(self.post, market, self.pantry)

    def orphans(self) -> list[tuple[str, str]]:
        """Pantry rows no decision asks for: rule 02, enforced."""
        return prep_orphans(self.post, self.pantry)

    # -- decisions ---------------------------------------------------------

    def evaluate(self, decision_id: str, market: str) -> Verdict:
        return evaluate(self.post.decision(decision_id), market, self.pantry)

    def live_verdicts(self, record: Record) -> list[Verdict]:
        stage = infer(self.post, record) if not record.stage else self.post.stage(record.stage)
        market = record.market
        if not market:
            return []
        return evaluate_all(stage.live, market, self.post, self.pantry)

    # -- stage -------------------------------------------------------------

    def settle_stage(self, record: Record) -> Stage:
        stage = infer(self.post, record)
        record.stage = stage.id
        return stage

    def next_stage_gap(self, record: Record) -> list[str]:
        return requirements_gap(self.post, record)

    # -- inquiry -----------------------------------------------------------

    def open_questions(self, record: Record) -> list[dict]:
        answered = set(record.subject.get("answered", []))
        verdicts = self.live_verdicts(record)
        return questions(self.post, record, verdicts, answered=answered)

    # -- loop --------------------------------------------------------------

    def brief(self, record: Record, prev: Optional[dict] = None) -> str:
        verdicts = self.live_verdicts(record)
        return render(
            self.post, record, verdicts, self.open_questions(record),
            prev=prev, today=self.today,
        )
