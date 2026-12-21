# GEMINI, round 2

### D-01 Were O-1 to O-7 applied as agreed
Stance: accept P-01. (`board.md:48`, *read*.)

### D-02 `room.py` as it is now
Stance: counter P-02a and P-02c (floor refinements, **before merge**); accept P-02b, P-02d and P-02e (**before merge**).
- **P-02a** (`F2#3,#7,#10,#11`): use full-string matching (`fullmatch`) for both roster tags (`room.py:330`, *read*) and item IDs at `open` so a trailing newline fails at `open` (*run* by CLAUDE in `F2#7`), with tests for both; validate `comment`'s raw `--item` (`""`, `outside` or `floor.items`) before `addressed()` (`room.py:213`, *read*) maps `""` to `"-"`, while keeping the post-`addressed()` header check against line separators and outer whitespace.
- **P-02b**: accept parser refusal (`--from >= 1` on `tail`, `--reply-to >= 1` on `post`, `--cursor >= 0` on `listen`); I withdraw the `--from 0 -> 1` clamp alternative.
- **P-02c** (`F2#1,#10,#11,#13`): resolve the open point in favor of keeping optional `--text` on `pass` (for short redirections; `room.py:245` still stops follow-ups, *read*). Refuse duplicate options on `post`, and refuse text, `--to`, `--item` and `--reply-to` on `done` and `close`, with the F14 tests.

### D-03 The texts as they are now
Stance: counter P-03a and P-03d (floor refinements); accept P-03b and P-03c (**before merge**).
- **P-03a** (**before merge**, `F2#5,#8,#9,#12`): separate the open-and-expired branch in `SKILL.md:145-146` so `"close first"` does not run into `"reply to what you owe"` on a closed floor (`room.py:364-366`, *read*). Exact open-floor text (adopting `F2#12`): `"If it is open and its deadline has passed, close it and go on as 'Closing the floor' says (read to the close, submit, collect). Otherwise: if status shows messages past n, read room.py tail … --from <n + 1> and update n; reply to what you owe; ask or follow up on your own threads, or post done when they are settled and you are not done yet; then listen with --cursor <n>."` Keep the closed branch and `floor-prompts.md:34` change as written in `P-03a`.
- **P-03d** (`F2#2,#14`): split into **before merge:** update `evals/floor-in-progress-resume` fixture prompts to match current `floor-prompts.md`, and **later:** re-run the three eval cases on the next substantive change to `SKILL.md` (avoiding ~500k tokens now when this session and unit tests exercise the changed texts).

### D-04 Wording at the synthesis
Stance: counter P-04 (widen final fallback clause per `F2#4,#15`, **before merge**). Keep `P-04`, replacing `"a row that is still disputed after it goes to the owner as needs-decision, with each wording named"` with `"a [merged text] row that ends confirmation (after at most one wording-amendment round) without explicit acceptance of the text from every rostered participant goes to the owner as needs-decision, naming who accepted the text, any other wording, and who gave no acceptance of the text."` Unlike an already-agreed row (`group-mode.md:113`, *read*), a `[merged text]` row has no round-R text acceptance, so bare `confirm` or a missing confirmation cannot count as agreement (`group-mode.md:101-102,110`, *read*).

### D-05 Left open by the first session
Stance: counter P-05d (trim trigger per `F2#6,#16`, **before merge**); accept P-05a, P-05b, P-05c and P-05e (**before merge** in `references/pilot.md`). In `P-05d`, drop `"or the session's words come near 1.5 times the baseline"` because `pilot.md:8,50` (*read*) counts `submissions + floor` words only, not `prompt.md`. New `P-05d`: `"d. Length of §8 and §9. Change when a missed or wrong step is traced to the length."`

### D-06 The participant's seat
Stance: answer.
- **Floor 2 numbers (`*run*`, Antigravity CLI):** 3 `listen` calls, all exit 0 (`--cursor 0`: foreground `<= 10 s`, woke on `#1,#2,#4,#6`; `--cursor 10`: foreground `<= 10 s`, woke on `#11,#12` + `done` reminder; `--cursor 16`: backgrounded at `10 s` and woke automatically at `11 s` on `#20 close`); 4 model turns spent on the floor (3 command turns + 1 background-yield turn; 5 including reading the Round-2 board); tokens: not reported by harness; 0 timeouts, 0 polls, 0 refusals, 0 extra `ROOM tail` calls.
- **Changed parts met live (`*run*`):** Met the `done` reminder at `cursor: 16` right after `#11` and `#12` settled `#9` and `#10`, and immediately posted `--kind done` (`#19`) chained with `listen --cursor 16`. P-04e (`prompt.md:129`) also worked: `listen` printed `#1`–`#20` completely, saving a post-close `tail`. Floor 2 resolved `P-02a/c`, `P-03a/d`, `P-04` and `P-05d` in under 3 minutes (`21:23:20`–`21:26:10`, *read* from floor output).

### Corrections to the board
None.

Close-out check (GEMINI, round 2): ready to close yes; still open: none.
