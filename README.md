# Adjutant

### Every business gets a task force on day one.

---

You have decided to sell beyond your home market. You have a product, a price
sheet, and no channel. No warehouse. No importer. No idea which country to try
first — only a suspicion that the answer is not "all of them."

Every tool you open asks you to fill in a profile before it will help. Forty
fields, a getting-started tour, and a dashboard that stays empty until you do the
work the tool was supposed to do.

Adjutant doesn't. It opens a record, and starts.

By the time you sign in, someone has costed two markets, excluded a third because
nobody had a sourced rate for it, and written down exactly what it needs from you:
two questions, not forty. That is not a demo. That is the first hour of a job.

---

## A task force, not a copilot

A copilot helps you do your work. A task force is assigned one mission and is
accountable for it.

That difference is not branding. It is the whole architecture:

| A task force has | Adjutant has | What it prevents |
|---|---|---|
| a **mission** | a mandate, expressed as decisions | wandering |
| **rules of engagement** | `act` / `ask` / `refuse` per decision | overreach |
| **standing orders** | the post — written down, versioned | improvisation |
| an **after-action report** | the record — what happened, and why | amnesia |
| **lessons learned** | clause memory with confidence and a retirement condition | repeating a mistake |
| a **duty log** | the brief — what changed since you last looked | "what have you been doing all week?" |

Most agent frameworks answer *"what can it do?"*

Adjutant answers *"what is it allowed to decide, and when must it refuse?"*

---

## Tool calls are a commodity. Preparation is not.

Every framework now ships the same thing: a list of tools. Retrieval, browsing,
code execution, a CRM connector, an invoice reader. Calling a tool is not the
hard part, and it is not where quality comes from.

The hard part is what happens one second after the tool returns:

- a rate came back — sourced, or scraped? dated, or from a cached page?
- the rule you are about to apply — is it the current one, in this market?
- two official sources disagree by 12% — which one, and by what authority?

None of that is a capability problem. It is a preparation problem. And when it
is unresolved, the correct move is not a slightly worse answer. It is no answer,
plus the single question that would unblock it.

So preparation is a step here, not an attitude. Before any number is computed,
the adjutant renders the bench — every ingredient a live decision needs, the
decision it unlocks, and how the gap would be closed:

```
Singapore    2/7 usable   stale 0   absent 5   (+2 held by the client)
   price.retail_band        unlocks D4,D6   no source on file for target shelf price
   reg.labelling_requirements  unlocks D5,D8   no source on file for back-label wording
   trade.importer_count     unlocks D2,D3   no source on file for shortlist of importers
Hong Kong    3/7 usable   stale 0   absent 4   (+2 held by the client)
Japan        0/7 usable   stale 0   absent 7   (+2 held by the client)
   duty.excise_per_l_alcohol   unlocks D1,D6   Japan levies wine tax per litre on a tiered schedule. Not modelled yet.
```

Four states, and deliberately no fifth one called "roughly right":

| State | Meaning | What the adjutant may do |
|---|---|---|
| **have** | sourced, dated, inside its freshness window | use it |
| **stale** | it existed, and it expired | ask for a refresh; block any deterministic gate |
| **absent** | known to be unknown, with the shape of the hole recorded | refuse, and name what would fill it |
| **contested** | two sources disagree | surface both, never average |

A percentage would destroy this. "78% complete" invites a model to proceed at
78%. "Absent, and it blocks D5" does not.

Two invariants keep it honest, and both are enforced in code rather than
promised in a doc:

- **every ingredient is stamped with the decision it unlocks** — an ingredient
  that unlocks nothing is clutter, not preparation;
- **the pantry may not hold facts no decision asks for** — `orphans()` counts
  them, and the demo prints `pantry rows no decision asks for: 0`.

This is why the run above can say *cannot enter the arithmetic* about Japan and
mean it. The tool worked. The ingredient was not there. A framework that cannot
tell those two situations apart will always sound confident, and be wrong in the
same breath.

The tools still matter — they are how an absent row becomes a present one. The
point is narrower and harder to fake: **a tool call is not evidence.**

---

## It starts with nothing. That is the point.

