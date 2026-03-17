import unittest

import it_assistant as app


class ITAssistantTests(unittest.TestCase):
    def test_system_info_contains_expected_keys(self):
        info = app.system_info()
        for key in ["hostname", "os", "python_version", "timestamp"]:
            self.assertIn(key, info)

    def test_disk_usage_has_percentage(self):
        report = app.disk_usage("/")
        self.assertGreaterEqual(report["used_percent"], 0)
        self.assertLessEqual(report["used_percent"], 100)

    def test_health_report_contains_sections(self):
        report = app.health_report("/", "127.0.0.1", 3)
        self.assertIn("system", report)
        self.assertIn("disk", report)
        self.assertIn("ping", report)
        self.assertIn("top_processes", report)


if __name__ == "__main__":
    unittest.main()
