"""Check that the always-loaded solve entry states the hard time/request caps."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def normalized(path):
    return " ".join((ROOT / path).read_text().split())


class TimeBudget(unittest.TestCase):
    def test_entry_skill_states_hard_caps_without_reading_links(self):
        entry = normalized("skills/solve/SKILL.md")
        self.assertIn("## Hard budget", entry)
        self.assertIn("Apply these limits immediately", entry)
        self.assertIn("5 minutes or 100 requests", entry)
        self.assertIn("3 equivalent probes", entry)
        self.assertIn("5 minutes without a new decision-changing fact", entry)

    def test_time_reference_repeats_hard_caps(self):
        reference = normalized("skills/solve/references/time-budget.md")
        self.assertIn("These are hard limits, not suggestions", reference)
        self.assertIn("five minutes or 100 requests per branch", reference)


if __name__ == "__main__":
    unittest.main()
