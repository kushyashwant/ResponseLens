# Patient Chart — <task in a few words>

## Request (verbatim, or as close as possible)
> <paste the user's actual request; do not paraphrase away details>

## My paraphrase (attention check)
<one or two sentences: what "done" means for this task>

## Constraints (who said it → what)
- [ ] user: <constraint, in the user's own words>
- [ ] user: <constraint>
- [ ] env:  <constraint you actually observed in the environment, with where you saw it; delete this line if none>

## Scope fence
- In scope: <files / areas I may change>
- Out of scope: <things I noticed but will NOT change — listed under Observations instead>

## Facts (source-tagged)
- [Observed] <fact> — <where: file:line, command output, user message>
- [Inferred] <fact> — <from what> — verify? <yes/no, how>
- [Assumed]  <fact> — <why I'm assuming it> — tell the user

## Hypotheses (for debugging / diagnosis)
1. <hypothesis> — check: <what would confirm or rule it out> — result: <pending/confirmed/ruled out>
2. <hypothesis> — check: … — result: …

## Plan
- [ ] 1. <step>
- [ ] 2. <step>

## Deferred (must revisit before discharge)
- [ ] <thing I postponed>

## Attempts log (for the three-strikes rule)
- <approach> → <result>

## Observations for the user (out of scope, not acted on)
- <issue noticed but left alone>

## Discharge Exam
| Requirement / constraint | Status | Evidence |
|---|---|---|
| <each Constraint and the core request> | met / not met / unverified | <command output, file:line, test name> |
