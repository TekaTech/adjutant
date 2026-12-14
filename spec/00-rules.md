# 00 — The four rules

Each rule exists because a specific, predictable failure happens without it.
This file is the argument; `adjutant/` is the enforcement.

---

## Rule 1 — Decisions are the axiom

**Without it:** you build a dashboard of features, then discover nobody uses it,
because features do not have consequences and decisions do.

A feature list answers *"what can it do?"* A decision list answers *"what will it
get wrong, and what happens then?"* Only the second one can be governed.

Derivation, in order — this is the engine, not a checklist:

```
decision
  → failure mode        (what goes wrong if this is decided badly)
  → discriminating fact (which fact separates a good call from a bad one)
  → cognitive type      (how fast does that fact decay, and who must own it)
  → governance          (who may change it, and how is it versioned)
  → gate shape          (how much consequence before it needs a human or a block)
```

If a fact does not discriminate between two options, it is decoration. Delete it.

---

## Rule 2 — No fact without a decision

**Without it:** onboarding becomes a 40-field form, the client abandons it on
page two, and 70% of the pantry is never read by anything.

Every fact carries the decisions that consume it. This has two consequences
worth stating:

- **The pantry has a size limit derived from the post.** Not "collect everything
  about Singapore" — collect the nine roles the decisions require.
- **Coverage is measurable.** `2/7 roles sourced` is a meaningful sentence.

The corollary is the harder one: **absent is a state, not a zero.** A market row
with no excise rate must not be ranked last. It must be excluded, with the reason
stated. Zero is a claim; absent is honesty.

---

## Rule 3 — Gate shape follows consequence, not confidence

**Without it:** the agent states a duty rate it half-remembers with total
conviction, and the winery ships a container into a hold at the border.

Three gate shapes:

| Gate | Meaning | Use when |
|---|---|---|
| `deterministic` | missing or stale evidence means BLOCK. No judgment. | consequence is irreversible or legally bound |
| `judgment` | proceed, but degrade — say what is assumed | consequence is cheap and reversible |
| `human` | always ASK before commitment | the harm is real but the call is commercial |

Three authorities:

| Authority | Meaning |
|---|---|
| `act` | may complete without a human |
| `ask` | a human must confirm before the decision has effect |
| `refuse` | will not assert when evidence is missing, stale, or contested |

The divider is **reversibility × cost**. Never model confidence. A model is
sometimes right about irreversible things, and "sometimes" is the wrong number
of times.

`refuse` precedes `deterministic`: an authority that refuses returns REFUSE even
when the gate would merely BLOCK, because "come back with the fact" and "I will
not put my name on this" are different sentences.

---

## Rule 4 — Stage is inferred from prerequisites, never declared

**Without it:** the user has to select a mode ("I am in onboarding"), which moves
the hard part back onto the person the role was supposed to relieve. Worse, they
select wrong, and the adjutant gives stage-C advice to a stage-A winery — the exact
failure this whole design exists to prevent.

A stage is a **set of decisions that are live given what exists**. The adjutant
observes:

```
profile complete?  market chosen?  market qualified?  channel exists?  order exists?
```

…then activates the matching register. Nothing is asked. A winery with no
warehouse and no channel lands in Scan, and the adjutant behaves accordingly without
being told.
