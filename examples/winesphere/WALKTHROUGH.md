# A real session, start to finish

This is the demo, written as it actually goes. Use it as the script: the client
lines are realistic, the numbers are from `run.py`, and the commentary underneath
each beat is what you say when someone asks *"why is this different from a
chatbot?"*

Setting: a Barossa winery, 400 cases of Shiraz at AUD 55 FOB, no export
experience, no importers, no registrations. They have done the free assessment
and are about to be offered continuing support.

---

## Minute 0 — the record already exists

The client signs in and does not see a blank dashboard, a setup wizard, or a
"getting started" carousel. They see a record that was created the moment they
entered their assessment answers.

```
ADJUTANT  WineSphere Export PM  ·  2026-12-14
record  WS-0001
subject Redgum Hill — Barossa Shiraz 2021
stage   A · Scan
market  not yet chosen

WHAT CHANGED
  · first visit — prep already on the adjutant
```

> **Say this:** "Three days of work happened before you logged in. There is
> nothing for you to set up."

That first line is the retention mechanic. If they log in and nothing has moved,
the adjutant reads as idle — and no amount of interface fixes that impression.

---

## Minute 2 — the first decision, with arithmetic

**Client:** "We've never exported. Where should we go first?"

The adjutant does not rank twelve markets by vibes. It computes what the producer
cannot do in their head, and it can only compute where the pantry has a sourced
number.

```
market        FOB   landed    duty   drag%     GST  shelf@2.5x
Hong Kong    47.85    51.68    0.00     0.0    0.00      129.20
Singapore    47.85    61.25    9.57    18.5    5.51      153.12
  Japan  cannot enter the arithmetic: no duty row
```

```
RECOMMEND  Hong Kong first
           landed cost 51.68 vs 61.25 in Singapore — 19% lower to hold the same margin
           duty 0.00  gst 0.00  import licence: none
           duty drag in Singapore: 18.5% of ex-duty landed cost
FLIP       above 2,000 cases with an importer secured, Singapore returns
```

> **Say this:** "Singapore is where everyone starts. At your volume it costs you
> 19% more to hold the same margin, and you need a licence you don't have. Hong
> Kong has no wine duty, no GST, and no import licence for wine under 30%. That's
> not an opinion — those are the two schedules, dated at the bottom of the screen."

Note what the adjutant did **not** do: it did not rank Japan last. Japan is excluded,
with the reason stated. Zero would be a claim. Absence is honesty.

---

## Minute 5 — the client pushes back

**Client:** "Our agent in Singapore says Singapore. Can we do Singapore?"

```
Singapore D1 DEGRADED
  - no source for channel.on_trade_depth
```

> **Say this:** "Yes — and here is what it costs. At 400 cases you are at S$153
> shelf instead of S$129 to hold the same margin. If your Singapore contact will
> take 400 cases at that price, the recommendation flips and I'll say so. Send me
> their terms and I'll re-run it."

The adjutant never argues with the client. It states the condition under which the
client is right, and where the evidence would have to come from. That is what
makes it usable in a meeting where the client has their own opinions.

---

## Minute 6 — the refusal

**Client:** "Just tell me the duty in Japan, I'll worry about the rest."

```
D5 label_compliance — deterministic gate, refuse authority
  Japan   REFUSE
          - no source for reg.labelling_requirements
```

> **Say this:** "I won't give you a number I can't source. Japan's wine tax runs
> on a tiered schedule and the back-label rules are stricter than either market
> we've costed. I can have both inside a week — and until then, a Japan number
> from me would be a guess wearing a suit."

This is the beat that sells the product. Every competitor will answer the Japan
question confidently. The refusal is the proof that the rest of the answers mean
something.

---

## Minute 8 — a week later, the path changes

The client comes back. Same record, one new lesson on the adjutant.

```
2b. LEARNED CONSTRAINTS
market         base   lessons  adjusted
Hong Kong     100.0    L-0001     100.0
Singapore      84.4         —      84.4

NEXT ACTION
  → Line up a consolidation partner for a sub-container trial shipment to Hong Kong
    owner: adjutant   due: 2026-12-19

LESSONS APPLIED
  L-0001  Below 500 cases, a first landing in Hong Kong needs a consolidation
          partner before an importer will engage.
```

> **Say this:** "The destination didn't change — Hong Kong is still right. What
> changed is the first move. At 400 cases nobody opens a container for you, so you
> need a consolidator before you approach an importer. Last month I'd have told
> you to email importers, and you'd have been ignored."

And the adjutant says how sure it is, and what would prove it wrong:

```
L-0001  hypothesis  confidence 0.75  precision 1.00
        retires if: an HK specialist importer accepts a sub-container first order directly
```

That is the "side by side" claim made literal: it does not just accumulate facts,
it stops repeating a mistake, and it can name the observation that would make it
change its mind again.

---

## Minute 10 — what the client actually has

Not a report. A record with state:

- **stage** B · Qualify — inferred, never selected
- **blockers**, each owned by either the adjutant or the client
- **assumptions** in one line each, editable in one tap
- **one next action**, with an owner and a date
- **questions** attached to the decisions they would change

---

## Why this is not a chatbot

| Chatbot | Adjutant |
|---|---|
| answers what you ask | advances what is open |
| states rates from memory | refuses without a dated source |
| ranks every market | excludes markets it cannot cost |
| forgets last week | changes its next step because of last week |
| shows a dashboard | shows what changed |

---

## The six-minute version

If you only get one shot:

1. Log in. Point at "prep already on the adjutant." *(20s)*
2. Ask "which market first?" Show the two-row landed-cost table. *(90s)*
3. Say the Singapore number out loud: 19% more to hold the same margin. *(30s)*
4. Ask the adjutant for Japan's duty. Let it refuse. *(60s)*
5. Show the lesson that changed the next action. *(90s)*
6. Stop. Do not show the pantry, the YAML, or the schema. *(—)*

The refusal at step 4 is the whole pitch. Everything before it is table stakes;
everything after it is detail.
