"""Unit tests for room.py: the floor's invariants.

Run from the skill folder: python3 -m unittest discover -s tests -v
"""
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOM_PY = Path(__file__).resolve().parent.parent / "scripts" / "room.py"
ROSTER = ("CLAUDE", "GPT", "GEMINI")
ITEMS = ("D-01", "D-02", "D-03")
FLOOR = "2"
REFUSED, CLOSED, TIMEOUT = 2, 3, 124


class RoomTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.room = Path(self.tmp.name) / "room"
        self.floor = self.room / FLOOR
        code, out = self.run_room("open", "--roster", *ROSTER, "--items", *ITEMS, "--minutes", "10")
        self.assertEqual(code, 0, out)

    def tearDown(self):
        self.tmp.cleanup()

    def command(self, name, *args):
        on_floor = [] if name == "check" else ["--floor", FLOOR]
        return [sys.executable, str(ROOM_PY), name, "--room", str(self.room), *on_floor, *args]

    def run_room(self, name, *args):
        result = subprocess.run(self.command(name, *args), capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr

    def post(self, tag, kind, text="", **options):
        args = ["--tag", tag, "--kind", kind]
        if text:
            args += ["--text", text]
        for name, value in options.items():
            args += [f"--{name.replace('_', '-')}", str(value)]
        return self.run_room("post", *args)

    def posted(self, *args, **options):
        code, out = self.post(*args, **options)
        self.assertEqual(code, 0, out)
        return out

    def ask(self, asker="GPT", to="GEMINI", item="D-01", text="Why?"):
        return self.posted(asker, "question", text, to=to, item=item)

    def numbers(self):
        return sorted(int(path.stem) for path in self.floor.glob("*.md"))

    def expire(self):
        config = self.floor / "floor.json"
        settings = json.loads(config.read_text())
        settings["deadline"] = "2000-01-01T00:00:00+00:00"
        config.write_text(json.dumps(settings))

    def close(self):
        """Close at the deadline, so that a test can close a floor in any state."""
        self.expire()
        return self.posted("CLAUDE", "close")


class PostRules(RoomTest):
    def test_thread_is_question_answer_one_follow_up_and_its_reply(self):
        self.ask()
        self.posted("GEMINI", "answer", "Because.", reply_to=1)
        self.posted("GPT", "question", "And then?", reply_to=2)
        self.posted("GEMINI", "pass", reply_to=3)
        self.assertEqual(self.numbers(), [1, 2, 3, 4])
        code, out = self.post("GPT", "question", "Once more?", reply_to=2)
        self.assertEqual(code, REFUSED, out)
        self.assertIn("already has its follow-up", out)

    def test_follow_up_needs_an_answer_to_the_askers_own_opening_question(self):
        self.ask()
        self.posted("GEMINI", "pass", reply_to=1)
        code, out = self.post("GPT", "question", "But why?", reply_to=2)
        self.assertEqual(code, REFUSED, out)
        code, out = self.post("CLAUDE", "question", "May I?", reply_to=2)
        self.assertEqual(code, REFUSED, out)

    def test_one_question_thread_per_participant_per_item(self):
        self.ask(item="D-01")
        code, out = self.post("GPT", "question", "Another?", to="CLAUDE", item="D-01")
        self.assertEqual(code, REFUSED, out)
        self.ask(item="D-02")
        self.ask(item="outside")
        self.ask(asker="CLAUDE", to="GPT", item="D-01")

    def test_question_needs_a_floor_participant_and_a_known_item(self):
        for options in ({"to": "GPT", "item": "D-01"}, {"to": "ALL", "item": "D-01"},
                        {"to": "PI", "item": "D-01"}, {"to": "GEMINI", "item": "D-09"}):
            code, out = self.post("GPT", "question", "Why?", **options)
            self.assertEqual(code, REFUSED, out)
        code, out = self.post("PI", "question", "Why?", to="GPT", item="D-01")
        self.assertEqual(code, REFUSED, out)

    def test_only_the_addressee_replies_and_only_once(self):
        self.ask()
        code, out = self.post("CLAUDE", "answer", "I know.", reply_to=1)
        self.assertEqual(code, REFUSED, out)
        self.posted("GEMINI", "answer", "Because.", reply_to=1)
        code, out = self.post("GEMINI", "answer", "On reflection, no.", reply_to=1)
        self.assertEqual(code, REFUSED, out)
        self.assertIn("already has its reply (#2)", out)

    def test_wrong_reply_number_is_caught_by_the_addressee(self):
        self.ask(asker="GPT", to="GEMINI")
        self.ask(asker="CLAUDE", to="GEMINI")
        code, out = self.post("GEMINI", "answer", "Because.", reply_to=2, to="GPT")
        self.assertEqual(code, REFUSED, out)
        self.assertIn("goes to CLAUDE", out)

    def test_done_waives_remaining_questions_but_not_answers(self):
        self.ask(asker="CLAUDE", to="GPT")
        self.posted("GPT", "done")
        code, out = self.post("GPT", "question", "Late?", to="GEMINI", item="D-02")
        self.assertEqual(code, REFUSED, out)
        self.posted("GPT", "answer", "Still answering.", reply_to=1)

    def test_word_cap_and_empty_text(self):
        code, out = self.post("GPT", "question", "word " * 151, to="GEMINI", item="D-01")
        self.assertEqual(code, REFUSED, out)
        self.assertIn("151 words", out)
        code, out = self.post("GPT", "question", to="GEMINI", item="D-01")
        self.assertEqual(code, REFUSED, out)

    def test_owner_is_outside_the_budget_and_participants_cannot_use_owner_kinds(self):
        self.posted("OWNER", "question", "First?", to="GPT", item="D-01")
        self.posted("OWNER", "question", "Second?", to="GEMINI", item="D-01")
        self.posted("OWNER", "comment", "Keep it short.")
        self.posted("OWNER", "decision", "We keep Redis.", item="D-02")
        code, out = self.post("OWNER", "decision", "No item.")
        self.assertEqual(code, REFUSED, out)
        code, out = self.post("GPT", "decision", "I decide.", item="D-02")
        self.assertEqual(code, REFUSED, out)
        code, out = self.post("GPT", "close")
        self.assertEqual(code, REFUSED, out)

    def test_owner_decision_goes_to_everyone(self):
        self.ask()
        for options in ({"to": "GPT"}, {"reply_to": 1}):
            code, out = self.post("OWNER", "decision", "We keep Redis.", item="D-01", **options)
            self.assertEqual(code, REFUSED, out)
            self.assertIn("goes to everyone", out)

    def test_item_with_a_line_break_is_refused_and_the_floor_stays_readable(self):
        code, out = self.post("OWNER", "comment", "Stay short.", item="D-01\nD-02")
        self.assertEqual(code, REFUSED, out)
        self.assertEqual(self.numbers(), [])
        self.assertEqual(self.run_room("status")[0], 0)
        self.close()

    def test_comment_item_is_absent_outside_or_an_agenda_item(self):
        for item in ("D-01", "outside"):
            self.posted("OWNER", "comment", f"On {item}.", item=item)
        self.posted("OWNER", "comment", "On nothing.")
        code, out = self.post("OWNER", "comment", "Elsewhere.", item="D-99")
        self.assertEqual(code, REFUSED, out)

    def test_header_value_with_a_line_break_is_refused_on_a_floor_that_has_one(self):
        config = self.floor / "floor.json"
        settings = json.loads(config.read_text())
        settings["items"].append("D-04\nD-05")
        config.write_text(json.dumps(settings))
        code, out = self.post("GPT", "question", "Why?", to="GEMINI", item="D-04\nD-05")
        self.assertEqual(code, REFUSED, out)
        self.assertIn("line break", out)
        self.assertEqual(self.numbers(), [])

    def test_text_of_several_paragraphs_reads_back_unchanged(self):
        text = "First line.\nSecond line.\n\nSecond paragraph: `x`."
        self.posted("GPT", "question", text, to="GEMINI", item="D-01")
        _, out = self.run_room("tail")
        self.assertIn(text, out)

    def test_option_given_twice_adds_nothing_and_the_sender_can_still_follow_up(self):
        self.ask()
        self.posted("GEMINI", "answer", "Because.", reply_to=1)
        code, out = self.run_room("post", "--tag", "GPT", "--kind", "question", "--reply-to", "2",
                                  "--text", "And then?", "--kind", "done")
        self.assertEqual(code, REFUSED, out)
        self.assertIn("given twice", out)
        self.assertEqual(self.numbers(), [1, 2])
        self.posted("GPT", "question", "And then?", reply_to=2)

    def test_done_and_close_take_no_text_or_addressing_but_a_pass_takes_a_text(self):
        self.ask()
        for options in ({"to": "GEMINI"}, {"item": "D-01"}, {"reply_to": 1}):
            code, out = self.post("GPT", "done", **options)
            self.assertEqual(code, REFUSED, out)
        for kind, tag in (("done", "GPT"), ("close", "CLAUDE")):
            code, out = self.post(tag, kind, "Some text.")
            self.assertEqual(code, REFUSED, out)
            self.assertIn("takes no text", out)
        self.posted("GEMINI", "pass", "Not mine: ask CLAUDE.", reply_to=1)

    def test_numbers_out_of_range_are_refused_by_the_parser(self):
        self.ask()
        for name, args in (("tail", ["--from", "0"]), ("listen", ["--tag", "GPT", "--cursor", "-1"]),
                           ("post", ["--tag", "OWNER", "--kind", "decision", "--item", "D-01", "--reply-to", "0",
                                     "--text", "Keep."])):
            code, out = self.run_room(name, *args)
            self.assertEqual(code, REFUSED, out)
        self.assertEqual(self.numbers(), [1])

    def test_text_from_a_file(self):
        source = Path(self.tmp.name) / "question.md"
        source.write_text("Why `x`?\n\nSecond paragraph.\n")
        self.posted("GPT", "question", to="GEMINI", item="D-01", **{"from": source})
        self.assertIn("Second paragraph.", (self.floor / "1.md").read_text())


class RetryAndClose(RoomTest):
    def test_identical_retry_returns_the_first_number(self):
        self.ask()
        out = self.ask()
        self.assertIn("already posted as #1", out)
        self.assertEqual(self.numbers(), [1])

    def test_identical_retry_after_the_close_still_returns_its_number(self):
        self.ask()
        self.close()
        out = self.ask()
        self.assertIn("already posted as #1", out)
        self.assertEqual(self.numbers(), [1, 2])

    def test_post_after_the_close_is_refused_and_the_record_ends_before_it(self):
        self.ask()
        self.close()
        code, out = self.post("GEMINI", "answer", "Too late.", reply_to=1)
        self.assertEqual(code, CLOSED, out)
        self.assertEqual(self.numbers(), [1, 2])
        _, status = self.run_room("status")
        self.assertIn("closed at #2, record #1 to #1", status)

    def test_close_is_refused_while_a_question_waits_and_the_deadline_has_not_passed(self):
        for tag in ROSTER:
            self.posted(tag, "done")
        self.posted("OWNER", "question", "One more?", to="GPT", item="D-01")
        code, out = self.post("CLAUDE", "close")
        self.assertEqual(code, REFUSED, out)
        self.assertIn("listen again", out)
        self.posted("GPT", "answer", "Yes.", reply_to=4)
        self.posted("CLAUDE", "close")

    def test_owner_question_after_the_close_is_refused(self):
        for tag in ROSTER:
            self.posted(tag, "done")
        self.posted("CLAUDE", "close")
        code, out = self.post("OWNER", "question", "One more?", to="GPT", item="D-01")
        self.assertEqual(code, CLOSED, out)

    def test_close_is_refused_while_a_participant_is_not_done(self):
        self.posted("GPT", "done")
        code, out = self.post("CLAUDE", "close")
        self.assertEqual(code, REFUSED, out)

    def test_repeated_owner_decision_is_a_retry_before_and_after_the_close(self):
        self.posted("OWNER", "decision", "A.", item="D-01")
        self.posted("OWNER", "decision", "B.", item="D-01")
        self.assertIn("already posted as #1", self.posted("OWNER", "decision", "A.", item="D-01"))
        self.close()
        self.assertIn("already posted as #1", self.posted("OWNER", "decision", "A.", item="D-01"))
        self.assertEqual(self.numbers(), [1, 2, 3])
        self.assertIn("B.", (self.floor / "2.md").read_text())

    def test_close_that_loses_the_race_to_an_owner_question_is_refused(self):
        for tag in ROSTER:
            self.posted(tag, "done")
        spec = importlib.util.spec_from_file_location("room", ROOM_PY)
        room = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(room)
        link = room.create_exclusively

        def link_after_an_owner_question(path, text):
            room.create_exclusively = link
            self.posted("OWNER", "question", "One more?", to="GPT", item="D-01")
            return link(path, text)

        room.create_exclusively = link_after_an_owner_question
        with self.assertRaises(SystemExit) as refused, contextlib.redirect_stderr(io.StringIO()):
            room.post(room.Floor.load(self.room, int(FLOOR)), room.Message("CLAUDE", "", "close", "", 0, ""))
        self.assertEqual(refused.exception.code, REFUSED)
        self.assertEqual(self.numbers(), [1, 2, 3, 4])
        self.assertIn("Kind: question", (self.floor / "4.md").read_text())

    def test_done_twice_is_one_message(self):
        self.posted("GPT", "done")
        self.assertIn("already posted as #1", self.posted("GPT", "done"))


class Concurrency(RoomTest):
    def start(self, tag, to, item, text):
        args = ["--tag", tag, "--kind", "question", "--to", to, "--item", item, "--text", text]
        return subprocess.Popen(self.command("post", *args), stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)

    def test_concurrent_writers_get_distinct_numbers_without_gaps(self):
        writers = [self.start(tag, ROSTER[(index + 1) % 3], item, "Why?")
                   for index, tag in enumerate(ROSTER) for item in (*ITEMS, "outside")]
        self.assertEqual([writer.wait() for writer in writers], [0] * len(writers))
        self.assertEqual(self.numbers(), list(range(1, len(writers) + 1)))

    def test_the_budget_holds_when_one_participant_races_itself(self):
        writers = [self.start("GPT", "GEMINI", "D-01", f"Variant {n}?") for n in range(8)]
        codes = [writer.wait() for writer in writers]
        self.assertEqual(codes.count(0), 1, codes)
        self.assertEqual(codes.count(REFUSED), 7, codes)
        self.assertEqual(self.numbers(), [1])


class ListenAndRead(RoomTest):
    def listen(self, tag, cursor=0, timeout=0.3):
        return self.run_room("listen", "--tag", tag, "--cursor", str(cursor), "--timeout", str(timeout),
                             "--poll", "0.05", "--batch", "0.05")

    def test_wakes_the_addressee_only(self):
        self.ask(asker="GPT", to="GEMINI")
        code, out = self.listen("GEMINI")
        self.assertEqual(code, 0, out)
        self.assertIn(">> #1 question", out)
        self.assertIn("GEMINI owes an answer or a pass to: #1 (GPT)", out)
        self.assertIn("cursor: 1", out)
        code, out = self.listen("CLAUDE")
        self.assertEqual(code, TIMEOUT, out)
        self.assertIn("--cursor 0", out)

    def test_backlog_arrives_with_the_next_wake_up(self):
        self.ask(asker="GPT", to="GEMINI")
        self.ask(asker="GEMINI", to="CLAUDE")
        code, out = self.listen("CLAUDE")
        self.assertEqual(code, 0, out)
        self.assertIn("#1 question", out)
        self.assertNotIn(">> #1", out)
        self.assertIn(">> #2 question", out)

    def test_cursor_skips_what_was_read(self):
        self.ask(asker="GPT", to="GEMINI")
        code, out = self.listen("GEMINI", cursor=1)
        self.assertEqual(code, TIMEOUT, out)

    def test_owner_message_to_all_wakes_everyone_but_done_wakes_nobody(self):
        self.posted("GPT", "done")
        self.assertEqual(self.listen("GEMINI")[0], TIMEOUT)
        self.posted("OWNER", "comment", "Stay on D-01.")
        for tag in ("GEMINI", "GPT"):
            code, out = self.listen(tag)
            self.assertEqual(code, 0, out)

    def test_owner_decision_wakes_every_listener(self):
        self.posted("OWNER", "decision", "We keep Redis.", item="D-02")
        for tag in ROSTER:
            code, out = self.listen(tag)
            self.assertEqual(code, 0, out)
            self.assertIn(">> #1 decision", out)

    def test_participant_without_pending_questions_is_told_to_say_done(self):
        self.ask(asker="GPT", to="GEMINI")
        self.posted("GEMINI", "answer", "Because.", reply_to=1)
        _, out = self.listen("GPT")
        self.assertIn("GPT waits for no reply to a question of its own", out)
        self.ask(asker="GEMINI", to="GPT", item="D-02")
        self.posted("GPT", "done")
        _, out = self.listen("GPT", cursor=2)
        self.assertNotIn("waits for no reply", out)

    def test_at_the_deadline_the_coordinator_is_told_to_close_before_it_replies(self):
        self.ask(asker="GPT", to="CLAUDE")
        self.expire()
        code, out = self.listen("CLAUDE")
        self.assertEqual(code, 0, out)
        self.assertIn("wake: the floor deadline has passed: close the floor", out)
        self.assertIn(">> #1 question", out)
        self.assertIn("cursor: 1", out)
        self.assertNotIn("owes an answer", out)
        self.assertNotIn("waits for no reply", out)

    def test_question_that_lands_in_the_batch_pause_keeps_the_coordinator_listening(self):
        for tag in ROSTER:
            self.posted(tag, "done")
        listener = subprocess.Popen(self.command("listen", "--tag", "CLAUDE", "--cursor", "3", "--timeout", "3",
                                                 "--poll", "0.05", "--batch", "1.5"), stdout=subprocess.PIPE, text=True)
        self.addCleanup(listener.kill)
        time.sleep(0.5)
        self.posted("OWNER", "question", "One more?", to="GPT", item="D-01")
        out, _ = listener.communicate(timeout=10)
        self.assertEqual(listener.returncode, TIMEOUT, out)

    def test_no_batch_pause_after_the_deadline(self):
        self.expire()
        started = time.monotonic()
        code, out = self.run_room("listen", "--tag", "CLAUDE", "--timeout", "20", "--poll", "0.05", "--batch", "10")
        self.assertEqual(code, 0, out)
        self.assertLess(time.monotonic() - started, 5)

    def test_close_wakes_everyone_with_the_backlog(self):
        self.ask(asker="GPT", to="GEMINI")
        self.close()
        code, out = self.listen("CLAUDE", cursor=0)
        self.assertEqual(code, 0, out)
        self.assertIn("#1 question", out)
        self.assertIn("closed at #2; its record is #1 to #1", out)

    def test_coordinator_wakes_when_the_floor_can_close(self):
        self.ask(asker="GPT", to="GEMINI")
        for tag in ROSTER:
            self.posted(tag, "done")
        code, out = self.listen("CLAUDE", cursor=4)
        self.assertEqual(code, TIMEOUT, out)
        self.posted("GEMINI", "pass", reply_to=1)
        code, out = self.listen("CLAUDE", cursor=5)
        self.assertEqual(code, 0, out)
        self.assertIn("close the floor", out)
        self.assertEqual(self.listen("GPT", cursor=5)[0], TIMEOUT)

    def test_coordinator_wakes_at_the_deadline(self):
        other = self.room.parent / "late"
        subprocess.run([sys.executable, str(ROOM_PY), "open", "--room", str(other), "--floor", FLOOR,
                        "--roster", *ROSTER, "--items", *ITEMS, "--minutes", "0"], check=True, capture_output=True)
        result = subprocess.run([sys.executable, str(ROOM_PY), "listen", "--room", str(other), "--floor", FLOOR,
                                 "--tag", "CLAUDE", "--timeout", "0.3", "--poll", "0.05", "--batch", "0"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("deadline has passed", result.stdout)

    def test_listen_returns_while_blocked_when_a_message_arrives(self):
        listener = subprocess.Popen(self.command("listen", "--tag", "GEMINI", "--timeout", "20", "--poll", "0.05",
                                                 "--batch", "0.05"), stdout=subprocess.PIPE, text=True)
        time.sleep(0.3)
        self.ask(asker="GPT", to="GEMINI")
        out, _ = listener.communicate(timeout=10)
        self.assertEqual(listener.returncode, 0, out)
        self.assertIn(">> #1 question", out)

    def test_reader_stops_at_the_first_gap(self):
        self.ask()
        (self.floor / "3.md").write_text((self.floor / "1.md").read_text())
        code, out = self.run_room("tail")
        self.assertEqual(out.count("question [D-01]"), 1, out)

    def test_interrupted_reader_catches_up_from_status_and_cursor_zero(self):
        self.ask(asker="GPT", to="GEMINI")
        self.posted("GEMINI", "answer", "Because.", reply_to=1)
        self.ask(asker="CLAUDE", to="GEMINI", item="D-02")
        _, status = self.run_room("status", "--tag", "GEMINI")
        self.assertIn("GEMINI owes a reply to: #3 (CLAUDE)", status)
        self.assertIn("#1 GPT -> GEMINI [D-01]: answer #2", status)
        self.assertIn("questions 2, answered 1 (50%), passed 0, unanswered 1", status)
        code, out = self.listen("GEMINI", cursor=0)
        self.assertEqual(out.count("\n#") + out.count(">> #"), 3, out)

    def test_tail_from_a_number(self):
        self.ask()
        self.posted("GEMINI", "answer", "Because.", reply_to=1)
        _, out = self.run_room("tail", "--from", "2")
        self.assertNotIn("#1 question", out)
        self.assertIn("#2 answer [D-01] GEMINI -> GPT (re #1)", out)


class OwnerView(RoomTest):
    def test_follow_waits_for_the_floor_to_open_and_ends_at_the_close(self):
        room = self.room.parent / "later"
        base = [sys.executable, str(ROOM_PY)]
        where = ["--room", str(room), "--floor", FLOOR]
        watcher = subprocess.Popen([*base, "tail", *where, "--follow"], stdout=subprocess.PIPE, text=True)
        self.addCleanup(watcher.kill)
        time.sleep(0.3)
        subprocess.run([*base, "open", *where, "--roster", *ROSTER, "--items", *ITEMS, "--minutes", "0"],
                       check=True, capture_output=True)
        subprocess.run([*base, "post", *where, "--tag", "OWNER", "--kind", "comment", "--text", "Hello."],
                       check=True, capture_output=True)
        subprocess.run([*base, "post", *where, "--tag", "CLAUDE", "--kind", "close"], check=True, capture_output=True)
        out, _ = watcher.communicate(timeout=10)
        self.assertIn("waiting for floor 2 to open", out)
        self.assertIn("#1 comment [-] OWNER -> ALL", out)
        self.assertIn("#2 close", out)


class Setup(RoomTest):
    def test_check_passes_in_a_normal_folder_and_can_block(self):
        started = time.monotonic()
        code, out = self.run_room("check", "--block", "1")
        self.assertEqual(code, 0, out)
        self.assertIn("floor check: ok", out)
        self.assertGreaterEqual(time.monotonic() - started, 1)
        self.assertEqual([path.name for path in self.room.iterdir()], [FLOOR])

    def test_open_refuses_a_tag_or_an_item_that_ends_in_a_line_break(self):
        for roster, items in ((("CLAUDE", "GPT\n"), ITEMS), (ROSTER, ("D-01\n",)), (ROSTER, ("D 01",))):
            result = subprocess.run([sys.executable, str(ROOM_PY), "open", "--room", str(self.room), "--floor", "9",
                                     "--roster", *roster, "--items", *items], capture_output=True, text=True)
            self.assertEqual(result.returncode, REFUSED, result.stderr)
        self.assertFalse((self.room / "9").exists())

    def test_open_refuses_a_second_floor_with_the_same_number_and_a_bad_roster(self):
        code, out = self.run_room("open", "--roster", *ROSTER, "--items", *ITEMS)
        self.assertEqual(code, REFUSED, out)
        for roster in (("GPT", "GEMINI"), ("CLAUDE",), ("CLAUDE", "OWNER"), ("CLAUDE", "gpt"),
                       ("CLAUDE", "A", "B", "C", "D", "E")):
            result = subprocess.run([sys.executable, str(ROOM_PY), "open", "--room", str(self.room), "--floor", "9",
                                     "--roster", *roster, "--items", "D-01"], capture_output=True, text=True)
            self.assertEqual(result.returncode, REFUSED, roster)

    def test_commands_on_a_floor_that_is_not_open_fail_clearly(self):
        result = subprocess.run([sys.executable, str(ROOM_PY), "status", "--room", str(self.room), "--floor", "7"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("floor 7 is not open", result.stderr)


if __name__ == "__main__":
    unittest.main()
