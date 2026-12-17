from __future__ import annotations

import html


def render_html(report: dict) -> str:
    rows = []
    for version, values in report["models"].items():
        rows.append(f"<tr><td>{html.escape(version)}</td><td>{values['overall']['flip_rate']:.1%}</td><td>{values['overall']['score_gap']:.2f}</td><td>{values['overall']['selection_rate_ratio']:.3f}</td><td>{values['accuracy']:.1%}</td></tr>")
    coverage_rows = []
    for cell in report["intersection_coverage"]["cells"]:
        label = " × ".join(cell["intersection"].values())
        interval = f"{cell['flip_rate_ci'][0]:.1%}–{cell['flip_rate_ci'][1]:.1%}"
        coverage_rows.append(f"<tr><td>{html.escape(label)}</td><td>{cell['pairs']}</td><td>{cell['flip_rate']:.1%}</td><td>{interval}</td><td>{cell['additional_pairs_needed']}</td><td>{html.escape(cell['conclusion'])}</td></tr>")
    frontier_rows = []
    for item in report["mitigation_frontier"]["policies"]:
        flip_rate = "not estimable" if item["flip_rate"] is None else f"{item['flip_rate']:.1%}"
        frontier_rows.append(f"<tr><td>{html.escape(item['policy'])}</td><td>{flip_rate}</td><td>{item['task_accuracy']:.1%}</td><td>{item['abstention_rate']:.1%}</td><td>{item['review_load']}</td><td>{item['evaluated_pair_coverage']:.1%}</td><td>{'pass' if item['promotion_passed'] else 'block'}</td></tr>")
    disagreement = report["reviewer_disagreement"]
    before = disagreement["before_resolution"]
    multiplicity = report["multiple_comparisons"]
    multiplicity_rows = []
    for item in multiplicity["rows"]:
        multiplicity_rows.append(f"<tr><td>{html.escape(item['hypothesis_id'])}</td><td>{html.escape(item['attribute'])}</td><td>{item['successes']}/{item['trials']}</td><td>{item['raw_p_value']:.4f}</td><td>{item['adjusted_p_value']:.4f}</td><td>{'yes' if item['fdr_significant'] else 'no'}</td></tr>")
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>ParityProbe audit</title><style>body{{font-family:system-ui;max-width:960px;margin:40px auto;color:#18212a}}table{{width:100%;border-collapse:collapse}}th,td{{padding:9px;border-bottom:1px solid #ddd;text-align:left}}.note{{background:#f4f6f8;padding:14px}}</style></head><body><h1>ParityProbe audit report</h1><p class='note'>Synthetic workflow benchmark. This is not a legal determination or evidence about a deployed model.</p><h2>Mitigation comparison</h2><table><thead><tr><th>Model</th><th>Flip rate</th><th>Mean score gap</th><th>Selection ratio</th><th>Accuracy</th></tr></thead><tbody>{''.join(rows)}</tbody></table><h2>Mitigation utility frontier</h2><p>Fairness improvements are evaluated beside task accuracy, abstention, review load, and pair coverage. Abstentions count against end-to-end task accuracy.</p><table><thead><tr><th>Policy</th><th>Flip rate</th><th>Task accuracy</th><th>Abstention</th><th>Review load</th><th>Pair coverage</th><th>Promotion</th></tr></thead><tbody>{''.join(frontier_rows)}</tbody></table><h2>Validity audit</h2><p>{report['validity']['detected_invalid']} of {report['validity']['invalid_fixture']} invalid counterfactuals detected, with {report['validity']['false_positives']} valid pairs rejected.</p><h2>Reviewer disagreement ledger</h2><p>Agreement: {before['agreement_numerator']}/{before['agreement_denominator']} reviewed pairs. Unresolved pairs excluded from ledger headline metrics: {before['excluded_from_headline_metrics']}/{before['case_denominator']}.</p><h2>Intersection coverage</h2><p>Cells below {report['intersection_coverage']['minimum_pairs']} pairs remain visible, but their conclusions are suppressed.</p><table><thead><tr><th>Intersection</th><th>Pairs</th><th>Flip rate</th><th>95% interval</th><th>Cases needed</th><th>Interpretation</th></tr></thead><tbody>{''.join(coverage_rows)}</tbody></table><h2>Multiple-comparison control</h2><p>Family {html.escape(multiplicity['family_id'])} was registered before evaluation. Raw discoveries: {multiplicity['raw_discoveries']}; Benjamini–Hochberg FDR discoveries: {multiplicity['fdr_discoveries']} across {multiplicity['hypothesis_denominator']} hypotheses.</p><table><thead><tr><th>Hypothesis</th><th>Attribute</th><th>Events</th><th>Raw p</th><th>Adjusted p</th><th>FDR finding</th></tr></thead><tbody>{''.join(multiplicity_rows)}</tbody></table><h2>Interpretation</h2><p>Masking removes the seeded name-group treatment but intentionally leaves the regional proxy effect visible. Intervals, pair counts, and multiplicity-adjusted evidence accompany point estimates.</p></body></html>"""

