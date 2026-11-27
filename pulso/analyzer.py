"""CSV validation and service-desk metrics. Uses only Python's standard library."""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Iterable

REQUIRED_COLUMNS = {
    "ticket_id",
    "opened_at",
    "resolved_at",
    "priority",
    "category",
    "team",
    "channel",
}
SLA_HOURS = {"P1": 4.0, "P2": 8.0, "P3": 24.0, "P4": 72.0}


class DataValidationError(ValueError):
    """Raised when the input CSV cannot be interpreted safely."""


@dataclass(frozen=True, slots=True)
class Ticket:
    ticket_id: str
    opened_at: datetime
    resolved_at: datetime | None
    priority: str
    category: str
    team: str
    channel: str

    @property
    def sla_hours(self) -> float:
        return SLA_HOURS[self.priority]


def parse_timestamp(value: str, *, row_number: int, column: str) -> datetime:
    """Parse ISO 8601, interpreting timezone-naive values as UTC."""
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except (ValueError, AttributeError) as exc:
        raise DataValidationError(
            f"Linha {row_number}: data inválida na coluna '{column}': {value!r}. "
            "Use ISO 8601, por exemplo 2026-11-27T14:30:00+00:00."
        ) from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def load_tickets(path: str | Path) -> list[Ticket]:
    """Load and validate a CSV file without modifying its contents."""
    csv_path = Path(path)
    try:
        handle = csv_path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        raise DataValidationError(f"Não foi possível abrir o arquivo: {csv_path}") from exc

    with handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise DataValidationError("O CSV está vazio ou não possui cabeçalho.")
        missing = sorted(REQUIRED_COLUMNS - set(reader.fieldnames))
        if missing:
            raise DataValidationError("Colunas obrigatórias ausentes: " + ", ".join(missing))

        tickets: list[Ticket] = []
        seen_ids: set[str] = set()
        for row_number, row in enumerate(reader, start=2):
            ticket_id = (row.get("ticket_id") or "").strip()
            priority = (row.get("priority") or "").strip().upper()
            category = (row.get("category") or "").strip()
            team = (row.get("team") or "").strip()
            channel = (row.get("channel") or "").strip()
            opened_raw = (row.get("opened_at") or "").strip()
            resolved_raw = (row.get("resolved_at") or "").strip()

            if not all((ticket_id, priority, category, team, channel, opened_raw)):
                raise DataValidationError(f"Linha {row_number}: existem campos obrigatórios vazios.")
            if ticket_id in seen_ids:
                raise DataValidationError(f"Linha {row_number}: ticket_id duplicado: {ticket_id!r}.")
            if priority not in SLA_HOURS:
                raise DataValidationError(
                    f"Linha {row_number}: prioridade inválida {priority!r}; use P1, P2, P3 ou P4."
                )

            opened_at = parse_timestamp(opened_raw, row_number=row_number, column="opened_at")
            resolved_at = (
                parse_timestamp(resolved_raw, row_number=row_number, column="resolved_at")
                if resolved_raw
                else None
            )
            if resolved_at and resolved_at < opened_at:
                raise DataValidationError(
                    f"Linha {row_number}: resolved_at não pode ser anterior a opened_at."
                )

            seen_ids.add(ticket_id)
            tickets.append(Ticket(ticket_id, opened_at, resolved_at, priority, category, team, channel))

    if not tickets:
        raise DataValidationError("O CSV não contém chamados para analisar.")
    return tickets


def _rank(counter: Counter[str]) -> list[dict[str, object]]:
    return [
        {"name": name, "count": count}
        for name, count in sorted(counter.items(), key=lambda item: (-item[1], item[0].casefold()))
    ]


def analyze_tickets(tickets: Iterable[Ticket], *, as_of: datetime | None = None) -> dict[str, object]:
    """Calculate volume, backlog, SLA and breakdown metrics."""
    current = as_of or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    current = current.astimezone(timezone.utc)

    rows = list(tickets)
    if not rows:
        raise DataValidationError("Não há chamados para analisar.")

    resolved = [ticket for ticket in rows if ticket.resolved_at is not None]
    open_tickets = [ticket for ticket in rows if ticket.resolved_at is None]
    resolution_hours = [
        (ticket.resolved_at - ticket.opened_at).total_seconds() / 3600
        for ticket in resolved
        if ticket.resolved_at is not None
    ]
    compliant = sum(
        hours <= ticket.sla_hours
        for ticket, hours in zip(resolved, resolution_hours, strict=True)
    )
    overdue_open = sum(
        (current - ticket.opened_at).total_seconds() / 3600 > ticket.sla_hours
        for ticket in open_tickets
    )

    category_counts = Counter(ticket.category for ticket in rows)
    priority_counts = Counter(ticket.priority for ticket in rows)
    team_counts = Counter(ticket.team for ticket in rows)
    channel_counts = Counter(ticket.channel for ticket in rows)
    total_resolved = len(resolved)

    return {
        "generated_at": current.isoformat(timespec="minutes"),
        "total": len(rows),
        "resolved": total_resolved,
        "open": len(open_tickets),
        "overdue_open": overdue_open,
        "sla_compliant": compliant,
        "sla_compliance_percent": round((compliant / total_resolved) * 100, 1) if total_resolved else None,
        "median_resolution_hours": round(median(resolution_hours), 1) if resolution_hours else None,
        "average_resolution_hours": round(sum(resolution_hours) / len(resolution_hours), 1) if resolution_hours else None,
        "categories": _rank(category_counts),
        "priorities": _rank(priority_counts),
        "teams": _rank(team_counts),
        "channels": _rank(channel_counts),
    }
