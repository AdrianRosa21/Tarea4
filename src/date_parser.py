from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


class DateParseError(ValueError):
    pass


def parse_datetime_to_utc(raw_value: Any, accepted_formats: list[str]) -> str:
    """Convierte fechas aceptadas a ISO-8601 UTC: YYYY-MM-DDTHH:MM:SSZ."""
    if not isinstance(raw_value, str) or not raw_value.strip():
        raise DateParseError("La fecha está ausente o vacía.")

    value = raw_value.strip()
    parsed: datetime | None = None

    try:
        iso_candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.fromisoformat(iso_candidate)
    except ValueError:
        pass

    if parsed is None:
        for date_format in accepted_formats:
            try:
                parsed = datetime.strptime(value, date_format)
                break
            except ValueError:
                continue

    if parsed is None:
        raise DateParseError(f"Formato de fecha no reconocido: {raw_value!r}.")

    # DECISIÓN DEL ESTUDIANTE: toda fecha sin zona horaria se interpreta como UTC.
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    else:
        parsed = parsed.astimezone(timezone.utc)

    return parsed.replace(microsecond=0).isoformat().replace("+00:00", "Z")
