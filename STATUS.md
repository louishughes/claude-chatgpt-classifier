# Status

**As of 2026-12-13.** What works **on Louis's real chats**, with the number that proves it. Tests on made-up chats are not counted here. The old per-ticket table (197 tickets marked VERIFIED, mostly on synthetic fixtures) is kept unchanged in [`docs/history/STATUS_TICKETS_2026-11-01.md`](docs/history/STATUS_TICKETS_2026-11-01.md).

**Goal of the first release** (owner decision RS-2, [`docs/reviews/OPEN_DECISIONS.md`](docs/reviews/OPEN_DECISIONS.md)): import, browse and search all 1,158 chats, plus good notes for the 40 gold chats. Work goes through the eight restart tickets listed there, one PR each.

## Works on real chats

| Area | Real-chat evidence | Source |
|---|---|---|
| Import (ZIP or folder, branches, images) | 1,158 of 1,158 chats imported, 0 failures, 23,836 messages, 283 branches; source and stored counts agree (13 Dec) | [`IMPORT_REAL.json`](docs/evaluation/IMPORT_REAL.json) |
| Re-import adds nothing | Second import of the same export: 0 new chats, 0 new or changed messages, 0 new images, 0 model calls; only the import ledger grew (13 Dec) | [`IMPORT_REAL.json`](docs/evaluation/IMPORT_REAL.json) |
| Links between chats (forks, quotes, references) | Precision 0.952 against an independent key of 49 links (bar 0.90). Recall 0.408: about half the key's links are missed. | [`EVAL-012_REAL.md`](docs/evaluation/EVAL-012_REAL.md) |
| Vocabulary (tax-1, 64 terms, owner-approved) | Top-level category right in 24 of 24 scorecard notes that show one, 1 unclassified (13 Dec) | [`SCORECARD_RESULTS.md`](docs/evaluation/SCORECARD_RESULTS.md) |
| Approved tags on notes | 37 of 40 gold notes have tags (was 0); all 37 with a settled category carry an approved tag, the 3 without are unclassified (13 Dec) | [`SCORECARD_RESULTS.md`](docs/evaluation/SCORECARD_RESULTS.md) |

## Not proven on real chats yet

| Area | Latest real number | What's missing | Restart ticket |
|---|---|---|---|
| Browse and search | Used to build the gold sets; no scored check | Shown in the release demo | 8 |
| Chat notes (AI digest) | Frozen 25-chat scorecard, 15 Dec: status right 68% (was 40%; bar 80%, known gap RS-11), decisions found about 30% (bar 80%, known gap RS-9), open questions found 53–59% (bar 70%, known gap RS-12) with 63–67% of listed ones real (bar 50%), unsupported claims 0.8–1.2 per 10 notes (bar 2, pass) | Category, tags and unsupported claims pass; three parts are owner-accepted known gaps | 8 (release) |
| Recall CLI, master notes, Ask page, timeline | Synthetic fixtures only | Waits until after the first release | later |

Pass 1 source: [`NOTE-013_LADDER.md`](docs/evaluation/NOTE-013_LADDER.md). About 390 of the 1,158 chats have been through the AI steps; those results live only in the private folder on Louis's PC.

## Removed

Owner decisions RS-3 and RS-4 (restart ticket 4, 13 Dec): the JSON API, accounts and tenants, PostgreSQL, YouTube OAuth captions, watched folders, the classification spike and the v1 chat note. They were built although the plan had parked them, and the dashboard used none of them. Git history keeps them. Ideas found along the way are in [`docs/plans/LATER.md`](docs/plans/LATER.md).

## How this page is kept

A row moves to "Works on real chats" only when a real-chat number is saved in the repo (an evaluation report or a counts-only file), never on synthetic tests alone. Keep this page to one screen; details go in the diary and the GitHub Issue.
