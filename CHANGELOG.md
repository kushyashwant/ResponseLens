# Changelog

All notable changes to **MyAgentIsSchizophrenic** are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-18

First admission.

### Added
- The skill (`skills/my-agent-is-schizophrenic/`): 7 pillars, an intake exam, a `CHART.md` template, a symptom map, research notes with sources, and a mode for diagnosing another agent's transcript.
- Six eval cases in `claude plugin eval` format, including the multi-turn `long-session-compaction` trial and its `turns.md` protocol.
- Graders that run the agents' code (`scripts/grade_auto.py`, `scripts/grade_long.py`), with tests for the graders.
- Plugin and marketplace manifests (`.claude-plugin/`).
- [`docs/status.md`](docs/status.md): trial ledger, side effects, adverse events and claims ledger.

### Fixed
- **AE-1:** the worked example in `SKILL.md` leaked a "Python 3.8" requirement into unrelated tasks. Replaced with an example from an unrelated domain, and Pillar 6 now forbids requirements nobody stated.
- **AE-2:** a resumed agent could skip its own Chart after a memory wipe. Added "Resuming? Find the Chart first", the fixed `CHART.md` name, and activation of "later step" rules.
- **AE-3:** full treatment on trivial tasks was too slow. Added dosage guidance.
