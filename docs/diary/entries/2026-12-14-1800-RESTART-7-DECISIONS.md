# 2026-12-14 18:00 UTC — Restart ticket 7: three attempts at "decisions found", none passed

**What I worked on.** The worst scorecard line: notes found about 28% of the
reference decisions (bar 80%). All runs were on Louis's PC against the same
25 chats, with counts only coming back.

**Diagnosis.** No note rule was dropping decisions. 23 of the 43 missed ones
were recorded by the extractor as "requirements" (the user said "make it X",
"use Y"), so they showed under Requirements and preferences. The digest has
no decisions field by design.

**Attempt 1 — new extractor prompt (knowledge-v3), Louis's choice.** 50
chats re-extracted on his subscription (119 requests, 0 failures), on a copy
of the workspace. Only 1 of the 23 picks moved. Decisions found: 9 of 43,
unchanged. Noise lines roughly halved.

**Attempt 2 — promote picks in the note, no AI calls.** Built on 40 unseen
chats first, so we didn't tune to the test. A safe rule matched almost none
of them, and all 50 notes came out byte-identical. A side finding: an
independent labeller called "make it X" a request, while the answer key
called it a decision.

**Louis's call.** "Make it X" counts as a decision (decision card, 14 Dec
16:04 UTC).

**Attempt 3 — count "make it X" in the user's own words.** It promoted 1
extra line in the 25 notes. Decisions found: 8 of 43 strict (scorer noise
versus 9). The rule can only promote records the extractor made, and most
picks never became such a record.

**Outcome.** The three-attempt limit is reached, so I stopped and asked
Louis. Neither the v3 prompt nor the note rule was merged, because neither
moved the line. The work is kept privately on the PC (private/scorecard/t7*,
private/worktrees/t7). The real fix is upstream: the extractor must record
picks, and the engine needs a way to replace old records with a new
prompt's records. That is on the later list.

**Talking points.**
- Measure where things get lost before fixing anything: the obvious suspect
  (the note builder) dropped nothing.
- Keep a separate development set so a rule isn't tuned to the test.
- A hard stop after three attempts turned a possible endless loop into a
  clear owner decision.
- Sometimes the blocker is a definition ("is 'make it blue' a decision?"),
  not code.
