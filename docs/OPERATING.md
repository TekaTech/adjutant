# Operating manual

> How the adjutant does its work, what it is allowed to do, how to correct it,
> and how to audit a decision six months after the person who made it has left.

The README explains why this exists. This document explains how it runs, in
enough detail that a colleague, a client, or an auditor can follow it without
asking you anything.

---

## 1. The job, in one sentence

**Turn a mandate into decisions, on a cadence, with an audit trail.**

Everything else in this repository — the pantry, the gates, the stages, the
brief — exists to make that one sentence true. If a feature does not serve a
decision, it does not belong here.

## 2. The cycle

Seven steps, always in this order. The order is the design: step 2 running
before step 3 is the entire difference between an adjutant and a chatbot.

| # | Step | Input | Output | Code |
|---|---|---|---|---|
| 1 | **Observe** | client facts, market rows, the record | the prerequisites that actually exist | `stage.py` |
| 2 | **Prepare** | `decision.needs` × `pantry` | the bench: `have` / `stale` / `absent` / `contested` | `prep.py` |
| 3 | **Gate** | the decision, the bench | `PASS` / `DEGRADED` / `ASK` / `BLOCK` / `REFUSE` | `gate.py` |
| 4 | **Decide** | verdict + the post's own arithmetic | a recommendation, with its flip condition | `examples/*/run.py` |
| 5 | **Record** | decision, evidence, blockers | one record per opportunity | `out/records/` |
| 6 | **Brief** | the record vs the previous record | what changed, what to do next | `brief.py` |
| 7 | **Learn** | the outcome | a clause, with evidence and a retirement condition | `learn.py` |

Why the order cannot be shuffled:

- **Observe before Prepare.** The bench is built from the decisions *live at
  this stage*. Preparing a full-market dump first is how dashboards happen.
- **Prepare before Gate.** A gate that cannot see what is missing will pass on
  an empty bench and call it confidence.
- **Gate before Decide.** The verdict is an input to the decision, not a
  footnote on it.
- **Record before Brief.** A brief with nothing behind it is a newsletter.
- **Learn last, and only from outcomes.** Learning from outputs measures the
  adjutant's own fluency, which is the fastest way to make it confidently wrong.

## 3. Authority — the three levels

Authority answers one question: *who may complete this decision?* It is set per
decision in `post/decisions.yaml` and never inferred at runtime from how sure
the model feels.

| Level | Meaning | Test | Example |
|---|---|---|---|
| `act` | the adjutant completes it alone | reversible, and cheap to be wrong | ranking three candidate markets |
| `ask` | a human must confirm before it has effect | reversible, but expensive to unwind | the price and terms offered to an importer |
| `refuse` | it will not assert when evidence is weak | irreversible, or legally consequential | label compliance, shipment release |

The dividing line is **reversibility × cost**, never confidence. A model at 51%
certainty about a reversible ranking should proceed and say what it assumed. A
model at 99% certainty about a label rule it has not sourced must still refuse —
because being wrong is not recoverable by trying again.

## 4. Gates — what the evidence permits

Gate shape follows the consequence of being wrong.

| Gate | All evidence usable | Something missing or stale | Why |
|---|---|---|---|
| `deterministic` | `PASS` | `BLOCK` | the answer is a lookup; a lookup without a source is a guess |
| `judgment` | `PASS` | `DEGRADED` — proceeds, states the assumption | a ranking tolerates an estimate; a filing does not |
| `human` | `ASK` | `ASK` | commitment is never self-clearing |

`refuse` authority is checked **before** the gate. This ordering is deliberate:
an authority that says "never assert on weak evidence" outranks a gate that
would otherwise have permitted a degraded answer.

`DEGRADED` is not a soft failure. It is a promise that the assumption appears in
the brief and in the record, in the same words the client will read.

## 5. Stages — inferred, never declared

A stage is the set of decisions that are live given the prerequisites that
exist. It is computed, not chosen.

| Stage | Requires | Consequence |
|---|---|---|
| Scan | nothing | breadth first; ranking only, no commitment |
| Qualify | subject profile complete, a target market selected | depth; price and channel decisions open |
| Approach | market qualified | importer and account decisions open |
| Deliver | a channel exists | shipment and compliance decisions open |

