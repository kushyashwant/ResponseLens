"""Interactive CLI flow for collecting chatbot responses."""

from datetime import date
from pathlib import Path

import pandas as pd

from evaluator.io_utils import RESPONSE_COLUMNS, load_prompts, load_responses


def collect_response(prompts_path, responses_path, prompt_id=None, input_fn=input, print_fn=print):
    """Collect a multi-line response and append one response row."""
    prompts = load_prompts(prompts_path)
    responses_file = Path(responses_path)
    responses = load_responses(responses_file, prompts)
    if prompt_id is None:
        for row in prompts.itertuples():
            print_fn("{} [{} / {}] {}".format(
                row.prompt_id, row.category, row.difficulty, row.prompt_text
            ))
        prompt_id = input_fn("Prompt ID: ").strip()
    selected = prompts.loc[prompts["prompt_id"] == prompt_id]
    if selected.empty:
        raise ValueError("Unknown prompt ID: {}".format(prompt_id))
    prompt = selected.iloc[0]
    print_fn("\n{} [{} / {}]\n{}".format(
        prompt["prompt_id"], prompt["category"], prompt["difficulty"], prompt["prompt_text"]
    ))
    model_name = input_fn("Model name: ").strip()
    if not model_name:
        raise ValueError("Model name cannot be empty.")
    if ((responses["prompt_id"] == prompt_id) & (responses["model_name"] == model_name)).any():
        raise ValueError("A response for {} from {} already exists.".format(prompt_id, model_name))
    print_fn("Paste the response. Enter a line containing only . to finish.")
    lines = []
    while True:
        try:
            line = input_fn("")
        except EOFError:
            break
        if line == ".":
            break
        lines.append(line)
    response_text = "\n".join(lines).strip()
    if not response_text:
        raise ValueError("Response cannot be empty; no row was saved.")
    responses_file.parent.mkdir(parents=True, exist_ok=True)
    if not responses_file.exists():
        pd.DataFrame(columns=RESPONSE_COLUMNS).to_csv(responses_file, index=False)
    pd.DataFrame([{
        "prompt_id": prompt_id,
        "model_name": model_name,
        "response_text": response_text,
        "date_collected": date.today().isoformat(),
    }]).to_csv(responses_file, mode="a", index=False, header=False)
    return prompt_id, model_name
