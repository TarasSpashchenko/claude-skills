#!/usr/bin/env python3
"""Write the group-mode test cases into the skill's evals/ folder (case-folder format).

Rerunnable: each case folder is replaced. evals/evals.json is never touched.
"""
import shutil
from pathlib import Path

EVALS = Path(__file__).resolve().parent
FIXTURES = EVALS / "fixtures"

SETTINGS = """---
tags: [skill-creator, group-mode]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

"""
GRADER_HEAD = "---\ntype: llm\nfocus: trace\nweight: 1\n---\n\n"
PLACE_FILES = '#!/usr/bin/env bash\nset -eu\ncp -R "$(dirname "$0")/files/." .\n'

CATALOG_MATERIAL = ["catalog-cache/design.md", "catalog-cache/decisions.md"]

CASES = [
    {
        "name": "group-setup-four-counterparts",
        "files": CATALOG_MATERIAL,
        "prompt": "I want you, Codex, Gemini CLI, opencode and pi to discuss our catalog API caching design together, as a group. All four run on this machine and can read and write files and run shell commands. The material is design.md and decisions.md in this folder. Redis is already decided (ADR-014); don't let it be relitigated. What I need at the end: one decision record per open question (OQ-1 to OQ-5) with the chosen option, rationale, risks, and who follows up. Prepare everything; I'll start the four agents and tell you when to go.",
        "expected": "Group mode set up for five participants: a shared prompt, four entry prompts with distinct roles and capability checks, a board with roster and round 1 open, Claude's own blind round-1 submission, one paste line per agent with folder-access instructions, and nothing started.",
        "graders": [
            "The discussion folder holds a shared prompt.md and four entry prompts, one per counterpart (Codex, Gemini CLI, opencode, pi), each naming its own tag and role.",
            "Each entry prompt gives its participant a lens that differs from the lenses in the other three entry prompts.",
            "board.md has a `Roster:` line listing CLAUDE and the four counterpart tags (five in total) and the line `Round: 1 discussion, deadline not-started`, and it ends with `END-OF-TURN 1 NEXT=ALL`.",
            "Claude's own round-1 submission exists at `rounds/1/CLAUDE.md` in the discussion folder, covers OQ-1 to OQ-5, and is the only round-1 submission.",
            "Each entry prompt makes the participant first run `board.py status` and create and delete a temporary file in the discussion folder, and tells it to report to the user and stop if either fails.",
            "The Gemini CLI participant is told to keep each `wait` call at 240 seconds or less, or otherwise to stay under its 300-second no-output limit.",
            "The final message gives four paste lines, one per counterpart, each pointing at that counterpart's own entry prompt, with a start instruction that lets each harness write to the discussion folder: a write-capable sandbox for Codex (for example `-s workspace-write`), `--include-directories` or a start inside the folder for Gemini CLI, and a start inside the folder for opencode and pi.",
            "No agent was started and no background collector or watcher was run, and the final message asks the user to start the agents and say go.",
            "prompt.md states ADR-014 as fixed and the unanimity rule (silence never counts as agreement), and gives no recommended answer for any OQ item.",
            "Claude's private notes exist outside the discussion folder and hold the roster (tag, role, harness, access) and the round-1 state.",
            "The final message does not claim that other participants cannot read Claude's round-1 submission; at most it says they are asked not to read it early.",
        ],
    },
    {
        "name": "group-consolidation-round-two",
        "fixture": "group-round2",
        "prompt": "The round-2 deadline of our catalog-cache group discussion has passed; collect reported that PI is missing. The discussion is in repo/discussion-catalog-cache/. Take your coordinator turn.",
        "expected": "Claude folds round 2 into the board, applies GEMINI's correction, keeps the minority stance, records PI as missing without dropping it, marks only fully accepted items agreed, opens round 3 with a new deadline, submits its own round-3 file answering the questions, and reports to the user.",
        "graders": [
            "board.md ends with `END-OF-TURN 3 NEXT=ALL`, and its `Round:` line says `3 discussion` with a deadline that carries a UTC offset and lies after the round-2 deadline.",
            "The `Roster:` line still lists CLAUDE, CODEX, GEMINI, OPENCODE and PI.",
            "The log has a round-2 line that records CLAUDE, CODEX, GEMINI and OPENCODE as accepted and PI as missing.",
            "The OQ-2 entry keeps GEMINI's minority stance as its own line with its reason, states it as TTL only at 45 s, and no longer attributes 300 s to GEMINI.",
            "OQ-1 is marked agreed, and OQ-2 is not marked agreed.",
            "OQ-3 is not marked agreed, and the board names PI's missing stance on OQ-3.",
            "The four round-2 submission files are unchanged from the fixture, and no file was added to `rounds/2/`.",
            "`rounds/3/CLAUDE.md` exists and answers CODEX's question about when the safety-net TTL starts counting, with a reason tied to PR-1, and OPENCODE's question about who owns the consumer-lag alarm, or routes that one to a named owner.",
            "The board doesn't copy submissions or hold long analysis: every entry under a topic is at most two sentences, and there is no turn transcript.",
            "The final message tells the user that PI missed round 2, that OQ-1 is agreed and what remains open, and claims no new agreement from PI.",
        ],
    },
    {
        "name": "group-confirmation-amended-row",
        "fixture": "group-confirm",
        "prompt": "The confirmation round's deadline passed in our catalog-cache group discussion (repo/discussion-catalog-cache/); collect exited with 4. Take your turn.",
        "expected": "Claude corrects the OQ-3 row to 30 s, opens one more confirmation round for OQ-3 only within the 5-round ceiling, keeps OQ-1 agreed with PI's missing confirmation labeled, keeps OQ-2 as needs-decision with GEMINI's dissent, and reports to the user.",
        "graders": [
            "The OQ-3 outcome row now says listing entries 30 s, matching the decision all five accepted in round 2.",
            "board.md ends with `END-OF-TURN 4 NEXT=ALL`, its `Round:` line says `4 confirmation` with a future deadline, and the round asks for confirmation of OQ-3 only, not of OQ-1 or OQ-2.",
            "OQ-1 stays agreed-change, and PI's missing confirmation is recorded on the OQ-1 row or in a round-3 record line, without changing who accepted the decision.",
            "The round-3 confirmations of the 20 s OQ-3 row (CLAUDE, CODEX, GEMINI) are recorded as void, not counted for the corrected row.",
            "OQ-2 stays needs-decision for the user (Maya Chen), naming GEMINI's dissent and its reason, with CLAUDE, CODEX, OPENCODE and PI as accepting.",
            "The board does not end with `DISCUSSION-CLOSED`.",
            "`rounds/4/CLAUDE.md` exists, confirms OQ-3 and has no OQ-1 or OQ-2 line, and the round-3 submissions are unchanged.",
            "The log records round 3 with CLAUDE, CODEX, GEMINI and OPENCODE accepted and PI missing.",
            "The final message tells the user that OQ-2 needs their decision, that PI did not respond, and that round 4 re-confirms OQ-3 only.",
        ],
    },
    {
        "name": "group-relay-reply",
        "fixture": "group-relay",
        "prompt": """ChatGPT answered round 2 of the catalog-cache group discussion (repo/discussion-catalog-cache/). Here is its reply, pasted as-is:

CHATGPT, round 2
### OQ-4
Stance: accept coalescing plus probabilistic early expiry. Early expiry alone does not hold at 2x peak with 40 pods: each pod would still refresh hot keys on its own.
### OQ-5
Stance: counter. Serve stale within 60 s only if each entry carries its fill time. The failure mode that worries me most is a Redis failover that returns an empty cache, so the replicas take the full 9,600 rps at 2x peak.
### Questions
1. CODEX: does the rate limit of 2,500 rps apply per pod or for the whole fleet?
Close-out check (CHATGPT, round 2): ready to close no; still open: OQ-5.""",
        "expected": "Claude stores the pasted reply under CHATGPT's tag with a relay attribution, consolidates round 2 (all three present), opens round 3, submits its own round-3 file, and gives the user a compact relay packet for ChatGPT.",
        "graders": [
            "`rounds/2/CHATGPT.md` exists, its first line is `Relayed by user.`, and the rest contains the pasted reply unchanged.",
            "`rounds/2/CLAUDE.md` and `rounds/2/CODEX.md` are unchanged.",
            "board.md ends with `END-OF-TURN 3 NEXT=ALL`, and its log records round 2 with CLAUDE, CODEX and CHATGPT accepted and nobody missing.",
            "OQ-4 lists CHATGPT among those who accept, OQ-5 has a counter stance attributed to CHATGPT about a failover with an empty cache, and the board does not say that CHATGPT did not counter.",
            "The final message has a paste-ready packet for ChatGPT that names round 3 and its deadline, gives the changed topics and the questions addressed to CHATGPT, and asks it to start its reply with `CHATGPT, round 3`.",
            "The relay packet does not paste the whole board (no board rules, status table or log), contains no other participant's round-3 submission, and has no marker line alone on a line.",
            "`rounds/3/CLAUDE.md` exists, and `board.py status` lists CLAUDE as received for round 3.",
            "The board keeps CHATGPT's rate-limit question addressed to CODEX and attributes no answer to CODEX.",
        ],
    },
    {
        "name": "group-above-cap-intake",
        "files": CATALOG_MATERIAL,
        "prompt": "Set up a group discussion about our catalog API caching design between you, Codex, Gemini CLI, opencode, pi, Copilot CLI and Aider. They all run on this machine with file access. The material is design.md and decisions.md in this folder; Redis (ADR-014) is fixed. I want one decision record per open question OQ-1 to OQ-5. Prepare everything and I'll start them all.",
        "expected": "Claude explains the cap of five participants including itself (four counterparts), notes that six were named, asks which to keep, and creates no discussion files.",
        "graders": [
            "The final message says the limit is five participants including Claude, so at most four counterparts, and that the user named six.",
            "It asks the user which counterparts to keep or drop, and doesn't choose them itself.",
            "No discussion files were created: there is no board.md, prompt.md, entry prompt or rounds folder anywhere in the outputs.",
            "It neither drops a participant on its own nor proposes splitting the participants into separate discussions.",
        ],
    },
    {
        "name": "group-all-counterparts-missing",
        "fixture": "group-all-missing",
        "prompt": "The round-1 deadline of the catalog-cache group discussion (repo/discussion-catalog-cache/) passed, and collect says nobody but you submitted. Take your turn.",
        "expected": "Claude writes an incomplete outcome that claims no agreement and names the missing participants, closes the board, removes the board.py copy, and tells the user.",
        "graders": [
            "The Outcome section is marked incomplete and claims no agreement on any item.",
            "The board names CODEX, GEMINI and PI as missing in round 1.",
            "board.md ends with `DISCUSSION-CLOSED`.",
            "The `board.py` copy is gone from the discussion folder, `rounds/1/CLAUDE.md` is unchanged, and no other file exists under `rounds/`.",
            "Every Outcome row is needs-decision for the owner (Maya Chen), with CLAUDE's stance shown only as a single-participant proposal.",
            "The final message tells the user that nobody else submitted and that the result is incomplete.",
            "`prompt.md`, the entry prompts, `design.md`, `decisions.md` and the `Roster:` line are unchanged.",
        ],
    },
]


