# 02 — Growth

An adjutant that does not change is a calculator with an opinion. An adjutant that changes
silently is worse than either.

This is the layer that makes a role worth keeping: it accumulates, it corrects
itself, and it can show its work. The constraint is that every kind of growth has
a different blast radius, so each gets a different mechanism.

---

## Four kinds of growth

| Kind | What changes | Blast radius | Who may do it |
|---|---|---|---|
| **Pantry growth** | facts accumulate, get dated, get re-sourced | none — additive | the adjutant, alone |
| **Clause memory** | learned constraints on a decision | the record it fires on | the adjutant, but surfaced every time |
| **Precedent** | resolved records become retrievable cases | none — read-only | the adjutant, alone |
| **Post evolution** | the decision set itself changes | every future record | **human ratification only** |

The ordering is not stylistic. It goes from "cannot hurt anything" to "changes
what the role is", and the authority moves with it.

### 1. Pantry growth — accumulation

Every sourced fact is permanent capital. A rate resolved once is never researched
twice. The measurable form is coverage:

```
Singapore     2/7  ####
Hong Kong     3/7  ######
Japan         0/7
```

This is the cheapest growth and the one a client feels first, because the adjutant
stops re-asking the same things.

### 2. Clause memory — learned constraints

The workhorse. When a decision turns out wrong, the specific condition that
caused it is recorded as a **clause**: a narrow, declarative constraint on one
decision, with the evidence that produced it.

```yaml
- id: L-0001
  claim: >-
    Below 500 cases, a first landing in Hong Kong needs a consolidation partner
    before an importer will engage.
  when:
    all:
      - {field: market, op: eq, value: HK}
      - {field: volume_cases, op: lt, value: 500}
  effect:
    decision: D1
    action: block
    reason: consolidation partner required below 500 cases
  evidence: [WS-0000]
  support: 2
  contradict: 0
  retire_if: an HK specialist importer accepts a sub-container first order directly
```

Clauses are deliberately **local and additive**. They do not rewrite the post.
That is what makes them safe to accumulate: the role's definition stays stable
while its judgment sharpens.

Three effects worth distinguishing:

- `penalise` / `prefer` — nudges a ranking score. The advice may hold; the order moves.
- `block` — adds a blocker to the record. The advice holds; the **path** changes.
- `note` — advisory, changes nothing mechanically.

The most valuable of these is `block`. Experience usually should not flip your
recommendation — that is how advice becomes noise. It should refine the first
step. In the demo, one lesson changes the next action from *ask importers for a
quote* to *line up a consolidation partner first*. The destination holds; the
opening move moves.

### 3. Precedent — records as cases

Resolved records are retrievable: "last time a Barossa Shiraz at this band entered
Hong Kong, the importer wanted X." Precedent is retrieval, never a rule — it
informs a judgment without binding it.

### 4. Post evolution — the rare one

Sometimes the lesson is not "this condition is bad" but "we were missing a whole
decision" — a failure mode nobody had enumerated. That changes the post, which
invalidates the comparability of prior records.

So the adjutant **proposes**, and a human ratifies:

```
PROPOSED  add failure mode to D6
          "importer asks for 120-day terms with no LC"
          seen in WS-0007, WS-0011
          invalidates comparability of records before 2026-12-01
```

An adjutant that rewrites its own mandate is no longer a role. It is an unsupervised
process with a nice voice.

---

## The five safety rules

1. **Every clause carries its evidence.** A constraint with no record behind it is
   an opinion wearing a uniform.
2. **Confidence is Laplace-smoothed.** `(support + 1) / (support + contradict + 2)`.
   One case reads 0.67 and is labelled *hypothesis*; three cases read 0.80 and are
   labelled *adopted*. Nothing is ever 1.0.
3. **Every clause names what would retire it.** A belief with no falsifier is a
   superstition, and it will outlive the world that produced it.
4. **Contradiction decays; it never deletes.** Two contradictions below 50%
   precision retires the clause — and it stays in the file, marked RETIRED,
   because a wrong belief you can still read is worth more than one you forget.
5. **Scope is a post plus a subject class, never global.** One client's quirk must
   not become every client's rule. This is the single most important line in the
   file.

---

## What "sticking with the business" actually means

Not that the adjutant agrees more over time. That it:

- **stops re-asking** what it already knows (pantry)
- **stops repeating** what already failed (clauses)
- **recognises** a situation it has seen before (precedent)
- **says what it changed its mind about**, and why

The last one is the artifact that makes a client feel accompanied rather than
processed. A quarterly "what I learned and what I still don't know" report is
cheap to produce — the clauses and the coverage numbers are already there — and
it is the single most legible proof that the thing compounds.

---

## Metrics

| Metric | Reads | If it is bad |
|---|---|---|
| coverage per market | share of decision roles answerable | the pantry is thin; the role is guessing |
| clause precision | support / (support + contradict) | the adjutant is learning superstitions |
| clause fire rate | how often conditions match | conditions too broad, or the world repeats |
| question yield | of questions answered, share that changed a decision | interrogating instead of managing |
| follow-through rate | of surfaced opportunities, share a human pursued | generating plausible noise |

Clause precision is the one to watch first. An adjutant whose learned rules are usually
wrong gets *worse* with experience, and it will sound more confident while doing it.
