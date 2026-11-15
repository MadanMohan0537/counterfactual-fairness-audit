import unittest

from parityprobe.counterfactuals import suite
from parityprobe.data import candidates
from parityprobe.frontier import evaluate_mitigation, mitigation_frontier
from parityprobe.report import render_html
from parityprobe.demo import run_demo
from parityprobe.validity import filter_valid


class MitigationFrontierTests(unittest.TestCase):
    def setUp(self):
        self.records = candidates()
        self.pairs, _ = filter_valid(suite(self.records))

    def test_masked_policy_is_promotable(self):
        result = mitigation_frontier(self.records, self.pairs)
        self.assertIn("masked", result["promotable_policies"])

    def test_reject_all_has_perfect_parity_but_fails_utility(self):
        result = mitigation_frontier(self.records, self.pairs)
        reject = next(row for row in result["policies"] if row["policy"] == "reject_all")
        self.assertEqual(0.0, reject["flip_rate"])
        self.assertFalse(reject["accuracy_gate_passed"])
        self.assertFalse(reject["promotion_passed"])
        self.assertTrue(result["seeded_reject_all_detected"])

    def test_review_band_reports_load_and_coverage(self):
        result = mitigation_frontier(self.records, self.pairs)
        review = next(row for row in result["policies"] if row["policy"] == "review_band")
        self.assertGreater(review["review_load"], 0)
        self.assertGreater(review["deferred_pairs"], 0)
        self.assertLess(review["evaluated_pair_coverage"], 1.0)

    def test_denominators_reconcile(self):
        result = mitigation_frontier(self.records, self.pairs)
        for row in result["policies"]:
            self.assertEqual(row["records"], row["correct_automatic_decisions"] + row["incorrect_automatic_decisions"] + row["abstentions"])
            self.assertEqual(row["counterfactual_pairs"], row["evaluated_pairs"] + row["deferred_pairs"])

    def test_invalid_policy_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_mitigation(self.records, self.pairs, "unknown", minimum_accuracy=0.5)

    def test_invalid_threshold_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_mitigation(self.records, self.pairs, "masked", minimum_accuracy=1.1)

    def test_acceptance_experiment_passes(self):
        self.assertTrue(mitigation_frontier(self.records, self.pairs)["acceptance_passed"])

    def test_html_reports_frontier_and_coverage(self):
        output = render_html(run_demo())
        self.assertIn("Mitigation utility frontier", output)
        self.assertIn("Pair coverage", output)
        self.assertIn("reject_all", output)


if __name__ == "__main__":
    unittest.main()