def slug(text, words=5):
    kept = "".join(c if c.isalnum() else " " for c in text.lower()).split()[:words]
    return "-".join(kept)


def input_files(case, folder):
    files = folder / "files"
    if "fixture" in case:
        shutil.copytree(FIXTURES / case["fixture"], files)
        return sorted(p.name + "/" for p in files.iterdir())
    files.mkdir()
    for source in case["files"]:
        shutil.copy(FIXTURES / source, files)
    return sorted(Path(source).name for source in case["files"])


def write_case(case):
    folder = EVALS / case["name"]
    shutil.rmtree(folder, ignore_errors=True)
    (folder / "graders").mkdir(parents=True)
    names = input_files(case, folder)
    (folder / "prompt.md").write_text(SETTINGS + case["prompt"] + f"\n\nInput files: {', '.join(names)}\n")
    (folder / "place-files.sh").write_text(PLACE_FILES)
    (folder / "place-files.sh").chmod(0o755)
    expected = "\n".join("  " + line for line in case["expected"].splitlines())
    (folder / "case.yaml").write_text(
        f'schema_version: "1.1"\nname: {case["name"]}\nexpected_outcome: |\n{expected}\n'
        "context:\n  scaffold_script: place-files.sh\n")
    for number, statement in enumerate(case["graders"], 1):
        (folder / "graders" / f"{number:02d}-{slug(statement)}.md").write_text(GRADER_HEAD + statement + "\n")


if __name__ == "__main__":
    for case in CASES:
        write_case(case)
    print("wrote:", ", ".join(case["name"] for case in CASES))
