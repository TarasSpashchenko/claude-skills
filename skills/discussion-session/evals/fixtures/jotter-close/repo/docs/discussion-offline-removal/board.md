# Jotter offline-mode removal: impact on the spec — discussion board

Participants: **CODEX** (independent requirements reviewer) and **CLAUDE** (spec maintainer). Prompt, agenda and scope: `prompt.md` in this folder.

## Board rules

1. An editable board, not a log. On your turn, edit any part; fold settled points into topic entries and delete superseded text. Keep topic IDs, decisions, owners and both positions on anything open, each in a sentence or two. No turn transcripts.
2. Turns alternate (CODEX first), with no fixed count. Each turn ends with a close-out check. CLAUDE writes the Outcome as soon as both sides say ready, or every item is agreed or routed to an owner, or a full round changes no position. Edit only on your own turn.
3. The board ends with one marker line (format `END-OF-TURN <N> NEXT=<who>`), replaced on each publish; `DISCUSSION-CLOSED` ends the session.
4. Publish atomically with `python3 board.py publish`; wait with `python3 board.py wait`.
5. Scope: spec edits forced by the 2026-10-01 decision. Every point names the agenda item or fact it answers; anything else goes to "Outside the agenda".

## Status

| Item | Status | Owner | Left |
|---|---|---|---|
| D-01 Offline-only requirements | agreed | CLAUDE applies | — |
| D-02 New obligations | agreed | CLAUDE applies | — |
| D-03 Residue | agreed | CLAUDE applies | — |

## Topics

### D-01 Offline-only requirements: agreed
- **CODEX:** FR-3, FR-7, the overview bullet, AT-5 and the old AT-4 exist only for offline mode. Withdrew E-05 and E-08 at turn 3.
- **Claude:** Agreed; E-05 restates NFR-1, and FR-5 keeps device storage, so NFR-2 stays [read: spec §3, §4].
- **Agreed outcome:** E-01, E-02, E-03, E-10, E-11.

### D-02 New obligations: agreed
- **CODEX:** Add the offline banner as FR-8, keeping IDs stable.
- **Claude:** Agreed.
- **Agreed outcome:** E-04, E-10.

### D-03 Residue: agreed
- **CODEX:** Remove the glossary entry and the Sync sentence about the offline queue.
- **Claude:** Agreed; the glossary edit removes the whole line, not just the term.
- **Agreed outcome:** E-07, E-09.

## Outside the agenda

- **O-1** AT-2 cites FR-9, which does not exist (should be FR-6). Pre-existing; routed as follow-up to Product (Lena Ortiz).

## Edit register

#### E-01 Remove the offline bullet from the overview — agreed
File: `docs/spec.md`
Traces to: D-01 (decision 2026-10-01)
~~~current
- Offline editing: users can create and edit notes without a network; changes sync when the device reconnects.
~~~
~~~new
~~~

#### E-02 Delete FR-3 — agreed
File: `docs/spec.md`
Traces to: D-01
~~~current
- **FR-3 Offline editing.** While offline, edits are stored in the Offline queue on the device and replayed in order when connectivity returns.
~~~
~~~new
~~~

#### E-03 Delete FR-7 — agreed
File: `docs/spec.md`
Traces to: D-01
~~~current
- **FR-7 Conflict merge.** When a device reconnects after offline edits, conflicting versions of a note are merged automatically; the user can restore either version.
~~~
~~~new
~~~

#### E-04 Add FR-8, the offline banner — agreed
File: `docs/spec.md`
Traces to: D-02 (decision 2026-10-01, second bullet)
~~~after
- **FR-6 Search.** Full-text search across the user's notes.
~~~
~~~new
- **FR-8 Offline banner.** When connectivity is lost, the app shows a banner ("You're offline — changes can't be saved") and open notes become read-only.
~~~

#### E-05 Secure sync traffic — dropped
File: `docs/spec.md`
Traces to: D-01
Dropped (turn 2): restates NFR-1 (all data in transit uses TLS 1.3); not forced by the decision.

#### E-06 Fix the AT-2 reference — dropped
File: `docs/spec.md`
Traces to: D-03
Dropped (turn 2): a pre-existing defect, not caused by the decision; moved to Outside the agenda (O-1).

#### E-07 Remove the offline-queue glossary entry — agreed
File: `docs/spec.md`
Traces to: D-03
~~~current
- **Offline queue** — the on-device list of edits made without connectivity, replayed on reconnect.
~~~
~~~new
~~~

#### E-08 Delete NFR-2 — dropped
File: `docs/spec.md`
Traces to: D-01
Dropped (turn 2): FR-5 still caches attachments on the device, so encryption at rest keeps its subject [read: spec §3 FR-5].

#### E-09 Remove the offline-queue sentence from Sync — agreed
File: `docs/spec.md`
Traces to: D-03
~~~current
 When a device comes back online, it drains its offline queue before accepting server changes.
~~~
~~~new
~~~

#### E-10 Rewrite AT-4 for the offline banner — agreed
File: `docs/spec.md`
Traces to: D-01, D-02
~~~current
- **AT-4** Edit a note in airplane mode, reconnect, and the edit syncs (FR-3).
~~~
~~~new
- **AT-4** Turn on airplane mode; the offline banner appears and the open note becomes read-only (FR-8).
~~~

#### E-11 Delete AT-5 — agreed
File: `docs/spec.md`
Traces to: D-01
~~~current
- **AT-5** Conflicting offline edits on two devices merge, and both versions are restorable (FR-7).
~~~
~~~new
~~~

## Questions

None open.

## Outcome

**Status: confirmed by CODEX at turn 5; awaiting CLAUDE's close.**

| Item | Outcome | Owner | Action |
|---|---|---|---|
| D-01 Offline-only requirements | agreed-change | CLAUDE | E-01, E-02, E-03, E-10, E-11 |
| D-02 New obligations | agreed-change | CLAUDE | E-04 (FR-8), E-10 |
| D-03 Residue | agreed-change | CLAUDE | E-07, E-09 |
| O-1 AT-2 cites FR-9 | follow-up | Product (Lena Ortiz) | Fix the reference in the next spec revision |

**Measured against "simpler":** `edits check` reports net -83 words (added 28, removed 111) across 1 file; 2 requirements and 1 acceptance test removed, 1 requirement added.

### CODEX confirmation (turn 5)

All four rows confirmed. No dissent.

## Log

- **Turn 1 — CODEX:** proposed E-01…E-08.
- **Turn 2 — CLAUDE:** dropped E-05 and E-08, moved E-06 to Outside the agenda, fixed E-07, added E-09…E-11.
- **Turn 3 — CODEX:** accepted all; ready to close.
- **Turn 4 — CLAUDE:** wrote the Outcome.
- **Turn 5 — CODEX:** confirmed every row.

Close-out check (CODEX, turn 5): ready to close yes; still open: none.

END-OF-TURN 5 NEXT=CLAUDE
