from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.models import CreateTicketRequest, TicketRecord, TicketStatus


class TicketService:
    def __init__(self, sqlite_path: Path, seed_path: Path) -> None:
        self.sqlite_path = sqlite_path
        self.seed_path = seed_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.sqlite_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tickets (
                    id TEXT PRIMARY KEY,
                    tenant TEXT NOT NULL,
                    issue TEXT NOT NULL,
                    status TEXT NOT NULL,
                    technician TEXT,
                    eta TEXT,
                    priority TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

        self._seed_once()

    def _seed_once(self) -> None:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) as c FROM tickets").fetchone()
            if row and row["c"] > 0:
                return

            if not self.seed_path.exists():
                return

            items = json.loads(self.seed_path.read_text(encoding="utf-8"))
            for item in items:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO tickets (id, tenant, issue, status, technician, eta, priority, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["id"],
                        item["tenant"],
                        item["issue"],
                        item["status"],
                        item.get("technician"),
                        item.get("eta"),
                        item.get("priority", "Normal"),
                        item.get("created_at", datetime.now(timezone.utc).isoformat()),
                    ),
                )
            conn.commit()

    def _next_ticket_id(self, conn: sqlite3.Connection) -> str:
        row = conn.execute("SELECT id FROM tickets ORDER BY id DESC LIMIT 1").fetchone()
        if not row:
            return "MT-101"

        try:
            sequence = int(row["id"].split("-")[1]) + 1
        except (IndexError, ValueError):
            sequence = 101
        return f"MT-{sequence}"

    def create_ticket(self, payload: CreateTicketRequest) -> TicketRecord:
        with self._connect() as conn:
            ticket_id = self._next_ticket_id(conn)
            created_at = datetime.now(timezone.utc).isoformat()
            conn.execute(
                """
                INSERT INTO tickets (id, tenant, issue, status, technician, eta, priority, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    payload.tenant,
                    payload.issue,
                    TicketStatus.NEW.value,
                    None,
                    "TBD",
                    payload.priority,
                    created_at,
                ),
            )
            conn.commit()

        ticket = self.get_ticket(ticket_id)
        if ticket is None:
            raise RuntimeError("ticket creation failed")
        return ticket

    def get_ticket(self, ticket_id: str) -> TicketRecord | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id.upper(),)).fetchone()
            if not row:
                return None
            return TicketRecord(
                id=row["id"],
                tenant=row["tenant"],
                issue=row["issue"],
                status=TicketStatus(row["status"]),
                technician=row["technician"],
                eta=row["eta"],
                priority=row["priority"],
                created_at=datetime.fromisoformat(row["created_at"]),
            )
