# Contributing to MyAgentIsSchizophrenic

Thanks for wanting to help treat the robots. 🩺

## The one rule: no treatment without a trial

Every change to `SKILL.md` that adds or changes behaviour needs an eval case that **fails without the change and passes with it**. Agent instructions are easy to write and hard to verify; we'd rather have one tested rule than ten plausible ones.

1. Add a case under `skills/my-agent-is-schizophrenic/evals/<case-name>/` (`prompt.md`, `case.yaml`, `graders/`, optional `files/`). Copy an existing case for the format.
2. Where you can, make graders run the agent's output (see `scripts/`) instead of judging prose.
3. Run it with and without your change. Put both numbers in the PR.
4. Update [`docs/status.md`](docs/status.md) if a claim changes.

## Writing style for the skill
- Explain *why*, preferably from the clinical source. Avoid ALL-CAPS MUSTs.
- Keep `SKILL.md` under 500 lines; move detail into `references/`.
- Clinical words describe **agent behaviour only**. Never people.
- Examples can leak into outputs (see AE-1), so keep them in domains no eval uses.

## Before you open a PR

```bash
make validate
```

```bash
make test
```

## Humour policy
Funny is welcome in the README, docs and issue titles. Punch at the robots. Never at people with mental illness.
