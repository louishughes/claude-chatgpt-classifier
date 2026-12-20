# AGENTS.md — Knowledge Engine Agent Operating Contract

**Applies to all coding agents** (Claude Code, Codex and sub-agents) operating anywhere in this repository. Read root `CLAUDE.md`, `README.md` and `STATUS.md` for the current stage. This document is an instruction contract; what actually works on real chats is in `STATUS.md`.

> **Looking something up in the owner's chat history?** Try `recall` first (`recall --help`; add `--json` for one JSON object). It is read-only, cites every chat and message ID, and returns the same hits as `ke search`, so prefer it over re-reading chats or guessing (RCL-001, #413).

## Mission

Build a local-first, provenance-preserving knowledge engine that imports source conversations and assets, understands relationships without inventing facts, maintains consistent global classification and temporal decisions, produces traceable Obsidian notes and supports trustworthy search/RAG and future incremental multi-source ingestion.

## Current stage — first release done, waiting for the tag (2026-12-17)

The code exists (the engine in `src/knowledge_engine/`, about 64,000 lines). The October spec audit is finished. The owner's restart decisions RS-1..RS-12 in `docs/reviews/OPEN_DECISIONS.md` govern the work. Restart tickets 1–8 are merged: version 0.2.0 is on `main` with CI green. **The only open restart step is #434**: Louis runs `docs/DEMO.md` and writes his own diary entry, then an agent tags `v0.2.0`. `docs/HANDOFF.md` is the current handoff.

- **No new features** until #434 is closed. After that the order is RS-13: the known gaps #435, #436, #437, then notes for all chats (#285). New ideas go on `docs/plans/LATER.md` or a `needs-triage` issue, not into code.
- **One build thread at a time, one ticket per PR.**
- **A ticket is done only when its finish line is shown on real chats on the owner's PC**, with counts saved to the repo. Synthetic tests are necessary but do not close a ticket.
- **The 25-chat scorecard is frozen** (`docs/evaluation/SCORECARD.md`). Re-score the same chats after every note fix, with two scorer sessions independent of the output they score. Three lines ship as owner-accepted known gaps (RS-9, RS-11, RS-12); their fixes are #435–#437.
- **Real-chat work runs on Louis's PC** (`V:\Programming\ChatGPT_Classifier`, private outputs under its git-ignored `private/` and `workspace/`), never in the cloud container, and never creates folders next to it.

### Reading order for a new session

1. `docs/HANDOFF.md`, root `CLAUDE.md`, this file, `README.md` and `STATUS.md`.
2. `docs/reviews/OPEN_DECISIONS.md`, at least "Restart decisions".
3. The GitHub Issue for your ticket, then the specs it touches (`docs/PRD.md`, `docs/DATA_MODEL_AND_CONTRACTS.md`, `docs/ARCHITECTURE.md`, `docs/adr/`).
4. The latest entries in `docs/diary/entries/`.
5. Never read or print `raw/` content in logs or reports; it is private and read-only.

Treat research prose as context, not as a substitute for contracts. The latest explicit product-owner requirements govern proposed spec changes; nontrivial conflicts must be visible in the audit.

## Engineering invariants

| Area | Mandatory rule |
|---|---|
| `raw/` | Read-only; no renaming, cleanup, in-place conversion or commit of private inputs |
| Snapshot | Preserve original bytes, source path (internally), hash, import batch and parser version |
| Identity | Separate import snapshot, logical conversation, message node, image asset, asset occurrence and derived knowledge identities |
| Conversation graph | Preserve DAG/tree and active path vs alternative branches; never splice competing replies |
| Similar conversations | Record typed, evidence-backed links; candidate `forked_from` is not an asserted fact |
| Image | Resolve original bytes and source message/link, deduplicate storage by hash but not reference occurrences; explicit missing state |
| Reexport | Native IDs + hashes + transactional idempotent upsert; full reexport cannot duplicate unchanged logical entities |
| Missing from export | **Unknown**, not deleted |
| YouTube | Detect video reference; transcript job status + provenance; no invented/circumvented transcripts |
| Social account | Maintain source-backed platform/account registry with aliases and ambiguous-identity review |
| External access | Cloud models/network requests disabled unless configured, consented and legally permitted |
| Classification | Governed, versioned taxonomy; classifier does not mint accepted terms |
| Evidence | Preserve who said it, where, when if known and which source revision supports it |
| Decision | Assistant suggestion != user agreement; later timestamp alone != supersession |
| Retrieval | Answer with resolvable source evidence; abstain on insufficient support |
| Export | Generated notes never replace originals or overwrite unmanaged hand edits |
| Failure | A bounded explicit status is preferable to retry/rewrite loops |

