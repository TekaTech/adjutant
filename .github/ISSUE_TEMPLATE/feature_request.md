---
name: Feature or design proposal
about: A decision that is not being made well, or a rule that needs changing
title: ""
labels: design
---

## Which decision does this improve?

<!-- Name it. "D5 label_compliance" or "the bench is unreadable at 40 rows". -->

## What breaks today

<!-- The concrete failure, not the missing feature. -->

## Does it touch a rule?

The four rules live in `spec/00-rules.md`. Say which one this proposal
strengthens, and what it costs:

- [ ] 01 — decisions are the axiom
- [ ] 02 — no fact without a decision
- [ ] 03 — gate shape follows consequence, not confidence
- [ ] 04 — stage is inferred, never declared
- [ ] None — this is additive

## What it deliberately does not do

<!-- The scope you are NOT asking for. This section saves the most time. -->

## Would it survive the tests?

- [ ] The runtime stays domain-free (`adjutant/` gains no industry vocabulary)
- [ ] No readiness score or confidence percentage is introduced
- [ ] A `refuse` decision still cannot clear itself
- [ ] `python tests/check.py` will still pass, or the check is updated with the claim
