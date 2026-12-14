"""The same machine, a different industry.

No wine, no duty per litre, no importer. A hand-tool brand, two countries, four
decisions. The runtime is unchanged — this file only supplies domain knowledge.

That is the point of the framework: the industry lives in post/ and pantry/,
and about ninety lines of YAML are enough to stand up a whole new adjutant.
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

from adjutant import Adjutant, Record, render_bench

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
    adjutant = Adjutant(HERE / "post", HERE / "pantry", today=TODAY)

    print(f"{adjutant.post.name}  ·  a different industry, the same runtime")
    print("=" * 70)
    print(f"mandate  {adjutant.post.mandate.strip()}")
    print(f"decisions {', '.join(d.id for d in adjutant.post.decisions)}")
    print(f"stages    {', '.join(s.id + ' ' + s.name for s in adjutant.post.stages)}")
    print()

    record = Record(id="NT-0001", post=adjutant.post.id, subject=SUBJECT)

    print("THE BENCH — identical report shape, entirely different ingredients")
    for market in CANDIDATES:
        print(render_bench(adjutant.post, market, adjutant.pantry))
    print()

    print("D1 first_market — two candidate lanes")
    for market in CANDIDATES:
        index = adjutant.pantry.resolve(market, "landed.cost_index")
        counters = adjutant.pantry.resolve(market, "channel.dealer_density")
        verdict = adjutant.evaluate("D1", market)
        print(f"  {adjutant.pantry.market_name(market):<10} cost index {index.value('—')}   "
              f"counters {counters.value('—')}   D1 {verdict.status}")
        for reason in verdict.reasons:
            print(f"             - {reason}")

    ranked = sorted(
        CANDIDATES,
        key=lambda m: adjutant.pantry.resolve(m, "landed.cost_index").value(99),
    )
    record.market = ranked[0]
    adjutant.settle_stage(record)
    record.touch(f"D1 resolved: {record.market} on landed cost", TODAY)

    for verdict in adjutant.live_verdicts(record):
        for role in verdict.missing + verdict.stale:
            record.blockers.append({
                "role": role,
                "label": adjutant.post.role_labels.get(role, role),
                "owner": "adjutant",
            })

    record.assumptions = ["dealer margin 30% (editable)", "12-month horizon (editable)"]
    record.next_action = {
        "label": "Source the certification body and lead time for Vietnam before pricing",
        "owner": "adjutant",
        "due": "2026-12-19",
    }

    print()
    print(adjutant.brief(record))


if __name__ == "__main__":
    main()
