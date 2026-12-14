# 03 — Preparation

> A tool call is not evidence.

Every framework is now a list of tools, and every list is roughly the same list.
Retrieval, browsing, code execution, a connector to whatever the customer
already pays for. Calling them is commodity work.

What separates a professional from a fast amateur is not which tools they have.
It is what they refuse to compute with. A number with no date, a rule nobody
sourced, two official documents that disagree — an experienced operator stops
and closes the gap. A model that has been optimised for helpfulness tends to
proceed, and to sound equally confident either way.

Preparation is therefore a **step**, not a vibe.

---

## Why prep is a view, not an object

The six objects are durable: a post is written, a record persists, a clause
outlives the session. A bench is not. It is the join of two things that already
exist — `decision.needs` × `pantry.resolve(market, role)` — and it is
recomputed on every read, exactly like a derived fact.

Nothing is stored, so nothing can silently drift. There is no `bench.yaml` to
go stale, and no way to prepare once and coast.

```
Adjutant.prep(market)      -> counts, gaps, blocked decisions
Adjutant.bench(market)     -> Ingredient[]
Adjutant.orphans()         -> pantry rows no decision asks for
```

## The four states

| State | Set when | Who may clear it | Effect on gates |
|---|---|---|---|
| `have` | sourced, dated, inside its `ttl_days` | — | usable |
| `stale` | it existed and expired, or is `contested` | whoever owns the source | blocks `deterministic`; degrades `judgment` |
| `absent` | no source on file, recorded on purpose | the adjutant, by sourcing it | blocks `deterministic`; refuses under `refuse` |
| `contested` | two sources disagree | never by averaging | surfaced as both values, never one |

`absent` deserves emphasis. It is a **first-class fact**, not a missing key. The
difference is that an absent row carries a note describing the shape of the
hole — "Japan levies wine tax per litre on a tiered schedule, not modelled yet"
— which is what turns a blocker into a briefable question. An empty key
produces silence. A recorded absence produces work.

## Two invariants

1. **Every ingredient is stamped with the decision it unlocks.**
   `prep.index(post)` builds the reverse map, so the stamp is derived from the
   decisions rather than written by hand. If an ingredient unlocks nothing, it
   was never preparation — it was curiosity.

2. **The pantry may not hold facts no decision asks for.**
   `prep.orphans()` counts them per market. Rule 02 is not a style note; it is
   enforced, and the reference run prints the total on every execution.

Together these two make the pantry auditable in both directions: nothing needed
is missing without being named, and nothing present is unaccounted for.

## Why there is no score

A readiness percentage is the most tempting thing to add here, and it would
undo the whole design. "78% prepared" is an invitation to proceed at 78%. The
gates are built on consequence, not on confidence, so a scalar would smuggle
confidence back in through the side door.

The bench therefore reports **counts and identities**, never a weighted total:

```
Hong Kong    3/7 usable   stale 0   absent 4   (+2 held by the client)
```

The `(+2 held by the client)` is the same discipline applied to accounting. The
client's own facts — volume, FOB band — are held by the record, not by the
market. Counting them in the row would flatter every market by exactly the same
amount, and flattery that is uniform still produces a wrong denominator.

## What preparation is not

- **Not RAG.** Retrieval answers "what is similar?" Preparation answers "may I
  use this, for which decision, and is it still true?"
- **Not a data-quality dashboard.** A dashboard reports the state of the data.
  A bench reports the state of the *decision* the data is for, and goes quiet
  about ingredients no live decision needs.
- **Not an excuse to stall.** An absent ingredient blocks only the gate whose
  consequence demands it. The judgment-gated decisions still run, degraded, and
  say what they assumed. Preparation is not perfectionism; it is knowing which
  question is allowed to be answered approximately.
