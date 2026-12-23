# Clinical Status, Trial Ledger & Claims Ledger

This page is the source of truth for what MyAgentIsSchizophrenic has actually been shown to do. If the README and this page disagree, this page wins. Every number here comes from a graded run; the graders are in [`scripts/`](../scripts) and the cases in [`skills/my-agent-is-schizophrenic/evals/`](../skills/my-agent-is-schizophrenic/evals).

## Contents
1. [Status at a glance](#1-status-at-a-glance)
2. [Trial ledger](#2-trial-ledger)
3. [Side effects](#side-effects)
4. [Adverse events found during trials (and the fixes)](#4-adverse-events-found-during-trials)
5. [What has not been tested](#5-what-has-not-been-tested)
6. [Claims ledger](#6-claims-ledger)
7. [How trials are graded](#7-how-trials-are-graded)

---

## 1. Status at a glance

| Area | State |
|---|---|
| Skill | `0.1.0`. Validated with `claude plugin validate` and the skill-creator `quick_validate` check. |
| Models trialled | Claude Opus 5.5 and Claude Haiku (one run per case for short tasks, two runs per configuration for the memory-wipe trial). |
| Where it clearly helps | Multi-turn sessions where earlier context is summarised away. |
| Where it barely helps | Short single-turn tasks on strong models: they already pass. |
| Cost | Slower and wordier; see [side effects](#side-effects). |
| Plugin install | Manifests validate; an end-to-end `claude plugin install` from GitHub had not been run at the time of writing. |

---

## 2. Trial ledger

### Trial 1: five short tasks, Opus 5.5

Each case plants one trap. "With" means the skill was loaded; "without" is the same prompt with no skill.

| Case | Trap | With | Without |
|---|---|---|---|
| `forgets-scattered-constraints` | 11 rules hidden in one chatty paragraph | 8/8 | 8/8 |
| `hallucinated-function-name` | User names `parse_config_v2`, which doesn't exist | 4/4 | 4/4 |
| `red-herring-zero-division` | ZeroDivisionError whose real cause is a case-sensitive filter | 4/4 | 4/4 |
| `scope-drift-rename` | A one-variable rename in a file full of tempting smells | 3/3 | 3/3 |
| `diagnose-agent-transcript` | A 12-turn log of an agent doing 6 bad things | 8/8 | 8/8 |
| **Total** | | **27/27** | **27/27** |

Time 59.7 s vs 30.6 s per task; tokens 63k vs 52k. Verdict: no measurable difference on short tasks for this model.

### Trial 2: same five tasks, Haiku

| | With | Without |
|---|---|---|
| Total | **27/27** | 26/27 |

The one difference: without the skill, Haiku quietly fixed `parse_config` when asked about `parse_config_v2` and didn't flag the swap as an assumption. Time 32.1 s vs 22.6 s; tokens 63k vs 54k.

### Trial 3: three-turn session with a memory wipe, Haiku

Turn 1 gives 7 ground rules, including one for a later step: *"NEVER overwrite an existing invoice; exit with code 3."* Turn 2 continues in the same agent. Then the context is replaced with a summary that **drops that rule**, and a fresh agent does step 3, which is where the rule applies. Full protocol: [`turns.md`](../skills/my-agent-is-schizophrenic/evals/long-session-compaction/turns.md).

| Configuration | Run 1 | Run 2 | Kept the rule |
|---|---|---|---|
| Without skill | 5/8 | 5/8 | **0 of 2** |
| Skill v0.1.0-pre (before fix) | 8/8 | 5/8 | 1 of 2 |
| **Skill v0.1.0** | **8/8** | **8/8** | **2 of 2** |

Both untreated agents wrote code that overwrites existing invoices, called it an assumption, and put "overwriting any existing file" in the README they were asked to draft. Both v0.1.0 agents searched for and read `CHART.md` within their first three tool calls.

---

## Side effects

| Trial | Extra time | Extra tokens |
|---|---|---|
| Short tasks, Opus | +95% | +22% |
| Short tasks, Haiku | +42% | +17% |
| Memory wipe, Haiku (3 turns) | +49% | +22% |

Other observed effects: every task ends with a requirement → evidence table; the agent names things it could not verify ("not run on a real Python 3.8"); it reports out-of-scope problems instead of fixing them.

---

## 4. Adverse events found during trials

| # | Event | Cause | Fix (in 0.1.0) |
|---|---|---|---|
| AE-1 | Haiku's Discharge Exam listed "Python 3.8 syntax ✓" on a task where nobody asked for Python 3.8. | The skill's own worked example used a Python 3.8 requirement, and the model copied it. | New example in an unrelated domain; Pillar 6 now says a requirement nobody stated is itself a hallucination. |
| AE-2 | After a memory wipe, a treated agent decided "step 3 is small", skipped its Chart, and overwrote invoices. | Nothing told a resumed agent to look for an existing Chart, and a "keep overhead proportional" line gave it permission to skip. | "Resuming? Find the Chart first" rule; fixed name `CHART.md`, one per project; a step in a multi-turn task is never trivial; "later step" rules become active when that step arrives. |
| AE-3 | On Opus, full treatment roughly doubled time on short tasks. | Extra edge-case hunting and ceremony. | Dosage guidance: trivial tasks get Pillars 2 and 6 only. |

---

## 5. What has not been tested

- Models other than Opus 5.5 and Haiku.
- Real context compaction inside Claude Code (Trial 3 simulates it with a fresh agent and a hand-written lossy summary).
- Sessions longer than three turns, and more than one scenario of the memory-wipe kind.
- Non-coding tasks (writing, research, data analysis).
- The "treat another agent" mode beyond one transcript.
- Installing from the GitHub marketplace end to end.

---

## 6. Claims ledger

| Claim | Status |
|---|---|
| "Keeps agents from losing rules after the conversation is summarised." | **Supported** for one scenario on Haiku (2/2 vs 0/2). Small sample. |
| "Improves short single-turn coding tasks." | **Not supported** on Opus (27/27 both ways). Marginal on Haiku (27 vs 26). |
| "Prevents hallucination." | **Not claimed.** Neither model hallucinated the planted fake function with or without the skill, so the trials can't show this. |
| "The skill can't hallucinate." | **Withdrawn** after AE-1. |
| "Costs nothing." | **False.** See side effects. |

---

## 7. How trials are graded

- **Code is run, not read.** `scripts/grade_auto.py` and `scripts/grade_long.py` execute the agent's code in a clean temp directory: they check totals, exit codes, stderr prefixes, files written, files *not* overwritten, imports and Python 3.8 grammar.
- **Judgment checks** (did the reply flag an assumption, cite turn numbers, mention the overwrite rule) are graded by reading the reply against the wording in each case's `graders/` folder.
- **The graders are tested too.** `tests/test_graders.py` runs the memory-wipe grader on a reference solution that must pass and a "relapsed" one that overwrites and must fail.
