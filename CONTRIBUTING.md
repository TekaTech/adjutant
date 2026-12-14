# Contributing

Thank you for looking. Adjutant is a small framework with a narrow thesis, and
contributions that sharpen the thesis are worth more than contributions that
widen the surface area.

Before anything else, read these two:

- `spec/00-rules.md` — the four rules. A change that violates one will be declined.
- `docs/OPERATING.md` — how the thing actually runs, step by step.

---

## Setup

Requires Python 3.11 or newer. One dependency.

```bash
git clone https://github.com/TekaTech/adjutant
cd adjutant
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Prove it works before you change it:

```bash
python examples/winesphere/run.py     # reference implementation, 8 decisions
python examples/distributor/run.py    # same runtime, different industry
python tests/check.py                 # invariants, what CI runs
```

Run the winesphere example **twice**. The second run must say
`no change worth your attention`. If it does not, the brief is printing state
instead of diffing, and that is a bug worth reporting before it is worth fixing.

---

## The one architectural rule

**The runtime is domain-free.**

Nothing under `adjutant/` may know an industry. No wine, no duty per litre, no
importer, no SKU, no case of twelve. Domain knowledge belongs in
`examples/<name>/post/` and `examples/<name>/pantry/`.

This is checked mechanically, not by review:

```bash
python tests/check.py     # greps the runtime for industry vocabulary
```

A pull request that needs a domain word inside `adjutant/` is a pull request
that has not found the right abstraction yet. The usual fix is a field on the
post, so a different industry can supply a different value for the same concept.

## Adding a post (a new industry, a new role)

Seven steps, in order — the same ones in the README, with the failure each one
prevents:

1. **Write the decisions first.** Not features, not skills. What must someone
   decide, and what breaks if they get it wrong? (`post/decisions.yaml`)
2. **Give each decision a gate and an authority.** Deterministic or judgment?
   `act`, `ask`, or `refuse`? If you cannot justify the authority by
   reversibility × cost, the decision is not understood yet.
3. **List the facts each decision needs**, as roles, before you have any of
   them. The list is the specification for the pantry.
4. **Write the stages** as prerequisites, never as a sequence of moods.
5. **Populate the pantry** — one market per file, every row dated and sourced,
   and `kind: absent` for everything you could not source. An empty file is
   better than a guessed number.
6. **Write `run.py`** with the domain arithmetic only. If you find yourself
   editing `adjutant/gate.py`, stop: you are putting policy where evidence goes.
7. **Run it twice.** The second brief must report no change.

A post that needs fewer than three decisions is usually a report, not a role.
See *When not to build an adjutant* in the README.

## Code style

- Standard library plus PyYAML. New dependencies need a paragraph of
  justification in the pull request — the framework's credibility rests partly
  on having almost nothing to trust.
- Type hints on public functions; dataclasses over dicts for anything that
  crosses a module boundary.
- No silent fallbacks. If something is unknown, return a state that says so —
  `absent` exists precisely so you never have to write `value or 0`.
- Comments explain *why*, in a sentence an operator would say out loud. The
  existing files are the reference for voice: dry, specific, no exclamation marks.

## Commits and pull requests

Conventional-ish, one idea per commit:

```
gate: refuse before deterministic, not after
prep: report client-held facts separately
docs: add operating manual
```

A pull request should state: what decision it improves, what it changes for the
operator, and what it deliberately does not do. Fill in the template; it is
short.

Every pull request must pass `python tests/check.py`. If you add a guarantee to
the docs, add the check that enforces it — a promise with no test is
documentation drift waiting to happen.

## Licensing of contributions

Inbound = outbound. By opening a pull request you agree that your contribution
is licensed under the MIT licence in `LICENSE`, and that you have the right to
grant it. Do not paste code you cannot license, and do not paste client data.

## What gets declined

- A capability that exists to make a demo look better than the evidence.
- Anything that lets a `refuse` decision clear itself.
- Anything that writes client data into the shared pantry.
- A readiness score, a confidence percentage, or any single number that
  summarises the bench. See `spec/03-preparation.md` for why.
- New runtime dependencies without a strong argument.

None of those are about difficulty. They are about keeping one claim true:
**a tool call is not evidence.**
