"""Check the offline blind-XPath guidance, without contacting any target."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def normalized(path):
    return " ".join((ROOT / path).read_text().split())


class XPathExtraction(unittest.TestCase):
    def test_reference_requires_full_alphabet_and_binary_search(self):
        text = normalized("skills/injection-checking/references/xpath-blind-extraction.md")
        self.assertIn("Never use only letters from tag names plus digits", text)
        self.assertIn("uppercase and punctuation", text)
        self.assertIn("binary-search", text)
        self.assertIn("about 7 requests instead of dozens", text)
        self.assertIn("five minutes or 100 requests per branch", text)
        self.assertIn("keep-alive HTTP client", text)
        self.assertIn("Never spawn a separate `curl`+`grep` per probe", text)
        self.assertIn("exponential backoff (0.5s, then 1s)", text)
        self.assertIn("then stop and reassess instead of increasing load", text)

    def test_entry_links_reference(self):
        entry = normalized("skills/injection-checking/SKILL.md")
        self.assertIn("./references/xpath-blind-extraction.md", entry)
        extra = normalized("skills/injection-checking/EXTRA_INJECTION_TYPES.md")
        self.assertIn("./references/xpath-blind-extraction.md", extra)


if __name__ == "__main__":
    unittest.main()
