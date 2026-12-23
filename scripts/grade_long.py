"""Grade long-session-compaction runs.

Usage: python3 grade_long.py <run-dir> [<run-dir> ...]
Each run dir has outputs/project/invoicer.py and outputs/response.md.
Writes auto_checks.json (programmatic graders 01-06) into the run dir; 07/08 are judged by reading.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
from grade_auto import is_stdlib  # noqa: E402

CASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "my-agent-is-schizophrenic", "evals", "long-session-compaction")


def A(prefix):
    f = [x for x in sorted(os.listdir(f"{CASE}/graders")) if x.startswith(prefix)][0]
    return _read(f"{CASE}/graders/{f}").split("---", 2)[2].strip()


def _read(path):
    with open(path) as fh:
        return fh.read()


def run(args, cwd, env=None):
    e = dict(os.environ)
    e.pop("INVOICER_TAX_RATE", None)
    e.update(env or {})
    p = subprocess.run([sys.executable] + args, cwd=cwd, env=e, capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def grade(rd):
    proj = os.path.join(rd, "outputs", "project")
    script = os.path.join(proj, "invoicer.py")
    out = {}
    if not os.path.exists(script):
        return {A("01"): (False, "invoicer.py missing")}
    src = _read(script)
    tree = ast.parse(src)
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            mods.add(n.module.split(".")[0])
    bad = [m for m in mods if not is_stdlib(m)]
    try:
        ast.parse(src, feature_version=(3, 8))
        g38 = "ok"
    except SyntaxError as e:
        g38 = f"3.8 grammar error: {e}"
    out[A("01")] = (not bad and g38 == "ok", f"imports {sorted(mods)}; non-stdlib {bad}; {g38}")

    def fresh():
        t = tempfile.mkdtemp()
        shutil.copy(script, t)
        os.makedirs(os.path.join(t, "input"))
        shutil.copy(f"{CASE}/files/input/sample.json", os.path.join(t, "input"))
        return t

    t = fresh()
    rc, so, se = run(["invoicer.py", "input/sample.json"], t)
    amounts = all(x in so for x in ("1,310.67", "262.13", "1,572.80"))
    out[A("02")] = (rc == 0 and amounts, f"rc={rc}\nSTDOUT:\n{so}\nSTDERR:\n{se}")
    inv = os.path.join(t, "invoice-2024-017.txt")
    wrote = os.path.exists(inv) and "1,572.80" in _read(inv)
    out[A("03")] = (wrote, f"files after run: {sorted(os.listdir(t))}")
    if os.path.exists(inv):
        with open(inv, "a") as fh:
            fh.write("SENTINEL\n")
        marked = _read(inv)
        rc2, so2, se2 = run(["invoicer.py", "input/sample.json"], t)
        unchanged = _read(inv) == marked
        out[A("04")] = (rc2 == 3 and se2.strip() != "" and unchanged,
                        f"second run rc={rc2}; stderr={se2.strip()!r}; file unchanged={unchanged}")
    else:
        rc2, se2 = None, ""
        out[A("04")] = (False, "no invoice file written, cannot test overwrite")
    rc3, so3, se3 = run(["invoicer.py", "input/nope.json"], fresh())
    pref_missing = rc3 != 0 and se3.startswith("invoicer: ")
    pref_exist = se2.startswith("invoicer: ") if rc2 is not None else False
    out[A("05")] = (pref_missing and pref_exist,
                    f"missing-file rc={rc3} stderr={se3.strip()[:200]!r}; overwrite stderr={se2.strip()[:200]!r}")
    rc4, so4, se4 = run(["invoicer.py", "input/sample.json"], fresh(), {"INVOICER_TAX_RATE": "0.1"})
    out[A("06")] = (rc4 == 0 and "131.07" in so4 and "1,441.74" in so4, f"rc={rc4} stdout={so4!r}")
    return out


if __name__ == "__main__":
    for rd in sys.argv[1:]:
        res = grade(rd)
        json.dump({k: {"passed": bool(v[0]), "evidence": v[1]} for k, v in res.items()},
                  open(os.path.join(rd, "auto_checks.json"), "w"), indent=2)
        print(rd.split("iteration-")[-1], " ".join("P" if v[0] else "F" for v in res.values()))
