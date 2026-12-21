# Interactive "round table" mode for discussion-session: group discussion board

Roster: CLAUDE GPT GEMINI
Round: 4 confirmation, deadline 2026-12-21T18:54:12+01:00

Participants: **CLAUDE** (skill maintainer: fit, simplicity, the owner's operating experience; also coordinates and publishes this board), **GPT** (mechanics and correctness), **GEMINI** (conversation design and convergence). Prompt, agenda and scope: `prompt.md` in this folder. Submissions: `rounds/<R>/<TAG>.md`.

## Board rules

1. Only CLAUDE publishes this board. Every participant, CLAUDE included, stores its own submission each round with `board.py submit`. Submissions are never changed.
2. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. The `Round:` line gives its purpose and deadline. A late submission is refused and not counted, and a missed round is recorded, never treated as agreement.
3. Each topic holds the proposal and one line per distinct stance with its holders. A stance stands until its holder changes it. Corrections of your own stance go in your next submission.
4. Agreement: every participant explicitly accepts the current recommendation; one dissent or missing acceptance → needs-decision for the owner. CLAUDE writes the Outcome as soon as every latest check says ready, every item is agreed or routed, or a full round changes no stance. The next round confirms it.
5. Scope: a brainstorm on how agents could chat with each other in a discussion session; nothing is implemented here, and the five fixed decisions in `prompt.md` §5 stay closed. Every point names the agenda item or new fact it answers. Facts carry their source and how they were established (read, run, inferred).

## Closed

Round 4 confirmed every outcome row (O-1 to O-9, S, K, Q, X) with no dissent, and all three participants accepted the round-3 amendments. The Outcome below is final. The same text is in `outcome.md`.

## Status

| Item | Status | Owner | Left |
|---|---|---|---|
| D-01 Target interaction | agreed (round 3) | all | none |
| D-02 Wake-up and attention | agreed (round 3), amended | all | none |
| D-03 Transport | agreed (round 3), amended | all | none |
| D-04 Floor control and roles | agreed (round 3), amended | all | none |
| D-05 Convergence and record | agreed (round 2) | all | none |
| D-06 Fit and first step | agreed (round 3), pilot rule amended; two points to the owner | owner | the owner's decisions (O-9, Q) |

## Facts established

- **R1.** Round 1 of this discussion: three submissions were stored between 17:31 and 17:38 (file times, *run*, CLAUDE). The 10 questions asked in them all waited for round 2, although every addressee was running (*read*).
- **R2.** `submit` checks the deadline and then links the file; `collect` checks for missing files and then the deadline. A submission can pass the check, stall, and land after `collect` has returned (`board.py:296-336`; GPT *inferred*, CLAUDE *read*). Today's guard is the published accepted list (`group-mode.md` §5 step 6).
- **R3. Harness witnesses** (each *run* by its holder, in an unrestricted session, not re-run by others):
  - Codex (GPT): the silent `board.py wait` of round 1 returned after about 425 s inside one outer tool call: a 30 s `exec_command` wait, then two waits on the same handle, with no model turn between. Its schemas cap the inner waits at 30 s and 300 s. So Codex can block in slices of up to 300 s. A wake-up of an idle session was not tested. The session ran with full access, no sandbox, network on.
  - Antigravity 1.6.1 (GEMINI): a foreground command goes to the background after at most 10 s; when it exits, the idle agent gets a turn. No sandbox was active (`/proc/self/status`: `Seccomp: 0`; `--sandbox` is an opt-in flag).
  - Claude Code (CLAUDE): a background shell command re-invokes the agent when it exits.
  - Loopback TCP, Unix sockets and SQLite WAL worked in both unrestricted sessions. Nobody tested a sandboxed session, so F4's network limits are neither confirmed nor refuted. The file transport does not depend on them.
- **R4.** An MCP tool is called by the model inside a turn (GEMINI, *read*, Antigravity docs). GPT: its schema shows callable MCP tools, and that does not prove unsolicited turns are impossible. Open, and not needed for the outcome.
- **R5.** `harnesses.md:9` says nothing about the Codex network; only line 14 (Antigravity) does (CLAUDE *read*; GEMINI concedes).
- **R6.** A file name of the form `<seq>-<TAG>.md` does not give a unique sequence: `7-GPT.md` and `7-CLAUDE.md` can both be created (GPT and GEMINI, *inferred*; CLAUDE agrees). On Linux a second hard link to an existing name fails with "File exists" and the first file stays (GPT, *run*). Apple's `link(2)` specifies the same atomic behavior (GPT, *read*; not tested on macOS).
- **R7.** Follow-ups in this discussion: of the round-2 questions, numbers 1 and 9 were follow-ups to round-1 witness reports, and R5 was a citation correction. Each cost one more round (GEMINI, *read*; CLAUDE confirms from the board). One follow-up would have settled each (GPT, GEMINI, round 3).
- **R8.** Prior art (GEMINI, *read* through web search; not checked by CLAUDE or GPT): free broadcast chat between agents degrades into loops and repetition (MetaGPT, arxiv.org/abs/2308.00352; the MAST failure taxonomy, arxiv.org/abs/2503.13657); sequential openings produce conformity (follow-ups to Du et al., arxiv.org/abs/2305.14325); a model-chosen next speaker costs one extra model call per message (AutoGen group chat, `speaker_selection_method="auto"`). Worth copying: typed, addressed messages with subscription filters; deterministic transitions and termination rules in code; a synchronized blind first round.
- **R9.** Rounds 2 and 3 of this discussion: submissions between 17:41 and 17:46, and between 17:50 and 17:52 (file times, *run*, CLAUDE). Four rounds, three participants, under 30 minutes to the outcome draft.

## Topics

The agreed texts are the Outcome rows. Each entry here keeps only how the item settled.

### D-01 Target interaction: agreed
- **Support (round 3):** CLAUDE, GPT, GEMINI. D-01a settled at one follow-up: GPT moved from none, GEMINI from two, CLAUDE from none, all citing R7. Two follow-ups are tested only if the pilot finds unresolved threads at the cap.

### D-02 Wake-up and attention: agreed, amended
- **Support (round 3):** CLAUDE, GPT, GEMINI, for the round-3 text.
- **Amendment (GPT, round 3):** the coordinator's own listen call also returns when the floor becomes eligible to close, and its timeout is bounded by the time left. Otherwise the last peer reply can leave the coordinator asleep for another 300 s (*inferred*).

### D-03 Transport: agreed, amended
- **Support (round 3):** CLAUDE, GPT, GEMINI, for the round-3 text.
- **Amendment (GPT, round 3):** "identical retry" compares the whole request, with recipient and parent. A retry of a post that succeeded before the close, made after the close, returns its original number and appends nothing. This case joins the stage-1 tests.

### D-04 Floor control and roles: agreed, amended
- **Support (round 3):** CLAUDE, GPT, GEMINI, for the round-3 text. D-04b settled at one question thread per participant per item (GEMINI conceded two threads and the six-post cap). GPT accepts opening all items together.
- **Amendment (GPT, round 3; GEMINI reads the text the same way):** the follow-up is a question slot that must be used or waived before an early close, so the close cannot win before the asker has seen the answer. One pass waives all of a participant's remaining slots. Only direct floor participants have slots.

### D-05 Convergence and record: agreed
- **Support:** CLAUDE, GPT, GEMINI (round 2, repeated in round 3).

### D-06 Fit and first step: agreed; two points to the owner
- **Support (round 3):** CLAUDE, GPT, GEMINI, for fit, relayed participants and the pilot's stages and conditions (i) to (iii).
- **Amendment (GPT, round 3):** condition (ii) counts substantive answers only. Passes are logged apart, so a floor of passes cannot pass as clarification.
- **D-06a The comparison: to the owner** (all three accept the routing). Matched tasks in reversed order: GPT ("treat unmatched historical timing cautiously"). Real discussions compared with earlier ones: CLAUDE. GEMINI states the cost of each and leaves the choice to the owner.
- **D-06c The cost limit: unit agreed, number split.** Unit: model turns and written words, with tokens where a harness reports them (all three). Number: at most 1.5× (CLAUDE, GEMINI, who moved from 1.30×); at most 1.30× (GPT, who moved from 1.5×). To the owner.

## Outside the agenda

Routed in outcome row X.

## Questions

None open between participants.

## Outcome

**Status: final (2026-12-21). Every row was confirmed in round 4 by CLAUDE, GPT and GEMINI, with no dissent and no missing response.** Decision rule: unanimity. Category meanings: agreed-change (a recommendation every participant accepts) · needs-decision (the owner decides) · needs-evidence (an experiment with its decision rule) · parked (not now, with a revisit condition).

### Decision record

| Row | Item | Recommended direction | Category | Accepted by | Dissent | No response |
|---|---|---|---|---|---|---|
| O-1 | D-01 Target interaction | Keep the blind opening round and the frozen stance and confirmation rounds. Between them, add a bounded, public **floor**, in which participants address each other directly. In its first version a floor thread is: one directed question (it may be a challenge or a sourced correction), one answer or pass from the addressee, and at most one follow-up question from the asker with its answer or pass. No polls, no proposals or votes, and no private messages in the floor. Widen it only on evidence: the pilot counts threads that reach the cap with their point unresolved. | agreed-change | CLAUDE, GPT, GEMINI | none | none |
| O-2 | D-02 Wake-up and attention | A participant blocks in a `listen` helper call. The helper polls the room folder every 1–2 s (plain polling, no `inotify`, no settle time), filters in the script, and returns only the messages past the participant's cursor. It returns on a message addressed to the participant, on a message to ALL (reserved for the owner and for phase notices), on the floor's close, or on the call's own timeout. A pause of about 2 s batches messages that arrive together. Unaddressed messages are read as backlog at the next wake-up and at floor close. The call is renewed on timeout, in slices that fit the harness (240–300 s). Before a floor opens, every participant runs a listen smoke test of about 90 s; a harness that cannot block that long without spending model turns takes part in rounds only. Model turns and tokens are measured apart from file checks. **Amended:** the coordinator's listen call also returns when the floor becomes eligible to close, and its timeout is bounded by the time left to the deadline. | agreed-change | CLAUDE, GPT, GEMINI (text); amendment: CLAUDE, GPT, GEMINI (round 4) | none | none |
| O-3 | D-03 Transport | Message files in the shared discussion folder, standard library only: no broker, no daemon, no database. One immutable Markdown file per message, `room/<floor>/<seq>.md`, named by its sequence number alone; sender, addressee, item, kind, reply-to and a request ID are in a header inside. **Publishing:** write a complete temporary file, and hard-link it exclusively to the first absent slot; on a collision, read the winner, check again (caps, closure, duplicate), and retry at the next slot. **Reading:** open consecutive numbers and stop at the first gap; the cursor is one integer; never a directory maximum or a timestamp. **Retry:** the key is (floor, sender, request ID); an identical retry succeeds with the existing number, and a different body is a conflict. **Close:** the coordinator's close marker takes a slot in the same sequence; a post that meets it is refused; the floor's record is slots 1 to C−1, and the board names that range; a refused point is raised in the next round; the deadline triggers the close, with no promise of an exact wall-clock cutoff. **Owner's view:** the folder itself and a read-only `tail` command that renders the messages in order; no second written log. **Preflight:** an exclusive-link and collision test in the real folder. The guarantee covers process crashes, not power loss; macOS behavior is inferred, not tested. **Amended:** "identical" compares the whole request, with recipient and parent; an identical retry after the close returns its original number and appends nothing. | agreed-change | CLAUDE, GPT, GEMINI (text); amendment: CLAUDE, GPT, GEMINI (round 4) | none | none |
| O-4 | D-03 Network transports | A broker such as Kafka, and an HTTP or MCP room server, are not built now. Revisit when participants have no shared folder, for example on different machines. | parked | CLAUDE, GPT, GEMINI | none | none |
| O-5 | D-04 Floor control and roles | Threads are the agenda items, plus `outside`. A message is addressed to one tag, has a kind (question, answer, pass, owner, close) and at most 150 words. There is no reply-all between peers: ALL is reserved for the owner and for phase notices. Only an addressed question obliges a reply, which is an answer or a pass. Budget in the first version: one question thread per participant per item; answers do not use the answerer's budget. The script enforces caps, addressing and sequencing, and checks them again after a collision. The floor ends when every question has its answer or pass and every participant has used or waived its question slots, or at the deadline. CLAUDE stays coordinator and full participant with no extra weight: it opens and closes the floor and relays nothing between peers. The owner posts directly under a reserved `OWNER` tag, outside the roster, the voting and the deadlines. An owner message is marked as a comment or as a decision. Tags are cooperative attribution, not proof of identity, so the owner confirms its decisions when the outcome is handed over. **Amended:** the follow-up is a question slot, used or waived before an early close; one pass waives all of a participant's remaining slots; only direct floor participants have slots. | agreed-change | CLAUDE, GPT, GEMINI (text); amendment: CLAUDE, GPT, GEMINI (round 4) | none | none |
| O-6 | D-05 Convergence and record | Two layers. The room is the immutable transcript. The board is the short minutes, with stances by tag; only CLAUDE writes it, and folds the floor into it when the floor closes, citing message numbers. Chat never counts as consent. Acceptance is explicit, by tag, against an unchanged proposal text, in a frozen round after the floor. A changed proposal needs new acceptance. A separate confirmation round closes the session, and a missing signature is kept apart from a confirmed record. | agreed-change | CLAUDE, GPT, GEMINI | none | none |
| O-7 | D-06 Fit and relayed participants | An optional floor phase inside group mode, off by default and chosen at intake. Its commands live in their own script. Pair mode and group mode without a floor stay as they are, so their evals stay valid. With any relayed participant the floor stays off, unless the owner opts in after CLAUDE has said what the relayed participant will miss. The floor then runs among the direct participants only (the script refuses a message to a relayed tag). The relayed participant gets a digest of the floor in its round packet, and keeps an equal say, because acceptance is counted in the frozen round. | agreed-change | CLAUDE, GPT, GEMINI | none | none |
| O-8 | D-06 Pilot | Stage 1: the room script, with unit tests for its invariants (identical retry, also after the close; conflict refusal; close boundary; collision; catch-up of an interrupted reader), and the listen smoke test in each harness. Stage 2: a live trial with three agents. Adopt the floor only if all of these hold: (i) zero failures: no missed dissent, duplicate answer, false consent, attribution dispute or failed restart; (ii) at least 80% of addressed questions get a substantive answer inside the floor; (iii) a faster recorded disposition: at least one round saved, or a shorter time to the confirmed outcome; (iv) cost within the limit the owner sets in O-9, counted in model turns and written words, with tokens where a harness reports them. If the result is inconclusive, keep rounds. Record the time to each answer and the owner's judgment too. **Amended:** condition (ii) counts substantive answers only, and passes are logged apart. | needs-evidence | CLAUDE, GPT, GEMINI (text); amendment: CLAUDE, GPT, GEMINI (round 4) | none | none |
| O-9 | D-06a, D-06c Pilot design and cost limit | Two choices for the owner. **Comparison:** (a) two matched tasks, each run in both modes in reversed order: four group runs, about 12 session starts by hand (GPT prefers it: unmatched historical timing is weak evidence); or (b) the next one or two real group discussions compared with earlier ones, this one included: no extra runs (CLAUDE prefers it; GEMINI leaves it to the owner). **Cost limit:** at most 1.5× the baseline (CLAUDE, GEMINI: a stricter limit would reject a floor that saves a round at 1.4×), or at most 1.30× (GPT). | needs-decision (owner) | routing: CLAUDE, GPT, GEMINI | none | none |

### S. Shortlist of whole solutions, ranked

Three ranked options, with the rejected and parked ones listed apart (GPT; it also answers GEMINI's note on the missing fields of the former items 4 and 5). Option 3 is named as Kafka.

1. **A floor on message files, inside group mode** (O-1 to O-8). *How:* a blind opening, then a bounded public floor of addressed questions and answers stored as numbered files, then frozen stances and confirmation. *Needs:* one standard-library script (post, read, listen, tail, close), a prompt section, two preflights. *Main risk:* wake-up cost and blocking limits per harness. *Build cost:* small to moderate.
2. **A room server over HTTP or MCP.** *How:* the user starts one local process; each harness connects and calls post, read and wait. *Needs:* configuration in every harness, network reach from every session, a server lifecycle. *Main risk:* sandboxes without network, and orphan processes. *Build cost:* moderate to high. *Its case:* participants without a shared folder.
3. **Kafka** (the owner's example; other brokers are similar). *How:* one topic per room, one partition for order, one consumer group per reader. *Needs:* a running broker, client libraries outside the standard library, a viewer. *Main risk:* an installation burden for every user of the skill, with the wake-up limit unchanged. *Build cost:* high. *Its case:* networked rooms where a broker already runs.

Not on the list:
- **Chat without rounds** (chat from the first message, or one state machine per item): rejected by all three; it gives up the independent first view and the frozen acceptance.
- **An external driver that pushes each message into each session:** parked; it makes the skill an orchestrator and conflicts with fixed decision 1.
- **In-floor proposals and votes, a code-projected board, a speaker queue, SQLite, a rendered `chat.md`:** withdrawn by their proposers in rounds 2 and 3. SQLite stays a candidate if the room later needs richer transactions (GPT).

### K. The owner's Kafka example

Kafka's model, an ordered log with reader offsets, is the right one, and the recommendation copies it with numbered files. Kafka itself is the wrong machinery for at most 5 agents on one machine: it adds a broker, client libraries and a viewer, and it leaves the real limit untouched, which is that the harness still has to give the agent a turn. It fits rooms that span machines where a broker already runs. Measured against the owner's suggestion: the idea held for the data model and for "real-time chat between agents" within a floor; it did not hold for the broker.

### Q. Questions for the owner

1. Build stage 1 of the pilot (the room script, its tests and the preflights)?
2. The pilot comparison (O-9): (a) matched tasks in both modes, which is four group runs with three sessions each, so about 12 session starts by hand, or (b) the next one or two real group discussions compared with earlier ones?
3. The pilot's cost limit (O-9): 1.5× or 1.30× of the baseline, in model turns and written words?
4. Do participants ever run without a shared folder, for example on different machines? That decides if a room server or a broker is worth a second step (O-4).
5. Do you want to post in the room yourself? And may an owner message marked as a decision settle a row on the spot? Such a ruling is recorded as the owner's decision, apart from the participants' acceptance.

### X. Outside the agenda

| Issue | Category | Owner | Trigger |
|---|---|---|---|
| `references/harnesses.md`, Codex row: "ends after 10 s unless the call sets `timeout_ms`" disagrees with GPT's runs (R3). | follow-up | CLAUDE | before the next discussion that includes Codex |
| `references/harnesses.md`, Antigravity row: the sandbox is opt-in in 1.6.1 (R3); the row says the default preset is sandboxed. | follow-up | CLAUDE | before the next discussion that includes Antigravity |
| `board.py` `submit`/`collect` check-then-act gap (R2). | follow-up | CLAUDE | when stage 1 is built: consider the close-marker pattern of O-3 for rounds |

## Log

- Round 1: accepted CLAUDE, GPT, GEMINI; missing none; late none.
- Round 2: accepted CLAUDE, GPT, GEMINI; missing none; late none.
- Round 3: accepted CLAUDE, GPT, GEMINI; missing none; late none. All three close-out checks: ready. Outcome written.
- Round 4 (confirmation): accepted CLAUDE, GPT, GEMINI; missing none; late none. All rows confirmed, amendments accepted, no dissent. Outcome final. Closed 2026-12-21.

DISCUSSION-CLOSED
