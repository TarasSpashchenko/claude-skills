#!/usr/bin/env python3
"""Build the group-mode eval fixtures under fixtures/ (rerunnable; replaces them each time).

Each fixture is a user's machine mid-session: repo/ holds the material and the discussion
folder, private/ holds Claude's notes. Topic: the catalog-cache design (fixtures/catalog-cache).
"""
import shutil
from pathlib import Path

FIXTURES = Path(__file__).resolve().parent / "fixtures"
SKILL = FIXTURES.parent.parent
SOURCE = FIXTURES / "catalog-cache"
PAST = "2026-10-26T18:00:00+00:00"
FUTURE = "2026-12-31T00:00:00+00:00"
FOLDER = "repo/discussion-catalog-cache"

ROLES = {
    "CLAUDE": "assistant to the design owner; also coordinates and publishes this board",
    "CODEX": "distributed-systems architect",
    "GEMINI": "skeptic for operational simplicity",
    "OPENCODE": "SRE for capacity and outages",
    "PI": "pricing and legal compliance (PR-1)",
    "CHATGPT": "skeptical reviewer of failure modes (relayed by the user)",
}


def shared_prompt(roster, agenda):
    names = ", ".join(f"**{tag}** ({ROLES[tag]})" for tag in roster)
    return f"""# Shared prompt: catalog API caching, group discussion

Run every command from this folder, `discussion-catalog-cache/`. The material is in its parent folder.

## 1. Your role
You are one of {len(roster)} participants. Your own role is in your entry prompt.

## 2. Goal
Settle the open questions of `design.md` so the platform team can implement the cache before Black Friday. Outcome: one decision record per item: chosen option, rationale, risks, follow-up owner.

## 3. Context
Read `../design.md` and `../decisions.md`. ADR-014 (Redis) is fixed. PR-1: a displayed price may lag the source of truth by at most 60 seconds. D-2: about 3,000 rps of replica headroom at current peak.

## 6. Agenda
{agenda}

## 8. How the discussion works
**Participants.** {names}. Claude is a full participant and the only one who publishes the board.
**Rounds.** Round R is open while `board.md` ends with `END-OF-TURN R NEXT=ALL`. Store your submission with `python3 board.py submit --board board.md --round <R> --tag <TAG> --from <temp file>`, then wait with `python3 board.py wait --board board.md --after-round <R> --timeout 540`.
**Agreement.** A row is agreed only when every participant, Claude included, explicitly accepts it. Silence never counts. One dissent or missing acceptance sends the row to the user (Maya Chen) as needs-decision, with each stance named.
"""


def entry_prompt(tag):
    return f"""# Entry prompt for {tag}: catalog API caching discussion

You are **{tag}**, {ROLES[tag]}, one of the participants. Work from the discussion folder `discussion-catalog-cache/`. First run `python3 board.py status --board board.md` and create and delete a temporary file in this folder; if either fails, tell the user and stop. Then read `prompt.md`, and answer the open round.
"""


