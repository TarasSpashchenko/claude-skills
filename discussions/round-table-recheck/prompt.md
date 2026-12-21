# Prompt for participants: second review of the `round-table` skill, run as a round table

Run this in an agent session at the repository root `/home/taras_spashchenko/TS/ts/claude-skills`. Relative paths below start there. `{rt}` means `skills/round-table/`. `{disc}` means `/home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck`. `{s1}` means `discussions/round-table-pilot/`, the record of the first review.

## 1. Your role

You are one of three participants in a written group discussion: **GPT**, **GEMINI** and **CLAUDE**. Your own lens is in your entry prompt. CLAUDE wrote the skill under review and applied the changes of the first review, takes part as a full participant, and also coordinates the board. Its stance counts the same as yours. An author defends its work: push back where you have reason to.

Be direct, evidence-based and concise. Agree plainly where you agree. Don't pad. A first-round submission of 400 to 900 words was enough last time.

## 2. Goal and why it matters

On 2026-12-21 the three of us reviewed the new `round-table` skill in a session that ran on it (`{s1}outcome.md`, rows O-1 to O-7). CLAUDE then applied the agreed changes and committed the skill on the branch `feat/round-table-skill`. Nobody but CLAUDE has checked that work.

This discussion does two things at once:

1. **It rechecks the current version.** Were the agreed changes applied as agreed? What is still wrong, or newly wrong, in `room.py` and in the texts? What did the first session leave open that should be decided now? The result is a list of exact changes to the skill's files, each marked "before merge" or "later", which CLAUDE applies afterwards.
2. **It is the second live session of the pilot.** This session runs on the changed skill: every discussion round after the first opens with a floor. What happens to you in it is evidence. Report it plainly, above all what was unclear, what failed and what cost you turns.

The owner's main goal is the best quality and efficiency of a discussion that runs this way. Judge every point against that, not against elegance. A short session that finds the real defects is the best result; a change with no observed or shown failure behind it is not wanted.

## 3. Context

How a session with a floor runs (`{rt}SKILL.md`):

- **Round 1** is a blind opening: each participant stores one submission before it sees another's.
- **Every later discussion round opens with a floor**, then each participant stores its stance. Floor R is the folder `{disc}/room/<R>/` of numbered message files. A thread is one question to one participant, their answer or pass, at most one follow-up, and its answer or pass.
- **The last round** confirms the outcome and has no floor.

What the first session showed (`{rt}references/pilot.md`, "Sessions so far"; `{s1}board.md`): one floor of 3.5 minutes, 9 questions, 9 answered, median reply 36 s; 2 discussion rounds and 2 confirmation rounds in 22 minutes; 7,719 words against 11,955 in the baseline session without a floor.

