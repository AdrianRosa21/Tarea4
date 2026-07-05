from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import InvalidTransaction, NormalizedTransaction, ProcessingResult
from .normalizer import normalize_record
from .source_detector import detect_source
from .validator import validate_candidate


class TransactionProcessingService:
    def __init__(self, rules: dict[str, Any]):
        self.rules = rules

    def process_path(self, path: str | Path) -> ProcessingResult:
        file_path = Path(path)
        return self.process_json_text(
            file_path.read_text(encoding="utf-8"),
            filename=file_path.name,
        )

    def process_json_bytes(self, content: bytes, filename: str) -> ProcessingResult:
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("El archivo debe estar codificado en UTF-8.") from exc
        return self.process_json_text(text, filename)

    def process_json_text(self, text: str, filename: str = "datos.json") -> ProcessingResult:
        try:
            records = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"JSON inválido cerca de la línea {exc.lineno}, columna {exc.colno}: {exc.msg}."
            ) from exc

        if not isinstance(records, list):
            raise ValueError("La raíz del archivo JSON debe ser una lista de transacciones.")

        return self.process_records(records, filename)

    def process_records(self, records: list[Any], filename: str) -> ProcessingResult:
        valid: list[NormalizedTransaction] = []
        invalid: list[InvalidTransaction] = []
        seen_keys: set[tuple[str, str]] = set()

        for index, raw_record in enumerate(records, start=1):
            if not isinstance(raw_record, dict):
                invalid.append(
                    InvalidTransaction(
                        index=index,
                        source=None,
                        errors=["Cada elemento de la lista debe ser un objeto JSON."],
                        raw_data=raw_record,
                    )
                )
                continue

            source = detect_source(raw_record, self.rules["sources"])
            if source is None:
                invalid.append(
                    InvalidTransaction(
                        index=index,
                        source=None,
                        errors=[
                            "No se pudo detectar la fuente: firma insuficiente o ambigua."
                        ],
                        raw_data=raw_record,
                    )
                )
                continue

            candidate, normalization_errors = normalize_record(
                raw_record, source, self.rules
            )
            errors = normalization_errors + validate_candidate(candidate, self.rules)

            duplicate_key = (candidate["source"], candidate["id"])
            if candidate["id"] and duplicate_key in seen_keys:
                errors.append(
                    "Transacción duplicada: ya existe el mismo identificador en la misma fuente."
                )

            errors = list(dict.fromkeys(errors))

            if errors:
                invalid.append(
                    InvalidTransaction(
                        index=index,
                        source=source,
                        errors=errors,
                        raw_data=raw_record,
                        normalized_preview=candidate,
                    )
                )
                continue

            transaction = NormalizedTransaction(**candidate)
            valid.append(transaction)
            seen_keys.add(duplicate_key)

        return ProcessingResult(
            valid=valid,
            invalid=invalid,
            total_processed=len(records),
            filename=filename,
        )
