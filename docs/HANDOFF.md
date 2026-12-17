# Handoff: where the work stands (2026-12-17)

Read this first if you are a new agent on this repository. It replaces nothing: the rules are in `CLAUDE.md` and `AGENTS.md`, the real-chat numbers in `STATUS.md`, and every decision in `docs/reviews/OPEN_DECISIONS.md`. This page says what state those leave you in and what to do next. Update it at the end of any thread that changes the answer.

## 1. In one paragraph

The Knowledge Engine (`src/knowledge_engine/`) imports Louis's whole ChatGPT export, keeps every branch and image, lets him browse and search it, and writes evidence-backed notes. After the build stalled in November, Louis restarted it on 13 December with seven decisions (RS-1..RS-7, later RS-8..RS-12) and eight restart tickets. All eight are merged. Version **0.2.0** is on `main` (commit `fb4d1a5`, CI green on Linux and Windows, Python 3.12 and 3.13). The only open step is **#434**: Louis runs the demo himself, writes a diary entry, and then an agent tags `v0.2.0`.

## 2. What is proven, and what isn't

| Area | Real-chat result | Where |
|---|---|---|
| Import | 1,158 of 1,158 chats, 0 failures, 23,836 messages, 283 branches | `docs/evaluation/IMPORT_REAL.json` |
| Re-import | Second import of the same export adds 0 chats, 0 messages, 0 images, 0 model calls | same file, `PROVE_IMPORT.bat` |
| Links between chats | Precision 0.952, recall 0.408 against an independent key of 49 links | `docs/evaluation/EVAL-012_REAL.md` |
| Notes, frozen 25-chat scorecard (run t7u1) | Pass: category 24/24, approved tags 24/24, unsupported claims 2–3 per 25, real open questions 52–70%. Known gaps the owner accepted: decisions found ~20% (RS-9), status right 68% (RS-11), open questions found 9–10 of 17 (RS-12) | `docs/evaluation/SCORECARD_RESULTS.md` |
| Browse and search | Not scored; Louis checks it in the demo | `docs/DEMO.md`, #434 |
| Recall CLI, master notes, Ask page, timeline | Synthetic tests only | after the release |

## 3. Waiting on Louis

1. **Run the demo and write a diary entry** (#434). Then the agent tags `v0.2.0` on the demoed commit, publishes a GitHub release from the `[0.2.0]` entry of `CHANGELOG.md`, and moves "Browse and search" in `STATUS.md` to "Works on real chats".
2. **Pick the post-release order.** Nothing after the release starts until he does. The options:
   - **A. Scale notes now (RS-2 as written).** Run #285: notes for all 1,158 chats in batches sized to the subscription. Notes carry the three known gaps.
   - **B. Fix the two note bugs, then scale (recommended).** #438 (accepted proposals still show "open") and #439 (a complaint shown as "Ruled out") are small and affect every note. Fixing them before #285 avoids regenerating 1,158 notes later. Then #441 (a counts-only keyword check).
   - **C. Close the known gaps first.** #435, #436, #437 before #285. Highest quality, slowest: three fix attempts already failed on decisions found.
3. **Licence** (#443, OD-16) and **keep or cut the restart ticket 4 leftovers** (#442). Neither blocks anything.

## 4. Open tickets (GitHub Issues)

| Issue | What | Label |
|---|---|---|
| #434 OPS-012 | Tag `v0.2.0` after Louis's demo; closes restart ticket 8 | ready-for-human |
| #285 NOTE-013 | Notes for all 1,158 chats in batches (RS-2's post-release step) | ready-for-agent, after #434 and the order choice |
| #435 EXT-011 | Decisions found 20% → 80% (known gap RS-9) | needs-triage |
| #436 NOTE-041 | Status right 68% → 80% (known gap RS-11) | needs-triage |
| #437 NOTE-042 | Open questions found → 70% (known gap RS-12) | needs-triage |
| #438 EXT-012 | Accepted proposals still show as open | needs-triage, bug |
| #439 EXT-013 | "X is missing" shows as "Ruled out" | needs-triage, bug |
| #440 NOTE-043 | Related chats in the rich note cite their evidence | needs-triage |
| #441 NOTE-044 | Check RS-7's keyword noise is gone | needs-triage |
| #442 DOC-009 | Keep or cut the restart ticket 4 leftovers | needs-triage |
| #443 OPS-013 | Choose a licence (OD-16) | ready-for-human |
| #408 ING-016 | `ke remove-doc` (pre-restart feature, paused by RS-1) | ready-for-agent, paused |

When Louis picks an order, relabel the chosen tickets `ready-for-agent` and the rest stay `needs-triage`.

## 5. How the work runs

- **Two places.** Docs-only and synthetic-test work can run in a cloud session on a `claude/...` branch. Anything that touches real chats runs on Louis's PC ("Singularity", folder `V:\Programming\ChatGPT_Classifier`) through a Remote Control session. Private outputs stay in its git-ignored `private/` and `workspace/` folders; never create folders next to the project folder.
- **What lives only on the PC.** The real workspace (all 1,158 chats), the scorecard renders and scorer reports (`private/scorecard/t7*`, review page `private/scorecard/review/index.html`), the worktrees used for scoring (`private/worktrees/t7*`), and AI step results for about 390 chats. None of it is in git, on purpose.
- **AI steps cost nothing extra.** `ke classify`, `ke extract` and `ke digest run` write request files that a Claude session on Louis's subscription answers (ADR-0009, `FileBatchProvider`). No paid API is called; keep it that way until Louis says otherwise.
- **Scoring a note change.** Render the same 25 scorecard chats with 0 model calls, then give them to two fresh scorer sessions that use the frozen rubric (`docs/evaluation/SCORECARD.md`) and don't see the change being made. Report both scorers, agreed vs disputed. Never change the scorecard, the rubric or the answer key.
- **Checks.** `python -m knowledge_engine.devtools.ci` (and `--nightly`) is exactly what CI runs. On Windows, `TEST_EVERYTHING.bat`.

## 6. Rules you will trip over

- One ticket per PR. Each PR adds one diary entry in `docs/diary/entries/` (`BUILD_DIARY.md` is frozen), with a **Teach-back** line when it changes code.
- At most 3 fix attempts per ticket, then stop, write up what was tried, and ask Louis with a decision card.
- Never change existing tests, acceptance criteria, the gold set or the scorecard without Louis's explicit OK.
- Louis does no labelling. Answer keys come from a separate Claude session that doesn't see the output it scores.
- Never put `raw/` content in a commit, issue, report or log. Counts only.
- Write comments a Python beginner can learn from: why, not what.

## 7. Known doc mismatches

- `CLAUDE.md` ("Domain docs") and `docs/agents/domain.md` point to a root `CONTEXT.md` that doesn't exist yet. Create it only when a ticket needs the glossary.
- The project rule says the diary is `docs/diary/BUILD_DIARY.md`; since DOC-001 (#343) that file is frozen and new entries go in `docs/diary/entries/`, one file each.
- `docs/TICKETS.csv` and `docs/ROADMAP_AND_TICKETS.md` are frozen; GitHub Issues are the tracker.

## 8. Next exact task

If #434 is still open: nothing to build. Ask Louis whether he has run the demo; if he has and his diary entry is merged, tag `v0.2.0` (`git tag -a v0.2.0 fb4d1a5 -m "0.2.0: first release proven on real chats"`, push the tag, create the GitHub release) and update `STATUS.md` and this page.

If #434 is closed: start the first ticket in the order Louis picked (section 3). If he hasn't picked, ask him once with a decision card, recommending option B.
