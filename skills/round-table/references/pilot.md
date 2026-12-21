# The floor as a pilot

The floor is new. It was designed in a group discussion (CLAUDE, GPT, GEMINI, 2026-12-21) and is adopted for good only on evidence from real sessions. Read this at the close of every session that ran a floor, and write the floor report.

## What the owner settled (2026-12-21)

- **Evidence comes from real discussions,** compared with the baseline below. No matched test runs.
- **Cost limit: at most 1.5 times the baseline,** in written words and in rounds. A floor that saves a round at 1.4 times the words still passes.
- **One machine, one shared folder.** A room server or a message broker (Kafka was the example) is not built. Revisit only when participants cannot share a folder.
- **The owner speaks in the room,** and an owner decision settles its item on the spot.

## Adoption criteria

Keep the floor only if all four hold over the first two or three sessions:

1. **No failure of the record:** no missed dissent, no reply given twice, no chat message counted as consent, no dispute over who said something, no failed restart of a participant.
2. **At least 80% of the questions asked on the floor got an answer there.** A pass is not an answer; `room.py status` counts them apart. A message of kind `answer` that does not address the question is not an answer either: read the threads and count the answers with substance.
3. **A faster outcome:** at least one round saved, or a shorter time from the first submission to the confirmed outcome.
4. **Cost within the limit above.**

If the result is unclear after three sessions, say so and recommend plain group mode.

## Baseline: plain group mode

The design discussion itself, 2026-12-21, three participants (Claude Code, Codex CLI, Antigravity CLI), six agenda items:

| Measure | Value |
|---|---|
| Rounds | 4 (3 discussion, 1 confirmation) |
| First submission to closed outcome | about 25 minutes |
| Words in submissions | 11,955 (5,667; 4,447; 1,567; 274 by round) |
| Questions between participants in round 1 | 10; every one waited for round 2, though each addressee was running |
| Follow-ups | each cost one more round |
| Model turns | unknown: not recorded |

A session on another topic is not the same task. Compare per participant and per agenda item where the sizes differ, and say so.

## The floor report

Add this to the outcome, after the decision record. Take the floor numbers from `room.py status --room <dir>/room --floor <R>`, once per floor.

```markdown
### Floor report

| Measure | This session | Baseline |
|---|---|---|
| Participants / agenda items | … | 3 / 6 |
| Rounds (discussion + confirmation) | … | 3 + 1 |
| First submission to closed outcome | … min | 25 min |
| Words: submissions + floor | … + … | 11,955 + 0 |
| Floor questions: answered with substance / other answers / passed / unanswered | … | n/a |
| Median time to a reply | … s | one round |
| Floor time (sum of floors) | … min | n/a |
| Model turns on the floor, per participant (tokens where the harness reports them) | … | unknown |

- **Failures of the record:** none | <what happened, with message numbers>
- **Where the floor's limits cost something:** <threads that used the follow-up and stayed open; questions refused after the close; participants off the floor>
- **Against the criteria:** 1 … · 2 … · 3 … · 4 …
- **Verdict for this session:** the floor helped | made no difference | cost more than it gave, because …
```

Then tell the user the verdict in one line of the closing summary.

The model turns come from the line of floor numbers that every participant adds to its submission in a round that ran a floor (`floor-prompts.md` §2): its `listen` calls and how each ended, the model turns it spent on the floor, and the floor's tokens if its harness reports them.

## Open points and their triggers

Decided in the second review (2026-12-21): nothing changes now. Each point is taken up again when its trigger is met in a session.

- **One question thread per item.** An asker reaches only one peer per item. Change when a question that could not be asked costs a round or leaves an item unsettled, or when more than 2 questions are dropped in one session.
- **`done` is final.** Change when a `done` is posted by mistake on 2 floors, now that the script refuses an option given twice.
- **`listen` blocks 240 s for every harness.** When timeout renewals cost a participant 4 or more model turns in one session, on a harness that holds a longer call, name `--timeout 900` for that harness in the entry prompt note (`floor-prompts.md` §3).
- **Length of §8 and §9.** Change when a missed or wrong step is traced to their length.
- **The owner's watch command names one floor.** Change when sessions regularly run 3 or more floors, or the owner misses a floor because of it.

## Sessions so far

| Session | Rounds | Time | Words (submissions + floor) | Floor | Criteria | Verdict |
|---|---|---|---|---|---|---|
| 2026-12-21, review of this skill (CLAUDE, GPT in Codex CLI, GEMINI in Antigravity CLI), 6 items. Record: `discussions/round-table-pilot/` | 2 discussion + 2 confirmation, against 3 + 1 | 22 min, against 25 | 6,261 + 1,458, 0.65 times the baseline | 1 floor, 3.5 min of 15; 9 questions, 9 answered with substance; median reply 36 s; model turns 7 / 5 / 4 | 1 met · 2 met · 3 met narrowly (time, not rounds) · 4 met | the floor helped |
| 2026-12-21, second review of this skill (same three participants), 6 items. Record: `discussions/round-table-recheck/` | 2 discussion + 2 confirmation, against 3 + 1 | 25 min, against 25 | 4,395 + 1,151, 0.46 times the baseline | 1 floor, 2.8 min of 15; 8 questions, 8 answered with substance; median reply 66 s; model turns 5 / 5 / 4 | 1 met · 2 met · 3 not met by its letter (same rounds, same time) · 4 met | the floor helped the result and the cost, not the time |

In both sessions a text that the coordinator merged at the synthesis was amended in the confirmation round, which cost a second confirmation round of about a minute. Both sessions reviewed this skill itself, with the participants that designed it; a session on another topic is still missing from the evidence the criteria ask for.
