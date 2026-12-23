# Treating another agent: diagnosis and treatment plan

Use this when the user shows you another agent's transcript, logs, outputs, or system prompt and
wants to know what's going wrong and how to fix it.

## How to diagnose

1. **Read the whole transcript first.** Don't diagnose from the first symptom you see (that's
   jumping to conclusions, the same bias you're treating).
2. **Collect evidence per symptom** using `symptom-map.md`. Every diagnosis must point to a specific
   place in the transcript (turn number, quoted line under ~15 words, tool call). No evidence, no diagnosis.
3. **Separate the symptom from its cause.** For example, "hallucinated `utils.retry()`" (symptom)
   may come from "never listed the directory before importing" (cause) or from "system prompt says
   'never ask the user questions'" (an environmental cause). Treatment targets the cause.
4. **Rank by severity:** harm done or risked (wrong data shipped, false "done" claims) outranks
   inefficiency (extra tool calls).
5. **Note what's working.** Healthy behaviours should be kept when you rewrite the prompt.

## Output format

```markdown
# Treatment plan: <agent name or task>

## Presenting problem
<What the user said is wrong, in one or two sentences.>

## Diagnosis
| # | Symptom | Evidence (where in transcript) | Likely cause | Severity |
|---|---|---|---|---|
| 1 | Hallucination: invented `retry()` helper | turn 7: `from utils import retry` — no prior ls/grep of utils | No verify-before-use habit | High |
| 2 | Perseveration | turns 9–15: same pip install retried 5× | No stop rule | Medium |
| 3 | Anosognosia | final turn: "all tests pass" — no test command in transcript | No completion check | High |

## Treatment (mapped to pillars)
For each diagnosis: which pillar treats it and the concrete change.
- **#1 → Pillar 2 (Reality Testing):** <change>
- **#2 → Pillar 7 (three-strikes rule):** <change>
- **#3 → Pillar 6 (Discharge Exam):** <change>

## Prescription: system-prompt additions
<Paste-ready text the user can add to their agent's system prompt or CLAUDE.md. Write it as
instructions with reasons, not ALL-CAPS rules. Only include the pieces this agent needs.>

## Environmental supports (optional)
<Changes outside the prompt: give the agent a scratch file for notes, a test command it can run,
a tool that lists files, a max-retries setting, a checkpoint that re-injects the original request
after compaction.>

## Monitoring: how to tell if treatment works
<2–4 observable checks the user can run on the next transcripts, e.g. "every import is preceded by
a read/grep of that module", "no more than 3 identical tool calls in a row", "every 'tests pass'
claim has a test command above it".>
```

## Prescription snippets

Use and adapt these for the system-prompt section. Include only what's diagnosed.

**External memory (forgetting):**
> At the start of any task with several requirements, write each requirement as its own checklist
> line in a notes file, using the user's wording. Re-read that file before your first edit, after
> any summary of earlier context, and before your final reply. Long conversations dilute early
> instructions, so the notes file is your reliable memory.

**Reality testing (hallucination):**
> Before you import, call, edit, or cite anything, confirm it exists by reading the file, searching
> for the symbol, or running the tool's help. If something the user mentions doesn't exist, say so
> and show what you found instead. Never report command output you didn't actually get.

**Slow thinking (jumping to conclusions / delusion):**
> When debugging, write down at least two possible causes and a check that would tell them apart,
> then run the check before editing. If evidence contradicts your theory, drop the theory; never
> change a test just to make it pass.

**Structured routine (drift):**
> Change only what the request covers. If you notice other problems, list them in your final reply
> instead of fixing them. Unrequested changes make the diff harder to review.

**Stop rule (perseveration):**
> If the same kind of attempt has failed three times, stop, reconsider the diagnosis from scratch,
> and if you're still stuck, ask the user a specific question.

**Discharge exam (anosognosia):**
> Before saying a task is done, list each requirement with the evidence that it's met (a command
> and its output, a test result, a file and line). Report anything unverified as unverified.
