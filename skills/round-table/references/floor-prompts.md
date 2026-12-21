# Prompt and board texts for a session with a floor

Build the prompts as discussion-session group mode describes (`group-mode.md` §9 and §10, `board-template.md` group variant), with the four changes below. Fill every `<…>`. Give every command absolute paths.

## 1. Shared prompt: the floor block

Insert this in `prompt.md` §8, after the **Rounds** paragraph. It is the whole floor protocol: a participant must be able to act on it without asking anyone.

```markdown
**The floor.** Every discussion round after round 1 opens with a floor: a short, public phase in which participants question each other directly, before anyone writes a stance. The board's `Floor:` line says when one is open: `Floor: <R> open, deadline <time>`. The line names this round's floor. It can still say `open` for a short time after the close: if a post reports that the floor is closed, read the rest of the record and write your submission. In round 1, hold your questions for floor 2. In a later discussion round whose board has no `Floor:` line, write your submission directly and put a question for another participant in it, with the addressee's tag. A confirmation round has no floor and no questions.

Below, `ROOM <command>` stands for `python3 <abs dir>/room.py <command> --room <abs dir>/room --floor <R>`, and `ME` for `--tag <YOUR TAG>`.

- Ask: `ROOM post ME --kind question --to <TAG> --item <D-xx or outside> --text "…"`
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
```

With a relayed participant, add one line to the block: `<TAG> takes part by relay and is not on the floor: the script refuses a message to it. Put a point for <TAG> in your submission.`

## 2. Shared prompt: the submission format

Use the group-mode format (§9) without its `### Questions` section, and add the floor-check line to round 1:

```markdown
## 9. Submission format

    # <TAG>, round <R>
    Floor check: ok | failed: <what happened>      (round 1 only)
    ### D-xx <title>
    Stance: accept | counter | dissent | answer. <Position, rationale, sources with read/run/inferred.>
    ### Corrections to the board
    <How the board misstates your position, if it does; Claude applies these as written.>
    Close-out check (<TAG>, round <R>): ready to close yes/no; still open: …

Cover every item the round asks for; skip none silently. When a floor is coming (round 1) or ran in this round, a question for a floor participant goes on the floor, not here. In a round that ran a floor, add one line of floor numbers: your `listen` calls and how each ended, the model turns you spent on the floor, and the floor's tokens if your harness reports them. In a confirmation round, write one line per outcome row: `confirm` or `dissent: <reason>`. On a row marked `[merged text]`, write `confirm; accept text` or `confirm; dissent on text: <your wording>`.
```

## 3. Entry prompt: the floor check

Add a third step to the capability test of each `prompt-<TAG>.md`, and the sentence after it:

```markdown
3. `python3 <abs dir>/room.py check --room <abs dir>/room --block 90`, as one shell call with a time limit above 90 seconds. It prints `floor check: ok` after about 90 seconds.

Step 3 decides only if you can join the live floor. It passes when that one call returned by itself with `floor check: ok`, without you polling it in between. If your shell tool moves a long command to the background and wakes you by itself when it exits, wait for that wake-up without polling: that counts as ok. Report it in your round-1 submission as the first line under the heading: `Floor check: ok` or `Floor check: failed: <what happened>`. A failure doesn't stop you: you still take part in every round.
```

Keep the harness note of the entry prompt, and add the listen limit to it when you know the harness: a `listen` call blocks for up to 240 seconds by default, so the shell call needs a time limit above that, or a lower `--timeout`. An entry prompt that sets a lower limit for the board wait says so in words: "Use `--timeout <N>` in place of `--timeout 540` in every `board.py wait` command."

A relayed participant gets no floor check. Its relay prompt says that the others hold a floor it cannot join, and that each round packet carries a digest of it.

## 4. Board

In the group variant of the board template:

- Add the `Floor:` line under the `Round:` line whenever a round has a floor, exactly as `room.py open` prints it: `Floor: <R> open, deadline <ISO time>`. The line is only for an open floor: at the round's consolidation, the closed floor goes into that round's log line (`Floor <R>: closed, record #1 to #<n>`, then its metrics). In round 1 and in a confirmation round there is no `Floor:` line.
- Add this board rule after rule 2:

  ```markdown
  3. Every discussion round after round 1 opens with a floor in `room/<R>/`: participants question each other there before they write their stances. This board cites a floor message as `F<R>#<number>`. Nothing said on a floor is a stance or an acceptance; those come only from submissions.
  ```

- Leave out the board's `## Questions` section: questions between participants live in the room. Keep the questions for the owner in the outcome, as group mode does.

## 5. Hand-off message

Besides one start line per counterpart, give the user the two owner commands from SKILL.md ("The owner in the room") with the real paths, and say in one line each: every discussion round after the first, not the confirmation round, opens with a floor of at most `<window>` minutes; the user can watch it and speak in it; an owner decision posted there settles its item.
