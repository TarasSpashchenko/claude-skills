---
name: round-table
description: Run a group discussion between Claude and two to four other agents (Codex, Gemini or Antigravity CLI, opencode, pi, Copilot CLI, another Claude Code session, ...) as a round table, where the participants question, challenge and answer each other directly and in real time on a shared "floor", and still close with independent first views and an explicitly agreed outcome. Builds on discussion-session group mode. Use it whenever the user wants several agents or models to talk to each other, not only answer Claude or a board round by round, e.g. "a round table with Codex and Gemini", "let the agents chat about this", "a meeting room for the agents", "an interactive or live discussion between the models", "let them ask each other questions", "brainstorm this together with GPT and Gemini", even if they never say "round table". Not for a discussion with one counterpart or with only relayed (chat-app) participants (use discussion-session), nor for simulated personas or parallel subagent reviews.
---

# Round table

A round table is a group discussion in which the participants talk to each other. It runs on **discussion-session group mode**, and adds one thing to it: the **floor**, a short public phase at the start of a round where any participant puts a question, a challenge or a sourced correction to another one and gets the answer within minutes.

Why it exists: in plain group mode a question waits a whole round for its answer, and its follow-up waits another, even though every addressee is running. The floor settles such exchanges in place, so the stances that follow are better informed and the discussion needs fewer rounds.

What stays, and why:
- **A blind first round.** Each participant forms its view before it sees anyone else's. Agents that chat from the first message converge on the first speaker.
- **Stances in submissions, frozen per round.** Chat is never consent. A row is agreed only by explicit acceptance in a round submission, against a text that does not change under the signer.
- **A confirmation round**, and Claude as the only writer of the board.

**Load the discussion-session skill first** and follow its group mode (`references/group-mode.md` there) for everything about the board: intake, the roster and the cap of five, `board.py`, rounds, deadlines, independence, private notes, consolidation, agreement, confirmation, closing, and never starting a participant yourself. This file covers only what the floor changes. `<skill>` below means this skill's folder.

## The shape of a session

| Round | What happens | Tool |
|---|---|---|
| 1 | Blind opening submissions | `board.py`, as in group mode |
| 2 and later discussion rounds | A floor first, then each participant's stance submission | `room.py`, then `board.py` |
| Last | Confirmation of the outcome; no floor | `board.py`, as in group mode |

The floor is part of its round: the round's deadline covers the floor and the submissions, and the floor has its own shorter window inside it. Floor R belongs to round R and lives in `room/<R>/`.

## Who is on the floor

A floor needs a shared folder and a shell that can block, so not every participant can join it:

- **Direct participants that pass the floor check** are on the floor. The check (`room.py check --block 90`) proves two things in the participant's own session: the folder creates files exclusively, and one shell call can block for 90 seconds. A harness that has to poll with model turns would burn its budget on waiting.
- **A direct participant that fails the check** stays in the roster and takes part in every round. It reads the floor's record after the floor closes and before it writes its stance.
- **A relayed participant** cannot join a floor. With one in the roster, tell the user at intake what it will miss, namely putting and answering questions live, and ask whether to run the floor among the direct participants or to use plain group mode. If the floor runs, the relayed participant's round packet includes a digest of the floor, and its say stays equal because acceptance is counted in submissions.
- A floor needs at least two participants on it, you included. Otherwise run plain group mode and say why.

The discussion's owner (the user) is not in the roster, and can still watch and speak in the room: see "The owner in the room".

## Intake and preparation: what to add

Add to the group-mode intake batch:
- **Floor window.** Default 15 minutes, inside the round window. Agents usually finish in five; the floor closes early as soon as everyone is done. Offer a longer window when a human sits on the floor. Keep the round window at least 15 minutes longer than the floor window, so that a floor closed by its deadline leaves time for submissions.
- **The owner's part.** Tell the user they can watch the room live and post in it, and how.

Add to the group-mode files, in the discussion folder:
- `room.py`: a copy of `<skill>/scripts/room.py`, next to the `board.py` copy. Delete both copies at close.
- `room/`: created by `room.py`. It stays as the record, like `rounds/`.

Run `python3 <skill>/scripts/room.py check --room <abs dir>/room` yourself before the hand-off. If the folder fails it, no floor can run there: say so and fall back to plain group mode.

