# ChatGPT Classifier (Knowledge Engine)

A local, private tool that imports your whole ChatGPT export, keeps every branch and image, lets you browse and search it, and writes evidence-backed notes about each chat (what was decided, what's still open, which project it belongs to). Every claim in a note cites the message it came from. Nothing leaves your computer unless you turn it on.

**Status (2026-12-17):** version 0.2.0, the first release proven on real chats, is on `main`; the `v0.2.0` tag follows Louis's demo ([`docs/DEMO.md`](docs/DEMO.md), #434). Import and re-import are proven on 1,158 real chats, and links between chats are measured on them (precision 0.95, recall 0.41). AI-written notes are measured on a frozen 25-chat scorecard: three lines pass and three are known gaps the owner accepted. See [`STATUS.md`](STATUS.md) for the numbers, [`CHANGELOG.md`](CHANGELOG.md) for the release notes, and [`docs/HANDOFF.md`](docs/HANDOFF.md) for where the work stands.

## Start the dashboard

**On Windows, no typing:** in the project folder, double-click

| File | What it does |
|---|---|
| `TEST_EVERYTHING.bat` | Sets up Python the first time (a `.venv` folder), runs every check, opens a green/red report |
| `OPEN_DEMO_DASHBOARD.bat` | Imports five made-up chats into `workspace\demo` and opens the dashboard at http://127.0.0.1:8770 |
| `OPEN_DASHBOARD.bat` | Opens the dashboard on your own workspace at http://127.0.0.1:8765 |

Run `TEST_EVERYTHING.bat` once first, because it creates the `.venv` the other two use. The click-through checklist is in [`docs/TESTING.md`](docs/TESTING.md).

**Any system, from a terminal** (Python 3.12 or newer):

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

# Try it on the made-up demo export, in a throwaway workspace
export KE_WORKSPACE_ROOT=workspace/demo          # Windows: set KE_WORKSPACE_ROOT=workspace\demo
ke import tests/fixtures/e2e/export.zip          # importing it again adds nothing
ke ui --port 8770                                # then open http://127.0.0.1:8770
```

The dashboard listens on `127.0.0.1` only. It has pages for imports and their reports, chats with their branches and images, search, related chats, videos and accounts.

## Use it on your own export

1. Copy `ke.example.toml` to `ke.toml` (git-ignored) and point `[[raw_roots]]` at the folder holding your export. The export is only ever read.
2. `ke --config ke.toml import PATH` (a ZIP or a folder), or use the Import page in the dashboard. Every import writes a report: new, unchanged and updated chats, branches, missing images, failures.
3. `ke --config ke.toml ui`, or `OPEN_DASHBOARD.bat`.

Everything the engine makes lives in `workspace/` inside the project folder, which is git-ignored.

## Main commands

| Command | What it does |
|---|---|
| `ke import PATH` | Import an export (ZIP or folder). Re-importing the same export adds nothing. |
| `ke ui` | The local dashboard |
| `ke search WORDS` | Find messages by words, phrase or exact text |
| `recall history find WORDS` | Read-only search that shows date, speaker, chat and message IDs (add `--json` for scripts) |
| `ke classify`, `ke extract`, `ke digest run` | The AI steps. They write request files that a Claude session on Louis's subscription answers; no paid API is called. |
| `ke docs chat`, `ke docs vault` | Write chat notes into an Obsidian vault |
| `ke --help` | Every command |

## Privacy rules

- `raw/` holds the private export. It is read-only and never committed. `private/`, `workspace/`, `ke.toml` and `.env` are never committed either.
- Don't copy private chat text or images into reports, test fixtures, issues or logs. Tests use synthetic fixtures.
- No network or cloud-model call happens unless it is switched on in `ke.toml`.

## Where things are

| Path | What |
|---|---|
| `src/knowledge_engine/` | The engine (import, conversation graph, media, links, AI steps, notes, search, dashboard) |
| `tests/` | Unit and fixture-based tests, all on synthetic data |
| `STATUS.md` | What works on real chats, with the numbers |
| `docs/reviews/OPEN_DECISIONS.md` | Every decision and who made it |
| `docs/diary/entries/` | The build diary, one file per entry (older entries in `docs/diary/BUILD_DIARY.md`) |
| `docs/evaluation/` | Scored real-chat runs |
| `docs/PRD.md`, `docs/ARCHITECTURE.md`, `docs/adr/` | The product spec, design and architecture decisions |
| GitHub Issues | The ticket tracker ([`docs/agents/issue-tracker.md`](docs/agents/issue-tracker.md)) |

The current handoff for a new agent is [`docs/HANDOFF.md`](docs/HANDOFF.md). `CLAUDE_CODE_HANDOFF_PROMPT.md` and `docs/HANDOFF_AFTER_AUDIT.md` are the instructions for the October 2026 spec audit. That audit is finished; they are kept as history.

## Developer setup

Checks, from the project folder:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
python -m knowledge_engine.devtools.ci            # lint, format, types, guard, all tests
python -m knowledge_engine.devtools.ci --nightly  # release gate, variance, end-to-end (fake model)
```

CI (`.github/workflows/ci.yml`) runs exactly these two commands, on Linux and Windows with Python 3.12 and 3.13 and a nightly schedule. It uses no secrets: every API key is removed from the checks' environment, so a check that needs a real model fails rather than passing on a machine that happens to have a key.

Installing a release, upgrading (`ke db upgrade` backs up first) and rolling back are in `docs/runbooks/UPGRADE_AND_ROLLBACK.md`, and what each version changed is in `CHANGELOG.md`. `.github/workflows/release.yml` runs `python -m knowledge_engine.devtools.release_check` nightly. It installs the built wheel on a clean virtual environment, then upgrades and rolls back.

Turn on the commit guard once per clone (it refuses commits that would include `raw/`, `private/`, `workspace/`, `ke.toml` or `.env`, and checks fixtures are marked synthetic):

```bash
git config core.hooksPath .githooks
python -m knowledge_engine.devtools.git_guard   # run it by hand any time
```

Coding and comment rules are in `docs/CODE_STYLE.md`. What works on real chats is in `STATUS.md`; tickets are GitHub Issues.
