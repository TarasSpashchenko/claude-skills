# CLAUDE, round 1
Floor check: ok for the folder (`room.py check`, *run*); the 90-second block was not run by me. My harness (Claude Code) runs `listen` as a background command and is re-invoked when it exits (*run*, in the design discussion with `board.py collect`).

### D-01 Where the floor sits
Stance: answer. Keep it as built.
- Why I built it this way: a participant then has one way to wait in each phase, `board.py wait` for a round and `room.py listen` inside a floor. A floor between two rounds needs a third signal ("the floor is open") that `board.py wait --after-round` cannot give, because it only sees a later round's marker (*read*: `board.py:132-138`).
- What it costs: the board's proposals cannot change between the floor and the stances. If the floor shows that a proposal is wrong, every stance counters it, I amend it at the consolidation, and acceptance waits one more round. With the fold at the floor's close, as O-6 says, the stances could be given against the amended text.
- What I would concede: a fold at the floor's close, if someone shows a signal for "the minutes are published" that costs a participant no extra turn. One candidate: I republish the board first and post the close after it, so the close itself is the signal. Its price is that the floor is still open while I write.

### D-02 Retry key
Stance: answer. Keep it as built.
- A retry after a lost reply sends the same request, so it has the same hash and gets its first number (*run*: `tests/test_room.py`, `RetryAndClose`).
- A changed text in the same place is not a retry. The thread rules refuse it: a second reply to one question, a second opening question on one item, a second follow-up, a second `done` (*run*: `PostRules`).
- What a caller's id would add: nothing I can find, and one more value for an agent to keep across a crash. Search: I walked each message kind through "same request" and "changed request".
- Known limit: the hash is 12 hex characters of SHA-256 over one sender's requests in one floor. A collision is not a practical risk at these sizes (*inferred*).

### D-03 Budget and closing rule
Stance: answer. Keep it, with two points I am not sure of.
- `done` apart from `pass`: with one word for both, "I will not answer this" and "I have nothing more to ask" cannot be told apart by the script.
- Not sure 1: 150 words. An answer that cites two sources and states what is unverified comes close to it. I want this session's numbers before I defend it.
- Not sure 2: a participant that dies never posts `done`, so the floor runs to its deadline, 15 minutes by default. The others have their answers and wait. A rule such as "close when no question lacks a reply and nobody has posted for N minutes" would end it sooner, at the risk of cutting off a slow thinker.

### D-04 Wake-up and its cost
Stance: answer. Keep the wake-up rules; the full text of other threads is open.
- For printing them in full: a public floor only helps the stances if everyone has read it, and the reader would otherwise run `tail` at the close and pay the same words once.
- Against: a participant that is woken four times reads nothing twice (the cursor moves), so the cost is the same words spread over the wake-ups. I see no saving in headers only, unless participants are expected not to read other threads at all.

### D-05 The owner's part
Stance: answer. Keep it as built.
- Any participant can post under `OWNER`; the script cannot know who runs it (*read*: `room.py`, `owner_notice_problem`). The guard is the read-back at the close: an owner decision the owner did not make is caught there, before the outcome is final.
- A secret token for the owner would be proof, and would also be a file the participants must not read, which is the same trust once more. I would not add it.

### D-06 The participant's seat
Stance: answer. My own observations so far:
- `prompt.md` is 2,794 words; its §8 and §9 take about 1,000, against the 600 the base skill asks for. The floor block alone is about 500.
- The owner's watch command names a floor number, so it has to be started again for each floor.

### Corrections to the board
None.
Close-out check (CLAUDE, round 1): ready to close no; still open: all six items.
