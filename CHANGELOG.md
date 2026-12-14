# Changelog

All notable changes to this project are recorded here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

Nothing yet. The next planned piece is the client-facing PM space: a login, a
portal per record, and the same brief rendered for someone who does not read
Python.

---

## [0.3.0] — 2026-12-14

Documentation and compliance release. No behaviour change to the gates.

### Added

- `docs/OPERATING.md` — the full operating manual: the seven-step cycle, the
  authority ladder, gate matrix, stage inference, cadence, the first hour with a
  client, the four correction channels, hard limits, audit requirements,
  measures, and failure modes.
- `docs/COMPLIANCE.md` — what the project claims and does not claim, the GitHub
  community-profile checklist mapped to files, third-party licences, data
  handling, and the duties of anyone reselling it as a service.
- `docs/PROVENANCE.md` — every shipped pantry value with its issuing authority,
  date, TTL, and the weaker `industry` authority marked as such.
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`.
- `.github/` — CI workflow, issue templates, pull request template.
- `tests/check.py` — seven checks, no test framework. Enforces the claims:
  domain-free runtime, both examples run, the second brief is quiet, refusals
  hold, no unaccounted pantry facts, honest prep counts, governance files present.
- `pyproject.toml` — installable metadata, MIT licence declared machine-readably.

### Changed

- Two comments in the runtime no longer contain industry vocabulary, so
  "nothing under `adjutant/` knows an industry" is now a test result rather than
  an assertion.

---

## [0.2.0] — 2026-12-14

### Changed

- Renamed the project from Desk to **Adjutant** — the staff officer who prepares
  a commander's decisions and does not make them. Package, docs, and repository
  renamed; the previous GitHub URL redirects.

### Added

- `adjutant/prep.py` — preparation as a first-class step. Renders the bench:
  every ingredient a live decision needs, its state (`have` / `stale` /
  `absent` / `contested`), the decision it unlocks, and what would close the gap.
  Counts only; there is deliberately no readiness percentage.
- `Adjutant.prep()`, `Adjutant.bench()`, `Adjutant.orphans()`.
- `spec/03-preparation.md`.
- The distributor example now prints its own bench, proving the report shape is
  shared while the ingredients are not.

### Fixed

- The growth report and the bench used different denominators (`2/9` vs `2/7`).
  Both are now market-scoped.
- Client-held facts were counted as market knowledge, flattering every row by
  the same amount. They are reported separately as `(+N held by the client)`.

---

## [0.1.0] — 2026-12-14

First public cut.

### Added

- Four rules, six objects, seven build steps.
- Domain-free runtime: `model`, `pantry`, `gate`, `stage`, `learn`, `ask`, `brief`.
- Two examples: the Winesphere export PM (8 decisions, 4 stages, three markets
  including a deliberately empty Japan) and Nordic Tools (4 decisions, ~90 lines
  of YAML, proving the runtime is industry-free).
- Growth layer: clause memory with evidence, Laplace-smoothed confidence,
  retirement conditions, and post evolution reserved to a human.
- `spec/00-rules.md`, `spec/01-object-model.md`, `spec/02-growth.md`.

[Unreleased]: https://github.com/TekaTech/adjutant/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/TekaTech/adjutant/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/TekaTech/adjutant/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/TekaTech/adjutant/releases/tag/v0.1.0
