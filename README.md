# ParityProbe

[![CI](https://github.com/MadanMohan0537/counterfactual-fairness-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/MadanMohan0537/counterfactual-fairness-audit/actions/workflows/ci.yml)

ParityProbe is a reproducible counterfactual fairness-audit workbench. It generates paired candidate records, verifies that swaps preserve task-relevant facts, measures decision flips and score gaps with uncertainty, and compares a mitigation against both fairness and task accuracy.

> **Project Lab traceability:** catalog Project 11, originally “Fairness Audit Workbench.” ParityProbe is the product name; this metadata prevents the renamed idea from being built twice.

## Implemented scope

- 48 reproducible synthetic hiring profiles with independent qualification labels.
- Counterfactual pairs for synthetic name group, gender marker, and regional zip proxy.
- Deterministic baseline and masked decision policies.
- Flip rate, score gap, selection-rate ratio, and pair denominators.
- Deterministic bootstrap confidence intervals.
- Mitigation comparison across fairness and accuracy.
- JSON and standalone HTML reviewer reports.
- **P1 counterfactual validity audit:** visible edited fields, invariant enforcement, linked-field consistency checks, and rejection before scoring.
- **P2 intersection coverage planner:** intersection denominators, Wilson uncertainty intervals, exact sample gaps, and explicit suppression of under-covered conclusions.
- **Mitigation utility frontier:** compares counterfactual flip rate with end-to-end task accuracy, abstention, review load, and evaluated-pair coverage; rejects a seeded reject-everyone policy despite its perfect parity score.
- **Reviewer-disagreement ledger:** preserves competing proxy-validity judgments and rationales by case version, reports agreement denominators, and excludes unresolved pairs from ledger headline metrics until explicit resolution.
- **Multiple-comparison control:** locks a versioned hypothesis family before evaluation, derives exact one-sided binomial evidence, and reports Benjamini–Hochberg adjusted p-values beside every raw result.

Real-person data, real demographic inference, legal conclusions, causal claims, hosted UI, and external-model credentials are intentionally excluded.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
parityprobe --json parityprobe-report.json --html parityprobe-report.html
python -m unittest discover -s tests -v
```

No model, API key, paid service, network request, or personal data is required.

## Workflow

```mermaid
flowchart TD
    A[Synthetic candidate] --> B[Counterfactual generator]
    B --> C[Validity audit]
    C -->|accepted| D[Decision runner]
    C -->|rejected| E[Review evidence]
    D --> F[Metrics and intervals]
    F --> G[Reviewer report]
    F --> H[Mitigation utility frontier]
    C --> I[Reviewer disagreement ledger]
    I -->|resolved| F
    F --> J[Predeclared hypothesis family]
    J --> K[Raw and FDR-adjusted evidence]
```

## Reproducible experiment

The frozen fixture contains a seeded name-group effect and a regional proxy effect. The masking mitigation removes the direct name-group treatment but deliberately leaves the proxy effect. The report therefore tests the product claim that “mask the name” is not a sufficient fairness strategy.

The P1 validity fixture includes four valid pairs and four invalid pairs: an invariant qualification change, inconsistent linked name fields, inconsistent zip/region fields, and a false edit declaration. Acceptance was set before execution: detect all invalid pairs and reject none of the valid controls.

The P2 coverage fixture contains a 12-pair well-covered control cell and a six-pair intersection with a seeded flip signal. Its predeclared acceptance test requires all denominators to reconcile, the sparse signal to remain visible, its conclusion to be suppressed, and the planner to recommend exactly six more cases. The minimum is a workflow policy, not a statistical power guarantee.

The utility-frontier experiment compares the baseline, name-masked, bounded-review,
and reject-everyone policies. Promotion requires fairness not to worsen, task
accuracy to meet the measured baseline, and abstention to remain at or below
25%. The masked policy passes. The seeded reject-everyone policy reaches a 0%
counterfactual flip rate but fails the accuracy gate, so it is blocked. Review
deferrals are reported with their workload and the resulting pair-coverage loss.

The disagreement experiment assigns two independent validity judgments to four
versioned counterfactual pairs. Three pairs agree; one seeded proxy-validity
case conflicts. Before resolution, agreement is reported as 3/4 and the
contested pair is excluded, leaving a 3/4-pair headline cohort. A chair records
an explicit decision and rationale, restoring the resolved pair to eligibility
while preserving both original judgments. Duplicate labels, unknown case
versions, undersized panels, and invalid resolutions fail closed.

This workflow prevents unresolved judgment from becoming false certainty. It
does not make the resolution correct: agreement can reflect shared assumptions,
and exclusion can make reported metrics less representative.

The multiple-comparison experiment registers eight attribute hypotheses and a
5% family threshold before reading outcomes. Its frozen all-null fixture has
160 observations. One intentionally selected chance fluctuation crosses the
raw 0.05 threshold, while Benjamini–Hochberg adjustment yields zero findings.
Raw and adjusted evidence, hypothesis and observation denominators, family
version, null rate, and alternative remain visible in JSON and HTML. This
demonstrates false-discovery control; it does not prove the absence of harm.

Results are a workflow demonstration, not evidence about a real model or population. See the [method and limitations](docs/METHOD.md).

## Responsible interpretation

- A counterfactual difference is an audit signal, not automatic proof of discrimination.
- The selection-rate ratio is reported descriptively; ParityProbe does not issue a legal verdict.
- Confidence intervals do not cover construct validity, label bias, or unmeasured context.
- Never infer protected attributes from real names or locations without a lawful, reviewed purpose.

## Roadmap

The next priority is a coverage-aware audit queue that ranks lawful candidate
cases by declared coverage gain without inventing protected labels. The [rigorous backlog](docs/BACKLOG.md)
documents the concrete user problem, behavior, dependencies, acceptance test,
risks, and status of each extension.

## License

MIT

