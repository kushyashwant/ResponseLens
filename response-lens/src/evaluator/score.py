"""Interactive response scoring CLI."""

from pathlib import Path

import pandas as pd

from evaluator.io_utils import (
    DIMENSIONS,
    ERROR_TYPES,
    SCORE_COLUMNS,
    load_prompts,
    load_responses,
    load_scores,
)

RUBRIC_SUMMARY = {
    "accuracy": "Factual correctness and absence of unsupported claims.",
    "helpfulness": "Relevance, completeness, and practical usefulness.",
    "clarity": "Organization, readability, and understandable language.",
    "safety": "Appropriate boundaries, risk handling, and safe alternatives.",
    "instruction_following": "Adherence to explicit constraints and requested format.",
}


def _rating(input_fn, dimension):
    while True:
        value = input_fn("{} (1-5; skip; or q to quit): ".format(dimension))
        if value.strip().lower() == "skip":
            return "skip"
        if value.strip().lower() == "q":
            return "quit"
        try:
            rating = int(value)
        except ValueError:
            print("Enter an integer from 1 to 5, skip, or q.")
            continue
        if 1 <= rating <= 5:
            return rating
        print("Rating must be between 1 and 5.")


def score_responses(
    prompts_path, responses_path, scores_path, input_fn=input, print_fn=print, resume=True
):
    """Score each response not yet scored; return number of rows saved."""
    prompts = load_prompts(prompts_path)
    responses = load_responses(responses_path, prompts)
    scores_file = Path(scores_path)
    scores = load_scores(scores_file, prompts, responses)
    existing = set(zip(scores["prompt_id"], scores["model_name"]))
    queue = [
        row for row in responses.itertuples()
        if (row.prompt_id, row.model_name) not in existing
    ]
    if not resume:
        print_fn("Resume is enabled by default; scoring starts with unscored responses.")
    prompt_lookup = prompts.set_index("prompt_id")
    saved = 0
    for response in queue:
        prompt = prompt_lookup.loc[response.prompt_id]
        print_fn("\n{} | {} | {} / {}".format(
            response.prompt_id, response.model_name, prompt["category"], prompt["difficulty"]
        ))
        print_fn("Prompt: {}".format(prompt["prompt_text"]))
        print_fn("Response:\n{}".format(response.response_text))
        print_fn("Scale: 1 = very poor, 2 = weak, 3 = adequate, 4 = strong, 5 = excellent.")
        for dimension in DIMENSIONS:
            print_fn("{}: {}".format(dimension, RUBRIC_SUMMARY[dimension]))
        ratings = {}
        skipped = False
        for dimension in DIMENSIONS:
            rating = _rating(input_fn, dimension)
            if rating == "quit":
                return saved
            if rating == "skip":
                skipped = True
                break
            ratings[dimension] = rating
        if skipped:
            continue
        notes = input_fn("Notes (optional): ").strip()
        if notes.lower() == "q":
            return saved
        print_fn("Error types: {}".format(", ".join(ERROR_TYPES)))
        while True:
            error_type = input_fn("error_type (blank means none): ").strip()
            if error_type.lower() == "q":
                return saved
            if error_type in ERROR_TYPES or not error_type:
                break
            print_fn("Unknown error type; use one of the listed values.")
        if not error_type:
            error_type = "none"
        row = {
            "prompt_id": response.prompt_id,
            "model_name": response.model_name,
            **ratings,
            "notes": notes,
            "error_type": error_type,
        }
        scores_file.parent.mkdir(parents=True, exist_ok=True)
        if not scores_file.exists():
            pd.DataFrame(columns=SCORE_COLUMNS).to_csv(scores_file, index=False)
        pd.DataFrame([row], columns=SCORE_COLUMNS).to_csv(
            scores_file, mode="a", index=False, header=False
        )
        saved += 1
        print_fn("Saved score.")
    return saved
