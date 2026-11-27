from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from pulso.report import render_report, write_report


SAMPLE_METRICS = {
    "generated_at": "2026-11-27T12:00+00:00", "total": 4, "resolved": 3, "open": 1,
    "overdue_open": 1, "sla_compliant": 2, "sla_compliance_percent": 66.7,
    "median_resolution_hours": 5.5, "average_resolution_hours": 7.2,
    "categories": [{"name": "Acesso & identidade", "count": 3}, {"name": "Rede", "count": 1}],
    "priorities": [{"name": "P2", "count": 4}], "teams": [{"name": "N1", "count": 4}],
    "channels": [{"name": "Portal", "count": 2}, {"name": "E-mail", "count": 2}],
}


class ReportTests(unittest.TestCase):
    def test_escapes_untrusted_category_names_and_includes_accessibility(self) -> None:
        metrics = dict(SAMPLE_METRICS)
        metrics["categories"] = [{"name": '<script>alert("x")</script>', "count": 1}]
        html = render_report(metrics)
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn('href="#conteudo"', html)
        self.assertIn("prefers-reduced-motion", html)

    def test_writes_html_report(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = write_report(SAMPLE_METRICS, Path(temp_dir) / "build" / "index.html")
            self.assertTrue(target.exists())
            self.assertIn("PULSO", target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
