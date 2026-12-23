"""Sanity checks for the skill and plugin manifests. Stdlib only.

Usage: python3 scripts/validate_skill.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "my-agent-is-schizophrenic")
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


text = open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read()
m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
check(m is not None, "SKILL.md has no YAML frontmatter")
if m:
    front = m.group(1)
    name = re.search(r"^name:\s*(.+)$", front, re.M)
    desc = re.search(r"^description:\s*(.+)$", front, re.M)
    check(name and name.group(1).strip() == "my-agent-is-schizophrenic", "frontmatter name must be my-agent-is-schizophrenic")
    check(desc and 50 < len(desc.group(1)) <= 1024, "description missing or not 50-1024 characters")
    check("<" not in (desc.group(1) if desc else ""), "description must not contain angle brackets")

lines = text.count("\n")
check(lines < 500, f"SKILL.md is {lines} lines; keep it under 500")

for ref in sorted(set(re.findall(r"`((?:references|assets)/[^`]+\.md)`", text))):
    check(os.path.exists(os.path.join(SKILL, ref)), f"SKILL.md points to missing file {ref}")

evals = os.path.join(SKILL, "evals")
for case in sorted(os.listdir(evals)):
    d = os.path.join(evals, case)
    if not os.path.isdir(d):
        continue
    for need in ("prompt.md", "case.yaml"):
        check(os.path.exists(os.path.join(d, need)), f"eval {case} is missing {need}")
    graders = os.path.join(d, "graders")
    check(os.path.isdir(graders) and os.listdir(graders), f"eval {case} has no graders")

for manifest in ("plugin.json", "marketplace.json"):
    p = os.path.join(ROOT, ".claude-plugin", manifest)
    try:
        json.load(open(p, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        errors.append(f".claude-plugin/{manifest}: {e}")

if errors:
    print("Diagnosis: unwell")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print(f"Diagnosis: healthy. SKILL.md {lines} lines, {len(os.listdir(evals))} eval cases, manifests parse.")
