# Desk

### Every business gets a task force on day one.

---

You have decided to sell beyond your home market. You have a product, a price
sheet, and no channel. No warehouse. No importer. No idea which country to try
first — only a suspicion that the answer is not "all of them."

Every tool you open asks you to fill in a profile before it will help. Forty
fields, a getting-started tour, and a dashboard that stays empty until you do the
work the tool was supposed to do.

Desk doesn't. It opens a record, and starts.

By the time you sign in, someone has costed two markets, excluded a third because
nobody had a sourced rate for it, and written down exactly what it needs from you:
two questions, not forty. That is not a demo. That is the first hour of a job.

---

## A task force, not a copilot

A copilot helps you do your work. A task force is assigned one mission and is
accountable for it.

That difference is not branding. It is the whole architecture:

| A task force has | Desk has | What it prevents |
|---|---|---|
| a **mission** | a mandate, expressed as decisions | wandering |
| **rules of engagement** | `act` / `ask` / `refuse` per decision | overreach |
| **standing orders** | the post — written down, versioned | improvisation |
| an **after-action report** | the record — what happened, and why | amnesia |
| **lessons learned** | clause memory with confidence and a retirement condition | repeating a mistake |
| a **duty log** | the brief — what changed since you last looked | "what have you been doing all week?" |

Most agent frameworks answer *"what can it do?"*

Desk answers *"what is it allowed to decide, and when must it refuse?"*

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

A desk that never changes is a calculator. A desk that changes silently is worse.
Four kinds of growth, ordered by blast radius, each with the authority it deserves:

| Kind | Changes | Who |
|---|---|---|
| pantry | facts accumulate and get dated | the desk, alone |
| clause memory | a learned constraint on one decision | the desk, surfaced every fire |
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
desk/
├── spec/                     the rules, the object model, growth
├── desk/                     the runtime — domain-free, knowable in one sitting
│   ├── model.py              Post, Decision, Fact, Stage, Record
│   ├── pantry.py             dated claims, freshness, subject overlay
│   ├── gate.py               what a decision may do right now
│   ├── stage.py              stage inference from prerequisites
│   ├── learn.py              clauses, confidence, retirement
│   ├── ask.py                questions attached to the decision they change
│   └── brief.py              what changed, not what is known
├── examples/
│   ├── winesphere/           the reference implementation (read this one)
│   │   ├── post/             8 decisions, 4 stages
│   │   ├── pantry/           SG, HK, and a deliberately empty JP
│   │   ├── learned/          what this desk concluded, and how sure it is
│   │   ├── WALKTHROUGH.md    the session, start to finish
│   │   └── run.py
│   └── distributor/          proof the runtime is industry-free (~90 lines)
└── out/records/
```

Nothing under `desk/` mentions wine, duty, importers, or cases. That is the claim,
and it is checkable with a grep.

---

## Examples

**`examples/winesphere/`** — the reference implementation. A winery's export PM:
eight decisions from market selection to shipment release, four stages, a pantry
with two real markets and one deliberately empty one, and a learning layer with two
live clauses and one retired one. This is what a finished desk looks like.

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
- Not a model. Replace the model and the desk still works, which is the point.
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

- [ ] `desk validate` — fail a post whose decisions reference unlabelled facts
- [ ] pantry freshness CI — a stale rate fails the build, not the meeting
- [ ] **close the learning loop** — outcome in → clause proposed → confidence moved,
      with a human ratifying anything that touches the post
- [ ] precedent retrieval over resolved records
- [ ] a third example in services, where the "product" is a contract not a bottle
- [ ] quarterly "what I learned / what I still don't know" report

---

## When not to build a desk

Build a tool or a report instead if any of these is false:

1. a recurring decision exists that someone makes on judgment alone
2. assembling the facts for it costs real time each cycle
3. a durable record is worth keeping across sessions
4. a human follow-through signal exists to learn from

A role without a recurring decision is a demo. Without durable state it is a search
engine. Without expensive prep it does not need an agent. Without a follow-through
signal it can never improve — only sound better.

---

## License

MIT.
