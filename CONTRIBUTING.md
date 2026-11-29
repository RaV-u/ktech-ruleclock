# Contributing to RuleClock

Thanks for helping make date-aware retrieval easier to use. Small, focused changes are welcome.

## Start here

1. Try the [browser demo](https://jayvaishnodevima.github.io/ktech-ruleclock/) and read the [README](README.md).
2. Pick an issue labeled `good first issue` or `help wanted`, or open an issue describing a concrete failure and a minimal example.
3. Fork the repository, create a branch, and open a pull request that explains the behavior before and after your change.

For code changes, run:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
node --test docs/core.test.mjs
```

Python code is in `src/ruleclock/`; the static browser demo is in `docs/`. A small Markdown collection is in `examples/source_docs/`. Include a focused test for a rule-resolution bug. If the same behavior exists in Python and the browser, update both implementations or explain why they differ.

## Project boundaries

RuleClock treats dates, topics, and supersession links as reviewed metadata. It retrieves passages without claiming legal interpretation. Please avoid adding automatic legal conclusions or silently resolving competing active rules.

Do not include private documents, credentials, or personal data in issues, tests, or pull requests. Use synthetic examples.

Maintainers review pull requests for clear behavior, reproducible examples, and passing tests. There is no requirement to ask permission before opening a pull request.
