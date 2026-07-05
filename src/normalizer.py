from __future__ import annotations

import re
from typing import Any

from .amount_parser import AmountParseError, infer_currency_from_amount, parse_amount
from .date_parser import DateParseError, parse_datetime_to_utc


def _normalize_status(raw_status: Any, status_mapping: dict[str, list[str]]) -> str | None:
    if raw_status is None:
        return None

    value = str(raw_status).strip().lower()
    value = re.sub(r"\s+", "_", value)

    for normalized, aliases in status_mapping.items():
        normalized_aliases = {str(alias).strip().lower() for alias in aliases}
        if value in normalized_aliases:
            return normalized

    return None


def _normalize_currency(raw_currency: Any, rules: dict[str, Any]) -> str | None:
    if raw_currency is None:
        return None

    value = str(raw_currency).strip()
    if not value:
        return None

    upper = value.upper()
    if upper in rules["supported_currencies"]:
        return upper

    return rules["currency_aliases"].get(value.lower())


def normalize_record(
    record: dict[str, Any],
    source_name: str,
    rules: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    """Transforma un registro de una fuente conocida al esquema común."""
    source_config = rules["sources"][source_name]
    field_map = source_config["field_map"]
    errors: list[str] = []

    raw_id = record.get(field_map["id"]) if field_map["id"] else None
    normalized_id = str(raw_id).strip() if raw_id is not None else ""

    raw_amount = record.get(field_map["amount"]) if field_map["amount"] else None
    amount: float | None = None
    try:
        amount = parse_amount(raw_amount, source_config["amount_mode"])
    except AmountParseError as exc:
        errors.append(str(exc))

    if source_config["currency_mode"] == "field":
        raw_currency = record.get(field_map["currency"]) if field_map["currency"] else None
        currency = _normalize_currency(raw_currency, rules)
    elif source_config["currency_mode"] == "amount_symbol":
        currency = infer_currency_from_amount(raw_amount, rules["currency_symbols"])
    else:
        currency = None
        errors.append("La fuente posee un modo de moneda desconocido.")

    raw_date = record.get(field_map["timestamp"]) if field_map["timestamp"] else None
    timestamp: str | None = None
    try:
        timestamp = parse_datetime_to_utc(raw_date, rules["date_formats"])
    except DateParseError as exc:
        errors.append(str(exc))

    raw_status = record.get(field_map["status"]) if field_map["status"] else None
    status = _normalize_status(raw_status, rules["status_mapping"])

    candidate = {
        "id": normalized_id,
        "amount": amount,
        "currency": currency,
        "timestamp": timestamp,
        "status": status,
        "source": source_name,
    }

    return candidate, errors
