# 2026-12-15 19:00 UTC — Restart ticket 7: open questions, fewer and real

**What I worked on.** Line 2 of the scorecard: does the note list the chat's
real open questions? Found 9 of 17 (bar 70%); "real" 18–23 of 44 (bar 50%,
straddling).

**Diagnosis (Louis's PC, counts only).** Nothing after the model loses an open
question. Of the 8 misses, the model never noticed 4, and 4 answer-key items
look doubtful (e.g. "which name will the user pick" in naming chats). The
noise came from the assistant's own mid-chat questions (13 lines, all
answered right after or rhetorical) and from the same question listed twice.

**Fixes (0 model calls).**
1. List an assistant's question only when it cites the last exchange; quote
   the assistant's closing question instead of a generic line. 44 → 31 lines;
   found 9 → 10.
2. Show a question once when the user's question record and the digest both
   cite it. 31 → 27 lines. Real: 18/27 and 17/27, **passing** for both
   scorers. Found stays at 9–10 of 17.

**Also measured.** Unsupported claims: both scorers agree on 5 claims, which
sits right at the bar (≤ 5 per 25 notes); the 1–2 disputed ones decide pass
or fail. Most are in "Next steps".

**Teach-back (`_still_asked` in rich_note.py).** The note lists a question as
still open only if it could really still be open. My own questions always
count; the assistant's count only if they come at the very end of the chat,
because anything it asked earlier was usually answered straight after. That
one rule took a third of the noise out of the Open questions section.

**Talking points.**
- Halving a list made it more correct, not less: 44 lines to 27, and the
  share that were real went from about half to two thirds.
- I measured where things were lost before changing anything, and found
  the code wasn't losing anything; the misses come from what the model
  noticed in the first place.
