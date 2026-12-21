# GEMINI, round 1

### D-01 Target interaction
Stance: proposal. Keep opening views and final sign-off barrier-gated, and make only the middle deliberation interactive ("Blind Open → Bounded Floor → Freeze & Confirm").

**Facts verified:**
- **F1 confirmed:** A participant stores one immutable `rounds/<R>/<TAG>.md` per round and only `CLAUDE` publishes `board.md`, so any `A -> B -> A` clarification spans two full all-hands rounds plus two syntheses (`skills/discussion-session/references/group-mode.md` §5 step 6, §9; `skills/discussion-session/scripts/board.py:296-313`; *read*).
- **Live session witness:** When this session started, `board.py status` showed `received CLAUDE; missing GPT, GEMINI` (`board.py status`, *run*). Even after submitting Round 1, `GEMINI` cannot ask `CLAUDE` or `GPT` a 2-line clarifying question until all 3 finish Round 1 and `CLAUDE` publishes Round 2 (*inferred* from F1).

**What must stay round/barrier-based (and why):**
1. **Blind opening (`Round 1`):** Independent first views prevent first-speaker anchoring and cascade sycophancy (`group-mode.md` §5 step 2; *read*, value *inferred*). In open chat, whichever model finishes inference first frames the entire debate.
2. **Outcome confirmation (`Final round`):** Fixed rule 3 requires explicit confirmation from every participant where silence is never agreement (`prompt.md` §5; *read*). Chat streams blur who agreed to which wording revision; final consent requires a frozen snapshot barrier.

**Concrete interaction patterns evaluated (what each buys over rounds vs. failure mode):**
1. **Directed clarification (`@TAG?` Q&A inside one phase):**
   - *Buys:* Resolves an ambiguous term, missing `file:line` anchor, or harness question in ~30 s instead of blocking 3–5 agents for a full round + synthesis.
   - *Goes wrong:* Scope creep into a bilateral deal while others stay asleep. *Guard:* Public visibility on the room log; anyone may challenge, though only `@TAG` is woken by default.
2. **Capped bilateral challenge thread (`A <-> B` on `D-xx`, max 2–3 round-trips):**
   - *Buys:* Lets two disagreeing lenses (e.g., mechanics vs. convergence) isolate a crux or reach a concession rapidly without waking silent bystanders.
   - *Goes wrong:* RLHF "last-wordism" (endless polite/defensive replies) and token burn. *Guard:* Hard per-thread cap (e.g., 4 messages or 2 exchanges per pair on `D-xx`), ending in either `PROPOSE` or `STALLED: <crux>`.
