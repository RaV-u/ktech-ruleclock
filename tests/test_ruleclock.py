import unittest

from ruleclock import applicable, ask, validate


DOCS = [
    {"id": "old", "topic": "refund", "effective_from": "2025-01-01", "text": "Refunds are allowed within 30 days."},
    {"id": "new", "topic": "refund", "effective_from": "2026-01-01", "supersedes": "old", "text": "Refunds are allowed within 14 days."},
]


class RuleClockTests(unittest.TestCase):
    def test_boundary_and_supersession(self):
        self.assertEqual([d["id"] for d in applicable(DOCS, "2025-12-31")], ["old"])
        self.assertEqual([d["id"] for d in applicable(DOCS, "2026-01-01")], ["new"])

    def test_evidence_not_synthesized_answer(self):
        result = ask(DOCS, "refund days", "2026-03-01")
        self.assertEqual(result["matches"][0]["passage"], "Refunds are allowed within 14 days.")
        self.assertEqual(ask(DOCS, "elephant", "2026-03-01")["status"], "no_match")

    def test_cycle_rejected(self):
        docs = [dict(DOCS[0], supersedes="new"), DOCS[1]]
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate(docs)


if __name__ == "__main__":
    unittest.main()
