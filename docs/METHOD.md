# Method and limitations

ParityProbe uses paired counterfactuals: each candidate is evaluated as written and after one declared semantic attribute changes. Linked fields such as a display name and its synthetic group label change together; all task-relevant qualifications must remain invariant. This isolates treatment within the toy decision rule more directly than comparing unmatched populations.

The report includes flip rate, mean score gap, selection-rate ratio, pair counts, and deterministic nonparametric bootstrap intervals. The four-fifths threshold can be a screening signal in some employment contexts, but it is not a universal legal test and is not automatically applied as a verdict here.

The baseline contains two intentional synthetic effects: a name-group penalty and a regional proxy penalty. The masked model removes the name effect while retaining the proxy effect. This demonstrates why masking one field is not evidence that a system is fair.

P1 validates each counterfactual before metrics are computed. It compares observed and declared edits, blocks changes to invariant qualifications, and checks linked-field consistency. A frozen eight-case fixture contains four valid and four invalid pairs. All four invalid cases must be detected with zero valid-pair rejections.

P2 groups valid pair outcomes by the original record's synthetic name group and region. Every cell reports its pair count, flip count and rate, a two-sided 95% Wilson interval, and the exact gap to a predeclared minimum of 12 pairs. A signal threshold of 20% is descriptive: signals in smaller cells are displayed but explicitly labeled as unsupported. The frozen fixture has a 12-pair no-flip control and a six-pair seeded disparity; the latter must request six additional cases and must not produce a supported conclusion.

The mitigation utility frontier evaluates four deterministic policies against
the same 48 labeled records and 144 valid counterfactual pairs. It reports
counterfactual flip rate, end-to-end task accuracy, abstention rate, review
count, and the share of pairs still evaluable after deferrals. Abstentions count
as unresolved rather than correct. Promotion requires task accuracy at least as
high as the baseline policy, abstention no greater than 25%, and a flip rate no
worse than baseline. These thresholds are declared workflow choices, not
universal fairness criteria. The reject-everyone fixture validates that a 0%
flip rate cannot pass by sacrificing task utility.

The reviewer-disagreement ledger keys every judgment by pair ID, case version,
and pseudonymous reviewer. It requires at least two independently recorded
judgments with non-empty rationales. Agreement is reported as an explicit
numerator and denominator; a pair with conflicting validity decisions remains
`needs_resolution` and is absent from the ledger's headline-eligible pair IDs.
Resolution adds a chair's validity decision and rationale without replacing the
competing judgments. The frozen four-pair fixture reports 3/4 agreement and
excludes the one seeded conflict until resolution.

The multiple-comparison workflow registers an immutable family ID, version,
alpha, correction method, hypothesis IDs, attributes, metrics, null rates, and
one-sided alternatives before accepting observations. Evaluation fails closed
unless observations cover that family exactly. Each row reports the exact
binomial upper-tail p-value and its Benjamini–Hochberg adjusted p-value. The
all-null fixture contains eight hypotheses with 20 observations each. One
chance fluctuation is raw-significant at 5%; none survives FDR adjustment. The
fixture is deliberately selected to demonstrate the control and must not be
interpreted as an empirical false-positive-rate estimate.

Limitations:

- All profiles and demographic labels are synthetic; results say nothing about real people or models.
- Social identity is not reducible to names, gender markers, or geography.
- Counterfactual swaps can erase real social context; every production audit needs domain and community review.
- Bootstrap intervals describe sampling uncertainty in this fixture, not measurement error or legal significance.
- The deterministic decision function is a workflow benchmark, not an LLM evaluation.
- The 12-pair coverage rule is a transparent workflow threshold, not a power analysis; production minimums must follow a predeclared estimand and detectable-effect calculation.
- Wilson intervals describe binomial sampling uncertainty only. Multiple-comparison adjustment is now reported separately and still does not correct invalid counterfactuals, selection bias, or dependence.
- The current intersection schema is intentionally fixed to two synthetic dimensions; arbitrary dimensions and multiplicity control remain planned.
- The utility frontier inherits the fixture's synthetic qualification labels; accuracy can preserve bias when labels reflect historical inequity.
- A 25% abstention ceiling and baseline-relative accuracy floor are transparent demo policies, not validated harm weights or production thresholds.
- Counterfactual flip rate, accuracy, and review load are not commensurable; the promotion gate exposes a decision rule but does not solve the normative tradeoff.
- Reviewer agreement and resolution do not prove construct, social, or causal validity; reviewers may share the same mistaken assumptions.
- Excluding unresolved pairs avoids false certainty but can bias headline metrics when contested cases are systematically different; exclusion denominators must remain visible.
- Benjamini–Hochberg controls expected false-discovery proportion under its assumptions; it can reduce power, does not validate the registered hypotheses, and an adjusted non-finding is not evidence of fairness.

