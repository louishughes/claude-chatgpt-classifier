# The first-release scorecard (frozen)

**Frozen on:** 2026-12-13, restart ticket 5. **Approved by:** Louis (owner decision RS-5, "Agree to all", 13 Dec 18:41 UTC), for the bars below. **Changing anything on this page** (a line, a bar, how it is counted, or the sample) is a new owner decision. Agents may not change it to make a result pass.

Every fix in restart ticket 7 is re-scored on the **same 25 chats**, with this rubric, and the results are added to [`SCORECARD_RESULTS.md`](SCORECARD_RESULTS.md).

## The sample: 25 chats

- **15 gold chats**: the seeded sample of the gold 40 that the first four NOTE-011 scorings used.
- **10 pass 1 chats**: the seeded sample the pass 1 scoring used (NOTE-013).

Both already have reference digests written by a separate session that never opened the engine's notes. Those references are **not changed**. The chat IDs live only on Louis's PC (`private/scorecard/sample.json`, git-ignored). The SHA-256 of that file is recorded in the results, so anyone can tell whether the sample moved.

## Who scores

- The notes are rendered by the engine from stored digests, with no new model calls (`ke docs chat`, current `main`).
- A **scorer session** compares each note with its reference, using the transcript as the final authority. A scorer never wrote the notes, the digests or the references, and runs as its own Claude session on Louis's subscription. No paid API.
- The baseline is scored by **two** separate scorer sessions, so we learn how much two scorers disagree. Later re-scores use one scorer unless a line sits within the measured disagreement of its bar.
- Scores are stored privately in `private/scorecard/<run>/`. Only counts come into the repo.

## The lines and their bars

| # | Line | How it is counted (over the 25 notes) | Bar |
|---|---|---|---|
| 1 | Decisions found | Reference decisions the note lists, matched by meaning and cited message. An engine `proposal` counts as a reference `idea` (owner decision RS-6); strict and mapped counts are both reported. Invented = a decision in the note that the transcript doesn't support. | **≥ 80% found**, and **≤ 1 invented per 10 chats** |
| 2 | Open questions | Found = reference open questions the note lists. Real = note open questions the transcript shows are still unanswered at the end. | **≥ 70% found**, and **≥ 50% of listed are real** |
| 3 | Status right | The note's settled/open status matches the reference, judged at the end of the whole chat. | **≥ 80%** |
| 4 | Top-level category right | Over notes that show a category: the top-level category matches the reference or is one the reference calls defensible. Unclassified notes are counted separately. | **≥ 85%** |
| 5 | Unsupported claims | Sentences in generated sections (summary, insights, tensions, next steps) the transcript doesn't support. | **≤ 2 per 10 notes** |
| 6 | Approved tags present | Over notes whose chat has a settled category: the front matter `tags` holds at least one approved vocabulary term. Counted by code, not by a scorer. | **100%** |

A line **meets its bar** only when every part of it does. The release (restart ticket 8) needs all six. **Amended 2026-12-14 by owner decision RS-9:** the release may ship with line 1 (decisions found) below its bar as a stated known gap; the other five still need their bars. **Amended 2026-12-15 by RS-11:** line 3 (status right) may also ship below its bar, at 68%, as a stated known gap. **Amended 2026-12-15 by RS-12:** line 2's "found" part may also ship below its bar as a stated known gap.

## Also reported, no bar

Summary score, key points covered, noise lines, readability, and the number of unclassified notes. These are tracked so a fix that helps one line and quietly hurts another is visible.
