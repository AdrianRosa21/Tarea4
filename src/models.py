from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class NormalizedTransaction:
    """Modelo común definido por el estudiante para toda transacción válida."""

    id: str
    amount: float
    currency: str
    timestamp: str
    status: str
    source: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "amount": round(self.amount, 2),
            "currency": self.currency,
            "timestamp": self.timestamp,
            "status": self.status,
            "source": self.source,
        }


@dataclass
class InvalidTransaction:
    """Registro rechazado, conservado para auditoría y corrección."""

    index: int
    source: str | None
    errors: list[str]
    raw_data: Any
    normalized_preview: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "source": self.source,
            "errors": self.errors,
            "raw_data": self.raw_data,
            "normalized_preview": self.normalized_preview,
        }


@dataclass
class ProcessingResult:
    valid: list[NormalizedTransaction]
    invalid: list[InvalidTransaction]
    total_processed: int
    filename: str

    @property
    def valid_count(self) -> int:
        return len(self.valid)

    @property
    def invalid_count(self) -> int:
        return len(self.invalid)