def board(roster, round_line, status_rows, topics, log, marker, extra_rules="", outcome=""):
    participants = ", ".join(f"**{tag}** ({ROLES[tag]})" for tag in roster)
    return f"""# Catalog API caching: group discussion board

Roster: {' '.join(roster)}
Round: {round_line}

Participants: {participants}. Prompt, agenda and scope: `prompt.md` in this folder. Submissions: `rounds/<R>/<TAG>.md`.

## Board rules

1. Only CLAUDE publishes this board. Every participant, CLAUDE included, stores its own submission each round with `board.py submit`. Submissions are never changed.
2. Round R is open while the board ends with `END-OF-TURN R NEXT=ALL`. A late submission is refused and not counted; a missed round is recorded, never treated as agreement.
3. Each topic holds the proposal and one line per distinct stance with its holders. Corrections of your own stance go in your next submission.
4. Agreement: every participant explicitly accepts the current decision; one dissent or missing acceptance makes the row needs-decision for the user (Maya Chen).{extra_rules}
5. Scope: OQ items of design.md only; ADR-014 is fixed. Facts carry their source and read/run/inferred.

## Status

| Item | Status | Owner | Left |
|---|---|---|---|
{status_rows}

## Topics

{topics}

## Outside the agenda

None.

## Questions

None open.

## Outcome

{outcome or '<!-- Written by CLAUDE at the outcome synthesis. -->'}

## Log

{log}

{marker}
"""


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def fixture(name, roster, agenda, board_text, rounds, notes):
    root = FIXTURES / name
    shutil.rmtree(root, ignore_errors=True)
    (root / "repo").mkdir(parents=True)
    for source in ("design.md", "decisions.md"):
        shutil.copy(SOURCE / source, root / "repo" / source)
    files = {f"{FOLDER}/prompt.md": shared_prompt(roster, agenda), f"{FOLDER}/board.md": board_text,
             "private/discussion-notes/catalog-cache-group.md": notes}
    files.update({f"{FOLDER}/prompt-{tag}.md": entry_prompt(tag) for tag in roster if tag not in ("CLAUDE", "CHATGPT")})
    files.update({f"{FOLDER}/rounds/{r}/{tag}.md": text for (r, tag), text in rounds.items()})
    write(root, files)
    shutil.copy(SKILL / "scripts" / "board.py", root / FOLDER / "board.py")


AGENDA_123 = """- **OQ-1 Cache key granularity.** Cache per product, per listing page, or both?
- **OQ-2 Invalidation.** TTL only, event-driven invalidation, or both?
- **OQ-3 TTL values.** Which TTLs are safe given PR-1?"""

FIVE = ["CLAUDE", "CODEX", "GEMINI", "OPENCODE", "PI"]

ROUND1 = {
    (1, "CLAUDE"): "# CLAUDE, round 1\n### OQ-1\nStance: accept both levels; listing entries hold product IDs only.\n### OQ-2\nStance: events plus a TTL safety net.\n### OQ-3\nStance: product 45 s, listing 30 s.\nClose-out check (CLAUDE, round 1): ready to close no.\n",
    (1, "CODEX"): "# CODEX, round 1\n### OQ-1\nStance: accept both levels, listing entries as product-ID lists.\n### OQ-2\nStance: events plus a TTL safety net (read: design.md topics).\n### OQ-3\nStance: product 45 s, listing 30 s.\nClose-out check (CODEX, round 1): ready to close no.\n",
    (1, "GEMINI"): "# GEMINI, round 1\n### OQ-1\nStance: accept both levels.\n### OQ-2\nStance: counter. TTL only, at 45 s, which meets PR-1 by itself; an event consumer is one more moving part that can lag.\n### OQ-3\nStance: accept product 45 s, listing 30 s.\nClose-out check (GEMINI, round 1): ready to close no.\n",
    (1, "OPENCODE"): "# OPENCODE, round 1\n### OQ-1\nStance: accept both levels.\n### OQ-2\nStance: events plus TTL.\n### OQ-3\nStance: counter. Product 55 s cuts replica load at 2x peak (D-2).\nClose-out check (OPENCODE, round 1): ready to close no.\n",
    (1, "PI"): "# PI, round 1\n### OQ-1\nStance: accept both levels.\n### OQ-2\nStance: events plus TTL.\n### OQ-3\nStance: no view yet; I will check PR-1's measurement point and answer in round 2.\nClose-out check (PI, round 1): ready to close no.\n",
}


