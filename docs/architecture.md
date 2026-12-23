# Architecture

MyAgentIsSchizophrenic is a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills), packaged as a plugin. There is no runtime code: the "engine" is a set of instructions the model loads when the skill triggers.

## Loading model (progressive disclosure)

| Layer | File | When it's in context |
|---|---|---|
| 1. Trigger | `description` in `SKILL.md` frontmatter | Always (about 150 words) |
| 2. Program | `SKILL.md` body | When the skill triggers |
| 3. Reference | `references/*.md`, `assets/chart-template.md` | Only when the program points to them |

## Flow

1. **Intake.** The agent picks a dose from the risk table. If it's resuming earlier work, it finds `CHART.md` before anything else.
2. **Chart.** For anything non-trivial it writes `CHART.md` outside the user's project: the request verbatim, constraints tagged by source, the scope fence, source-tagged facts, hypotheses, the plan, deferred items and an attempts log.
3. **Work.** Pillars 2 to 5 and 7 shape each step: verify before building, two hypotheses before editing, stay in scope, re-read on schedule, stop after three strikes.
4. **Discharge Exam.** Pillar 6: one row per requirement, each with evidence, plus an explicit list of what wasn't verified.

## Two modes

- **Self-treatment** (default): the pillars apply to the agent's own task.
- **Treating another agent**: the agent reads `references/treatment-plan.md`, diagnoses a transcript with turn-level evidence, and writes a paste-ready system-prompt prescription.

## Design decisions

- **Reasons over rules.** Each pillar says *why*, from its clinical source, so the model can generalise instead of pattern-matching ALL-CAPS rules.
- **External memory has a fixed name.** `CHART.md`, one per project, so a session that lost its context can find it. This came from adverse event AE-2 in [`status.md`](status.md).
- **Examples can infect.** The worked example lives in a domain no trial uses, after AE-1.
- **Evals live inside the skill folder** so `claude plugin eval skills/my-agent-is-schizophrenic` works without flags.
