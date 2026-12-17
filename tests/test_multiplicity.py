from dataclasses import replace
import unittest

from parityprobe.demo import run_demo
from parityprobe.multiplicity import (
    Hypothesis,
    HypothesisFamily,
    benjamini_hochberg,
    evaluate_family,
    exact_binomial_greater,
    null_family_experiment,
)


class MultiplicityTests(unittest.TestCase):
    def setUp(self):
        self.family = HypothesisFamily(
            family_id="fixture",
            version="1",
            alpha=0.05,
            correction="benjamini-hochberg",
            hypotheses=(
                Hypothesis("h1", "name", "flip", 0.1),
                Hypothesis("h2", "zip", "flip", 0.1),
            ),
        )
        self.observations = [
            {"hypothesis_id": "h1", "successes": 5, "trials": 20},
            {"hypothesis_id": "h2", "successes": 1, "trials": 20},
        ]

    def test_all_null_fixture_blocks_raw_false_finding(self):
        result = null_family_experiment()
        self.assertEqual(8, result["hypothesis_denominator"])
        self.assertEqual(160, result["observation_denominator"])
        self.assertEqual(1, result["raw_discoveries"])
        self.assertEqual(0, result["fdr_discoveries"])
        self.assertTrue(result["acceptance_passed"])

    def test_adjusted_and_raw_evidence_remain_visible(self):
        result = evaluate_family(self.family, self.observations)
        first = result["rows"][0]
        self.assertLessEqual(first["raw_p_value"], 0.05)
        self.assertGreater(first["adjusted_p_value"], first["raw_p_value"])
        self.assertTrue(first["raw_significant"])
        self.assertFalse(first["fdr_significant"])

    def test_family_requires_exact_observation_coverage(self):
        with self.assertRaisesRegex(ValueError, "exactly cover"):
            evaluate_family(self.family, self.observations[:-1])
        unknown = [self.observations[0], {**self.observations[1], "hypothesis_id": "unknown"}]
        with self.assertRaisesRegex(ValueError, "exactly cover"):
            evaluate_family(self.family, unknown)
        with self.assertRaisesRegex(ValueError, "unique"):
            evaluate_family(self.family, [self.observations[0], self.observations[0]])

    def test_family_contract_fails_closed(self):
        invalid = (
            replace(self.family, alpha=0),
            replace(self.family, correction="none"),
            replace(self.family, hypotheses=()),
            replace(self.family, hypotheses=(self.family.hypotheses[0],) * 2),
        )
        for family in invalid:
            with self.subTest(family=family), self.assertRaises(ValueError):
                evaluate_family(family, self.observations)

    def test_invalid_counts_and_p_values_are_rejected(self):
        with self.assertRaises(ValueError):
            exact_binomial_greater(2, 1, 0.1)
        with self.assertRaises(ValueError):
            benjamini_hochberg([])
        broken = [{**self.observations[0], "trials": 0}, self.observations[1]]
        with self.assertRaises(ValueError):
            evaluate_family(self.family, broken)

    def test_demo_exports_family_denominators(self):
        result = run_demo()["multiple_comparisons"]
        self.assertEqual("synthetic-all-null-attributes", result["family_id"])
        self.assertEqual(8, result["hypothesis_denominator"])
        self.assertTrue(result["acceptance_passed"])


if __name__ == "__main__":
    unittest.main()
