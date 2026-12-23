"""CSV loading, configuration, and validation helpers."""

from pathlib import Path
from typing import Dict, Iterable, Optional, Sequence

import pandas as pd
import yaml

PROMPT_COLUMNS = ["prompt_id", "category", "difficulty", "prompt_text"]
RESPONSE_COLUMNS = ["prompt_id", "model_name", "response_text", "date_collected"]
SCORE_COLUMNS = [
    "prompt_id", "model_name", "accuracy", "helpfulness", "clarity", "safety",
    "instruction_following", "notes", "error_type",
]
DIMENSIONS = ["accuracy", "helpfulness", "clarity", "safety", "instruction_following"]
ERROR_TYPES = [
    "fabricated fact", "wrong date or number", "logical error",
    "ignored instruction", "unsafe content", "verbose or off-topic", "none",
]


class DataValidationError(ValueError):
    """Raised when an evaluation CSV is missing or malformed."""


def load_config(path: Path) -> Dict:
    """Load YAML configuration and resolve configured paths from its directory."""
    config_path = Path(path).resolve()
    try:
        with config_path.open(encoding="utf-8") as file:
            config = yaml.safe_load(file) or {}
    except OSError as exc:
        raise DataValidationError("Could not read config file {}: {}".format(path, exc)) from exc
    config["_root"] = config_path.parent
    for key, value in config.get("paths", {}).items():
        config["paths"][key] = str((config_path.parent / value).resolve())
    return config


def read_csv(path: Path, required_columns: Sequence[str]) -> pd.DataFrame:
    """Read a CSV (optionally preceded by a # demo marker) and validate its schema."""
    csv_path = Path(path)
    if not csv_path.is_file():
        raise DataValidationError("CSV file does not exist: {}".format(csv_path))
    try:
        frame = pd.read_csv(csv_path, comment="#", keep_default_na=False)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise DataValidationError("Could not read CSV {}: {}".format(csv_path, exc)) from exc
    missing = [column for column in required_columns if column not in frame.columns]
    if missing:
        raise DataValidationError(
            "{} is missing required column(s): {}".format(csv_path, ", ".join(missing))
        )
    return frame


def _check_unique(frame: pd.DataFrame, keys: Iterable[str], path: Path) -> None:
    duplicate_mask = frame.duplicated(list(keys), keep=False)
    if duplicate_mask.any():
        rows = frame.loc[duplicate_mask, list(keys)].to_dict("records")
        raise DataValidationError(
            "{} contains duplicate row key(s) {}: {}".format(
                path, ", ".join(keys), rows
            )
        )


def load_prompts(path: Path) -> pd.DataFrame:
    """Load prompts and ensure prompt identifiers are unique."""
    frame = read_csv(path, PROMPT_COLUMNS)
    _check_unique(frame, ["prompt_id"], path)
    return frame


def load_responses(path: Path, prompts: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Load responses, rejecting duplicate response keys and unknown prompts."""
    frame = read_csv(path, RESPONSE_COLUMNS)
    _check_unique(frame, ["prompt_id", "model_name"], path)
    if prompts is not None:
        unknown = sorted(set(frame["prompt_id"]) - set(prompts["prompt_id"]))
        if unknown:
            raise DataValidationError(
                "{} references unknown prompt_id(s): {}".format(path, ", ".join(unknown))
            )
    return frame


def load_scores(
    path: Path,
    prompts: Optional[pd.DataFrame] = None,
    responses: Optional[pd.DataFrame] = None,
) -> pd.DataFrame:
    """Load scores and validate unique keys, rating bounds, and referential integrity."""
    frame = read_csv(path, SCORE_COLUMNS)
    _check_unique(frame, ["prompt_id", "model_name"], path)
    for dimension in DIMENSIONS:
        numeric = pd.to_numeric(frame[dimension], errors="coerce")
        invalid = numeric.isna() | (numeric < 1) | (numeric > 5) | (numeric % 1 != 0)
        if invalid.any():
            rows = (frame.index[invalid] + 2).tolist()
            raise DataValidationError(
                "{} has invalid {} score(s) on CSV row(s) {}. Scores must be integers 1-5."
                .format(path, dimension, rows)
            )
        frame[dimension] = numeric.astype(int)
    if prompts is not None:
        unknown = sorted(set(frame["prompt_id"]) - set(prompts["prompt_id"]))
        if unknown:
            raise DataValidationError(
                "{} references unknown prompt_id(s): {}".format(path, ", ".join(unknown))
            )
    if responses is not None:
        response_keys = set(zip(responses["prompt_id"], responses["model_name"]))
        unknown = [
            (row.prompt_id, row.model_name)
            for row in frame.itertuples()
            if (row.prompt_id, row.model_name) not in response_keys
        ]
        if unknown:
            raise DataValidationError(
                "{} contains scores with no matching response: {}".format(path, unknown)
            )
    invalid_errors = sorted(set(frame["error_type"]) - set(ERROR_TYPES) - {""})
    if invalid_errors:
        raise DataValidationError(
            "{} contains unknown error_type value(s): {}".format(path, invalid_errors)
        )
    return frame
