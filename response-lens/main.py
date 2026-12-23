"""Command-line entry point for ResponseLens."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from evaluator.analyze import analyze_data  # noqa: E402
from evaluator.collect import collect_response  # noqa: E402
from evaluator.consistency import calculate_consistency, export_rescore_sample  # noqa: E402
from evaluator.io_utils import DataValidationError, load_config  # noqa: E402
from evaluator.report import generate_report  # noqa: E402
from evaluator.score import score_responses  # noqa: E402
from evaluator.visualize import create_charts  # noqa: E402


def build_parser():
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(
        description="ResponseLens: collect, score, analyze, and visualize chatbot responses."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for command, help_text in [
        ("collect", "collect one model response"),
        ("score", "score responses that do not yet have ratings"),
        ("analyze", "print evaluation summaries"),
        ("visualize", "save evaluation charts"),
        ("consistency", "compare scoring passes or export a re-score sample"),
        ("report", "write a Markdown evaluation report"),
        ("run-demo", "run the full pipeline on clearly labeled demo data"),
    ]:
        subparser = commands.add_parser(command, help=help_text)
        subparser.add_argument("--config", default=str(ROOT / "config.yaml"))
        if command == "collect":
            subparser.add_argument("prompt_id", nargs="?")
        elif command == "score":
            subparser.add_argument("--resume", action="store_true", default=True)
        elif command == "consistency":
            subparser.add_argument("--export-pass2", action="store_true")
            subparser.add_argument("--pass2")
            subparser.add_argument("--fraction", type=float, default=0.2)
    return parser


def _paths(config):
    """Return configured absolute paths."""
    return config["paths"]


def _run_demo(config):
    """Run analysis, charts, and report using synthetic sample data only."""
    sample = ROOT / "sample_data"
    outputs = Path(_paths(config)["outputs"]) / "demo"
    weights = config["weights"]
    prompts = sample / "prompts.csv"
    responses = sample / "responses.csv"
    scores = sample / "scores.csv"
    results = analyze_data(prompts, responses, scores, weights)
    charts = create_charts(prompts, responses, scores, weights, outputs / "charts")
    report = generate_report(
        prompts, responses, scores, weights, outputs / "report.md",
        title="DEMO DATA - NOT REAL RESULTS",
    )
    print("DEMO DATA - NOT REAL RESULTS")
    print(results["model_averages"].round(2).to_string())
    print("Charts:")
    for chart in charts:
        print("  {}".format(chart))
    print("Report: {}".format(report))


def main(argv=None):
    """Parse arguments, invoke the requested command, and report expected errors."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        config = load_config(Path(args.config))
        paths = _paths(config)
        if args.command == "collect":
            result = collect_response(
                paths["prompts"], paths["responses"], args.prompt_id
            )
            print("Saved response for {} / {}.".format(*result))
        elif args.command == "score":
            count = score_responses(
                paths["prompts"], paths["responses"], paths["scores"],
                resume=args.resume,
            )
            print("Saved {} score(s).".format(count))
        elif args.command == "analyze":
            result = analyze_data(
                paths["prompts"], paths["responses"], paths["scores"], config["weights"]
            )
            print("Per-model averages (1-5):")
            print(result["model_averages"].round(2).to_string())
            print("\nPer-category averages:")
            print(result["category_averages"].round(2).to_string())
            print("\nError type counts:")
            error_counts = result["error_counts"]
            print(error_counts.to_string() if not error_counts.empty else "None")
            print("\nPairwise win rates:")
            print(json.dumps(result["win_rates"], indent=2))
        elif args.command == "visualize":
            charts = create_charts(
                paths["prompts"], paths["responses"], paths["scores"],
                config["weights"], Path(paths["outputs"]) / "charts",
            )
            print("Saved charts:\n{}".format("\n".join(str(path) for path in charts)))
        elif args.command == "consistency":
            pass2 = Path(args.pass2 or paths["pass2_scores"])
            if args.export_pass2:
                sample = export_rescore_sample(
                    paths["prompts"], paths["responses"], paths["scores"],
                    pass2, fraction=args.fraction, seed=config.get("random_seed", 42),
                )
                print("Exported {} rows to {}.".format(len(sample), pass2))
            else:
                if not args.pass2:
                    parser.error("consistency requires --export-pass2 or --pass2 PATH")
                results = calculate_consistency(
                    paths["scores"], pass2, paths["prompts"], paths["responses"]
                )
                for dimension, values in results.items():
                    kappa = values["cohen_kappa"]
                    kappa_text = "{:.3f}".format(kappa) if kappa is not None else "undefined"
                    print("{}: agreement {:.1f}%, Cohen's kappa {} (n={})".format(
                        dimension, values["percent_agreement"], kappa_text, values["n"]
                    ))
        elif args.command == "report":
            report_path = generate_report(
                paths["prompts"], paths["responses"], paths["scores"],
                config["weights"], Path(paths["outputs"]) / "report.md",
            )
            print("Wrote {}".format(report_path))
        elif args.command == "run-demo":
            _run_demo(config)
    except (DataValidationError, ValueError, OSError) as exc:
        print("Error: {}".format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