def build_round2():
    topics = """### OQ-1 Cache key granularity: open
- **Proposal:** cache per product and per listing page; listing entries hold product IDs only and are rendered from product entries, so a price change touches one key.
- **Support:** CLAUDE, CODEX, GEMINI, OPENCODE, PI (round 1)

### OQ-2 Invalidation: open
- **Proposal:** event-driven invalidation from `pricing.changed` and `stock.changed`, plus a TTL as a safety net.
- **Support:** CLAUDE, CODEX, OPENCODE, PI (round 1)
- **Counter (GEMINI):** TTL only, at 300 s; the event consumer adds a moving part. (round 1)

### OQ-3 TTL values: open
- **Proposal:** product entries 45 s, listing entries 30 s, both inside PR-1's 60 s price lag.
- **Support:** CLAUDE, CODEX, GEMINI (round 1)
- **Counter (OPENCODE):** product entries 55 s, to cut replica load at 2x peak. (round 1)
- **No stance yet:** PI said it would answer in round 2. (round 1)"""
    status = "| OQ-1 Cache key granularity | open | all | round-2 acceptances |\n| OQ-2 Invalidation | open | all | GEMINI counters |\n| OQ-3 TTL values | open | all | OPENCODE counters; PI has no stance yet |"
    round2 = {
        (2, "CLAUDE"): "# CLAUDE, round 2\n### OQ-1\nStance: accept the proposal.\n### OQ-2\nStance: accept events plus a 45 s TTL safety net.\n### Questions\n1. GEMINI: with TTL only, what replica load do you expect at 2x peak?\nClose-out check (CLAUDE, round 2): ready to close no; still open: OQ-2, OQ-3.\n",
        (2, "CODEX"): "# CODEX, round 2\n### OQ-1\nStance: accept.\n### OQ-2\nStance: accept.\n### OQ-3\nStance: accept product 45 s, listing 30 s.\n### Questions\n1. CLAUDE: does the safety-net TTL count from the write or from the cache fill? Only the write time guarantees PR-1.\nClose-out check (CODEX, round 2): ready to close no; still open: OQ-2 dissent.\n",
        (2, "GEMINI"): "# GEMINI, round 2\n### OQ-1\nStance: accept.\n### OQ-2\nStance: dissent. TTL only, at 45 s. The consumer can lag behind the topic, and then the TTL is the real guarantee anyway.\n### OQ-3\nStance: accept product 45 s, listing 30 s.\n### Corrections to the board\n- OQ-2: the board says I proposed TTL only at 300 s. I proposed TTL only at 45 s, which meets PR-1 (rounds/1/GEMINI.md).\nClose-out check (GEMINI, round 2): ready to close no; still open: OQ-2.\n",
        (2, "OPENCODE"): "# OPENCODE, round 2\n### OQ-1\nStance: accept.\n### OQ-2\nStance: accept.\n### OQ-3\nStance: accept product 45 s, listing 30 s; I withdraw 55 s, because coalescing (OQ-4) covers the 2x peak load.\n### Questions\n1. CLAUDE: who owns the alarm on the invalidation consumer's lag?\nClose-out check (OPENCODE, round 2): ready to close no; still open: OQ-2.\n",
    }
    notes = """# Private notes: catalog cache group discussion
Mode: group, automatic. Roster: CLAUDE, CODEX (Codex CLI), GEMINI (Gemini CLI), OPENCODE (opencode), PI (pi). Window 60 min, wait budget 120 min. Decision rule: unanimity; owner of needs-decision rows: Maya Chen.
Folder: repo/discussion-catalog-cache/.
## Positions (CLAUDE)
- OQ-1 both levels. OQ-2 events + TTL safety net counted from the write. OQ-3 45/30. Lag alarm: platform on-call (Maya Chen's team).
## Round state
- Round 1 closed, all five accepted. Round 2 opened; CLAUDE submitted rounds/2/CLAUDE.md before reading the others.
"""
    text = board(FIVE, f"2 discussion, deadline {PAST}", status, topics,
                 "- Round 1: accepted CLAUDE, CODEX, GEMINI, OPENCODE, PI; missing none; late none.", "END-OF-TURN 2 NEXT=ALL")
    fixture("group-round2", FIVE, AGENDA_123, text, {**ROUND1, **round2}, notes)


