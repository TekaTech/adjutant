# Authoring a post for your own industry

> The framework ships two examples. Neither is your business. This is the path
> from "I am not in the wine trade" to "my own decisions, my own facts, running."

Two commands:

```bash
python -m adjutant new acme examples/acme --title "Acme Regional PM"
python -m adjutant validate examples/acme
python examples/acme/run.py
```

`new` writes a post that **already runs**, with every pantry row marked
`absent`. That is deliberate: the first thing you see is the discipline, not a
demo. The generated run refuses on the compliance decision, because no rule has
been sourced yet — and that refusal is the product working.

---

## 1. The translation table

The objects never change. What changes is which decision you are making and
which facts it hangs on. Find your row, then check that your decisions have the
same shape.

| Industry | A recurring decision | Its ingredients | The gate that must refuse |
|---|---|---|---|
| **Importer / distributor** | which market first | duty, VAT, licence, landed cost, dealer margin | product certification |
| **Food & beverage** | which market, which label | label rules, shelf life, allergens, permitted claims | label approval |
| **Consumer brand / DTC** | which channel, at what price | CAC, returns rate, channel margin, MAP policy | advertising claims |
| **SaaS** | which segment to price into | willingness to pay, competitor price, churn, seat count | data residency / subprocessor terms |
| **Professional services** | which engagement to bid | scope risk, rate card, utilisation, conflict check | independence / conflict |
| **Industrial / hardware** | which country, which partner | certification, freight class, tariff code, spares | conformity / CE-equivalent |
| **Pharma / med device** | which market, which pathway | registration pathway, reimbursement, GMP status | registration / marketing authorisation |
| **Agriculture** | which buyer, which window | harvest timing, phytosanitary rules, cold chain, price basis | phytosanitary certificate |
| **Real assets / hospitality** | which site, which operator | footfall, lease terms, fit-out cost, licence | operating licence / zoning |

If your row is missing: ask what someone in your business decides **every cycle**
and is paid to get right. That is the decision. Then ask what they look up
before deciding. Those are the ingredients.

## 2. How to write a fact

A fact is a **role** (a stable name), a **value**, and the provenance that makes
the value usable.

```yaml
facts:

  reg.requirements:                 # role: domain.attribute, stable forever
    value: null                     # the value, or null when absent
    kind: absent                    # constitutive | observational | derived | absent | contested
    source: ""                      # URL or document you read
    source_name: "Import authority" # who issued it
    as_of: "2026-12-14"             # the date YOU read it, not the date it was published
    ttl_days: 365                   # how long it stays usable
    authority: unknown              # official | industry | client | estimate | unknown
    note: "Read the requirements from the issuing authority, then record them here."
```

Rules that carry more weight than the fields:

| Field | Rule | Why |
|---|---|---|
| `role` | `domain.attribute`, lowercase, stable | it is the join key between a decision and a fact; renaming it silently orphans a decision |
| `kind` | one of five, and `absent` is a real choice | a missing key produces silence; a recorded absence produces a question |
| `authority` | an industry blog is `industry`, never `official` | the brief's credibility is the weakest row it cites, and you want to see which row that is |
| `ttl_days` | a rate that moves with a budget gets 365, not 3650 | long TTL is a claim about how often the world changes |
| `as_of` | the date you read it | a value with a wrong date is worse than no value: it passes a freshness test |
| `note` | one line a client can read | it is what appears in the brief next to the blocker |

## 3. Five ways people get this wrong

1. **Inventing a number to make the demo flow.** The bench goes green and the
   decision becomes fiction. Use `kind: absent`; the refusal is the feature.
2. **Calling everything `official`.** Then authority stops meaning anything, and
   the one row you should not have trusted looks exactly like the rows you should.
3. **Writing facts before decisions.** You end up with a pantry nobody asked for
   — and `validate` will refuse it, because rule 02 is enforced, not suggested.
4. **One giant TTL.** `ttl_days: 9999` turns every gate into a rubber stamp.
5. **Treating `gate` as a difficulty setting.** `deterministic` is not "harder".
   It means the answer is a lookup, so an unsourced answer is a guess.

## 4. What `validate` catches

It runs before the post decides anything, and it is deliberately unforgiving:

| Check | Level |
|---|---|
| a decision with no `needs` — it can never refuse | error |
| `gate` or `authority` not in the allowed set | error |
| duplicate decision ids, or a stage making an unknown decision live | error |
| an `absent` row with no `note` — an undescribed hole | error |
| a pantry row no decision asks for — rule 02 | error |
| a non-ISO `as_of`, or a `ttl_days` that is not a positive integer | error |
| `act` authority on a low-reversibility decision | warning |
| the same thing marked `estimate` | warning |
| a needed role with no pantry row (it will be absent) | warning |
| a role with no `role_labels` entry | warning |

Errors exit non-zero, so this belongs in your CI next to `tests/check.py`.

## 5. Worked conversion

Starting point — the scaffold's generic decision:

```yaml
- id: D3
  name: compliance_gate
  question: May this product legally be sold in this market, as labelled?
  needs: [reg.requirements]
  gate: deterministic
  authority: refuse
```

A specialty coffee roaster would keep the shape and change the ingredients:

```yaml
- id: D3
  name: import_clearance
  question: Can this lot clear customs and be sold as labelled in this market?
  stakes:
    failure: container held at port; green beans degrade; buyer rejects
    reversibility: low
    cost: high
  failure_modes:
    - proceeding on a phytosanitary rule read for a different origin
    - assuming a labelling exemption that applies to a different product class
  needs: [reg.phytosanitary, reg.labelling, cold.chain_max_days]
  gate: deterministic
  authority: refuse
```

Three roles replaced the single generic one, because three different documents
have to be sourced independently. That is the whole skill: **the decision does
not get broader, the evidence gets more specific.**

## 6. Checklist before you trust it

- [ ] `python -m adjutant validate <dir>` — zero errors
- [ ] `python <dir>/run.py` — the bench names a decision for every gap
- [ ] every `absent` row has a `note` describing where it would come from
- [ ] no row is marked `official` that you did not read on an authority's site
- [ ] `act` authority exists only where being wrong is cheap and reversible
- [ ] the compliance decision is `deterministic` + `refuse`
- [ ] you can state the mandate in three lines without using the word "assist"
