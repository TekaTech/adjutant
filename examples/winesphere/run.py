"""Reference run: one winery, one wine, three candidate markets, one decision.

This file is deliberately thin. All the machinery is in the adjutant package; all
the domain knowledge is in posts/ and pantry/. What happens here is only:

    1. bind the client's own facts (the overlay)
    2. measure how complete each market row is
    3. do the arithmetic a producer cannot do in their head
    4. let the gates speak
    5. write one opportunity record and print the brief

Run it twice. The second run is the interesting one: nothing changed, and the
adjutant says so.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from adjutant import (
    Adjutant,
    Record,
    apply_to_score,
    blockers_from,
    growth_report,
    load_record,
    render_bench,
    save_record,
)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# Domain arithmetic stays with the domain. The runtime knows "usable", "stale"
# and "absent"; only this example knows that a bottle holds 750ml at 14.5% ABV.
def duty_per_bottle(pantry, market: str, ml: float, abv: float) -> tuple[float, str]:
    excise = pantry.resolve(market, "duty.excise_per_l_alcohol")
    if not excise.usable or excise.fact is None:
        return 0.0, "unavailable"
    litres_of_alcohol = (ml / 1000.0) * (abv / 100.0)
    return round(float(excise.fact.value) * litres_of_alcohol, 2), "derived"

TODAY = date(2026, 12, 14)
RECORD_PATH = ROOT / "out" / "records" / "WS-0001.json"
CANDIDATES = ["SG", "HK", "JP"]

# --------------------------------------------------------------------------
# the subject: what only the client knows
# --------------------------------------------------------------------------

SUBJECT = {
    "id": "WS-0001",
    "label": "Redgum Hill — Barossa Shiraz 2021",
    "origin": "Barossa Valley, Australia",
    "variety": "Shiraz",
    "vintage": 2021,
    "abv": 14.5,
    "bottle_ml": 750,
    "profile_complete": True,
    "registrations": "none",
    "existing_relationships": "none",
}

SUBJECT_FACTS = {
    "wine.volume_cases": {
        "value": 400,
        "unit": "cases of 12",
        "kind": "constitutive",
        "authority": "client",
        "as_of": "2026-12-14",
        "ttl_days": 90,
        "note": "Committed export volume for the next 12 months.",
    },
    "wine.fob_band": {
        "value": 55.0,
        "unit": "AUD per bottle",
        "kind": "constitutive",
        "authority": "client",
        "as_of": "2026-12-14",
        "ttl_days": 90,
        "note": "Target FOB, ex-cellar.",
    },
}

# Assumptions, not facts. They are printed so the client can correct one
# without re-answering the rest.
ASSUMPTIONS = [
    "FX AUD→SGD 0.87 (editable)",
    "freight + insurance = 8% of FOB (editable)",
    "importer margin 35%, retail multiple 2.5x wholesale (editable)",
    "400 cases, no registrations, no existing relationships (client-stated)",
]

CLIENT_ROLES = {"price.retail_band", "channel.on_trade_depth", "wine.volume_cases", "wine.fob_band"}

# decisions that must be answerable before a market can enter the arithmetic
RANKABLE_ROLES = ["duty.excise_per_l_alcohol", "tax.gst_rate"]


# --------------------------------------------------------------------------
# arithmetic
# --------------------------------------------------------------------------

def landed(adjutant: Adjutant, market: str, fob_aud: float, ml: float, abv: float) -> dict | None:
    fx = 0.87
    freight = 0.08
    fob_local = fob_aud * fx
    pre = fob_local * (1 + freight)

    duty, provenance = duty_per_bottle(adjutant.pantry, market, ml, abv)
    if provenance == "unavailable":
        return None

    gst_fact = adjutant.pantry.resolve(market, "tax.gst_rate")
    gst = float(gst_fact.value()) if gst_fact.usable else 0.0

    cost = pre + duty
    return {
        "market": market,
        "fob_local": round(fob_local, 2),
        "landed_pre_duty": round(pre, 2),
        "duty": round(duty, 2),
        "duty_drag_pct": round(duty / pre * 100, 1) if pre else 0.0,
        "landed": round(cost, 2),
        "gst": round(cost * gst, 2),
        "shelf_2_5x": round(cost * 2.5, 2),
    }


def bar(rows: list[dict]) -> str:
    out = []
    header = f"{'market':<8}{'FOB':>9}{'landed':>9}{'duty':>8}{'drag%':>8}{'GST':>8}{'shelf@2.5x':>12}"
    out.append(header)
    out.append("-" * len(header))
    for r in rows:
        out.append(
            f"{market_name(r['market']):<8}"
            f"{r['fob_local']:>9.2f}{r['landed']:>9.2f}{r['duty']:>8.2f}"
            f"{r['duty_drag_pct']:>8.1f}{r['gst']:>8.2f}{r['shelf_2_5x']:>12.2f}"
        )
    return "\n".join(out)


_MARKET_NAMES: dict[str, str] = {}


def market_name(market: str) -> str:
    return _MARKET_NAMES.get(market, market)


# --------------------------------------------------------------------------
# run
# --------------------------------------------------------------------------

def main() -> None:
    adjutant = Adjutant(HERE / "post", HERE / "pantry", today=TODAY)
    adjutant.pantry.bind_subject(SUBJECT_FACTS)

    for market in adjutant.pantry.markets():
        _MARKET_NAMES[market] = adjutant.pantry.market_name(market)

    record = Record(id="WS-0001", post=adjutant.post.id, subject=SUBJECT)

    # -- 1. the bench -------------------------------------------------------
    # Before any number exists: what is prepared, and what it is prepared for.
    print("=" * 78)
    print("1. THE BENCH — what is prepared before anything is computed")
    print("=" * 78)
    all_roles = sorted({r for d in adjutant.post.decisions for r in d.needs})
    for market in CANDIDATES:
        print(render_bench(adjutant.post, market, adjutant.pantry))
    print("  every ingredient above is stamped with the decision it unlocks.")
    print("  an absent row is not a zero — it is a blocker and a question.")
    stray = adjutant.orphans()
    print(f"  pantry rows no decision asks for: {len(stray)} (rule 02, enforced)")
    print()

    # -- 2. arithmetic ------------------------------------------------------
    print("=" * 78)
    print("2. LANDED COST — what the producer cannot compute in their head")
    print("=" * 78)
    rows = []
    unrankable = []
    fob = SUBJECT_FACTS["wine.fob_band"]["value"]
    for market in CANDIDATES:
        row = landed(adjutant, market, fob, SUBJECT["bottle_ml"], SUBJECT["abv"])
        if row is None:
            unrankable.append(market)
        else:
            rows.append(row)

    rows.sort(key=lambda r: r["landed"])
    print(bar(rows))
    for market in unrankable:
        print(f"  {adjutant.pantry.market_name(market):<12} cannot enter the arithmetic: no duty row")
    print()

    # -- 2b. what experience does to that ranking ---------------------------
    print("=" * 78)
    print("2b. LEARNED CONSTRAINTS — the adjutant is not deciding this from scratch")
    print("=" * 78)
    best = min(r["landed"] for r in rows)
    fired: dict[str, list] = {}
    for r in rows:
        r["base"] = round(100 * best / r["landed"], 1)
        fired[r["market"]] = adjutant.lessons_for(r["market"], record)
        r["adjusted"], _ = apply_to_score(r["base"], fired[r["market"]])
        r["fired_ids"] = [c.id for c in fired[r["market"]]]

    header = f"{'market':<12}{'base':>7}{'lessons':>10}{'adjusted':>10}"
    print(header)
    print("-" * len(header))
    for r in rows:
        ids = ",".join(r["fired_ids"]) if r["fired_ids"] else "—"
        flag = "" if r["adjusted"] == r["base"] else "  <- changed"
        print(f"{adjutant.pantry.market_name(r['market']):<12}{r['base']:>7.1f}{ids:>10}{r['adjusted']:>10.1f}{flag}")
    fired_ids_all = {i for r in rows for i in r["fired_ids"]}
    inactive = [c for c in adjutant.clauses if c.status == "active" and c.id not in fired_ids_all]
    for clause in inactive:
        print(f"  {clause.id} not fired — its condition does not hold for this subject")
    print()

    # -- 3. the decision ----------------------------------------------------
    print("=" * 78)
    print("3. D1 first_market — judgment gate, act authority")
    print("=" * 78)
    ranked = sorted(rows, key=lambda r: -r["adjusted"])
    winner = ranked[0]
    for r in rows:
        verdict = adjutant.evaluate("D1", r["market"])
        print(f"  {adjutant.pantry.market_name(r['market']):<12} D1 {verdict.status}")
        for reason in verdict.reasons:
            print(f"               - {reason}")
    for market in unrankable:
        verdict = adjutant.evaluate("D1", market)
        print(f"  {adjutant.pantry.market_name(market):<12} D1 {verdict.status}")
        for reason in verdict.reasons:
            print(f"               - {reason}")

    low, high = ranked[0], ranked[-1]
    licence = adjutant.pantry.resolve(winner["market"], "reg.import_licence_required")
    licence_note = f"import licence: {licence.value('not sourced')}" if licence.usable else "import licence: not sourced"
    print()
    print(f"  RECOMMEND  {adjutant.pantry.market_name(winner['market'])} first")
    print(f"             landed cost {winner['landed']:.2f} vs {high['landed']:.2f} in "
          f"{adjutant.pantry.market_name(high['market'])}, i.e. "
          f"{(high['landed'] - winner['landed']) / winner['landed'] * 100:.0f}% higher to hold the same margin")
    print(f"             duty {winner['duty']:.2f}  gst {winner['gst']:.2f}  {licence_note}")
    print(f"             duty drag in {adjutant.pantry.market_name(high['market'])}: {high['duty_drag_pct']:.1f}% of ex-duty landed cost")
    print(f"  FLIP       if annual volume clears 2,000 cases and an importer is already secured,")
    print(f"             {adjutant.pantry.market_name(high['market'])} returns as first choice: deeper on-trade, more regional HQs")
    print()

    # -- 4. the refusal -----------------------------------------------------
    print("=" * 78)
    print("4. D5 label_compliance — deterministic gate, refuse authority")
    print("=" * 78)
    for market in ["JP", "HK"]:
        verdict = adjutant.evaluate("D5", market)
        print(f"  {adjutant.pantry.market_name(market):<12} {verdict.status}")
        for reason in verdict.reasons:
            print(f"               - {reason}")
    print("  A gate that cannot say no is a sales page, not an advisor.")
    print()

    # -- 5. the record ------------------------------------------------------
    record.market = winner["market"]
    stage = adjutant.settle_stage(record)
    record.touch(f"D1 resolved: {winner['market']} recommended", TODAY)

    verdicts = adjutant.live_verdicts(record)
    for verdict in verdicts:
        for role in verdict.missing + verdict.stale:
            owner = "client" if role in CLIENT_ROLES else "adjutant"
            label = adjutant.post.role_labels.get(role, role)
            record.blockers.append({"role": role, "label": label, "owner": owner})

    lesson_blockers = blockers_from(fired[record.market])
    record.blockers.extend(lesson_blockers)
    record.lessons = [
        {"id": c.id, "claim": c.claim, "effect": c.effect.get("reason") or c.effect.get("action")}
        for c in fired[record.market]
    ]

    record.assumptions = list(ASSUMPTIONS)
    market_name = adjutant.pantry.market_name(record.market)
    if lesson_blockers:
        # experience changes the *path*, not the advice. That is what sticking
        # with a business actually looks like: the destination holds, the first step moves.
        record.next_action = {
            "label": f"Line up a consolidation partner for a sub-container trial shipment to {market_name}",
            "owner": "adjutant",
            "due": "2026-12-19",
        }
    else:
        record.next_action = {
            "label": f"Ask two {market_name} specialist importers for a landed-cost quote at 400 cases",
            "owner": "adjutant",
            "due": "2026-12-21",
        }
    record.evidence = [
        {"role": "duty.excise_per_l_alcohol", "market": winner["market"], "status": "current"},
        {"role": "tax.gst_rate", "market": winner["market"], "status": "current"},
        {"role": "reg.import_licence_required", "market": winner["market"], "status": "current"},
    ]

    prev = load_record(RECORD_PATH)

    print("=" * 78)
    print("5. GROWTH — the layer that makes this worth keeping")
    print("=" * 78)
    # market-scoped only, so the growth report and the bench share a denominator
    market_roles = [i.role for i in adjutant.bench(CANDIDATES[0]) if i.market_scoped]
    coverage = [
        (adjutant.pantry.market_name(m), *adjutant.pantry.coverage(m, market_roles))
        for m in CANDIDATES
    ]
    print(growth_report(adjutant.clauses, coverage))
    print()

    print("=" * 78)
    print("6. THE BRIEF")
    print("=" * 78)
    print(adjutant.brief(record, prev))

    save_record(record, RECORD_PATH)
    print()
    print(f"record written -> {RECORD_PATH.relative_to(ROOT)}")
    print("run again to see a null report: 'no change worth your attention'")


if __name__ == "__main__":
    main()
