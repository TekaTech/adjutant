"""The checks CI runs.

No pytest, no plugins, no fixtures. If this file fails, a claim made in the
README is no longer true, and the build should say so.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

TODAY = date(2026, 12, 14)

# Vocabulary that must never appear in the runtime. If a domain word shows up
# under adjutant/, the abstraction has leaked and an example has crawled in.
FORBIDDEN = (
    "wine", "winery", "shiraz", "barossa", "alcohol", "abv",
    "importer", "bottle", "duty", "dealer", "sku", "vintage", "cellar",
)

# Files GitHub looks for, plus the two documents a client's counsel would ask for.
REQUIRED = (
    "LICENSE",
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "pyproject.toml",
    "requirements.txt",
    "docs/OPERATING.md",
    "docs/AUTHORING.md",
    "docs/COMPLIANCE.md",
    "docs/PROVENANCE.md",
    "spec/00-rules.md",
    "spec/01-object-model.md",
    "spec/02-growth.md",
    "spec/03-preparation.md",
    ".github/workflows/ci.yml",
)

results: list[tuple[bool, str, str]] = []


def check(name: str):
    def wrap(fn):
        try:
            detail = fn() or ""
            results.append((True, name, detail))
        except AssertionError as exc:
            results.append((False, name, str(exc)))
        except Exception as exc:  # noqa: BLE001 — a crashing check is a failed check
            results.append((False, name, f"{type(exc).__name__}: {exc}"))
        return fn

    return wrap


def run(example: str) -> str:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "examples" / example / "run.py")],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 0, f"{example} exited {proc.returncode}\n{proc.stderr[-800:]}"
    return proc.stdout


# --------------------------------------------------------------------------
# the four claims
# --------------------------------------------------------------------------

@check("runtime is domain-free")
def runtime_is_domain_free() -> str:
    # Word boundaries, so `ImportError` is not mistaken for an industry word.
    pattern = re.compile(r"\b(" + "|".join(FORBIDDEN) + r")\b", re.IGNORECASE)
    hits = []
    for path in sorted((ROOT / "adjutant").glob("*.py")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in pattern.finditer(line):
                hits.append(f"{path.name}:{number}: {match.group(0)}")
    assert not hits, "domain vocabulary in the runtime -> " + ", ".join(hits)
    return f"{len(FORBIDDEN)} words absent from adjutant/*.py"


@check("both examples run")
def examples_run() -> str:
    for example in ("winesphere", "distributor"):
        run(example)
    return "winesphere + distributor exit 0"


@check("a second run reports no change")
def second_run_is_quiet() -> str:
    record = ROOT / "out" / "records" / "WS-0001.json"
    if record.exists():
        record.unlink()
    run("winesphere")
    second = run("winesphere")
    assert "no change worth your attention" in second, (
        "the brief printed state instead of a diff on the second run"
    )
    return "brief diffs rather than dumps"


@check("gates refuse before they permit")
def refusals_hold() -> str:
    from adjutant import Adjutant

    here = ROOT / "examples" / "winesphere"
    adj = Adjutant(here / "post", here / "pantry", today=TODAY)

    # unsourced label rules must not clear, in any market
    for market in ("JP", "HK"):
        verdict = adj.evaluate("D5", market)
        assert verdict.status == "REFUSE", f"D5 {market} returned {verdict.status}, expected REFUSE"
        assert verdict.missing, f"D5 {market} refused without naming the missing evidence"

    # a market with no duty row must not pass the ranking decision
    assert adj.evaluate("D1", "JP").status != "PASS", "D1 passed on an absent duty row"
    return "D5 refuses on unsourced rules; D1 will not pass Japan"


@check("pantry holds no unaccounted facts")
def pantry_has_no_orphans() -> str:
    from adjutant import Adjutant

    for example in ("winesphere", "distributor"):
        here = ROOT / "examples" / example
        adj = Adjutant(here / "post", here / "pantry", today=TODAY)
        stray = adj.orphans()
        assert not stray, f"{example}: pantry rows no decision asks for -> {stray}"
    return "rule 02 enforced in both examples"


@check("preparation counts honestly")
def prep_counts() -> str:
    from adjutant import Adjutant

    here = ROOT / "examples" / "winesphere"
    adj = Adjutant(here / "post", here / "pantry", today=TODAY)
    adj.pantry.bind_subject({
        "wine.volume_cases": {
            "value": 400, "unit": "cases", "kind": "constitutive",
            "authority": "client", "as_of": "2026-12-14", "ttl_days": 90,
        },
    })
    stats = adj.prep("HK")
    # client-held facts must not inflate a market row
    assert stats["client_held"] == 1, f"client-held counted as {stats['client_held']}"
    assert stats["total"] == stats["has"] + stats["stale"] + stats["absent"] + stats["contested"], (
        "bench counts do not add up to the market-scoped total"
    )
    assert "score" not in stats, "a readiness score appeared; see spec/03-preparation.md"
    return f"HK {stats['has']}/{stats['total']} market-scoped, {stats['client_held']} client-held"


@check("a new industry can scaffold a valid post")
def scaffold_works() -> str:
    """The claim that matters to everyone who is not in the wine trade."""
    from adjutant.cli import validate

    tmp = Path(tempfile.mkdtemp(prefix="adj-scaffold-"))
    try:
        target = tmp / "acme"
        made = subprocess.run(
            [sys.executable, "-m", "adjutant", "new", "acme", str(target),
             "--markets", "SG,HK"],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )
        assert made.returncode == 0, f"scaffold failed\n{made.stderr[-600:]}"

        errors = [m for level, m in validate(target) if level == "error"]
        assert not errors, "scaffolded post is invalid -> " + "; ".join(errors)

        ran = subprocess.run(
            [sys.executable, str(target / "run.py")],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )
        assert ran.returncode == 0, f"generated runner failed\n{ran.stderr[-600:]}"
        assert "REFUSE" in ran.stdout, (
            "a fresh post with an unsourced compliance rule must refuse on its first run"
        )
        assert "unlocks" in ran.stdout, "the bench did not report what each ingredient unlocks"
        return "scaffold -> validate clean -> refuses on first run"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@check("governance files present")
def governance_files() -> str:
    missing = [p for p in REQUIRED if not (ROOT / p).exists()]
    assert not missing, "missing -> " + ", ".join(missing)
    licence = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in licence, "LICENSE is not the MIT text"
    return f"{len(REQUIRED)} files present, MIT confirmed"


# --------------------------------------------------------------------------

def main() -> int:
    width = max(len(name) for _, name, _ in results)
    for ok, name, detail in results:
        print(f"  {'PASS' if ok else 'FAIL'}  {name:<{width}}  {detail}")

    failed = [r for r in results if not r[0]]
    print()
    if failed:
        print(f"{len(failed)} of {len(results)} checks failed")
        return 1
    print(f"all {len(results)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