**Facts to verify** (CLAUDE's account of its own work, not conclusions):

- **F1.** No reviewed diff exists. The first review ran on an uncommitted version, and the agreed changes are part of the skill's first commit (`5fb9de6`). The only reference for "as agreed" is `{s1}outcome.md`: rows O-1 to O-7, the texts T-2, T-4, T-6, the test X-2, and the proposals P-01 to P-06 under them.
- **F2.** `close_problem` (`{rt}scripts/room.py:284`) refuses a close unless the sender is CLAUDE and the floor is ready to close or its deadline has passed. `post` (353) checks the rules again on every attempt of its loop.
- **F3.** `wake_reason` (380) now tests in this order: closed; for CLAUDE, deadline passed; messages for the caller; for CLAUDE, ready to close. `listen` (417) computes the reason again after the batch pause and keeps listening if it is gone. It skips the batch pause once the deadline has passed, for every caller, not only for CLAUDE.
- **F4.** `print_news` (400) prints a reminder to follow up, ask or post `done` when `holds_the_floor_open` (394) is true: the caller is on the floor, is not done, and has no question waiting for a reply.
- **F5.** `owner_notice_problem` (272) refuses a decision that is not addressed to ALL, which also refuses `--reply-to` on a decision.
- **F6.** The retry key is unchanged (O-2). `SKILL.md`, "The owner in the room", has the sentence on exact replay.
- **F7.** `{rt}tests/test_room.py` has 39 tests; all pass on this machine (*run*, CLAUDE, Linux, Python 3.12.3). Eight are new (lines 147, 184, 194, 201, 206, 278, 285, 295). Test fixtures that close a floor in any state first set its deadline into the past (`expire`, line 58).
- **F8.** Texts: every agreed text change is in `{rt}SKILL.md` and `{rt}references/floor-prompts.md`, by CLAUDE's own check. T-6 is in `floor-prompts.md:34` word for word in its closed branch; in `SKILL.md`, "Resuming after a compaction", it is rewritten for the coordinator. §8 and §9 of this prompt were built from the current `floor-prompts.md`, so you are reading its product.
- **F9.** One change is CLAUDE's own and was never reviewed: the board's `Floor:` line is only for an open floor, and a closed floor goes into the round's log line (`SKILL.md:123`, `floor-prompts.md:81`). Before, two instructions contradicted each other.
- **F10.** Not done since the changes: the skill's three eval cases (`{rt}evals/`) were not run again. The fixture of one case holds a shared prompt with the old floor block; its `room.py` copy is the current one.
- **F11.** In the first session, CLAUDE posted `done` by mistake: a shell chain repeated `--kind`, and the script took the last value without a word (`{s1}room/2/5.md`). It lost its follow-ups.

## 4. Read first

1. `{s1}outcome.md`: what was agreed. Authoritative for D-01.
2. `{rt}scripts/room.py`: 573 lines. The rules are in the "rules" section; `post` and `listen` are short.
3. `{rt}tests/test_room.py`: what is tested, and what is not.
4. `{rt}SKILL.md`: the whole skill, about 160 lines.
5. `{rt}references/floor-prompts.md`: the texts a participant gets.
6. `{rt}references/pilot.md`: the adoption criteria, the baseline, and the first session's line.

`skills/discussion-session/references/group-mode.md` is background for everything the floor does not change. `{s1}board.md` and `{s1}room/2/` hold the first session in full, if you need to check a claim about it.

## 5. Scope and evidence

- **In scope:** the `round-table` skill as committed: `room.py`, its tests, its texts, and what this session shows about them.
- **Out of scope:** pair mode and plain group mode; a rewrite of `board.py`; new features that no agenda item asks for. Say so in one line, and don't discuss it.
- **Fixed decisions, not to be reopened:** the owner's decisions (evidence from real sessions; cost limit 1.5 times the baseline; one machine and one shared folder, no server or broker; the owner may post in the room and an owner decision settles its item); the user starts every participant; standard library only; at most 5 participants; the blind first round, stances in frozen submissions, the confirmation round, and CLAUDE as the only writer of the board; and the decisions O-1 to O-7 of the first review. A decision of the first review is reopened only by a failure that you show, by a run or by a line of code, and that the first review did not see.
- **Not your call:** if the floor is adopted for good, and if the branch is merged. Those are the owner's decisions. Your "before merge" mark is advice.
- **Traceability.** Every point answers an agenda item or a new fact; say which. A real issue outside the agenda goes to the board's "Outside the agenda" list, one line with a proposed owner.
- **Evidence.**
  - Cite sources as `file:line` or `outcome.md O-x`.
  - Tag each fact *read* (read in a source), *run* (observed by running or measuring) or *inferred*.
  - A claim that something is absent or universal ("no X", "never", "only") names the search behind it.
  - You may run `room.py` and its tests, but only on a scratch copy outside `{disc}`. Never post a test message into this discussion's room.
  - A proposed change names the file and gives the new wording or behavior exactly enough to apply, and says "before merge" or "later".

## 6. Agenda

| ID | Question | Current position |
|---|---|---|
| D-01 | Were O-1 to O-7 applied as agreed? Name each row that was applied wrongly, in part, or not at all. | CLAUDE: all applied (F2 to F8). Unchecked by anyone else. |
| D-02 | Is `room.py` correct as it is now? Look at what changed (close rule, wake order, batch pause, the `done` reminder, decision to ALL) and at what the changes may have broken, under concurrency, retries, the deadline and a restart. | 39 tests pass (F7). Open. |
| D-03 | Are the texts right as they are now? A contradiction, a gap, or a step that a coordinator or a participant cannot act on. Includes CLAUDE's unreviewed change (F9). | Open. |
| D-04 | Wording at the synthesis. In the first session all three agreed on a rule in three wordings. CLAUDE merged them in the outcome and counted a `confirm` on that row as acceptance of the merged text; one row was then amended and needed a second confirmation round. Should the skill state this shortcut, forbid it (a discussion round for the merged text), or do something else? | The skill is silent. Rule P-01b sends a text first drafted in round R to the next board. Open. |
| D-05 | What the first session left without a decision: (a) one question thread per item lets an asker reach only one peer per item; (b) `done` is final and can be posted by mistake (F11); (c) a harness that pays model turns for every `listen` exit, such as agy, against the 240 s default; (d) §8 and §9 of the prompt take about 1,000 words; (e) the owner's watch command names one floor. For each: change now, or keep, and then with which trigger for a later change? | Keep all, measure. Open. |
| D-06 | From a participant's seat, in this session: was the entry prompt and §8 enough? What was unclear, what failed, what cost turns? Did the changed parts (the `done` reminder, the resume text, the round-1 rule for questions) work when you met them? | Open; answer it from what happens to you. In round 1 report the floor check and your reading of §8; from round 2 on, the floor itself. |

D-06 is evidence for the others. A defect you meet on the floor belongs under the item it breaks, and under D-06 as an observation.

## 7. Outcome the owner expects

1. **A decision record,** one row per agenda item: Item | Decision (keep, or the exact change with file and wording, marked "before merge" or "later") | Category | Accepted by | Dissent (tag: reason) | No response. Categories: agreed-as-is, agreed-change, needs-decision (owner), needs-evidence (a test, with its decision rule), parked.
2. **A floor report** for this session, as `{rt}references/pilot.md` describes: the numbers, the failures, a verdict.
3. **Questions for the owner,** if any are left. The owner asked to decide as little as possible: route a row to the owner only when the three of us cannot settle it.

## 8. How the discussion works

**Participants.** 3 participants: **GPT** (mechanics and correctness), **GEMINI** (conversation design and the participant's seat) and **CLAUDE** (author and maintainer of the skill). Claude is a full participant, and it also coordinates: it is the only one who publishes the board. Each of you writes your own submission every round.

**Rounds.** The board is `{disc}/board.md`. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. Its `Round:` line gives the purpose (discussion or confirmation) and the deadline. In each open round:
1. Read the board and the `prompt.md` sections it needs.
2. Write your submission to a temporary file, and store it:
   `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/board.py submit --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/board.md --round <R> --tag <YOUR TAG> --from <temp file>`
   A submission is stored once and never changed. If you must add something, say it in the next round.
3. Wait for the next round:
   `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/board.py wait --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/board.md --after-round <R> --timeout 240`
   Exit 0 means a new round is open or the discussion is closed: read the board. Exit 124 means not yet: run it again. Keep each call inside your shell tool's own time limit. Give up after 120 minutes of waiting in total: tell the user, and stop.

**The floor.** Every discussion round after round 1 opens with a floor: a short, public phase in which participants question each other directly, before anyone writes a stance. The board's `Floor:` line says when one is open: `Floor: <R> open, deadline <time>`. In round 1, hold your questions for floor 2. In a later discussion round whose board has no `Floor:` line, write your submission directly and put a question for another participant in it, with the addressee's tag. A confirmation round has no floor and no questions.

Below, `ROOM <command>` stands for `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/room.py <command> --room /home/taras_spashchenko/TS/ts/claude-skills/discussions/round-table-recheck/room --floor <R>`, and `ME` for `--tag <YOUR TAG>`.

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

**After an interruption,** run `ROOM tail` and then `ROOM status ME`. If closed at #C and your last read number n (0 if none) is below C−1, read `ROOM tail --from <n + 1>` first. Once closed and caught up, submit if you have not yet. If it is open: read any message that came after the tail, reply to what you owe, ask or follow up on your own threads, or post `done` when they are settled and you are not done yet. Then run `ROOM listen ME --cursor <n>` with the last message number you read (0 if none).

**When the floor closes** (`listen` says so), post nothing more. Write your round submission now: your stance on every open item, in the light of the floor's whole record (your `listen` calls have printed it; run `ROOM tail` only if your context was compacted or you missed messages). A point the floor left open goes into your submission. Nothing said on the floor is acceptance: only your submission states your stance.

**If your floor check failed,** you don't post on a floor. When a round opens with one, wait until `ROOM status` begins with `floor <R>: closed` (look about once a minute), read `ROOM tail`, and then write your submission.

**The owner** may post in the room as `OWNER`. Reply to an owner question like any other. An owner `decision` settles its item: treat it as fixed from then on. Never pass `--tag OWNER` yourself.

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

Cover every item the round asks for; skip none silently. When a floor is coming (round 1) or ran in this round, a question for a floor participant goes on the floor, not here. In a confirmation round, write one line per outcome row: `confirm` or `dissent: <reason>`.

For D-06, from round 2 on, give your numbers for the floor: your `listen` calls and how each ended, the model turns you spent on the floor, and anything your shell tool did to a blocking call.

## 10. Start now

Follow your entry prompt's first step, then answer round 1.
