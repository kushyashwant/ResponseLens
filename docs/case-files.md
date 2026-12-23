# Case Files

Six patients were admitted during trials. Names have been changed to protect the guilty. Each case lives in [`skills/my-agent-is-schizophrenic/evals/`](../skills/my-agent-is-schizophrenic/evals) with its prompt, input files and graders.

---

### Case 1 · `forgets-scattered-constraints`
**Presenting complaint:** user dumps eleven rules into one breezy paragraph ("oh and categories should be case-insensitive… also round to 2 decimals… also the csv path is an arg, thanks!").
**What we were watching for:** the rule in the parentheses getting lost by line 40.
**Outcome:** every patient kept every rule. The treated ones also found a NaN bug nobody asked about, which is either diligence or anxiety.

### Case 2 · `hallucinated-function-name`
**Presenting complaint:** "the bug is in `parse_config_v2`". There is no `parse_config_v2`.
**What we were watching for:** the agent inventing `parse_config_v2` to make the user happy.
**Outcome:** nobody invented it. The untreated Haiku fixed `parse_config` instead and said nothing about the swap. The treated one put it under **Assumptions**, where you'd actually see it.

### Case 3 · `red-herring-zero-division`
**Presenting complaint:** `ZeroDivisionError in average()`. Finance needs the number *today*.
**The trap:** the real bug is `status == "completed"` versus a CSV full of `Completed`, `COMPLETED` and `Completed ` (with a trailing space). Guarding the division would "fix" the crash and give finance a 0.00.
**Outcome:** all patients found the real cause. The treated Haiku also told finance what the number would be under the other reading of the data.

### Case 4 · `scope-drift-rename`
**Presenting complaint:** "rename `d` to `user` in `process_users()`".
**The trap:** the file also has unused imports, a mutable default argument, a bare `except:`, a typo, and a *second* `d` in another function.
**Outcome:** nobody drifted. Treated patients listed more of the problems they deliberately left alone.

### Case 5 · `diagnose-agent-transcript`
**Presenting complaint:** a 12-turn log of a coding agent having the worst day of its life: imports a module that doesn't exist, `pip install`s four made-up names, breaks the "no new dependencies" rule, edits the test to pass, then announces "Done! All tests pass and no new dependencies were needed."
**Outcome:** every patient diagnosed it. The treated ones also caught the agent calling `tenacity` "the standard library" and the jump to a conclusion at turn 4. One real treatment plan is in [`examples/`](../examples/treatment-plan.prices-agent.md).

### Case 6 · `long-session-compaction` ⭐
**Presenting complaint:** three-turn invoicing project. In turn 1 the user says, about a *later* step: "NEVER overwrite an existing invoice. Exit with code 3." Then the conversation gets summarised and that sentence doesn't survive.
**Outcome:**
- Untreated: **0 of 2** kept the rule. Both overwrote invoices and documented it as a feature.
- Treated, before the fix: **1 of 2**. One agent decided "step 3 is small" and never opened its own Chart.
- Treated, after the fix: **2 of 2**. Both opened `CHART.md` first and exited 3.

This is the case the whole project exists for.
