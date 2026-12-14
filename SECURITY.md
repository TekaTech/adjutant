# Security policy

## Scope

Adjutant is a local, dependency-light Python library. It stores records as plain
JSON on disk, makes no network calls, and ships no server, no credentials, and
no telemetry.

That narrow surface does not make it risk-free. The two things worth reporting
are:

1. **Evidence integrity** — any path where a claim can be used as if it were
   sourced and current when it is not: a stale fact passing a deterministic
   gate, an `absent` row being read as zero, a `contested` fact being averaged,
   a `refuse` decision clearing itself.
2. **Record integrity** — any path where a client record can be written into the
   shared pantry, where one record's facts leak into another, or where a learned
   clause escapes the post and subject class it was scoped to.

These are security issues in this project even though nothing crashes. The
framework's only real asset is that its evidence claims can be trusted; a bug
that lets an unsourced number reach a decision is more serious here than a
buffer overflow would be elsewhere.

Ordinary defects — a wrong total, a formatting bug, a confusing error message —
belong in a normal issue, not here.

## Reporting

Please **do not open a public issue** for a vulnerability.

Use GitHub's private vulnerability reporting on this repository
(*Security → Report a vulnerability*). That keeps the report, the discussion and
the fix private until a release is available.

Please include:

- what decision state the bug makes possible (e.g. "a stale duty rate passes a
  deterministic gate");
- the smallest `post/` + `pantry/` combination that reproduces it;
- the output you saw, and the output the rules say you should have seen.

A minimal reproduction is worth more than a long description: this project is
mostly rules, so a rule that fails is usually visible in six lines of YAML.

## What to expect

This is a small project without a security team, so here is an honest version
rather than an SLA:

- acknowledgement within about a week;
- a fix or a written explanation of why it is not a vulnerability, within about
  thirty days for anything that affects evidence integrity;
- credit in the release notes if you want it, and none if you do not.

## Supported versions

The latest tagged release receives fixes. Older tags are kept for reproducibility
and are not patched.

## Handling data in reports

Do not paste a real client's pantry, record, price list, or contact details into
an issue or an advisory. Reproduce with the shipped examples, or with values you
have invented. If a report needs a real structure, replace every number and name
first — the shape is what matters, not the figure.

## Secrets

Nothing in this repository requires a credential, and none should ever be
committed. `.gitignore` blocks `.env`, `*.key`, and `*.pem`. If you believe a
secret has been committed to a fork or a downstream copy, rotate it first and
tell the maintainer second — history is public the moment it is pushed.
