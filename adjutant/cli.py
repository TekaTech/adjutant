"""Bring your own industry.

The framework ships two examples, but nobody arrives in the trade those examples happen to cover. This
module is the path for everyone else: generate a working post for their own
domain, and check it before it starts producing confident nonsense.

    python -m adjutant new acme examples/acme --title "Acme Regional PM"
    python -m adjutant validate examples/acme

Two commands, no configuration. `new` writes a post that already runs — with
every pantry row marked `absent`, because that is the truth on day one. The
first thing a new owner sees is the discipline, not a demo.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import yaml

from .model import ABSENT, CONSTITUTIVE, CONTESTED, DERIVED, OBSERVATIONAL

GATES = ("deterministic", "judgment", "human")
AUTHORITIES = ("act", "ask", "refuse")
FACT_KINDS = (CONSTITUTIVE, OBSERVATIONAL, DERIVED, ABSENT, CONTESTED)
FACT_AUTHORITY = ("official", "industry", "client", "estimate", "unknown")


# --------------------------------------------------------------------------
# new
# --------------------------------------------------------------------------

POST = """\
# The mandate: one paragraph, written to a person, not to a machine.
#
# If you cannot say what this role is accountable for in three lines, it is not
# a role yet — it is a wish. Rewrite this before touching anything else.

id: {id}
name: {name}
version: 0.1.0
subject_type: {subject}

mandate: >
  Make the recurring decisions listed in decisions.yaml for one {subject},
  within the authority declared per decision, and refuse where the evidence
  does not support an answer.

# Facts that must exist about the subject before the profile counts as complete.
# Keep this short: each entry is a question you are willing to ask a client.
subject_required:
  - label
  - profile_complete

# Convention: `context_subject` values are copied into learned-clause context,
# so a rule can be about "volume" without the runtime knowing what volume means.
context_subject:
  - volume

# role -> how the client sees it, so a brief never shows a raw key.
role_labels:
  market.demand_index: demand signal for this market
  market.landed_cost: landed cost per unit
  channel.partner_count: reachable partners
  reg.requirements: regulatory requirements
"""

DECISIONS = """\
# Decisions are the axiom. Everything else in this post is derived from them.
#
#   stakes.failure        what breaks if this is wrong
#   stakes.reversibility  high | low  — can it be undone?
#   stakes.cost           high | low  — what does undoing it cost?
#   gate                  deterministic | judgment | human
#   authority             act | ask | refuse
#
# The authority is not a confidence setting. `refuse` means: never assert when
# the evidence is missing, stale, or contested — whatever the deadline says.

- id: D1
  name: first_market
  question: Which market should we enter first?
  stakes:
    failure: capital and twelve months spent in the wrong country
    reversibility: low
    cost: high
  failure_modes:
    - ranking a market whose tax or licence position nobody sourced
    - treating a missing row as a zero
  needs:
    - market.demand_index
    - market.landed_cost
  gate: judgment
  authority: act

- id: D2
  name: route_and_partner
  question: Which route, and who is the partner on the other end?
  stakes:
    failure: margin given away to a partner with no reach
    reversibility: low
    cost: high
  failure_modes:
    - committing to exclusivity before demand is evidenced
  needs:
    - channel.partner_count
    - market.landed_cost
  gate: judgment
  authority: ask

- id: D3
  name: compliance_gate
  question: May this product legally be sold in this market, as labelled?
  stakes:
    failure: goods held, destroyed, or recalled; licence at risk
    reversibility: low
    cost: high
  failure_modes:
    - applying a rule read for a different jurisdiction
    - proceeding on an unsourced requirement because a shipment is booked
  needs:
    - reg.requirements
  gate: deterministic
  authority: refuse
"""

STAGES = """\
# A stage is the set of decisions that are live, given what actually exists.
# It is inferred from `requires`, never declared by the client.
#
# Available flags out of the box:
#   subject.profile_complete   every subject_required field present
#   target.market_selected     a market has been chosen
#   market.qualified           the market has passed its qualification decisions
#   channel.exists             a partner or route is in place

- id: A
  name: Target
  requires: []
  live: [D1, D3]
  exit_note: one market selected, and its compliance position is not unknown

