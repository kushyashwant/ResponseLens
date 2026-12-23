"""Analysis calculations for scored chatbot responses."""

from itertools import combinations
from typing import Dict

import pandas as pd

from evaluator.io_utils import DIMENSIONS, load_prompts, load_responses, load_scores


def calculate_weighted_scores(scores: pd.DataFrame, weights: Dict[str, float]) -> pd.Series:
    """Calculate weighted mean scores, normalizing by the supplied weight total."""
    if not weights or any(value < 0 for value in weights.values()):
        raise ValueError("Weights must be a non-empty mapping of non-negative values.")
    if sum(weights.values()) <= 0:
        raise ValueError("At least one score weight must be positive.")
    missing = sorted(set(weights) - set(scores.columns))
    if missing:
        raise ValueError("Score data is missing weighted dimension(s): {}".format(missing))
    total = float(sum(weights.values()))
    return sum(scores[key] * weight for key, weight in weights.items()) / total


def analyze_data(prompts_path, responses_path, scores_path, weights):
    """Return per-model, per-category, error-count, and model win-rate tables."""
    prompts = load_prompts(prompts_path)
    responses = load_responses(responses_path, prompts)
    scores = load_scores(scores_path, prompts, responses)
    if scores.empty:
        raise ValueError("No scores are available to analyze.")
    scores = scores.copy()
    scores["weighted_score"] = calculate_weighted_scores(scores, weights)
    model_averages = scores.groupby("model_name")[DIMENSIONS + ["weighted_score"]].mean()
    categorized = scores.merge(
        prompts[["prompt_id", "category"]], on="prompt_id", how="left", validate="many_to_one"
    )
    category_averages = categorized.groupby(["category", "model_name"])[
        DIMENSIONS + ["weighted_score"]
    ].mean()
    error_counts = (
        scores.loc[~scores["error_type"].isin(["", "none"]), "error_type"]
        .value_counts()
        .rename_axis("error_type")
        .rename("count")
    )

    pivot = scores.pivot(index="prompt_id", columns="model_name", values="weighted_score")
    wins = []
    models = sorted(scores["model_name"].unique())
    for first, second in combinations(models, 2):
        compared = pivot[[first, second]].dropna()
        first_wins = int((compared[first] > compared[second]).sum())
        second_wins = int((compared[second] > compared[first]).sum())
        ties = int((compared[first] == compared[second]).sum())
        denominator = first_wins + second_wins + ties
        wins.append({
            "models": [first, second],
            "win_rates": {
                first: first_wins / denominator if denominator else 0.0,
                second: second_wins / denominator if denominator else 0.0,
            },
            "ties": ties,
            "comparisons": denominator,
        })
    return {
        "model_averages": model_averages,
        "category_averages": category_averages,
        "error_counts": error_counts,
        "win_rates": wins,
        "scored_rows": scores,
    }
