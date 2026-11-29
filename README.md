# RuleClock

Date-aware retrieval over versioned policy documents. An open source K Tech Corporation project.

## Quick start

Python 3.10+ is required. No API key, model download, or external service is needed.

```bash
python -m pip install -e .
python -m ruleclock examples/policies.json ask "refund requests" --as-of 2026-02-01
```

Dates use inclusive `effective_from` and exclusive `effective_to`. `supersedes` resolves a previous version when both date ranges are open. If unrelated versions overlap, both can appear; review the manifest before using results.

## Scope

Maintainers supply the effective dates and supersession links. The tool retrieves passages and does not interpret legal meaning or generate an answer.

Inputs stay on your machine. The commands print JSON that can be used by scripts or CI.

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
