from __future__ import annotations

from .models import ProcessingResult


class DatasetRepository:
    """Mantiene en memoria el conjunto procesado durante la demostración."""

    def __init__(self) -> None:
        self._result: ProcessingResult | None = None

    def set(self, result: ProcessingResult) -> None:
        self._result = result

    def get(self) -> ProcessingResult:
        if self._result is None:
            raise RuntimeError("No hay un conjunto de datos cargado.")
        return self._result
