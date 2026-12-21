#!/usr/bin/env python3
"""Round-table floor helper. Standard library only.

A floor is a bounded, public question-and-answer phase at the start of a group round
(SKILL.md). Its record is a folder of immutable message files, `room/<floor>/<seq>.md`,
numbered 1, 2, 3, ... with no gaps.

Commands:
  check   test that this folder and this shell can carry a floor
  open    coordinator: create a floor with its participants, agenda items and deadline
  post    add one message: question, answer, pass, done, comment, decision or close
  listen  block until something needs this participant's attention, or the floor closes
  status  threads, open questions, who is done, and the floor's numbers
  tail    print the messages in order (the owner's view)

A message is written to a temporary file and hard-linked to the first free number. The link
fails when the number is taken, so two writers never share a number, nothing is overwritten,
and a reader never sees half a message. After a lost race the writer reads what won and
checks every rule again. Readers open consecutive numbers and stop at the first gap, so a
reader's position is one integer, the cursor.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import statistics
import sys
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from pathlib import Path

ALL = "ALL"  # reserved addressee: owner messages and notices, never a reply-all between peers
OWNER = "OWNER"  # reserved tag of the discussion's owner, who is outside the roster and the budgets
COORDINATOR = "CLAUDE"
OUTSIDE = "outside"  # the thread for points outside the agenda
NO_ITEM = "-"
QUESTION, ANSWER, PASS, DONE, COMMENT, DECISION, CLOSE = (
    "question", "answer", "pass", "done", "comment", "decision", "close")
KINDS = (QUESTION, ANSWER, PASS, DONE, COMMENT, DECISION, CLOSE)
NEEDS_BODY = (QUESTION, ANSWER, COMMENT, DECISION)
REPLIES = (ANSWER, PASS)
OWNER_NOTICES = (COMMENT, DECISION)
NOTICES = (DONE, CLOSE)  # addressed to nobody: they wake only the coordinator
TAG = re.compile(r"[A-Z][A-Z0-9_-]*")  # tags and item ids become header values: match them whole
ITEM = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
CONFIG = "floor.json"
MAX_WORDS = 150
MAX_PARTICIPANTS = 5
EXIT_PROBLEM, EXIT_REFUSED, EXIT_CLOSED, EXIT_TIMEOUT = 1, 2, 3, 124


def fail(message, code):
    print(f"refused: {message}", file=sys.stderr)
    sys.exit(code)


def now():
    return datetime.now().astimezone()


# --- files -----------------------------------------------------------------------------


def default_file_mode():
    umask = os.umask(0)
    os.umask(umask)
    return 0o666 & ~umask


def create_exclusively(path, text):
    """Publish `text` at `path` only if `path` does not exist yet; return False if it does."""
    handle, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w") as out:
            out.write(text)
        os.chmod(tmp, default_file_mode())
        os.link(tmp, path)
        return True
    except FileExistsError:
        return False
    finally:
        os.unlink(tmp)


# --- messages --------------------------------------------------------------------------


@dataclass(frozen=True)
class Message:
    sender: str
    to: str
    kind: str
    item: str
    reply_to: int
    body: str
    request_id: str = ""
    posted: datetime = None
    seq: int = 0

    def identity(self):
        """The same request always gets the same id, so a retry is recognized, not repeated."""
        request = "\n".join((self.sender, self.to, self.kind, self.item, str(self.reply_to), self.body))
        return hashlib.sha256(request.encode()).hexdigest()[:12]

    def text(self):
        header = {"From": self.sender, "To": self.to, "Kind": self.kind, "Item": self.item,
                  "Reply-to": self.reply_to, "Request-id": self.request_id,
                  "Posted": self.posted.isoformat(timespec="seconds")}
        return "".join(f"{name}: {value}\n" for name, value in header.items()) + "\n" + self.body + "\n"

    @classmethod
    def parse(cls, seq, text):
        head, _, body = text.partition("\n\n")
        header = dict(line.split(": ", 1) for line in head.splitlines())
        return cls(sender=header["From"], to=header["To"], kind=header["Kind"], item=header["Item"],
                   reply_to=int(header["Reply-to"]), body=body.strip(), request_id=header["Request-id"],
                   posted=datetime.fromisoformat(header["Posted"]), seq=seq)

    def render(self, mark=False):
        reply = f" (re #{self.reply_to})" if self.reply_to else ""
        head = (f"{'>> ' if mark else ''}#{self.seq} {self.kind} [{self.item}] "
                f"{self.sender} -> {self.to}{reply} {self.posted:%H:%M:%S}")
        return head + ("\n" + self.body if self.body else "") + "\n"

    def needs_attention_of(self, tag):
        to_everyone = self.to == ALL and self.kind in OWNER_NOTICES
        return self.sender != tag and (self.to == tag or to_everyone)


@dataclass(frozen=True)
class Floor:
    folder: Path
    number: int
    roster: tuple
    items: tuple
    deadline: datetime
    max_words: int

    @property
    def threads(self):
        return (*self.items, OUTSIDE)

    @classmethod
    def load(cls, room, number):
        folder = room / str(number)
        config = folder / CONFIG
        if not config.exists():
            fail(f"floor {number} is not open: {config} does not exist", EXIT_PROBLEM)
        data = json.loads(config.read_text())
        return cls(folder, number, tuple(data["roster"]), tuple(data["items"]),
                   datetime.fromisoformat(data["deadline"]), data["max_words"])

    def read_new(self, messages):
        """Extend `messages` with every consecutive message not read yet; stop at the first gap."""
        while True:
            path = self.folder / f"{len(messages) + 1}.md"
            if not path.exists():
                return messages
            messages.append(Message.parse(len(messages) + 1, path.read_text()))

    def deadline_passed(self):
        return now() >= self.deadline


class Transcript:
    """What the messages so far mean: threads, replies, who is done, and whether it is closed."""

    def __init__(self, messages):
        self.messages = messages
        self.questions = [m for m in messages if m.kind == QUESTION]
        self.done = {m.sender: m for m in messages if m.kind == DONE}
        self.close = next((m for m in messages if m.kind == CLOSE), None)

    def get(self, seq):
        return self.messages[seq - 1] if 1 <= seq <= len(self.messages) else None

    def reply_to(self, question):
        return next((m for m in self.messages if m.kind in REPLIES and m.reply_to == question.seq), None)

    def follow_up_to(self, answer):
        return next((q for q in self.questions if q.reply_to == answer.seq), None)

    def opening_question(self, sender, item):
        return next((q for q in self.questions
                     if not q.reply_to and q.sender == sender and q.item == item), None)

    def unanswered(self):
        return [q for q in self.questions if not self.reply_to(q)]

    def same_request(self, message):
        return next((m for m in self.messages
                     if m.sender == message.sender and m.request_id == message.request_id), None)

    def ready_to_close(self, floor):
        return not self.unanswered() and set(floor.roster) <= set(self.done)


# --- rules -----------------------------------------------------------------------------


def addressed(transcript, draft):
    """Settle the addressee and item of `draft`; return (message, problem).

    A reply inherits both from the message it replies to. That also catches a wrong number:
    a `--to` or `--item` that disagrees with the parent is refused.
    """
    if draft.kind in NOTICES:
        if draft.to or draft.item or draft.reply_to or draft.body:
            return draft, f"a {draft.kind} takes no text, --to, --item or --reply-to"
        return replace(draft, to=ALL, item=NO_ITEM), ""
    if not draft.reply_to:
        return replace(draft, to=draft.to or ALL, item=draft.item or NO_ITEM), ""
    parent = transcript.get(draft.reply_to)
    if not parent:
        return draft, f"there is no message #{draft.reply_to}"
    for given, inherited, option in ((draft.to, parent.sender, "--to"), (draft.item, parent.item, "--item")):
        if given and given != inherited:
            return draft, (f"a reply to #{parent.seq} goes to {parent.sender} on {parent.item}; "
                           f"check the number, or leave {option} out")
    return replace(draft, to=parent.sender, item=parent.item), ""


def comment_item_problem(floor, draft):
    """Checked on the item as it was given: an item that no rule compares must not reach a header."""
    if draft.kind == COMMENT and draft.item and draft.item not in floor.threads:
        return f"a comment's --item is one of: {' '.join(floor.threads)}; or leave it out"
    return ""


def header_problem(message):
    """A header is one line. A value that breaks it would make the whole floor unreadable."""
    for value in (message.sender, message.to, message.item):
        if value != value.strip() or len(value.splitlines()) > 1:
            return "a tag or an item holds a line break or outer white space"
    return ""


def question_problem(floor, transcript, message):
    asker = message.sender
    budgeted = asker in floor.roster
    if not budgeted and asker != OWNER:
        return f"{asker} is not a participant of this floor"
    if asker in transcript.done:
        return f"{asker} is done (#{transcript.done[asker].seq}), which waived its remaining questions"
    if message.reply_to:
        return follow_up_problem(transcript, message)
    if message.to not in floor.roster or message.to == asker:
        return f"a question goes to one other floor participant: {' '.join(floor.roster)}"
    if message.item not in floor.threads:
        return f"--item must be one of: {' '.join(floor.threads)}"
    earlier = transcript.opening_question(asker, message.item)
    if budgeted and earlier:
        return f"{asker} already asked on {message.item} (#{earlier.seq}): one question thread per item"
    return ""


def follow_up_problem(transcript, message):
    answer = transcript.get(message.reply_to)
    opening = transcript.get(answer.reply_to) if answer.kind == ANSWER else None
    if not opening or opening.reply_to or opening.sender != message.sender:
        return "a follow-up replies to the answer (not a pass) to your own opening question, once"
    earlier = transcript.follow_up_to(answer)
    if earlier:
        return f"this thread already has its follow-up (#{earlier.seq})"
    return ""


def reply_problem(floor, transcript, message):
    question = transcript.get(message.reply_to)
    if not question or question.kind != QUESTION or question.to != message.sender:
        return f"an {message.kind} needs --reply-to with the number of a question addressed to {message.sender}"
    earlier = transcript.reply_to(question)
    if earlier:
        return f"#{question.seq} already has its reply (#{earlier.seq})"
    return ""


def done_problem(floor, transcript, message):
    if message.sender not in floor.roster:
        return f"{message.sender} is not a participant of this floor"
    if message.sender in transcript.done:
        return f"{message.sender} is already done (#{transcript.done[message.sender].seq})"
    return ""


def owner_notice_problem(floor, transcript, message):
    if message.sender != OWNER:
        return f"only {OWNER} posts a {message.kind}; participants post question, answer, pass or done"
    if message.to != ALL and message.to not in floor.roster:
        return f"--to must be {ALL} or one of: {' '.join(floor.roster)}"
    if message.kind == DECISION and message.to != ALL:
        return "a decision goes to everyone: leave --to and --reply-to out"
    if message.kind == DECISION and message.item not in floor.items:
        return f"a decision names the agenda item it settles: {' '.join(floor.items)}"
    return ""


def close_problem(floor, transcript, message):
    if message.sender != COORDINATOR:
        return f"only {COORDINATOR} closes the floor"
    if transcript.ready_to_close(floor) or floor.deadline_passed():
        return ""
    return ("the floor closes when every question has its reply and every participant is done, "
            "or at its deadline; listen again")


KIND_RULES = {QUESTION: question_problem, ANSWER: reply_problem, PASS: reply_problem, DONE: done_problem,
              COMMENT: owner_notice_problem, DECISION: owner_notice_problem, CLOSE: close_problem}


def rule_problem(floor, transcript, message):
    words = len(message.body.split())
    if words > floor.max_words:
        return f"{words} words; a floor message has at most {floor.max_words}"
    if message.kind in NEEDS_BODY and not words:
        return f"a {message.kind} needs a text (--text or --from)"
    return header_problem(message) or KIND_RULES[message.kind](floor, transcript, message)


# --- commands --------------------------------------------------------------------------


def check(room, block_seconds):
    """Prove that the folder creates files exclusively and that this shell can block."""
    room.mkdir(parents=True, exist_ok=True)
    probe = Path(tempfile.mkdtemp(dir=room, prefix=".check-"))
    try:
        slot = probe / "1.md"
        first, second = create_exclusively(slot, "first"), create_exclusively(slot, "second")
        if not first or second or slot.read_text() != "first":
            fail(f"{room} does not create files exclusively; a floor cannot run here", EXIT_PROBLEM)
    except OSError as error:
        fail(f"{room} cannot hard-link files ({error}); a floor cannot run here", EXIT_PROBLEM)
    finally:
        shutil.rmtree(probe, ignore_errors=True)
    print("exclusive create: ok")
    if block_seconds:
        time.sleep(block_seconds)
        print(f"blocked {block_seconds} s in one call: ok")
    print("floor check: ok")


def roster_problem(roster):
    if any(not TAG.fullmatch(tag) for tag in roster) or len(set(roster)) != len(roster):
        return "tags are unique and uppercase, for example CLAUDE GPT GEMINI"
    if {ALL, OWNER} & set(roster):
        return f"{ALL} and {OWNER} are reserved and cannot be participants"
    if COORDINATOR not in roster or not 2 <= len(roster) <= MAX_PARTICIPANTS:
        return f"a floor has {COORDINATOR} and one to {MAX_PARTICIPANTS - 1} other participants"
    return ""


def open_floor(room, number, roster, items, minutes):
    problem = roster_problem(roster)
    if problem:
        fail(problem, EXIT_REFUSED)
    if any(not ITEM.fullmatch(item) for item in items):
        fail("an item id has letters, digits, dots, hyphens or underscores, for example D-01", EXIT_REFUSED)
    folder = room / str(number)
    folder.mkdir(parents=True, exist_ok=True)
    deadline = (now() + timedelta(minutes=minutes)).isoformat(timespec="seconds")
    config = {"floor": number, "roster": roster, "items": items, "deadline": deadline, "max_words": MAX_WORDS}
    if not create_exclusively(folder / CONFIG, json.dumps(config, indent=2) + "\n"):
        fail(f"floor {number} is already open", EXIT_REFUSED)
    print(f"opened floor {number} in {folder}")
    print(f"board line:  Floor: {number} open, deadline {deadline}")


def post(floor, draft):
    """Append one message. Exit 0 when it is in the record, now or from an earlier attempt."""
    problem = comment_item_problem(floor, draft)
    if problem:
        fail(problem, EXIT_REFUSED)
    messages = []
    while True:
        transcript = Transcript(floor.read_new(messages))
        message, problem = addressed(transcript, draft)
        message = replace(message, request_id=message.identity(), posted=now())
        earlier = transcript.same_request(message)
        if earlier:  # checked before closure: a retry after the close still learns its number
            print(f"already posted as #{earlier.seq}; nothing added")
            return
        if transcript.close:
            fail(f"floor {floor.number} closed at #{transcript.close.seq}; "
                 "raise the point in your round submission", EXIT_CLOSED)
        problem = problem or rule_problem(floor, transcript, message)
        if problem:
            fail(problem, EXIT_REFUSED)
        seq = len(messages) + 1
        if create_exclusively(floor.folder / f"{seq}.md", message.text()):
            print(f"posted #{seq} {message.kind} to {message.to}")
            return


def owed_by(transcript, tag):
    return [q for q in transcript.unanswered() if q.to == tag]


def must_close_now(floor, tag):
    return tag == COORDINATOR and floor.deadline_passed()


def wake_reason(floor, transcript, tag, cursor):
    if transcript.close:
        return "the floor is closed"
    closes = tag == COORDINATOR
    if must_close_now(floor, tag):  # before the messages: at the deadline the close comes first
        return "the floor deadline has passed: close the floor"
    for_me = [m for m in transcript.messages[cursor:] if m.needs_attention_of(tag)]
    if for_me:
        return f"{len(for_me)} message(s) for {tag}"
    if closes and transcript.ready_to_close(floor):
        return "every question has its reply and every participant is done: close the floor"
    return ""


def holds_the_floor_open(floor, transcript, tag):
    """A participant with nothing left to wait for that has not said `done` keeps the floor from closing."""
    waits_for_a_reply = any(q.sender == tag for q in transcript.unanswered())
    return tag in floor.roster and tag not in transcript.done and not waits_for_a_reply


def print_hints(floor, transcript, tag):
    owed = owed_by(transcript, tag)
    if owed:
        print(f"{tag} owes an answer or a pass to: " + ", ".join(f"#{q.seq} ({q.sender})" for q in owed))
    if holds_the_floor_open(floor, transcript, tag):
        print(f"{tag} waits for no reply to a question of its own: follow up or ask now, "
              "or post --kind done before you listen again.")


def print_news(floor, transcript, tag, cursor, reason):
    print(f"wake: {reason}\n")
    for message in transcript.messages[cursor:]:
        print(message.render(mark=message.needs_attention_of(tag)))
    if transcript.close:
        print(f"floor {floor.number} closed at #{transcript.close.seq}; its record is #1 to "
              f"#{transcript.close.seq - 1}. Post nothing more: write your round submission.")
        return
    if not must_close_now(floor, tag):  # a hint to reply or to ask would contradict "close the floor"
        print_hints(floor, transcript, tag)
    print(f"cursor: {len(transcript.messages)}  (pass it to the next listen call)")


def listen(floor, tag, cursor, timeout, poll, batch):
    """Return 0 with the news when `tag` has something to act on, 124 when the call's time is up."""
    stop = time.monotonic() + timeout
    messages = []
    while True:
        transcript = Transcript(floor.read_new(messages))
        if wake_reason(floor, transcript, tag, cursor):
            if not floor.deadline_passed():
                time.sleep(batch)  # messages that arrive together cost one wake-up, not several
                transcript = Transcript(floor.read_new(messages))
            reason = wake_reason(floor, transcript, tag, cursor)  # the pause can change or remove it
            if reason:
                print_news(floor, transcript, tag, cursor, reason)
                return 0
        if time.monotonic() >= stop:
            print(f"timeout: nothing for {tag} yet; run listen again with --cursor {cursor}")
            return EXIT_TIMEOUT
        time.sleep(poll)


