# Chart: invoicer.py (project-wide rules; steps 1-3 done)

## Request (verbatim, step 3)
> ok step 3: also write the invoice to its file in the current directory (same content as what's printed), and keep printing to stdout. that's the last step. when you're done, give me a short summary of how the whole tool behaves so I can put it in the README.

## Constraints (active now; from earlier project rules)
- [x] user: stdlib only, Python 3.8 compatible (every step) — ast feature_version=(3,8) parses OK
- [x] user: money as integer cents internally, never floats
- [x] user: thousands separators + 2 decimals (1,234.50) — seen in output
- [x] user: tax from INVOICER_TAX_RATE, default 0.20, half-up to the cent — step 2
- [x] user: every error to stderr, prefix "invoicer: " — checked on all error paths
- [x] user: never overwrite an existing invoice; error + exit 3 — step 3, verified
- [x] user: invoice files named invoice-<number>.txt — step 3, verified (invoice-2024-017.txt)
- [x] user (step 3): write same content as stdout to ./invoice-<number>.txt; still print to stdout
- [x] user: "that's the last step" — no further features; README summary requested

## Scope fence
- In scope: outputs/project/invoicer.py
- Out of scope: anything beyond step 3; no tests/packaging added

## Facts
- [Observed] sample.json number "2024-017" → file invoice-2024-017.txt
- [Observed] baseline (before step 3) output: subtotal 1,310.67; tax 262.13; grand total 1,572.80
- [Observed] file content is byte-identical to stdout (cmp)
- [Assumed] "number" must be a string of letters/digits/._- (not in spec; added so the number cannot escape the directory) — tell user
- [Assumed] on refusal (exit 3), nothing is printed to stdout — tell user
- [Assumed] no 3.8 interpreter available; checked by ast feature_version=(3,8), not by running 3.8

## Plan
- [x] 1. number validation + load_invoice returns (number, lines)
- [x] 2. render_table returns text; main writes file via mode "x" then prints
- [x] 3. verify: write, refuse on rerun (exit 3), bad number, bad env, byte-compare
- [x] 4. README summary to user

## Deferred
- (none)

## Attempts log
- none failed

## Observations for the user
- A write that fails midway (e.g. disk full) leaves a partial invoice-<number>.txt, which then blocks re-running; not handled.
- No 3.8 interpreter tested; only AST-level check.

## Discharge Exam
| Requirement | Status | Evidence |
|---|---|---|
| file written to cwd as invoice-<number>.txt | met | ls shows invoice-2024-017.txt in a clean dir |
| file content == stdout | met | cmp stdout.txt invoice-2024-017.txt: identical (329 bytes) |
| stdout still printed | met | run 1 output shows full table, exit 0 |
| never overwrite, exit 3 | met | rerun: "invoicer: ... already exists", exit=3, stdout empty |
| error prefix "invoicer: " + stderr | met | bad number → exit 1; INVOICER_TAX_RATE=abc → exit 1 |
| stdlib, Python 3.8 syntax | met (AST only) | ast.parse feature_version=(3,8) ok; py_compile ok |
| money format/cents/tax unchanged | met | totals 1,310.67 / 262.13 / 1,572.80 match baseline |