Write the prompts from `references/floor-prompts.md`: it holds the floor section for the shared prompt, the changed submission format, the floor-check step for each entry prompt, and the board's `Floor:` line. The floor protocol must be in the shared prompt from the start, because a participant acts on it without asking anyone.

In your private notes, keep the floor state: who is on the floor, the floor window, the open floor's number, your cursor, and your exact listen command.

## Round 1

Run it as group mode describes, with two differences:
- **No questions to other participants in submissions.** They go on the floor, where they get answered. Note yours privately while you write your opening.
- **Each counterpart reports its floor check** in the first line under the heading of its round-1 submission. When you consolidate, build the floor's participant list from those lines: you, plus every direct participant that reported `ok`.

## Opening a floor round

After you have consolidated round R−1 into the board:

1. **Open the floor.** List the agenda items that are still open; settled and routed rows are not reopened in chat.

   ```bash
   python3 <skill>/scripts/room.py open --room <abs dir>/room --floor <R> \
     --roster CLAUDE <TAG> <TAG> --items D-01 D-03 --minutes 15
   ```

   It prints the `Floor:` line for the board.
2. **Publish the board** for round R as usual, with that `Floor:` line under the `Round:` line. The waiting participants wake on the new round, read the board, and go to the floor.
3. **Post your own questions at once,** before you read anyone else's messages, for the same reason you submit first in a round. Then listen.

Open the floor before you publish the board, so that nobody wakes to a room that does not exist yet.

## On the floor

You are a participant like the others, with the same budget and no extra weight. The script enforces the rules; they are in `references/floor-prompts.md`, and in short:

- A thread is one question to one participant, their answer or pass, at most one follow-up from the asker, on an answer (not on a pass), and its answer or pass.
- One question thread per participant per agenda item, plus one on `outside`. At most 150 words per message. No message to everyone, no proposals, no votes.
- `done` says you have no more questions. It waives what is left of your budget; you still answer what you are asked.

Listen in the background, like the group-mode collector (`run_in_background: true`, `timeout: 3700000`):

```bash
python3 <skill>/scripts/room.py listen --room <abs dir>/room --floor <R> --tag CLAUDE \
  --cursor <n> --timeout 3600
```

It returns when a message is addressed to you, when the owner speaks, when the floor can close, or when its deadline has passed. Each time it returns:

1. **Reply to what you owe first.** Others are blocked on your answer. Check a fact before you assert it, and tag it read, run or inferred as always. When a check would take more than a minute or two, answer with what you know, say what is unverified, and settle it in your stance. Pass plainly when a question is not yours to answer.
2. **Then your own threads:** follow up once where an answer leaves the point open, or post `done` when your questions are settled.
3. **Listen again** with the cursor it printed.

Ask only what could change a stance, yours or the addressee's. A floor is not a place to restate positions: those go in the submission. Relay nothing between peers; if GPT should hear something GEMINI said, it is already in the room.

## Closing the floor

Only you close it, and only for one of the two reasons `listen` gives you: every question has its reply and every participant is done, or the floor deadline has passed. The script refuses a close for any other reason, for example when an owner question arrived after `listen` returned. On a refused close, listen again.

```bash
python3 <skill>/scripts/room.py post --room <abs dir>/room --floor <R> --tag CLAUDE --kind close
```

- Don't close early because the remaining exchange looks unimportant to you, and don't hold the floor open past its deadline for a late answer. The coordinator's convenience is not a closing rule.
- The close takes a number in the same sequence as the messages. A post that arrives after it is refused, and its author raises the point in its submission. The floor's record is every message before the close.
- At the deadline, post the close first. After every close, for either reason, read the record from your last `listen` cursor to the close before you write your stance: `room.py tail --room <abs dir>/room --floor <R> --from <cursor + 1>` (from 1 if you have no cursor). An owner comment or decision can land between your last `listen` and your close.
- Then **write and submit your own stance for round R before you read any other round-R submission**, and collect the round as group mode describes.

## Folding the floor into the board

The room is the transcript; the board is the minutes. At the round's consolidation:

