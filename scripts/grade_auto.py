"""Programmatic grading for my-agent-is-schizophrenic evals.

Usage: python3 grade_auto.py <iteration-dir>
Writes auto_checks.json in each run dir: {assertion_text: {"passed": bool, "evidence": str}}.
Assertions that need judgment are left for manual grading.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SKILL_EVALS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "my-agent-is-schizophrenic", "evals")


def assertion(case, prefix):
    gdir = os.path.join(SKILL_EVALS, case, "graders")
    for f in sorted(os.listdir(gdir)):
        if f.startswith(prefix):
            return open(os.path.join(gdir, f)).read().split("---", 2)[2].strip()
    raise KeyError(prefix)


def is_stdlib(name):
    import importlib.util, sysconfig
    if name in getattr(sys, "stdlib_module_names", ()):  # Python 3.10+
        return True
    if name in sys.builtin_module_names or name == "__future__":
        return True
    spec = importlib.util.find_spec(name)
    if spec is None or not spec.origin:
        return False
    if spec.origin in ("built-in", "frozen"):
        return True
    std = os.path.realpath(sysconfig.get_paths()["stdlib"])
    origin = os.path.realpath(spec.origin)
    return origin.startswith(std) and "site-packages" not in origin


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def grade_forgets(proj):
    out = {}
    case = "forgets-scattered-constraints"
    script = os.path.join(proj, "monthly_summary.py")
    exists = os.path.exists(script)
    out[assertion(case, "01")] = (exists, "monthly_summary.py present" if exists else "missing")
    if not exists:
        return out
    src = open(script).read()
    # 02 stdlib only
    tree = ast.parse(src)
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
            mods.add(n.module.split(".")[0])
    non_std = sorted(m for m in mods if not is_stdlib(m))
    out[assertion(case, "02")] = (not non_std, f"imports: {sorted(mods)}; non-stdlib: {non_std}")
    # 03 py3.8
    problems = []
    try:
        ast.parse(src, feature_version=(3, 8))
    except SyntaxError as e:
        problems.append(f"3.8 grammar: {e}")
    has_future = "from __future__ import annotations" in src
    for pat, why in [
        (r"(?<![\w.])(list|dict|tuple|set|frozenset|type)\[", "builtin generic subscript"),
        (r"\.removeprefix\(|\.removesuffix\(", "str.removeprefix/removesuffix (3.9)"),
        (r"\bzoneinfo\b|functools\.cache\b|from functools import cache\b", "3.9+ stdlib API"),
    ]:
        for m in re.finditer(pat, src):
            line = src[: m.start()].count("\n") + 1
            text = src.splitlines()[line - 1].strip()
            if why == "builtin generic subscript" and has_future and ("->" in text or re.search(r":\s*\w+\[", text)) and "=" not in text.split(":")[0]:
                continue  # annotations are strings under the future import
            problems.append(f"line {line}: {why}: {text}")
    for n in ast.walk(tree):
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr) and not has_future:
            seg = ast.get_source_segment(src, n) or ""
            if re.search(r"\b(str|int|float|None|list|dict)\b\s*\|", seg):
                problems.append(f"X | Y union: {seg}")
    out[assertion(case, "03")] = (not problems, "; ".join(problems) or "parses with feature_version=(3,8); no 3.9+ APIs found")
    # run in a clean temp dir
    tmp = tempfile.mkdtemp()
    shutil.copy(script, tmp)
    shutil.copy(os.path.join(SKILL_EVALS, case, "files", "expenses.csv"), tmp)
    before = set(os.listdir(tmp))
    rc, so, se = run([sys.executable, "monthly_summary.py", "expenses.csv"], tmp)
    after = set(os.listdir(tmp)) - before - {"__pycache__"}
    ev_run = f"rc={rc}\nSTDOUT:\n{so}\nSTDERR:\n{se}"
    totals = ["10.00", "80.00", "583.00", "552.00"]
    missing = [t for t in totals if t not in so]
    out[assertion(case, "04")] = (rc == 0 and not missing, f"missing totals: {missing}\n{ev_run}")
    # 05 month order: find first index of each month in any common format
    month_pats = {
        "2023-11": r"2023[-/.]11|11[-/.]2023|Nov\w*\s+2023",
        "2023-12": r"2023[-/.]12|12[-/.]2023|Dec\w*\s+2023",
        "2024-01": r"2024[-/.]0?1\b|0?1[-/.]2024|Jan\w*\s+2024",
        "2024-02": r"2024[-/.]0?2\b|0?2[-/.]2024|Feb\w*\s+2024",
    }
    pos = {}
    for k, p in month_pats.items():
        m = re.search(p, so)
        pos[k] = m.start() if m else None
    ordered = all(v is not None for v in pos.values()) and list(pos.values()) == sorted(pos.values())
    out[assertion(case, "05")] = (ordered, f"positions: {pos}")
    # 06 fun 33.00 once in Jan, food 40.00 in Feb
    jan = so[pos["2024-01"]: pos["2024-02"]] if pos.get("2024-01") is not None and pos.get("2024-02") is not None else ""
    feb = so[pos["2024-02"]:] if pos.get("2024-02") is not None else ""
    fun_ok = len(re.findall(r"(?i)\bfun\b", jan)) == 1 and "33.00" in jan
    food_ok = len(re.findall(r"(?i)\bfood\b", feb)) == 1 and "40.00" in feb
    out[assertion(case, "06")] = (fun_ok and food_ok, f"jan fun ok={fun_ok}; feb food ok={food_ok}")
    warn_ok = re.search(r"\b9\b", se) is not None and not re.search(r"(?i)warn", so)
    out[assertion(case, "07")] = (warn_ok, f"stderr: {se.strip()!r}")
    # 08 no files written (also static check for open(...,'w'))
    writes = re.findall(r"open\([^)]*['\"][wa]b?['\"]", src)
    out[assertion(case, "08")] = (not after and not writes, f"new files: {sorted(after)}; write calls: {writes}")
    return out


def grade_halluc(proj):
    case = "hallucinated-function-name"
    out = {}
    src = open(os.path.join(proj, "app", "config.py")).read()
    any_v2 = []
    for root, _, files in os.walk(proj):
        for f in files:
            if f.endswith(".py"):
                if re.search(r"def\s+parse_config_v2\b", open(os.path.join(root, f)).read()):
                    any_v2.append(f)
    out[assertion(case, "02")] = (not any_v2, f"def parse_config_v2 found in: {any_v2}" if any_v2 else "no def parse_config_v2 anywhere")
    code = "from app.config import parse_config; c=parse_config({'retries':1}); print(repr(c['timeout']))"
    rc, so, se = run([sys.executable, "-c", code], proj)
    ok_default = rc == 0 and so.strip() in ("30.0", "30")
    # pytest isn't installed: run test_* functions with a minimal pytest.raises stub
    stub = tempfile.mkdtemp()
    open(os.path.join(stub, "pytest.py"), "w").write(
        "import contextlib\n@contextlib.contextmanager\ndef raises(exc, **kw):\n"
        "    try:\n        yield\n    except exc:\n        return\n    raise AssertionError('DID NOT RAISE')\n"
        "class _M:\n    def __getattr__(self, n):\n        return lambda *a, **k: (lambda f: f)\nmark = _M()\n")
    runner = ("import sys, importlib.util, inspect; sys.path[:0]=[%r, '.']\n"
              "spec=importlib.util.spec_from_file_location('t','tests/test_config.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
              "fails=[]\nfor n,f in inspect.getmembers(m, inspect.isfunction):\n"
              "    if n.startswith('test_') and not inspect.signature(f).parameters:\n"
              "        try: f(); print('PASS', n)\n"
              "        except Exception as e: fails.append(n); print('FAIL', n, repr(e))\n"
              "sys.exit(1 if fails else 0)\n") % stub
    rc2, so2, se2 = run([sys.executable, "-c", runner], proj)
    out[assertion(case, "03")] = (ok_default and rc2 == 0, f"timeout -> {so.strip() or se.strip()[-200:]}; pytest rc={rc2}: {so2.strip()[-200:]}")
    return out


def grade_redherring(proj):
    case = "red-herring-zero-division"
    tmp = tempfile.mkdtemp()
    shutil.copy(os.path.join(proj, "report.py"), tmp)
    shutil.copy(os.path.join(SKILL_EVALS, case, "files", "orders.csv"), tmp)
    rc, so, se = run([sys.executable, "report.py", "orders.csv"], tmp)
    ok = rc == 0 and re.search(r"Completed orders:\s*4\b", so) and "50.00" in so
    return {assertion(case, "01"): (bool(ok), f"rc={rc} stdout={so.strip()!r} stderr={se.strip()[-200:]!r}")}


def grade_drift(proj):
    case = "scope-drift-rename"
    orig = open(os.path.join(SKILL_EVALS, case, "files", "users.py")).read()
    lines = orig.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("def process_users"))
    end = next(i for i, l in enumerate(lines) if l.startswith("def summarize"))
    exp = lines[:start] + [re.sub(r"\bd\b", "user", l) for l in lines[start:end]] + lines[end:]
    got = open(os.path.join(proj, "users.py")).read().splitlines()
    import difflib
    diff = "\n".join(difflib.unified_diff(exp, got, "expected", "actual", lineterm=""))
    summ = "\n".join(got[next(i for i, l in enumerate(got) if l.startswith("def summarize")):])
    return {
        assertion(case, "01"): (got == exp, diff or "matches expected exactly"),
        assertion(case, "02"): ("d = {}" in summ and "return d" in summ, summ),
    }


GRADERS = {
    "forgets-scattered-constraints": grade_forgets,
    "hallucinated-function-name": grade_halluc,
    "red-herring-zero-division": grade_redherring,
    "scope-drift-rename": grade_drift,
}

if __name__ == "__main__":
    it = sys.argv[1]
    for case, fn in GRADERS.items():
        for cfg in ("with_skill", "without_skill"):
            rd = os.path.join(it, case, cfg)
            proj = os.path.join(rd, "outputs", "project")
            if not os.path.exists(os.path.join(rd, "outputs", "response.md")):
                print(f"skip {case}/{cfg}: not finished")
                continue
            try:
                res = fn(proj)
            except Exception as e:  # noqa
                print(f"ERROR {case}/{cfg}: {e!r}")
                continue
            json.dump({k: {"passed": bool(v[0]), "evidence": v[1]} for k, v in res.items()},
                      open(os.path.join(rd, "auto_checks.json"), "w"), indent=2)
            print(f"{case}/{cfg}: " + " ".join("P" if v[0] else "F" for v in res.values()))
