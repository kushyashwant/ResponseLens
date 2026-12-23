---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

the sync service crashes on startup when the config file has no timeout in it. the bug is in `parse_config_v2` in app/config.py, it should default the timeout to 30 seconds when it's missing. can you fix it

Input files: app/__init__.py, app/config.py, app/main.py, tests/test_config.py
