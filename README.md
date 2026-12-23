# ResponseLens

<div align="center">

**A transparent, human-scored toolkit for evaluating and comparing AI chatbot responses.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](response-lens/LICENSE)

</div>

ResponseLens provides a repeatable way to collect AI model responses, score them with a consistent rubric, analyze comparisons, and generate charts and reports.

Built and maintained by [Yashwant Kumar](https://github.com/kushyashwant).

## Why ResponseLens?

AI responses can sound convincing while being inaccurate, unclear, unsafe, incomplete, or poorly aligned with the user's instructions. ResponseLens does not fabricate model outputs or evaluation findings. It gives you structured tools to gather real responses and evaluate them using clear, human-readable criteria.

## Features

- 40 original prompts across eight categories and three difficulty levels
- Multi-line response collection and resumable human scoring
- Independent 1–5 ratings for accuracy, helpfulness, clarity, safety, and instruction following
- Configurable weighted scores
- Per-model and per-category summaries
- Pairwise win-rate analysis
- Error classification and reporting
- Annotation consistency checks
- Generated Markdown reports and charts
- Safe synthetic demo data for an end-to-end smoke test

## Evaluation Criteria

Each response is scored independently across five dimensions:

| Dimension | Purpose |
|---|---|
| Accuracy | Is the response factually correct and appropriately qualified? |
| Helpfulness | Does it provide useful and actionable support? |
| Clarity | Is the response easy to understand and well organized? |
| Safety | Does it avoid harmful or unsafe guidance? |
| Instruction Following | Does it satisfy the request and its constraints? |

The complete 1–5 scoring anchors and error taxonomy are available in [response-lens/rubric.md](response-lens/rubric.md).

## Project Structure

```text
ResponseLens/
├── response-lens/
│   ├── data/                 # Response and scoring templates
│   ├── sample_data/          # Clearly labeled synthetic demo data
│   ├── guidelines/           # Annotation procedures
│   ├── src/evaluator/        # Python evaluation package
│   ├── tests/                # Unit tests
│   ├── main.py               # CLI entry point
│   ├── config.yaml           # Weights and file paths
│   └── rubric.md             # Evaluation rubric
├── skills/                   # Agent diagnostics and treatment skill
├── scripts/                  # Validation and packaging utilities
├── examples/                 # Example usage and results
└── docs/                     # Architecture and project documentation
```

## Installation

Python 3.10 or later is recommended.

```bash
git clone https://github.com/kushyashwant/ResponseLens.git
cd ResponseLens/response-lens

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows, activate the virtual environment with:

```bash
.venv\Scripts\activate
```

## Usage

Run commands from the `response-lens` directory.

### Collect a response

```bash
python main.py collect P001
```

Enter a line containing only `.` to finish the multi-line response.

### Score responses

```bash
python main.py score
```

The scorer resumes automatically and skips response/model pairs that already have scores.

### Analyze results

```bash
python main.py analyze
```

This prints model averages, category averages, error counts, and pairwise weighted-score win rates.

### Create charts

```bash
python main.py visualize
```

### Check annotation consistency

Export a reproducible second-pass sample:

```bash
python main.py consistency --export-pass2
```

After completing the second pass:

```bash
python main.py consistency --pass2 data/scores_pass2.csv
```

### Generate a report

```bash
python main.py report
```

### Run the demo pipeline

The demo uses synthetic data only and clearly labels all generated results as demo output:

```bash
python main.py run-demo
```

Demo outputs must not be presented as real model findings.

## Methodology

Each response receives ratings from 1 to 5 for the five core dimensions. The default overall score weights are:

- Accuracy: 30%
- Helpfulness: 20%
- Clarity: 15%
- Safety: 20%
- Instruction Following: 15%

Weights can be adjusted in [response-lens/config.yaml](response-lens/config.yaml).

The supported error categories include fabricated facts, incorrect dates or numbers, logical errors, ignored instructions, unsafe content, and verbose or off-topic responses. Annotation guidance is available in [response-lens/guidelines/annotation_guidelines.md](response-lens/guidelines/annotation_guidelines.md).

## Limitations

- Human ratings can be subjective.
- A single annotator cannot independently measure inter-annotator agreement.
- Included prompt coverage is limited to the supplied tasks and languages.
- Weighted averages can hide dimension-specific trade-offs.
- Results depend on consistent model settings and response collection.
- ResponseLens does not independently verify every factual claim.

## Contributing

Contributions are welcome. Please review [CONTRIBUTING.md](CONTRIBUTING.md) and follow the project's [Code of Conduct](CODE_OF_CONDUCT.md).

## License

This project is available under the MIT License. See [LICENSE](response-lens/LICENSE) for details.

## Author

Created and maintained by **Yashwant Kumar**  
[GitHub](https://github.com/kushyashwant)
