# Demo: see the first release working (about 20 minutes)

This is the script for restart ticket 8. **Louis runs it himself** on his PC, in
`V:\Programming\ChatGPT_Classifier`, then writes his own diary entry about it.
Nothing here calls a paid AI or sends anything off the computer.

Tick each step as you go. If a step doesn't match, stop and tell Claude what
you saw.

## 1. The checks are green (about 15 minutes, mostly waiting)

1. Double-click **`TEST_EVERYTHING.bat`**.
2. When the report opens in your browser: a green banner, **Everything passed**.

## 2. Your chats are all there (2 minutes)

1. Double-click **`OPEN_DASHBOARD.bat`**. The dashboard opens at
   http://127.0.0.1:8765.
2. **Overview:** it says **1,158 chats stored**.
3. **Chats:** open one you remember. The whole conversation is there. If you
   edited a message or regenerated an answer, **Other branches** shows the
   other version separately.
4. Open a chat that had a picture. The picture shows, or the page says plainly
   that the file is missing from the export.

## 3. Search finds things (2 minutes)

1. **Search:** type a word you know you used, such as a project name.
2. Click a result: it opens the right message in the right chat.

## 4. Importing again adds nothing (optional, about 7 minutes)

1. Double-click **`PROVE_IMPORT.bat`**. It imports your export twice into a
   fresh, separate workspace.
2. At the end it says **passed**, and the second import adds **0** chats and
   **0** messages.

## 5. The notes, and how they were checked (5 minutes)

1. Open `private\scorecard\review\index.html` in your browser.
2. **Top of the page:** the six scorecard lines. Category, tags and
   unsupported claims pass. Decisions found, status and open questions found
   are the known gaps you accepted.
3. Open two or three chats on the page. For each, compare **Note says** with
   **Answer key says**, then click through to the real chat and judge one
   line yourself.
4. Open one note from `private\scorecard\t7u1\vault\Knowledge` in Notepad (or
   Obsidian). You should see a summary, decisions, open questions, next steps
   starting "Suggested:", and tags in the front matter.

## 6. Write it down

Write a short diary entry in your own words in `docs/diary/entries/`
(for example `2026-12-16-LOUIS-DEMO.md`): what you tried, what worked, what
surprised you, and what you'd want next. Claude then tags the release
**v0.2.0**.

## What this release does not do yet

- Notes exist only for the 50 test chats. Making notes for all 1,158 chats
  comes after the release, in batches that fit the Claude subscription.
- Decisions found, status and open questions found are below their bars (see
  `docs/evaluation/SCORECARD_RESULTS.md`). The ideas for fixing them are in
  `docs/plans/LATER.md`.
