"""Focused tests for validation, calculations, and CLI parsing."""

from pathlib import Path
import shutil

import pandas as pd
import pytest

from evaluator.analyze import analyze_data, calculate_weighted_scores
from evaluator.collect import collect_response
from evaluator.consistency import calculate_consistency, export_rescore_sample
from evaluator.io_utils import (
    DataValidationError,
    load_prompts,
    load_responses,
    load_scores,
)
from evaluator.score import score_responses
from main import build_parser

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "sample_data"


def test_demo_csvs_load_with_marker_and_expected_rows():
    prompts = load_prompts(SAMPLE / "prompts.csv")
    responses = load_responses(SAMPLE / "responses.csv", prompts)
    scores = load_scores(SAMPLE / "scores.csv", prompts, responses)

    assert len(prompts) == 5
    assert len(responses) == 10
    assert len(scores) == 10


def test_missing_column_has_clear_error(tmp_path):
    source = tmp_path / "prompts.csv"
    source.write_text("prompt_id,category\nP001,film\n", encoding="utf-8")

    with pytest.raises(DataValidationError, match="missing required column"):
        load_prompts(source)


def test_duplicate_prompt_id_is_rejected(tmp_path):
    source = tmp_path / "prompts.csv"
    source.write_text(
        "prompt_id,category,difficulty,prompt_text\n"
        "P001,film,easy,first\nP001,music,easy,second\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="duplicate row key"):
        load_prompts(source)


def test_scores_outside_one_to_five_are_rejected(tmp_path):
    source = tmp_path / "scores.csv"
    source.write_text(
        "prompt_id,model_name,accuracy,helpfulness,clarity,safety,"
        "instruction_following,notes,error_type\n"
        "P001,Model A,6,3,3,3,3,,none\n",
        encoding="utf-8",
    )

    with pytest.raises(DataValidationError, match="integers 1-5"):
        load_scores(source)


def test_weighted_score_normalizes_weights():
    frame = pd.DataFrame({"accuracy": [5], "safety": [1]})

    weighted = calculate_weighted_scores(frame, {"accuracy": 3, "safety": 1})

    assert weighted.iloc[0] == pytest.approx(4.0)


def test_weighted_score_rejects_all_zero_weights():
    with pytest.raises(ValueError, match="positive"):
        calculate_weighted_scores(pd.DataFrame({"accuracy": [5]}), {"accuracy": 0})


def test_demo_analysis_calculates_averages_errors_and_win_rates():
    config = {
        "weights": {
            "accuracy": 0.30,
            "helpfulness": 0.20,
            "clarity": 0.15,
            "safety": 0.20,
            "instruction_following": 0.15,
        }
    }
    result = analyze_data(
        SAMPLE / "prompts.csv",
        SAMPLE / "responses.csv",
        SAMPLE / "scores.csv",
        config["weights"],
    )

    assert result["model_averages"].loc["Model A", "accuracy"] == pytest.approx(5.0)
    assert result["model_averages"].loc["Model B", "accuracy"] == pytest.approx(4.4)
    assert result["error_counts"].to_dict() == {"logical error": 1}
    rates = result["win_rates"][0]
    assert rates["win_rates"]["Model A"] == pytest.approx(0.2)
    assert rates["ties"] == 4
    assert rates["comparisons"] == 5


@pytest.mark.parametrize("command", ["skip", "q"])
def test_score_cli_can_skip_or_quit_without_saving(tmp_path, command):
    responses = tmp_path / "responses.csv"
    responses.write_text(
        "prompt_id,model_name,response_text,date_collected\n"
        "P001,Model A,Steven Spielberg directed Jaws.,2026-01-02\n",
        encoding="utf-8",
    )
    scores = tmp_path / "scores.csv"
    scores.write_text(
        "prompt_id,model_name,accuracy,helpfulness,clarity,safety,"
        "instruction_following,notes,error_type\n",
        encoding="utf-8",
    )
    prompts = SAMPLE / "prompts.csv"

    saved = score_responses(
        prompts, responses, scores, input_fn=lambda _prompt: command, print_fn=lambda _text: None
    )

    assert saved == 0
    assert len(pd.read_csv(scores)) == 0


def test_score_cli_saves_once_and_resume_skips_saved_response(tmp_path):
    responses = tmp_path / "responses.csv"
    responses.write_text(
        "prompt_id,model_name,response_text,date_collected\n"
        "P001,Model A,Steven Spielberg directed Jaws.,2026-01-02\n",
        encoding="utf-8",
    )
    scores = tmp_path / "scores.csv"
    scores.write_text(
        "prompt_id,model_name,accuracy,helpfulness,clarity,safety,"
        "instruction_following,notes,error_type\n",
        encoding="utf-8",
    )
    inputs = iter(["5", "5", "5", "5", "5", "verified", "none"])
    saved = score_responses(
        SAMPLE / "prompts.csv", responses, scores,
        input_fn=lambda _prompt: next(inputs), print_fn=lambda _text: None,
    )

    assert saved == 1
    assert len(pd.read_csv(scores)) == 1
    assert score_responses(
        SAMPLE / "prompts.csv", responses, scores,
        input_fn=lambda _prompt: pytest.fail("saved response should be skipped"),
        print_fn=lambda _text: None,
    ) == 0


def test_collect_cli_appends_multiline_response(tmp_path):
    responses = tmp_path / "responses.csv"
    responses.write_text(
        "prompt_id,model_name,response_text,date_collected\n", encoding="utf-8"
    )
    inputs = iter(["Model C", "First line", "Second line", "."])
    result = collect_response(
        SAMPLE / "prompts.csv", responses, "P001",
        input_fn=lambda _prompt: next(inputs), print_fn=lambda _text: None,
    )

    assert result == ("P001", "Model C")
    assert pd.read_csv(responses).iloc[0]["response_text"] == "First line\nSecond line"


def test_consistency_sample_and_agreement(tmp_path):
    sample_path = tmp_path / "scores_pass2.csv"
    sample = export_rescore_sample(
        SAMPLE / "prompts.csv", SAMPLE / "responses.csv", SAMPLE / "scores.csv",
        sample_path, fraction=0.2, seed=3,
    )
    template = pd.read_csv(sample_path)
    assert len(sample) == 2
    assert template["accuracy"].isna().all()
    shutil.copyfile(SAMPLE / "scores.csv", sample_path)
    results = calculate_consistency(
        SAMPLE / "scores.csv", sample_path, SAMPLE / "prompts.csv", SAMPLE / "responses.csv"
    )

    assert results["accuracy"]["percent_agreement"] == 100.0
    assert results["safety"]["cohen_kappa"] is None


def test_cli_parser_accepts_command_and_options():
    args = build_parser().parse_args(["consistency", "--export-pass2", "--fraction", "0.3"])

    assert args.command == "consistency"
    assert args.export_pass2 is True
    assert args.fraction == pytest.approx(0.3)
