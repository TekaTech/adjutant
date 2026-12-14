# Compliance and legal use

> What this repository claims, what it does not, and where each obligation is
> satisfied. Written to be shown to a client's counsel, not to reassure you.

---

## 1. Legal notice — read this before deploying

**Adjutant is a decision framework, not an adviser.** It reports what a cited
source said, on what date, and what arithmetic follows. It does not give legal,
tax, customs, or regulatory advice, and it is not a substitute for a licensed
customs broker, lawyer, accountant, or trade consultant.

Three consequences follow, and they are not boilerplate:

1. **A `REFUSE` is a feature, not a defect.** When a rule is unsourced the
   adjutant declines. Do not remove the refusal to make a demo flow better.
2. **A `PASS` is not a sign-off.** It means the evidence on file was usable on
   that date. Whether a shipment may legally clear is decided by the authority
   in the destination, not by this software.
3. **The examples are illustrative.** Values in `examples/*/pantry/` are dated
   claims recorded for demonstration. They may be stale, simplified, or wrong
   for your commodity, your HS code, or your incoterm. Re-verify before any
   commercial use — see `docs/PROVENANCE.md`.

Software is provided under the MIT licence, **without warranty of any kind**,
express or implied, including fitness for a particular purpose. The authors are
not liable for commercial outcomes, regulatory penalties, or losses arising from
decisions taken on the basis of its output. That limitation is the point of an
MIT licence and it is not softened elsewhere in this repository.

**Nothing in this document is legal advice to you.** If you deploy Adjutant
commercially, have counsel in your jurisdiction review the disclaimer wording,
the data terms in §4, and the operator duties in §6.

---

## 2. GitHub repository compliance

GitHub's community profile expects a specific set of files. Each is present, and
each is linked to the obligation it satisfies.

| Requirement | Satisfied by | Status |
|---|---|---|
| OSI-approved licence, machine-detectable | `LICENSE` (MIT), `license` field in `pyproject.toml` | ✅ |
| Purpose, install, and usage in the README | `README.md` — Quickstart, run output, structure | ✅ |
| Contribution guide | `CONTRIBUTING.md` | ✅ |
| Code of conduct | `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1) | ✅ |
| Security policy and disclosure route | `SECURITY.md` | ✅ |
| Issue templates | `.github/ISSUE_TEMPLATE/bug_report.md`, `feature_request.md`, `config.yml` | ✅ |
| Pull request template | `.github/PULL_REQUEST_TEMPLATE.md` | ✅ |
| Continuous integration on every push | `.github/workflows/ci.yml` — runs both examples and the invariant checks | ✅ |
| Versioned releases and a changelog | `CHANGELOG.md`, tags `v0.1.0`, `v0.2.0` … | ✅ |
| No credentials or secrets in history | `.gitignore` blocks `.env`, `*.key`, `*.pem`; `SECURITY.md` states the rule | ✅ |
| Dependency inventory and licences | `requirements.txt`, `pyproject.toml`, §3 below | ✅ |
| No personal data in shipped examples | `examples/` uses fictional businesses; no names, emails, or contact records | ✅ |
| Data provenance for every shipped figure | `docs/PROVENANCE.md` | ✅ |
| Operating instructions sufficient to run it professionally | `docs/OPERATING.md` | ✅ |

Operational note: CI is not decoration here. The claim "the runtime is
domain-free" is checked by a grep test, and "no unaccounted facts" is checked by
asserting `orphans() == 0`. If either breaks, the build fails.

---

## 3. Third-party material

| Component | Licence | Obligation |
|---|---|---|
| **PyYAML** — the only runtime dependency | MIT | retain copyright notice on redistribution |
| **Contributor Covenant 2.1** — code of conduct text | CC BY 4.0 | attribution, kept in `CODE_OF_CONDUCT.md` |
| Python standard library | PSF licence | none in practice |

No code is vendored. No model weights, scraped corpora, or third-party datasets
are redistributed. No cryptography beyond the standard library, so there is no
export-control surface to declare.

---

## 4. Data handling

**Shipped examples.** Public-authority figures, dated, attributed to the issuing
body. Nothing proprietary, nothing personal.

**Pantry values you add.** Two obligations attach to you, not to this repo:

1. **Redistribution terms.** Some customs and statistics portals permit reading
   but restrict bulk redistribution. Before you ship a pantry commercially,
   check the terms of each source you cite. Recording a value in a YAML file is
   a form of redistribution.
2. **Accuracy and currency.** A pantry entry is a claim with a shelf life
   (`ttl_days`). Expired claims degrade the gates automatically; that mechanism
   exists because stale trade data is the normal case, not the exception.

**Personal data.** Records are designed to hold *business* facts — volume, price
band, market, registrations. The moment you add a contact name, an email, or a
phone number you are processing personal data, and the obligations of your
jurisdiction apply (PDPO in Hong Kong, GDPR in the EU, and equivalents
elsewhere). Adjutant does not encrypt, redact, or expire personal data. If you
need those properties, put them in the storage layer, not in a prompt.

**Retention and deletion.** Records are plain JSON on local disk. Deleting a
record, a clause, or a pantry row is a file operation you control — there is no
hidden copy, no remote sync, and no telemetry in this codebase.

---

## 5. If you sell this as a service

The framework is neutral; the operator is not. Before you charge for it:

1. **Name the relationship.** State in writing that you provide decision
   support, and that regulatory filings and legal positions are the client's
   responsibility or a licensed adviser's.
2. **Do not strip the refusals.** Removing `refuse` authority to make the
   product feel more capable converts a decision tool into an unlicensed adviser
   with extra steps. It also voids the design: the refusals are what make the
   passing answers mean anything.
3. **Keep the audit trail.** A record that cannot answer *what evidence, dated
   when, assumed what, confirmed by whom* is not defensible if a decision is
   later challenged.
4. **Disclose AI involvement where required.** Records already carry what a
   disclosure needs: the question, the cited evidence, the assumptions in force,
   and the human who confirmed. Jurisdictions differ on when disclosure is
   mandatory; the record makes compliance possible without re-engineering.
5. **Regulated goods.** Alcohol, pharmaceuticals, food, and precursors carry
   licensing regimes that no framework can discharge. The adjutant can tell you
   what a rule says and when it was read. It cannot hold your licence.

---

## 6. What this project does not claim

- Not certified, accredited, or audited. No SOC 2, no ISO 27001, no conformance
  badge of any kind.
- No accuracy guarantee for any pantry value, including the shipped examples.
- Not a customs broker, freight forwarder, law firm, or tax adviser.
- Not a guarantee that a recommendation is optimal — only that it is traceable
  to evidence that was usable on the date it was made.

---

## 7. Branding

"Adjutant" is used here as an unregistered project name. It is not a trademark
claim, and it does not grant rights. Forks are welcome under the MIT licence;
please do not present a fork as the original, and do not imply endorsement by
the authors.
