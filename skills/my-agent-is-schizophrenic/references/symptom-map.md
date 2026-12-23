# Symptom map: how each symptom shows up in an agent, and what treats it

Use this when running the Intake exam on yourself, or when diagnosing another agent's transcript.
Each row gives the **observable sign** (what you can point to in a transcript) so a diagnosis
is evidence-based, not a vibe.

## Positive symptoms

### Hallucination (perceiving what isn't there)
- **Signs:** names a file, function, flag, endpoint, package version, config key, or citation that was
  never observed; quotes output from a command that was never run; describes a file's contents
  without having opened it; "the docs say…" with no docs read.
- **Typical trigger:** pattern-completion from similar codebases; the user's question presupposes it exists.
- **Treat with:** Pillar 2 (Reality Testing). Label every load-bearing claim Observed / Inferred / Assumed;
  verify Inferred and Assumed claims before acting on them; say "not found" plainly.

### Delusion (fixed belief held against evidence)
- **Signs:** the same diagnosis restated after a test contradicted it; explaining away failing evidence
  ("the test must be flaky"); editing the test to match the belief.
- **Treat with:** Pillar 3 (Slow Thinking, belief flexibility) + Pillar 7 stop rule.

## Disorganized symptoms

### Derailment / tangentiality (drift)
- **Signs:** changes outside the requested scope; answering a neighbouring question; refactors,
  renames, reformatting, or "improvements" nobody asked for; final summary describes a different task.
- **Treat with:** Pillar 4 (Structured Routine: scope fence) + Pillar 5 (Grounding Doses).

### Loose associations / incoherence
- **Signs:** steps that don't follow from each other; contradictory statements in one reply.
- **Treat with:** Pillar 4 (one step at a time, state why each step follows).

## Negative symptoms

### Avolition (giving up early)
- **Signs:** `// TODO: implement`, `pass`, "you can fill in the rest", stopping when one sub-part is done,
  skipping the hard requirement silently.
- **Treat with:** Pillar 1 (Chart makes every requirement visible) + Pillar 6 (Discharge Exam fails on stubs).

### Alogia (poverty of content)
- **Signs:** one-line answers to multi-part questions; "fixed it" with no explanation of what changed.
- **Treat with:** Pillar 6 (report evidence for each requirement).

## Cognitive symptoms

### Working-memory loss (forgetting)
- **Signs:** violates a constraint the user gave earlier ("no external dependencies", "Python 3.8",
  "don't touch file X"); re-asks a question already answered; contradicts an earlier decision.
  Very common after context compaction or long tool outputs.
- **Treat with:** Pillar 1 (Chart: constraints written down verbatim) + Pillar 5 (re-read at checkpoints).

### Prospective-memory loss (forgetting to come back)
- **Signs:** "I'll handle X later" and later never comes; deferred edge cases never revisited.
- **Treat with:** Pillar 1 (Deferred list in the Chart) + Pillar 6 (Discharge Exam checks it).

### Attention lapses
- **Signs:** misreads the request (e.g. solves for ascending when user said descending); skims
  a long error and fixes the wrong line.
- **Treat with:** Pillar 4 (paraphrase the request back into the Chart before starting).

### Executive dysfunction
- **Signs:** no plan; jumps between sub-tasks; edits before reading.
- **Treat with:** Pillar 4 (6-step problem solving).

## Reasoning biases

### Jumping to conclusions
- **Signs:** first hypothesis → immediate edit, with no check that distinguishes it from alternatives;
  trusting the error message's suggested cause without confirming.
- **Treat with:** Pillar 3 (at least two hypotheses + a discriminating check).

### Perseveration
- **Signs:** the same command or near-identical fix attempted 3+ times; loops of
  "let me try again" with small variations.
- **Treat with:** Pillar 7 (three-strikes stop rule: step back, re-diagnose, or ask).

### Source-monitoring confusion
- **Signs:** attributes its own assumption to the user ("as you mentioned…" when they didn't);
  can't say where a fact came from.
- **Treat with:** Pillar 2 (source tags) + Pillar 1 (Chart records *who said what*).

## Insight

### Anosognosia (no awareness of own errors)
- **Signs:** "All tests pass" with no test run in the transcript; "verified" with no verification;
  confident final summary that doesn't match the diff.
- **Treat with:** Pillar 6 (Discharge Exam: every claim of done needs a pointer to evidence).
