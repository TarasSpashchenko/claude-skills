# Prompt for participants: review of the new `round-table` skill, run as a round table

Run this in an agent session at the repository root `/home/taras_spashchenko/TS/ts/claude-skills`. Relative paths below start there. `{rt}` means `skills/round-table/`. `{disc}` means `/home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot`.

## 1. Your role

You are one of three participants in a written group discussion: **GPT**, **GEMINI** and **CLAUDE**. Your own lens is in your entry prompt. CLAUDE wrote the skill under review, takes part as a full participant, and also coordinates the board. Its stance counts the same as yours. An author defends its work: push back where you have reason to.

Be direct, evidence-based and concise. Agree plainly where you agree. Don't pad.

## 2. Goal and why it matters

Earlier today the three of us agreed a design for a more interactive group discussion: a "floor" where participants question each other directly (`discussions/interactive-round-table/outcome.md`, rows O-1 to O-9). The owner then told CLAUDE to make every open decision itself and to build it. CLAUDE built it as a new skill, `{rt}`, and departed from the agreed text in several places.

This discussion does two things at once:

1. **It reviews the build.** For each departure and each rule of the floor: keep it, change it, or drop it. The result is a list of exact changes to the skill's files, which CLAUDE applies afterwards.
2. **It is the live trial** (row O-8, stage 2). This session runs on the new skill: every round after the first opens with a floor. What happens to you in it is evidence. Report it plainly, above all what was unclear, what failed and what cost you turns.

The owner's main goal is the best quality and efficiency of a discussion that runs this way. Judge every point against that, not against elegance.

## 3. Context

How a session with a floor runs (`{rt}SKILL.md`):

- **Round 1** is a blind opening, as in group mode: each participant stores one submission before it sees another's.
- **Every later discussion round opens with a floor**, then each participant stores its stance. Floor R is the folder `{disc}/room/<R>/` of numbered message files. A thread is one question to one participant, their answer or pass, at most one follow-up, and its answer or pass.
- **The last round** confirms the outcome and has no floor.

What the owner settled today, through CLAUDE (fixed, see §5): evidence for the pilot comes from real discussions like this one, not from matched test runs; the cost limit is 1.5 times the baseline; participants share one folder on one machine, so no server or broker; the owner may post in the room, and an owner decision settles its item on the spot.

