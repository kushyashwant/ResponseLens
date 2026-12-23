# Security Policy

## What's in scope

The skill is Markdown instructions, so most of the risk is in what it tells an agent to do. Please report:
- instructions that could lead an agent to leak data, run something dangerous, or ignore a user's permission settings;
- anything in `scripts/` or `tests/` that is unsafe to run locally.

## Reporting

Please use **GitHub private vulnerability reporting** ("Security" tab → "Report a vulnerability") rather than a public issue. You'll get a reply within 7 days.

## Notes
- The skill asks agents to keep `CHART.md` **outside** the user's project, in a scratch or notes folder. It may contain the user's request verbatim, so treat it like any other working file.
- The graders execute agent-written code in temporary directories. Only run them on output you'd be comfortable running yourself.
