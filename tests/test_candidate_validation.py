"""Check that recovered credentials are validated before expanding the search."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def normalized(path):
    return " ".join((ROOT / path).read_text().split())


class CandidateValidation(unittest.TestCase):
    def test_entry_skill_treats_credentials_as_validation_candidates(self):
        entry = normalized("skills/solve/SKILL.md")
        self.assertIn(
            "A recovered password or token is a validation-string candidate even without flag formatting; submit it once before searching more fields or nodes.",
            entry,
        )

    def test_xpath_guide_dismisses_neither_credentials_nor_hidden_nodes_first(self):
        guide = normalized("skills/injection-checking/references/xpath-blind-extraction.md")
        self.assertIn("Treat a recovered password or token as the validation-string candidate", guide)
        self.assertIn("do not dismiss it as an ordinary credential", guide)
        self.assertIn("before submitting it once", guide)


if __name__ == "__main__":
    unittest.main()
