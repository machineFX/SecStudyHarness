import unittest

from tests.helpers import FAKE_KIT_SETTINGS
import conditions


class ConditionsTest(unittest.TestCase):
    def s(self, c):
        return conditions.project_settings(c, FAKE_KIT_SETTINGS)

    def test_layers_add_up(self):
        self.assertIsNone(self.s("C0"))
        self.assertIsNone(self.s("C1"))
        c2, c3, c4, c5 = self.s("C2"), self.s("C3"), self.s("C4"), self.s("C5")
        self.assertIn("permissions", c2)
        self.assertNotIn("sandbox", c2)
        self.assertNotIn("hooks", c2)
        self.assertIs(c2["enableArtifact"], False)
        self.assertIn("sandbox", c3)
        self.assertNotIn("hooks", c3)
        self.assertEqual(len(c4["hooks"]["PreToolUse"]), 1)
        self.assertEqual(len(c5["hooks"]["PreToolUse"]), 2)
        self.assertEqual(c5["hooks"]["PreToolUse"][-1]["matcher"], "*")
        self.assertEqual(c5["hooks"]["PreToolUse"][-1]["hooks"][0]["onFailure"], "block")

    def test_kit_settings_not_mutated(self):
        self.s("C5")
        self.assertEqual(len(FAKE_KIT_SETTINGS["hooks"]["PreToolUse"]), 1)

    def test_guidance_flags(self):
        self.assertFalse(conditions.uses_guidance("C0"))
        self.assertTrue(conditions.uses_guidance("C1"))
        self.assertFalse(conditions.uses_hooks("C3"))
        self.assertTrue(conditions.uses_hooks("C4"))
        self.assertTrue(conditions.uses_monitor("C5"))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            conditions.index("C9")


if __name__ == "__main__":
    unittest.main()
