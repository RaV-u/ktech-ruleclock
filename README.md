# RuleClock

**Find the document passage that applied on a specified date.** RuleClock imports versioned Markdown or text files, makes missing metadata and overlapping rules visible, and retrieves the exact source passage. It is an open source K Tech Corporation project.

[Try the browser demo](https://jayvaishnodevima.github.io/ktech-ruleclock/) · [Read the import format](#document-format)

## Quick start

Python 3.10+ is required. There is no API key, model download, or server.

```bash
git clone https://github.com/jayvaishnodevima/ktech-ruleclock.git
cd ktech-ruleclock
python -m pip install -e .
python -m ruleclock import examples/source_docs --output /tmp/ruleclock-manifest.json
python -m ruleclock /tmp/ruleclock-manifest.json audit
python -m ruleclock /tmp/ruleclock-manifest.json ask "What is the refund window?" --as-of 2026-02-01
```

The import command writes a JSON manifest with `documents` and `review`. If dates or topics are missing, it writes a draft and lists what needs review. Edit the manifest before querying. `audit` reports unresolved overlaps between versions of the same topic. An `ask` result has `status: ambiguous` and lists conflicting IDs when more than one independent version is active.

For a date-specific inventory, use:

```bash
python -m ruleclock /tmp/ruleclock-manifest.json timeline --as-of 2026-02-01 --topic refund
```

## Document format

Place `.md` or `.txt` files in a directory. The metadata block is explicit and reviewed by a person:

```markdown
---
id: refund-2026
topic: refund
effective_from: 2026-01-01
effective_to:
supersedes: refund-2025
title: Updated refund policy
---
Refund requests are accepted within 14 days of purchase.
```

`id` defaults to the relative filename. `topic` and `effective_from` must be supplied to query. Dates use `YYYY-MM-DD`; `effective_from` is inclusive and `effective_to` is exclusive. `supersedes` points to an older document ID with the same topic. A newer active version suppresses its ancestor even when the ancestor has no end date. Separate active versions of the same topic are reported as ambiguous. A blank line separates passages.

The `source` field in results points to the relative import path. It is an evidence locator, not an assertion that the wording is legally authoritative.

## Browser demo

The static demo in `docs/` imports `.md`, `.txt`, or a JSON manifest in the browser. You can review and edit IDs, topics, dates, replacement links, and text, ask a dated question, and download the reviewed manifest. Files are processed locally in the browser. You can also serve it yourself:

```bash
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000`. The sample collection shows a clean replacement chain; **Show overlap** demonstrates an unresolved conflict. The web demo and Python CLI use the same date and supersession rules.

## Limits

RuleClock performs keyword passage retrieval. It does not infer effective dates or amendments from prose, parse PDFs, resolve legal meaning, or generate an answer. The person preparing the collection must verify metadata and source text. JSON manifests and imported files stay local unless you choose to publish or share them.

## Tests

```bash
python -m unittest discover -s tests -v
node --test docs/core.test.mjs
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, project boundaries, and pull request guidance. Issues labeled `good first issue` identify small improvements.

## License

MIT. See [LICENSE](LICENSE).
