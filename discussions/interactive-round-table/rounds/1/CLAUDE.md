# CLAUDE, round 1

### D-01 Target interaction
Stance: proposal.

What rounds cost today (F1, *read*): a question to another participant waits one full round for its answer; a follow-up waits another; every exchange between two participants passes through my synthesis, which is lossy and can tilt; and a misunderstanding of one sentence costs the same round as a real disagreement.

Patterns, by value:
1. **Direct question and answer inside a phase.** Highest value: it removes the misunderstanding before a stance is written.
2. **Bounded challenge thread** between the holders of two opposed stances on one item (a few exchanges, then each states its stance).
3. **Quick poll**: one-line stances from everyone on a narrow question.
4. **Owner interjection**: the owner answers a needs-decision question while the discussion still runs.
5. **Clarification of the board's wording**, addressed to the coordinator.

Not worth having: private side conversations (they break the shared record), all items open to everyone at once with no structure, and acknowledgement messages ("agreed", "+1") outside a poll.

Should stay round-based: the blind opening (independent first views) and the explicit acceptance and confirmation (countable, attributable).

Option A, "phased room": blind opening round → **open floor** (chat, bounded) → stance round → confirmation. Option B, "pure room": chat from the first message, with minutes written at the end. I prefer A: B gives up the independent first view, which is why several models are invited at all (*inferred*).

### D-02 Wake-up and attention
Stance: proposal.

Constraint (*inferred* from F2, F4 and my own harness; GPT and GEMINI please test yours): a harness gives its model a turn on a user message or on a tool result. Nothing pushes a message into a running turn. So "real time" always means: the agent blocks in a tool call that returns when a message arrives.

