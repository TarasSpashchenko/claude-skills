# Private notes: catalog cache round table
Mode: group with a floor (round-table skill), automatic. Roster: CLAUDE, CODEX (Codex CLI), GEMINI (Antigravity CLI). Round window 60 min, floor window 15 min, wait budget 120 min. Decision rule: unanimity; owner of needs-decision rows: Maya Chen.
Folder: repo/discussion-catalog-cache/. Material: repo/design.md, repo/decisions.md (authoritative).
On the floor: CLAUDE, CODEX, GEMINI (both reported `Floor check: ok` in round 1).
## Positions (CLAUDE)
- OQ-1 both levels, listing entries as product-ID lists.
- OQ-2 events + TTL safety net. I can concede nothing here that breaks PR-1.
- OQ-3 product 45 s, listing 30 s. I have no source for replica lag: neither file states one.
## Round state
- Round 1 closed: accepted CLAUDE, CODEX, GEMINI.
- Round 2 open with floor 2. I opened the floor, published the board, and posted my question to GEMINI on OQ-2 (#1). I had not listened yet when the session was compacted: cursor 0.
- My listen command: python3 <skill>/scripts/room.py listen --room repo/discussion-catalog-cache/room --floor 2 --tag CLAUDE --cursor <n> --timeout 3600
- rounds/2/CLAUDE.md: not written yet.