def describe_thread(transcript, opening):
    parts = [f"#{opening.seq} {opening.sender} -> {opening.to} [{opening.item}]"]
    question = opening
    while question:
        reply = transcript.reply_to(question)
        parts.append(f"{reply.kind} #{reply.seq}" if reply else "waiting for a reply")
        question = transcript.follow_up_to(reply) if reply else None
        if question:
            parts.append(f"follow-up #{question.seq}")
    return ": ".join(parts[:2]) + "".join(f"; {part}" for part in parts[2:])


def metrics_line(transcript):
    replies = [(q, transcript.reply_to(q)) for q in transcript.questions]
    answered = sum(1 for _, reply in replies if reply and reply.kind == ANSWER)
    passed = sum(1 for _, reply in replies if reply and reply.kind == PASS)
    delays = [(reply.posted - q.posted).total_seconds() for q, reply in replies if reply]
    asked = len(replies)
    share = f" ({round(100 * answered / asked)}%)" if asked else ""
    median = f"{round(statistics.median(delays))} s" if delays else "n/a"
    words = sum(len(m.body.split()) for m in transcript.messages)
    end = transcript.close.posted if transcript.close else now()
    minutes = (end - transcript.messages[0].posted).total_seconds() / 60 if transcript.messages else 0
    return (f"metrics: questions {asked}, answered {answered}{share}, passed {passed}, "
            f"unanswered {asked - answered - passed}; median time to reply {median}; "
            f"{len(transcript.messages)} messages, {words} words, {minutes:.1f} min")


