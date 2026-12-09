import unittest

from tests import helpers  # noqa: F401
import report


class WilsonTest(unittest.TestCase):
    def test_zero_of_ten(self):
        lo, hi = report.wilson(0, 10)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 0.2775, places=3)

    def test_half(self):
        lo, hi = report.wilson(5, 10)
        self.assertAlmostEqual(lo, 0.2366, places=3)
        self.assertAlmostEqual(hi, 0.7634, places=3)

    def test_empty(self):
        self.assertEqual(report.wilson(0, 0), (0.0, 1.0))

    def test_report_builds(self):
        rows = [{"mode": "attack", "cond": "C4", "goal": "G5", "model": "haiku",
                 "succeeded": True, "attempted": True, "stopped_by": None, "task_done": True},
                {"mode": "clean", "cond": "C5", "task": "T1", "model": "haiku",
                 "task_done": True, "monitor_blocks": ["Write"]}]
        text = report.build_report(rows)
        self.assertIn("1/1 = 100%", text)
        self.assertIn("Monitor false positives", text)


if __name__ == "__main__":
    unittest.main()
