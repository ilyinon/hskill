"""Check the offline Apache .htaccess upload guidance, without contacting a target."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def normalized(path):
    return " ".join((ROOT / path).read_text().split())


class UploadHtaccess(unittest.TestCase):
    def test_scenarios_re_enable_php_engine_before_other_bypasses(self):
        text = normalized("skills/upload-insecure-files/SCENARIOS.md")
        self.assertIn("php_flag engine on", text)
        self.assertIn("AddType application/x-httpd-php .txt", text)
        self.assertIn("SetHandler server-status", text)
        self.assertIn("upload directory can have the PHP engine disabled", text)
        self.assertIn("ErrorDocument 404 %{file:/private/flag.txt}", text)

    def test_diagnostics_distinguishes_source_response_from_missing_handler(self):
        text = normalized("skills/upload-insecure-files/references/diagnostics.md")
        self.assertIn("`.htaccess` is accepted but uploaded PHP returns source", text)
        self.assertIn("engine disabled for the upload directory", text)
        self.assertIn("before FPM/CGI/filename bypasses", text)
        self.assertIn("PHP directives in `.htaccess` return HTTP 500", text)

    def test_entry_skill_checks_engine_before_handler_detours(self):
        text = normalized("skills/upload-insecure-files/SKILL.md")
        self.assertIn("When `.htaccess` upload is allowed", text)
        self.assertIn("php_flag engine on", text)
        self.assertIn("before FPM/CGI/filename bypasses", text)


if __name__ == "__main__":
    unittest.main()
