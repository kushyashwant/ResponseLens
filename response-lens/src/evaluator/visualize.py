"""Generate charts from evaluation scores."""

from pathlib import Path

import matplotlib.pyplot as plt

from evaluator.analyze import analyze_data
from evaluator.io_utils import DIMENSIONS


def create_charts(prompts_path, responses_path, scores_path, weights, output_dir):
    """Save dimension, category, and error charts and return their file paths."""
    plt.switch_backend("Agg")
    results = analyze_data(prompts_path, responses_path, scores_path, weights)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    outputs = []

    averages = results["model_averages"][DIMENSIONS]
    axis = averages.T.plot(kind="bar", figsize=(10, 6), ylim=(1, 5))
    axis.set_ylabel("Average score (1-5)")
    axis.set_xlabel("Evaluation dimension")
    axis.set_title("Average evaluation scores by model")
    axis.legend(title="Model")
    plt.tight_layout()
    path = destination / "dimension_averages.png"
    plt.savefig(path, dpi=160)
    plt.close()
    outputs.append(path)

    category = results["category_averages"]["weighted_score"].unstack("model_name")
    plt.figure(figsize=(max(9, len(category.columns) * 2), 6))
    axis = plt.gca()
    image = axis.imshow(category.values, aspect="auto", cmap="YlGnBu", vmin=1, vmax=5)
    axis.set_xticks(range(len(category.columns)), labels=category.columns, rotation=25, ha="right")
    axis.set_yticks(range(len(category.index)), labels=category.index)
    axis.set_title("Weighted scores by category and model")
    axis.set_ylabel("Prompt category")
    axis.set_xlabel("Model")
    for row in range(len(category.index)):
        for column in range(len(category.columns)):
            axis.text(column, row, "{:.2f}".format(category.iloc[row, column]),
                      ha="center", va="center")
    plt.colorbar(image, ax=axis, label="Weighted score (1-5)")
    plt.tight_layout()
    path = destination / "category_heatmap.png"
    plt.savefig(path, dpi=160)
    plt.close()
    outputs.append(path)

    error_counts = results["error_counts"]
    plt.figure(figsize=(9, 5))
    if error_counts.empty:
        plt.text(0.5, 0.5, "No error types recorded", ha="center", va="center")
        plt.axis("off")
    else:
        error_counts.sort_values().plot(kind="barh", color="#4472C4")
        plt.xlabel("Count")
        plt.ylabel("Error type")
    plt.title("Recorded error types")
    plt.tight_layout()
    path = destination / "error_types.png"
    plt.savefig(path, dpi=160)
    plt.close()
    outputs.append(path)
    return outputs
