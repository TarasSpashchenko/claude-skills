# GPT, round 1
Floor check: ok

### D-01 Implementation of the agreements
Stance: accept with two qualifications. *Read* against pilot outcome.md O-1–O-7. O-1 SKILL.md:43,120, O-2 :131 and test_room.py:206, O-3 room.py:284–290,353–373,394–414 and floor-prompts.md:23–26, O-4 room.py:380–391,417–434 and SKILL.md:112, O-7 pilot.md:16–18,34,51–54,64 match. O-5 broadcast holds but literal refusal of --reply-to is partial. *Run* on scratch copy, OWNER decision --item D-01 --reply-to 0 posted to ALL (room.py:212,533 treats 0 as omitted). Before merge require positive explicit reply numbers, test 0 refused. O-6 participant T-6 matches (floor-prompts.md:34,53,60,70,73), coordinator order ambiguous (D-03).

### D-02 Mechanics
Stance: counter. *Run* scratch copy, Python 3.12.3, 39/39 pass. All done, then OWNER question to GPT during CLAUDE's 2 s ready batch → listen timed out 124, close refused, GPT answered #4, next listen correctly woke ready, close #5, exact answer retry returned #4. *Read* test_room.py:184–204,220–236,240–357 covers sequential orders and other races. Before merge add deterministic tests injecting that question during batch and just before close's first link (losing close must reread and refuse).

- **Record failure.** *Run* OWNER comment with --item containing D-01, a literal newline, then D-02 posted successfully. Both status and CLAUDE close exited 1 with ValueError at room.py:117, even after expiry. *Read* :108–120,272–281,329–347 allow line breaks into immutable headers. Before merge reject any line separator recognized by splitlines in roster tags and item IDs at open and in posted header values before linking. Test rejected comment adds nothing, status and close still work, multiline bodies still round-trip.
- *Run* expire with GPT question to CLAUDE. Same output says close, owes answer, “has no pending questions” and ask or done. *Read* room.py:384–385,408–414, test_room.py:295–301. Before merge keep backlog and cursor, suppress action hints on coordinator deadline wake. Otherwise say “No replies to your own questions are pending” to distinguish obligations. Assert both cases.

### D-03 Texts
Stance: counter, before merge. *Read* SKILL.md:145–146 commands status in step 2 then tail “before the status” in step 3. Combine in execution order. On expired open floor close first per :112. *Run* tail through #1, OWNER decision #2, open status shows 2 messages but omits decision (room.py:465–479). In both resume texts specify “If status counts more messages than you read, run tail --from <n + 1> before acting. Advance the cursor only through messages actually read.”

Keep F9 log placement. *Inferred* from SKILL.md:74,113–123, floor-prompts.md:10,81, board can still say open between close and consolidation. Say “Floor: identifies this round's floor. If a post reports closed, read the remaining record and submit.” At floor-prompts.md:92 qualify “every discussion round after the first” to exclude confirmation.

### D-04 Merged wording
Stance: counter, before merge. *Read* group-mode.md:101–113 separates fidelity from acceptance. Add to SKILL.md:120 and floor-prompts.md:60 “At synthesis mark merged wording provisional. For that row explicitly accept the exact text or dissent, separately from confirming accuracy. Count only explicit acceptances. A substantive amendment needs fresh acceptance from everyone. Route any remaining gap to the owner.” *Inferred* this uses the next board per P-01b without an extra floor for wording alone.

### D-05 Remaining tradeoffs
Stance: counter on b only. *Run* --kind question … --kind done stored done with question body (room.py:210–211,530, pilot F2#5). Before merge reject repeated --kind before posting, test no file and follow-up still possible. Keep finality. *Inferred* later triggers for changes: (a) a blocked second peer costs a round or leaves an item unresolved, (c) measured timeout renewals waste turns on a harness supporting longer calls, (d) a missed step traced to length, (e) owner misses a floor restarting watch.

### D-06 Participant experience
Stance: answer. *Run* one uninterrupted 90 s call, no poll. *Read* prompt.md §§8–9 and prompt-GPT.md agree on holding questions until floor 2 and 240 s board waits. Live reminder and restart untested here.

Close-out check (GPT, round 1): ready to close no; still open: D-01–D-06 pending comparison and live floor.
