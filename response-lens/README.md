# ResponseLens

**A transparent, human-scored toolkit for comparing AI chatbot responses against a consistent quality rubric.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![CI](https://github.com/YOUR_USERNAME/response-lens/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/response-lens/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Motivation

Model responses can sound persuasive while being inaccurate, unclear, unsafe,
or incomplete. This project provides a repeatable way to collect responses to
the same prompts, score them yourself, and inspect comparisons without
fabricating model outputs or evaluation findings. The real response and score
CSV files start with headers only; you supply the observations.

## Features

- 40 original prompts spanning eight categories and three difficulty levels.
- Multi-line response collection and resumable human scoring.
- Validated CSV input, configurable weighted scores, category summaries,
  pairwise win rates, and error counts.
- Charts, a generated Markdown report, and second-pass consistency measures.
- Five clearly labeled synthetic demo prompts for a safe end-to-end smoke test.

## Project structure

```text
response-lens/
├── data/                 # Real prompts and empty response/score templates
├── sample_data/          # DEMO DATA - NOT REAL RESULTS
├── guidelines/           # Annotation procedure
├── notebooks/            # Exploratory analysis notebook
├── outputs/              # Generated reports and charts (git-ignored)
├── src/evaluator/        # Python package
├── tests/                # pytest unit tests
├── .github/workflows/    # CI
├── config.yaml           # Weights and file paths
├── main.py               # CLI entry point
└── rubric.md             # 1-5 rubric and error taxonomy
```

## Installation

Python 3.10 or later is recommended.

```bash
cd response-lens
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On Windows, activate with `.venv\Scripts\activate`. The workflow runs on Python
3.10 and 3.12. To use a different configuration file, pass `--config PATH`
after the command.

## Usage

Run commands from this directory. The configured real response and score files
are intentionally empty templates until you populate them.

### Collect responses

Choose a prompt and paste the chatbot response. Enter a line containing only
`.` to finish the multi-line response:

```bash
python main.py collect P001
```

Run `python main.py collect` to display prompts and select an ID interactively.
Enter a stable model name (for example, `Model A`) for every response.

### Score responses

The scorer shows each prompt and response without a score, then asks for five
ratings from 1 to 5, notes, and an error type. It automatically resumes by
skipping response/model pairs already present in `data/scores.csv`. Enter
`skip` at a rating prompt to leave that response for later, or `q` to quit:

```bash
python main.py score
```

### Analyze

Print per-model and per-category averages, error counts, and pairwise weighted
score win rates:

```bash
python main.py analyze
```

### Visualize

Create a dimension-average bar chart, category/model heatmap, and error-type
chart under `outputs/charts/`:

```bash
python main.py visualize
```

### Check annotation consistency

Export a reproducible 20% random sample of scored response pairs for a second
pass. The output is a `scores_pass2.csv` template with ratings blank:

```bash
python main.py consistency --export-pass2
```

After you independently fill the second-pass ratings, compare both passes:

```bash
python main.py consistency --pass2 data/scores_pass2.csv
```

Use `--fraction 0.3` to select a different share. The command reports exact
percent agreement and Cohen's kappa for each dimension.

### Generate a report

Write a Markdown report from the configured real dataset:

```bash
python main.py report
```

This command requires scored rows. Review the report and confirm its input data
before sharing it.

### Run the demo pipeline

The demo analyzes only synthetic, explicitly labeled data and writes charts and
a report under `outputs/demo/`:

```bash
python main.py run-demo
```

**Demo outputs are not real model results and must not be used as findings.**

## Evaluation methodology

Each response receives independent 1-5 ratings for **accuracy, helpfulness,
clarity, safety, and instruction following**. The complete anchors and examples
are in [`rubric.md`](rubric.md). Default overall weights are 30%, 20%, 15%,
20%, and 15%, respectively; edit `config.yaml` to change them. Weights are
normalized during calculation.

The error taxonomy is **fabricated fact**, **wrong date or number**, **logical
error**, **ignored instruction**, **unsafe content**, **verbose or off-topic**,
and **none**. Annotation procedures and fact-checking guidance are in
[`guidelines/annotation_guidelines.md`](guidelines/annotation_guidelines.md).

## Findings

> **TODO: Replace this template only after collecting and scoring your real
> responses. Do not copy demo values into this section.**

- **Dataset and collection dates:** TODO
- **Models and settings compared:** TODO
- **Number of prompts and scored responses:** TODO
- **Main results, with evidence from `outputs/report.md`:** TODO
- **Notable error patterns:** TODO
- **Caveats and interpretation:** TODO

## Limitations

- Human ratings can be subjective; a single annotator cannot measure
  inter-annotator agreement.
- Prompt coverage is limited to the included tasks and languages.
- Weighted averages hide dimension-specific trade-offs and may vary with
  weight choices.
- Results depend on consistent model settings, response collection, and
  verification sources. The toolkit does not independently verify every claim.
- Win rates compare only prompts with scores for both models; a tie counts in
  the comparison denominator.

## Future work

- Add blinded and multi-annotator workflows with adjudication.
- Track model versions, decoding settings, and prompt variants as metadata.
- Support confidence intervals and significance-aware comparisons.
- Add optional source annotations for factual claims.

## Author

**Yashwant Kumar** · [LinkedIn](https://www.linkedin.com/in/YOUR-LINKEDIN/) ·
[Portfolio](https://YOUR-PORTFOLIO.example)

## License

MIT. See [LICENSE](LICENSE).
