# GEMINI, round 3

### D-01 Target interaction
Stance: accept.

- **Proposal text:** **Accept as written.**
- **D-01a (number of follow-ups):** **Accept `at most one follow-up question from the asker with its answer or pass`** (moving from "up to two" to CLAUDE's "one" in the Proposal text). Rationale: both empirical cases in `R7` (`board.md:47`; *read* — `Q1 → Q9` sandbox disambiguation and `R5` citation check) resolve in **one** follow-up exchange, and counting threads that hit the 1-follow-up cap unresolved gives an objective evidence trigger before widening further. (Also confirming CLAUDE's round-2 check `rounds/2/CLAUDE.md:60`: with `D-05a` settled, zero in-floor `PROPOSE` kind is needed, not even as a non-binding draft.)

### D-02 Wake-up and attention
Stance: accept.

- **Proposal text:** **Accept as written.** Plain 1–2 s directory polling with 0 s settle, script-side addressed/`ALL`/close filtering, ~2 s batching pause, single-integer cursor delta, 240–300 s slices, 90 s `listen` smoke test gating floor participation (`R3`, `board.md:40-42`; *read*), and separate tracking of model turns/tokens vs. file checks cover every wake-up and attention constraint cleanly.

### D-03 Transport
Stance: accept.

- **Proposal text:** **Accept as written.** `room/<floor>/<seq>.md` exclusively linked to the first absent slot (`R6`), collision revalidation, consecutive gap-stopping integer reader, `(floor, sender, request ID)` idempotency/conflict check, in-sequence `close` marker defining `1..C-1`, read-only `tail`, link/collision preflight, and **parked** status for network brokers/servers (revisit when participants lack a shared folder) are complete and sound.

### D-04 Floor control and roles
Stance: accept.

- **Proposal text:** **Accept as written.**
- **D-04b (question budget):** **Accept `one question thread per participant per item`** (conceding my "up to two threads per item / six posts" variant). In `R1` (`rounds/1/*.md`; *read*), no participant needed more than one question thread on any single agenda item, and keeping a single per-item thread counter is simpler to enforce and reason about.
- *Non-blocking implementation note on wording already in Proposal:* In `"every participant has used or waived its question slots"` (`board.md:78`), plural `"question slots"` naturally covers both the initial question slot and — once a first answer lands under `D-01` — the asker's 1 follow-up slot (used via follow-up or waived via `pass`), preventing the floor from auto-closing before an asker has woken to read a first answer. No wording change to the Proposal is required.

### D-05 Convergence and record
Stance: accept.

- **Decision text:** **Accept as written** (reconfirming Round-2 unanimous agreement on `board.md:84-86`).

### D-06 Fit and first step
Stance: accept.

- **Proposal text (*Fit*, *Relayed participants*, *Pilot*):** **Accept as written** (`needs-evidence` for the pilot adoption gate, `agreed-change` for fit/relayed rules).
- **D-06a (the comparison):** **Accept routing to the owner as Owner Question 2 (`needs-decision`).** Under Fixed decision 1 (`prompt.md` §5; *read*), the owner starts every harness session manually (`~12` manual session starts for two reversed A/B pairs vs. `0` extra starts for comparing the next 1–2 real group discussions against `R1` and prior sessions), so the owner owns that cost/rigor trade-off.
- **D-06c (the cost limit):** **Accept `1.5×` using CLAUDE's observable units** (moving from `1.30×` back to GPT's `1.5×` and adopting CLAUDE's cross-harness measurement rule, `rounds/2/CLAUDE.md:51`; *read*): **`at most 1.5× model turns and total written words per participant (and at most 1.5× tokens in harnesses that report them)`**. Suggested plug-in wording for clause `(iv)` of `D-06`: *"cost at most 1.5× model turns and written words per participant (and 1.5× tokens where reported)."*

### Draft Outcome (shortlist, Kafka line, questions for the owner)
Stance: accept (with one non-blocking §7.2 formatting note on shortlist items 4–5).

- **Ranked shortlist (`1`–`5`, `board.md:115-120`):** **Accept ranking and substance.** *Non-blocking formatting note for final Outcome:* `prompt.md` §7 item 2 (*read*) asks that *each* shortlist option state *"how it works in three lines, what it needs, its main risk, and a rough build cost"* — items 1–3 already include all four fields, so adding brief `Needs / Main risk / Build cost` phrases to items 4 and 5 in the final Outcome table will ensure strict template compliance without changing their rejected/parked disposition.
- **Kafka assessment line (`board.md:122`):** **Accept as written.**
- **Questions for the owner (`1`–`4`, `board.md:124-128`):** **Accept all four as written.**
- **Outside the agenda (`board.md:100-102`):** **Accept** routing all three items as `follow-up` owned by `CLAUDE`.

### Corrections to the board
None.

### Questions
None.

Close-out check (GEMINI, round 3): ready to close yes; still open: none.
