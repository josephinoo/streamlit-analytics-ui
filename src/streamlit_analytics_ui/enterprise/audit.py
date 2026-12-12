"""Enterprise audit logging for compliance and governance."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol


@dataclass(frozen=True)
class AuditEvent:
    """Structured audit trail event."""

    action: str
    actor: str = "anonymous"
    resource: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())


class AuditLogger(Protocol):
    """Protocol for pluggable enterprise audit loggers (SIEM, JSONL, DB)."""

    def log(self, event: AuditEvent) -> None:
        """Record an audit event."""
        ...


class InMemoryAuditLogger:
    """In-memory audit logger for testing and session-level inspection."""

    def __init__(self) -> None:
        self.events: list[AuditEvent] = []

    def log(self, event: AuditEvent) -> None:
        self.events.append(event)


class JsonLineAuditLogger:
    """Append-only JSONL file audit logger."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, event: AuditEvent) -> None:
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(event), default=str) + "\n")