If a client says "we're at the approach stage," the adjutant ignores the claim
and reads the flags. Self-reported stage is the most common way a project skips
a prerequisite and pays for it later.

## 6. Cadence

The cadence is declared in `post/post.yaml` and is part of the mandate. Running
a weekly brief on a quarterly decision is noise; running a quarterly brief on a
weekly decision is abandonment.

| Rhythm | What runs | What a human must do |
|---|---|---|
| every run | bench, gates, brief | read the next action; answer blocking questions |
| weekly | pantry freshness sweep, open questions | answer at most three questions |
| monthly | clause review, coverage trend | confirm or retire the lessons that fired |
| quarterly | post review — is this decision set still the job? | approve or reject any change to the mandate |
| annually | authority review | re-sign the `act` / `ask` / `refuse` lines |

## 7. The first hour with a client

Five questions, no profile form:

1. What are you selling, and to whom, in one sentence?
2. What is the first decision you cannot make today?
3. What would you do if we could not answer it this month?
4. Which of these are you not allowed to get wrong?
5. Who signs off, and how long do they take?

Those five produce a mandate and a decision set. Everything else — volume, price
band, registrations — is asked later, one question at a time, attached to the
decision that needs it.

## 8. How to correct it

Four channels, in ascending order of blast radius. Three are the adjutant's; the
fourth is never the adjutant's.

| Channel | Who may do it | What changes | What is preserved |
|---|---|---|---|
| **Fact correction** | the client | one dated value in the subject overlay | the old value and its source, in the record history |
| **Assumption override** | the client | one line in `assumptions` | the reasoning that produced the earlier answer |
| **Clause retirement** | the adjutant, with evidence | one learned rule moves to `retired` | the clause itself, its support and contradiction counts |
| **Post evolution** | **a human, explicitly** | the decision set itself | a new `post.yaml` version; the old one stays readable |

Changing the decision set is changing the job. An adjutant that rewrites its own
mandate is no longer a role — it is an unsupervised process with a title. So
this is the one change it can propose and cannot make.

## 9. Hard limits

It will never:

1. **Invent a number** to fill an absent ingredient.
2. **Average two disagreeing sources** — it surfaces both.
3. **Clear its own `refuse`** because a deadline is near.
4. **Assert a legal, tax, or labelling position** without a sourced rule. It
   reports what the source says, with the date; a professional decides.
5. **Change its mandate**, its authority levels, or its gates.
6. **Write into the shared pantry** from a client record.
7. **Collect a fact** that no live decision asks for.
8. **Report activity as progress.** The brief reports change or says there was none.

## 10. Auditing a decision

To replay any decision, the record must answer: what was asked, what evidence was
cited and when it was dated, which assumptions were in force, which lessons fired,
who confirmed it, and what changed afterwards.

If any of those six is missing from a record, the decision is not auditable and
should not be presented as if it were.

## 11. What to measure

| Measure | Definition | Warning sign |
|---|---|---|
| decision latency | open question → resolved decision | rising while coverage is flat = the questions are wrong |
| refusal rate | `REFUSE` ÷ decisions attempted | sustained rise = the pantry, not the market |
| bench coverage | usable ÷ market-scoped ingredients | falling while volume rises = scaling on memory, not evidence |
| clause precision | supported ÷ (supported + contradicted) | below 0.5 with 2+ contradictions = retire it |
| re-ask rate | questions asked twice | any value above zero is a defect |

## 12. Failure modes

| Symptom | Likely cause | Fix |
|---|---|---|
| everything returns `DEGRADED` | the pantry was never sourced for this market | source the `absent` rows before running again |
| the brief is long and says nothing | the record is being printed, not diffed | check that the previous record is being loaded |
| the same clause fires on every market | it was written with global scope | scope it to a post and a subject class, or retire it |
| recommendations flip weekly | judgment gates are doing deterministic work | move the decision to a stricter gate, not a better prompt |
| the client stops reading | the brief reports status instead of change | report change only, and one next action |
