"""Utilities for exporting a second scoring pass and measuring agreement."""

import math
from pathlib import Path

from sklearn.metrics import cohen_kappa_score

from evaluator.io_utils import (
    DIMENSIONS,
    SCORE_COLUMNS,
    load_prompts,
    load_responses,
    load_scores,
)


def export_rescore_sample(
    prompts_path, responses_path, scores_path, output_path, fraction=0.2, seed=42
):
    """Export a reproducible random response sample with blank second-pass scores."""
    if not 0 < fraction <= 1:
        raise ValueError("Sample fraction must be greater than 0 and at most 1.")
    prompts = load_prompts(prompts_path)
    responses = load_responses(responses_path, prompts)
    scores = load_scores(scores_path, prompts, responses)
    if scores.empty:
        raise ValueError("Cannot sample for re-scoring: no first-pass scores exist.")
    size = max(1, int(round(len(scores) * fraction)))
    sampled = scores.sample(n=min(size, len(scores)), random_state=seed)
    exported = sampled[["prompt_id", "model_name"]].copy()
    for column in DIMENSIONS + ["notes", "error_type"]:
        exported[column] = ""
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    exported.to_csv(destination, index=False, columns=SCORE_COLUMNS)
    return exported


def calculate_consistency(pass1_path, pass2_path, prompts_path, responses_path):
    """Calculate exact agreement and Cohen's kappa for each score dimension."""
    prompts = load_prompts(prompts_path)
    responses = load_responses(responses_path, prompts)
    first = load_scores(pass1_path, prompts, responses)
    second = load_scores(pass2_path, prompts, responses)
    merged = first.merge(
        second, on=["prompt_id", "model_name"], suffixes=("_pass1", "_pass2"),
        validate="one_to_one",
    )
    if merged.empty:
        raise ValueError("No matching rows exist between the two scoring passes.")
    results = {}
    for dimension in DIMENSIONS:
        left = merged["{}_pass1".format(dimension)]
        right = merged["{}_pass2".format(dimension)]
        observed_values = set(left) | set(right)
        kappa = (
            None if len(observed_values) == 1
            else float(cohen_kappa_score(left, right, labels=[1, 2, 3, 4, 5]))
        )
        results[dimension] = {
            "percent_agreement": float((left == right).mean() * 100),
            "cohen_kappa": None if kappa is None or math.isnan(kappa) else kappa,
            "n": int(len(merged)),
        }
    return results
