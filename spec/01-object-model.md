# 01 — The object model

Six objects. Nothing here is industry-specific.

---

## Post

The role definition.

```yaml
id: winesphere-pm
name: WineSphere Export PM
version: 0.1.0
subject_type: winery            # winery | account | case | shipment | ...
mandate: "Advance D1–D8 within the authority declared per decision."
cadence: {scan: weekly, review: monthly, reexamine: quarterly}
metrics: [follow_through_rate, question_yield, cost_per_qualified_record]
role_labels: { ... }            # short human names for missing facts
question_hints: { ... }         # the question to ask, per fact role
```

The mandate must be expressible as a decision set. If it cannot be, there is no
role yet.

---

## Decision

```yaml
- id: D5
  name: label_compliance
  question: Is the label legal for this market?
  stakes: {reversibility: none, cost: high}
  failure_modes:
    - container held at the border for a non-conforming back label
  needs: [reg.labelling_requirements]
  gate: deterministic
  authority: refuse
```

- `stakes.reversibility` — `none | low | medium | high`
- `needs` — fact **roles**, not market-specific fact ids. The same decision runs
  against any market; the pantry supplies the instances.
- `gate` × `authority` — see `00-rules.md`

---

## Fact

```yaml
duty.excise_per_l_alcohol:
  value: 88.0
  unit: SGD per litre of alcohol
  kind: constitutive
  source: https://file.go.gov.sg/dutiableitems.pdf
  source_name: Singapore Customs — List of Dutiable Goods (HS 2204)
  as_of: "2026-03-09"
  ttl_days: 365
  authority: official
  note: "Customs duty nil on HS 2204."
```

Freshness is `as_of + ttl_days`. A stale fact is still *shown*; it is no longer
*used*, and every decision that needs it degrades.

`as_of` means the date the source was published or last uprated. When a page is
undated, it means the date it was verified.

`authority` — `official | industry | client | estimate`. Estimates are never
assertable, only provisional.

### Cognitive types

| kind | decays | who owns it | example |
|---|---|---|---|
| `constitutive` | slowly, on policy change | an authority | excise rate, licence requirement |
| `observational` | constantly | whoever looked | an importer's current portfolio |
| `derived` | with its inputs | nobody — recompute it | duty per bottle |
| `absent` | n/a | the role, to fill | "Japan wine tax: not modelled" |
| `contested` | n/a | a human | two sources disagree |

`derived` is never stored. It is recomputed, because a stored derivation is a
fact that lies about its freshness.

---

## Stage

```yaml
- id: B
  name: Qualify
  requires: [wine.profile_complete, target.market_selected]
  live: [D2, D4, D5]
  exit_note: the market is viable and no blocking unknown remains
```

`requires` is evaluated against observed flags. The adjutant picks the **last** stage
whose requirements are all satisfied. Stages are ordered; they are not a funnel
graph and not a user selection.

---

## Record

One per unit of work. The only object that persists.

```json
{
  "id": "WS-0001",
  "post": "winesphere-pm",
  "subject": {"label": "...", "variety": "Shiraz", "abv": 14.5},
  "flags": {"market.qualified": false},
  "market": "HK",
  "stage": "B",
  "evidence": [{"role": "duty.excise_per_l_alcohol", "market": "HK", "status": "current"}],
  "blockers": [{"role": "trade.importer_count", "label": "shortlist of importers", "owner": "adjutant"}],
  "assumptions": ["FX AUD→SGD 0.87"],
  "next_action": {"label": "Ask two HK importers for a quote", "owner": "adjutant", "due": "2026-12-21"},
  "history": [{"date": "2026-12-14", "note": "D1 resolved: HK recommended"}]
}
```

Blockers carry an **owner**: `adjutant` (the role must source it) or `client` (only
they know it). This is the difference between a task list and an interrogation.

Assumptions are first-class and editable. A wrong-but-editable assumption costs
one tap; a wrong-but-hidden one costs the engagement.

---

## Brief

Rendered, not stored. It reports **change**, never a full state dump.

- first visit → "prep already on the adjutant"
- nothing moved → "no change worth your attention"
- otherwise → stage, market, blockers opened and cleared, next action

A brief that always shows the same full state teaches the client not to read it.

---

## The inquiry track

Questions are not a gate. They run alongside the work.

Every question carries the decision it would change:

```
(blocking)  What is the mandatory back-label wording?
            changes D5 · D5 refuses without it
```

Rules:

- `blocking` if a live decision is BLOCK or REFUSE without it
- `enriching` if a live decision merely DEGRADED
- asked once; an unanswered question is promoted to an assumption, and the adjutant
  stops raising it
- never ask for what the pantry can supply

The metric is **question yield**: of questions answered, the share that actually
changed a decision. Low yield means the role is interrogating instead of managing.