- id: B
  name: Qualify
  requires: [subject.profile_complete, target.market_selected]
  live: [D1, D2, D3]
  exit_note: route and partner evidenced, price floor set

- id: C
  name: Commit
  requires: [subject.profile_complete, target.market_selected, market.qualified]
  live: [D2, D3]
  exit_note: partner contracted, first order committed
"""

PANTRY = """\
# One market per file. The filename stem is the market id unless `id:` says
# otherwise.
#
# Every row is a dated claim. Required fields:
#
#   value       the number or word
#   unit        what it is measured in ("" for none)
#   kind        constitutive | observational | derived | absent | contested
#   source      where it came from (URL or document)
#   source_name who issued it
#   as_of       ISO date you read it
#   ttl_days    how long it stays usable
#   authority   official | industry | client | estimate | unknown
#   note        one line a client can understand
#
# Rules that matter more than the fields:
#   - cannot source it? use `kind: absent` and write the note. An honest hole
#     produces a blocker and a question; a guess produces a wrong decision.
#   - an industry blog is `industry`, never `official`.
#   - a rate that changes with a budget gets ttl_days 365, not 3650.
#   - a row that no decision asks for is a rule-02 violation, and validate will
#     say so.

id: {market}
name: {market_name}
currency: {currency}

facts:

  market.demand_index:
    value: 1.0
    unit: index, 1.0 = your reference market
    kind: observational
    source: ""
    source_name: PLACEHOLDER
    as_of: "{today}"
    ttl_days: 90
    authority: estimate
    note: "PLACEHOLDER — replace with a sourced value. Estimates never clear a deterministic gate."

  market.landed_cost:
    value: null
    unit: per unit, local currency
    kind: absent
    source: ""
    source_name: ""
    as_of: "{today}"
    ttl_days: 90
    authority: unknown
    note: "Not computed yet. Needs freight, clearing cost and import charges for this route."

  channel.partner_count:
    value: null
    unit: reachable partners
    kind: absent
    source: ""
    source_name: ""
    as_of: "{today}"
    ttl_days: 180
    authority: unknown
    note: "No partner map for this market yet."

  reg.requirements:
    value: null
    kind: absent
    source: ""
    source_name: ""
    as_of: "{today}"
    ttl_days: 365
    authority: unknown
    note: "Read the requirements from the issuing authority, then record them here with a date."
"""

RUN = '''\
"""Runs the generated post. Replace the markets, then replace the arithmetic.

This file exists so a new post is alive in ten seconds: it prints the bench and
lets the gates speak. Domain arithmetic belongs here, not in the runtime.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _find_package(start: Path):
    """Walk up until a directory containing the adjutant package shows up."""
    for parent in [start, *start.parents]:
        if (parent / "adjutant" / "__init__.py").exists():
            return parent
    return None


try:
    import adjutant
except ImportError:  # running from inside a clone, not an install
    repo = _find_package(HERE) or _find_package(Path.cwd())
    if repo is None:
        raise SystemExit(
            "cannot find the adjutant package.\\n"
            "Run this from inside the repository, or install it: pip install -e ."
        )
    sys.path.insert(0, str(repo))
    import adjutant

from adjutant import Adjutant, Record, render_bench

TODAY = date.today()
MARKETS = [{markets}]

SUBJECT = {{
    "id": "{id}-0001",
    "label": "REPLACE — what the client is selling",
    "profile_complete": True,
    "volume": 0,
}}


def main() -> None:
    adj = Adjutant(HERE / "post", HERE / "pantry", today=TODAY)
    record = Record(id="{id}-0001", post=adj.post.id, subject=SUBJECT)

    print(f"{{adj.post.name}}")
    print("=" * 74)
    print(f"mandate  {{' '.join(adj.post.mandate.split())}}")
    print()

    for market in MARKETS:
        print(render_bench(adj.post, market, adj.pantry))
        print()

    stage = adj.settle_stage(record)
    print(f"stage  {{stage.id}} {{stage.name}}")
    gaps = adj.next_stage_gap(record)
    for gap in gaps:
        print(f"  to leave this stage you need: {{gap}}")
    print()

    for market in MARKETS:
        record.market = market
        for verdict in adj.live_verdicts(record):
            print(f"  {{market}}  {{verdict.decision}}  {{verdict.status}}")
            for reason in verdict.reasons:
                print(f"      - {{reason}}")

    print()
    stray = adj.orphans()
    if stray:
        print(f"pantry rows no decision asks for: {{len(stray)}} -> {{stray}}")
    else:
        print("pantry rows no decision asks for: 0")


