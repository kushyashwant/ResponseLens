"""Build dist/my-agent-is-schizophrenic.skill (a zip of the skill folder, without evals).

Usage: python3 scripts/package_skill.py
"""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "my-agent-is-schizophrenic"
SRC = os.path.join(ROOT, "skills", NAME)
DIST = os.path.join(ROOT, "dist")
os.makedirs(DIST, exist_ok=True)
out = os.path.join(DIST, NAME + ".skill")

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for base, dirs, files in os.walk(SRC):
        rel = os.path.relpath(base, SRC)
        if rel.split(os.sep)[0] in ("evals", "__pycache__"):
            continue
        for f in sorted(files):
            if f == ".DS_Store":
                continue
            full = os.path.join(base, f)
            z.write(full, os.path.join(NAME, os.path.relpath(full, SRC)))
print("Packaged", os.path.relpath(out, ROOT))
