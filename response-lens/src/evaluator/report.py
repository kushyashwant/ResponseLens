"""Markdown report generation from actual evaluation data."""

from pathlib import Path

from evaluator.analyze import analyze_data
from evaluator.io_utils import DIMENSIONS


def generate_report(
    prompts_path, responses_path, scores_path, weights, output_path,
    title="Evaluation results",
):
    """Generate a report whose reported values are calculated from the supplied data."""
    results = analyze_data(prompts_path, responses_path, scores_path, weights)
    lines = [
        "# {}".format(title),
        "",
        "> Scores below are computed from the CSV files passed to the report command. "
        "Verify that those files contain real, reviewed data before publication.",
        "",
        "## Overall model averages",
        "",
        "| Model | {} |".format(" | ".join(DIMENSIONS + ["Weighted score"])),
        "|{}|".format("|".join(["---"] * (len(DIMENSIONS) + 2))),
    ]
    for model, row in results["model_averages"].iterrows():
        values = [row[dimension] for dimension in DIMENSIONS] + [row["weighted_score"]]
        formatted = " | ".join("{:.2f}".format(value) for value in values)
        lines.append("| {} | {} |".format(model, formatted))
    lines.extend(["", "## Category averages", ""])
    category = results["category_averages"]["weighted_score"].unstack("model_name")
    lines.append("| Category | {} |".format(" | ".join(category.columns)))
    lines.append("|{}|".format("|".join(["---"] * (len(category.columns) + 1))))
    for name, row in category.iterrows():
        lines.append("| {} | {} |".format(
            name, " | ".join("{:.2f}".format(value) for value in row.values)
        ))
    lines.extend(["", "## Error type counts", ""])
    if results["error_counts"].empty:
        lines.append("No error types were recorded.")
    else:
        lines.extend(["| Error type | Count |", "|---|---:|"])
        for name, count in results["error_counts"].items():
            lines.append("| {} | {} |".format(name, int(count)))
    lines.extend(["", "## Pairwise win rates", ""])
    if not results["win_rates"]:
        lines.append("At least two models with overlapping scored prompts are needed.")
    else:
        for comparison in results["win_rates"]:
            first, second = comparison["models"]
            rates = comparison["win_rates"]
            lines.append(
                "- **{} vs {}**: {} {:.1%}; {} {:.1%}; ties {} of {} paired prompts."
                .format(
                    first, second, first, rates[first], second, rates[second],
                    comparison["ties"], comparison["comparisons"],
                )
            )
    lines.append("")
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines), encoding="utf-8")
    return destination