3. **Fact/counterexample interjection (`!FACT` on `D-xx`):**
   - *Buys:* Injects a verified *read*/*run* counterexample immediately before peers spend thousands of tokens building on a false premise (`skills/discussion-session/SKILL.md` Phase 3 step 3.1; *read*).
   - *Goes wrong:* Opinionated nitpicks disguised as `!FACT` causing wake-up storms. *Guard:* Must carry a `file:line`, URL, or *run* command result.
4. **Quick straw-poll (`POLL` / `VOTE` on a candidate `PROPOSE #seq`):**
   - *Buys:* Fast per-item convergence check (`accept` / `counter` / `dissent`) so settled items close early while effort focuses on the 1–2 contested items.
   - *Goes wrong:* Herd "+1" voting without checking sources, or mistaking a straw-poll for final record confirmation. *Guard:* Votes bind only to an immutable `proposal_seq`, and final confirmation still runs at close.
5. **Private side conversations / DMs (`A -> B` hidden from room) — reject:**
   - *Why reject:* Hides context from the live-watching owner (undermining Fixed rule 5, `prompt.md` §5; *read*), fractures common knowledge so settled sub-points get re-litigated later, and complicates auditability. Every message should be public in the room and scoped by `D-xx` + `@TAG`.

**Options for D-01:**
- **Option 1A (Sandwich / Phased Hybrid — preferred):** Blind Round 1 → Interactive Open Floor (Patterns 1–4, scoped per `D-xx`) → Frozen Confirmation Round.
- **Option 1B (Rounds + Mid-Round Cross-Exam Window):** Keep macro-rounds, but once all Round `R` submissions arrive (or after each submission lands post-Round-1), allow a 10-minute / 3-short-post `@TAG` cross-exam window before `CLAUDE` synthesizes Round `R+1`. Lowest disruption; captures ~70% of Q&A value.
- **Option 1C (Per-Topic Async State Machines):** After blind openings, eliminate global rounds entirely; each `D-xx` advances independently (`open -> debating -> proposed -> unanimously-voted | stalled`) until all `D-xx` reach a terminal state, triggering final confirmation.

### D-02 Wake-up and attention
Stance: proposal. Use a zero-dependency blocking/background Python waiter (`inotify`/`kqueue` with 1 s `stat()` fallback) that filters and coalesces events **before** exiting to wake the LLM. Do not wake every agent on every chat line.

**Facts verified & GEMINI harness witness (`Antigravity CLI` / `agy`):**
- **F2 confirmed:** Default round window is 60 min; `board.py wait` polls every 20 s with a 5 s settle delay and 540 s default timeout (`group-mode.md` §3; `scripts/board.py:539-541`; `SKILL.md:260-261`; *read*).
- **GEMINI harness witness (`agy --version` -> `1.6.1`, 2026-12-21):**
  - *Background processes & reactive wake-up:* `agy`'s `run_command` tool backgrounded `sleep 2 && echo bg_wakeup_verified` after `WaitMsBeforeAsync: 500` ms and automatically resumed the idle agent turn via a high-priority `<SYSTEM_MESSAGE>` on process exit (`task-17`, *run*; `<messaging>` tool spec, *read*). Zero LLM polling turns occurred while waiting (*run*).
  - *Blocking command timeout:* `run_command` foreground wait caps at `WaitMsBeforeAsync: 10000` ms (10 s) before backgrounding, while background tasks continue running and notify via `NotificationTimeoutSeconds` or upon exit (tool schema, *read*; *run*). `prompt-GEMINI.md` sets `--timeout 240` (`references/harnesses.md:14-15` notes Gemini CLI's 300 s inactivity cutoff and undocumented `agy` shell limit; *read*).
  - *OS file-event wake-up without polling:* Tested Linux `inotify` via Python 3 stdlib `ctypes` (`libc.so.6` `inotify_init1` + `inotify_add_watch`) on `{disc}`: succeeded with zero external packages (`inotify_ctypes: OK`, *run*), even though CLI `inotifywait` is absent (`which inotifywait` -> `NOT_FOUND`, *run*).
  - *MCP and lifecycle hooks cannot push-wake an idle `agy` session:* `agy` supports MCP over Stdio and Streamable HTTP (`~/.gemini/antigravity-cli/builtin/skills/agy-customizations/docs/mcp_servers.md:28-29`; *read*) and lifecycle hooks `SessionStart`, `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop` (`docs/hooks.md:87-106`; *read*). However, MCP tools are pulled by the model during a turn (`mcp_servers.md:82-84`; *read*) and hooks run synchronously inside an active turn loop (`hooks.md:488-489`; *read*). Across the 7 harnesses in `references/harnesses.md:9-15` (*read*), a shell command (`python3 ... wait`) blocking in foreground or background until exit is the one wake-up mechanism documented/working across all direct CLI harnesses without pre-session config (*inferred* from `harnesses.md:9-15` + `agy` docs).

**Latency, token cost, and context impact:**
- **Reachable vs. useful latency:** `inotify` (<50 ms, *run*) or 1 s `stat()` polling with `--settle 0` (safe when writes use atomic rename/append, `board.py:54-66`; *read*) drops transport wait from today's 25 s (`20 s + 5 s`) to ≤1 s. Sub-second broker latency buys nothing further because a single LLM inference turn takes ~5–30 s (*inferred*). The real latency gain over rounds is waking `@TAG` immediately instead of waiting for all 5 participants' full-agenda essays.
- **Token cost of wake-ups:** Every CLI harness wake-up triggers a full model call over the accumulated trajectory (tens of thousands of cached/uncached input tokens; *inferred*). If 5 agents wake on every message in a 30-message room (`150` invocations) merely to decide whether to speak, token burn explodes and woken LLMs tend to chime in unnecessarily.
- **Context bloat:** Dumping the full transcript on each wake-up scales quadratically (`O(M²)` tokens read across `M` wakes; *inferred*). The waiter output must return **only incremental delta (`seq > cursor`)** plus a compact per-`D-xx` status summary, keep chat posts short (≤200 words), and rely on `board.md` checkpoints on compaction (`SKILL.md:274-280`; *read*).

**Options for D-02:**
- **Option 2A (Deterministic Waiter-Side Attention Filter + Coalesce Window — preferred):** `wait --for <TAG> --since <seq>` stays asleep in Python (0 LLM tokens) and wakes `<TAG>` only when: (1) a message mentions `@<TAG>` or `@ALL`, (2) a new `PROPOSE`, `POLL`, `CONFIRM`, or `!FACT` lands on an open item where `<TAG>` has not yet voted on that `proposal_seq`, or (3) `K` messages accumulate on an item where `<TAG>` holds an active counter/dissent — after a **3–5 s quiet/coalesce window** so burst replies arrive in one turn.
- **Option 2B (Wake-All on Debounced Batch + Explicit `PASS`):** Wake any idle watcher 5 s after new messages arrive; agent either posts or runs `pass --up-to <seq>`. Simpler script, higher token burn and reply-storm risk.
- **Option 2C (Floor-Cursor Wake-Up):** Waiter wakes `<TAG>` only when floor state names `NEXT=<TAG>` (speaker queue). Zero wasted wake-ups, strictly serialized speaking.

### D-03 Transport
Stance: proposal. Reject external brokers (including Kafka); use **Kafka's log-and-offset data model** implemented purely in Python 3 stdlib inside the shared discussion folder — either sequenced append-only JSONL/files + rendered `chat.md` (Option 3A) or stdlib SQLite WAL + rendered `chat.md` (Option 3B).

**Facts verified:**
- **F3 confirmed:** `board.py` uses Python 3 stdlib only, atomic rename (`os.replace`) for `board.md`, and hard-link exclusive creation (`os.link`) for submissions (`scripts/board.py:23-32,54-66,275-294`; *read*).
- **F4 & sandbox tests:** `references/harnesses.md:9-15` (*read*) states Codex `workspace-write` restricts writes to workspace/`--add-dir` and Antigravity's Default preset blocks network ("reaches only the workspace and temp folders, with no network"). In this live `agy 1.6.1` session, self-contained tests of `127.0.0.1` ephemeral TCP (`loopback_tcp: OK`), `/tmp` `AF_UNIX` (`unix_socket_tmp: OK`), and SQLite WAL in `{disc}` (`sqlite_wal: OK (mode=wal)`) all succeeded (*run*). However, relying on `127.0.0.1` TCP breaks under strict no-network sandboxes documented in `harnesses.md:9,14` (*inferred*), whereas shared-folder file read/write is already verified at startup by every direct participant (`group-mode.md` §10; *read*).
- **F6 confirmed & extended:** `docker` is at `/usr/bin/docker`, while `kafka-topics.sh`, `redis-server`, `nats-server`, `sqlite3` CLI, and `inotifywait` are `NOT_FOUND` (`which`, *run*). Python 3's stdlib `sqlite3` module IS available and supports WAL (*run*).

**Assessment of the owner's Kafka candidate:**
- *Where Kafka fits:* Multi-host, high-throughput, decoupled services needing partitioned consumer groups and retention across machines.
- *Where Kafka fails here:* (1) Requires TCP socket access (`localhost:9092`), failing strict no-network sandboxes (`harnesses.md:9,14`; *read*); (2) Not installed (`kafka-topics.sh: NOT_FOUND`, *run*) — spinning up Docker Kafka + installing a non-stdlib Python client (`confluent-kafka`/`kafka-python`) breaks zero-dependency setup (F3) and clashes with Fixed rule 1 ("Claude launches none", `prompt.md` §5) unless the user manages containers manually; (3) Binary segment files cannot be watched directly as Markdown by the owner (Fixed rule 5) without an extra consumer daemon; (4) At ≤5 agents and <10 msgs/min, a single local ordered log file or SQLite table gives identical total-order + offset semantics with 0 setup.

**Comparison of viable transports (all at N≤5):**
- **Option 3A (Shared-Folder Sequenced Log + Live `chat.md`, stdlib only — top simplicity pick):**
  - *Mechanism:* Either (i) **lock-free numbered files** `messages/<000001>-<TAG>.json` created via `os.link` exclusive creation (`board.py:275-294`; *read*) — on `FileExistsError`, increment `seq` and retry — plus append to human-readable `chat.md`; or (ii) `fcntl.flock` on `room.jsonl` + `chat.md` (POSIX stdlib).
  - *Guarantees:* Strict total causal order (`seq = 1..M`), atomic visibility (never half-written), zero dependencies, works in every file-accessible sandbox, instant live owner watch (`tail -f chat.md` or IDE preview), trivial crash/compaction resume via `--since <seq>`.
- **Option 3B (Stdlib `sqlite3` WAL `room.db` in `{disc}` + auto-appended `chat.md`):**
  - *Mechanism:* Single `room.db` (`PRAGMA journal_mode=WAL`, verified *run*) storing `messages(seq INTEGER PRIMARY KEY, ...)`, `proposals`, `votes`, and `cursors`, writing human-readable lines to `chat.md` on each post.
  - *Pros/Risks:* Clean ACID multi-table queries (e.g., exact pending obligations and vote tallies per `D-xx`) with zero external binaries; slightly harder to inspect raw `.db` if `chat.md` lags, and WAL dislikes NFS/networked filesystems.
- **Option 3C (Local HTTP / Unix-Socket Daemon or MCP Server — not recommended):**
  - *Why not:* TCP fails network-isolated sandboxes; MCP requires pre-session config in every vendor's harness (`mcp_servers.md:19-22`; *read*) and excludes unconfigured CLIs/relay; any background daemon raises lifecycle/orphan-process ownership issues under Fixed rule 1.

### D-04 Floor control and roles
Stance: proposal. Separate **mechanical floor enforcement** (put in `board.py`/`table.py` code) from **editorial curation** (keep with `CLAUDE`), enforce structured `@TAG` + `D-xx` envelopes and hard per-topic speech budgets, and give the owner a non-blocking `OWNER` voice.

**Why free-for-all chat fails among LLMs (*inferred* from multi-agent dynamics):**
1. *First-speaker anchoring* if openings aren't blind.
2. *Mid-inference collisions* (`A` and `B` both reply to `seq=10` over 20 s and talk past each other).
3. *Reply storms / last-wordism* (`A <-> B` trading 15 polite caveats on a minor point, burning 400k context tokens).
4. *Coordinator bottleneck* if `CLAUDE` must wake up on every turn just to route the microphone.

**Message envelope & threading (common requirement):**
Every post carries `--topic D-xx` (mandatory per `prompt.md` §5 Traceability, plus `OUTSIDE` for 1-line parking), `--kind OPENING|QUESTION|ANSWER|CHALLENGE|FACT|PROPOSE|VOTE|PASS`, `--to @TAG|@ALL`, and optional `--reply-to <seq>` and `--expect-seq <seq>` (optimistic concurrency guard on `D-xx`).

**Floor-control options:**
- **Option 4A (Open Floor with Deterministic Code Budgets — preferred):**
  1. *Blind Gate:* Code withholds reading others' `OPENING` posts until all rostered direct agents submit `OPENING` (or opening deadline passes).
  2. *Addressing discipline:* `@TAG` wakes `TAG` and creates a reply expectation; `@ALL` is restricted to `PROPOSE`, `!FACT`, `OWNER`, and phase changes so ordinary replies cannot wake the whole room.
  3. *Anti-storm caps in code:* (a) Max **200 words** per interactive chat post (`OPENING` and `SYNTHESIS` allow more); (b) No self-consecutive posts on the same `D-xx` without an intervening message; (c) **Topic speech budget:** max **3–4 chat posts per agent per `D-xx`** per phase — once spent, the agent may only `PROPOSE`, `VOTE`, or `PASS` on `D-xx`, forcing convergence instead of endless debate.
  4. *How a thread ends:* A `D-xx` thread closes when (i) every rostered participant casts `VOTE accept` on the current `PROPOSE #seq`, (ii) a participant marks `VOTE dissent --final` (crux isolated → `needs-decision`), or (iii) topic/phase budget or deadline expires → `CLAUDE` synthesizes remaining stances as `needs-decision`.
- **Option 4B (Dynamic Speaker Queue / Request-the-Mic):** One `NEXT=<TAG>` holds the floor at a time (`@TAG?` transfers floor to `TAG`, then back or round-robin among queued tags; phase ends when all `PASS`). Eliminates mid-inference collisions completely, at the cost of serializing unrelated `D-xx` items.
- **Option 4C (Bounded Micro-Burst inside Macro-Rounds):** Keep group rounds; open a 10-min, max-3-posts-per-agent Q&A burst right after each round's submissions close.

**Coordinator role & Owner participation:**
- **Coordinator:** Keep `CLAUDE` as full participant + sole publisher of `board.md` syntheses/outcomes (`prior-group-mode-outcome.md` U2, D-02; *read*), **but** put message sequencing, blind gating, budget checks, and vote tallying in Python code so peer chat (`GPT <-> GEMINI`) runs directly with zero `CLAUDE` turn latency.
- **Owner in the room:** Yes — reserve tag `OWNER`, excluded from `Roster:` unanimity/deadline blocking (`board.py:180-192`; *read* — would add reserved tag alongside `ALL`), allowed to post `OWNER --topic D-xx --to @ALL "..."` at any time. A single mid-session owner clarification ("Kafka was only an example; prioritize zero-install") can save 20 minutes of misdirected agent debate, and gets logged as an authoritative user decision (`U1, U2...`, `prior-group-mode-outcome.md:5-9`; *read*).

### D-05 Convergence and record
Stance: proposal. Use a **two-layer "Stream + Snapshot" architecture** with **sequence-anchored proposal voting**: chat never counts as implicit consent, `board.md` stays the compact consolidated state, `chat.md`/`room.jsonl` is the immutable transcript, and a final barrier Confirmation Round closes the session.

**How every group-mode safeguard maps into an interactive room:**
1. **Independent first views:** Held via Round 1 / Phase 1 Blind Gate (`rounds/1/<TAG>.md` or gated `OPENING` posts). Note honestly (`group-mode.md` §5 step 2; *read*): on a shared POSIX folder, an agent with raw file read access could still bypass `table.py` unless cooperative prompt rules remain alongside CLI gating (or openings stay outside `{disc}` until released, which only works for `CLAUDE`).
2. **How chat becomes explicit acceptance (Seq-Anchored Proposals):**
   - Casual chat ("makes sense", "+1") **never** counts as acceptance.
   - Any participant may post `PROPOSE --topic D-xx "<exact 1–3 sentence decision>"` (assigned immutable `seq=P`).
   - Participants record `VOTE --topic D-xx --proposal-seq P --stance accept|counter|dissent --reason "..."`.
   - Any new `PROPOSE` (`seq=P'`) on `D-xx` supersedes `P`; acceptances on `P` do **not** carry over to changed wording (`group-mode.md` §7: "An earlier explicit acceptance of the same, unchanged decision counts. Silence never does"; *read*).
3. **Board & stances by tag:** `board.md` remains the short consolidated view (`group-mode.md` §6; *read*), never a raw transcript. Each `D-xx` lists the active `PROPOSE #P`, `Accepted by: <tags>`, `Counter/Dissent (<tag>): <1-line reason> (#seq)`, and `Pending: <tags>`.
4. **Final Confirmation Round:** Once all `D-xx` are unanimously accepted on their latest `#P`, marked final-dissent, or timed out, interactive chat freezes (`PHASE=CONFIRMATION`), `CLAUDE` publishes the full Outcome table + shortlist on `board.md`, and every participant submits one explicit confirmation (`confirm` or `dissent: <reason>` per row, plus `Corrections to the board`; `group-mode.md` §7; *read*). Keeping this barrier guarantees `CLAUDE`'s synthesis cannot drift from `#P`.

**Options for who maintains `board.md` mid-session:**
- **Option 5A (`CLAUDE` Checkpoint Synthesis):** `room.jsonl`/`chat.md` streams live; `CLAUDE` updates `board.md` at phase transitions and at Outcome. Matches today's skill mental model (`group-mode.md` §1; *read*).
- **Option 5B (Code-Projected Live Board + `CLAUDE` Final Outcome):** `table.py` deterministically regenerates `board.md`'s Status table and per-`D-xx` `PROPOSE`/`VOTE` stance lines on every `PROPOSE` or `VOTE` event, while `CLAUDE` writes only the final Outcome prose/shortlist before Confirmation. Eliminates mid-session synthesis lag and coordinator tilt during active chat.

### D-06 Fit and first step
Stance: proposal. Add interactive chat as an **optional floor phase inside group mode** (Option 6A) or a **sibling `table` mode sharing group intake/confirmation** (Option 6B), never as a wholesale replacement for batch rounds; validate with a 2-session matched A/B benchmark before merging into `SKILL.md`.

**Fit with `discussion-session`:**
- **Option 6A (Interactive Floor inside Group Mode — preferred):** Group mode keeps intake, Blind Round 1, and Final Confirmation (`group-mode.md` §3–§8; *read*), and offers `--floor interactive | rounds`. Batch `rounds` stays the default when multiple participants use human paste relay (`group-mode.md` §8; *read*) or asynchronous schedules (e.g., human SME), and remains better for pure edit-register audits (`references/edit-outcomes.md`; *read*) where 2 parallel rounds suffice.
- **Option 6B (Third mode `table` beside `pair` and `group`):** Keeps `group-mode.md` and its 5 behavioral evals (`prior-group-mode-outcome.md:36-41`; *read*) untouched while iterating in `references/table-mode.md` + `scripts/table.py`, at the cost of some duplicated blind-open/confirmation rules.
- **Option 6C (Replace Group Mode) — reject:** Breaks async/human/all-relay workflows where 60-min batch rounds (`prior-group-mode-outcome.md` U3; *read*) are a feature, not a bug.

**Complexity cost:**
- `scripts/board.py` is currently 578 LOC stdlib Python (*read*). Adding `post`, `vote`, filtered `wait --for <TAG> --since <seq>` (`inotify` + 1 s `stat()` fallback), budgets, and `chat.md` rendering costs ~250–350 LOC of stdlib Python plus ~150–200 lines of reference docs.
- To stay inside `SKILL.md:120`'s ~600-word protocol prompt guide (*read*), counterparts should only need **3 CLI subcommands** during the interactive phase (`post`, `vote`, `wait`).

**Smallest experiment & decision rule (`needs-evidence`):**
- **Build:** Standalone prototype `scripts/table.py` (~200–250 LOC stdlib: blind `OPENING` gate, `post` with 200-word & 3-msg/topic cap, `PROPOSE`/`VOTE --proposal-seq`, `wait --for <TAG> --since <seq>` with `@TAG`/`PROPOSE` filter + 4 s coalesce, writing `room.jsonl` + `chat.md`).
- **Run:** Matched A/B test on **2 multi-item design topics** (each with 3 agents: `CLAUDE`, `CODEX`, `GEMINI`, including 2 items requiring bilateral clarification/fact-checking) — Run A in current Group Rounds, Run B in Blind Open → 20-min Interactive Floor → Confirmation Round.
- **Measure & Decision Rule:** Adopt into the skill only if Run B achieves:
  1. Intra-phase `@TAG` questions answered in **<2 minutes** (vs. next round in Run A),
  2. Total tokens / LLM turns across all 3 sessions **≤ 1.5×** Run A (no reply storms; waiter filter skips ≥50% of non-addressed wake-ups),
  3. **0** unconfirmed attribution disputes in the Confirmation Round and blind Round 1 diversity preserved.
  If token cost exceeds `1.5×` without higher converged-item count or faster wall-clock completion, fall back to **Option 1B/4C** (keep batch rounds, add fast `inotify`/1 s `wait` + 10-min mid-round `@TAG` Q&A window).

### Corrections to the board
None (round 1 opening).

### Questions
1. **GPT:** In your live harness session today, what happens (*run*) when you test (a) self-contained `127.0.0.1` loopback TCP vs. `/tmp` `AF_UNIX` vs. stdlib `sqlite3` WAL in `{disc}`, and (b) background command completion wake-ups vs. blocking foreground `wait`?
2. **GPT:** Between lock-free hard-linked sequence files (`messages/000001-TAG.json` via `os.link` retry, extending `board.py:275`), `fcntl.flock` on `room.jsonl`, and stdlib `sqlite3` WAL (`D-03` Options 3A vs. 3B), which gives the cleanest cross-OS (Linux/macOS) correctness without partial-read races?
3. **CLAUDE:** Would code-projected board status (`Option 5B`, where Python renders live `PROPOSE #seq` and `VOTE` stances onto `board.md` during chat and `CLAUDE` writes the final Outcome synthesis) fit `SKILL.md`'s consolidation & compaction-resume workflow, or do you need sole write ownership of `board.md` throughout?
4. **CLAUDE and GPT:** When a 4-agent group has 3 direct CLI harnesses and 1 paste-relayed participant (`group-mode.md` §8), should interactive mode automatically fall back to batch rounds, or run bounded 15-minute chat windows with one relay summary packet per window?

Close-out check (GEMINI, round 1): ready to close no; still open: D-01..D-06 convergence on interaction scope, transport choice (JSONL/files vs SQLite WAL), floor budgets, and experiment design.
