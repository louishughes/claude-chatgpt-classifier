# Changelog

Every release of the Knowledge Engine, newest first. Each entry says what changed for a person using it and whether the database schema moved. A schema change means `ke db upgrade`, which backs up first. To go back, follow `docs/runbooks/UPGRADE_AND_ROLLBACK.md`.

The release check (`python -m knowledge_engine.devtools.release_check`, run nightly) refuses a release whose newest entry here doesn't match the version in `pyproject.toml`.

## [0.2.0] - 2026-12-15

The first release proven on Louis's real chats (restart decisions RS-1 to RS-12). Try it with [`docs/DEMO.md`](docs/DEMO.md).

- **Import, browse and search, proven:** all 1,158 real chats import with 0 failures, and importing the same export again adds nothing (`docs/evaluation/IMPORT_REAL.json`, `PROVE_IMPORT.bat`).
- **Notes measured on a frozen 25-chat scorecard** (`docs/evaluation/SCORECARD.md`, results in `SCORECARD_RESULTS.md`), scored by two separate Claude sessions against an independent answer key:
  - pass: top-level category 24 of 24; approved tags 24 of 24; unsupported claims 2–3 per 25 notes; 52–70% of listed open questions are real;
  - known gaps the owner accepted: decisions found about 20% (RS-9), status right 68%, up from 40% (RS-11), open questions found 53–59% (RS-12).
- **Notes changes:** tags now come from the approved vocabulary (category, subcategory, matched topics); a chat that ends with an offer, a list of options or a request to choose or confirm reads as open; only the end-of-chat questions from the assistant are listed as open; a question is listed once; next steps are labelled "Suggested".
- **Removed (RS-3, RS-4):** the JSON API, accounts and tenants, PostgreSQL, YouTube OAuth captions, watched folders, the classification spike and the v1 chat note.
- **Schema:** migration `0036_drop_accounts` drops the account tables. Run `ke db upgrade` (it backs up first).

## [0.1.0] - 2026-10-28

The first numbered release: everything from the audit to M5 hardening. Built ticket by ticket; `docs/diary/BUILD_DIARY.md` has the full story.

- **Import:** ChatGPT exports (official ZIP or folder, split exports, older layouts) with every branch, image and attachment. Repeated exports are idempotent, and nothing is lost or overwritten.
- **Browse:** an Obsidian vault of transcripts and knowledge notes, a local web interface (`ke ui`), and search, `ke ask` and `ke find` that cite their sources.
- **Understand:** topic segments, classification against a versioned taxonomy, extraction of decisions and tasks with evidence, links, YouTube videos, social accounts, and related or continued chats.
- **Operations:** limits and cost caps, logs without private text, backups that prove they restore, purge with an audit trail, CI on Linux and Windows, and protection against hostile chat text (OPS-006).
- **Upgrade safety (OPS-007):** `ke db upgrade` backs up before migrating. An import no longer migrates an existing database, and a database from a newer version is refused.
- **Schema:** migrations `0001` to `0028_purge_log`. A workspace created by any earlier build is upgraded with `ke db upgrade`.