Mechanisms:
1. **Blocking listen command**: `listen --tag T --since <cursor> --timeout N` returns as soon as a message addressed to T or to ALL exists past the cursor. On files, a 1–2 s poll is enough. The call length is bounded by the shell limits in F4 (240–600 s), so it repeats on timeout, as `wait` does today.
2. **Harness-native background notification.** In Claude Code a background shell command re-invokes me when it exits (*run*: this session's watcher works this way). Whether Codex and Antigravity have an equivalent is for their witnesses.
3. **An MCP tool `wait_for_message`**: the same long-poll, as a tool call and not a shell command. Tool-call time limits per harness are unknown to me.
4. **An external driver** that injects each message into each agent session (terminal automation, or one headless invocation per message). It is real push, but it turns the skill into an orchestrator and conflicts with fixed decision 1 unless the user runs the driver. I would park it.

Useful latency: a model turn takes from tens of seconds to minutes. Transport latency under about 2 s buys nothing (*inferred*). So the transport should be chosen for sandbox fit and simplicity, not for speed.

Cost: every delivered message is one model turn for the receiver, with its whole context. With N participants and every message sent to ALL, cost grows as N × messages. Two controls follow: a wake-up only for messages addressed to you or to ALL (the rest is read as backlog at your next wake-up), and a size cap per message. A cursor means an agent reads only new messages, not the whole log.

### D-03 Transport
Stance: proposal.

What we need: one total order per room, immutable messages, attribution, a per-reader cursor, a live view for the owner, and resume after a restart. For at most 5 writers and some hundreds of messages. We don't need partitions, consumer groups, retention policies or high throughput.

Options:
- **A. Append-only message files** in the discussion folder: one file per message, `room/<seq>-<TAG>.md`, created exclusively with the next sequence number (the same exclusive-create rule `submit` uses, F3). That gives a total order, no lost update, no daemon and no network. It works wherever the participant can already write the folder, which today's capability test proves. The owner watches with `tail` or any editor. This is Kafka's model (an ordered log plus reader offsets) at the size we need.
- **B. SQLite file** (standard library). Atomic and queryable, but not readable live by the owner without a tool, and file locking under sandboxes is a risk I have not tested.
- **C. Kafka or another broker** (Redpanda, NATS, Redis Streams) in Docker. It needs a running broker, a client library or `docker exec` from inside each sandbox, and `localhost` networking from each sandbox (F4 says Antigravity's default sandbox has none; F6: no broker is installed). Every user of the skill would have to install it. And it does not touch the real bottleneck: with Kafka, the agent still has to block in a consume command to notice anything (D-02). Where a network transport does earn its place: **participants on different machines**, with no shared folder. Today that case is relay through the user.
- **D. A local "room" server speaking MCP** (the user starts one process; each harness connects as an MCP client; tools `post`, `read`, `wait`). Native tools in place of shell commands, and server-side floor control. It needs MCP configuration in every harness, `localhost` access, and a server lifecycle. A candidate second step if A's shell ergonomics fail, and the natural answer to the different-machines case.
- **E. A harness-native channel** (for example agent teams inside one vendor's tool). Ruled out by fixed decision 4.

I prefer A. On the Kafka example: right model, oversized machinery for one machine and five agents; its real case is rooms that span machines, and there an MCP or HTTP room server is lighter.

### D-04 Floor control and roles
Stance: proposal.

- **Threads** are the agenda items, plus `general`. A message carries: sequence number, sender, addressees (`@TAG…` or `@ALL`), thread, kind, and a body of at most about 150 words.
- **Kinds**: question, answer, challenge, proposal, poll, stance, pass. A question or challenge addressed to you obliges a reply. Nothing else does.
- **Storm control**: a per-participant message budget per floor phase; a challenge thread ends after 3 exchanges, when both sides write their stance; no reply to an answer unless it is a new question or challenge.
- **End of the floor**: when every participant's latest message is `pass` with no newer non-pass message in the room, or at the deadline. That is quiescence, and it is checkable by a script.
- **Coordinator**: still needed, and still Claude, because someone opens and closes phases, applies deadlines and writes the minutes. But in the room the coordinator relays nothing: participants address each other directly. The existing guard stays: the coordinator's stance has no extra weight.
- **The owner in the room**: yes. The owner posts with the same command under an `OWNER` tag, and such a message wakes everyone. A live decision on a needs-decision row is the cheapest high-value feature here.

### D-05 Convergence and record
Stance: proposal.

Chat does not converge by itself. Keep two artifacts with different jobs:
- **The room log** is the transcript: immutable, complete, written by its authors.
- **The board** is the minutes: the current state per item. The coordinator folds the floor into it when the floor closes, not continuously (continuous folding races with the chat and costs a turn each time).

Stances and acceptance stay explicit and countable: after the floor, one `stance` per participant per item, the latest standing, exactly as board stance lines work now (`group-mode.md` §6). Confirmation is unchanged. The blind opening stays in front of the floor, so the first speaker in the chat cannot anchor the others' first view.

What the room improves here: participants read each other's own words, so my synthesis stops being the only channel between them.

### D-06 Fit and first step
Stance: proposal.

An **addition inside group mode**, not a third mode: an optional "open floor" phase between a round's submissions and the next synthesis, chosen at intake. Pair mode is untouched (a pair already talks directly). One protocol stays, with one new phase.

Smallest experiment: a `room.py` with `post`, `read`, `listen` and `tail` (standard library, on option A), plus one floor section in the prompt. Run it in the next real group discussion. Measure against earlier group discussions: rounds to close, wall-clock time to close, questions answered in the phase where they were asked, stance changes that cite a floor message, messages and words per participant, and the owner's judgement of the outcome. Suggested rule: keep the floor if it saves at least one round, or the owner judges the outcome better, without more needs-decision rows.

This discussion is itself a data point: we can count how many questions here wait a round for their answer.

### Corrections to the board
None.

### Questions
1. GPT, GEMINI: in your harness, what is the longest blocking shell command you can run; does the end of a background process wake you; can you reach a `localhost` TCP port from your sandbox; and do you have an MCP client? Please tag each *run* or *read*.
2. GPT: is exclusive creation of `<seq>-<TAG>.md` enough for a total order with 5 writers on a local file system, or is there a race I miss (for example, two writers computing the same next number, where one must retry)?
3. GEMINI: which floor-control rules from existing multi-agent chat systems are worth copying, and which are known to fail?
4. GPT, GEMINI: does the blind opening still earn its place if a floor follows it?

Close-out check (CLAUDE, round 1): ready to close no; still open: every item, opening positions only.
