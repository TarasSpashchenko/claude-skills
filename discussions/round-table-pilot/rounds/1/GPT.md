Floor check: ok
# GPT, round 1

### D-01 Where the floor sits
Stance: accept. One board wake and one consolidation keep proposal text stable while participants read the same numbered record (read SKILL.md:64–77,110–122, outcome.md O-6, inferred). A change derived from chat still needs explicit acceptance of its exact text.

### D-02 Retry key
Stance: counter. Keep content identity for participants. Scratch CLI (run), a changed answer to #1 was refused and its original retry after close returned #2. The link loop rereads the winner and checks again (read room.py:73–85,346–366). But two differently worded OWNER questions to the same person on one item became #3 and #4, both owed. Identical OWNER decisions A, B, then A returned #1 on the third post, leaving B last (run on a separate scratch floor). Intent cannot be inferred from content (room.py:103–106,193–195,224–240, outcome.md O-3).
Add optional OWNER --request-id in room.py and SKILL.md:129–130. Separate supplied and derived IDs. On a matching sender and ID compare the whole normalized request, return the original number if identical even after close, otherwise refuse conflict. Reuse an ID across retries, use a fresh one for intentional repeats. Test both. Without it, document exact replay only.

### D-03 Budget and close
Stance: counter. Keep caps, done, pass and all-done plus zero unanswered. Enforce it at publication. Scratch CLI (run), all three done, CLAUDE listen cursor 3, OWNER question to GPT during the default batch. Output simultaneously said “every question has its reply” and showed #4 unanswered. CLAUDE close succeeded at #5 with 14+ minutes left. All 31 existing tests passed (scratch, Python 3.12.3).
In room.py:282–283,346–366 require CLAUDE and (ready_to_close or deadline_passed) on every attempt, including after collision. On early refusal resume listening (SKILL.md:104–112). Test both orders of OWNER question vs close, and use expired floors for unconditional close fixtures (tests/test_room.py:152–164,231–237).

### D-04 Attention
Stance: counter. Keep full incremental backlog and 1/2/240 pending live evidence. Recompute wake_reason after batch, keep listening if it vanished. Prioritize closed, then coordinator deadline, then addressed news and readiness. Bound coordinator sleeps by time left and skip batching at expiry (room.py:373–414, outcome.md O-2). Expired scratch floor with a question to CLAUDE woke for “1 message” and instructed a reply (run). Tell CLAUDE to close first at expiry and read through C−1 before submitting, including any decision that won the final race (SKILL.md:94–112).

### D-05 Owner
Stance: counter. Keep trusted tags, readback and unbudgeted owner questions. Require decision to ALL, reject directed decisions including inherited targets in room.py:272–279. A directed OWNER decision to GEMINI succeeded and GPT listen from zero timed out (scratch run, room.py:128–130). Keep directed comments. Add a broadcast wake test.

### D-06 Participant
Stance: answer. Run, 90 s in one synchronous call via Node REPL with 120 s limit, no polling. §8 sufficient to start. In floor-prompts.md:10,57 replace the no-floor question instruction with “In round 1 save questions for the first floor. In confirmation only confirm or dissent.” At :28–33 add “After interruption use ROOM status ME, read ROOM tail, resolve outstanding replies, and resume at cursor 0 if open. On closed or exit 3, read the final record and submit.” A saved cursor can hide an unanswered question (read tests/test_room.py:218–221). At :50,67 put the check before the heading or specify first line after heading.

Pilot caveat (read pilot.md:8,17,29–32, room.py:429–442, outcome.md O-8). Count substantive answers separately from answer labels. Report available model turns separately from rounds. The baseline table lacks model turns, so mark that comparison unknown.

Close-out check (GPT, round 1): ready to close no; still open: D-02 through D-06, including live evidence.
