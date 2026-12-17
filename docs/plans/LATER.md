# Later list

Ideas and gaps found during the restart (owner decision RS-1: no new features until restart ticket 8 is done). Nothing here is approved work. Each item says where it came from. Since the 2026-12-17 handoff every item has a GitHub Issue (labelled `needs-triage` until Louis picks the post-release order): ticket 4 leftovers #442, related-chat evidence #440, decisions found #435, proposal status #438, reversed complaint #439.

| Item | Why it's here | Found in |
|---|---|---|
| The rich note's "Related chats" lines don't quote the evidence or name the relationship ID; v1 did, and the project master still does | Requirement B wants cited evidence for related chats. Porting the v1 tests showed the gap. | Restart ticket 4 |
| Project and topic masters still have two templates (`--template v1` DOC-004/005 and `v2` readable) | RS-4 covered the chat note only; the masters aren't in the first release | Restart ticket 4 |
| The vault doesn't write the rich note's `.meta/` sidecar (only `ke docs chat` and `ke digest run --vault` do) | Nothing reads the sidecar today | Restart ticket 4 |
| Website fetching (`ke web`, INT-001) is still in the code | Not in the RS-3 cut list; off by default (`network_fetch`) | Restart ticket 4 |
| `transcript_fetch` egress switch has no provider now | Kept so existing `ke.toml` files still load | Restart ticket 4 |

## From restart ticket 7 (14 Dec)

- **Decisions found is upstream work.** The extractor files the user's picks ("make it X", "use Y") as requirements. A prompt-wording change (knowledge-v3) moved 1 of 23. Next: give the extractor worked examples and judge them on a held-out set, and add a mechanism so a new prompt version's records replace the old ones (today only rule records are hidden by `_prefer_model`). Kept on Louis's PC: private/worktrees/t7 and private/scorecard/t7*.
- **Proposal status never updates.** All 52 proposals in the 25 scorecard chats show "open", including the 3 with explicit acceptance.
- **A reversed complaint.** In one chat, what the user said was missing came out as a rejection, so the note shows a "Ruled out" line that contradicts the user.