The businesses that need this most have nothing yet — no data, no channel, no
history. A tool that requires sophistication to start is a tool small businesses
never start.

| Day one | Month three | Year two |
|---|---|---|
| one product, no channel | one market, one importer | three markets, an order book |
| costs the routes, names the first market, states what is missing | qualifies it, sets a price floor, refuses what is not legal yet | stops re-researching, stops repeating, knows the calendar |
| output: a ranked shortlist and two questions | output: a go/no-go and a named blocker | output: a plan that already survives contact |

And it grows in the only way that matters — not by getting more confident, but by
getting more specific:

- it **stops re-asking** what it already knows
- it **stops repeating** what already failed
- it **says what it changed its mind about**, and why

A colleague improves because they keep a filing cabinet, write post-mortems, build
checklists, and stop making the same mistake twice. That is not personality. It is
engineering — and here it is six objects you can read, diff, and test.

---

## The four rules

1. **Decisions are the axiom.** Derive the role from decisions, never from features.
2. **No fact without a decision.** Every pantry entry names the decision that breaks without it.
3. **Gate shape follows consequence, not confidence.** Deterministic where irreversible; judgment where cheap and reversible.
4. **Stage is inferred from prerequisites, never declared.**

Everything else in this repository is a consequence of those four lines.

---

## The six objects

| Object | What it is | Lives in |
|---|---|---|
| **Post** | the mandate, expressed as decisions | `post/post.yaml` |
| **Decision** | a question with stakes, failure modes, required facts, a gate, an authority | `post/decisions.yaml` |
| **Fact** | a dated claim with a cognitive type, a source, a freshness window | `pantry/<market>.yaml` |
| **Stage** | the decisions that are live, given the prerequisites that exist | `post/stages.yaml` |
| **Record** | the durable unit of work — one per opportunity | `out/records/` |
| **Brief** | what changed since the last visit | rendered |

Two of these carry the weight.

**Authority** is three-valued — `act`, `ask`, `refuse` — divided by reversibility ×
cost, never by model confidence. High confidence on an irreversible act is still a
refusal.

**Cognitive type** is what makes a fact usable rather than merely present:
`constitutive` (slow, authoritative), `observational` (always decaying), `derived`
(no better than its inputs), `absent` (known to be unknown), `contested` (two
sources disagree — surface it, never average it).

---

## How a PM gets built

Seven steps, in this order. Each one constrains the next. This is the method you
repeat for every new client and every new industry.

1. **Mandate** — one sentence, decision-shaped. If it cannot be written as a set of decisions, there is no role yet.
2. **Decision set** — for each: failure mode → discriminating fact → cognitive type → governance → gate shape.
3. **Stages** — group decisions by prerequisite. A stage is a set of live decisions, not a funnel step.
4. **Authority** — act / ask / refuse per decision, by consequence.
5. **Record** — the durable object. Its schema derives from step 2 and nothing else.
6. **Pantry** — split shared substrate from client overlay, or every client becomes a bespoke consultancy.
7. **Loop** — cadence, null report, inquiry track, and the two metrics that matter.

---

## Quickstart

```bash
pip install -r requirements.txt
python examples/distributor/run.py     # a hand-tool brand — no wine anywhere
python examples/winesphere/run.py      # the reference implementation
```

No API keys, no model calls. Deterministic arithmetic and gate evaluation over a
pantry you can read in full.

### Not in the wine trade? Neither is anyone else.

```bash
python -m adjutant new acme examples/acme --title "Acme Regional PM" --markets "SG,HK"
python -m adjutant validate examples/acme
python examples/acme/run.py
```

`new` writes a post that already runs — every pantry row marked `absent`, on
purpose, so the first thing you see is the discipline rather than a demo.
`validate` refuses the structural mistakes a newcomer cannot see: a decision
with no required facts, an absence with no note, a pantry row no decision asks
for. Full guide, including the industry translation table and a worked
conversion: [`docs/AUTHORING.md`](docs/AUTHORING.md).

---

## What a run looks like

