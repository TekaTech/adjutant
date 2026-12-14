# Provenance — where every shipped number comes from

> A pantry value is a claim, not a fact about the world. This file records which
> claim, from whom, dated when, and how much weight it deserves.

Adjutant does not re-fetch anything at runtime. Every value below was read once,
recorded with its source and a `ttl_days`, and is used only while inside that
window. When it expires the gate degrades or blocks by itself — you do not have
to remember to check.

---

## Winesphere example (Barossa Shiraz 2021, 400 cases, AUD 55 FOB)

### Singapore

| Role | Value | Source | Authority | `as_of` | TTL |
|---|---|---|---|---|---|
| `duty.excise_per_l_alcohol` | 88.00 SGD / litre of alcohol | Singapore Customs — *List of Dutiable Goods* (HS 2204), `file.go.gov.sg/dutiableitems.pdf` | official | 2026-03-09 | 365 d |
| `tax.gst_rate` | 9% | Industry guide citing the Singapore Customs formula, `winebond.com.sg` | **industry** | 2026-09-25 | 365 d |

Note the second row. It is marked `industry`, not `official`, because a
commercial guide is not a statute. It is usable — the gate treats it as present
and dated — but it is exactly the kind of value a professional double-checks
with IRAS before signing. Recording the weaker authority honestly is the whole
discipline; a pantry that calls every row "official" has no authority signal
left.

Also recorded: customs duty is **nil** on HS 2204, so the drag is excise only.
Excise is charged per litre of *alcohol*, not per litre of wine — 750 ml at
14.5% ABV is 0.1088 L of alcohol, hence 9.57 SGD per bottle in the run.

### Hong Kong

| Role | Value | Source | Authority | `as_of` | TTL |
|---|---|---|---|---|---|
| `duty.excise_per_l_alcohol` | 0.00 | Hong Kong — *Asia's Wine Hub* (official), `wine.gov.hk` | official | 2026-12-14 | 3650 d |
| `tax.gst_rate` | 0% | same | official | 2026-12-14 | 3650 d |
| `reg.import_licence_required` | none | HK Customs & Excise — fact sheet on removal of wine licensing, `customs.gov.hk` | official | 2026-12-14 | 3650 d |

The long TTL reflects a statutory change (zero wine duty since June 2008), not
confidence that the law will never change. It is a claim about how often the
world moves, and it is re-checked at the annual authority review in
`docs/OPERATING.md` §6.

### Japan

Deliberately **absent**, both rows, with notes describing the shape of the hole:

- `duty.excise_per_l_alcohol` — levies wine tax per litre on a tiered schedule; not modelled yet.
- `reg.import_licence_required` — importer registration and back-label notification; not sourced.

This is why Japan drops out of the arithmetic instead of ranking last. Ranking
it would require inventing a rate; recording the absence produces a blocker and
a question, which is what a professional would produce.

---

## Derived values

Not sourced, computed — and therefore inheriting the uncertainty of every input:

| Value | Formula | Lives in |
|---|---|---|
| litres of alcohol per bottle | `ml / 1000 × abv / 100` | `examples/winesphere/run.py` |
| duty per bottle | `excise_per_l_alcohol × litres of alcohol` | `examples/winesphere/run.py` |
| landed cost | `FOB × FX × (1 + freight) + duty` | `examples/winesphere/run.py` |
| shelf price @ 2.5× | `landed × 2.5` | `examples/winesphere/run.py` |

Domain arithmetic deliberately lives in the example, not in the runtime — a
different industry needs a different formula over different units.

### Assumptions held by the record, not by the pantry

These are editable and printed with every answer so a client can correct one
without re-answering the rest:

- FX AUD→SGD at 0.87
- freight + insurance at 8% of FOB
- importer margin 35%; retail multiple 2.5× wholesale
- 400 cases, no registrations, no existing relationships (client-stated)

---

## Distributor example (Nordic Edge hand tools)

| Role | Market | Value | Authority | `as_of` |
|---|---|---|---|---|
| `landed.cost_index` | MY | 1.00 | client | 2026-12-14 |
| `landed.cost_index` | VN | 0.92 | client | 2026-12-14 |
| `channel.dealer_density` | MY | 180 | client | 2026-12-14 |
| `channel.dealer_density` | VN | 120 | client | 2026-12-14 |
| `reg.product_certification` | VN | **absent** | — | — |

Client-sourced index values are illustrative. They exist to prove the runtime is
industry-free, not to describe either market.

---

## Re-verification before commercial use

1. Open the source URL recorded on the row and confirm the value still holds.
2. Update `value`, `as_of`, and `source` together — never one without the others.
3. If the authority has changed, re-check `authority` (`official` vs `industry`).
4. If you cannot confirm it, set `kind: absent` and write the note. An honest
   hole is worth more than a stale number.

Redistribution note: some customs portals permit reading but restrict bulk
re-publication. If you ship a pantry commercially, check each source's terms —
see `docs/COMPLIANCE.md` §4.
