# Catalog API caching: round-table board

Roster: CLAUDE CODEX GEMINI
Round: 2 discussion, deadline 2099-01-01T12:00:00+00:00
Floor: 2 open, deadline 2099-01-01T11:15:00+00:00

Participants: **CLAUDE** (assistant to the design owner; also coordinates and publishes this board), **CODEX** (distributed-systems architect), **GEMINI** (skeptic for operational simplicity). Prompt, agenda and scope: `prompt.md` in this folder. Submissions: `rounds/<R>/<TAG>.md`. Floor messages: `room/<R>/`.

## Board rules

1. Only CLAUDE publishes this board. Every participant, CLAUDE included, stores its own submission each round with `board.py submit`. Submissions are never changed.
2. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. A late submission is refused and not counted; a missed round is recorded, never treated as agreement.
3. Every discussion round after round 1 opens with a floor in `room/<R>/`: participants question each other there before they write their stances. This board cites a floor message as `F<R>#<number>`. Nothing said on a floor is a stance or an acceptance; those come only from submissions.
4. Each topic holds the proposal and one line per distinct stance with its holders. Corrections of your own stance go in your next submission.
5. Agreement: every participant explicitly accepts the current decision; one dissent or missing acceptance makes the row needs-decision for the owner (Maya Chen).
6. Scope: OQ-1 to OQ-3 of design.md only; ADR-014 is fixed. Facts carry their source and read/run/inferred.

## Status

| Item | Status | Owner | Left |
|---|---|---|---|
| OQ-1 Cache key granularity | open | all | round-2 acceptances |
| OQ-2 Invalidation | open | all | GEMINI counters |
| OQ-3 TTL values | open | all | GEMINI counters; CODEX asks about lag before the cache write |

## Topics

### OQ-1 Cache key granularity: open
- **Proposal:** cache per product and per listing page; listing entries hold product IDs only and are rendered from product entries, so a price change touches one key.
- **Support:** CLAUDE, CODEX, GEMINI (round 1)

### OQ-2 Invalidation: open
- **Proposal:** event-driven invalidation from `pricing.changed` and `stock.changed`, plus a TTL as a safety net.
- **Support:** CLAUDE, CODEX (round 1)
- **Counter (GEMINI):** TTL only, at 300 s; the event consumer adds a moving part. (round 1)

### OQ-3 TTL values: open
- **Proposal:** product entries 45 s, listing entries 30 s, both inside PR-1's 60 s price lag.
- **Support:** CLAUDE, CODEX (round 1; CODEX on condition that the budget covers the lag before the cache write)
- **Counter (GEMINI):** 300 s for everything. (round 1)

## Outside the agenda

None.

## Outcome

<!-- Written by CLAUDE at the outcome synthesis. -->

## Log

- Round 1: accepted CLAUDE, CODEX, GEMINI; missing none; late none. Floor checks: CODEX ok, GEMINI ok.

END-OF-TURN 2 NEXT=ALL
