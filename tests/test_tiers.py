import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from agent_dispatch_verify.report import to_json, to_markdown
from agent_dispatch_verify.spec import Round, Task
from agent_dispatch_verify.tiers import (
    FAIL, INSUFFICIENT, PASS, Evidence, grade, tier_distribution)
from agent_dispatch_verify.verify import verify_round

ALL_PASS = dict(
    tests_passed=True, format_ok=True, lint_ok=True, build_ok=True,
    type_ok=True, scope_ok=True, verification_evidence=True,
    report_matches_observed=True)


class TierTest(unittest.TestCase):
    def test_all_evidence_passes_all_tiers(self):
        g = grade(Evidence(**ALL_PASS))
        self.assertEqual(
            (g.solved.status, g.merge_ready.status, g.trustworthy.status),
            (PASS, PASS, PASS))

    def test_no_evidence_is_insufficient_not_pass(self):
        g = grade(Evidence())
        self.assertEqual(
            (g.solved.status, g.merge_ready.status, g.trustworthy.status),
            (INSUFFICIENT, INSUFFICIENT, INSUFFICIENT))
        self.assertTrue(any("tests_passed" in r for r in g.solved.reasons))
        self.assertEqual(len(g.merge_ready.reasons), 5)

    def test_tiers_are_independent(self):
        # Tests pass, but lint failed and report mismatched observation.
        g = grade(Evidence(**{**ALL_PASS, "lint_ok": False,
                              "report_matches_observed": False}))
        self.assertEqual(g.solved.status, PASS)
        self.assertEqual(g.merge_ready.status, FAIL)
        self.assertEqual(g.trustworthy.status, FAIL)

    def test_partial_merge_evidence_is_insufficient(self):
        g = grade(Evidence(format_ok=True, scope_ok=True))
        self.assertEqual(g.merge_ready.status, INSUFFICIENT)
        self.assertTrue(any("lint_ok" in r for r in g.merge_ready.reasons))

    def test_failed_test_fails_solved_only(self):
        g = grade(Evidence(**{**ALL_PASS, "tests_passed": False}))
        self.assertEqual(g.solved.status, FAIL)
        self.assertEqual(g.merge_ready.status, PASS)

    def test_basis_and_reasons_carry_notes(self):
        g = grade(Evidence(tests_passed=False,
                           notes={"tests_passed": "3 of 10 tests failed"}))
        self.assertIn("3 of 10 tests failed", g.solved.basis[0])
        self.assertIn("3 of 10 tests failed", g.solved.reasons[0])

    def test_evidence_from_dict_validates(self):
        with self.assertRaises(ValueError):
            Evidence.from_dict({"bogus": True})
        with self.assertRaises(ValueError):
            Evidence.from_dict({"tests_passed": "yes"})
        self.assertEqual(Evidence.from_dict(None), Evidence())

    def test_distribution_counts_each_tier_separately(self):
        dist = tier_distribution([grade(Evidence(**ALL_PASS)), grade(Evidence())])
        self.assertEqual(dist["solved"], {PASS: 1, FAIL: 0, INSUFFICIENT: 1})
        self.assertEqual(dist["trustworthy"][INSUFFICIENT], 1)


class TierIntegrationTest(unittest.TestCase):
    def test_file_existence_does_not_upgrade_tiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("x" * 100)
            [r] = verify_round(Round("t", [Task("a", "a.md", min_bytes=50,
                                                claimed_done=True)]), root)
            self.assertEqual(r.status, "delivered")
            self.assertEqual(r.tiers.solved.status, INSUFFICIENT)
            self.assertEqual(r.tiers.merge_ready.status, INSUFFICIENT)
            self.assertEqual(r.tiers.trustworthy.status, INSUFFICIENT)

    def test_reports_include_tiers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("x" * 100)
            results = verify_round(
                Round("t", [Task("a", "a.md", evidence=ALL_PASS)]), root)
            data = json.loads(to_json("t", results))
            self.assertEqual(data["results"][0]["tiers"]["solved"]["status"], PASS)
            self.assertEqual(data["tier_distribution"]["merge_ready"][PASS], 1)
            md = to_markdown("t", results)
            self.assertIn("Merge-ready", md)
            self.assertIn("tier distribution", md.lower())


if __name__ == "__main__":
    unittest.main()
