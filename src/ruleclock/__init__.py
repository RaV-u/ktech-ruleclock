"""Date-aware retrieval over explicitly versioned documents."""

from __future__ import annotations

import re
from datetime import date


def _day(value: str) -> date:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"date must use YYYY-MM-DD: {value}")
    return date.fromisoformat(value)


def validate(documents: list[dict]) -> None:
    ids = set()
    for item in documents:
        identifier = item.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError("each document needs a nonempty id")
        if identifier in ids:
            raise ValueError(f"duplicate id: {identifier}")
        ids.add(identifier)
        if not item.get("topic") or not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError(f"missing topic or text: {identifier}")
        if not item.get("effective_from"):
            raise ValueError(f"missing effective_from: {identifier}")
        start = _day(item["effective_from"])
        end = _day(item["effective_to"]) if item.get("effective_to") else None
        if end is not None and end <= start:
            raise ValueError(f"effective_to must be after effective_from: {identifier}")
    by_id = {item["id"]: item for item in documents}
    for item in documents:
        seen = {item["id"]}
        parent = item.get("supersedes")
        while parent:
            if parent not in by_id:
                raise ValueError(f"unknown supersedes id: {parent}")
            if parent in seen:
                raise ValueError(f"supersedes cycle at: {parent}")
            if by_id[parent]["topic"] != item["topic"]:
                raise ValueError(f"supersedes topic mismatch: {item['id']}")
            seen.add(parent)
            parent = by_id[parent].get("supersedes")


def audit(documents: list[dict]) -> list[dict]:
    """Report unresolved overlaps for a shared policy topic.

    Supersession chains are intentional overlaps. Parallel active versions of
    the same topic need a human decision, even if their wording agrees.
    """
    validate(documents)
    issues = []
    boundaries = sorted({_day(d["effective_from"]) for d in documents} |
                        {_day(d["effective_to"]) for d in documents if d.get("effective_to")})
    for index, start in enumerate(boundaries):
        end = boundaries[index + 1] if index + 1 < len(boundaries) else None
        active = applicable(documents, start.isoformat())
        for topic in sorted({d["topic"] for d in active}):
            ids = sorted(d["id"] for d in active if d["topic"] == topic)
            if len(ids) < 2:
                continue
            if issues and issues[-1]["topic"] == topic and issues[-1]["ids"] == ids and issues[-1]["to"] == start.isoformat():
                issues[-1]["to"] = end.isoformat() if end else None
            else:
                issues.append({"type": "overlap", "topic": topic, "ids": ids, "from": start.isoformat(),
                               "to": end.isoformat() if end else None})
    return issues


def applicable(documents: list[dict], on: str, topic: str | None = None) -> list[dict]:
    validate(documents)
    day = _day(on)
    selected = []
    for item in documents:
        if topic and item["topic"] != topic:
            continue
        start = _day(item["effective_from"])
        end = _day(item["effective_to"]) if item.get("effective_to") else None
        if start <= day and (end is None or day < end):
            selected.append(item)
    # A newer applicable version replaces its ancestor even when metadata omits
    # the ancestor's end date. Unrelated overlapping versions stay visible.
    by_id = {item["id"]: item for item in documents}
    suppressed = set()
    for item in selected:
        parent = item.get("supersedes")
        while parent:
            suppressed.add(parent)
            parent = by_id[parent].get("supersedes")
    return [item for item in selected if item["id"] not in suppressed]


def ask(documents: list[dict], question: str, on: str, topic: str | None = None) -> dict:
    words = set(re.findall(r"\w+", question.casefold())) - {
        "the", "a", "an", "is", "are", "what", "when", "how", "on", "for", "to", "in", "of", "my",
    }
    candidates = []
    active = applicable(documents, on, topic)
    conflicts = [{"topic": key, "ids": sorted(d["id"] for d in active if d["topic"] == key)}
                 for key in sorted({d["topic"] for d in active})
                 if sum(d["topic"] == key for d in active) > 1]
    for item in active:
        passages = [p.strip() for p in re.split(r"\n\s*\n", item["text"]) if p.strip()]
        for passage in passages:
            score = len(words & set(re.findall(r"\w+", passage.casefold())))
            if score:
                candidates.append({"id": item["id"], "topic": item["topic"], "source": item.get("source"),
                                   "effective_from": item["effective_from"], "effective_to": item.get("effective_to"),
                                   "passage": passage, "score": score})
    candidates.sort(key=lambda x: (-x["score"], x["id"], x["passage"]))
    if not topic:
        matched_topics = {c["topic"] for c in candidates}
        conflicts = [issue for issue in conflicts if issue["topic"] in matched_topics]
    status = "ambiguous" if conflicts else "matched" if candidates else "no_match"
    return {"as_of": on, "question": question, "matches": candidates[:5], "conflicts": conflicts, "status": status}
