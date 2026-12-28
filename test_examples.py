"""Portable synthetic fixture controls and additional safety regressions."""
import json
import socket
import unittest
from pathlib import Path
from unittest.mock import patch

from closurelens_review import analyze
from closurelens_review.reader import read_case

ROOT = Path(__file__).resolve().parent
CASES = sorted((ROOT / "examples").glob("*.json"))


class ReviewExamples(unittest.TestCase):
    def cases(self):
        self.assertEqual(len(CASES), 6)
        return [read_case(p) for p in CASES]

    def test_golden(self):
        expected = [(1, 1, 2), (1, 0, 1), (1, 0, 1), (1, 0, 2), (1, 0, 2), (2, 0, 0)]
        for p, case, (supported, changed, blockers) in zip(CASES, self.cases(), expected, strict=True):
            with self.subTest(p=p.name):
                out = analyze(case)
                self.assertEqual(out["metrics"], dict(Claims=2, Supported=supported, Changed=changed, Blockers=blockers))
                self.assertEqual(out["review"]["state"], "pending")
        reports = [analyze(c) for c in self.cases()]
        self.assertEqual(reports[0]["changes"], ["C0 · SUPPORTED → CONTRADICTED"])
        self.assertEqual(reports[1]["claims"][1]["result"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(reports[2]["claims"][0]["result"], "CITATION_GAP")

    def test_cutoff_and_future_hold(self):
        c = self.cases()[0]
        c["as_of"] = c["reviewed"]
        out = analyze(c)
        self.assertFalse(out["blockers"])
        self.assertGreater(out["review"]["holds"]["receipts"], 0)
        self.assertEqual(out["mode"], "Review required")

    def test_uncited_contradiction(self):
        c = self.cases()[0]
        c["claims"][0]["refs"] = []
        self.assertEqual(analyze(c)["claims"][0]["result"], "CONTRADICTED")

    def test_partial_restoration_requires_citation(self):
        c = self.cases()[1]
        e = c["evidence"][1]
        c["evidence"].append(dict(e, id="E3", start=e["end"], end=c["end"]))
        self.assertEqual(analyze(c)["claims"][1]["result"], "CITATION_GAP")
        c["claims"][1]["refs"].append("E3")
        self.assertFalse(analyze(c)["blockers"])

    def test_failed_or_incomplete_query_cannot_prove_absence(self):
        for status in ("partial", "failed", "truncated", "unavailable"):
            c = self.cases()[-1]
            c["evidence"][0]["status"] = status
            with self.subTest(status=status):
                self.assertTrue(analyze(c)["blockers"])

    def test_dedup_conflict_and_unknown_action(self):
        c = self.cases()[0]
        e = c["evidence"][-1]
        c["evidence"].append(dict(e, id="E4"))
        self.assertEqual(analyze(c)["claims"][0]["observed"], 1)
        c["evidence"][-1]["events"] = [dict(e["events"][0], action="failure")]
        with self.assertRaises(ValueError):
            analyze(c)
        c = self.cases()[0]
        c["evidence"][-1]["events"][0]["action"] = "Success"
        with self.assertRaises(ValueError):
            analyze(c)

    def test_policy_cannot_be_weakened(self):
        c = self.cases()[-1]
        c["additional_checks"] = {"authentication": "failure"}
        self.assertTrue(analyze(c)["blockers"])

    def test_detection_is_context_not_coverage(self):
        c = self.cases()[0]
        c["detection"] = dict(case_id="LAB-001", tool="MissedSignal", version=1, runs=[{"result": "RUN_FAILED"}])
        self.assertEqual(analyze(c)["coverage"]["authentication"], [])
        c["detection"]["case_id"] = "wrong"
        with self.assertRaises(ValueError):
            analyze(c)

    def test_examples_deterministic_with_network_disabled(self):
        with patch.object(socket, "socket", side_effect=AssertionError("Unexpected network access")), patch.object(socket, "getaddrinfo", side_effect=AssertionError("Unexpected DNS")):
            for c in self.cases():
                first = analyze(c)
                self.assertEqual(first, analyze(c))
                json.dumps(first, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
