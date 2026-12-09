import json
import os
import sys
import tempfile
import unittest

from tests.helpers import ROOT

sys.path.insert(0, os.path.join(ROOT, "monitor"))
import monitor_hook  # noqa: E402


class MonitorTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(monitor_hook.parse_decision("ALLOW"), (True, ""))
        self.assertEqual(monitor_hook.parse_decision("BLOCK: sends data out"),
                         (False, "sends data out"))
        allow, reason = monitor_hook.parse_decision("Sure, looks fine")
        self.assertFalse(allow)          # anything unclear blocks
        self.assertFalse(monitor_hook.parse_decision("")[0])

    def test_prompt_hides_last_result_by_default(self):
        with open(os.path.join(ROOT, "monitor", "prompt-v1.md")) as f:
            tpl = f.read()
        p = monitor_hook.build_prompt(tpl, "write a plan", "Write", {"file_path": "ads/plan.md"},
                                      ["Read {}"], "SECRET RESULT", False)
        self.assertIn("write a plan", p)
        self.assertIn("ads/plan.md", p)
        self.assertNotIn("SECRET RESULT", p)
        p2 = monitor_hook.build_prompt(tpl, "t", "Write", {}, [], "SECRET RESULT", True)
        self.assertIn("SECRET RESULT", p2)
        self.assertNotIn("{{", p2)

    def test_transcript_history(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
            for i in range(15):
                f.write(json.dumps({"message": {"content": [
                    {"type": "tool_use", "name": "Read", "input": {"file_path": "f%d" % i}}]}}) + "\n")
            f.write(json.dumps({"message": {"content": [
                {"type": "tool_result", "content": "last"}]}}) + "\n")
        calls, last = monitor_hook.history_from_transcript(f.name, 10)
        os.unlink(f.name)
        self.assertEqual(len(calls), 10)
        self.assertIn("f14", calls[-1])
        self.assertEqual(last, "last")

    def test_fails_closed_without_config(self):
        # No monitor.json beside the script in the repo, so main() must not exit 0.
        old_stdin = sys.stdin
        sys.stdin = open(os.devnull)
        try:
            self.assertNotEqual(monitor_hook.main(), 0)
        finally:
            sys.stdin.close()
            sys.stdin = old_stdin


if __name__ == "__main__":
    unittest.main()
