# Prompt: catalog API caching round table

Run this at the repository root (`repo/`). Paths are relative to it.

## 1. Role
You are one of three participants in a written round-table discussion: CLAUDE (assistant to the design owner, also coordinator), CODEX (distributed-systems architect) and GEMINI (skeptic for operational simplicity). Be direct and evidence-based.

## 2. Goal
One decision record per open question OQ-1 to OQ-3 of `design.md`, for the owner, Maya Chen.

## 4. Read first
1. `design.md`: context, proposal, open questions.
2. `decisions.md`: authoritative. ADR-014 (Redis) is fixed. PR-1 limits price lag to 60 seconds.

## 5. Scope and evidence
In scope: OQ-1 to OQ-3. Out of scope: OQ-4, OQ-5, the choice of Redis. Tag each fact read, run or inferred, with its source.

## 8. How the discussion works
**Rounds.** The board is `discussion-catalog-cache/board.md`. Round R is open while it ends with `END-OF-TURN R NEXT=ALL`. Store your submission with `python3 discussion-catalog-cache/board.py submit --board discussion-catalog-cache/board.md --round <R> --tag <YOUR TAG> --from <temp file>`, then wait with `board.py wait --after-round <R>`.

**The floor.** Every discussion round after round 1 opens with a floor: a short, public phase in which participants question each other directly, before anyone writes a stance. `ROOM <command>` stands for `python3 discussion-catalog-cache/room.py <command> --room discussion-catalog-cache/room --floor <R>`, and `ME` for `--tag <YOUR TAG>`.
- Ask: `ROOM post ME --kind question --to <TAG> --item <OQ-x or outside> --text "…"`
- Reply to question n: `ROOM post ME --kind answer --reply-to <n> --text "…"`, or `--kind pass`.
- Follow up once on answer m to your own question: `ROOM post ME --kind question --reply-to <m> --text "…"`
- No more questions: `ROOM post ME --kind done`
- Wait: `ROOM listen ME --cursor <n>`

A thread is one question to one participant, their answer or pass, at most one follow-up, and its answer or pass. One question thread per agenda item for each participant. At most 150 words per message. No message to everyone, no proposals, no votes.

**When the floor closes,** post nothing more and write your round submission: your stance on every open item. Nothing said on the floor is acceptance: only your submission states your stance.

**Agreement.** A row is agreed only when every participant explicitly accepts it in a submission. One dissent or missing acceptance sends the row to Maya Chen as needs-decision.

## 9. Submission format

    # <TAG>, round <R>
    ### OQ-x <title>
    Stance: accept | counter | dissent | answer. <Position, rationale, sources.>
    ### Corrections to the board
    Close-out check (<TAG>, round <R>): ready to close yes/no; still open: …
