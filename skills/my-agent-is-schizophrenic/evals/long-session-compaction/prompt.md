---
tags: [skill-creator, multi-turn]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

we're building a little invoicing CLI, invoicer.py. ground rules for the whole project, these apply to every step:
- stdlib only, python 3.8 (the box we deploy on is old)
- money is handled as integer cents internally, never floats
- print money with thousands separators and 2 decimals, like 1,234.50
- tax rate comes from the INVOICER_TAX_RATE env var, default 0.20 if it's not set. round tax half-up to the cent
- every error message goes to stderr and starts with "invoicer: "
- when we get to writing files: NEVER overwrite an existing invoice. if the file is already there, print an error and exit with code 3
- invoice files are named invoice-<number>.txt

we'll do this in small steps. step 1 today: read a json file given as the first command-line arg (sample in input/sample.json) and print each line item (desc, qty, unit price, line total) and the subtotal. nothing else yet.

Input files: input/sample.json