**Owner guardrails (2026-10-27, apply to every agent and ticket):**
1. Agents must not change existing tests, acceptance criteria or the gold set (the reference data an independent Claude session produced; the owner does no labelling) without the owner's explicit approval. Adding new tests is fine; weakening, deleting, skipping or re-baselining existing ones is not.
2. Each ticket gets at most **3 fix attempts** for a genuine failure. After the third, mark it `BLOCKED` with the failing command and output, stop, and ask the owner.
3. Vocabulary is frozen during a run: the taxonomy/category version is fixed at the start of a classification run and nothing may add, rename or promote terms until the run ends. Changes go through review and a versioned re-run.
4. A PR carries at most **two tickets**, and one by default. An exception needs the owner's OK in the thread first. Why: the owner is the reviewer and is learning Python; a PR he can't read in one sitting gets approved unread, which is how the earlier attempts lost control (added 2026-10-27, REV-005; decided under delegated owner authority, revisitable).

## The October 2026 specification audit (finished)

The audit's required outputs exist: `docs/reviews/SPEC_AUDIT.md`, `REQUIREMENTS_TRACEABILITY.md`, `SPEC_CHANGELOG.md`, `OPEN_DECISIONS.md`, `docs/plans/IMPLEMENTATION_PLAN.md`, `DEPENDENCY_MAP.md` and `docs/HANDOFF_AFTER_AUDIT.md`. Its full instructions are in git history and in `CLAUDE_CODE_HANDOFF_PROMPT.md`.

## Planned storage/contract distinctions to verify

- `ImportBatch`: each import attempt, original input, timestamp, hash and diagnostics.
- `SourceSnapshot`: immutable input revision; identical hash can be reused safely.
- `Conversation`: stable logical identity scoped to source system/account/workspace, not title.
- `MessageNode`: native message ID, graph relationships, role, content and revision lineage.
- `BranchEdge` / `ConversationRelationship`: native edges are authoritative; inferred relationships are proposed until supported/reviewed.
- `MediaAsset`: content hash, media type, byte availability and safe storage pointer.
- `AssetOccurrence`: message- or document-span-specific reference to an asset, including missing references.
- `ExternalLinkOccurrence`: exact original URL, source span, normalised target and mention context.
- `YouTubeVideo` + `TranscriptSnapshot` + `TranscriptCue` + `TranscriptAcquisition`: link identity, retrieval provenance, statuses, cue times.
- `SocialAccount` + `SocialAccountMention` + `AccountAlias`: deduplicated identity, platform and observed references.
- `KnowledgeRecord` + `EvidenceRef` + `ReviewDecision`: evidence-backed claims with change/acceptance history.

These are **proposed** concepts to reconcile into the actual existing schema, not a demand for duplicate competing tables. Prefer minimal models that preserve the distinctions.

## Deduplication policy (non-negotiable)

1. Repeated ZIP/raw file bytes: same content-hash snapshot identity; retain provenance of each import attempt.
2. Same logical conversation native ID across exports: one logical conversation, multiple imported snapshots/versions.
3. Same native message ID + same content hash: same logical message revision; no duplicate derived work.
4. Same native message ID + changed payload: store an immutable new revision and flag for reconciliation.
5. New node/branch in existing conversation: attach without disturbing earlier lineage, reprocess affected descendants.
6. Same image bytes across sources: one content-addressed blob (when safe), multiple occurrence links.
7. Same video ID/account: canonical entity may be shared, but each source mention stays independent.
8. Similar title/text/visual appearance without authoritative ID: propose a relationship; NEVER delete, overwrite or auto-collapse independent sources.
9. Incompletely parsed input: state limitations; reimport is resumable and cannot mark partial import as fully successful.
10. Concurrent/retried jobs: enforce DB uniqueness, transaction boundaries and idempotency keys.

## Documentation, decisions and status

- Decisions go in `docs/reviews/OPEN_DECISIONS.md`, saying who made each one (the owner, or an agent under delegated authority). Architectural policy changes get an ADR in `docs/adr/`.
- Each PR adds one diary entry in `docs/diary/entries/` (the project's build diary rule). `.agent-history/` session logs are no longer written (owner decision RS-H1); the existing files stay as history.
- `STATUS.md` lists only what works on real chats, with the number that proves it.
- Tickets are GitHub Issues. `docs/TICKETS.csv` and `docs/ROADMAP_AND_TICKETS.md` are frozen reference. Preserve ticket IDs; new tickets get unused stable IDs.
- If an acceptance criterion is revised, record the reason and the owner's approval; never rewrite history silently. **Don't report work as completed because a document describes it.**

## Bounded execution and testing rules

- Ticket work: confirm blockers are done, implement only bounded scope, use fixtures and deterministic tests first.
- At most 3 fix attempts after a genuine test failure (owner guardrail 2), then record the blocker with the failing command and stop. Max three transient external attempts in any future connector job; no repeated semantic retries to force classification.
- Don't start a new tooling framework, dependency replacement, network crawler or autonomous sub-agent swarm in response to a small spec inconsistency.
- Validate only what actually ran. Report skipped/not-applicable/not-implemented items distinctly from failed tests.

## Agent response format

At the end of a ticket report: what changed, what ran (commands and real results), the real-chat counts saved and where, what was not done, decisions taken and by whom, and the next exact task.
