from __future__ import annotations

import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from pulso.analyzer import DataValidationError, analyze_tickets, load_tickets


class AnalyzerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv_path = Path(self.temp.name) / "tickets.csv"

    def write_csv(self, rows: list[dict[str, str]], fields: list[str] | None = None) -> None:
        columns = fields or ["ticket_id", "opened_at", "resolved_at", "priority", "category", "team", "channel"]
        with self.csv_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)

    def test_loads_timezone_naive_timestamp_as_utc(self) -> None:
        self.write_csv([{
            "ticket_id": "INC-1", "opened_at": "2026-11-27T09:00:00", "resolved_at": "2026-11-27T10:00:00",
            "priority": "P2", "category": "Acesso", "team": "N1", "channel": "Portal",
        }])
        tickets = load_tickets(self.csv_path)
        self.assertEqual(tickets[0].opened_at.tzinfo, timezone.utc)

    def test_rejects_missing_columns(self) -> None:
        self.write_csv([], fields=["ticket_id", "opened_at"])
        with self.assertRaisesRegex(DataValidationError, "Colunas obrigatórias ausentes"):
            load_tickets(self.csv_path)

    def test_rejects_duplicate_ids_and_invalid_priority(self) -> None:
        base = {"ticket_id": "INC-1", "opened_at": "2026-11-27T09:00:00Z", "resolved_at": "", "priority": "P2", "category": "Acesso", "team": "N1", "channel": "Portal"}
        self.write_csv([base, base])
        with self.assertRaisesRegex(DataValidationError, "duplicado"):
            load_tickets(self.csv_path)
        base["ticket_id"] = "INC-2"
        base["priority"] = "URGENTE"
        self.write_csv([base])
        with self.assertRaisesRegex(DataValidationError, "prioridade inválida"):
            load_tickets(self.csv_path)

    def test_rejects_resolution_before_opening(self) -> None:
        self.write_csv([{
            "ticket_id": "INC-1", "opened_at": "2026-11-27T12:00:00Z", "resolved_at": "2026-11-27T11:00:00Z",
            "priority": "P1", "category": "Rede", "team": "N2", "channel": "E-mail",
        }])
        with self.assertRaisesRegex(DataValidationError, "anterior"):
            load_tickets(self.csv_path)

    def test_calculates_sla_backlog_and_median(self) -> None:
        self.write_csv([
            {"ticket_id": "INC-1", "opened_at": "2026-11-27T08:00:00Z", "resolved_at": "2026-11-27T10:00:00Z", "priority": "P1", "category": "Rede", "team": "N1", "channel": "Portal"},
            {"ticket_id": "INC-2", "opened_at": "2026-11-27T08:00:00Z", "resolved_at": "2026-11-27T18:00:00Z", "priority": "P2", "category": "Acesso", "team": "N2", "channel": "E-mail"},
            {"ticket_id": "INC-3", "opened_at": "2026-11-26T00:00:00Z", "resolved_at": "", "priority": "P3", "category": "Rede", "team": "N1", "channel": "Portal"},
        ])
        metrics = analyze_tickets(load_tickets(self.csv_path), as_of=datetime(2026, 11, 27, 12, tzinfo=timezone.utc))
        self.assertEqual(metrics["total"], 3)
        self.assertEqual(metrics["resolved"], 2)
        self.assertEqual(metrics["open"], 1)
        self.assertEqual(metrics["overdue_open"], 1)
        self.assertEqual(metrics["sla_compliant"], 1)
        self.assertEqual(metrics["sla_compliance_percent"], 50.0)
        self.assertEqual(metrics["median_resolution_hours"], 6.0)
        self.assertEqual(metrics["categories"][0]["name"], "Rede")

    def test_rejects_empty_data(self) -> None:
        self.write_csv([])
        with self.assertRaisesRegex(DataValidationError, "não contém chamados"):
            load_tickets(self.csv_path)


if __name__ == "__main__":
    unittest.main()
