"""Unit tests for board.py: group-mode commands plus pair-mode regression.

Run from the skill folder: python3 -m unittest discover -s tests -v
"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

BOARD_PY = Path(__file__).resolve().parent.parent / "scripts" / "board.py"
ROSTER = "CLAUDE CODEX PI"


def iso(minutes_from_now):
    return (datetime.now(timezone.utc) + timedelta(minutes=minutes_from_now)).isoformat(timespec="seconds")


def group_board(round_number=1, deadline="not-started", roster=ROSTER, purpose="discussion"):
    return f"# Topic: discussion board\n\nRoster: {roster}\nRound: {round_number} {purpose}, deadline {deadline}\n\n## Topics\n"


class BoardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.board = self.dir / "board.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_board(self, *args):
        result = subprocess.run([sys.executable, str(BOARD_PY), *args], capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr

    def draft(self, text, name="draft.md"):
        path = self.dir / name
        path.write_text(text)
        return str(path)

    def publish(self, text, expect_last, marker):
        return self.run_board("publish", "--board", str(self.board), "--from", self.draft(text),
                              "--expect-last", expect_last, "--marker", marker)

    def open_round(self, round_number=1, deadline="not-started", roster=ROSTER, expect_last="none"):
        code, out = self.publish(group_board(round_number, deadline, roster), expect_last,
                                 f"END-OF-TURN {round_number} NEXT=ALL")
        self.assertEqual(code, 0, out)

    def submit(self, tag, text, round_number=1):
        return self.run_board("submit", "--board", str(self.board), "--round", str(round_number),
                              "--tag", tag, "--from", self.draft(text, f"{tag}-draft.md"))

    def collect(self, round_number=1, timeout=1):
        return self.run_board("collect", "--board", str(self.board), "--round", str(round_number),
                              "--timeout", str(timeout), "--interval", "1")

    def submission(self, tag, round_number=1):
        return self.dir / "rounds" / str(round_number) / f"{tag}.md"


class PairRegression(BoardTest):
    def test_publish_wait_status_unchanged(self):
        code, _ = self.publish("# Board\n", "none", "END-OF-TURN 1 NEXT=CLAUDE")
        self.assertEqual(code, 0)
        code, out = self.run_board("wait", "--board", str(self.board), "--marker", "END-OF-TURN 1 NEXT=CLAUDE",
                                   "--timeout", "1", "--settle", "0")
        self.assertEqual((code, out.strip()), (0, "ready: END-OF-TURN 1 NEXT=CLAUDE"))
        code, out = self.run_board("status", "--board", str(self.board))
        self.assertIn("turn 1 published; next: CLAUDE", out)
        self.assertNotIn("round", out)

    def test_stale_expectation_refused(self):
        self.publish("# Board\n", "none", "END-OF-TURN 1 NEXT=CODEX")
        code, _ = self.publish("# Board v2\n", "END-OF-TURN 2 NEXT=CODEX", "END-OF-TURN 3 NEXT=CLAUDE")
        self.assertEqual(code, 2)

    def test_wait_needs_marker_or_round(self):
        code, _ = self.run_board("wait", "--board", str(self.board))
        self.assertEqual(code, 2)
        code, _ = self.run_board("wait", "--board", str(self.board), "--marker", "END-OF-TURN 1 NEXT=X",
                                 "--after-round", "1")
        self.assertEqual(code, 2)


class GroupHeaderValidation(BoardTest):
    def assert_refused(self, roster, expected):
        code, out = self.publish(group_board(roster=roster), "none", "END-OF-TURN 1 NEXT=ALL")
        self.assertEqual(code, 3, out)
        self.assertIn(expected, out)
        self.assertFalse(self.board.exists())

    def test_valid_roster_published(self):
        self.open_round(roster="CLAUDE CODEX PI OPENCODE GEMINI")

    def test_cap_includes_claude(self):
        self.assert_refused("CLAUDE CODEX PI OPENCODE GEMINI COPILOT", "exceed the cap of 5")

    def test_reserved_duplicate_and_missing_claude(self):
        self.assert_refused("CLAUDE ALL CODEX", "reserved")
        self.assert_refused("CLAUDE CODEX CODEX", "twice")
        self.assert_refused("CODEX PI", "must include CLAUDE")
        self.assert_refused("CLAUDE codex", "invalid tags")

    def test_missing_lines_and_round_mismatch(self):
        code, out = self.publish("# Board\nRound: 1 discussion, deadline not-started\n", "none", "END-OF-TURN 1 NEXT=ALL")
        self.assertEqual(code, 3)
        self.assertIn("no 'Roster:' line", out)
        code, out = self.publish(group_board(round_number=2), "none", "END-OF-TURN 1 NEXT=ALL")
        self.assertEqual(code, 3)
        self.assertIn("says 2", out)

    def test_deadline_needs_offset(self):
        code, out = self.publish(group_board(deadline="2026-10-27T11:40"), "none", "END-OF-TURN 1 NEXT=ALL")
        self.assertEqual(code, 3)
        self.assertIn("UTC offset", out)

    def test_republish_same_round_with_deadline(self):
        self.open_round()
        self.open_round(deadline=iso(60), expect_last="END-OF-TURN 1 NEXT=ALL")
        code, out = self.run_board("status", "--board", str(self.board))
        self.assertIn("received none; missing CLAUDE, CODEX, PI", out)


class Submit(BoardTest):
    def test_submit_before_go_and_identical_resubmission(self):
        self.open_round()
        code, out = self.submit("CODEX", "My position\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.submission("CODEX").read_text(), "My position\n")
        code, out = self.submit("CODEX", "My position\n")
        self.assertEqual(code, 0)
        self.assertIn("already submitted, identical", out)

    def test_conflicting_resubmission_refused_and_file_kept(self):
        self.open_round()
        self.submit("CODEX", "First\n")
        code, out = self.submit("CODEX", "Changed\n")
        self.assertEqual(code, 2)
        self.assertIn("never overwritten", out)
        self.assertEqual(self.submission("CODEX").read_text(), "First\n")

    def test_out_of_roster_and_reserved_tag(self):
        self.open_round()
        self.assertEqual(self.submit("GEMINI", "x\n")[0], 2)
        self.assertEqual(self.submit("ALL", "x\n")[0], 2)

    def test_round_not_open(self):
        code, _ = self.submit("CODEX", "x\n")
        self.assertEqual(code, 2)
        self.publish("# Board\n", "none", "END-OF-TURN 1 NEXT=CODEX")
        self.assertEqual(self.submit("CODEX", "x\n")[0], 2)

    def test_stale_round_after_next_round_opened(self):
        self.open_round()
        self.open_round(round_number=2, deadline=iso(60), expect_last="END-OF-TURN 1 NEXT=ALL")
        code, out = self.submit("PI", "late\n", round_number=1)
        self.assertEqual(code, 2)
        self.assertIn("round 1 is not open", out)
        self.assertFalse(self.submission("PI").exists())

    def test_deadline_passed(self):
        self.open_round(deadline=iso(-1))
        code, out = self.submit("CODEX", "x\n")
        self.assertEqual(code, 2)
        self.assertIn("deadline passed", out)

    def test_marker_lines_in_submission_refused(self):
        self.open_round()
        code, _ = self.submit("CODEX", "text\nEND-OF-TURN 2 NEXT=ALL\n")
        self.assertEqual(code, 3)
        self.assertFalse(self.submission("CODEX").exists())


class ExclusiveCreation(unittest.TestCase):
    def test_unsupported_link_refuses_without_writing(self):
        spec = importlib.util.spec_from_file_location("board", BOARD_PY)
        board = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(board)
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "CODEX.md"
            with mock.patch.object(board.os, "link", side_effect=PermissionError("links not allowed")), \
                    mock.patch("sys.stderr"):
                with self.assertRaises(SystemExit) as stop:
                    board.create_exclusively(target, "text")
            self.assertEqual(stop.exception.code, board.EXIT_PROBLEMS)
            self.assertEqual(list(Path(folder).iterdir()), [])


class Collect(BoardTest):
    def test_complete(self):
        self.open_round(deadline=iso(60))
        for tag in ("CLAUDE", "CODEX", "PI"):
            self.submit(tag, f"{tag} view\n")
        code, out = self.collect()
        self.assertEqual(code, 0, out)
        self.assertIn("complete", out)
        self.assertIn("missing none", out)

    def test_partial_call_timeout_keeps_round_open(self):
        self.open_round(deadline=iso(60))
        self.submit("CLAUDE", "mine\n")
        code, out = self.collect(timeout=1)
        self.assertEqual(code, 124)
        self.assertIn("received CLAUDE; missing CODEX, PI", out)

    def test_deadline_passed_with_missing_is_stable_across_calls(self):
        self.open_round(deadline=iso(60))
        self.submit("CLAUDE", "mine\n")
        self.open_round(deadline=iso(-1), expect_last="END-OF-TURN 1 NEXT=ALL")
        for _ in range(2):  # a repeated or resumed collect never extends the published deadline
            code, out = self.collect(timeout=30)
            self.assertEqual(code, 4, out)
            self.assertIn("deadline passed", out)
            self.assertIn("missing CODEX, PI", out)

    def test_all_counterparts_missing(self):
        self.open_round(deadline=iso(-1))
        code, out = self.collect()
        self.assertEqual(code, 4)
        self.assertIn("received none", out)

    def test_late_file_does_not_touch_next_round(self):
        self.open_round()
        self.open_round(round_number=2, deadline=iso(60), expect_last="END-OF-TURN 1 NEXT=ALL")
        self.submission("CODEX", 1).parent.mkdir(parents=True, exist_ok=True)
        self.submission("CODEX", 1).write_text("hand-written late file\n")
        code, out = self.collect(round_number=2)
        self.assertEqual(code, 124)
        self.assertIn("received none", out)

    def test_round_not_open(self):
        self.open_round()
        self.assertEqual(self.collect(round_number=2)[0], 2)


class WaitAfterRound(BoardTest):
    def wait_after(self, round_number, timeout=1):
        return self.run_board("wait", "--board", str(self.board), "--after-round", str(round_number),
                              "--timeout", str(timeout), "--interval", "1", "--settle", "0")

    def test_skipped_round_resynchronizes(self):
        self.open_round()
        self.open_round(round_number=3, deadline=iso(60), expect_last="END-OF-TURN 1 NEXT=ALL")
        code, out = self.wait_after(1)
        self.assertEqual(code, 0)
        self.assertIn("END-OF-TURN 3 NEXT=ALL", out)

    def test_same_round_times_out(self):
        self.open_round()
        self.assertEqual(self.wait_after(1)[0], 124)

    def test_closed_wakes(self):
        self.open_round()
        self.publish(group_board(), "END-OF-TURN 1 NEXT=ALL", "DISCUSSION-CLOSED")
        self.assertEqual(self.wait_after(1)[0], 0)

    def test_pair_marker_is_not_a_round(self):
        self.publish("# Board\n", "none", "END-OF-TURN 5 NEXT=CLAUDE")
        self.assertEqual(self.wait_after(1)[0], 124)


if __name__ == "__main__":
    unittest.main()