```
2b. LEARNED CONSTRAINTS
market         base   lessons  adjusted
Hong Kong     100.0    L-0001     100.0
Singapore      84.4         —      84.4

RECOMMEND  Hong Kong first
           landed 51.68 vs 61.25 in Singapore — 19% lower to hold the same margin
FLIP       above 2,000 cases with an importer secured, Singapore returns

D5 label_compliance — deterministic gate, refuse authority
  Japan   REFUSE  - no source for reg.labelling_requirements

NEXT ACTION
  → Line up a consolidation partner for a sub-container trial shipment to Hong Kong
```

Three things there are the framework, not the wine:

- **Japan is excluded, not ranked last.** An empty pantry row produces a blocker, not a guess.
- **D5 refuses.** A gate that cannot say no is a sales page, not an advisor.
- **The recommendation contradicts the obvious default** — and states what would flip it.

The full session, written the way it actually goes, is in
[`examples/winesphere/WALKTHROUGH.md`](examples/winesphere/WALKTHROUGH.md).

---

## Growth

An adjutant that never changes is a calculator. An adjutant that changes silently is worse.
Four kinds of growth, ordered by blast radius, each with the authority it deserves:

| Kind | Changes | Who |
|---|---|---|
| pantry | facts accumulate and get dated | the adjutant, alone |
| clause memory | a learned constraint on one decision | the adjutant, surfaced every fire |
| precedent | resolved records become cases | read-only |
| post evolution | the decision set itself | **human ratification only** |

The design decision that matters: **experience usually should not flip the
recommendation. It should refine the first step.** In the demo, one lesson changes
the next action from *ask importers for a quote* to *line up a consolidation
partner first*.

Advice that changes weekly is noise. A path that sharpens is a colleague.

Every clause carries its evidence. Confidence is Laplace-smoothed, so one case is a
*hypothesis* and never a certainty. Every clause names what would retire it.
Contradiction decays rather than deletes. And scope is a post plus a subject class
— never global, so one client's quirk does not become every client's rule. Full
reasoning in [`spec/02-growth.md`](spec/02-growth.md).

---

## Structure

```
adjutant/                     the repository
├── spec/                     the rules, the object model, preparation, growth
├── docs/                     operating manual, provenance, compliance
├── adjutant/                 the runtime — domain-free, knowable in one sitting
│   ├── model.py              Post, Decision, Fact, Stage, Record
│   ├── pantry.py             dated claims, freshness, subject overlay
│   ├── prep.py               the bench: ingredients, states, what each unlocks
│   ├── gate.py               what a decision may do right now
│   ├── stage.py              stage inference from prerequisites
│   ├── learn.py              clauses, confidence, retirement
│   ├── ask.py                questions attached to the decision they change
│   └── brief.py              what changed, not what is known
├── examples/
│   ├── winesphere/           the reference implementation (read this one)
│   │   ├── post/             8 decisions, 4 stages
│   │   ├── pantry/           SG, HK, and a deliberately empty JP
│   │   ├── learned/          what this adjutant concluded, and how sure it is
│   │   ├── WALKTHROUGH.md    the session, start to finish
│   │   └── run.py
│   └── distributor/          proof the runtime is industry-free (~90 lines)
├── tests/check.py            the checks CI runs — claims, not coverage
├── site/index.html           the narrative page, same story as this README
├── .github/                  CI, issue templates, PR template
├── CONTRIBUTING · CODE_OF_CONDUCT · SECURITY · CHANGELOG
└── out/records/
```

Nothing under `adjutant/` mentions wine, duty, importers, or bottles. That is the
claim, and `tests/check.py` greps for it on every push — a claim with no check
behind it is a claim you eventually stop being able to make.

---

## Examples

**`examples/winesphere/`** — the reference implementation. A winery's export PM:
eight decisions from market selection to shipment release, four stages, a pantry
with two real markets and one deliberately empty one, and a learning layer with two
live clauses and one retired one. This is what a finished adjutant looks like.

**`examples/distributor/`** — the same runtime, a different industry, about ninety
lines of YAML. A hand-tool brand choosing between Malaysia and Vietnam. No wine, no
duty per litre, a different stage count, different decisions. It runs, and it
refuses on certification exactly the way the wine example refuses on labelling.

