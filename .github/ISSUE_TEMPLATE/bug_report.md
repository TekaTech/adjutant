---
name: Bug report
about: Something in the runtime or an example behaves against the rules
title: ""
labels: bug
---

## What happened

<!-- One sentence. If it needs a paragraph, it may be two bugs. -->

## What the rules say should happen

<!-- Cite the rule, the gate, or the doc. "D5 should REFUSE because..." -->

## Smallest reproduction

<!-- The smallest post/ + pantry/ that shows it. Six lines of YAML is usually enough. -->

```yaml
# post/decisions.yaml
```

```bash
python examples/.../run.py
```

## Output

```
paste the relevant lines
```

## Version and environment

- Adjutant version or commit:
- Python version:
- OS:

## Have you checked

- [ ] `python tests/check.py` passes on a clean clone
- [ ] The report contains no client data, prices, or names (see SECURITY.md)
- [ ] This is not a request to remove a refusal — those are reported as design
      discussions, not bugs
