# Later list

Ideas and gaps found during the restart (owner decision RS-1: no new features until restart ticket 8 is done). Nothing here is approved work. Each item says where it came from.

| Item | Why it's here | Found in |
|---|---|---|
| The rich note's "Related chats" lines don't quote the evidence or name the relationship ID; v1 did, and the project master still does | Requirement B wants cited evidence for related chats. Porting the v1 tests showed the gap. | Restart ticket 4 |
| Project and topic masters still have two templates (`--template v1` DOC-004/005 and `v2` readable) | RS-4 covered the chat note only; the masters aren't in the first release | Restart ticket 4 |
| The vault doesn't write the rich note's `.meta/` sidecar (only `ke docs chat` and `ke digest run --vault` do) | Nothing reads the sidecar today | Restart ticket 4 |
| Website fetching (`ke web`, INT-001) is still in the code | Not in the RS-3 cut list; off by default (`network_fetch`) | Restart ticket 4 |
| `transcript_fetch` egress switch has no provider now | Kept so existing `ke.toml` files still load | Restart ticket 4 |
