from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_rules(path: str | Path) -> dict[str, Any]:
    """Carga y valida mínimamente el archivo de decisiones/reglas."""
    rules_path = Path(path)
    if not rules_path.exists():
        raise FileNotFoundError(f"No existe el archivo de reglas: {rules_path}")

    try:
        data = json.loads(rules_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"El archivo de reglas no contiene JSON válido: {exc}") from exc

    required_sections = {
        "normalized_schema",
        "sources",
        "status_mapping",
        "supported_currencies",
        "currency_aliases",
        "currency_symbols",
        "date_formats",
        "validation",
    }
    missing = sorted(required_sections - set(data))
    if missing:
        raise ValueError(f"Faltan secciones obligatorias en rules.json: {', '.join(missing)}")

    return data
