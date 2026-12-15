"""Exercise reminder hooks with temporary state; nothing outside the temp dir is touched."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "modules/reminders/hooks"
KOREAN = "이 문서는 한국어로 쓴 설명입니다. 한글이 스무 글자보다 많아야 알림이 나옵니다.\n"


class RemindersTest(unittest.TestCase):
    def setUp(self):
        # Documents must live outside /tmp, which the humanize hook deliberately skips.
        self.tmp = tempfile.TemporaryDirectory(prefix=".hook-test-", dir=ROOT / "tests")
        self.base = Path(self.tmp.name)
        self.env = {**os.environ,
                    "TASK_OBSERVER_DIR": str(self.base / "obs"),
                    "HUMANIZE_REMINDER_STATE": str(self.base / "state")}

    def tearDown(self):
        self.tmp.cleanup()

    def observer(self):
        result = subprocess.run(["/bin/sh", str(HOOKS / "task-observer-session-start.sh")],
                                text=True, capture_output=True, env=self.env, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "SessionStart")
        return out["additionalContext"]

    def humanize(self, path, session="s1", raw=None):
        payload = raw if raw is not None else json.dumps(
            {"session_id": session, "tool_input": {"file_path": str(path)}})
        result = subprocess.run(["python3", str(HOOKS / "humanize-korean-reminder.py")],
                                input=payload, text=True, capture_output=True, env=self.env, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def doc(self, name, text=KOREAN):
        path = self.base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_observer_reports_empty_log(self):
        self.assertIn("currently empty", self.observer())

    def test_observer_counts_files_and_offers_first_review(self):
        log = self.base / "obs/observation-log"
        log.mkdir(parents=True)
        for i in range(3):
            (log / f"000{i}-x.md").write_text("---\nstatus: open\n---\n")
        msg = self.observer()
        self.assertIn("3 observation file(s)", msg)
        self.assertIn("No review has ever run", msg)

    def test_observer_shows_last_review_date(self):
        log = self.base / "obs/observation-log"
        log.mkdir(parents=True)
        (log / "0001-x.md").write_text("---\n---\n")
        (self.base / "obs/last-review-date.txt").write_text("2026-12-01")
        msg = self.observer()
        self.assertIn("last review: 2026-12-01", msg)
        self.assertNotIn("No review has ever run", msg)

    def test_humanize_reminds_once_per_file_per_session(self):
        path = self.doc("notes/guide.md")
        first = json.loads(self.humanize(path))["hookSpecificOutput"]
        self.assertEqual(first["hookEventName"], "PostToolUse")
        self.assertIn(str(path), first["additionalContext"])
        self.assertEqual(self.humanize(path), "")
        self.assertNotEqual(self.humanize(path, session="s2"), "")

    def test_humanize_skips_non_documents_and_agent_instructions(self):
        self.assertEqual(self.humanize(self.doc("code.py")), "")
        self.assertEqual(self.humanize(self.doc("CLAUDE.md")), "")
        self.assertEqual(self.humanize(self.doc("_workspace/draft.md")), "")

    def test_humanize_skips_mostly_english_documents(self):
        self.assertEqual(self.humanize(self.doc("en.md", "English text with 한글 몇 자.\n")), "")

    def test_humanize_ignores_bad_json(self):
        self.assertEqual(self.humanize(None, raw="{not json"), "")

    def test_humanize_ignores_wrong_shaped_json(self):
        self.assertEqual(self.humanize(None, raw="[]"), "")
        self.assertEqual(self.humanize(None, raw=json.dumps({"tool_input": "x"})), "")
        self.assertEqual(self.humanize(None, raw=json.dumps({"tool_input": {"file_path": 3}})), "")

    def test_humanize_gives_up_quietly_when_state_dir_unwritable(self):
        blocker = self.base / "state-is-a-file"
        blocker.write_text("")
        self.env["HUMANIZE_REMINDER_STATE"] = str(blocker / "sub")
        self.assertEqual(self.humanize(self.doc("guide.md")), "")

    def test_humanize_skips_tmp_paths(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as d:
            path = Path(d) / "draft.md"
            path.write_text(KOREAN, encoding="utf-8")
            self.assertEqual(self.humanize(path), "")


if __name__ == "__main__":
    unittest.main()