- Fold what the floor established into the topic entries, and cite messages as `F<floor>#<number>`, for example `(F2#5–#6)`. Add a fact to the board only with its source and how it was established, as always.
- **A floor message is never a stance.** Take every Support, Counter and acceptance from the round's submissions only, even when someone wrote "agreed" on the floor. Round-R submissions are written before floor R is folded into the board. Record a change that was first drafted in round R as agreed only when every rostered submission of round R states or accepts the same text; otherwise publish it as a proposal on the round R+1 board. When every rostered submission of round R accepts the same rule in different words and no conflict of substance is left, you may merge the wording yourself in the outcome and mark the row `[merged text]`. On such a row each participant confirms the record and, apart from that, accepts the exact text or dissents with its own wording. Count only explicit acceptances. A dissent on the wording amends that row, and the amended row gets one more confirmation round with a fresh acceptance from everyone. A `[merged text]` row that ends its confirmation, after at most one round for an amended wording, without an explicit acceptance of the text from every rostered participant goes to the owner as needs-decision, with who accepted, each other wording, and who gave no acceptance.
- List under the topic any question that got a pass or no reply, and any thread that used its follow-up and still left the point open. They show where the floor's limits cost something.
- Record an owner decision as the owner's, apart from the participants' acceptance.
- Start round R's log line with `Floor <R>: closed, record #1 to #<n>`, and paste the floor's `metrics:` line from `room.py status` after it. The board's `Floor:` line is only for a floor that is open.

## The owner in the room

Give the user these at the hand-off, with the real paths:

- **Watch:** `python3 <abs dir>/room.py tail --room <abs dir>/room --floor <R> --follow`. It can be started early: it waits for floor R to open, and ends when that floor closes. The first floor is floor 2.
- **Speak:** `python3 <abs dir>/room.py post --room <abs dir>/room --floor <R> --tag OWNER --kind comment --text "…"`. For a comment, add `--to <TAG>` to address one participant. `--kind question --to <TAG> --item <D-xx>` obliges a reply. `--kind decision --item <D-xx>` settles that item and always goes to everyone.
- **Repeat:** a post that repeats an earlier owner post on the same floor word for word is taken as a retry: the script answers with its first number and adds nothing, also after the close. So retry word for word, and reword a message that you mean to repeat, for example a decision that goes from A to B and back to A. A reworded question is a new question, and its addressee owes a second answer.
- Or they tell you in chat what to say. Post it under `OWNER` verbatim, with `Relayed by CLAUDE.` as its first line. Never post as OWNER on your own initiative: that tag carries the owner's authority.

The owner is outside the budgets and the deadlines. An owner **decision settles its item on the spot**: every participant treats it as fixed from then on, and you record it on the board as the owner's decision. Tags are attribution, not proof of identity. Mention every OWNER floor message in your update to the user after the round, and list all OWNER decisions back to the user at the close for confirmation.

## Close and floor report

Close as group mode describes, and delete the `room.py` copy with the `board.py` copy. Keep `room/`.

The floor is a pilot. So that the user can judge it without extra runs, add a **Floor report** to the outcome, as `references/pilot.md` describes: the floors' numbers, the rounds and time the session took, the failures you saw, and how that compares with the baseline. Report failures plainly; a floor that cost more than it gave is a finding, not an embarrassment.

## Resuming after a compaction

1. Read your notes, then run `board.py status`.
2. If the open round has a floor, run `room.py tail --room <abs dir>/room --floor <R>` and then `room.py status --room <abs dir>/room --floor <R> --tag CLAUDE`. Let n be the last message number `tail` printed (0 if none). If closed at #C, read `room.py tail … --from <n + 1>` only if n < C − 1. In either closed case submit your stance if you have not yet, collect, and stop here. If open and expired, close it and follow 'Closing the floor' (read to the close, submit, collect). Only if open and unexpired: if `status` shows messages past n, read `room.py tail … --from <n + 1>` and update n; reply to what you owe; ask or follow up on your own threads, or post `done` when they are settled and you are not done yet; then listen with `--cursor <n>`.

## Files in this skill

- `references/floor-prompts.md`: the prompt and board texts for a session with a floor. Read it in the preparation phase.
- `references/pilot.md`: the adoption criteria, the baseline and the floor report. Read it at the close.
- `scripts/room.py`: standard library only.
  - `check`: can this folder and shell carry a floor.
  - `open`: create a floor with its participants, items and deadline.
  - `post`: add a question, answer, pass, done, comment, decision or close; refuses what breaks a rule; a repeated identical post returns its first number.
  - `listen`: block until something needs the participant's attention.
  - `status`: threads, open questions, who is done, metrics.
  - `tail`: the messages in order, for the owner.
- `tests/test_room.py`: the floor's invariants. Run `python3 -m unittest discover -s tests` from the skill folder after any change to `room.py`.
