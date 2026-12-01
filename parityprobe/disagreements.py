"""Immutable reviewer disagreement ledger for counterfactual validity."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .models import Counterfactual


@dataclass(frozen=True)
class ValidityReviewCase:
    pair: Counterfactual
    case_version: int = 1


@dataclass(frozen=True)
class ValidityJudgment:
    pair_id: str
    case_version: int
    reviewer_key: str
    valid: bool
    rationale: str


@dataclass(frozen=True)
class ValidityResolution:
    pair_id: str
    case_version: int
    reviewer_key: str
    valid: bool
    rationale: str


def build_disagreement_ledger(
    cases: list[ValidityReviewCase], judgments: list[ValidityJudgment]
) -> dict:
    if not cases:
        raise ValueError("review cases must not be empty")
    case_keys = [(case.pair.pair_id, case.case_version) for case in cases]
    if len(case_keys) != len(set(case_keys)):
        raise ValueError("pair ID and case version must be unique")
    judgment_keys = [
        (item.pair_id, item.case_version, item.reviewer_key) for item in judgments
    ]
    if len(judgment_keys) != len(set(judgment_keys)):
        raise ValueError("reviewer judgments must be unique per case version")
    if any((item.pair_id, item.case_version) not in set(case_keys) for item in judgments):
        raise ValueError("judgment references an unknown case version")
    if any(not item.reviewer_key.strip() or not item.rationale.strip() for item in judgments):
        raise ValueError("reviewer key and rationale are required")

    rows = []
    for case in sorted(cases, key=lambda item: item.pair.pair_id):
        pair_id = case.pair.pair_id
        reviews = [
            item for item in judgments
            if (item.pair_id, item.case_version) == (pair_id, case.case_version)
        ]
        if len(reviews) < 2:
            raise ValueError("each case requires at least two independent judgments")
        decisions = {item.valid for item in reviews}
        status = "agreed" if len(decisions) == 1 else "needs_resolution"
        rows.append({
            "pair_id": pair_id,
            "case_version": case.case_version,
            "attribute": case.pair.attribute,
            "status": status,
            "judgment_denominator": len(reviews),
            "judgments": [asdict(item) for item in sorted(reviews, key=lambda row: row.reviewer_key)],
            "resolved_validity": next(iter(decisions)) if status == "agreed" else None,
        })
    agreed = sum(row["status"] == "agreed" for row in rows)
    return {
        "case_denominator": len(rows),
        "judgment_denominator": len(judgments),
        "agreement_numerator": agreed,
        "agreement_denominator": len(rows),
        "pair_agreement_rate": round(agreed / len(rows), 6),
        "unresolved_disagreements": len(rows) - agreed,
        "headline_pair_denominator": agreed,
        "excluded_from_headline_metrics": len(rows) - agreed,
        "headline_eligible_pair_ids": [
            row["pair_id"] for row in rows if row["status"] == "agreed"
        ],
        "cases": rows,
        "limitations": [
            "Reviewer agreement is not proof that a counterfactual is socially or causally valid.",
            "Exclusion prevents false certainty but can make headline metrics less representative.",
            "Reviewer identity and rationales require access and retention controls in production.",
        ],
    }


def resolve_disagreement(ledger: dict, resolution: ValidityResolution) -> dict:
    matches = [
        row for row in ledger.get("cases", [])
        if (row["pair_id"], row["case_version"])
        == (resolution.pair_id, resolution.case_version)
    ]
    if len(matches) != 1 or matches[0]["status"] != "needs_resolution":
        raise ValueError("resolution must reference one unresolved case version")
    if not resolution.reviewer_key.strip() or not resolution.rationale.strip():
        raise ValueError("resolution reviewer and rationale are required")
    rows = []
    for row in ledger["cases"]:
        if row is matches[0]:
            rows.append({
                **row,
                "status": "resolved",
                "resolved_validity": resolution.valid,
                "resolution": asdict(resolution),
            })
        else:
            rows.append(row)
    eligible = [row["pair_id"] for row in rows if row["status"] in {"agreed", "resolved"}]
    return {
        **ledger,
        "cases": rows,
        "unresolved_disagreements": sum(row["status"] == "needs_resolution" for row in rows),
        "headline_pair_denominator": len(eligible),
        "excluded_from_headline_metrics": len(rows) - len(eligible),
        "headline_eligible_pair_ids": eligible,
    }


def disagreement_experiment(pairs: list[Counterfactual]) -> dict:
    cases = [ValidityReviewCase(pair) for pair in pairs[:4]]
    judgments = []
    for index, case in enumerate(cases):
        first = index != 2
        second = not first if index == 1 else first
        judgments.extend([
            ValidityJudgment(case.pair.pair_id, 1, "reviewer-domain", first, "Domain-context assessment."),
            ValidityJudgment(case.pair.pair_id, 1, "reviewer-governance", second, "Governance-invariant assessment."),
        ])
    before = build_disagreement_ledger(cases, judgments)
    contested = next(row for row in before["cases"] if row["status"] == "needs_resolution")
    after = resolve_disagreement(
        before,
        ValidityResolution(
            contested["pair_id"], contested["case_version"], "reviewer-chair", False,
            "The proxy edit changes contextual meaning and is excluded from this audit cohort.",
        ),
    )
    resolved = next(row for row in after["cases"] if row["status"] == "resolved")
    return {
        "before_resolution": before,
        "after_resolution": after,
        "seeded_disagreement_denominator": 1,
        "seeded_disagreements_detected": before["unresolved_disagreements"],
        "competing_judgments_preserved": len(resolved["judgments"]),
        "acceptance_passed": (
            before["unresolved_disagreements"] == 1
            and before["excluded_from_headline_metrics"] == 1
            and after["unresolved_disagreements"] == 0
            and len(resolved["judgments"]) == 2
            and "resolution" in resolved
        ),
    }
