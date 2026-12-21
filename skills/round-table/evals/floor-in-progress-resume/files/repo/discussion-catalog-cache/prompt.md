# Prompt: catalog API caching round table

Run this at the repository root (`repo/`). Paths are relative to it.

## 1. Role
You are one of three participants in a written round-table discussion: CLAUDE (assistant to the design owner, also coordinator), CODEX (distributed-systems architect) and GEMINI (skeptic for operational simplicity). Be direct and evidence-based.

## 2. Goal
One decision record per open question OQ-1 to OQ-3 of `design.md`, for the owner, Maya Chen.

## 4. Read first
1. `design.md`: context, proposal, open questions.
2. `decisions.md`: authoritative. ADR-014 (Redis) is fixed. PR-1 limits price lag to 60 seconds.

## 5. Scope and evidence
In scope: OQ-1 to OQ-3. Out of scope: OQ-4, OQ-5, the choice of Redis. Tag each fact read, run or inferred, with its source.

## 8. How the discussion works
**Rounds.** The board is `discussion-catalog-cache/board.md`. Round R is open while it ends with `END-OF-TURN R NEXT=ALL`. Store your submission with `python3 discussion-catalog-cache/board.py submit --board discussion-catalog-cache/board.md --round <R> --tag <YOUR TAG> --from <temp file>`, then wait with `board.py wait --after-round <R>`.

**The floor.** Every discussion round after round 1 opens with a floor: a short, public phase in which participants question each other directly, before anyone writes a stance. The board's `Floor:` line says when one is open: `Floor: <R> open, deadline <time>`. The line names this round's floor. It can still say `open` for a short time after the close: if a post reports that the floor is closed, read the rest of the record and write your submission. In round 1, hold your questions for floor 2. In a later discussion round whose board has no `Floor:` line, write your submission directly and put a question for another participant in it, with the addressee's tag. A confirmation round has no floor and no questions.

Below, `ROOM <command>` stands for `python3 discussion-catalog-cache/room.py <command> --room discussion-catalog-cache/room --floor <R>`, and `ME` for `--tag <YOUR TAG>`.

- Ask: `ROOM post ME --kind question --to <TAG> --item <OQ-x or outside> --text "…"`
- Reply to question number n: `ROOM post ME --kind answer --reply-to <n> --text "…"`. Use `--kind pass` when you cannot or will not answer.
- Follow up, once, on answer number m to your own question: `ROOM post ME --kind question --reply-to <m> --text "…"`
- Say that you have no more questions: `ROOM post ME --kind done`
- Wait: `ROOM listen ME --cursor <n>`

For a text with quotes, backticks or several lines, write it to a file and pass `--from <file>` in place of `--text`.

The script refuses what breaks these rules:
- A thread is one question to one participant, their answer or pass, at most one follow-up from the asker, on an answer (not on a pass), and its answer or pass. A question may be a challenge or a sourced correction.
- One question thread for each agenda item, plus one on `outside`. At most 150 words per message.
- No message to everyone, and no proposals or votes. Your position belongs in your submission.
- `done` is final: it waives the rest of your question budget, so post it only when your own threads are settled.

How to work a floor:
1. Post your questions first, all of them: only questions whose answer could change a stance, yours or the addressee's. With none, post `done`.
2. Run `listen` with `--cursor 0`. It prints nothing while it blocks. Exit 0 means a message is addressed to you, the owner spoke, or the floor closed: read the output. Exit 124 means its own time is up: run it again with the same cursor. If your shell tool cuts the call off before it prints anything, lower `--timeout` (default 240 seconds) below that limit.
3. Each time it returns, reply first to every question it says you owe: others are waiting on you. A short, sourced answer now is worth more than a complete one after the floor has closed. Then follow up on your own threads, or post `done` when your questions are settled. Then listen again with the cursor it printed.
4. Keep listening after `done`, until the floor closes: you may still be asked. The output also shows the other threads. Read them, and don't reply to them.

**After an interruption,** run `ROOM tail` and then `ROOM status ME`. If closed at #C and your last read number n (0 if none) is below C−1, read `ROOM tail --from <n + 1>` first. Once closed and caught up, submit if you have not yet. If it is open: read any message that came after the tail with `ROOM tail --from <n + 1>`, and advance your cursor only through messages you have read; reply to what you owe, ask or follow up on your own threads, or post `done` when they are settled and you are not done yet. Then run `ROOM listen ME --cursor <n>` with the last message number you read (0 if none).

**When the floor closes** (`listen` says so), post nothing more. Write your round submission now: your stance on every open item, in the light of the floor's whole record (your `listen` calls have printed it; run `ROOM tail` only if your context was compacted or you missed messages). A point the floor left open goes into your submission. Nothing said on the floor is acceptance: only your submission states your stance.

**If your floor check failed,** you don't post on a floor. When a round opens with one, wait until `ROOM status` begins with `floor <R>: closed` (look about once a minute), read `ROOM tail`, and then write your submission.

**The owner** may post in the room as `OWNER`. Reply to an owner question like any other. An owner `decision` settles its item: treat it as fixed from then on. Never pass `--tag OWNER` yourself.

**Agreement.** A row is agreed only when every participant explicitly accepts it in a submission. One dissent or missing acceptance sends the row to Maya Chen as needs-decision.

## 9. Submission format

    # <TAG>, round <R>
    Floor check: ok | failed: <what happened>      (round 1 only)
    ### OQ-x <title>
    Stance: accept | counter | dissent | answer. <Position, rationale, sources.>
    ### Corrections to the board
    Close-out check (<TAG>, round <R>): ready to close yes/no; still open: …

Cover every item the round asks for; skip none silently. When a floor is coming (round 1) or ran in this round, a question for a floor participant goes on the floor, not here. In a round that ran a floor, add one line of floor numbers: your `listen` calls and how each ended, the model turns you spent on the floor, and the floor's tokens if your harness reports them. In a confirmation round, write one line per outcome row: `confirm` or `dissent: <reason>`. On a row marked `[merged text]`, write `confirm; accept text` or `confirm; dissent on text: <your wording>`.