if __name__ == "__main__":
    main()
'''


def _slug(text: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "-" for c in text).strip("-").lower()


def scaffold(out_dir: Path, post_id: str, title: str, subject: str, markets: list[tuple[str, str]]) -> list[Path]:
    """Write a runnable post. Returns the files created."""
    root = out_dir
    (root / "post").mkdir(parents=True, exist_ok=True)
    (root / "pantry").mkdir(parents=True, exist_ok=True)

    today = date.today().isoformat()
    written: list[Path] = []

    files = {
        root / "post" / "post.yaml": POST.format(id=post_id, name=title, subject=subject),
        root / "post" / "decisions.yaml": DECISIONS,
        root / "post" / "stages.yaml": STAGES,
    }
    for market_id, market_name in markets:
        files[root / "pantry" / f"{market_id}.yaml"] = PANTRY.format(
            market=market_id, market_name=market_name, currency="", today=today,
        )
    files[root / "run.py"] = RUN.format(
        markets=", ".join(f'"{m}"' for m, _ in markets), id=post_id,
    )

    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
        written.append(path)
    return written


# --------------------------------------------------------------------------
# validate
# --------------------------------------------------------------------------

def validate(root: Path) -> list[tuple[str, str]]:
    """Structural checks a newcomer cannot make by eye.

    Returns (level, message) pairs; level is "error" or "warning".
    """
    problems: list[tuple[str, str]] = []
    post_dir = root / "post" if (root / "post").exists() else root
    pantry_dir = root / "pantry" if (root / "pantry").exists() else root

    def err(msg: str) -> None:
        problems.append(("error", msg))

    def warn(msg: str) -> None:
        problems.append(("warning", msg))

    for name in ("post.yaml", "decisions.yaml", "stages.yaml"):
        if not (post_dir / name).exists():
            err(f"missing {post_dir / name}")
    if any(problems):
        return problems

    meta = yaml.safe_load((post_dir / "post.yaml").read_text(encoding="utf-8")) or {}
    decisions = yaml.safe_load((post_dir / "decisions.yaml").read_text(encoding="utf-8")) or []
    stages = yaml.safe_load((post_dir / "stages.yaml").read_text(encoding="utf-8")) or []

    if not meta.get("mandate"):
        err("post.yaml has no mandate — a role with no mandate is a feature list")
    if not decisions:
        err("decisions.yaml is empty — decisions are the axiom")

    # -- decisions --------------------------------------------------------
    seen: set[str] = set()
    needed: dict[str, list[str]] = {}
    for i, d in enumerate(decisions):
        where = f"decisions[{i}]"
        for field in ("id", "name", "question"):
            if not d.get(field):
                err(f"{where} is missing `{field}`")
        did = d.get("id")
        if did in seen:
            err(f"duplicate decision id {did}")
        seen.add(did)
        if d.get("gate") not in GATES:
            err(f"{did}: gate `{d.get('gate')}` not one of {GATES}")
        if d.get("authority") not in AUTHORITIES:
            err(f"{did}: authority `{d.get('authority')}` not one of {AUTHORITIES}")
        if not d.get("needs"):
            err(f"{did}: no `needs` — a decision with no required facts cannot refuse anything")
        for role in d.get("needs") or []:
            needed.setdefault(role, []).append(did)
        stake = d.get("stakes") or {}
        if d.get("authority") == "act" and stake.get("reversibility") == "low":
            warn(f"{did}: `act` authority on a low-reversibility decision — consider `ask`")

    # -- stages -----------------------------------------------------------
    for i, s in enumerate(stages):
        for live in s.get("live") or []:
            if live not in seen:
                err(f"stages[{i}] ({s.get('id')}) makes unknown decision `{live}` live")

    # -- pantry -----------------------------------------------------------
    pantry_files = sorted(pantry_dir.glob("*.yaml"))
    if not pantry_files:
        err(f"no pantry files in {pantry_dir} — a post with no facts can only refuse")

    present: set[str] = set()
    for path in pantry_files:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for role, payload in (data.get("facts") or {}).items():
            payload = payload or {}
            present.add(role)
            if payload.get("kind") not in FACT_KINDS:
                err(f"{path.name}: `{role}` kind `{payload.get('kind')}` not one of {FACT_KINDS}")
            if payload.get("kind") == ABSENT and not str(payload.get("note") or "").strip():
                err(f"{path.name}: `{role}` is absent with no note — describe the shape of the hole")
            authority = payload.get("authority")
            if authority not in FACT_AUTHORITY:
                err(f"{path.name}: `{role}` authority `{authority}` not one of {FACT_AUTHORITY}")
            if authority == "estimate" and payload.get("kind") != ABSENT:
                warn(f"{path.name}: `{role}` is an estimate — it will never clear a deterministic gate")
            as_of = payload.get("as_of")
            if as_of:
                try:
                    date.fromisoformat(str(as_of))
                except ValueError:
                    err(f"{path.name}: `{role}` as_of `{as_of}` is not an ISO date")
            ttl = payload.get("ttl_days")
            if not isinstance(ttl, int) or ttl <= 0:
                err(f"{path.name}: `{role}` ttl_days must be a positive integer")
            if role not in needed:
                err(
                    f"{path.name}: `{role}` is asked for by no decision — rule 02. "
                    "Either add the decision that breaks without it, or delete the row."
                )

    # -- the two-way audit ------------------------------------------------
    subject_roles = set(meta.get("context_fields") or {}) | set(meta.get("context_subject") or [])
    labels = set((meta.get("role_labels") or {}))
    for role, users in needed.items():
        if role not in present and role not in subject_roles:
            warn(f"`{role}` (needed by {','.join(users)}) has no pantry row — it will be absent")
        if role not in labels:
            warn(f"`{role}` has no entry in role_labels — a brief will show the raw key")

    return problems


# --------------------------------------------------------------------------
# cli
# --------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    parser = argparse.ArgumentParser(
        prog="adjutant",
        description="Bring your own industry: generate and validate a post.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new", help="write a runnable post for your own domain")
    p_new.add_argument("id", help="post id, e.g. acme-pm")
    p_new.add_argument("out", help="directory to write into")
    p_new.add_argument("--title", default="Regional PM", help="human name of the role")
    p_new.add_argument("--subject", default="product", help="what the role is about")
    p_new.add_argument(
        "--markets", default="MKT-A,MKT-B",
        help="comma-separated market ids, e.g. SG,HK",
    )
    p_new.add_argument("--force", action="store_true", help="write into a non-empty directory")

    p_val = sub.add_parser("validate", help="check a post before it decides anything")
    p_val.add_argument("path", help="directory containing post/ and pantry/")

    args = parser.parse_args(argv)

    if args.command == "new":
        out = Path(args.out)
        if out.exists() and any(out.iterdir()) and not args.force:
            print(f"refusing to write into {out}: not empty (use --force)")
            return 2
        markets = []
        for raw in args.markets.split(","):
            mid = _slug(raw.strip())
            if mid:
                markets.append((mid.upper(), raw.strip()))
        written = scaffold(out, _slug(args.id), args.title, args.subject, markets)
        print(f"wrote {len(written)} files to {out}")
        for path in written:
            print(f"  {path.relative_to(out)}")
        print()
        print("next:")
        print(f"  python -m adjutant validate {out}")
        print(f"  python {out / 'run.py'}")
        print()
        print("every pantry row is `absent` on purpose. Sourcing them is the work,")
        print("and the bench will tell you which decision each one unblocks.")
        return 0

    if args.command == "validate":
        root = Path(args.path)
        if not root.exists():
            print(f"no such path: {root}")
            return 2
        problems = validate(root)
        errors = [m for level, m in problems if level == "error"]
        warnings = [m for level, m in problems if level == "warning"]
        for message in errors:
            print(f"  ERROR    {message}")
        for message in warnings:
            print(f"  warning  {message}")
        if not problems:
            print("  clean — no structural problems found")
        print()
        if errors:
            print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
            return 1
        print(f"0 errors, {len(warnings)} warning(s)")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
