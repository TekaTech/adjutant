"""The same machine, a different industry.

No wine, no duty per litre, no importer. A hand-tool brand, two countries, four
decisions. The runtime is unchanged — this file only supplies domain knowledge.

That is the point of the framework: the industry lives in post/ and pantry/,
and about ninety lines of YAML are enough to stand up a whole new desk.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from desk import Desk, Record

TODAY = date(2026, 12, 14)
CANDIDATES = ["MY", "VN"]

SUBJECT = {
    "id": "NT-0001",
    "label": "Nordic Edge — cordless drill line",
    "brand": "Nordic Edge",
    "category": "cordless power tools",
    "has_importer": False,
}


def main() -> None:
    desk = Desk(HERE / "post", HERE / "pantry", today=TODAY)

    print(f"{desk.post.name}  ·  a different industry, the same runtime")
    print("=" * 70)
    print(f"mandate  {desk.post.mandate.strip()}")
    print(f"decisions {', '.join(d.id for d in desk.post.decisions)}")
    print(f"stages    {', '.join(s.id + ' ' + s.name for s in desk.post.stages)}")
    print()

    record = Record(id="NT-0001", post=desk.post.id, subject=SUBJECT)

    print("D1 first_market — two candidate lanes")
    for market in CANDIDATES:
        index = desk.pantry.resolve(market, "landed.cost_index")
        counters = desk.pantry.resolve(market, "channel.dealer_density")
        verdict = desk.evaluate("D1", market)
        print(f"  {desk.pantry.market_name(market):<10} cost index {index.value('—')}   "
              f"counters {counters.value('—')}   D1 {verdict.status}")
        for reason in verdict.reasons:
            print(f"             - {reason}")

    ranked = sorted(
        CANDIDATES,
        key=lambda m: desk.pantry.resolve(m, "landed.cost_index").value(99),
    )
    record.market = ranked[0]
    desk.settle_stage(record)
    record.touch(f"D1 resolved: {record.market} on landed cost", TODAY)

    for verdict in desk.live_verdicts(record):
        for role in verdict.missing + verdict.stale:
            record.blockers.append({
                "role": role,
                "label": desk.post.role_labels.get(role, role),
                "owner": "desk",
            })

    record.assumptions = ["dealer margin 30% (editable)", "12-month horizon (editable)"]
    record.next_action = {
        "label": "Source the certification body and lead time for Vietnam before pricing",
        "owner": "desk",
        "due": "2026-12-19",
    }

    print()
    print(desk.brief(record))


if __name__ == "__main__":
    main()
