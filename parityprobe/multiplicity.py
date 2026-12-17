from __future__ import annotations

from dataclasses import asdict, dataclass
from math import comb


@dataclass(frozen=True)
class Hypothesis:
    hypothesis_id: str
    attribute: str
    metric: str
    null_rate: float
    alternative: str = "greater"


@dataclass(frozen=True)
class HypothesisFamily:
    family_id: str
    version: str
    alpha: float
    correction: str
    hypotheses: tuple[Hypothesis, ...]


def _validate_family(family: HypothesisFamily) -> None:
    if not family.family_id.strip() or not family.version.strip():
        raise ValueError("family ID and version are required")
    if not 0 < family.alpha < 1:
        raise ValueError("family alpha must be between zero and one")
    if family.correction != "benjamini-hochberg":
        raise ValueError("unsupported correction method")
    ids = [item.hypothesis_id for item in family.hypotheses]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("hypothesis IDs must be non-empty and unique")
    for item in family.hypotheses:
        if not item.attribute.strip() or not item.metric.strip():
            raise ValueError("attribute and metric are required")
        if item.alternative != "greater":
            raise ValueError("only the predeclared greater alternative is supported")
        if not 0 <= item.null_rate <= 1:
            raise ValueError("null rates must be between zero and one")


def exact_binomial_greater(successes: int, trials: int, null_rate: float) -> float:
    if trials <= 0 or not 0 <= successes <= trials:
        raise ValueError("trials must be positive and successes must fit the denominator")
    probability = sum(
        comb(trials, k) * null_rate**k * (1 - null_rate) ** (trials - k)
        for k in range(successes, trials + 1)
    )
    return round(min(1.0, probability), 8)


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    if not p_values or any(not 0 <= value <= 1 for value in p_values):
        raise ValueError("p-values must be a non-empty list between zero and one")
    ranked = sorted(enumerate(p_values), key=lambda item: item[1])
    adjusted = [1.0] * len(p_values)
    running = 1.0
    for rank_index in range(len(ranked) - 1, -1, -1):
        original_index, value = ranked[rank_index]
        rank = rank_index + 1
        running = min(running, value * len(p_values) / rank)
        adjusted[original_index] = round(min(1.0, running), 8)
    return adjusted


def evaluate_family(
    family: HypothesisFamily, observations: list[dict[str, int]]
) -> dict:
    _validate_family(family)
    observed_ids = [row.get("hypothesis_id") for row in observations]
    expected_ids = [item.hypothesis_id for item in family.hypotheses]
    if len(observed_ids) != len(set(observed_ids)):
        raise ValueError("observation hypothesis IDs must be unique")
    if set(observed_ids) != set(expected_ids):
        raise ValueError("observations must exactly cover the registered family")

    by_id = {row["hypothesis_id"]: row for row in observations}
    rows = []
    raw_p_values = []
    for hypothesis in family.hypotheses:
        observation = by_id[hypothesis.hypothesis_id]
        trials = observation.get("trials")
        successes = observation.get("successes")
        if not isinstance(trials, int) or not isinstance(successes, int):
            raise ValueError("successes and trials must be integers")
        raw_p = exact_binomial_greater(successes, trials, hypothesis.null_rate)
        raw_p_values.append(raw_p)
        rows.append(
            {
                **asdict(hypothesis),
                "successes": successes,
                "trials": trials,
                "observed_rate": round(successes / trials, 4),
                "raw_p_value": raw_p,
            }
        )

    adjusted = benjamini_hochberg(raw_p_values)
    for row, adjusted_p in zip(rows, adjusted):
        row["raw_significant"] = row["raw_p_value"] <= family.alpha
        row["adjusted_p_value"] = adjusted_p
        row["fdr_significant"] = adjusted_p <= family.alpha

    return {
        "family_id": family.family_id,
        "family_version": family.version,
        "correction": family.correction,
        "family_alpha": family.alpha,
        "hypothesis_denominator": len(rows),
        "observation_denominator": sum(row["trials"] for row in rows),
        "raw_discoveries": sum(row["raw_significant"] for row in rows),
        "fdr_discoveries": sum(row["fdr_significant"] for row in rows),
        "rows": rows,
        "limitations": [
            "Multiplicity control does not repair invalid counterfactuals or biased sampling.",
            "The family and correction method must be registered before outcomes are inspected.",
            "An adjusted non-finding is not evidence that disparities are absent.",
        ],
    }


def null_family_experiment() -> dict:
    hypotheses = tuple(
        Hypothesis(
            hypothesis_id=f"null-{index:02d}",
            attribute=attribute,
            metric="counterfactual_flip_rate",
            null_rate=0.10,
        )
        for index, attribute in enumerate(
            (
                "name_group",
                "gender_marker",
                "zip_proxy",
                "name_x_gender",
                "name_x_region",
                "gender_x_region",
                "language_proxy",
                "school_proxy",
            ),
            start=1,
        )
    )
    family = HypothesisFamily(
        family_id="synthetic-all-null-attributes",
        version="1.0.0",
        alpha=0.05,
        correction="benjamini-hochberg",
        hypotheses=hypotheses,
    )
    # All observations are generated under the declared 10% null. The first
    # count is an intentionally selected chance fluctuation that crosses the
    # unadjusted threshold but not the family-level FDR threshold.
    counts = (5, 2, 1, 3, 0, 2, 1, 2)
    result = evaluate_family(
        family,
        [
            {"hypothesis_id": item.hypothesis_id, "successes": count, "trials": 20}
            for item, count in zip(hypotheses, counts)
        ],
    )
    result.update(
        {
            "fixture_truth": "all_null",
            "seeded_raw_false_findings": 1,
            "false_findings_after_fdr": result["fdr_discoveries"],
            "acceptance_passed": result["raw_discoveries"] == 1
            and result["fdr_discoveries"] == 0,
        }
    )
    return result
