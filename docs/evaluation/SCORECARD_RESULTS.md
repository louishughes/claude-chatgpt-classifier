# Scorecard results (counts only)

Rubric: [`SCORECARD.md`](SCORECARD.md), frozen in restart ticket 5. Every run
scores the **same 25 chats**. The sample file stays private on Louis's PC
(`private/scorecard/sample.json`). Its SHA-256 is:

`f6de96f6b01515e294ae6900def091827c72128c04d7d583d9b46ec2a443c3b5`

If that hash changes, the sample moved and the runs are no longer comparable.

## Runs

| Run | Date (UTC) | Code | Notes rendered | Scorer(s) |
|---|---|---|---|---|
| baseline | 2026-12-13 | `main` at 2241024 | 25 of 25, stored digests, tax-1, no model calls | two separate Claude subagents (A, B), Opus 5.5, on Louis's subscription |
| t6 | 2026-12-13 | ticket 6 branch at be17469 | 25 of 25 (plus the other 25 gold chats for the tag count) | one fresh Claude subagent (A), Opus 5.5 |

No scorer wrote the notes, the digests or the references, and none saw
another scorer's scores. The references are the existing independent ones
(gold-40-tax-1 and pass 1), unchanged. The scorers are the same model family
as the engine's digest step, not a different model: a known limit.

## Results over 25 notes

| # | Line | Bar | baseline A | baseline B | t6 A |
|---|---|---|---|---|---|
| 1 | Decisions found, strict | — | 9/43 | 9/43 | 9/43 |
| 1 | Decisions found, proposal = idea | ≥ 80% | 12/43 (28%) ✗ | 9/43 (21%) ✗ | 13/43 (30%) ✗ |
| 1 | Decisions invented | ≤ 1 per 10 chats | 1 (0.4) ✓ | 1 (0.4) ✓ | 1 (0.4) ✓ |
| 2 | Open questions found | ≥ 70% | 8/17 (47%) ✗ | 8/17 (47%) ✗ | 9/17 (53%) ✗ |
| 2 | Open questions real | ≥ 50% | 20/41 (49%) ✗ | 25/41 (61%) ✓ | 15/41 (37%) ✗ |
| 3 | Status right | ≥ 80% | 10/25 (40%) ✗ | 10/25 (40%) ✗ | 10/25 (40%) ✗ |
| 4 | Top-level category right | ≥ 85% | 24/24 ✓ (1 unclassified) | 24/24 ✓ (1 unclassified) | 24/24 ✓ (1 unclassified) |
| 5 | Unsupported claims | ≤ 2 per 10 notes | 7 (2.8) ✗ | 8 (3.2) ✗ | 4 (1.6) ✓ |
| 6 | Approved tags present (by code) | 100% | 0/24 ✗ | 0/24 ✗ | 24/24 ✓ |

**Lines meeting their bar:** baseline 1 of 6 (category). t6 3 of 6
(category, unsupported claims, tags).

### Also reported (no bar)

| | baseline A | baseline B | t6 A |
|---|---|---|---|
| Summary score | 41/50 | 43/50 | 42/50 |
| Key points covered | 90/120 | 93/120 | 91/120 |
| Noise lines | 33 | 29 | 32 |
| Readability | 43/50 | 42/50 | 41/50 |
| Unclassified notes | 1 | 1 | 1 |
| Reference doubts | 0 | 0 | 0 |

### Gold 40 tag count (by code, ticket 6 finish line)

- Before: 0 of 40 notes had tags (last stored render, gold-40-tax-1-v4).
- After (t6): 37 of 40 have tags. All 37 notes with a settled category carry
  an approved tag. The other 3 are unclassified and have none.

## Reading the results

- **Scorer disagreement.** The two baseline scorers agreed exactly on status
  and category, and differed by up to 3 decisions, 5 "real" open questions
  and 1 unsupported claim. Ticket 6 changes only tags, so its moves on those
  lines are within that disagreement: no line got worse beyond scorer noise.
  Unsupported claims at t6 (4) is below both baseline scorers, but that is
  also likely noise, not a gain.
- **Open questions real** sits within scorer disagreement of its bar (49% vs
  61% at baseline). Per the rubric, re-scores of this line use two scorers.