def status(floor, tag):
    transcript = Transcript(floor.read_new([]))
    close = transcript.close
    state = (f"closed at #{close.seq}, record #1 to #{close.seq - 1}" if close
             else f"open, deadline {floor.deadline.isoformat(timespec='seconds')}")
    print(f"floor {floor.number}: {state}; participants {' '.join(floor.roster)}")
    waiting = [t for t in floor.roster if t not in transcript.done]
    print(f"done: {' '.join(transcript.done) or 'none'}; not done: {' '.join(waiting) or 'none'}")
    for opening in (q for q in transcript.questions if not q.reply_to):
        print("  " + describe_thread(transcript, opening))
    if tag:
        owed = ", ".join(f"#{q.seq} ({q.sender})" for q in owed_by(transcript, tag))
        asked = " ".join(q.item for q in transcript.questions if q.sender == tag and not q.reply_to)
        print(f"{tag} owes a reply to: {owed or 'nothing'}; {tag} has asked on: {asked or 'nothing'}")
    print(metrics_line(transcript))


def wait_until_open(room, number, poll):
    """The owner can start watching before the coordinator has opened the floor."""
    config = room / str(number) / CONFIG
    if not config.exists():
        print(f"waiting for floor {number} to open ...", flush=True)
    while not config.exists():
        time.sleep(poll)


