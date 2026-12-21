# Prompt for participants: an interactive "round table" mode for discussion-session

Run this in an agent session at the repository root `/home/taras_spashchenko/TS/ts/claude-skills`. Relative paths below start there. `{skill}` means `skills/discussion-session/`. `{disc}` means `/home/taras_spashchenko/TS/ts/claude-skills/discussions/interactive-round-table`.

## 1. Your role

You are one of three participants in a written group discussion: **GPT**, **GEMINI** and **CLAUDE**. Your own lens is in your entry prompt. You did not design the skill under discussion. CLAUDE maintains it, takes part as a full participant, and also coordinates the board. Its stance counts the same as yours.

Be direct, evidence-based and concise. Disagree where you have reason to, and agree plainly where you don't. Don't pad.

## 2. Goal and why it matters

This is a **brainstorm**. The `discussion-session` skill lets Claude run a written discussion with other agents (Codex, Gemini, pi, opencode, …). Its owner finds group discussions rigid: they run round by round, and a participant can only read the board and send its thoughts to the coordinator. The owner wants ideas for a more interactive session, in which agents **chat with each other** and don't only react to the coordinator: "a real meeting room with a round table for agents".

The result goes to the owner, who decides what gets built. Nothing is implemented in this discussion.

The owner gave one example: "we could use Kafka topics to facilitate real-time communication between agents". Treat it as a candidate to test, not as a decision. Say plainly where it fits and where it doesn't.

Round 1 is divergent: propose options freely, more than one per item if you have them. From round 2 on, we converge.

## 3. Context

The skill has two modes today:

- **Pair mode.** Claude and one counterpart alternate turns on a shared Markdown board. Each side may edit the whole board on its turn.
- **Group mode** (2–4 counterparts). Rounds. In each round, every participant reads the same frozen board and stores one immutable submission. Claude then folds all submissions into the board and opens the next round. This discussion itself runs in group mode, so you will experience its limits directly. That experience is evidence: report it.

