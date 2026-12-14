"""The pantry: dated claims, addressed by role, scoped by market.

Shared pantry (platform-maintained) is read by every post. A record's overlay
(client-specific knowledge) is never written back here.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Optional

import yaml

from .model import Fact

CURRENT = "current"
STALE = "stale"
ABSENT = "absent"


@dataclass
class Resolved:
    """A looked-up fact plus whether it may be *used* right now."""

    role: str
    market: str
    fact: Optional[Fact]
    status: str

    @property
    def usable(self) -> bool:
        return self.status == CURRENT

    def value(self, default=None):
        return self.fact.value if self.fact else default


class Pantry:
    def __init__(self, root: str | Path, today: Optional[date] = None):
        self.root = Path(root)
        self.today = today or date.today()
        self._markets: dict[str, dict] = {}
        self._subject: dict[str, Fact] = {}
        self._load()

    def bind_subject(self, facts: dict) -> None:
        """The client overlay: facts that belong to this record, not to a market.

        Subject facts are never written into the shared pantry. They live for the
        life of the record and are the client's to correct.
        """
        self._subject = {role: Fact(role=role, **payload) for role, payload in facts.items()}

    def _load(self) -> None:
        for path in sorted(self.root.glob("*.yaml")):
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            market_id = data.get("id") or path.stem.upper()
            facts = {}
            for role, payload in (data.get("facts") or {}).items():
                facts[role] = Fact(role=role, **payload)
            self._markets[market_id] = {
                "id": market_id,
                "name": data.get("name", market_id),
                "currency": data.get("currency", ""),
                "facts": facts,
            }

    # -- read -------------------------------------------------------------

    def markets(self) -> list[str]:
        return list(self._markets)

    def market_name(self, market_id: str) -> str:
        return self._markets.get(market_id, {}).get("name", market_id)

    def has_market(self, market_id: str) -> bool:
        return market_id in self._markets

    def roles(self, market: str) -> list[str]:
        """Every role this market row carries, including the absent ones.

        The absent ones are the expensive half: they are what a bench report is
        actually read for.
        """
        return sorted(self._markets.get(market, {}).get("facts", {}))

    def resolve(self, market: str, role: str) -> Resolved:
        # subject overlay wins: a fact about the client's own product is not a market fact
        if role in self._subject:
            fact = self._subject[role]
            status = CURRENT if not fact.is_stale(self.today) else STALE
            if fact.kind == "absent":
                status = ABSENT
            return Resolved(role, "subject", fact, status)

        bucket = self._markets.get(market)
        if not bucket:
            return Resolved(role, market, None, ABSENT)

        fact = bucket["facts"].get(role)
        if fact is None:
            return Resolved(role, market, None, ABSENT)
        if fact.kind == "absent":
            return Resolved(role, market, fact, ABSENT)
        if fact.kind == "contested":
            return Resolved(role, market, fact, STALE)
        if fact.is_stale(self.today):
            return Resolved(role, market, fact, STALE)
        return Resolved(role, market, fact, CURRENT)

    def coverage(self, market: str, roles: list[str]) -> tuple[int, int]:
        """(known, required) — the honest completeness of a *market* row.

        Subject facts are excluded: they belong to the record, not the market,
        and counting them would flatter every row equally.
        """
        bucket = self._markets.get(market)
        if not bucket:
            return 0, len(roles)
        known = 0
        for role in roles:
            fact = bucket["facts"].get(role)
            if fact and fact.kind not in ("absent", "contested") and not fact.is_stale(self.today):
                known += 1
        return known, len(roles)

    def write_derived(self, market: str, role: str, fact: Fact) -> None:
        """Derived facts live in memory only; they are recomputed, never stored."""
        if market in self._markets:
            self._markets[market]["facts"][role] = fact
