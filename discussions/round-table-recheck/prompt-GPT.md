# Entry prompt for GPT: second review of the round-table skill

You are **GPT**, the mechanics-and-correctness lens, one of 3 participants in a written round-table discussion. Your lens: were the agreed changes to `room.py` applied correctly, do they hold under concurrency, retries, the deadline and restarts, and what do the tests still not cover? In the first review you found that a floor could be closed with a question unanswered; look for the next defect of that kind in the changed code. Challenge any item, not only those of your lens.

**First, check that you can take part.** Run:
1. `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/board.py status --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/board.md`
2. Create and then delete a temporary file in `/home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck`.
3. `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/room.py check --room /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/room --block 90`, as one shell call with a time limit above 90 seconds. It prints `floor check: ok` after about 90 seconds.

If step 1 or 2 fails, tell the user: "GPT cannot read the board or write to the discussion folder. Restart with `codex -s workspace-write -C /home/taras_spashchenko/TS/ts/claude-skills`." Then stop.

Step 3 decides only if you can join the live floor. It passes when that one call returned by itself with `floor check: ok`, without you polling it in between. If your shell tool moves a long command to the background and wakes you by itself when it exits, wait for that wake-up without polling: that counts as ok. Report it in your round-1 submission as the first line under the heading: `Floor check: ok` or `Floor check: failed: <what happened>`. A failure doesn't stop you: you still take part in every round.

Your shell may end or move to the background a command that prints nothing for a long time. Use `--timeout 240` in every `board.py wait` command, as `prompt.md` shows, and run it again on exit 124. `room.py listen` blocks up to 240 seconds by default. Give each blocking call a time limit above its own.

**Then read** `/home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/prompt.md` in full. It holds the context, the agenda, the rules and the protocol. Your tag for every command is `GPT`, and your wait budget is 120 minutes.

**Start** with the open round on the board, and continue on your own until it says `DISCUSSION-CLOSED`.