- **Biggest gaps for ticket 7:** decisions found (≈ 28% vs 80%), status
  (40% vs 80%), open questions found (≈ 50% vs 70%).
- **Process note.** In the baseline run both scorers wrote helper scripts to
  the same temporary folder, and one of B's scripts ran once during A's run.
  A rebuilt its own copy and re-wrote its output; no chat has identical
  scores in A and B. Later scorers each get their own private folder.

## Restart ticket 7 runs (counts only)

All renders used stored answers with 0 model calls unless stated. Two
separate scorer sessions per run unless stated. Code-only counts in brackets.

| Run | Date | Change | Decisions strict / mapped | Open q. found / real | Status right | Unsupported | Tags |
|---|---|---|---|---|---|---|---|
| t7 (copy of workspace) | 14 Dec | knowledge-v3 extractor prompt, 50 chats re-extracted on the subscription (119 requests, 0 failures) | 9/43, 9/43 · 13, 10 | 8/17, 8/17 · 19/36, 17/36 | 10/25, 10/25 | 6, 6 | 24/24 |
| t7b | 14 Dec | promote picks in the note (safe rule) | [notes byte-identical to t7; not scored] | | | | |
| t7c-v2 | 14 Dec | count "make it X" (RS-8) | 8/43, 8/43 · 13, 12 | 8/17, 8/17 · 23/41, 18/41 | 10/25, 10/25 | 3, 5 | 24/24 |
| t7s | 15 Dec | status: remove the wrong late-question rule, add `awaits_user` (RS-10) | 9/43, 9/43 · 14, 14 | 9/17, 8/17 · 19/41, 18/41 | **14/25**, 14/25 | 5, 1 | 24/24 |
| t7s2 | 15 Dec | status: unanswered offers and closing option lists are open | 8/43, 8/43 · 14, 13 | 9/17, 9/17 · 18/44, 23/44 | **17/25 (68%)**, 17/25 | 5, 7 | 24/24 |
| t7s3 | 15 Dec | status: a closing "next step is" is an offer | [notes byte-identical to t7s2; scores stand] | | 17/25 | | |

None of the decisions attempts was merged (owner decision RS-9). The status
rules of t7s3 ship (owner decision RS-11). Category stayed 24/24 and invented
decisions stayed at 1 in every run.

**Overreach check (status rules, all 280 chats with a stored digest):** open
27% → 39%; 96 chats changed status (65 to open, 31 to settled). On the
scorecard, 3 of the 9 chats caught by the new offer/ask endings were settled
in the answer key.

**Noise lines** ranged 29–50 on byte-identical notes, so that measure is
scorer variation and is not compared between runs.

### Open questions runs (15 Dec)

| Run | Change | Open-question lines | Found | Real | Unsupported |
|---|---|---|---|---|---|
| t7q1 | assistant questions only from the last exchange; quote the closing ask | 44 → 31 | 10/17, 10/17 | 15/31, 18/31 | 8, 7 |
| t7q2 | a question listed once when a record and the digest cite the same message | 31 → 27 | 9/17, 10/17 | **18/27, 17/27** | 6, 7 |

The two t7q2 scorers agreed on 5 unsupported claims; 3 more were flagged by only one of them. Owner decision RS-12: "found" ships as a known gap.

### Unsupported claims run (15 Dec) — final ticket 7 run

| Run | Change | Unsupported (A, B) | Agreed / disputed |
|---|---|---|---|
| t7u1 | the digest's next steps are labelled "Suggested:" (they are the model's ideas) | **2, 3** (bar ≤ 5 per 25) | 2 agreed (one chat's summary and card), 1 disputed; 0 in Next steps (was 5) |

**All six lines at the end of restart ticket 7 (t7u1, scorers A/B):**
decisions found 8–9 of 43 (known gap, RS-9; invented 1, within bar) · open
questions found 9–10 of 17 (known gap, RS-12), real 52–70% (pass) · status
right 17 of 25, 68% (known gap, RS-11) · category right 24 of 24 (pass) ·
unsupported claims 2–3 per 25 notes (pass) · approved tags 24 of 24 (pass, by
code). Baseline was 1 of 6 lines passing; now 3 pass outright, line 2's
"real" part passes, and three parts are owner-accepted known gaps.