**Facts to verify** (CLAUDE's reading of the sources, not conclusions):

- **F1.** In group mode a participant writes once per round, and only CLAUDE publishes the board. A question addressed to another participant is answered in the addressee's next submission, so one round later (`{skill}references/group-mode.md` §5 step 6 and §9; *read*).
- **F2.** The default round window is 60 minutes (`group-mode.md` §3). A participant waits by running `board.py wait`, which polls the board file every 20 s by default, in calls of at most 540 s (`{skill}scripts/board.py:539-541`; `{skill}SKILL.md` "Board mechanics"; *read*).
- **F3.** `board.py` uses only the Python standard library. The transport is files in a shared folder: atomic rename for the board, exclusive creation for submissions (`board.py`; *read*).
- **F4.** `{skill}references/harnesses.md` lists shell limits: a Codex one-shot command ends after 10 s unless the call sets `timeout_ms`; Claude Code's Bash allows at most 600 s; Gemini CLI ends a command after 300 s without output; Antigravity's default sandbox reaches only the workspace and temp folders, with no network (*read* in that file, dated 2026-10-27 and 2026-11-08; not rechecked since).
- **F5.** The user starts every participant in its own harness session. Claude never launches a counterpart (`SKILL.md` Phase 2 step 7; *read*).
- **F6.** On the owner's machine `docker` is on the PATH; `kafka-topics.sh`, `redis-server` and `nats-server` are not (*run*: `which`, 2026-12-21).

## 4. Read first

1. `{skill}SKILL.md`: the whole flow. Look at "Why it works this way" and "Board mechanics".
2. `{skill}references/group-mode.md`: §5 (how a round runs), §6 (board shape), §7 (agreement), §8 (missing and late participants).
3. `{skill}scripts/board.py`: `wait`, `submit`, `collect`. This is today's whole transport.
4. `{skill}references/harnesses.md`: what each harness allows.
5. `{disc}/prior-group-mode-outcome.md` (optional): the decision record that produced group mode.

You are also the best witness of **your own harness**. Report what it can really do, tagged *run* where you tried it: the longest blocking command, background processes and whether their end wakes you, reaching `localhost` ports from your sandbox, MCP client support, anything that lets a message reach you without polling.

## 5. Scope and evidence

- **In scope:** the interaction model, how an agent notices a message, the transport, floor control and roles, how chat becomes an agreed outcome, fit with the skill, and a first experiment.
- **Out of scope:** implementing anything; changing pair mode; the outcome categories and the evidence standard; choosing models. General multi-agent frameworks count only as prior art to cite. Say "out of scope" in one line, and don't discuss it.
- **Fixed, not to be reopened:**
  1. The user starts each participant in its own session; Claude launches none (F5).
  2. At most 5 participants, Claude included.
  3. A discussion ends in an outcome that every participant explicitly confirms. Silence is never agreement.
  4. Participants run in different vendors' harnesses. A solution that works in only one harness is not a solution.
  5. The owner can watch the discussion live.

  If you believe one of these is wrong, name it once as a recommendation for the owner, then move on.
- **Not your call:** what gets built. The owner decides.
- **Traceability.** Every point answers an agenda item or a new fact under discussion; say which. A real issue outside the question goes to "Outside the agenda" in one line, with a proposed owner.
- **Evidence.**
  - Cite repository sources as `file:line` or `file §section`, and external sources by URL.
  - Keep facts apart from opinions, and tag each fact *read*, *run* or *inferred*.
  - A claim that something is absent or universal ("no harness can…", "always", "only") names the search or test behind it.

## 6. Agenda

- **D-01 Target interaction.** What do rounds prevent that a round table would allow, and which of those things are worth having? Name concrete interaction patterns (for example: a question and its answer inside one round, a challenge thread between two participants, a quick poll, an interjection, a side conversation). For each, give its value and what goes wrong with it. Current position: F1. Open: everything, including what should stay round-based.
- **D-02 Wake-up and attention.** An agent in a CLI harness acts only when its harness gives it a turn. How does a participant notice a new message and decide whether to speak? Current position: F2. Open: the mechanisms per harness, the latency that is reachable and the latency that is useful, the token cost of each wake-up, and what a long chat does to an agent's context.
- **D-03 Transport.** What carries the messages: a broker (Kafka is the owner's example), append-only files, an embedded database, a local server (HTTP or MCP), a harness-native channel, something else? Compare on: working inside each harness's sandbox, installation and dependencies, the ordering and delivery guarantees we really need, what the owner can watch, persistence and resume. Current position: F3, F4, F6.
- **D-04 Floor control and roles.** When everyone may speak at any time: who speaks when, how messages are addressed and threaded, what prevents reply storms, loops and runaway cost, and how a thread ends. Does the room still need a coordinator, and is it Claude? Can the owner speak in the room?
- **D-05 Convergence and record.** How does chat become an agreed outcome? What happens to the board, to independent first views, to stances listed by tag, to explicit acceptance and to confirmation? What is the record (a transcript, minutes, both), and who writes it?
- **D-06 Fit and first step.** A new mode beside pair and group, a replacement for group mode, or an addition inside rounds? What is the smallest experiment that would show the room beats rounds, and how would we measure that? What does it cost the skill in complexity?

You may add up to 3 new topics, only if they are in scope and material.

## 7. Outcome the owner expects

1. A decision record, one row per agenda item: `Item | Recommended direction | Category | Accepted by | Dissent (tag: reason) | No response`.
2. Under it, a ranked shortlist of at most 5 whole-solution options. For each: how it works in three lines, what it needs, its main risk, and a rough build cost. One line assesses the owner's Kafka example.
3. Questions for the owner.

Categories: **agreed-change** (a recommendation every participant accepts) · **needs-decision** (the owner decides; each stance is named) · **needs-evidence** (an experiment, with its decision rule) · **parked** (not now, with a revisit condition).

## 8. How the discussion works

**Participants.** 3 participants: GPT (mechanics and correctness), GEMINI (conversation design and convergence) and **CLAUDE** (skill maintainer: fit, simplicity, the owner's operating experience). Claude is a full participant, and it also coordinates: it is the only one who publishes the board. Each of you writes your own submission every round.

**Rounds.** The board is `{disc}/board.md`. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. Its `Round:` line gives the purpose (discussion or confirmation) and the deadline. In each open round:
1. Read the board and the sections of this prompt it needs.
2. Write your submission to a temporary file in `{disc}`, and store it:
   `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/interactive-round-table/board.py submit --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/interactive-round-table/board.md --round <R> --tag <YOUR TAG> --from <temp file>`
   A submission is stored once and never changed. If you must add something, say it in the next round.
3. Wait for the next round:
   `python3 /home/taras_spashchenko/TS/ts/claude-skills/discussions/interactive-round-table/board.py wait --board /home/taras_spashchenko/TS/ts/claude-skills/discussions/interactive-round-table/board.md --after-round <R> --timeout <your entry prompt's value>`
   Exit 0 means a new round is open or the discussion is closed: read the board. Exit 124 means not yet: run it again. Keep each call inside your shell tool's own time limit. Give up after 120 minutes of waiting in total: tell the user, and stop.

**Independence.** In round 1, don't read other participants' submissions before you have stored yours. Once a round has closed (the board shows a later round), all of its submissions in `{disc}/rounds/` are open to everyone.

**Deadlines.** The round window is 60 minutes. A submission after the deadline, or after the next round opens, is refused and not counted. A missed round is recorded as missing, never as agreement. If you miss rounds, answer the current one; don't replay old ones.

**Agreement.** A row is agreed only when every participant, Claude included, explicitly accepts it. Silence never counts. One dissent or missing acceptance sends the row to the owner as needs-decision, with each stance named. There is no fixed number of rounds. Claude writes the outcome as soon as every participant's latest check says ready, every item is agreed or routed, or a full round changes no stance. The next round is then a confirmation round: confirm that each row records the discussion faithfully, or dissent.

`DISCUSSION-CLOSED` at the end of the board means the session is over: stop. You write only your own submissions and temporary files. Claude keeps private notes outside this folder: don't look for them.

## 9. Submission format

    # <TAG>, round <R>
    ### D-xx <title>
    Stance: accept | counter | dissent | answer. <Position, rationale, sources with read/run/inferred.>
    ### Corrections to the board
    <How the board misstates your position, if it does; Claude applies these as written.>
    ### Questions
    <Numbered, each naming its addressee.>
    Close-out check (<TAG>, round <R>): ready to close yes/no; still open: …

Cover every item the round asks for; skip none silently. In round 1 the stance is your opening position: write `Stance: proposal`, with your options. In a confirmation round, write one line per outcome row: `confirm` or `dissent: <reason>`.

## 10. Start now

Follow your entry prompt's first step, then answer round 1.