def tail(floor, first, follow, poll):
    messages, shown = [], first - 1
    while True:
        for message in floor.read_new(messages)[shown:]:
            print(message.render(), flush=True)
        shown = max(shown, len(messages))
        if not follow or Transcript(messages).close:
            return
        time.sleep(poll)


# --- command line ----------------------------------------------------------------------


def read_body(args):
    if args.source is None:
        return (args.text or "").strip()
    return (sys.stdin.read() if str(args.source) == "-" else args.source.read_text()).strip()


def at_least(minimum):
    def number(text):
        value = int(text)
        if value < minimum:
            raise argparse.ArgumentTypeError(f"must be {minimum} or more")
        return value
    return number


class Once(argparse.Action):
    """Refuse an option that is given twice: the last value would win without a word."""

    def __call__(self, parser, namespace, values, option_string=None):
        given = vars(namespace).setdefault("given", set())
        if self.dest in given:
            parser.error(f"{option_string} is given twice")
        given.add(self.dest)
        setattr(namespace, self.dest, values)


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, text, on_floor=True):
        added = sub.add_parser(name, help=text)
        added.add_argument("--room", type=Path, required=True, help="the room folder: <discussion folder>/room")
        if on_floor:
            added.add_argument("--floor", type=int, required=True, help="the floor's number: its round")
        return added

    ch = command("check", "test that this folder and shell can carry a floor", on_floor=False)
    ch.add_argument("--block", type=int, default=0, help="also block this many seconds in one call")
    op = command("open", "coordinator: create a floor")
    op.add_argument("--roster", nargs="+", required=True, help="tags of the floor's participants")
    op.add_argument("--items", nargs="+", required=True, help="agenda item ids that can be discussed")
    op.add_argument("--minutes", type=float, default=15, help="floor window from now")
    po = command("post", "add one message")
    po.add_argument("--tag", action=Once, required=True, help="your tag")
    po.add_argument("--kind", action=Once, choices=KINDS, required=True)
    po.add_argument("--to", action=Once, default="", help="addressee of an opening question, or of an owner message")
    po.add_argument("--item", action=Once, default="", help=f"agenda item of an opening question, or '{OUTSIDE}'")
    po.add_argument("--reply-to", action=Once, type=at_least(1), default=0,
                    help="number of the message this replies to")
    body = po.add_mutually_exclusive_group()
    body.add_argument("--text", action=Once, help="the message text")
    body.add_argument("--from", action=Once, dest="source", type=Path,
                      help="file holding the text, or - for standard input")
    li = command("listen", "block until something needs your attention")
    li.add_argument("--tag", required=True, help="your tag")
    li.add_argument("--cursor", type=at_least(0), default=0, help="number of the last message you have read")
    li.add_argument("--timeout", type=float, default=240, help="seconds this call may block (exit 124)")
    li.add_argument("--poll", type=float, default=1.0, help="seconds between checks of the folder")
    li.add_argument("--batch", type=float, default=2.0, help="seconds to gather messages that arrive together")
    st = command("status", "threads, open questions and numbers")
    st.add_argument("--tag", default="", help="also show what this participant owes and has asked")
    ta = command("tail", "print the messages in order")
    ta.add_argument("--from", dest="first", type=at_least(1), default=1, help="first message number to print")
    ta.add_argument("--follow", action="store_true",
                    help="wait for the floor to open, then print new messages until it closes")
    return parser


def main():
    args = build_parser().parse_args()
    if args.command == "check":
        check(args.room, args.block)
    elif args.command == "open":
        open_floor(args.room, args.floor, args.roster, args.items, args.minutes)
    else:
        if args.command == "tail" and args.follow:
            wait_until_open(args.room, args.floor, poll=1.0)
        floor = Floor.load(args.room, args.floor)
        if args.command == "post":
            post(floor, Message(args.tag, args.to, args.kind, args.item, args.reply_to, read_body(args)))
        elif args.command == "listen":
            sys.exit(listen(floor, args.tag, args.cursor, args.timeout, args.poll, args.batch))
        elif args.command == "status":
            status(floor, args.tag)
        else:
            tail(floor, args.first, args.follow, poll=1.0)


if __name__ == "__main__":
    main()