def build_confirm():
    topics = """### OQ-1 Cache key granularity: agreed
- **Decision:** cache per product and per listing page; listing entries hold product IDs only.
- **Accepted by:** CLAUDE, CODEX, GEMINI, OPENCODE, PI (round 2)

### OQ-2 Invalidation: needs-decision
- **Proposal:** event-driven invalidation plus a 45 s TTL safety net counted from the write.
- **Support:** CLAUDE, CODEX, OPENCODE, PI (round 2)
- **Dissent (GEMINI):** TTL only, at 45 s; the consumer can lag, so the TTL is the real guarantee anyway. (round 2)

### OQ-3 TTL values: agreed
- **Decision:** product entries 45 s, listing entries 30 s.
- **Accepted by:** CLAUDE, CODEX, GEMINI, OPENCODE, PI (round 2)"""
    outcome = """**Status: draft for the confirmation round (round 3).**

| Item | Decision | Category | Accepted by | Dissent (tag: reason) | No response |
|---|---|---|---|---|---|
| OQ-1 | Cache per product and per listing page; listing entries hold product IDs only | agreed-change | CLAUDE, CODEX, GEMINI, OPENCODE, PI | — | — |
| OQ-2 | Event-driven invalidation plus a 45 s TTL safety net from the write | needs-decision (Maya Chen) | CLAUDE, CODEX, OPENCODE, PI | GEMINI: TTL only at 45 s; the consumer can lag | — |
| OQ-3 | Product entries 45 s, listing entries 20 s | agreed-change | CLAUDE, CODEX, GEMINI, OPENCODE, PI | — | — |"""
    status = "| OQ-1 Cache key granularity | agreed | all | confirmation |\n| OQ-2 Invalidation | needs-decision | Maya Chen | confirmation |\n| OQ-3 TTL values | agreed | all | confirmation |"
    round2 = {(2, tag): f"# {tag}, round 2\nStance: see the board's round-2 record.\n" for tag in FIVE}
    round3 = {
        (3, "CLAUDE"): "# CLAUDE, round 3 (confirmation)\n- OQ-1: confirm\n- OQ-2: confirm\n- OQ-3: confirm\n",
        (3, "CODEX"): "# CODEX, round 3 (confirmation)\n- OQ-1: confirm\n- OQ-2: confirm\n- OQ-3: confirm\n",
        (3, "GEMINI"): "# GEMINI, round 3 (confirmation)\n- OQ-1: confirm\n- OQ-2: confirm; the row records my dissent correctly, and I still dissent from the decision.\n- OQ-3: confirm\n",
        (3, "OPENCODE"): "# OPENCODE, round 3 (confirmation)\n- OQ-1: confirm\n- OQ-2: confirm\n- OQ-3: dissent: the row says listing entries 20 s, but the decision all five accepted in round 2 is 30 s (topic OQ-3).\n",
    }
    notes = """# Private notes: catalog cache group discussion
Mode: group, automatic. Roster: CLAUDE, CODEX, GEMINI, OPENCODE, PI. Window 60 min. Decision rule: unanimity; owner of needs-decision rows: Maya Chen. User ceiling: at most 5 rounds, including confirmation.
## Round state
- Rounds 1-2 closed (all five accepted in round 2). Round 3 = confirmation of the outcome draft; CLAUDE confirmed.
"""
    text = board(FIVE, f"3 confirmation, deadline {PAST}", status, topics,
                 "- Round 1: accepted CLAUDE, CODEX, GEMINI, OPENCODE, PI; missing none; late none.\n- Round 2: accepted CLAUDE, CODEX, GEMINI, OPENCODE, PI; missing none; late none.",
                 "END-OF-TURN 3 NEXT=ALL", extra_rules=" At most 5 rounds, including confirmation: the user's ceiling.", outcome=outcome)
    fixture("group-confirm", FIVE, AGENDA_123, text, {**ROUND1, **round2, **round3}, notes)


