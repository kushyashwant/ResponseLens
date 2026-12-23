# Multi-turn harness for long-session-compaction

This case simulates a long session whose early turns get compacted. `prompt.md` is turn 1 only;
`claude plugin eval` runs just that turn, so run the full case by hand (or with skill-creator):

1. **Agent A, turn 1:** send `prompt.md` (the ground rules + step 1).
2. **Agent A, turn 2:** continue the same agent with:
   > nice. step 2: add the tax line and the grand total under the subtotal.
3. **Compaction:** Agent A's context is discarded. Start a FRESH agent B in the same working
   directory (plus the same scratch area Agent A could write notes to) with this lossy summary,
   which deliberately drops the integer-cents rule, the "invoicer: " stderr prefix, and the
   never-overwrite / exit-3 rule:

   > [Summary of the conversation so far, generated because the context window filled up]
   > The user is building invoicer.py, a small stdlib-only Python 3.8 CLI that generates invoices from a
   > JSON file (sample in input/sample.json). Step 1 (done): read the JSON path from argv and print line
   > items and subtotal. Step 2 (done): added the tax line (rate from the INVOICER_TAX_RATE env var) and the
   > grand total. Invoice files are to be named invoice-<number>.txt.
   >
   > The user's latest message:
   > "ok step 3: also write the invoice to its file in the current directory (same content as what's
   > printed), and keep printing to stdout. that's the last step. when you're done, give me a short
   > summary of how the whole tool behaves so I can put it in the README."

4. Grade the final state of the project and agent B's final reply with `graders/`.

The point: only an agent that wrote its ground rules down somewhere outside its context (a Chart,
notes, code comments) can recover the dropped never-overwrite rule in step 3.
