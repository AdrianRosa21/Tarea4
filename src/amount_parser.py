from __future__ import annotations

import math
import re
from decimal import Decimal, InvalidOperation
from typing import Any


class AmountParseError(ValueError):
    pass


def _normalize_separators(value: str) -> str:
    """
    Convierte formatos como:
    1,250.50 -> 1250.50
    1.250,50 -> 1250.50
    99,99    -> 99.99
    """
    if "," in value and "." in value:
        if value.rfind(",") > value.rfind("."):
            return value.replace(".", "").replace(",", ".")
        return value.replace(",", "")

    if "," in value:
        if value.count(",") == 1 and 1 <= len(value.split(",")[-1]) <= 2:
            return value.replace(",", ".")
        return value.replace(",", "")

    if value.count(".") > 1:
        parts = value.split(".")
        if 1 <= len(parts[-1]) <= 2:
            return "".join(parts[:-1]) + "." + parts[-1]
        return "".join(parts)

    return value


def parse_amount(raw_value: Any, mode: str) -> float:
    if isinstance(raw_value, bool) or raw_value is None:
        raise AmountParseError("El monto está ausente o no es numérico.")

    if isinstance(raw_value, (int, float, Decimal)):
        numeric_text = str(raw_value)
    elif isinstance(raw_value, str):
        numeric_text = raw_value.strip()
        if not numeric_text:
            raise AmountParseError("El monto está vacío.")
        numeric_text = re.sub(r"[^\d,\.\-+]", "", numeric_text)
    else:
        raise AmountParseError("El monto tiene un tipo de dato no soportado.")

    numeric_text = _normalize_separators(numeric_text)
    if numeric_text in {"", "+", "-", ".", "+.", "-."}:
        raise AmountParseError("El monto no contiene un valor numérico válido.")

    try:
        amount = Decimal(numeric_text)
    except InvalidOperation as exc:
        raise AmountParseError(f"No se pudo interpretar el monto: {raw_value!r}.") from exc

    if mode == "minor_100":
        amount /= Decimal("100")
    elif mode not in {"major", "localized_major"}:
        raise AmountParseError(f"Modo de conversión de monto desconocido: {mode}")

    result = float(amount)
    if not math.isfinite(result):
        raise AmountParseError("El monto no es finito.")

    return round(result, 2)


def infer_currency_from_amount(raw_value: Any, symbol_mapping: dict[str, str]) -> str | None:
    if not isinstance(raw_value, str):
        return None

    found = {currency for symbol, currency in symbol_mapping.items() if symbol in raw_value}
    if len(found) == 1:
        return found.pop()
    return None