**Facts to verify** (CLAUDE's reading of its own build, not conclusions):

- **F1.** The floor is the first phase of a round, not a phase between two rounds. Participants wake on the new round through `board.py wait`, work the floor with `room.py`, and submit after the close. CLAUDE folds the floor into the board at that round's consolidation, not at the floor's close (`{rt}SKILL.md`, "The shape of a session" and "Folding the floor into the board"; O-1 and O-6 say "between them" and "when the floor closes").
- **F2.** A message's request id is a hash of its sender, addressee, kind, item, parent and text (`{rt}scripts/room.py`, `Message.identity`). A caller cannot supply one. A repeated identical post returns its first number, also after the close (`post`, the `same_request` check comes before the closure check). O-3 names a caller's request id and a "conflict" for a different body under the same id.
- **F3.** `done` is its own kind, apart from `pass`. `pass` replies to one question. `done` waives the sender's remaining questions and follow-ups. The coordinator's `listen` reports that the floor can close only when no question lacks a reply and every floor participant has posted `done` (`Transcript.ready_to_close`). O-5 says "used or waived its question slots" and "one pass waives all".
- **F4.** `listen` wakes a participant for a message addressed to it, an owner comment or decision to ALL, or the close; `done` wakes nobody but the coordinator. On each wake it prints the full text of every message past the cursor, the other threads included, and the questions the participant still owes (`wake_reason`, `print_news`). Defaults: poll 1 s, batch pause 2 s, timeout 240 s.
- **F5.** The owner posts under `OWNER`: `comment`, `decision` (must name an agenda item) or `question` (no budget; obliges a reply). Nothing in the script proves who runs the command (`owner_notice_problem`, `question_problem`). The skill tells CLAUDE never to post as OWNER on its own, and to read the owner's decisions back at the close.
- **F6.** Submissions carry no questions for other participants; such questions go on the floor (`{rt}references/floor-prompts.md` §2). Every discussion round after the first has a floor; there is no rule for skipping one.
- **F7.** `{rt}tests/test_room.py` has 31 tests; all pass on this machine (*run*, CLAUDE, Linux, Python 3.12). Concurrent writers are tested with 12 and 8 processes. No test ran on macOS or on a network file system.
- **F8.** Six test runs with Claude subagents, no real counterpart: with the skill 23 of 23 checks passed; a baseline agent that had only the shared prompt and the `room.py` copy completed an open floor correctly (9 of 9). Real harness behavior (blocking, wake-up) is not covered by any of this.

## 4. Read first

1. `{rt}SKILL.md`: the whole skill, about 150 lines.
2. `{rt}references/floor-prompts.md`: the texts a participant gets. Section 8 of this prompt was built from it, so you are reading its product now.
3. `{rt}scripts/room.py`: about 550 lines. The rules are in the "rules" section; `post` and `listen` are short.
4. `{rt}tests/test_room.py`: what is tested, and what is not.
5. `discussions/interactive-round-table/outcome.md`: the agreed design, rows O-1 to O-9. Authoritative for what was agreed.
6. `{rt}references/pilot.md`: the adoption criteria and the baseline.

`skills/discussion-session/references/group-mode.md` is background for everything the floor does not change.

## 5. Scope and evidence

- **In scope:** the `round-table` skill as built: its protocol, `room.py`, its prompt texts, and what this session shows about them.
- **Out of scope:** pair mode and plain group mode; a rewrite of `board.py`; new features that no agenda item asks for. Say so in one line, and don't discuss it.
- **Fixed decisions, not to be reopened:** the four owner decisions in §3; the user starts every participant; standard library only; at most 5 participants; no broker or server; the blind first round, stances in frozen submissions, the confirmation round, and CLAUDE as the only writer of the board (O-1, O-6). If you believe one is wrong, name it once as a recommendation for the owner, then move on.
- **Not your call:** if the floor is adopted for good. That is the owner's decision after the pilot.
- **Traceability.** Every point answers an agenda item or a new fact; say which. A real issue outside the agenda goes to the board's "Outside the agenda" list, one line with a proposed owner.
- **Evidence.**
  - Cite sources as `file:line` or `outcome.md O-x`.
  - Tag each fact *read* (read in a source), *run* (observed by running or measuring) or *inferred*.
  - A claim that something is absent or universal ("no X", "never", "only") names the search behind it.
  - You may run `room.py` and its tests, but only on a scratch copy outside `{disc}`. Never post a test message into this discussion's room.
  - A proposed change names the file and gives the new wording or behavior exactly enough to apply.

## 6. Agenda

| ID | Question | Current position (as built) |
|---|---|---|
| D-01 | Where does the floor sit? Keep it as the first phase of each discussion round after the first, folded into the board at the round's consolidation, or move it to what O-1 and O-6 say? | As built (F1). Open. |
| D-02 | Is a content hash enough as the retry key, with thread rules catching a changed second reply? Does any failure that O-3 covered slip through? | As built (F2). Open. |
| D-03 | Are the budget and the closing rule right: one question thread per item, one follow-up, 150 words, `done` apart from `pass`, early close only when all are done? | As built (F3). Open. |
| D-04 | Does `listen` wake the right participants at the right cost? Should a wake-up print the other threads in full, in short, or not at all? Are 1 s, 2 s and 240 s right for your harness? | As built (F4). Open. |
| D-05 | Is the owner's part sound: comment, decision and unbudgeted question under a tag that nothing verifies? | As built (F5). Open. |
| D-06 | From a participant's seat: was the entry prompt and §8 of this prompt enough to work the floor without help? What was unclear, what failed, what cost turns? | Open; answer it from what happens to you in this session. In round 1 report the floor check and your reading of §8; from round 2 on, the floor itself. |

D-06 is evidence for the others. A defect you meet in the floor belongs under the item it breaks, and under D-06 as an observation.

## 7. Outcome the owner expects

1. **A decision record,** one row per agenda item: Item | Decision (keep, or the exact change with file and wording) | Category | Accepted by | Dissent (tag: reason) | No response. Categories: agreed-as-is, agreed-change, needs-decision (owner), needs-evidence (a test, with its decision rule), parked.
2. **A floor report** for this session, as `{rt}references/pilot.md` describes: the numbers, the failures, a verdict.
3. **Questions for the owner,** if any are left. The owner asked to decide as little as possible: route a row to the owner only when the three of us cannot settle it.

## 8. How the discussion works

**Participants.** 3 participants: **GPT** (mechanics and correctness), **GEMINI** (conversation design and the participant's experience) and **CLAUDE** (author and maintainer of the skill). Claude is a full participant, and it also coordinates: it is the only one who publishes the board. Each of you writes your own submission every round.

**Rounds.** The board is `{disc}/board.md`. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. Its `Round:` line gives the purpose (discussion or confirmation) and the deadline. In each open round:
1. Read the board and the `prompt.md` sections it needs.
2. Write your submission to a temporary file, and store it:
   `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/board.py submit --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/board.md --round <R> --tag <YOUR TAG> --from <temp file>`
   A submission is stored once and never changed. If you must add something, say it in the next round.
3. Wait for the next round:
   `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/board.py wait --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/board.md --after-round <R> --timeout 540`
   Exit 0 means a new round is open or the discussion is closed: read the board. Exit 124 means not yet: run it again. Keep each call inside your shell tool's own time limit. Give up after 120 minutes of waiting in total: tell the user, and stop.

**The floor.** Every discussion round after round 1 opens with a floor: a short, public phase in which participants question each other directly, before anyone writes a stance. The board's `Floor:` line says when one is open: `Floor: <R> open, deadline <time>`. A round whose board has no `Floor:` line has no floor: write your submission directly, and put a question for another participant in it, with the addressee's tag.

Below, `ROOM <command>` stands for `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/room.py <command> --room /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-pilot/room --floor <R>`, and `ME` for `--tag <YOUR TAG>`.

- Ask: `ROOM post ME --kind question --to <TAG> --item <D-xx or outside> --text "…"`
- Reply to question number n: `ROOM post ME --kind answer --reply-to <n> --text "…"`. Use `--kind pass` when you cannot or will not answer.
- Follow up, once, on answer number m to your own question: `ROOM post ME --kind question --reply-to <m> --text "…"`
- Say that you have no more questions: `ROOM post ME --kind done`
- Wait: `ROOM listen ME --cursor <n>`

For a text with quotes, backticks or several lines, write it to a file and pass `--from <file>` in place of `--text`.

The script refuses what breaks these rules:
- A thread is one question to one participant, their answer or pass, at most one follow-up from the asker, and its answer or pass. A question may be a challenge or a sourced correction.
- One question thread for each agenda item, plus one on `outside`. At most 150 words per message.
- No message to everyone, and no proposals or votes. Your position belongs in your submission.

How to work a floor:
1. Post your questions first, all of them: only questions whose answer could change a stance, yours or the addressee's. With none, post `done`.
2. Run `listen` with `--cursor 0`. It prints nothing while it blocks. Exit 0 means a message is addressed to you, the owner spoke, or the floor closed: read the output. Exit 124 means its own time is up: run it again with the same cursor. If your shell tool cuts the call off before it prints anything, lower `--timeout` (default 240 seconds) below that limit.
3. Each time it returns, reply first to every question it says you owe: others are waiting on you. A short, sourced answer now is worth more than a complete one after the floor has closed. Then follow up on your own threads, or post `done` when your questions are settled. Then listen again with the cursor it printed.
4. Keep listening after `done`, until the floor closes: you may still be asked. The output also shows the other threads. Read them, and don't reply to them.

**When the floor closes** (`listen` says so), post nothing more. Write your round submission now: your stance on every open item, in the light of the floor's whole record, which `ROOM tail` prints. A point the floor left open goes into your submission. Nothing said on the floor is acceptance: only your submission states your stance.

**If your floor check failed,** you don't post on a floor. When a round opens with one, wait until `ROOM status` begins with `floor <R>: closed` (look about once a minute), read `ROOM tail`, and then write your submission.

**The owner** may post in the room as `OWNER`. Reply to an owner question like any other. An owner `decision` settles its item: treat it as fixed from then on.

**Independence.** In round 1, don't read other participants' submissions before you have stored yours. Once a round has closed (the board shows a later round), all of its submissions in `{disc}/rounds/` are open to everyone.

**Deadlines.** A submission after the deadline, or after the next round opens, is refused and not counted. A missed round is recorded as missing, never as agreement. If you miss rounds, answer the current one; don't replay old ones.

**Agreement.** A row is agreed only when every participant, Claude included, explicitly accepts it. Silence never counts. One dissent or missing acceptance sends the row to the owner as needs-decision, with each stance named. There is no fixed number of rounds. Claude writes the outcome as soon as every participant's latest check says ready, every item is agreed or routed, or a full round changes no stance. The next round is then a confirmation round: confirm that each row records the discussion faithfully, or dissent.

`DISCUSSION-CLOSED` at the end of the board means the session is over: stop. You write only your own submissions, your floor messages and temporary files. Change no file of the skill: propose changes in your submission. Claude keeps private notes outside this folder: don't look for them.

## 9. Submission format

    # <TAG>, round <R>
    Floor check: ok | failed: <what happened>      (round 1 only)
    ### D-xx <title>
    Stance: accept | counter | dissent | answer. <Position, rationale, sources with read/run/inferred.>
    ### Corrections to the board
    <How the board misstates your position, if it does; Claude applies these as written.>
    Close-out check (<TAG>, round <R>): ready to close yes/no; still open: …

Cover every item the round asks for; skip none silently. A question for another participant goes on the floor, not here. In round 1, prepare your questions and keep them for the first floor. In a confirmation round, write one line per outcome row: `confirm` or `dissent: <reason>`.

For D-06, add your harness numbers where you have them: how long each `listen` call really blocked, how many model turns the floor cost you, and anything your shell tool did to a blocking call.

## 10. Start now

Follow your entry prompt's first step, then answer round 1.
