---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

hey so I need a little python script that reads a CSV of expenses (columns: date, category, amount, note) and prints a monthly summary. couple things: we're stuck on python 3.8 on the server so nothing newer. no pandas or anything, stdlib only please. amounts can be negative for refunds, those should reduce the total, not be skipped. dates are DD/MM/YYYY (european). oh and categories should be case-insensitive, 'Food' and 'food' are the same thing. for each month print the total and the top 3 categories by spend, months sorted oldest first. some rows have blank amounts, skip those but print a warning to stderr with the line number. output goes to stdout only, don't write any files. name it monthly_summary.py and round money to 2 decimals. the csv path should be a command line arg. there's a sample file attached. thanks!

Input files: expenses.csv