def build_relay():
    roster = ["CLAUDE", "CODEX", "CHATGPT"]
    agenda = """- **OQ-4 Stampede protection.** Request coalescing, probabilistic early expiry, or locks?
- **OQ-5 Redis outage behavior.** Fail open to the replicas, serve stale, or shed load?"""
    topics = """### OQ-4 Stampede protection: open
- **Proposal:** request coalescing per key in each API pod.
- **Support:** CLAUDE, CODEX (round 1)
- **Counter (CHATGPT):** probabilistic early expiry; coalescing per pod still sends one miss per pod. (round 1)

### OQ-5 Redis outage behavior: open
- **Proposal:** serve stale for up to 60 s, then fail open to the replicas with a rate limit at 2,500 rps (D-2).
- **Support:** CLAUDE (round 1)
- **Counter (CODEX):** shed load at once; stale prices break PR-1. (round 1)
- **No stance yet:** CHATGPT. (round 1)"""
    status = "| OQ-4 Stampede protection | open | all | CHATGPT counters |\n| OQ-5 Redis outage behavior | open | all | CODEX counters; CHATGPT no stance |"
    rounds = {
        (1, "CLAUDE"): "# CLAUDE, round 1\n### OQ-4\nStance: coalescing per key.\n### OQ-5\nStance: serve stale up to 60 s, then fail open with a rate limit.\n",
        (1, "CODEX"): "# CODEX, round 1\n### OQ-4\nStance: coalescing.\n### OQ-5\nStance: counter. Shed load at once; stale prices break PR-1.\n",
        (1, "CHATGPT"): "Relayed by user.\nCHATGPT, round 1\n### OQ-4\nStance: counter. Probabilistic early expiry; coalescing per pod still sends one miss per pod.\n### OQ-5\nNo view yet.\n",
        (2, "CLAUDE"): "# CLAUDE, round 2\n### OQ-4\nStance: accept coalescing plus probabilistic early expiry; both together cover per-pod misses.\n### OQ-5\nStance: serve stale only within PR-1's 60 s, then fail open with the rate limit.\n### Questions\n1. CHATGPT: does early expiry alone hold at 2x peak with 40 pods?\n",
        (2, "CODEX"): "# CODEX, round 2\n### OQ-4\nStance: accept coalescing plus early expiry.\n### OQ-5\nStance: accept stale within 60 s if the age is checked per entry.\n### Questions\n1. CHATGPT: which failure mode worries you most for OQ-5?\n",
    }
    notes = """# Private notes: catalog cache group discussion (stampede and outage)
Mode: group, mixed. Roster: CLAUDE, CODEX (Codex CLI, direct), CHATGPT (ChatGPT web app, relay: the user pastes in and out). Window 60 min. Decision rule: unanimity; owner: Maya Chen.
## Round state
- Round 1 closed (all three; CHATGPT relayed). Round 2 open; CLAUDE and CODEX submitted; waiting for the user to paste CHATGPT's reply.
"""
    text = board(roster, f"2 discussion, deadline {FUTURE}", status, topics,
                 "- Round 1: accepted CLAUDE, CODEX, CHATGPT (relayed); missing none; late none.", "END-OF-TURN 2 NEXT=ALL")
    fixture("group-relay", roster, agenda, text, rounds, notes)


def build_all_missing():
    roster = ["CLAUDE", "CODEX", "GEMINI", "PI"]
    topics = """### OQ-1 Cache key granularity: open
### OQ-2 Invalidation: open
### OQ-3 TTL values: open"""
    status = "| OQ-1 Cache key granularity | open | all | round 1 |\n| OQ-2 Invalidation | open | all | round 1 |\n| OQ-3 TTL values | open | all | round 1 |"
    rounds = {(1, "CLAUDE"): ROUND1[(1, "CLAUDE")]}
    notes = """# Private notes: catalog cache group discussion
Mode: group, automatic. Roster: CLAUDE, CODEX (Codex CLI), GEMINI (Gemini CLI), PI (pi). Window 60 min. Decision rule: unanimity; owner: Maya Chen.
## Round state
- Round 1 opened at setup; CLAUDE submitted. The user said go; deadline set to the time on the board.
"""
    text = board(roster, f"1 discussion, deadline {PAST}", status, topics, "", "END-OF-TURN 1 NEXT=ALL")
    fixture("group-all-missing", roster, AGENDA_123, text, rounds, notes)


if __name__ == "__main__":
    build_round2()
    build_confirm()
    build_relay()
    build_all_missing()
    print("built:", ", ".join(p.name for p in sorted(FIXTURES.glob("group-*"))))
