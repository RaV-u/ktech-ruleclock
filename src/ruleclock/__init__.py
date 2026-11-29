"""Date-aware retrieval over explicitly versioned documents."""

from __future__ import annotations

import re
from datetime import date


def _day(value: str) -> date:
    return date.fromisoformat(value)


def validate(documents: list[dict]) -> None:
    ids = set()
    for item in documents:
        identifier = item["id"]
        if identifier in ids:
            raise ValueError(f"duplicate id: {identifier}")
        ids.add(identifier)
        if not item.get("topic") or not item.get("text", "").strip():
            raise ValueError(f"missing topic or text: {identifier}")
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
    for item in applicable(documents, on, topic):
        passages = [p.strip() for p in re.split(r"\n\s*\n", item["text"]) if p.strip()]
        for passage in passages:
            score = len(words & set(re.findall(r"\w+", passage.casefold())))
            if score:
                candidates.append({"id": item["id"], "topic": item["topic"], "effective_from": item["effective_from"], "passage": passage, "score": score})
    candidates.sort(key=lambda x: (-x["score"], x["id"], x["passage"]))
    return {"as_of": on, "question": question, "matches": candidates[:5], "status": "matched" if candidates else "no_match"}
