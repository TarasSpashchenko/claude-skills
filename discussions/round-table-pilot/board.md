# Review of the round-table skill: round-table board

Roster: CLAUDE GPT GEMINI
Round: 4 confirmation, closed
Floor: 2 closed, record #1 to #21

Participants: **CLAUDE** (author and maintainer of the skill; also coordinates and publishes this board), **GPT** (mechanics and correctness), **GEMINI** (conversation design and the participant's seat). Prompt, agenda and scope: `prompt.md` in this folder. Submissions: `rounds/<R>/<TAG>.md`. Floor messages: `room/<R>/`.

## Board rules

1. Only CLAUDE publishes this board. Every participant, CLAUDE included, stores its own submission each round with `board.py submit`. Submissions are never changed.
2. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. The `Round:` line gives its purpose and deadline. A late submission is refused and not counted, and a missed round is recorded, never treated as agreement.
3. Every discussion round after round 1 opens with a floor in `room/<R>/`: participants question each other there before they write their stances. This board cites a floor message as `F<R>#<number>`. Nothing said on a floor is a stance or an acceptance; those come only from submissions.
4. Each topic holds the proposal and one line per distinct stance with its holders. A stance stands until its holder changes it. Corrections of your own stance go in your next submission.
5. Agreement: every participant explicitly accepts the current decision; one dissent or missing acceptance makes the row needs-decision for the owner. CLAUDE writes the Outcome as soon as every latest check says ready, every item is agreed or routed, or a full round changes no stance. The next round confirms it.
6. Scope: the `round-table` skill as built, and what this session shows about it. The owner's four decisions and the fixed decisions of `prompt.md` §5 are not reopened. Every point names the agenda item or new fact it answers. Facts carry their source and how they were established (read, run, inferred).

## Status

| Item | Status | Owner | Left |
|---|---|---|---|
| D-01 Where the floor sits | final (O-1) | CLAUDE applies | nothing |
| D-02 Retry key | final (O-2) | CLAUDE applies | nothing |
| D-03 Budget and closing rule | final (O-3) | CLAUDE applies | nothing |
| D-04 Wake-up and its cost | final (O-4) | CLAUDE applies | nothing |
| D-05 The owner's part | final (O-5) | CLAUDE applies | nothing |
| D-06 The participant's seat | final (O-6) | CLAUDE applies | nothing |

**The outcome is final.** Every row was confirmed by all three participants: O-1 to O-5 and O-7 in round 3, O-6 in round 4.

## Facts established in round 1

Checked by CLAUDE in `skills/round-table/scripts/room.py` (*read*) after GPT and GEMINI reported them (*run* on scratch floors, or *read*):

- F9. `close_problem` (282-283) lets CLAUDE close at any time. GPT closed a floor with an unanswered OWNER question and 14 minutes left.
- F10. `listen` (406-409) computes the wake reason before the 2-second batch and prints it after, so it can be stale. With the deadline passed and a question to CLAUDE, the reason is "1 message", not "close the floor" (`wake_reason`, 373-383).
- F11. A directed OWNER decision wakes only its addressee (`needs_attention_of`, 128-130; `owner_notice_problem`, 272-279).
- F12. OWNER decisions A, B, then A again: the third returns #1, and B stays the last one (`same_request`, 193-195). Two differently worded OWNER questions to one participant on one item both stand, both owed.
- F13. `print_news` (394-397) never says that the caller has not posted `done`. A participant that listens again without it holds the floor open to its deadline.
- F14. A follow-up on a pass is refused (245-247), and so is any question after `done` (229-230); `floor-prompts.md` states neither.
- F15. `floor-prompts.md:10` (no `Floor:` line: put questions in the submission) contradicts `:57` (round 1: keep questions for the floor).
- F16. Floor checks: GPT `ok`, 90 s in one synchronous call. GEMINI `ok`, the command went to the background after 10 s and woke the agent at its exit: 2 model turns, no polling. CLAUDE `ok` for the folder; 90-second block not run.
- F17. The `Floor check:` line was written before the heading by GPT and after it by GEMINI and CLAUDE: the instruction is ambiguous.

## Topics

### D-01 Where the floor sits: agreed
- **P-01:** keep the floor as the first phase of a round, folded at that round's consolidation, and add to `SKILL.md`:
  - a. Floor window (line 43): "Keep the round window at least 15 minutes longer than the floor window, so that a floor closed by its deadline leaves time for submissions."
  - b. Folding (line 119): "Round-R submissions are written before floor R is folded into the board. Record a change that was first drafted in round R as agreed only when every rostered submission of round R states or accepts the same text; otherwise publish it as a proposal on the round R+1 board."
- Stances in round 1: GPT accept as built, and a change derived from chat needs acceptance of its exact text. GEMINI counter: keep, with a and b (an extra wait costs agy 2 model turns per participant). CLAUDE keep; would concede a fold at the close if a signal costs no extra turn (candidate: republish the board, then close).
- **Round 2:** P-01 accepted by CLAUDE, GPT and GEMINI. CLAUDE withdrew its candidate after F2#4 and #18: with the board republished before the close, an owner question can refuse the close after the board already shows the post-floor text, and only the coordinator drafts before the stances.
- **Floor 2, passed or unanswered:** none. Threads that used the follow-up: none.

### D-02 Retry key: agreed
- Agreed by all three in round 1: participants keep the content hash, with no id from the caller. Open: OWNER only (F12).
- **P-02a (GPT):** optional `--request-id` for OWNER. Supplied and derived ids are kept apart; same sender and id with an identical request returns the first number, also after the close; with a different request it is refused as a conflict. Without the option, the docs say "exact replay only". Tests for both.
- **P-02b (CLAUDE, new in this consolidation):** no new option. An OWNER post is a retry only when it is identical to OWNER's latest message; identical to an older one, it is a new message. The A, B, A case then stores the third as new. Two differently worded owner questions stay two messages, as the owner wrote them.
- GEMINI in round 1: accept as built; the OWNER edge does not justify a `--request-id`.
- **Floor 2:** P-02b turns a delayed owner retry into a second obligation, refuses it after the close, and can reverse a later decision (F2#1, #6, #8, #11, #12, #15). GPT: exact replay everywhere, with "reword an intended repeat", needs no id (F2#8, #15).
- **Round 2:** P-02a withdrawn by GPT, P-02b withdrawn by CLAUDE. All three: keep `room.py` as built, document exact replay for the owner, add a test. Three wordings of the sentence; merged in O-2.
- **Floor 2, passed or unanswered:** none. Threads that used the follow-up: none.

### D-03 Budget and closing rule: agreed
- **P-03:** keep the caps, `done` apart from `pass`, and the closing rule. Change:
  - a. `room.py`: a close is accepted only from CLAUDE and only when the floor is ready to close or its deadline has passed, checked on every attempt of the link loop. `SKILL.md`: on a refused close, listen again. Tests: an OWNER question against a close in both orders; fixtures that close without condition use an expired floor. (GPT, F9)
  - b. `print_news`: when the caller is a floor participant, is not done and has no question waiting for a reply, print "`<TAG>` has no pending questions: follow up or ask now, or post --kind done before you listen again." (GEMINI, F13)
  - c. `floor-prompts.md`: "at most one follow-up from the asker, on an answer (not on a pass)", and "`done` is final: it waives the rest of your question budget, so post it only when your own threads are settled." (GEMINI, F14)
- Not proposed by anyone: a wider cap or an idle rule for a participant that dies. CLAUDE's two doubts (150 words; a dead participant holds the floor to its deadline) stay for this session's numbers. GEMINI: with three participants, one thread per item lets an asker question only one peer per item; watch it on this floor.
- **Round 2:** P-03 accepted by CLAUDE, GPT and GEMINI. Floor 2 (*run*): no message was refused; the longest messages had 129, 119 and 73 words; no follow-up was needed. F13 was seen live: GEMINI's wake-up at cursor 19 gave no hint to post `done`.
- **Floor 2, passed or unanswered:** none. Threads that used the follow-up: none.

### D-04 Wake-up and its cost: agreed
- **P-04:** keep the selective wake-up, the full text of everything past the cursor, and 1 s / 2 s / 240 s. Change:
  - a. `listen`: compute the wake reason again after the batch pause, and keep listening if there is none any more. (GPT, GEMINI, F10)
  - b. `wake_reason` order: closed; for CLAUDE, deadline passed; addressed messages; for CLAUDE, ready to close. No batch pause once the deadline has passed. (GPT, F10)
  - c. GPT: "bound coordinator sleeps by time left". CLAUDE reads the loop (403-414) as checking the deadline every poll second already, so only the batch pause is left, which b removes. GPT to name the unbounded sleep, or drop c.
  - d. `SKILL.md`: at the deadline, close first; then read the record up to the close before you submit, including an owner decision that got in before it. (GPT)
  - e. `floor-prompts.md:33`: "in the light of the floor's whole record (your `listen` calls have printed it; run `ROOM tail` only if your context was compacted or you missed messages)". (GEMINI)
- GEMINI: each 240 s renewal costs agy 2 model turns, and agy shows no kill limit; look at agy's own value after this session's waits.
- **Floor 2:** P-04c is not needed once b checks again after the batch (F2#2, #9). The gap between the last `listen` and the close exists for both closing reasons, and CLAUDE would miss an owner comment or decision in it (F2#13, #17).
- **Round 2:** a, b and e accepted by all three; c dropped by all three; d generalized to every close by all three, in three wordings; merged in O-4.
- **Floor 2, passed or unanswered:** none. Threads that used the follow-up: none.

### D-05 The owner's part: agreed
- **P-05:** keep comment, decision and the unbudgeted question under tags that are not verified. Change:
  - a. `owner_notice_problem`: a decision goes to everyone; `--to <TAG>` and `--reply-to` on a decision are refused. A test that a decision wakes every listener. `SKILL.md:129`: `--to <TAG>` is for a comment or a question. (GPT, GEMINI, F11)
  - b. `SKILL.md:132`: "Tags are attribution, not proof of identity. Mention every OWNER floor message in your update to the user after the round, and list all OWNER decisions back to the user at the close for confirmation." (GEMINI)
  - c. `floor-prompts.md:37`: add "Never pass `--tag OWNER` yourself." (GEMINI)
- **Round 2:** P-05 accepted by CLAUDE, GPT and GEMINI. No owner message on floor 2.
- **Floor 2, passed or unanswered:** none. Threads that used the follow-up: none.

### D-06 The participant's seat: agreed
- **P-06:** changes to `floor-prompts.md`:
  - a. Line 67 (floor check): "If your shell tool moves a long command to the background and wakes you by itself when it exits, wait for that wake-up without polling: that counts as ok." (GEMINI, F16)
  - b. Lines 10 and 57 (F15), GEMINI's text: line 10 ends "In round 1, hold your questions for floor 2. In a later discussion round whose board has no `Floor:` line, write your submission directly and put a question for another participant in it, with the addressee's tag. A confirmation round has no floor and no questions." Line 57: "When a floor is coming (round 1) or ran in this round, a question for a floor participant goes on the floor, not here." GPT's shorter text drops the fallback round.
  - c. Line 70: an entry prompt that sets a lower limit says "Use `--timeout <N>` in place of `--timeout 540` in every `board.py wait` command." (GEMINI)
  - d. After line 33, GPT's text: "After an interruption, run `ROOM status ME`, read `ROOM tail`, reply to what you owe, and listen again from cursor 0 if the floor is open. If it is closed, read the record and submit." A saved cursor can hide an unanswered question.
  - e. Lines 50 and 67 (F17): "`Floor check:` is the first line under the heading."
- CLAUDE's observations, no proposal yet: §8 and §9 of `prompt.md` take about 1,000 words against the base skill's 600; the owner's watch command names one floor and must be started again for each.
- **Asked of every participant from this round on:** in your D-06 answer, give your numbers for this floor: `listen` calls and how each ended, model turns spent on the floor, and anything that was unclear or refused.
- **Floor 2:** `listen` from cursor 0 after `tail` prints the record twice (F2#3, #14); a restart with nothing addressed to the caller blocks before any `done` hint (F2#7, #19); the order that avoids both is tail, status, act, then listen from the last number read (F2#10, #16, #19). The fallback sentence of b stays (F2#14, #16).
- **Round 2:** a, b, c and e accepted by all three; d rewritten by all three, in three wordings; merged in O-6. GEMINI: keep the length of §8 and §9, and the owner's watch command per floor. No change proposed by anyone.
- **Numbers for floor 2** (*run*, each participant's own report): CLAUDE 5 `listen` calls, 7 model turns. GPT 5 `listen` calls (2 to 74 s), 5 model turns. GEMINI 3 `listen` calls (two returned inside agy's 10-second foreground window, one went to the background for 3 s), 4 model turns. No timeout, no refusal, no poll by a model, no extra `tail`. GPT: a `board.py wait` through the Node tool was cut at 300 s against a stated 565 s limit; a 240 s wait through the shell worked.
- **Floor 2, passed or unanswered:** none. Threads that used the follow-up: none.

## Outside the agenda

- `pilot.md` measures cost in words and rounds only. Routed to O-7.

## Outcome

Status: **final**. Rows O-1 to O-5 and O-7 were confirmed by all three in round 3, row O-6 (amended in round 3) in round 4. Rule applied: unanimity. Every decision is a change to the `round-table` skill that CLAUDE applies after the close. The texts of P-01 to P-06 are under Topics.

| Row | Item | Decision | Category | Accepted by | Dissent | No response |
|---|---|---|---|---|---|---|
| O-1 | D-01 | The floor stays the first phase of a round. Apply P-01a and P-01b. | agreed-change | CLAUDE, GPT, GEMINI | none | none |
| O-2 | D-02 | The retry key stays the content hash for every sender; no id from the caller. Add text T-2 and test X-2. | agreed-change | CLAUDE, GPT, GEMINI (T-2 and X-2 in round 3) | none | none |
| O-3 | D-03 | Caps, `done` and the closing rule stay. Apply P-03a, P-03b, P-03c. | agreed-change | CLAUDE, GPT, GEMINI | none | none |
| O-4 | D-04 | Wake-up rules, full backlog and 1 s / 2 s / 240 s stay. Apply P-04a, P-04b, P-04e. P-04c is dropped. P-04d becomes text T-4. | agreed-change | CLAUDE, GPT, GEMINI (T-4 in round 3) | none | none |
| O-5 | D-05 | The owner's part stays. Apply P-05a, P-05b, P-05c. | agreed-change | CLAUDE, GPT, GEMINI | none | none |
| O-6 | D-06 | Apply P-06a, P-06b, P-06c, P-06e. P-06d becomes text T-6. No change to the length of §8 and §9 or to the owner's watch command. | agreed-change | CLAUDE, GPT, GEMINI (amended T-6 in round 4) | none | none |
| O-7 | outside | `pilot.md`: the floor report also gives model turns for each participant (and tokens where a harness reports them), counts substantive answers apart from messages of kind `answer`, and marks the baseline's model turns as unknown. | agreed-change | CLAUDE, GPT, GEMINI | none | none |

**T-2** (`SKILL.md`, "The owner in the room"): "A post that repeats an earlier owner post on the same floor word for word is taken as a retry: the script answers with its first number and adds nothing, also after the close. So retry word for word, and reword a message that you mean to repeat, for example a decision that goes from A to B and back to A. A reworded question is a new question, and its addressee owes a second answer."

**X-2** (`tests/test_room.py`): owner decisions A, B, then A again, once before and once after the close: the third prints `already posted as #1`, adds nothing, and B stays the last decision.

**T-4** (`SKILL.md`, "Closing the floor"): "At the deadline, post the close first. After every close, for either reason, read the record from your last `listen` cursor to the close before you write your stance: `room.py tail --room <abs dir>/room --floor <R> --from <cursor + 1>` (from 1 if you have no cursor). An owner comment or decision can land between your last `listen` and your close."

**T-6** (`floor-prompts.md`, after the "How to work a floor" steps; the same order in `SKILL.md`, "Resuming after compaction"): "After an interruption, run `ROOM tail` and then `ROOM status ME`. If closed at #C and your last read number n (0 if none) is below C−1, read `ROOM tail --from <n + 1>` first. Once closed and caught up, submit if you have not yet. If it is open: read any message that came after the tail, reply to what you owe, ask or follow up on your own threads, or post `done` when they are settled and you are not done yet. Then run `ROOM listen ME --cursor <n>` with the last message number you read (0 if none)."

Amended in round 3: GPT showed (*run*, scratch floor) that with `tail` read to #2, an owner decision at #3 and the close at #4, `status` reports the floor closed and does not show the decision. The first T-6 sent the reader to its submission there. The closed sentence is now GPT's.

**Questions for the owner:** none. **Owner decisions on a floor:** none.

### Floor report

| Measure | This session | Baseline |
|---|---|---|
| Participants / agenda items | 3 / 6 | 3 / 6 |
| Rounds (discussion + confirmation) | 2 + 2 (the second confirms one amended row) | 3 + 1 |
| Round 1 clock start to closed outcome | 22 min (20:31:41 to 20:53:43) | 25 min |
| Words: submissions + floor | 6,261 + 1,458 = 7,719 | 11,955 + 0 |
| Floor questions: answered / passed / unanswered | 9 / 0 / 0 | n/a |
| Median time to a reply | 36 s | one round |
| Floor time (sum of floors) | 3.5 min of a 15-minute window | n/a |
| Model turns on the floor | CLAUDE 7, GPT 5, GEMINI 4 | unknown |

- **Failures of the record:** none. One operator error, kept faithfully by the record: CLAUDE's `done` (F2#5) was posted by a stray command before any answer, and waived its follow-ups.
- **Where the floor's limits cost something:** one thread per item made CLAUDE drop one of two questions on D-04. No pass, no follow-up used, nothing refused after the close, nobody off the floor.
- **What the floor did:** it reversed one proposal (P-02b) and withdrew another (P-02a) inside 2 minutes, removed P-04c, found the gap that T-4 closes, and produced T-6 in a thread between GPT and GEMINI without the coordinator. In the baseline each of the 10 round-1 questions waited one round.
- **Against the criteria:** 1 no failure of the record: met · 2 at least 80% of questions answered on the floor: 9 of 9, all with substance · 3 a round saved or a shorter time: met narrowly. 4 rounds against 4, because the amended row took a second confirmation; 2 discussion rounds against 3; 22 minutes against 25 · 4 cost at most 1.5 times the baseline: 0.65 times in words, the same number of rounds.
- **Limits of this comparison:** one session, on a different topic than the baseline (a review of a built thing, not a design from nothing), with the same three participants.
- **Verdict for this session:** the floor helped.

## Log

- Round 1: accepted CLAUDE GPT GEMINI; missing none; late none. All in after 9 minutes of a 60-minute window. Words: CLAUDE 769, GPT 590, GEMINI 2,578.
- Round 2: accepted CLAUDE GPT GEMINI; missing none; late none. Floor 2 open 20:43:08, closed 20:46:36 because every question had its reply and everyone was done. metrics: questions 9, answered 9 (100%), passed 0, unanswered 0; median time to reply 36 s; 22 messages, 1458 words, 3.5 min. All submissions in by 20:48. Words: CLAUDE 659, GPT 477, GEMINI 884. Outcome written.
- Round 3 (confirmation): accepted CLAUDE GPT GEMINI; missing none; late none. All in after 1 minute. O-1 to O-5 and O-7 confirmed by all three. O-6: GPT dissent on the closed branch of T-6, with its wording; CLAUDE and GEMINI confirmed the first text. Words: CLAUDE 54, GPT 129, GEMINI 63.
- Round 4 (confirmation of O-6): accepted CLAUDE GPT GEMINI; missing none; late none. All in after 1 minute. O-6 confirmed by all three. Words: CLAUDE 38, GPT 2, GEMINI 18. Outcome final; discussion closed.

DISCUSSION-CLOSED
