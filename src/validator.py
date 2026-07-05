from __future__ import annotations

import math
from datetime import datetime
from typing import Any


def validate_candidate(candidate: dict[str, Any], rules: dict[str, Any]) -> list[str]:
    """Aplica criterios de validez decididos explícitamente por el estudiante."""
    errors: list[str] = []

    transaction_id = candidate.get("id")
    if not isinstance(transaction_id, str) or not transaction_id.strip():
        errors.append("El identificador es obligatorio.")

    amount = candidate.get("amount")
    minimum = float(rules["validation"]["minimum_amount"])
    if amount is None:
        if not any("monto" in error.lower() for error in errors):
            errors.append("El monto es obligatorio.")
    elif isinstance(amount, bool) or not isinstance(amount, (int, float)):
        errors.append("El monto normalizado debe ser numérico.")
    elif not math.isfinite(float(amount)):
        errors.append("El monto debe ser finito.")
    elif float(amount) < minimum:
        errors.append(f"El monto debe ser mayor o igual a {minimum:.2f}.")

    currency = candidate.get("currency")
    if currency is None:
        errors.append("La moneda no pudo determinarse.")
    elif currency not in rules["supported_currencies"]:
        errors.append(f"Moneda no soportada: {currency}.")

    timestamp = candidate.get("timestamp")
    if timestamp is None:
        if not any("fecha" in error.lower() for error in errors):
            errors.append("La fecha es obligatoria.")
    else:
        try:
            datetime.fromisoformat(str(timestamp).replace("Z", "+00:00"))
        except ValueError:
            errors.append("La fecha normalizada no es ISO-8601 válida.")

    status = candidate.get("status")
    allowed_statuses = set(rules["status_mapping"].keys())
    if status is None:
        errors.append("El estado no pudo mapearse.")
    elif status not in allowed_statuses:
        errors.append(f"Estado normalizado no permitido: {status}.")

    source = candidate.get("source")
    if source not in rules["sources"]:
        errors.append("La fuente normalizada no es válida.")

    # Elimina mensajes repetidos conservando el orden.
    return list(dict.fromkeys(errors))
