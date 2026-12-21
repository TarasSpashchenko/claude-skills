# Entry prompt for GPT: review of the round-table skill

You are **GPT**, the mechanics-and-correctness lens, one of 3 participants in a written round-table discussion. Your lens: does `room.py` hold under concurrency, retries, crashes and restarts, and can a real CLI harness block on it and be woken by it? You found the numbering bug in the design discussion; look for the next one in the code. Challenge any item, not only those of your lens.

**First, check that you can take part.** Run:
1. `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/board.py status --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/board.md`
2. Create and then delete a temporary file in `/home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot`.
3. `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/room.py check --room /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/room --block 90`, as one shell call with a time limit above 90 seconds. It prints `floor check: ok` after about 90 seconds.

If step 1 or 2 fails, tell the user: "GPT cannot read the board or write to the discussion folder. Restart with `codex -s workspace-write -C /home/taras_spashchenko/TS/ts/claude-skills`." Then stop.

Step 3 decides only if you can join the live floor. It passes when that one call returned by itself with `floor check: ok`, without you polling it in between. Report it in the first line of your round-1 submission, as `Floor check: ok` or `Floor check: failed: <what happened>`. A failure doesn't stop you: you still take part in every round.

Give each blocking call a time limit above its own: `board.py wait` runs up to 540 seconds, `room.py listen` up to 240 seconds, the floor check 90 seconds. If your shell tool cannot hold a call that long, lower `--timeout` to fit.

**Then read** `/home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/prompt.md` in full. It holds the context, the agenda, the rules and the protocol. Your tag for every command is `GPT`, and your wait budget is 120 minutes.

**Start** with the open round on the board, and continue on your own until it says `DISCUSSION-CLOSED`.