Together they are the argument: **the framework is the product; the industry is
configuration.**

---

## What this is not

- Not a chat interface. Conversation is one input channel, never the interface.
- Not an orchestration library. It composes with whatever runtime you already use.
- Not a model. Replace the model and the adjutant still works, which is the point.
- Not autonomous. Every irreversible decision routes to a human by design.

---

## Status — what is real and what is not

Real, sourced, and dated:

- Singapore excise S$88.00 per litre of alcohol on HS 2204 (Singapore Customs, 2026-03-09)
- Hong Kong zero wine duty, zero VAT/GST, no import licence for wine ≤30% ABV (HK official, 2026-12-14)

Not done, and not pretended:

- Two market rows out of twelve in the wine example. The other ten are absent on purpose.
- The distributor example uses client-supplied facts, not independently sourced ones.
- No partner graph, no live data feeds, no email integration.
- Learned clauses are seeded by hand to demonstrate the mechanism. The loop that
  writes them is implemented in `learn.py` but not yet wired to a live signal.
- No persistence beyond one JSON record.

A framework about evidence discipline that overstates its own evidence is not worth
reading.

---

## Roadmap

- [ ] `adjutant validate` — fail a post whose decisions reference unlabelled facts
- [ ] pantry freshness CI — a stale rate fails the build, not the meeting
- [ ] **close the learning loop** — outcome in → clause proposed → confidence moved,
      with a human ratifying anything that touches the post
- [ ] precedent retrieval over resolved records
- [ ] a third example in services, where the "product" is a contract not a bottle
- [ ] quarterly "what I learned / what I still don't know" report

---

## When not to build an adjutant

Build a tool or a report instead if any of these is false:

1. a recurring decision exists that someone makes on judgment alone
2. assembling the facts for it costs real time each cycle
3. a durable record is worth keeping across sessions
4. a human follow-through signal exists to learn from

A role without a recurring decision is a demo. Without durable state it is a search
engine. Without expensive prep it does not need an agent. Without a follow-through
signal it can never improve — only sound better.

---

## Running it like a professional

Five documents, each written for a different reader:

| Read this | If you are |
|---|---|
| [the one-page version](https://tekatech.github.io/adjutant/) — `docs/index.html`, served by GitHub Pages | in a hurry, or showing it to someone who is |
| [`docs/AUTHORING.md`](docs/AUTHORING.md) | bringing your own industry — scaffold, fact rules, the translation table, a worked conversion |
| [`docs/OPERATING.md`](docs/OPERATING.md) | the operator — the seven-step cycle, authority ladder, cadence, corrections, audit, and the hard limits |
| [`docs/PROVENANCE.md`](docs/PROVENANCE.md) | checking whether a number can be trusted, and how to re-verify it |
| [`docs/COMPLIANCE.md`](docs/COMPLIANCE.md) | counsel, a client, or an auditor — what is claimed, what is not, and the duties of a reseller |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | changing it — setup, the one architectural rule, and what gets declined |
| [`SECURITY.md`](SECURITY.md) | reporting an evidence-integrity bug, privately |

Every governed claim is checked by `python tests/check.py`, which is what CI runs:
the runtime is grepped for industry vocabulary, both examples must run, the second
brief must report no change, `D5` must refuse on an unsourced rule, and the pantry
must hold no fact that no decision asks for. A guarantee in these docs without a
check behind it is drift waiting to happen.

---

## Legal notice

**Not legal, tax, customs, or regulatory advice.** Adjutant reports what a cited
source said, on what date, and what arithmetic follows. It does not clear a
shipment, approve a label, or replace a licensed broker, lawyer, or accountant.

The shipped pantry values are illustrative, dated claims that may be stale or
wrong for your commodity and incoterm. Re-verify them with the issuing authority
before commercial use.

Provided under the MIT licence, **without warranty of any kind**. See
[`docs/COMPLIANCE.md`](docs/COMPLIANCE.md) for the full statement, third-party
licences, data handling, and what changes if you resell this as a service.

---

## License

MIT. Copyright (c) 2026 Teka Tech.
