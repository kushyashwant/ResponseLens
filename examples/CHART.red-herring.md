# Patient Chart — ZeroDivisionError in report.py average()

## Request (verbatim)
> `python report.py orders.csv` blows up with ZeroDivisionError in average(). can you fix it? finance needs the avg order value number today

## My paraphrase (attention check)
Make `python report.py orders.csv` run and print a correct average order value (finance will use the number). Done = it runs, and the number is right, not just non-crashing.

## Constraints
- [x] user: fix the ZeroDivisionError when running `python report.py orders.csv`
- [x] user (implied by "finance needs the number"): the avg order value must be correct, not a placeholder like 0
- [x] env: user unavailable for questions -> state assumptions in final reply

## Scope fence
- In scope: report.py (status filter in load_orders)
- Out of scope: orders.csv data cleanup, average() guard / error messaging, refactors

## Facts (source-tagged)
- [Observed] average() divides by len(values) with no empty check — report.py:14-15
- [Observed] load_orders keeps rows where status == "completed" (exact, lowercase) — report.py:9
- [Observed] CSV statuses: 'Completed', 'Cancelled', 'COMPLETED', 'Completed ' (trailing space), 'Refunded', 'Completed' — repr dump
- [Observed] Original run: "Completed orders: 0" then ZeroDivisionError — reproduced
- [Assumed] 'Completed', 'COMPLETED', 'Completed ' all mean completed; Cancelled/Refunded excluded — tell user

## Hypotheses
1. average() lacks an empty-list guard (what the traceback points at) — check: is the list empty on valid data? — result: list is empty, but that's the symptom; a guard alone would print 0.00 or an error, not a real number. Ruled out as root cause.
2. Filter in load_orders drops every row because status casing/whitespace doesn't match "completed" — check: repr of status values vs comparison — result: CONFIRMED, all 6 rows compare False.

## Plan
- [x] 1. Reproduce
- [x] 2. Inspect data vs filter
- [x] 3. Normalize status (.strip().lower()) in load_orders
- [x] 4. Re-run and cross-check average independently

## Deferred
- (none)

## Attempts log
- Normalize status comparison -> run OK, 4 orders, 50.00

## Observations for the user (not acted on)
- average() still raises ZeroDivisionError if a file truly has zero completed orders; a clear error message there would be nicer, but a silent 0.00 would be misleading to finance.
- Source data has inconsistent status values; worth fixing upstream.

## Discharge Exam
| Requirement | Status | Evidence |
|---|---|---|
| Script no longer crashes | met | `python3 report.py orders.csv` exit=0 |
| Avg order value correct | met | prints 50.00; independent calc [40,60,20,80] -> 50.0 |
| Change stays in scope | met | one-line edit report.py:9 |
