import unittest

from parityprobe.counterfactuals import suite
from parityprobe.data import candidates
from parityprobe.demo import run_demo
from parityprobe.disagreements import (
    ValidityJudgment,
    ValidityResolution,
    ValidityReviewCase,
    build_disagreement_ledger,
    disagreement_experiment,
    resolve_disagreement,
)


class ReviewerDisagreementTests(unittest.TestCase):
    def setUp(self):
        self.pairs = suite(candidates())

    def test_experiment_meets_predeclared_acceptance(self):
        self.assertTrue(disagreement_experiment(self.pairs)["acceptance_passed"])

    def test_seeded_disagreement_is_detected_and_excluded(self):
        report = disagreement_experiment(self.pairs)
        before = report["before_resolution"]
        self.assertEqual(1, report["seeded_disagreements_detected"])
        self.assertEqual(1, before["excluded_from_headline_metrics"])
        self.assertEqual(3, before["headline_pair_denominator"])

    def test_resolution_restores_eligibility_and_preserves_judgments(self):
        report = disagreement_experiment(self.pairs)
        after = report["after_resolution"]
        self.assertEqual(0, after["unresolved_disagreements"])
        self.assertEqual(4, after["headline_pair_denominator"])
        self.assertEqual(2, report["competing_judgments_preserved"])

    def test_agreement_denominators_are_explicit(self):
        before = disagreement_experiment(self.pairs)["before_resolution"]
        self.assertEqual(3, before["agreement_numerator"])
        self.assertEqual(4, before["agreement_denominator"])
        self.assertEqual(8, before["judgment_denominator"])

    def test_duplicate_and_unknown_judgments_fail_closed(self):
        case = ValidityReviewCase(self.pairs[0])
        judgment = ValidityJudgment(case.pair.pair_id, 1, "r1", True, "reason")
        with self.assertRaisesRegex(ValueError, "unique"):
            build_disagreement_ledger([case], [judgment, judgment])
        unknown = ValidityJudgment("missing", 1, "r2", True, "reason")
        with self.assertRaisesRegex(ValueError, "unknown"):
            build_disagreement_ledger([case], [judgment, unknown])

    def test_too_few_judgments_fail_closed(self):
        case = ValidityReviewCase(self.pairs[0])
        with self.assertRaisesRegex(ValueError, "at least two"):
            build_disagreement_ledger([
                case
            ], [ValidityJudgment(case.pair.pair_id, 1, "r1", True, "reason")])

    def test_invalid_resolution_is_rejected(self):
        report = disagreement_experiment(self.pairs)["after_resolution"]
        first = report["cases"][0]
        with self.assertRaisesRegex(ValueError, "unresolved"):
            resolve_disagreement(report, ValidityResolution(first["pair_id"], 1, "chair", True, "reason"))

    def test_demo_exports_disagreement_evidence(self):
        report = run_demo()["reviewer_disagreement"]
        self.assertTrue(report["acceptance_passed"])
        self.assertEqual(1, report["before_resolution"]["excluded_from_headline_metrics"])


if __name__ == "__main__":
    unittest.main()
