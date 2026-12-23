"""Check the offline Nginx proxy_pass host-injection guidance, without contacting a target."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def normalized(path):
    return " ".join((ROOT / path).read_text().split())


class HskillsNginxHostInjection(unittest.TestCase):
    def test_reference_explains_parser_and_dns_suffix(self):
        text = normalized(
            "skills/ssrf-server-side-request-forgery/references/04-nginx-proxy-pass-host-injection.md"
        )
        self.assertIn("proxy_pass http://web-serveur-ch94-apache$1", text)
        self.assertIn("first `:`, `/`, or `?`", text)
        self.assertIn("`@` and `#` are not userinfo delimiters", text)
        self.assertIn("prefix.127.0.0.1.nip.io/uploads/", text)
        self.assertIn("prefix.127.0.0.1.sslip.io/uploads/", text)
        self.assertIn("NXDOMAIN", text)
        self.assertIn("source `127.0.0.1`", text)
        self.assertIn("before enumerating the upstream", text)

    def test_entry_skill_routes_to_host_suffix_check(self):
        text = normalized("skills/ssrf-server-side-request-forgery/SKILL.md")
        self.assertIn("test hostname-suffix DNS", text)
        self.assertIn("04-nginx-proxy-pass-host-injection.md", text)

    def test_diagnostics_and_scenarios_include_controls(self):
        diagnostics = normalized(
            "skills/ssrf-server-side-request-forgery/references/diagnostics.md"
        )
        self.assertIn("Userinfo is not parsed; the capture extends the hostname", diagnostics)
        self.assertIn("NXDOMAIN control", diagnostics)
        scenarios = normalized("skills/ssrf-server-side-request-forgery/SCENARIOS.md")
        self.assertIn("/dir_enum.127.0.0.1.nip.io/uploads/", scenarios)

    def test_solve_budget_stops_one_primitive_across_compaction(self):
        entry = normalized("skills/solve/SKILL.md")
        reference = normalized("skills/solve/references/time-budget.md")
        self.assertIn("3 equivalent probes of one primitive", entry)
        self.assertIn("A primitive is the mechanism, not one candidate name", reference)
        self.assertIn("do not rerun it after a context compaction", reference)
        self.assertIn("two generic-result searches for the same hypothesis", reference)


if __name__ == "__main__":
    unittest.main()
