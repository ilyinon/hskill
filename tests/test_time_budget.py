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
        self.assertIn("one persistent HTTP client", entry)
        self.assertIn("never a separate `curl`+`grep` per probe", entry)

    def test_time_reference_requires_connection_reuse_and_backoff(self):
        reference = normalized("skills/solve/references/time-budget.md")
        self.assertIn("These are hard limits, not suggestions", reference)
        self.assertIn("five minutes or 100 requests per branch", reference)
        self.assertIn("never spawn a new `curl` and `grep` per probe", reference)
        self.assertIn("retry at most twice with exponential backoff", reference)
        self.assertIn("stop the sweep, save progress, and reassess", reference)


if __name__ == "__main__":
    unittest.main()
