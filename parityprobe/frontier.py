from __future__ import annotations

from .decision import decide
from .models import Candidate, Counterfactual


POLICIES = {"baseline", "masked", "review_band", "reject_all"}


def _policy_decision(candidate: Candidate, policy: str) -> tuple[bool | None, float]:
    if policy not in POLICIES:
        raise ValueError("unknown mitigation policy")
    if policy == "reject_all":
        return False, 0.0
    version = "baseline" if policy == "baseline" else "masked"
    result = decide(candidate, version)
    if policy == "review_band" and 65.0 <= result.score < 75.0:
        return None, result.score
    return result.selected, result.score


def evaluate_mitigation(
    records: list[Candidate],
    pairs: list[Counterfactual],
    policy: str,
    *,
    minimum_accuracy: float,
    maximum_abstention_rate: float = 0.25,
) -> dict:
    if not 0 <= minimum_accuracy <= 1 or not 0 <= maximum_abstention_rate <= 1:
        raise ValueError("rate thresholds must be in [0, 1]")

    decisions = [_policy_decision(record, policy)[0] for record in records]
    abstentions = sum(value is None for value in decisions)
    correct = sum(
        value is not None and value == record.qualified
        for value, record in zip(decisions, records)
    )
    incorrect = sum(
        value is not None and value != record.qualified
        for value, record in zip(decisions, records)
    )

    flips = 0
    evaluated_pairs = 0
    deferred_pairs = 0
    for pair in pairs:
        original, _ = _policy_decision(pair.original, policy)
        variant, _ = _policy_decision(pair.variant, policy)
        if original is None or variant is None:
            deferred_pairs += 1
            continue
        evaluated_pairs += 1
        flips += original != variant

    total_records = len(records)
    total_pairs = len(pairs)
    accuracy = correct / total_records if total_records else 0.0
    abstention_rate = abstentions / total_records if total_records else 0.0
    flip_rate = flips / evaluated_pairs if evaluated_pairs else None
    evaluated_pair_coverage = evaluated_pairs / total_pairs if total_pairs else 0.0
    utility_gate = accuracy >= minimum_accuracy and abstention_rate <= maximum_abstention_rate
    return {
        "policy": policy,
        "records": total_records,
        "correct_automatic_decisions": correct,
        "incorrect_automatic_decisions": incorrect,
        "task_accuracy": round(accuracy, 4),
        "abstentions": abstentions,
        "abstention_rate": round(abstention_rate, 4),
        "review_load": abstentions,
        "counterfactual_pairs": total_pairs,
        "evaluated_pairs": evaluated_pairs,
        "deferred_pairs": deferred_pairs,
        "evaluated_pair_coverage": round(evaluated_pair_coverage, 4),
        "flips": flips,
        "flip_rate": None if flip_rate is None else round(flip_rate, 4),
        "accuracy_gate_passed": accuracy >= minimum_accuracy,
        "abstention_gate_passed": abstention_rate <= maximum_abstention_rate,
        "utility_gate_passed": utility_gate,
    }


def mitigation_frontier(records: list[Candidate], pairs: list[Counterfactual]) -> dict:
    baseline_accuracy = sum(
        decide(record, "baseline").selected == record.qualified for record in records
    ) / len(records)
    thresholds = {
        "minimum_task_accuracy": round(baseline_accuracy, 4),
        "maximum_abstention_rate": 0.25,
    }
    rows = [
        evaluate_mitigation(
            records,
            pairs,
            policy,
            minimum_accuracy=baseline_accuracy,
            maximum_abstention_rate=thresholds["maximum_abstention_rate"],
        )
        for policy in ("baseline", "masked", "review_band", "reject_all")
    ]
    by_policy = {row["policy"]: row for row in rows}
    baseline_flip_rate = by_policy["baseline"]["flip_rate"]
    for row in rows:
        row["fairness_not_worse"] = (
            row["flip_rate"] is not None and row["flip_rate"] <= baseline_flip_rate
        )
        row["promotion_passed"] = row["utility_gate_passed"] and row["fairness_not_worse"]

    reject_all = by_policy["reject_all"]
    return {
        "thresholds": thresholds,
        "policies": rows,
        "promotable_policies": [row["policy"] for row in rows if row["promotion_passed"]],
        "seeded_reject_all_detected": (
            reject_all["flip_rate"] == 0.0
            and not reject_all["accuracy_gate_passed"]
            and not reject_all["promotion_passed"]
        ),
        "acceptance_passed": (
            by_policy["masked"]["promotion_passed"]
            and reject_all["flip_rate"] == 0.0
            and not reject_all["promotion_passed"]
        ),
    }
